"""python3 worlds.py after.csv [worlds]     Count two of experiments/deep-callers/plan.md, and the count of second.py, where the answer is known.
A moment 15 min or more after the real call plays the call. The caller dives after a share q of the calls and one listener after a share f.
'busy': the caller dives more often where the forecast is high (share proportional to it, the same mean).
Rules a, b, c and the look as in depart.py, with the counts of the program in place of the eye."""
import sys
import numpy as np
from multiprocessing import Pool
from common import factor, second, table
E = table(sys.argv[1]); c = factor(E); B = 2000; rest = lambda l: l - 1 + np.exp(-l)
F = [v[np.abs(v[:, 0]) >= 900] for v in E]; F = [v for v in F if (v[:, 0] < 0).sum() >= 3 and (v[:, 0] > 0).sum() >= 3]
MEAN = np.mean([c * v[v[:, 0] > 0, 2].mean() for v in F])
def world(a):
    N, q, f, busy, seed = a; g = np.random.default_rng(seed); Y = np.zeros(N); L = np.zeros(N); La = np.zeros((2, 2, B)); look = np.zeros((2, N)); O = []; P1 = np.zeros(N)
    for i, k in enumerate(g.integers(0, len(F), N)):
        v = F[k]; j = g.choice(np.flatnonzero(v[:, 0] > 0)); l = c * v[j, 2]; dive = min(1, q * l / MEAN) if busy else q; y = v[j, 1] + (g.random() < dive) + (g.random() < f); Y[i], L[i] = y, l
        w = v[:, 1].copy(); w[j] = y; lam = c * v[:, 2]; rests = np.delete(np.arange(len(v)), j); other = g.choice(rests); O.append(v[rests, 1]); P1[i] = w[other]; look[0, i] = y - w[other]; look[1, i] = max(0, y - 1) - max(0, w[other] - 1)
        for b, P in enumerate((np.arange(len(v)), np.append(np.flatnonzero(v[:, 0] < 0), j))):
            x = P[g.integers(0, len(P), B)]; La[0, b] += w[x] - lam[x]; La[1, b] += np.maximum(0, w[x] - 1) - rest(lam[x])
    s = [(Y - L).sum(), (np.maximum(0, Y - 1) - rest(L)).sum()]; po = g.poisson(L, (B, N)); sw = g.choice([-1, 1], (B, N))
    p = [[(La[k, b] >= s[k] - 1e-9).mean() for b in (0, 1)] + [((po.sum(1) >= Y.sum()) if k == 0 else (np.maximum(0, po - 1).sum(1) >= np.maximum(0, Y - 1).sum())).mean(), ((sw * look[k]).sum(1) >= look[k].sum()).mean()] for k in (0, 1)]
    one = max(p[0][:3]) <= .025 and p[0][3] <= .05
    return one, one and max(p[1]) <= .05, max(p[1][:3]) <= .05, second(Y, O, g, B)['p'] <= .025, second(Y, [P1] * N, g, B)['p'] <= .025
if __name__ == '__main__':
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    print(f"{n} worlds each, {len(F)} Gulf encounters, {np.mean(np.concatenate([v[:, 1] for v in F])):.3f} whales leave at a call-free moment\nShare of worlds in which\n  1 count one holds, 2 the plan says 'not the caller alone', 3 the same without the look, 4 second.py says p <= .025 with moments of the same encounter, 5 the same with one other moment of all encounters (as the look has it)\ncalls  caller dives  listener follows |    1    2    3    4    5")
    with Pool(4) as P:
        for N in (87, 150):
            for q, f, busy in ((0, 0, 0), (.15, 0, 0), (.15, 0, 1), (.3, 0, 0), (.3, 0, 1), (.5, 0, 0), (.15, .1, 0), (.15, .2, 0)):
                R = np.array(P.map(world, [(N, q, f, busy, s) for s in range(n)], chunksize=10), float).mean(0)
                print(f"{N:4d} {q:6.0%}{' busy' if busy else '     '} {f:6.0%} |", ' '.join(f"{x:4.0%}" for x in R), flush=True)
