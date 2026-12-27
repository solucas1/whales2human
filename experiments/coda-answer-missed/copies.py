#!/usr/bin/env python3
"""Is a steady train that lies beside another one its echo? Moments every 60 s, none within 20 s of a row of the list. For two trains at one moment: the largest share of the second train's clicks that follow a click of the first by one and the same delay (within 4 ms, up to 2 s).
  python3 -I copies.py ANSWER_FOLDER DATA"""
import importlib.util, multiprocessing, pathlib, sys, collections
import numpy as np
F, D = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
s = importlib.util.spec_from_file_location("answer", F / "answer.py"); A = importlib.util.module_from_spec(s); sys.modules["answer"] = A; s.loader.exec_module(A)
def copy(p, q):
    d = (q[:, None] - p[None]).ravel(); d = np.sort(d[(np.abs(d) > .001) & (np.abs(d) < 2)])
    if not len(d): return 0.0
    n = np.searchsorted(d, d + .008, "right") - np.arange(len(d)); return min(1., n.max() / min(len(p), len(q)))
def one(r):
    out = []
    for a in np.arange(30, r.end - 30, 60.0):
        if not r.far(a): continue
        h = [(g, m, r.clicks[0][r.own(r.clicks, g, a - A.BEFORE, a)]) for g, m in r.hunters(r.clicks, a) if abs(np.degrees(np.arcsin(g[2]))) < A.STEEP]
        for i in range(len(h)):
            for j in range(i):
                b = lambda k: np.degrees(np.arctan2(h[k][0][1], h[k][0][0])); d = abs((b(i) - b(j) + 180) % 360 - 180); e = np.degrees(np.arccos(np.clip(h[i][0] @ h[j][0], -1, 1)))
                out.append((d, e, copy(h[i][2], h[j][2]), abs(h[i][1] / h[j][1] - 1)))
    return out
if __name__ == "__main__":
    data = A.load(D)
    with multiprocessing.get_context("fork").Pool(4) as p: x = np.array([v for y in p.map(one, data, chunksize=1) for v in y])
    print(len(x), "pairs of trains")
    for lo, hi in ((0, 1), (1, 3), (3, 6), (6, 8), (8, 10), (10, 15), (15, 30), (30, 60), (60, 181)):
        m = (x[:, 0] >= lo) & (x[:, 0] < hi) & (x[:, 1] >= 6); y = x[m]
        print(f"{lo:3d} to {hi:3d} degrees along the horizon: {len(y):5d} pairs, middle share at one delay {np.median(y[:,2]) if len(y) else 0:.2f}, at least 0.6 of the clicks: {np.mean(y[:,2]>=.6) if len(y) else 0:.1%}, at least 0.8: {np.mean(y[:,2]>=.8) if len(y) else 0:.1%}")
