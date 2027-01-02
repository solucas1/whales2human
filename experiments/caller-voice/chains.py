#!/usr/bin/env python3
"""Echo lines of our T-PRNUM tables joined to chains: one chain is one line followed over time.

chains(unit) -> list of arrays (time in s from the unit's zero, delay in ms, way in ms/s, score), one row in 15 s.
"""
import csv, gzip, json, os, pathlib, collections
import numpy as np
CM = pathlib.Path(os.environ.get("CALL_OR_MOMENT", pathlib.Path(__file__).resolve().parents[1] / "call-or-moment"))
RATE = 197368 // 4 / 12; BIN = 4 / RATE * 1e3
JOIN, GAP = 4., 31.                                              # ms off the way of the line, s without a ridge


def load(n): return list(csv.reader(gzip.open(CM / "tables" / n, "rt")))[1:]


def units(): return {u: dict(rec=r, zero=float(c), lo=float(s), n=int(h), holes=np.array(json.loads(g.replace(";", ","))).reshape(-1, 2)) for u, r, c, s, h, g in load("units.csv.gz")}


def ridges():
    R = collections.defaultdict(list); U = units(); O = {}
    for p in range(4):
        for u, b, *v in load(f"ridges-{p}.csv.gz"):
            if u: key = (u, b)
            R[key].append([int(x) for x in v])
    for (u, b), q in R.items():
        if b != "0": continue
        q = np.array(q); t = np.cumsum(q[:, 0]); s = np.r_[True, q[1:, 0] != 0]; c = np.cumsum(q[:, 1]); k = np.maximum.accumulate(np.where(s, np.arange(len(q)), 0)); j = c - c[k] + q[k, 1]
        O[u] = np.stack([(12.5 + t * 6) * 2.5 + U[u]["lo"], (j + .5) * BIN, q[:, 2] / 10, q[:, 3] / 10], 1)
    return O


def chains(q):
    C = []; live = []
    for i in np.lexsort((-q[:, 3], q[:, 0])):
        t, d = q[i, :2]; live = [c for c in live if t - q[c[-1], 0] <= GAP]; best = None
        for c in live:
            a = q[c[-1]]; h = t - a[0]
            if h <= 0: continue
            e = abs(d - a[1] - h * (a[2] + q[i, 2]) / 2)
            if e <= JOIN and (best is None or e < best[0]): best = e, c
        if best: best[1].append(i)
        else: c = [i]; C.append(c); live.append(c)
    return [q[c] for c in C]


def marks():
    M = collections.defaultdict(list)
    for u, at, k in load("marks.csv.gz"): M[u].append((float(at), int(k)))
    return M
