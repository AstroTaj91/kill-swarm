# Mark 2 counter, as specified in amendment A3 (kill-swarm prereg/elevator-crossing-A3-2026-12-14.md).
# Use: set CFG = dict(dt=10.0, Lidx=[0,...,35], tag='main') then exec(open('this file').read()).
# Method: python sgp4 2.27 (WGS72), TEME to Earth-fixed by GMST, tether radial on the equator at
# longitude LONG[Li], radius 18,626 to 65,626 km, 30 days from 2026-12-09T21:10:39Z, local minima of the
# sampled distance below 200 km refined by golden section to 0.05 s, counted below 5 km and 10 km.
import os, json, math, time, hashlib, datetime as dtm
import numpy as np
from sgp4.api import Satrec, SatrecArray, WGS72
OUT = 'elevator/mark2/'; os.makedirs(OUT, exist_ok=True)
T0 = time.time()
def log(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True)
    open(OUT + 'progress.txt', 'a').write(f'{time.time()-T0:7.1f}s {s}\n')

SNAP = '/home/claude/orbital-traffic-control/public/data/gp.json'
raw = open(SNAP, 'rb').read(); SHA = hashlib.sha256(raw).hexdigest()
gp = json.loads(raw); rows = gp['rows']; N_ALL = len(rows)
assert N_ALL == 19610 and gp['fetchedAt'] == '2026-12-09T21:10:39Z'
MU = 398600.8; R1, R2 = 18626.0, 65626.0
def iso_to_jd(s):
    d = dtm.datetime.fromisoformat(s.replace('Z', ''))
    return 2440587.5 + (d - dtm.datetime(1970, 1, 1)).total_seconds() / 86400.0
JD0 = iso_to_jd('2026-12-09T21:10:39'); DAYS = 30.0
sats = []; sel = []; skipped = 0
for i, r in enumerate(rows):
    nrev = r[3]; n = nrev * 2 * math.pi / 86400.0; a = (MU / n**2) ** (1 / 3); e = r[4]
    if a * (1 + e) < R1 - 100.0 or a * (1 - e) > R2 + 100.0: skipped += 1; continue
    s = Satrec(); jde = iso_to_jd(r[2])
    s.sgp4init(WGS72, 'i', int(r[0]), jde - 2433281.5, r[9], 0.0, 0.0, e, math.radians(r[7]), math.radians(r[5]),
               math.radians(r[8]), nrev * 2 * math.pi / 1440.0, math.radians(r[6]))
    sats.append(s); sel.append(i)
sel = np.array(sel); nS = len(sats)
LONG = np.arange(0, 360, 10.0); cL = np.cos(np.radians(LONG)); sL = np.sin(np.radians(LONG))
JDW = math.floor(JD0 - 0.5) + 0.5; FR0 = JD0 - JDW
def gmst_vec(jdut):
    t = (jdut - 2451545.0) / 36525.0
    tmp = -6.2e-6 * t**3 + 0.093104 * t**2 + (876600 * 3600 + 8640184.812866) * t + 67310.54841
    return (tmp * (math.pi / 180.0) / 240.0) % (2 * math.pi)
SA = SatrecArray(sats)
def positions(k0, k1, dt):
    ks = np.arange(k0, k1 + 1); fr = FR0 + ks * dt / 86400.0; jd = np.full(len(ks), JDW)
    e, r, v = SA.sgp4(jd, fr); bad = (e != 0)
    th = gmst_vec(jd + fr); c = np.cos(th); s = np.sin(th)
    x = r[:, :, 0] * c + r[:, :, 1] * s; y = -r[:, :, 0] * s + r[:, :, 1] * c; z = r[:, :, 2]
    return np.where(bad, np.nan, x), np.where(bad, np.nan, y), np.where(bad, np.nan, z), bad.any(axis=1)
def dist_scalar(si, Li, t):
    fr = FR0 + t / 86400.0; err, r, v = sats[si].sgp4(JDW, fr)
    if err != 0: return math.inf
    th = float(gmst_vec(JDW + fr)); c = math.cos(th); s = math.sin(th)
    X = r[0] * c + r[1] * s; Y = -r[0] * s + r[1] * c; Z = r[2]
    p = X * cL[Li] + Y * sL[Li]; q = min(max(p, R1), R2)
    return math.sqrt((X - q * cL[Li])**2 + (Y - q * sL[Li])**2 + Z * Z)
GR = 0.6180339887498949
def refine(si, Li, ta, tb):
    a, b = ta, tb; c = b - GR * (b - a); d = a + GR * (b - a); fc = dist_scalar(si, Li, c); fd = dist_scalar(si, Li, d)
    while b - a > 0.05:
        if fc < fd: b = d; d = c; fd = fc; c = b - GR * (b - a); fc = dist_scalar(si, Li, c)
        else: a = c; c = d; fc = fd; d = a + GR * (b - a); fd = dist_scalar(si, Li, d)
    return (fc, c) if fc < fd else (fd, d)
def run(dt, Lidx, chunk_days=0.5, cand_km=200.0):
    Nmax = int(round(DAYS * 86400 / dt)); step = int(round(chunk_days * 86400 / dt))
    c5 = np.zeros((nS, 36), int); c10 = np.zeros((nS, 36), int); ev = []; errany = np.zeros(nS, bool); ncand = 0
    for i0 in range(0, Nmax + 1, step):
        i1 = min(i0 + step - 1, Nmax); lo = max(0, i0 - 1); hi = min(Nmax, i1 + 1)
        x, y, z, bad = positions(lo, hi, dt); errany |= bad
        for Li in Lidx:
            p = x * cL[Li] + y * sL[Li]; q = np.clip(p, R1, R2)
            d = np.sqrt((x - q * cL[Li])**2 + (y - q * sL[Li])**2 + z * z)
            m = (d[:, 1:-1] <= d[:, :-2]) & (d[:, 1:-1] < d[:, 2:]) & (d[:, 1:-1] < cand_km)
            oi, tj = np.nonzero(m)
            for o, j in zip(oi, tj):
                kg = lo + j + 1
                if kg < i0 or kg > i1 or kg < 1 or kg > Nmax - 1: continue
                ncand += 1
                dm, tm = refine(o, Li, (kg - 1) * dt, (kg + 1) * dt)
                if dm < 10.0:
                    c10[o, Li] += 1
                    if dm < 5.0: c5[o, Li] += 1
                    ev.append((o, Li, tm, dm, d[o, j + 1]))
        if (i0 // step) % 10 == 0: log('dt', dt, 'chunk', i0 // step + 1, 'of', Nmax // step + 1, 'cands', ncand)
    return c5, c10, np.array(ev), errany, ncand
c5, c10, ev, errany, ncand = run(CFG['dt'], CFG['Lidx'], cand_km=CFG.get('cand_km', 200.0))
np.savez(OUT + f"mark2_{CFG['tag']}.npz", c5=c5, c10=c10, ev=ev, errany=errany, sel=sel, LONG=LONG, dt=CFG['dt'], Lidx=CFG['Lidx'])
log('done', CFG['tag'], 'events', len(ev), 'cands', ncand, 'dropped', int(errany.sum()))
