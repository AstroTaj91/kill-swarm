"""Mission 16 census matcher (rules fixed by Kill Swarm card p1-m16-glm-contamination, commit c6734d0).

An event (GLM bolide) is matched to an object if:
  (a) the object has a final Space-Track TIP (NEXT_REPORT 0), decay epoch 2018-01-01..2026-11-30;
  (b) event time within TIP decay epoch +/- max(WINDOW, 15) minutes;
  (c) event lat/lon within 300 km of the object's SGP4 ground track (last element set),
      sampled from 20 min before to 20 min after the event time.
Each event counts once. Chance controls: event times shifted by +/- {3,5,7,11,13,17,19,23,29,31} days.
Pass: matched >= 20 AND matched >= 3 * mean(control counts).
"""
import json, math, sys
from datetime import datetime, timezone
import numpy as np
from sgp4.api import Satrec, jday

R_EARTH = 6371.0
DIST_KM = 300.0
TRACK_HALF_S = 20 * 60
TRACK_STEP_S = 10
MIN_WIN_MIN = 15
SHIFTS_DAYS = [s * d for d in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31) for s in (1, -1)]
T0 = datetime(2018, 1, 1, tzinfo=timezone.utc).timestamp()
T1 = datetime(2026, 12, 1, tzinfo=timezone.utc).timestamp()  # decay epoch < 1 Dec 2026, i.e. through 30 Nov


def parse_utc(s):
    s = s.strip().replace("T", " ")
    fmt = "%Y-%m-%d %H:%M:%S" if len(s) > 10 else "%Y-%m-%d"
    return datetime.strptime(s[:19], fmt).replace(tzinfo=timezone.utc).timestamp()


def gmst_rad(jd_ut1):
    t = (jd_ut1 - 2451545.0) / 36525.0
    g = 67310.54841 + (876600 * 3600 + 8640184.812866) * t + 0.093104 * t * t - 6.2e-6 * t ** 3
    return math.radians((g % 86400) / 240.0)


def track(sat, t_unix_array):
    """Sub-satellite lat/lon (deg) for unix times; NaN where SGP4 fails."""
    lat = np.full(len(t_unix_array), np.nan)
    lon = np.full(len(t_unix_array), np.nan)
    for i, t in enumerate(t_unix_array):
        jd_full = t / 86400.0 + 2440587.5
        jd = math.floor(jd_full - 0.5) + 0.5
        fr = jd_full - jd
        e, r, _ = sat.sgp4(jd, fr)
        if e != 0:
            continue
        x, y, z = r
        th = gmst_rad(jd_full)
        xe = x * math.cos(th) + y * math.sin(th)
        ye = -x * math.sin(th) + y * math.cos(th)
        lon[i] = math.degrees(math.atan2(ye, xe))
        lat[i] = math.degrees(math.atan2(z, math.hypot(xe, ye)))
    return lat, lon


def gc_km(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dl = np.radians(lon2 - lon1)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * R_EARTH * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def load_tips(tip_rows, gp_rows):
    gp = {}
    for g in gp_rows:
        gp[str(int(g["NORAD_CAT_ID"]))] = g
    tips, stats = [], {"tip_rows": len(tip_rows), "in_range": 0, "no_gp": 0}
    seen = set()
    for t in tip_rows:
        if str(t.get("NEXT_REPORT", "")).strip() not in ("0", "0.0"):
            continue
        de = parse_utc(t["DECAY_EPOCH"])
        if not (T0 <= de < T1):
            continue
        nid = str(int(t["NORAD_CAT_ID"]))
        key = (nid, t["DECAY_EPOCH"])
        if key in seen:
            continue
        seen.add(key)
        stats["in_range"] += 1
        g = gp.get(nid)
        if g is None:
            stats["no_gp"] += 1
            continue
        try:
            win = float(t.get("WINDOW") or 0)
        except ValueError:
            win = 0.0
        tips.append({"norad": nid, "epoch": de, "win_s": max(win, MIN_WIN_MIN) * 60.0,
                     "sat": Satrec.twoline2rv(g["TLE_LINE1"], g["TLE_LINE2"]),
                     "name": g.get("OBJECT_NAME", ""), "type": g.get("OBJECT_TYPE", ""),
                     "rcs": g.get("RCS_SIZE", "")})
    return tips, stats


def match(events, tips, shift_s=0.0):
    """events: list of dicts with t (unix s), lat, lon, id. Returns matched event ids -> list of (norad, min_km, dt_s)."""
    tip_epochs = np.array([x["epoch"] for x in tips])
    order = np.argsort(tip_epochs)
    tip_epochs = tip_epochs[order]
    tips_sorted = [tips[i] for i in order]
    max_win = max(x["win_s"] for x in tips) if tips else 0
    out = {}
    unprop = 0
    for ev in events:
        t = ev["t"] + shift_s
        lo = np.searchsorted(tip_epochs, t - max_win, "left")
        hi = np.searchsorted(tip_epochs, t + max_win, "right")
        for k in range(lo, hi):
            tp = tips_sorted[k]
            if abs(t - tp["epoch"]) > tp["win_s"]:
                continue
            ts = t + np.arange(-TRACK_HALF_S, TRACK_HALF_S + 1, TRACK_STEP_S)
            la, lo_ = track(tp["sat"], ts)
            ok = ~np.isnan(la)
            if not ok.any():
                unprop += 1
                continue
            d = gc_km(ev["lat"], ev["lon"], la[ok], lo_[ok])
            dmin = float(d.min())
            if dmin <= DIST_KM:
                out.setdefault(ev["id"], []).append((tp["norad"], round(dmin, 1), round(t - tp["epoch"], 1)))
    return out, unprop


def self_test():
    # ISS TLE (illustrative, public example element set)
    l1 = "1 25544U 98067A   24093.50000000  .00016717  00000-0  10270-3 0  9994"
    l2 = "2 25544  51.6416 247.4627 0006703 130.5360 325.0288 15.72125391428888"
    sat = Satrec.twoline2rv(l1, l2)
    t_ep = datetime(2024, 4, 3, 0, 0, tzinfo=timezone.utc).timestamp()
    la, lo = track(sat, np.array([t_ep + 300.0]))
    tips = [{"norad": "25544", "epoch": t_ep, "win_s": 15 * 60.0, "sat": sat, "name": "TEST", "type": "", "rcs": ""}]
    on = {"id": "on", "t": t_ep + 300.0, "lat": float(la[0]) + 1.0, "lon": float(lo[0])}  # ~111 km off track
    off = {"id": "off", "t": t_ep + 300.0, "lat": float(la[0]) + 10.0, "lon": float(lo[0]) + 40.0}
    late = {"id": "late", "t": t_ep + 3600.0, "lat": float(la[0]), "lon": float(lo[0])}
    m, _ = match([on, off, late], tips)
    assert "on" in m and "off" not in m and "late" not in m, m
    m2, _ = match([on], tips, shift_s=3 * 86400)
    assert not m2, m2
    print("self-test PASS: on-track matched, off-track and out-of-window rejected, shifted control empty")


if __name__ == "__main__":
    self_test()
