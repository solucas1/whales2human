#!/usr/bin/env python3
"""T-3198 asks no whale less than 15 degrees of bearing from the caller. From near.csv of #3312 and rows.csv of #3198, mean places in a recording only: how are the left-out whales spread over encounters?
  python3 -I beside_places.py NEAR.csv ROWS.csv"""
import collections, csv, datetime, sys, numpy as np
rows = {(r["recorder"], r["recording"], f'{float(r["first"]):.3f}'): r for r in csv.DictReader(open(sys.argv[2])) if not r["out"]}
days = sorted({k[1][:8] for k in rows}); o = [datetime.datetime.strptime(d, "%Y%m%d").toordinal() for d in days]; start = {}; cur = None
for i, d in enumerate(days):
    if i == 0 or o[i] - o[i - 1] > 2: cur = d
    start[d] = cur
x = []
for r in csv.DictReader(open(sys.argv[1])):
    k = (r["recorder"], r["recording"], f'{float(r["first"]):.3f}')
    if k in rows and r["apart"]: x.append((abs((float(r["bearing"]) - float(rows[k]["bearing"]) + 180) % 360 - 180), float(r["apart"]), start[k[1][:8]], k, abs(float(r["height"]))))
print(f"{len(rows)} asked rows, {len({start[d] for d in days})} encounters, {len(x)} pairs with a distance")
for name, lo, hi in (("under 15 degrees", 0, 15), ("15 degrees and more", 15, 181)):
    for a, b in ((0, 1000), (1000, 2000), (2000, 1e9)):
        s = [v for v in x if lo <= v[0] < hi and a <= v[1] < b]; c = collections.Counter(v[2] for v in s).most_common(); n = np.array([v for _, v in c], float)
        print(f"{name}, {a:.0f} to {b:.0f} m: {len(s)} pairs at {len({v[3] for v in s})} rows in {len(c)} encounters, worth {n.sum()**2/(n**2).sum() if len(n) else 0:.1f} equal ones; " + ", ".join(f"{d} {k}" for d, k in c[:6]))
