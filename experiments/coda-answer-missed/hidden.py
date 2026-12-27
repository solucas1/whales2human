#!/usr/bin/env python3
"""T-3198: what can be found, and how often "no change" is said wrongly, if whales also answer codas that the search missed?
Moved moments only: answer.py is used as it is, its score is never called. Rows of the list stay as they are; more codas of the same callers are supposed in the same recordings, and
listeners answer them in the same share. The score does not know of them.

  python3 -I hidden.py ANSWER_FOLDER DATA_FOLDER KIND SHARE SIZE MISSED WHERE [TRIES] [unasked]
MISSED: hidden codas for each asked row, on average (0: the gate of the plan). The search finds 46 of 100, so 1.17.
WHERE: near = beside an asked row, at a lag drawn from the lags between asked rows next to each other in all recordings, before or after; far = anywhere in the recording
unasked: the listed rows "not shown" are answered too
"""
import copy, importlib.util, multiprocessing, pathlib, pickle, sys
import numpy as np
A_FOLDER, DATA = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); KIND, SHARE, SIZE, MISSED, WHERE = sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), sys.argv[7]; TRIES = int(sys.argv[8]) if len(sys.argv) > 8 else 200; UNASKED = "unasked" in sys.argv
spec = importlib.util.spec_from_file_location("answer", A_FOLDER / "answer.py"); A = importlib.util.module_from_spec(spec); sys.modules["answer"] = A; spec.loader.exec_module(A)
A.TRIES = TRIES; LAGS = []; COUNT = {}

def planted(self, move, kind, share, size, rng, same=False):
    """As Recording.planted of answer.py, with hidden codas beside the rows. Without any it makes the same clicks from the same seed."""
    t, v, l = self.clicks; floor = l.min(); a, fits = self.starts(move, False); fits = fits & (self.bout | (kind != "pace")); n = len(self.rows); w = copy.copy(self); extra = np.random.default_rng(rng.bit_generator.seed_seq.spawn(1)[0])
    of = np.repeat(np.arange(n), extra.poisson(MISSED, n)) if MISSED else np.zeros(0, int); at = (self.first + move) % self.end
    new = (at[of] + extra.choice(LAGS, len(of)) * extra.choice([-1, 1], len(of)) if WHERE == "near" else extra.uniform(0, self.end, len(of))) if len(of) else np.zeros(0)
    long, b, d, steep = self.long[of], self.b[of], self.d[of], self.steep[of]
    if UNASKED:
        k = np.array([not (abs(x - self.first) < 1e-6).any() for x in self.every[0]], bool); u = self.every[1][k]
        new = np.r_[new, (self.every[0][k] + move) % self.end]; long = np.r_[long, (self.ends - self.every[0])[k]]; d = np.concatenate([d, u]); b = np.r_[b, np.degrees(np.arctan2(u[:, 1], u[:, 0]))]; steep = np.r_[steep, np.abs(np.degrees(np.arcsin(u[:, 2]))) >= A.STEEP]
    ok = ~steep & (new >= A.BEFORE) & (new + long + A.AFTER + A.LONG <= self.end)
    w.b, w.d = np.r_[self.b, b], np.concatenate([self.d, d]); a = np.r_[a, new]; fits = np.r_[fits, ok]; spans = []
    for i in sorted(np.flatnonzero(fits), key=lambda i: a[i]):
        r = rng if i < n else extra
        if r.random() >= self.real: continue
        for g, m in w.listeners((t, v, l), a[i], i):
            if not r.random() < share: continue
            on = a[i] + 3 * r.random() + min(A.LATE * np.exp(A.SPREAD * r.normal()), A.LAST); off = on + (np.exp(r.uniform(np.log(4), np.log(30))) if kind == "silent" else 30); its = v @ g > A.COS3; hit = its & (t >= on) & (t <= off); spans.append((on, off))
            if kind == "head": l = l + hit * size * r.choice([-1, 1])
            stay = ~hit if kind == "silent" else l >= floor; t, v, l = t[stay], v[stay], l[stay]
    return (t, v, l), np.array(spans).reshape(-1, 2)

A.Recording.planted = planted

def main():
    data = A.load(DATA); group = A.encounters(data)
    for r in data: t = np.sort(r.first); LAGS.extend(np.diff(t))
    if KIND not in ("silent", "head"): raise SystemExit("silent or head")
    with multiprocessing.get_context("fork").Pool(4) as pool:    # the workers need LAGS and the changed planted
        moves = A.draw(data, True); kept = DATA / "usual.pkl"                      # what the moves show without planted answers: the same for every run
        if not kept.exists(): kept.write_bytes(pickle.dumps([pool.map(A.measure, [(r, m, e) for r, m in zip(data, moves)], chunksize=1) for e in (False, True)]))
        got, past = pickle.loads(kept.read_bytes()); sets = None, [np.full(len(r.rows), r.recorder not in A.CLOSED) for r in data]
        null = [{q: A.table(got, group, q, rows) for q in A.QUESTIONS} for rows in sets]; past = A.looks(got, past, group, KIND); limit = A.limits(null[0])[KIND]
        x, more = zip(*pool.map(A.plant, [(r, m, KIND, SHARE, SIZE, False, 1000 + k) for k, (r, m) in enumerate(zip(data, moves))], chunksize=1))
    now = [v[0] for v in x]; real = [*(A.table(now, group, KIND, rows) for rows in sets), *A.looks(now, [v[1:] for v in x], group, KIND)]; base = [null[0][KIND], null[1][KIND], *past]; a, b = A.COLUMNS[KIND], A.COLUMNS[KIND]; which = [(0, a), (0, a), (1, b), (2, b)]; pulses = [r.recorder not in A.CLOSED for r in data]
    says, size, high = [], [], []
    for k in range(TRIES):
        y, rng = [np.delete(z, k, 0) for z in base], np.random.default_rng((A.SEED, k))
        for d, e, seen in zip((v[k] for v in more), group, pulses):
            if d is None: continue
            d = d[rng.integers(0, A.OTHERS, A.MOVES - 1)]
            for n, (z, (part, columns)) in enumerate(zip(y, which)): z[:, e] += d[:, part][:, columns] * (n != 1 or seen)
        j, c, *bs = (A.judge(z[k], w) for z, w in zip(real, y)); says.append(A.reading(KIND, j, bs, c, 4 * j["p"], limit)); size.append(j["x"]); high.append(j["high"])
    f = lambda s: np.mean([z.startswith(s) for z in says]); print(f"{KIND} {SHARE:.0%} {SIZE:g} missed {MISSED:g} {WHERE}{' +unasked' if UNASKED else ''} {TRIES} tries | measured {np.mean(size):+.3f} | a change {f('A CHANGE'):.1%} | no change {f('no change'):.1%} | already under way {f('already'):.1%} | one encounter {f('a change that'):.1%} | cannot tell {f('cannot'):.1%}", flush=True)
if __name__ == "__main__": main()
