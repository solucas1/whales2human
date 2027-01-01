"""#5536: do the real ends look like a strong shared hour? Uses fast.py of #5536 (head 37c7619b1): its tables, its dealt chance, its world().

python3 shared_hour.py CHECKOUT N      CHECKOUT: root of a checkout of #5536, N: made-up worlds a line (300 in the comment)

share: pairs with ends that far apart as a share of all pairs heard at once, real less dealt, in 100. Dealing lengths also changes HOW MANY pairs
       are heard at once, so each side is divided by its own number of pairs.
count: the number of such pairs, real less dealt, for 100 real pairs (the distance table of #5536 shows these numbers).
false: this share of ends keeps its own clock in the slow worlds, as a false end knows nothing of the shared hour (one line added to world())."""
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np

P = Path(sys.argv[1]).resolve() / "experiments/fast-silence/fast.py"
N = int(sys.argv[2])
src = P.read_text()
k = "            y = np.interp(np.interp(b.x, g, A) + y - b.x, A, g)\n"
assert src.count(k) == 1
src = src.replace(k, "            alone = y.copy()\n" + k + "            y = np.where(rng.random(len(y)) < false, alone, y)\n")
F = type(sys)("fast")
F.__file__ = str(P)
sys.modules["fast"] = F
sys.argv = [sys.argv[0], "none"]
exec(compile(src, str(P), "exec"), F.__dict__)
SETS = [F.gulf(), F.oregon()]
LAG = ((0, 120.001), (0, 300.001), (300, 900))      # the last one as LAGS in fast.py and as its distance table


def stat(S, draws, seed, show=False):
    rng, o, d, n, m = np.random.default_rng(seed), np.zeros(3), np.zeros(3), 0, 0
    for b in S.blocks:
        D = np.stack([S.deal(b, b.y.copy(), rng) for _ in range(draws)])
        o += F.tab(S, b, b.y[None], lag=LAG)[:, 0]
        d += F.tab(S, b, D, lag=LAG).mean(1)
        n += F.tab(S, b, b.y[None])[0][0]
        m += F.tab(S, b, D)[0].mean()
    if show:
        print(f"{S.name}: pairs {n}, dealt {m:.1f}; within 2, within 5, 5 to 15 min: {o.astype(int)}, dealt {d.round(1)}")
    return np.r_[100 * (o / n - d / m), 100 * (o - d) / n]


def one(a):
    size, tau, false, s = a
    return [stat(F.world(S, "slow" if size else "own", size, np.random.default_rng([s, int(100 * size), int(tau), 78 + i]), tau, false), 100, s) for i, S in enumerate(SETS)]


if __name__ == "__main__":
    R = np.array([stat(S, 3000, 1, True) for S in SETS])
    print("REAL  share", R[:, :3].round(1).tolist(), " count", R[:, 3:].round(1).tolist())
    with get_context("fork").Pool(4) as p:
        for size, tau, false in ((0, 60, 0), (.5, 60, 0), (1, 30, 0), (1, 60, 0), (1, 120, 0), (1, 60, .5)):
            Q = np.array(p.map(one, [(size, tau, false, s) for s in range(N)], chunksize=4))
            print(f"size {size} over {tau} min, false ends {false}: middle share Gulf {np.median(Q[:, 0, :3], 0).round(1)} Oregon {np.median(Q[:, 1, :3], 0).round(1)}; count Gulf {np.median(Q[:, 0, 3:], 0).round(1)} Oregon {np.median(Q[:, 1, 3:], 0).round(1)}\n"
                  f"    as low as real: Gulf 5 to 15 share {np.mean(Q[:, 0, 2] <= R[0, 2]):.3f} count {np.mean(Q[:, 0, 5] <= R[0, 5]):.3f} | Oregon within 5 share {np.mean(Q[:, 1, 1] <= R[1, 1]):.3f} count {np.mean(Q[:, 1, 4] <= R[1, 4]):.3f}", flush=True)
