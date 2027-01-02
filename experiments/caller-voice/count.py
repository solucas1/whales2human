#!/usr/bin/env python3
"""Does the caller carry the sinking line? plan.md, gates 2 and 3 and the count.

    python3 count.py yield JOBS FOLDER     how many cases can be read; no voice of a call meets a line
    python3 count.py power JOBS FOLDER     made-up worlds on the real numbers of lines
    python3 count.py dry JOBS FOLDER       the whole count with the voices of every call dealt to another encounter
    python3 count.py open JOBS FOLDER      the count
"""
import csv, pathlib, pickle, sys
import numpy as np
import match as M, chains as C
DRAWS = 10000
DEEP = np.genfromtxt(pathlib.Path(__file__).parent / "deep-read.csv", delimiter=",", skip_header=1); DEEP = DEEP[(DEEP[:, 2] >= M.UNIQ) & (DEEP[:, 5] >= M.UNIQ)]; OWN = [(abs(DEEP[DEEP[:, 0] == e][:, 1] - DEEP[DEEP[:, 0] == e][:, 4]) <= M.LIKE).astype(float) for e in np.unique(DEEP[:, 0])]
SELF = float(np.concatenate(OWN).mean())                         # gate 1b: calls of deep whales against their own line


def table(jobs, folder):
    """one entry for each encounter: voices of the call for three limits of uniq and both guards, every line with its voice"""
    f = pathlib.Path(folder) / "table.pkl"; J = list(csv.DictReader(open(jobs))); have = [r for r in J if (pathlib.Path(folder) / f"{r['unit']}.npz").exists()]
    if f.exists() and len(T := pickle.load(open(f, "rb"))) == len(have): return T, len(J)
    U = C.units(); T = []
    for r in have:
        R, W, L, P, Z = M.unit(pathlib.Path(folder) / f"{r['unit']}.npz"); e = dict(unit=r["unit"], what=r["what"], rec=U[r["unit"]]["rec"], clock=U[r["unit"]]["zero"] + float(r["at"]), voices={}, lines=[])
        for q in (1.3, 1.4, 1.5):
            for g in ("twice", "none"): e["voices"][q, g] = M.call(R, W, q, g)[0]
        for m in L:
            k = P[:, 0] == m[0]; j = k & (P[:, 2] >= 40); v = {(q, b): M.chain(P[k][:, 1:], Z[k], q, M.MOVE if b else 0.) for q in (1.3, 1.4, 1.5) for b in (True, False)}; v["far"] = M.chain(P[j][:, 1:], Z[j], M.UNIQ, 0.); e["lines"].append(dict(kind=M.kind(m), first=m[1], last=m[2], low=m[3], high=m[4], clicks=int(k.sum()), voice={a: b[0] for a, b in v.items()}, why=v[1.5, True][1]))
        T.append(e)
    pickle.dump(T, open(f, "wb")); return T, len(J)


def cases(T, what=("old", "fresh"), q=1.5, guard="none", move=False, far=False):
    o = []
    for e in T:
        if e["what"] not in what or not e["voices"][q, guard]: continue
        key = "far" if far else (q, move); g = lambda k: np.array([l["voice"][key] for l in e["lines"] if l["kind"] == k and l["voice"][key] is not None]); o.append(dict(unit=e["unit"], rec=e["rec"], clock=e["clock"], v=np.array(e["voices"][q, guard]), a=g("after"), c=g("control")))
    return o


def hit(x, v, like): return (np.abs(x[:, None] - v) <= like).any(1).astype(float) if len(x) else np.zeros(0)


def number(Q, seed=5, like=M.LIKE):
    """m - o with its limits: m the mean of the encounters, o pooled over all control lines"""
    A = [hit(q["a"], q["v"], like) for q in Q]; B = [hit(q["c"], q["v"], like) for q in Q]; n = np.array([len(a) > 0 for a in A], float); m = np.array([a.mean() if len(a) else 0. for a in A]); b = np.array([x.sum() for x in B]); k = np.array([len(x) for x in B], float); g = np.random.default_rng(seed); w = g.multinomial(len(Q), np.full(len(Q), 1 / len(Q)), DRAWS).astype(float) if len(Q) else np.zeros((DRAWS, 0))
    O = w @ b / np.maximum(w @ k, 1); D = w @ m / np.maximum(w @ n, 1) - O; mm = m.sum() / max(n.sum(), 1); oo = b.sum() / max(k.sum(), 1); return dict(n=int(n.sum()), lines=int(sum(map(len, A))), controls=int(k.sum()), m=mm, o=oo, d=mm - oo, lo=np.percentile(D, 2.5), hi=np.percentile(D, 97.5), all=D, oall=O, parts=m[n > 0])


def flip(r):
    """chance of a mean as high if every encounter's excess had its sign by lot"""
    x = r["parts"] - r["o"]; g = np.random.default_rng(6); s = g.choice([-1, 1], (DRAWS, len(x))); return float((1 + ((s * x).mean(1) >= x.mean() - 1e-12).sum()) / (DRAWS + 1))


def verdict(r, r13): return "the source of the call is among the whales that sink" if r["lo"] > 0 and r13["d"] > 0 and (r["n"] >= 30 or flip(r) <= .025) else "undecided"


def show(name, r): print(f"{name}: {r['n']} encounters with {r['lines']} sinking lines, {r['controls']} control lines; match {r['m']:.3f} against {r['o']:.3f}, difference {r['d']:+.3f} ({r['lo']:+.3f} to {r['hi']:+.3f})")


def yields(T, total):
    print(f"{len(T)} of {total} encounters read")
    for w in (("old",), ("fresh",), ("struck",), ("old", "fresh")):
        E = [e for e in T if e["what"] in w]; L = [l for e in E for l in e["lines"]]; print(f"{'+'.join(w)}: {len(E)} encounters, voice of the call " + ", ".join(f"uniq {q} {g} {sum(bool(e['voices'][q, g]) for e in E)}" for q in (1.3, 1.5) for g in ("twice", "none")))
        for k in ("after", "control"): x = [l for l in L if l["kind"] == k]; print(f"   {k} lines {len(x)}: " + ", ".join(f"{y or 'read'} {sum(l['why'] == y for l in x)}" for y in ("", "few clicks", "not clear", "halves differ", "does not move")) + f"; with the last rule left out {sum(l['voice'][1.5, False] is not None for l in x)}")
        for g in ("twice", "none"):
            for mv in (True, False): Q = cases(E, w, 1.5, g, mv); print(f"   guard {g}, line must move {mv}: n {sum(len(q['a']) > 0 for q in Q)}, controls {sum(len(q['c']) for q in Q)}, without voice of the call n {sum(any(l['kind'] == 'after' and l['voice'][1.5, mv] is not None for l in e['lines']) for e in E)}")


WORLDS = (                                                       # name, share of the caller among after-call lines, its share among control lines, chance that another whale matches, how uneven that is between encounters, share of encounters whose call voice is false
    ("caller half", .5, .1, .15, 4., 0.), ("caller .3", .3, .1, .15, 4., 0.), ("caller .7", .7, .1, .15, 4., 0.), ("caller half, a third of the call voices false", .5, .1, .15, 4., .33), ("caller half, companions more alike", .5, .1, .27, 2., 0.), ("caller half, and a fifth of the other lines", .5, .2, .15, 4., 0.),
    ("caller half, one recorder has a third of the cases", .5, .1, "one", 4., 0.), ("caller half, only loud whales read: every second call and line lost", .5, .1, "loud", 4., 0.),
    ("caller half, companions as alike as gate 1 found", .5, .1, .41, 4., 0.), ("the same, a third of the call voices false", .5, .1, .41, 4., .33), ("caller .7, companions as alike as gate 1 found", .7, .1, .41, 4., 0.), ("another whale, companions as alike as gate 1 found", 0., 0., .41, 4., 0.),
    ("another whale, one recorder has a third of the cases", 0., 0., "one", 4., 0.), ("another whale", 0., 0., .15, 4., 0.), ("another whale, companions more alike", 0., 0., .27, 2., 0.), ("another whale, caller at other times too", .1, .1, .15, 4., 0.), ("another whale, a third of the groups of one size", 0., 0., None, None, 0.), ("whole group of 4, the caller no more than the others", .25, .25, .15, 4., 0.))


def world(Q, w, g):
    _, pa, pc, o, even, false = w; o_ = []; kind = o; one = g.beta(.15 * even, .85 * even) if even else 0.; o = .15 if kind in ("one", "loud") else o; Q = [q for q in Q if g.random() < .5] if kind == "loud" else Q
    for i, q in enumerate(Q):
        e = one if kind == "one" and i % 3 == 0 else (.5 if g.random() < 1 / 3 else .1) if o is None else g.beta(o * even, (1 - o) * even); bad = g.random() < false; f = lambda n, p: (g.random(n) < np.where((g.random(n) < p) & (not bad), SELF, e)).astype(float); o_.append((f(len(q["a"]), pa), f(len(q["c"]), pc)))
    return o_


def quick(X, g, draws=400):
    n = np.array([len(a) > 0 for a, _ in X], float); m = np.array([a.mean() if len(a) else 0. for a, _ in X]); b = np.array([c.sum() for _, c in X]); k = np.array([len(c) for _, c in X], float); w = g.multinomial(len(X), np.full(len(X), 1 / len(X)), draws).astype(float); D = w @ m / np.maximum(w @ n, 1) - w @ b / np.maximum(w @ k, 1); o = b.sum() / max(k.sum(), 1); return dict(n=int(n.sum()), lo=np.percentile(D, 2.5), d=m.sum() / n.sum() - o, o=o, parts=m[n > 0])


def power(T, rounds=2000):
    Q = [q for q in cases(T) if len(q["a"]) or len(q["c"])]; print(f"{sum(len(q['a']) > 0 for q in Q)} encounters with a sinking line, {sum(len(q['c']) for q in Q)} control lines; a caller matches its own line in {SELF:.2f}")
    for w in WORLDS:
        g = np.random.default_rng(11); y = 0
        for _ in range(rounds): r = quick(world(Q, w, g), g); y += r["lo"] > 0 and (r["n"] >= 30 or flip_quick(r, g) <= .025)
        print(f"   {w[0]}: the verdict falls in {y / rounds:.1%}")


def flip_quick(r, g): x = r["parts"] - r["o"]; s = g.choice([-1, 1], (1000, len(x))); return (1 + ((s * x).mean(1) >= x.mean() - 1e-12).sum()) / 1001


def count(T, deal=False):
    if deal:                                                     # the voices of every call go to another encounter, those of all three limits and guards together
        g = np.random.default_rng(9); T = [dict(e) for e in T]; V_ = [e["voices"] for e in T]; k = g.permutation(len(T)); [e.update(voices=V_[k[(list(k).index(i) + 1) % len(k)]]) for i, e in enumerate(T)]; print("DRY RUN, voices dealt to other encounters")
    P = lambda *a, **b: [q for q in cases(T, *a, **b) if len(q["a"]) or len(q["c"])]; Q = P(); r, r13 = number(Q), number(P(q=1.3)); show("PRIMARY, old and fresh calls", r)
    print(f"   sign-flip chance over encounters {flip(r):.4f}; at uniq 1.3 the difference is {r13['d']:+.3f}\nVERDICT: {verdict(r, r13)}")
    g = np.random.default_rng(8); h = g.multinomial(len(OWN), np.full(len(OWN), 1 / len(OWN)), DRAWS); sc = h @ np.array([x.sum() for x in OWN]) / (h @ np.array([len(x) for x in OWN])); pi = r["all"] / np.maximum(sc - r["oall"], .05); print(f"share of the caller among the sinking lines, rather too low than too high, with {SELF:.2f} for a caller against its own line: {r['d'] / (SELF - r['o']):.2f} ({np.percentile(pi, 2.5):.2f} to {np.percentile(pi, 97.5):.2f})")
    print("WITHOUT A VOTE"); [show(f"   {n}", number(P(w))) for n, w in (("old calls", ("old",)), ("fresh calls", ("fresh",)), ("marks struck out by both readers", ("struck",)))]
    [show(f"   uniq {q}", number(P(q=q))) for q in (1.3, 1.4)]; [show(f"   within {t:.2f} ms", number(Q, like=t)) for t in (.05, .15)]; show("   the plan as first frozen: voice of the call comes back, line moves", number(P(guard="twice", move=True))); show("   only: voice of the call comes back", number(P(guard="twice"))); show("   only: line moves between its halves", number(P(move=True))); show("   clicks with 40 ms of delay or more only", number(P(far=True)))
    for n, f in (("control lines before the call only", lambda l: l["first"] < 0), ("control lines after it only", lambda l: l["first"] > 0), ("control lines that begin at 60 ms or less only", lambda l: l["low"] <= 60), ("control lines that sink only", lambda l: l["high"] > l["low"])):
        show(f"   {n}", number([q for q in cases([e | dict(lines=[l for l in e["lines"] if l["kind"] == "after" or f(l)]) for e in T]) if len(q["a"]) or len(q["c"])]))
    for n, i in (("the sinking line with the earliest echo only", lambda e: min(l["low"] for l in e)), ("the longest sinking line only", None)):
        N = []
        for e in T:
            a = [l for l in e["lines"] if l["kind"] == "after" and l["voice"][1.5, False] is not None]; b = [] if not a else [min(a, key=lambda l: l["low"]) if i else max(a, key=lambda l: l["last"] - l["first"])]; N.append(e | dict(lines=[l for l in e["lines"] if l["kind"] != "after"] + b))
        show(f"   {n}", number([q for q in cases(N) if len(q["a"]) or len(q["c"])]))
    for d in sorted({q["rec"] for q in Q}): x = number([q for q in Q if q["rec"] != d]); print(f"   without {d}: {x['d']:+.3f} ({x['lo']:+.3f} to {x['hi']:+.3f}), {x['n']} encounters")
    show("   the recorder 2,200 m deep only (dep03_s1)", number([q for q in Q if q["rec"] == "dep03_s1"]))
    k = sorted(range(len(Q)), key=lambda i: -len(Q[i]["a"]) - len(Q[i]["c"]))[5:]; show("   without the five encounters with most lines", number([Q[i] for i in k]))
    S = [[], []]
    for q in Q:                                                  # strangers: lines of this encounter against calls of others of the recorder's place
        for p in Q:
            h = abs((q["clock"] - p["clock"]) / 3600) % 24; d = abs(q["clock"] - p["clock"]) / 86400
            if p is not q and q["rec"] == p["rec"] and 1 <= d <= 60 and min(h, 24 - h) <= 4: S[0] += list(hit(q["a"], p["v"], M.LIKE)); S[1] += list(hit(q["c"], p["v"], M.LIKE))
    print(f"   strangers, calls of other days at the recorder: sinking lines {np.mean(S[0]):.3f} of {len(S[0])}, control lines {np.mean(S[1]):.3f} of {len(S[1])}" if S[0] and S[1] else "   no strangers")
    if not deal:
        with open(pathlib.Path(__file__).parent / "cases.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow("unit recorder clock call_voices sinking_voices control_voices".split()); W.writerows([q["unit"], q["rec"], round(q["clock"], 1), *(" ".join(f"{x:.3f}" for x in q[k]) for k in "vac")] for q in Q)


if __name__ == "__main__":
    mode, jobs, folder = sys.argv[1:4]; T, total = table(jobs, folder)
    if mode == "yield": yields(T, total)
    elif mode == "power": power(T)
    else: count(T, mode == "dry")
