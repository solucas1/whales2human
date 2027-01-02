#!/usr/bin/env python3
"""The gates of plan.md that read no call together with a line of its own encounter.

    python3 gates.py lines FOLDER     gate 1: pool blocks without marks
    python3 gates.py deep FOLDER      gates P and 1b: callers deep down with an echo of their own
    python3 gates.py rise FOLDER      rule 13 on the same pool blocks: a rising line stands for a whale that came up
    python3 gates.py spread FOLDER    gate S: voices of calls that no line of their recorder has; needs table.pkl of count.py. Whole lists only, no call meets its own encounter
"""
import glob, itertools, pathlib, sys
import numpy as np
from scipy.stats import spearmanr
from scipy.signal import sosfiltfilt
from scipy.ndimage import uniform_filter1d
import soundfile as sf
import match as M, voice as V


def lines(folder):
    S, D, A, N = [], [], [], [0, 0, 0]; sg = []
    for f in sorted(glob.glob(folder + "/*.npz")):
        _, _, T, P, Z = M.unit(f); O = []
        for m in T:
            k = P[:, 0] == m[0]; p, z = P[k][:, 1:], Z[k]; h = [j for j in np.array_split(np.argsort(p[:, 0], kind="stable"), 2)] if len(p) >= 2 * M.HALF else []
            for a in range(0, len(h)):
                x, u = M.line(z[h[a]]); _, r = M.line(z[h[a]], 2, 3); N[0] += 1; N[1] += u >= M.UNIQ; N[2] += r >= M.UNIQ; O.append((m[0], a, x, u, p[h[a], 0].min(), p[h[a], 0].max(), p[h[a], 1].mean(), p[h[a]]))
        O = [o for o in O if o[3] >= M.UNIQ]
        for a, b in itertools.combinations(O, 2):
            d = abs(a[2] - b[2])
            if a[0] == b[0]: S.append((d, abs(a[6] - b[6]), pathlib.Path(f).stem))
            elif min(a[5], b[5]) - max(a[4], b[4]) >= 30:
                lo, hi = max(a[4], b[4]), min(a[5], b[5]); e = [np.median(o[7][(o[7][:, 0] >= lo) & (o[7][:, 0] <= hi), 1]) for o in (a, b)]
                if abs(e[0] - e[1]) > 28: D.append((d, 0, pathlib.Path(f).stem))
    s, o = np.array([x[0] for x in S]), np.array([x[0] for x in D]); m = np.array([x[1] for x in S]); print(f"half lines {N[0]}, read {N[1] / N[0]:.2f}, at random times {N[2] / N[0]:.3f}")
    print(f"same line {len(s)} pairs, within .10 ms {(s <= M.LIKE).mean():.3f}; that moved {M.MOVE:.0f} ms or more {(m >= M.MOVE).sum()}, {(s[m >= M.MOVE] <= M.LIKE).mean():.3f}; Spearman of difference and way {spearmanr(s, m)[0]:+.2f}"); print(f"two lines at once {len(o)} pairs, {(o <= M.LIKE).mean():.3f}")
    for u in sorted({x[2] for x in S + D}): a = [x[0] <= M.LIKE for x in S if x[2] == u]; b = [x[0] <= M.LIKE for x in D if x[2] == u]; print("  ", u, len(a), f"{np.mean(a) if a else np.nan:.2f}", len(b), f"{np.mean(b) if b else np.nan:.2f}")


def sound(f):
    z = np.load(f.with_suffix(".npz")); y, _ = sf.read(f, dtype="float32"); y = sosfiltfilt(V.HIGH, y).astype("f4"); e = uniform_filter1d(np.square(y), V.STEP)[::V.STEP]; S = V.Sound.__new__(V.Sound); S.p = [dict(c=float(z["t0"]), y=y, e=10 * np.log10(e + 1e-14), t=z["t"], s=z["s"], end=float(z["t0"]) + len(y) / V.FS)]; return S


def near(S, t, d):
    """sign of the surface echo about d ms after the click at t: the same measure as in the rule, best within .5 ms"""
    p = S.p[0]; i = int(round((t - p["c"]) * V.FS)); h = V.FS // 2000; a = p["y"][i - h:i + h + 1]; j = i + int(d / 1e3 * V.FS); r = int(.5e-3 * V.FS); q = [(a * p["y"][j + k - h:j + k + h + 1]).sum() for k in range(-r, r + 1)]; return q[int(np.argmax(np.abs(q)))] > 0


def deep(folder):
    import deep as E, datetime
    O = []; rng = np.random.default_rng(3); VS, ES = [], []; R = E.calls(); C = {}
    at = lambda r: datetime.datetime.strptime(r["file"], "%Y%m%d_%H%M%S").timestamp() + r["start"]; R.sort(key=at); n = 0; last = None
    for r in R:
        f = pathlib.Path(folder) / (r["key"].replace("@", "_") + ".flac")
        if last is not None and at(r) - last > 6 * 3600: n += 1
        last = at(r); S = sound(f); T = r["start"] + np.r_[0, np.cumsum(r["gaps"])]; W = [S.cut(u) for u in (S.peak(t) for t in T) if u is not None]; W = np.array([w for w in W if w is not None and len(w) == V.A + V.B]); t, _ = S.clicks(r["start"] - 47, r["start"] + 47); t = t[np.abs(t[:, None] - T).min(1) > .02] if len(t) else t; o = []
        for x in t:
            q = S.echo(x, r["ms"])
            if q and q[1] >= V.SHARP: o.append((x, q[0]))
        o = np.array(o).reshape(-1, 2)
        if len(o): m = o[np.argmax([(abs(o[:, 1] - v) <= .5).sum() for v in o[:, 1]]), 1]; o = o[abs(o[:, 1] - m) <= 1.]
        if len(W) < 4: continue
        x, u = M.row(W); b = M.sign(W, x); Z = []
        for a, d in o:
            q = [V.spectra(S, [v])[:, V.BAND] for v in (a, a + d / 1e3)]
            if all(len(v) for v in q): Z.append(np.concatenate(q))
        y, k = M.line(np.array(Z)) if len(Z) >= M.HALF else (np.nan, 0.)
        if k >= M.UNIQ:
            j = rng.permutation(len(o))[:20]; c = [S.cut(S.peak(o[i, 0])) for i in j]; VS.append(M.sign(np.array([v for v in c if v is not None and len(v) == V.A + V.B]), y)); ES.append(np.mean([near(S, S.peak(o[i, 0]), o[i, 1]) for i in j]) < .5)
        O.append((n, x, u, b, y, k, r["ms"]))
    O = np.array(O); print(f"{len(O)} deep calls in {len(set(O[:, 0]))} encounters; call read {(O[:, 2] >= M.UNIQ).mean():.2f}, own line read {(O[:, 5] >= M.UNIQ).mean():.2f}"); print(f"gate P, lines: sign at the voice positive in {np.mean(np.array(VS) > 0):.2f} of {len(VS)}; surface echo upside down in {np.mean(ES):.2f}")
    for lim in (1.3, 1.4, 1.5):
        both = (O[:, 2] >= lim) & (O[:, 5] >= lim); d = abs(O[:, 1] - O[:, 4]) <= M.LIKE; print(f"uniq {lim}: both read {both.sum()}, of these the call's sign is positive where it matches {np.mean(O[both & d, 3] > 0):.2f} ({(both & d).sum()}), where not {np.mean(O[both & ~d, 3] > 0):.2f} ({(both & ~d).sum()})")
        for g in (False, True):
            k = both & ((O[:, 3] > 0) | (not g)); u = sorted(set(O[k, 0])); st = [abs(O[i, 1] - O[j, 4]) <= M.LIKE for i in np.flatnonzero(k) for j in np.flatnonzero(k) if O[i, 0] != O[j, 0]]; print(f"   {'with' if g else 'without'} the guard: {k.sum()} calls of {len(u)} encounters, match {d[k].mean():.2f}, by encounter {np.mean([d[k & (O[:, 0] == v)].mean() for v in u]):.2f}, strangers {np.mean(st):.2f}")
    with open(pathlib.Path(__file__).parent / "deep-read.csv", "w") as f: f.write("encounter,call_voice,call_uniq,sign,line_voice,line_uniq,delay\n" + "".join(",".join(f"{v:.3f}" for v in o) + "\n" for o in O))


def rise(folder):
    o = [[], []]; n = 0
    for f in sorted(glob.glob(folder + "/*.npz")):
        _, _, T, P, Z = M.unit(f); L = []
        for m in T:
            k = P[:, 0] == m[0]; x = M.chain(P[k][:, 1:], Z[k], M.UNIQ, 0.)[0] if k.any() else None
            if x is not None and abs(m[4] - m[3]) >= M.MOVE: L.append((m[1], m[2], m[3], m[4], x))
        for r in L:                                              # every readable line that rises and ends at 40 ms or less
            if r[3] > r[2] or r[3] > 40: continue
            n += 1
            for s in L:
                w = s[0] - r[1]
                if s[3] > s[2]: [o[i].append(abs(s[4] - r[4]) <= M.LIKE) for i, (a, b) in enumerate((M.AFTER, M.CONTROL[1])) if a <= w <= b]
    print(f"rule 13: {n} readable lines that rise to 40 ms or less; lines that sink 6 to 18 min later match {sum(o[0])} of {len(o[0])}, 26 to 46 min later {sum(o[1])} of {len(o[1])}")


def spread(folder):
    import pickle
    T = pickle.load(open(folder + "/table.pkl", "rb")); D = np.genfromtxt(pathlib.Path(__file__).parent / "deep-read.csv", delimiter=",", skip_header=1); out = []; al = []
    for d in sorted({e["rec"] for e in T}):
        x = [l["voice"][1.5, False] for e in T if e["rec"] == d for l in e["lines"] if l["voice"][1.5, False] is not None]; v = [a for e in T if e["rec"] == d and e["what"] != "struck" for a in e["voices"][1.5, "none"]]; al += x
        if len(x) >= 20: a, b = np.percentile(x, [2.5, 97.5]); out += [not a <= q <= b for q in v]; print(f"   {d}: lines {len(x)}, middle 95% {a:.2f} to {b:.2f} ms; voices of calls {len(v)}, outside {sum(not a <= q <= b for q in v)}")
    a, b = np.percentile(al, [2.5, 97.5]); q = D[D[:, 2] >= M.UNIQ, 1]; z = np.mean((q < a) | (q > b)); print(f"gate S: voices of calls outside the lines of their recorder {np.mean(out):.2f} of {len(out)}, deep callers outside all lines {z:.2f} of {len(q)}")


if __name__ == "__main__": dict(lines=lines, deep=deep, rise=rise, spread=spread)[sys.argv[1]](sys.argv[2])
