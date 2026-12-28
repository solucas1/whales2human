"""The worlds of plan.md that must pass before the count, all at quiet places. Called by count.py worlds."""
import collections, pathlib
import numpy as np
from multiprocessing import Pool
import count as c

P, LESS, SIZES, STUDIES = c.P, c.LESS, (1.5, 3, 6), 4000


def quiet(folder, C):
    """Numbers and amounts of clicks at places 2 to 4 for each number of dB less. Worked out once and kept in FOLDER."""
    name = pathlib.Path(folder) / "quiet.npz"; J = [(i, k) for i, r in enumerate(C) for k in c.there(r)]
    if not name.exists():
        with Pool(c.JOBS, P.begin) as pool: M = np.array(pool.map(c._amount, [(folder, C[i], k) for i, k in J], chunksize=8)).T
        X = [c.every([(folder, C[i], k, "faint", float(x), 0) for i, k in J]) for x in LESS]
        np.savez(name, V=[[P.mean(y) for y in Y] for Y in X], M=M, call=[C[i]["call"] for i, _ in J], k=[k for _, k in J], n=[len(y) for y in X[0]], lost=[sum(not np.isfinite(o["change"]) for o in y) for y in X[0]])
    z = np.load(name); at = {r["call"]: i for i, r in enumerate(C)}; return z["V"], z["M"], np.array([at[x] for x in z["call"]]), z["k"], z["n"], z["lost"]


STUDY = [None]


def _set(a): STUDY[0] = a


def _study(a):
    """One made-up study. noise 1: numbers drawn singly from all places; 2: from one whole encounter for call and places; 3: from two. fade: clicks behind the calls so many steps of LESS fainter."""
    seed, gain, link, noise, fade, lots = a; V, M, e, U, w, visit, nc, nb, ie, voter = STUDY[0]; rng = np.random.default_rng([c.SEED, 9, *seed]); mid = np.nanmean(V[0]); n = len(U)
    g = {"same": np.full(n, 1.), "scattered": rng.gamma(1, 1, n), "half": 2. * (rng.permutation(n) < n // 2), "largest": np.where(np.arange(n) == np.argmax(nc), w.sum() / w[np.argmax(nc)], 0)}[link] * gain
    J = [np.flatnonzero(e == u) for u in np.unique(e)]; J = [j for j in J if np.isfinite(V[0][j]).sum() >= 4]; A, B = [], []
    for i in range(n):
        ja, jb = (np.arange(V.shape[1]),) * 2 if noise == 1 else (J[(q := rng.integers(0, len(J), 2))[0]], J[q[0 if noise == 2 else 1]]); A.append(rng.choice(ja, nc[i])); B.append(rng.choice(jb, max(nb[i], 1)))
    # places without a listener have no number; a call has a listener and loses its number as often as a place with one
    a = np.full(n, np.nan); b = np.full(n, np.nan); hear = voter
    for i in range(n):
        q = A[i]; pool = q[hear[q]]
        if len(pool) < len(q): src = np.flatnonzero(hear) if noise == 1 else None; pool = rng.choice(src, len(q)) if noise == 1 else (rng.choice(pool, len(q)) if len(pool) else rng.choice(np.flatnonzero(hear), len(q)))
        A[i] = pool; x = V[fade][pool] - mid; a[i] = np.nanmean(x) + g[i] if np.isfinite(x).any() else np.nan
        y = V[0][B[i]] - mid; b[i] = np.nanmean(y) if np.isfinite(y).any() else np.nan
    o = c.test(a, b, w, visit, 10_000, lots); al, bl = np.concatenate(A), np.concatenate(B); m = M[fade][al].mean(); N = M[:, bl[hear[bl]]].mean(1); i = int(np.argmin(np.abs(N - m))) if m < N[0] else 0
    b2 = np.array([np.nanmean(y) if np.isfinite(y := V[i][B[k]] - np.nanmean(V[0])).any() else np.nan for k in range(n)]); t = c.test(a, b2, w, visit, 10_000, 10) if i else o
    return o["p"], c.word(o, t).startswith("slower after"), o["high"], o["D"], t["p"]


def studies(world, tag, gain, link="same", noise=1, fade=0, lots=200):
    with Pool(c.JOBS, _set, (world,)) as pool: return np.array(pool.map(_study, [((tag, k), gain, link, noise, fade, lots) for k in range(STUDIES)], chunksize=50), float)


def main(folder):
    out = open(c.HERE / "worlds.txt", "w"); say = lambda *a: (print(*a, flush=True), print(*a, file=out, flush=True))
    C = P.calls(); no = c.struck(); vote, U, w, visit = c.frame(C); C = [r for r in C if r["call"] not in no]; H = P.heard(); enc = np.array([int(r["encounter"]) for r in C]); pct = lambda x: f"{100 * x:+.2f}%"
    say(f"After the blind look: {len(vote)} calls with a listener in {len(U)} encounters, {len(set(visit))} visits; struck {len(no)}. Weights {sorted(w.tolist(), reverse=True)}")
    assert len(U) >= c.FEWEST[0] and len(vote) >= c.FEWEST[1], "too few calls: no count"
    V, M, at, k, n, lost = quiet(folder, C); e = enc[at]; v = V[0]; v1 = np.array([P.mean(x) for x in c.every([(folder, r, 1, "", 0, 0) for r in C])])
    for q in (1, 2, 3, 4): x = v1 if q == 1 else v[k == q]; say(f"  place {q}: {np.isfinite(x).sum()} numbers, mean {pct(np.nanmean(x))}, spread {np.nanstd(x, ddof=1):.3f}")
    say(f"  listeners at places 2 to 4: {n.sum()}, lost {lost.sum() / n.sum():.0%}")
    both = lambda a, b, name, text: (lambda o, r: (say(f"{name}. {text}: {pct(o['D'])} ({pct(o['low'])} to {pct(o['high'])}), chance slower {o['p']:.3f}, faster {r['p']:.3f}"), (o, r))[1])(c.test(a, b, w, visit), c.test(-a, -b, w, visit)); g = lambda x, ee: c.per(U, ee, x)
    o, r = both(g(v[k == 2], e[k == 2]), g(v[k > 2], e[k > 2]), 1, "Place 2 as if it were the call, against 3 and 4"); ok1 = min(o["p"], r["p"]) > .05 and abs(o["D"]) <= .008; say("   ", "passed" if ok1 else "FAILED: no count")
    o, r = both(g(v1, enc), g(v, e), 2, "Drift: place 1 against 2 to 4"); drift = min(o["p"], r["p"]) <= .05; say("   ", "DRIFT: the strongest word is closed" if drift else "no drift shown")
    # planted whales, at places 2 and 3 of every call, one lot each
    with Pool(c.JOBS, P.begin) as pool: D = [d for x in pool.map(P.donor, [(folder, r) for r in C], chunksize=4) for d in x]
    J = [(i, q) for i, r in enumerate(C) for q in c.there(r) if q < 4]; run = lambda what, much=0.: c.every([(folder, C[i], q, what, much, j) for j, (i, q) in enumerate(J)], whales=D); first = lambda X: np.array([next((x["change"] for x in y if x["planted"] >= .5), np.inf) for y in X]); T = {x: first(run("whale", 1 + x / 100)) for x in (0, *SIZES)}
    base = T[0]; found = base != np.inf; f = np.isfinite(base); cut = lambda x: np.clip(x, -P.CUT, P.CUT); say(f"3. {len(J)} whales planted, drawn from {len(D)} real rows of other encounters: found {found.mean():.0%}, followed {f.mean():.0%}, {f.sum() / found.sum():.0%} of those found"); steady = cut(base[f]).mean(); say(f"   steady ones read {pct(steady)}")
    shaken = np.mean([sum(np.isfinite(o["change"]) for y in c.every([(folder, C[i], q, "shake", 0, 10_000 * z + j) for j, (i, q) in enumerate(J)]) for o in y) for z in range(2)]); real = sum(np.isfinite(o["change"]) for y in c.every([(folder, C[i], q, "", 0, 0) for i, q in J]) for o in y); false = shaken / real; reads = {}
    for x in SIZES: q = f & np.isfinite(T[x]); reads[x] = (cut(T[x][q]) - cut(base[q])).mean(); say(f"   slower by {x}%: reads {pct(reads[x])} above the steady ones, {pct(reads[x] * (1 - false))} in the count, as {false:.0%} of the rows may be false")
    ok3 = abs(steady) <= .003 and f.sum() / found.sum() >= .6 and reads[3] >= .01; say("   ", "passed" if ok3 else "FAILED: no count"); reads = {x: reads[x] * (1 - false) for x in SIZES}
    say(f"4. Every click moved by .1 s or so: {false:.0%} as many listeners are followed;", "passed" if false <= .2 else "MISSED")
    voter = n > 0; nc = np.array([sum(int(r["encounter"]) == u for r in vote) for u in U]); nb = np.array([(e == u).sum() for u in U]); world = V, M, e, U, w, visit, nc, nb, None, voter; ok5 = True
    say("5. All clicks behind the calls fainter, nobody slows. Share of made-up studies with the strongest word (p(D) <= .01 alone):")
    for dB in (3, 6, 9): S = studies(world, dB, 0., fade=int(np.flatnonzero(LESS == dB)[0])); ok5 &= S[:, 1].mean() <= .06; say(f"   {dB} dB: {S[:, 1].mean():.1%} ({(S[:, 0] <= .01).mean():.1%}), mean D {pct(S[:, 3].mean())}")
    say("   ", "passed" if ok5 else "MISSED"); quietly = np.array([np.nanmean(x) if len(x := np.array([o["change"] for o in y if o["planted"] >= .5])) and np.isfinite(x).any() else np.nan for y in run("silent")])
    rng = np.random.default_rng(c.SEED); swap = []
    for i, q in J: j = next(j for j in rng.integers(0, len(J), 200) if C[J[j][0]]["deployment"] != C[i]["deployment"]); swap.append((C[J[j][0]], J[j][1]))
    X = c.every([(folder, C[i], q, "swap", j, j) for j, (i, q) in enumerate(J)], swap=swap); u = np.array([P.mean(y) for y in X]); s1, s2 = np.nanmean(cut(quietly)), np.nanmean(u); ok6 = max(abs(s1), abs(s2)) <= .01
    say(f"6. A planted whale falls silent, others go on: {pct(s1)} ({np.isfinite(quietly).sum()} rows go on, {(quietly > P.CUT).mean():.0%} slower and {(quietly < -P.CUT).mean():.0%} faster by more than 6%). Clicks of another deployment behind the place: {pct(s2)} ({np.isfinite(u).sum()} numbers);", "passed" if ok6 else "MISSED")
    # 7: the same listeners with and without a new whale of long steps
    plain = np.array([P.mean(y) for y in c.every([(folder, C[i], q, "", 0, 0) for i, q in J])]); new = np.array([P.mean(y) for y in run("new", 1.5)]); q = np.isfinite(plain) & np.isfinite(new); say(f"7. A new whale begins .5 s after the place with steps 1.5 times as long: the numbers move by {pct((new - plain)[q].mean())} ({q.sum()} places; mean {pct(np.nanmean(plain))} without it, {pct(np.nanmean(new))} with it). No limit")
    a0, a1 = first(run("copy", 0.)), first(run("copy", 1.)); q = np.isfinite(a0) & np.isfinite(a1); move = (cut(a1[q]) - cut(a0[q])).mean(); say(f"8. A planted whale gets an echo: its reading moves by {pct(move)} ({q.sum()} whales);", "passed" if abs(move) <= .002 else "MISSED")
    say("9. Made-up studies, 4,000 each. Noise 1: drawn singly; 2: one encounter for call and places; 3: two encounters"); best = {}
    for noise in (1, 2, 3):
        S = studies(world, 100 + noise, 0., noise=noise); say(f"   noise {noise}, no slowing: p(D) <= .01 in {(S[:, 0] <= .01).mean():.1%}, strongest word {S[:, 1].mean():.1%}; 3% ruled out {(S[:, 2] < reads[3]).mean():.0%}, 1.5% {(S[:, 2] < reads[1.5]).mean():.0%}")
        for x in SIZES: S = studies(world, 110 + 10 * noise + int(x), reads[x], noise=noise); best[noise, x] = (S[:, 0] <= .01).mean(); say(f"     all slower by {x}%: p(D) <= .01 in {best[noise, x]:.0%}, strongest word {S[:, 1].mean():.0%}, that size wrongly ruled out {(S[:, 2] < reads[x]).mean():.1%}")
        for link in ("scattered", "half", "largest"): S = studies(world, 200 + 10 * noise + len(link), reads[3], link, noise); say(f"     3% on average, {link}: p(D) <= .01 in {(S[:, 0] <= .01).mean():.0%}, strongest word {S[:, 1].mean():.1%}")
    say("   ", "power as asked" if max(best[1, 3], best[2, 3]) >= .7 else "WEAK: the page has to call the count weak"); ok8 = abs(move) <= .002; closed = [s for s, t in (("drift", drift), ("world 4", false > .2), ("world 5", not ok5), ("world 6", not ok6), ("world 8", not ok8)) if t]
    say(f"THE COUNT MAY GO ON: {'yes' if ok1 and ok3 else 'NO'}. The strongest word is {'closed by ' + ', '.join(closed) if closed else 'open'}. READS: 1.5% {reads[1.5]:.5f}, 3% {reads[3]:.5f}, 6% {reads[6]:.5f}")
