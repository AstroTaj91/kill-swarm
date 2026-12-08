"""Mission 16 census driver. Rules: card p1-m16-glm-contamination (c6734d0) and
prereg/m16_method_proof.md (c31b8ed). Space-Track inputs stay private; outputs hold
only derived values (counts, ids, distances, offsets)."""
import json, math, sys, time
import numpy as np

sys.path.insert(0, "/root/claude-science-work/claude-042486f3/m16")
import m16_match as M

PRIV = "/root/claude-science-work/claude-042486f3/.cache/m16/private"
BOL = "/root/claude-science-work/claude-042486f3/.cache/m16/glm_bolides_public.json"


def load_events():
    rows = json.load(open(BOL))["data"]
    ev = []
    for r in rows:
        ev.append({"id": r["_id"], "t": int(r["datetime"]) / 1000.0,
                   "lat": float(r["latitude"]), "lon": float(r["longitude"]),
                   "dur": r.get("duration"), "by": r.get("detectedBy"),
                   "cls": r.get("humanClassification"), "other": r.get("otherInformation")})
    ev = [e for e in ev if M.T0 <= e["t"] < M.T1]
    return ev


def dest_point(lat, lon, d_km, brg):
    p1, l1, b, dr = map(math.radians, (lat, lon, brg, 0))
    dr = d_km / M.R_EARTH
    p2 = math.asin(math.sin(p1) * math.cos(dr) + math.cos(p1) * math.sin(dr) * math.cos(b))
    l2 = l1 + math.atan2(math.sin(b) * math.sin(dr) * math.cos(p1), math.cos(dr) - math.sin(p1) * math.sin(p2))
    return math.degrees(p2), (math.degrees(l2) + 540) % 360 - 180


def injection(tips, n=200, seed=20261208):
    rng = np.random.default_rng(seed)
    prop = [tp for tp in tips if not np.isnan(M.track(tp["sat"], [tp["epoch"]])[0][0])]
    pick = rng.choice(len(prop), size=n, replace=False)
    syn = []
    for k, i in enumerate(pick):
        tp = prop[i]
        t = tp["epoch"] + rng.uniform(-tp["win_s"], tp["win_s"])
        la, lo = M.track(tp["sat"], [t])
        if np.isnan(la[0]):
            t = tp["epoch"]; la, lo = M.track(tp["sat"], [t])
        plat, plon = dest_point(la[0], lo[0], rng.uniform(0, 250), rng.uniform(0, 360))
        syn.append({"id": f"syn{k}", "t": t, "lat": plat, "lon": plon, "own": tp["norad"]})
    own = {s["id"]: s["own"] for s in syn}
    rec, _ = M.match(syn, tips, 0.0)
    rec_own = sum(1 for sid, hits in rec.items() if any(h[0] == own[sid] for h in hits))
    sh, _ = M.match(syn, tips, 7 * 86400.0)
    sh_own = sum(1 for sid, hits in sh.items() if any(h[0] == own[sid] for h in hits))
    return {"propagable": len(prop), "unpropagable_at_epoch": len(tips) - len(prop),
            "n": n, "recovered_own": rec_own, "recovery": rec_own / n,
            "shift7_own": sh_own, "shift7_rate": sh_own / n,
            "pass": rec_own / n >= 0.95 and sh_own / n <= 0.05}


def census(events, tips, dist_km):
    M.DIST_KM = dist_km
    real, unprop = M.match(events, tips, 0.0)
    ctrl = []
    for d in M.SHIFTS_DAYS:
        m, _ = M.match(events, tips, d * 86400.0)
        ctrl.append(len(m))
    M.DIST_KM = 300.0
    return real, unprop, ctrl
