"""T-5632: where does the shift of thinned cues with aligned hunts (W1) come from?

  python3 -I first_run.py FOLDER_experiments_OF_5632

The records, hunts, mappings and score are those of the second program of T-5605, as recount.py of #5632 takes them.
New: the cues are split by whether their run is the first one of its hunt and by the minute of the listener's hunt on which
they land, and each cue is compared with the same minute of the listener's OTHER hunts, where nothing was heard either.
Mean: over all possible draws of a stranger, equal weight for each of the 29 listeners. Rate: t-test over 50,000 studies, own seed.
"""
import contextlib, io, math, sys
from pathlib import Path
import numpy as np
from scipy.stats import t as student

f = Path(sys.argv[1]) / "tag-onset-bench" / "recount.py"; text = f.read_text(); ns = {"__file__": str(f)}
with contextlib.redirect_stdout(io.StringIO()): exec(text[:text.index("rng = np.random.default_rng")], ns)
tags, enc, qual, W = ns["tags"], ns["enc"], ns["qual"], ns["W"]
pool = {lis: [s for s in qual if s not in grp] for lis, grp in enc}
N = 50000


def deltas(L, c): return ns["scores"](L, c)[0]


def inside(L, c): return c - W >= L["g0"] and c + W <= L["g1"]


def mapped(L, S):
    """(listener second, hunt number, seconds since that hunt of the listener began) for W1, in time order."""
    out = []
    for a, s, k in S["cues"]:
        if k < len(L["hunts"]):
            x, y = S["hunts"][k]; lx, ly = L["hunts"][k]
            c = math.floor(lx + (a - x) / (y - x) * (ly - lx) + .5)
            if inside(L, c): out.append((c, k, c - lx))
    return sorted(out)


def first_cues(m, gap):
    """Of each run its first cue: second, hunt, seconds since the hunt began, is this the first run of its hunt?"""
    out, seen, last = [], set(), None
    for c, k, u in m:
        if last is None or c - last > gap: out.append((c, k, u, k not in seen))
        seen.add(k); last = c
    return out


def matched(L, k, u):
    """Mean score at the same second since the start in the listener's other hunts that last so long, or None."""
    c = [math.floor(x + u + .5) for j, (x, y) in enumerate(L["hunts"]) if j != k and x + u <= y]
    c = [q for q in c if inside(L, q)]
    return deltas(L, c).mean() if c else None


def study(values):
    """values: for (listener, stranger) a list of scores. Returns cues a study, mean, rate of p <= .05 in percent."""
    n = sum(np.mean([len(values[lis, s]) for s in pool[lis]]) for lis, _ in enc)
    v = [np.array([np.mean(values[lis, s]) if len(values[lis, s]) else np.nan for s in pool[lis]]) for lis, _ in enc]
    rng = np.random.default_rng(20270102)
    D = np.stack([x[rng.integers(len(x), size=N)] for x in v], 1)
    k = (~np.isnan(D)).sum(1); m, sd = np.nanmean(D, 1), np.nanstd(D, 1, ddof=1)
    p = 2 * student.sf(np.abs(m) / (sd / np.sqrt(k)), k - 1)
    return n, np.mean([np.nanmean(x) for x in v if not np.isnan(x).all()]), 100 * np.mean(p <= .05)


say = lambda name, v: print(f"{name} | %.1f | %+.4f | %.1f%%" % study(v), flush=True)
M = {(lis, s): mapped(tags[lis], tags[s]) for lis, _ in enc for s in pool[lis]}
F = {k: first_cues(m, 240) for k, m in M.items()}
score = lambda src, keep: {k: list(deltas(tags[k[0]], [q[0] for q in v if keep(q)])) for k, v in src.items()}
print("cue list, 29 encounters | cues a study | mean score | t-test p <= .05")
say("W1, all cues", score(M, lambda q: True))
say("W1, first cues of runs (240 s)", score(F, lambda q: True))
say("   of the first run of each hunt", score(F, lambda q: q[3]))
say("   of later runs", score(F, lambda q: not q[3]))
say("W1, first cues of runs (120 s)", score({k: first_cues(m, 120) for k, m in M.items()}, lambda q: True))
for a, b in ((0, 2), (2, 8), (8, 20), (20, 1e9)):
    for who, g in (("first runs", True), ("later runs", False)):
        if (a, g) in ((0, False), (2, False)): continue
        say(f"   {who} that land {a} to {b if b < 1e9 else 'the end'} min after the listener's hunt began", score(F, lambda q: q[3] == g and a * 60 <= q[2] < b * 60))
share = lambda src: np.mean([120 <= q[2] < 480 for v in src.values() for q in v])
print(f"land 2 to 8 min after the start: {share(M):.0%} of all cues, {share(F):.0%} of first cues")

print("\ncue minus the same minute of the listener's other hunts (cues that have such a minute)")
for name, keep in (("first cues (240 s)", lambda q: True), ("   of the first run of each hunt", lambda q: q[3]), ("   of later runs", lambda q: not q[3])):
    cue, other, diff = {}, {}, {}
    for (lis, s), v in F.items():
        got = [(float(deltas(tags[lis], [q[0]])[0]), c) for q in v if keep(q) and (c := matched(tags[lis], q[1], q[2])) is not None]
        cue[lis, s], other[lis, s], diff[lis, s] = [a for a, b in got], [b for a, b in got], [a - b for a, b in got]
    say(name + ", cue", cue); say(name + ", other hunts", other); say(name + ", difference", diff)

print("\nby the clock (W0)")
by = {True: {}, False: {}}
for lis, _ in enc:
    for s in pool[lis]:
        L, S = tags[lis], tags[s]; q = [(float(np.float64(c)), 0) for c in ns["w0"](L, S)]
        start = {}
        for a, sec, k in S["cues"]: start.setdefault(k, sec % 86400)
        first = {v for v in start.values()}
        c = [int(x) for x, _ in q if inside(L, x)]
        by[True][lis, s] = list(deltas(L, [x for x in c if x % 86400 in first]))
say("W0, the first buzz of each hunt of the stranger", by[True])

print("\nthe listener alone: every fifth second of its own hunts, mean score by minutes since the hunt began")
E = [0, 2, 4, 6, 8, 10, 15, 20, 30, 60, 1e9]
for a, b in zip(E, E[1:]):
    per = [deltas(tags[lis], c) for lis, _ in enc if (c := [t for x, y in tags[lis]["hunts"] for t in range(math.ceil(x), math.floor(y) + 1, 5) if a * 60 <= t - x < b * 60])]
    print(f"{a} to {b if b < 1e9 else 'the end'} min: {np.mean([p.mean() for p in per if len(p)]):+.4f}")
