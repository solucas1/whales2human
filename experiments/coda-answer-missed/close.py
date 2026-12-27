#!/usr/bin/env python3
"""T-3198 leaves out every whale less than 15 degrees of bearing from the caller. How many whales near the caller is that? From near.csv of #3312 and rows.csv of #3198: mean places of whales in a recording, nothing about what they do.
  python3 -I close.py NEAR.csv ROWS.csv"""
import csv, sys, numpy as np
rows = {(r["recorder"], r["recording"], f'{float(r["first"]):.3f}'): r for r in csv.DictReader(open(sys.argv[2])) if not r["out"]}
x, lost = [], 0
for r in csv.DictReader(open(sys.argv[1])):
    k = rows.get((r["recorder"], r["recording"], f'{float(r["first"]):.3f}'))
    if k is None: lost += 1; continue
    x.append((abs((float(r["bearing"]) - float(k["bearing"]) + 180) % 360 - 180), float(r["apart"]) if r["apart"] else np.nan, r["recorder"] + r["recording"] + r["whale"]))
d, a = np.array([v[0] for v in x]), np.array([v[1] for v in x]); w = np.array([v[2] for v in x])
print(f"{len(x)} pairs of an asked row and a whale ({lost} lines without an asked row), {np.isfinite(a).sum()} with a distance; smallest difference of bearing {d.min():.1f}")
for lo, hi in ((0, 500), (500, 1000), (1000, 2000), (2000, 3000), (3000, 99999)):
    m = (a >= lo) & (a < hi); print(f"{lo:5d} to {hi:5d} m: {m.sum():4d} pairs, {len(set(w[m])):3d} whales, less than 15 degrees from the caller {np.mean(d[m] < 15) if m.any() else 0:.0%}")
near = np.array([v[2] for v in x if v[1] < 1000]); names, n = np.unique([k[:-1].split("Z")[0] + "Z" for k in near], return_counts=True); top = np.argsort(-n)[:2]
print(f"under 1000 m: {len(near)} pairs, {np.mean(d[a < 1000] < 15):.0%} less than 15 degrees from the caller; {n[top].sum()} of them from two recordings: " + ", ".join(f"{names[i]} {n[i]}" for i in top))
