#!/usr/bin/env python3
"""The test of T-3198 with only the whales it leaves out: LOW to 15 degrees along the horizon from the caller, and LOW degrees or more in all. What would it find? Moved moments and planted answers only; answer.py is used as it is but for the choice of listeners, and its score is never called.
  python3 -I beside.py ANSWER_FOLDER DATA [TRIES] [LOW] [KIND SHARE SIZE]
LOW: the smallest distance in degrees, 6 or 10"""
import importlib.util, multiprocessing, pathlib, sys, time
import numpy as np
F, D = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); TRIES = int(sys.argv[3]) if len(sys.argv) > 3 else 200
s = importlib.util.spec_from_file_location("answer", F / "answer.py"); A = importlib.util.module_from_spec(s); sys.modules["answer"] = A; s.loader.exec_module(A); A.TRIES = TRIES
LOW, HIGH = float(sys.argv[4]) if len(sys.argv) > 4 else 6.0, 15.0
PLANTS = [(sys.argv[5], float(sys.argv[6]), float(sys.argv[7]))] if len(sys.argv) > 7 else [("silent", .1, 0), ("silent", .2, 0), ("silent", .3, 0), ("silent", .5, 0), ("head", .15, 10), ("head", .3, 10), ("head", .5, 10)]
def listeners(self, clicks, a, row):
    t, v, _ = clicks; i, j = np.searchsorted(t, (a - A.BEFORE, a)); off = lambda x, y: np.abs((np.degrees(np.arctan2(y, x)) - self.b[row] + 180) % 360 - 180)
    if (off(v[i:j, 0], v[i:j, 1]) < HIGH + 9).sum() <= A.LEAST: return []       # no train can lie there: 3 degrees are less than 9 along the horizon below 70 degrees of height
    return [(g, m) for g, m in self.hunters(clicks, a) if LOW <= off(g[0], g[1]) < HIGH and g @ self.d[row] <= np.cos(np.radians(LOW)) and abs(np.degrees(np.arcsin(g[2]))) < A.STEEP]
A.Recording.listeners = listeners
def main():
    data = A.load(D); assert all(r.sealed for r in data); group = A.encounters(data); first = A.names(data, group); moves = A.draw(data, True)
    with multiprocessing.get_context("fork").Pool(4) as pool:
        got, past = ([*pool.map(A.measure, [(r, m, e) for r, m in zip(data, moves)], chunksize=1)] for e in (False, True))
        pulses = [np.full(len(r.rows), r.recorder not in A.CLOSED) for r in data]; null = [{q: A.table(got, group, q, rows) for q in A.QUESTIONS} for rows in (None, pulses)]; limit = A.limits(null[0])
        n = null[0]["silent"][..., 1]; e = n.mean(0); worth = (n.sum(1) ** 2 / np.maximum((n ** 2).sum(1), 1)); o = np.argsort(-e)[:5]
        print(f"{n.sum(1).mean():.1f} listeners a move (95% of moves {np.percentile(n.sum(1), 2.5):.0f} to {np.percentile(n.sum(1), 97.5):.0f}), worth {np.median(worth):.1f} equal encounters; largest " + ", ".join(f"{first[i]} {e[i]:.1f}" for i in o), flush=True)
        for kind, share, size in PLANTS:
            old = A.looks(got, past, group, kind); c = A.COLUMNS[kind]; base = [null[0][kind], null[1][kind], *old]; which = [(0, c), (0, c), (1, c), (2, c)]
            x, more = zip(*pool.map(A.plant, [(r, m, kind, share, size, False, 1000 + k) for k, (r, m) in enumerate(zip(data, moves))], chunksize=1))
            now = [v[0] for v in x]; real = [*(A.table(now, group, kind, rows) for rows in (None, pulses)), *A.looks(now, [v[1:] for v in x], group, kind)]; says, big, raw = [], [], []
            for k in range(TRIES):
                y, rng = [np.delete(z, k, 0) for z in base], np.random.default_rng((A.SEED, k))
                for d, g, seen in zip((v[k] for v in more), group, pulses):
                    if d is None: continue
                    d = d[rng.integers(0, A.OTHERS, A.MOVES - 1)]
                    for i, (z, (part, columns)) in enumerate(zip(y, which)): z[:, g] += d[:, part][:, columns] * (i != 1 or seen.all())
                j, b, *bs = (A.judge(z[k], w) for z, w in zip(real, y)); says.append(A.reading(kind, j, bs, b, 4 * j["p"], limit[kind])); big.append(j["x"]); raw.append(j["p"])
            f = lambda s: np.mean([z.startswith(s) for z in says]); print(f"{kind} {share:.0%}{f' {size:g} dB' if size else ''}: measured {np.mean(big):+.3f} | a change {f('A CHANGE'):.0%} | hangs on one encounter {f('a change that'):.0%} | other half answers {f('already') + f('a change only'):.0%} | no change {f('no change'):.0%} | cannot tell {f('cannot'):.0%} | if it were the only question, p <= .05: {np.mean(np.array(raw) <= .05):.0%}", flush=True)
if __name__ == "__main__": main()
