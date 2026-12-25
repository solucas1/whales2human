"""python3 second.py after.csv key.csv words.txt     Does a second whale leave after a call, or the caller alone?"""
import csv, sys
import numpy as np
from common import second, table
E = table(sys.argv[1]); g = np.random.default_rng(1); D = 200000
def show(name, Y, others):
    r = second(Y, others, g, D)
    print(f"{name}\n  {len(Y)} encounters, {Y.sum():.0f} whales leave after the calls, {r['usual']:.1f} are usual, so the caller would dive after {r['share']:.0%} of the calls\n  beyond the first: {r['seen']:.0f} seen, {r['alone']:.1f} usual, {r['caller']:.1f} with a diving caller (95 of 100 draws {r['low']:.0f} to {r['high']:.0f}), p = {r['p']:.4f}")
Y = np.array([v[v[:, 0] == 0][0, 1] for v in E])
k = [i for i, v in enumerate(E) if (np.abs(v[:, 0]) >= 900).any()]
show('Program, other moments of the same encounter, 15 min or more from the call', Y[k], [E[i][np.abs(E[i][:, 0]) >= 900, 1] for i in k])
k = [i for i, v in enumerate(E) if (v[:, 0] <= -900).any()]
show('Program, only quarter hours that end before the call', Y[k], [E[i][E[i][:, 0] <= -900, 1] for i in k])
said = dict(map(str.split, open(sys.argv[3]))); T = {}
for r in csv.DictReader(open(sys.argv[2])): T.setdefault(r['call'], {})[float(r['moment']) == 0] = int(said[r['number']])
a = np.array([x[True] for x in T.values()], float); b = np.array([x[False] for x in T.values()], float)
show('Blind look, the other pictures of all encounters', a, [b] * len(a))
print('Pictures by number of lines, 0, 1, 2 ...: after calls', np.bincount(a.astype(int)).tolist(), 'after other moments', np.bincount(b.astype(int)).tolist())
