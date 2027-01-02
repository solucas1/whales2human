#!/usr/bin/env python3
"""The rules of plan.md: voice of a line (3 to 5), voices of a call (6, 7), match (8). Used by every gate and by the count."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter
import voice as V
UNIQ, LIKE, MOVE, HALF = 1.5, .10, 30., 15
LOW, TOP, APART = 2.05, 8., .35
AFTER = (360., 1080.); CONTROL = ((-1800., -480.), (1560., 2760.)); NEARBY = 180.; MOST = 3
K = V.LAG <= 16; G = V.LAG[K]


def curve(m):
    """mean log spectrum between 3 and 18 kHz -> how much repeats after a time, over what is around"""
    m = m - gaussian_filter1d(m, 1000 / (V.FS / V.N), mode="nearest"); w = np.zeros(V.N, complex); w[np.flatnonzero(V.BAND)] = np.hanning(len(m)) * m; h = np.abs(np.fft.ifft(w))[:V.N // 2] * V.N; h = gaussian_filter1d(h, .03 / 1e3 * V.FS)[K]; return h / np.maximum(median_filter(h, 151), 1e-9)


def pick(v):
    """spacing in ms, height over the next best that is more than .35 ms away"""
    k = np.flatnonzero((G >= LOW) & (G <= TOP)); x = v[k]; i = int(x.argmax()); u = x[abs(G[k] - G[k[i]]) > APART]; f = 0.
    if 0 < i < len(x) - 1:
        a, b, c = x[i - 1:i + 2]
        if a - 2 * b + c < 0: f = .5 * (a - c) / (a - 2 * b + c)
    return float(G[k[i]] + f / V.FS * 1e3), float(x[i] / u.max())


def line(Z, direct=0, echo=1):
    """Z: clicks x 4 x band"""
    Z = Z.astype("f4"); return pick(np.sqrt(curve(Z[:, direct].mean(0)) * curve(Z[:, echo].mean(0))))


def chain(P, Z, uniq=UNIQ, move=MOVE, like=LIKE):
    """rule 5: P clicks x (time, delay). -> voice or None, and why not"""
    if len(P) < 2 * HALF: return None, "few clicks"
    s = P[:, 0] <= np.median(P[:, 0]); a, b = s, ~s
    if min(a.sum(), b.sum()) < HALF: return None, "few clicks"
    x, u = line(Z)
    if u < uniq: return None, "not clear"
    (xa, ua), (xb, ub) = line(Z[a]), line(Z[b])
    if min(ua, ub) < uniq or abs(xa - xb) > like: return None, "halves differ"
    if abs(P[a, 1].mean() - P[b, 1].mean()) < move: return None, "does not move"
    return x, ""


WIN = np.hanning(V.A + V.B)
def spectra(W): return np.log(np.abs(np.fft.rfft(W * WIN, V.N)) ** 2 + 1e-14)[:, V.BAND]


def sign(W, lag):
    """rule 7: median over the clicks of the correlation of the 1 ms around the strongest pulse with the 1 ms a lag later (best within .15 ms by size)"""
    h = V.FS // 2000; r = int(.15e-3 * V.FS); d = int(round(lag / 1e3 * V.FS)); o = []
    for v in W:
        p = v[V.A - h:V.A + h + 1]; q = [(p * v[V.A + d + k - h:V.A + d + k + h + 1]).sum() / np.sqrt((p ** 2).sum() * (v[V.A + d + k - h:V.A + d + k + h + 1] ** 2).sum() + 1e-30) for k in range(-r, r + 1)]; o.append(q[int(np.argmax(np.abs(q)))])
    return float(np.median(o))


def row(W): return pick(curve(spectra(W).mean(0)))


def call(R, C, uniq=UNIQ, guard="sign"):
    """rule 6: R rows, C list of their cuts -> up to three voices, and what became of every row"""
    o, why = [], []
    for r, W in zip(R, C):
        if abs(r[0]) > NEARBY or not 4 <= r[1] <= 9: why.append("not asked"); continue
        x, u = row(W)
        if u < uniq: why.append("not clear"); continue
        if guard == "sign" and sign(W, x) < 0: why.append("upside down"); continue
        o.append((u, x, r[0])); why.append("read")
    if guard == "twice": o = [a for a in o if any(abs(a[1] - b[1]) <= LIKE and abs(a[2] - b[2]) >= 20 for b in o)]
    v = []
    for u, x, _ in sorted(o, reverse=True):
        if all(abs(x - y) > LIKE for y in v): v.append(x)
    return v[:MOST], why


def unit(f):
    z = np.load(f, allow_pickle=False); n = z["rows"][:, 6].astype(int) if len(z["rows"]) else np.zeros(0, int); C = np.split(z["cuts"], np.cumsum(n)[:-1]) if len(n) else []; return z["rows"], C, z["M"], z["P"], z["Z"]


def kind(m):
    """rule 2, m: chain, first ridge, last ridge, delay at both, way, clicks"""
    d = m[4] - m[3]
    if d >= MOVE and AFTER[0] <= m[1] <= AFTER[1]: return "after"
    if abs(d) >= MOVE and any(a <= m[1] <= b for a, b in CONTROL): return "control"
    return ""
