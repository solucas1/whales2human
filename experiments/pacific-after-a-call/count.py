#!/usr/bin/env python3
"""Do hunting whales click more slowly after another whale's call? Seabed recorders of the Pacific. plan.md gives every rule in words.

    python3 count.py draw                  the calls that begin a bout and can be read: calls.csv
    python3 count.py before FOLDER         clicks up to the first click of each call, never beyond
    python3 count.py listeners FOLDER      who clicks evenly when a call begins: listeners.csv
    python3 count.py places FOLDER         clicks at three quiet places further back
    python3 count.py cards FOLDER OUT      pictures of the calls with a listener for the blind look, up to .6 s after the last click
    python3 count.py worlds FOLDER         the worlds that must pass before the count: worlds.txt
    python3 count.py after FOLDER          reads the calls that passed the look and 17 s more (only when the plan is public and the worlds have passed)
    python3 count.py score FOLDER          the count: rows.csv and the words
    python3 count.py again                 the same words from rows.csv alone

Rules 2 to 8a are those of T-4480 by @sergey-nechaev: locked.py is their pace.py at 642ac7de6, unchanged. Needs numpy, numba, scipy, soundfile, matplotlib. FOLDER is outside the repository.
"""
import calendar, collections, csv, hashlib, pathlib, sys
from multiprocessing import Pool
import numpy as np
from numba import njit

HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / "deep-callers")]
import whale, locked as P

PINS = {HERE / "locked.py": "dbe302ee3f780ae542f4ddd300b143f4a8ae8ae2422c754808255f533d59519c", HERE.parent / "deep-callers/whale.py": "f983baa11588852fe565d6deb98308fb17a658685b81ca996078a1595efcacbb"}
for f, pin in PINS.items(): assert hashlib.sha256(f.read_bytes()).hexdigest() == pin, f"{f.name} is another version than the one of this study"
SEED, JOBS, CAP, BACK, STAY = 2812, 4, 5, (2, 3, 4), 7 * 86400      # the lot; processes; calls that weigh in an encounter at most; quiet places; s, encounters closer than this are one visit
FEWEST = (20, 100)                                                  # encounters and calls after the blind look; with fewer there is no count
LESS = P.LESS


@njit
def _right(y, w):
    """The running sum of the click finder in 64 bits (T-3248)."""
    n = len(y); e = np.empty(n, np.float32); s = 0.; f = 1. / w
    for i in range(n + w // 2):
        if i < n: s += float(y[i]) * float(y[i])
        if i >= w: s -= float(y[i - w]) * float(y[i - w])
        if i >= w // 2: e[i - w // 2] = max(s * f, 1e-20)
    return e


def table(name):
    with open(HERE / name, newline="") as f: return list(csv.DictReader(f))


def known():
    o = collections.defaultdict(dict)
    for r in table("known.csv"): t = float(r["start"]); o[r["deployment"], r["file"]][f"{t:.4f}"] = np.r_[t, t + np.cumsum([float(g) for g in r["gaps"].split()]) / 1e3]
    return o


whale._energy = _right; P.HERE, P.finder, P.known = HERE, (lambda: whale), known


# ---------------------------------------------------------------- the calls
def _head(a):
    """Length of a recording and the seconds at which its recorder had rested (as deep-callers/rests.py)."""
    d, f, name = a; b = whale.fetch(name, 0, 8000); i = b.index(b"harp") + 8; o, p = [], 0
    for k in range(i + 56, i + 56 + 32 * int.from_bytes(b[i + 36:i + 38], "little"), 32): y, mo, dd, h, m, s = b[k:k + 6]; o.append((p / 2 / whale.FS, calendar.timegm((2000 + y, mo, dd, h, m, s)) + int.from_bytes(b[k + 6:k + 8], "little") / 1e3)); p += int.from_bytes(b[k + 12:k + 16], "little")
    o = np.array(o); return d, f, whale.length(name), [float(x) for x in o[1:, 0][np.abs(np.diff(o[:, 1]) - np.diff(o[:, 0])) > .05]]


def draw():
    B = [r for r in table("openings.csv") if r["ok"] == "1" and r["deployment"] != "wat_bp_02"]; N = {(d, whale.stamp(n)): (n, z, m) for d in sorted({r["deployment"] for r in B}) for n, z, m in whale.recordings(d)}; K = sorted({(r["deployment"], r["call"].split("@")[0]) for r in B})
    with Pool(8) as p: H = {(d, f): (L, j) for d, f, L, j in p.imap_unordered(_head, [(*k, N[k][0]) for k in K])}
    why, o = collections.Counter(), []
    for r in B:
        k = r["deployment"], r["call"].split("@")[0]; L, j = H[k]; a, b = float(r["first"]), float(r["last"])
        if a < 40 or b > L - 20: why["edge of a file"] += 1; continue
        if any(a - 33 - (b - a) < x < b + 17.5 for x in j): why["rest of the recorder"] += 1; continue
        r["file"], r["bytes"], r["md5"] = N[k]; r["rests"] = " ".join(f"{x:.1f}" for x in j if a - 100 < x < a); o.append(r)
    o.sort(key=lambda r: (int(r["encounter"]), r["deployment"], r["call"])); P.write("calls.csv", o); print(f"{len(B)} calls that begin a bout; left out: {dict(why)}; left {len(o)} in {len({r['encounter'] for r in o})} encounters")


def before(folder): P.fetch(folder, "before", JOBS)


def listeners(folder):
    C = P.calls()
    with Pool(JOBS, P.begin) as pool: Y = pool.map(P.hear, [(folder, r) for r in C], chunksize=4)
    P.write("listeners.csv", [dict(encounter=r["encounter"], deployment=r["deployment"], call=r["call"], listener=i, steps=o["steps"], pace_s=f"{np.exp(o['pace']):.4f}", rough=f"{o['rough']:.3f}", silent_s=f"{o['silent']:.3f}", worth=f"{o['worth']:.2f}", level_db=f"{o['level']:.1f}") for r, y in zip(C, Y) for i, o in enumerate(y)])
    print(f"{sum(map(len, Y))} listeners at {sum(map(bool, Y))} of {len(C)} calls, {len({r['encounter'] for r, y in zip(C, Y) if y})} encounters")


# ---------------------------------------------------------------- quiet places
def span(r, k):
    """Seconds of the file that place k needs."""
    c0, c1, d = float(r["first"]), float(r["last"]), k * P.back(r); return c0 - d - P.WINDOW - P.EDGE, c1 - d + P.WAIT + P.WINDOW + P.EDGE


def there(r): return [k for k in BACK if span(r, k)[0] >= 2 and not any(span(r, k)[0] - 2 < float(x) < span(r, k)[1] + 2 for x in r["rests"].split())]


def _far(a):
    r, folder = a; name = P.store(folder, r, "far"); K = there(r)
    if name.exists() or not K: return 0
    x0, x1 = span(r, max(K))[0] - 1.5, span(r, min(K))[1] + 1.5; x, t0 = whale.sound(r["file"], int(r["bytes"]), max(0, x0), x1); assert x1 < float(r["first"])
    z = whale.clicks(x[:int((x1 - t0) * whale.FS)]); t = z["t"] + t0; tmp = name.with_name(name.name + ".part.npz"); np.savez_compressed(tmp, t=t, s=z["s"], w=z["w"]); tmp.rename(name); return 1


def places(folder):
    C = P.calls()
    with Pool(JOBS) as pool: n = sum(pool.imap_unordered(_far, [(r, folder) for r in C]))
    print(f"{n} stretches read now; places to be had: {dict(collections.Counter(k for r in C for k in there(r)))}")


def around(folder, r, k):
    """Clicks around the call (k = 0), the place of T-4480 half a minute earlier (1) or a quiet place (2 to 4). Clicks of known calls are struck, moved back by as much."""
    if k < 2: return P.clicks(folder, r, "none" if k else "call")
    z = np.load(P.store(folder, r, "far")); d = k * P.back(r); t, s, W = z["t"], z["s"], z["w"]; q = P.strike(t, np.concatenate([x - d for x in P.KNOWN[0][r["deployment"], r["call"].split("@")[0]].values()])); return t[q], s[q], W[q], float(r["first"]) - d, float(r["last"]) - d


def number(a):
    """The change of each listener at a call or place. what: '' as it is, 'faint' by so many dB, 'shake', 'whale' by a factor, 'silent' (a planted whale that stops), 'swap' (the clicks behind the place from another deployment), 'new' (a whale with long steps begins), 'copy' (the planted whale has an echo)."""
    folder, r, k, what, much, seed = a; t, s, W, c0, c1 = around(folder, r, k); rng = np.random.default_rng([SEED, seed]); m = None
    if what == "faint": t, s, W = P.faint(t, s, W, c1, much)
    if what == "shake": t, s, W, m = P.shake(rng, t, s, W, c1)
    if what in ("whale", "silent", "copy", "new"):
        n = len(t); t, s, W, m = P.whale(rng, t, s, W, c0, c1, r["encounter"], 1. if what in ("silent", "copy") else much)
        if what == "silent": q = (m == 0) | (t < c0 - P.SEAM); t, s, W, m = t[q], s[q], W[q], m[q]
        if what == "copy" and much: q = np.flatnonzero(m == 1); q = q[s[q] - 6 >= P.LIMIT]; lag = rng.uniform(.02, .1); t, s, W, m = np.r_[t, t[q] + lag], np.r_[s, s[q] - 6], np.concatenate([W, W[q]]), np.r_[m, np.zeros(len(q))]; o = np.argsort(t, kind="stable"); t, s, W, m = t[o], s[o], W[o], m[o]
        if what == "new": q = (m == 0) | (t > c1 + .5); t, s, W, m = t[q], s[q], W[q], np.zeros(q.sum())
    if what == "swap":
        q = SWAP[0][much]; T, S, V, a0, a1 = around(folder, q[0], q[1]); T = T - a1 + c1; j, i = T > c1, t <= c1; t, s, W = np.r_[t[i], T[j]], np.r_[s[i], S[j]], np.concatenate([W[i], V[j]])
    return P.follow(P.ENGINE[0], t, s, W, c0, c1, m)


SWAP = [None]


def _begin(whales, swap): P.begin(whales); SWAP[0] = swap


def every(jobs, whales=None, swap=None):
    with Pool(JOBS, _begin, (whales, swap)) as pool: return pool.map(number, jobs, chunksize=8)


def _amount(a):
    """ln of clicks behind over clicks before, for each number of dB less (rule 8a)."""
    folder, r, k = a; t, s, W, c0, c1 = around(folder, r, k); n = ((t >= c0 - P.WINDOW) & (t < c0 - P.SEAM)).sum(); q = (t >= c1 + P.WAIT) & (t <= c1 + P.WAIT + P.WINDOW); return [np.log((np.sum(q & (s - x >= P.LIMIT)) + 1) / (n + 1)) for x in LESS]


# ---------------------------------------------------------------- the blind look
def struck(): f = HERE / "looks.csv"; return {r["call"] for r in table("looks.csv") if r["eye"] == "not"} if f.exists() else set()


def _card(a):
    r, folder = a; name = P.store(folder, r, "card")
    if not name.exists(): a0, a1 = float(r["first"]), float(r["last"]); x, t0 = whale.sound(r["file"], int(r["bytes"]), a0 - 2.5, a1 + .6); x = x[:int((a1 + .6 - t0) * whale.FS)]; z = whale.clicks(x); np.savez_compressed(name, t0=t0, **z)
    return 0


def cards(folder, out):
    """Level against time, clicks of the group marked, other clicks red if of the same shape. No place, no date. Ends .6 s after the last click."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    H = P.heard(); C = [r for r in P.calls() if (r["deployment"], r["call"]) in H]; K = known(); out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    with Pool(JOBS) as pool: list(pool.imap_unordered(_card, [(r, folder) for r in C]))
    o = np.random.default_rng(SEED).permutation(len(C)); P.write("looks-key.csv", [dict(card=i + 1, call=C[j]["call"]) for i, j in enumerate(o)])
    for a in range(0, len(o), 24):
        fig, axes = plt.subplots(8, 3, figsize=(21, 15), dpi=70)
        for ax in axes.ravel(): ax.set_visible(False)
        for i in range(a, min(a + 24, len(o))):
            r = C[o[i]]; ax = axes[(i - a) % 8, (i - a) // 8]; ax.set_visible(True); z = np.load(P.store(folder, r, "card")); t0 = float(z["t0"]); T = K[r["deployment"], r["call"].split("@")[0]][r["call"].split("@")[1]] - t0; t, s, L = z["t"], z["s"], z["L"] / 4.; u = np.arange(len(L)) / whale.FB - T[0]; q = (u > -2.2) & (u < T[-1] - T[0] + .6)
            ax.fill_between(u[q], 0, L[q], lw=0, step="mid", color="#7f93b5"); W = z["w"].astype("f4"); p = whale._pulses(W); me = [int(np.abs(t - x).argmin()) for x in T]; e = [j for j in range(len(t)) if j not in me]; like = np.array([np.median([whale.like(W, p, m, j)[0] for m in me[:5]]) for j in e])
            if e: ax.scatter(t[e] - T[0], s[e], c=np.where(like >= .6, "#d62728", np.where(like >= .45, "#ff9f40", "#555555")), s=np.where(like >= .45, 12, 4), lw=0, zorder=3)
            ax.plot(T - T[0], np.full(len(T), np.median(s[me]) + 5), "v", c="#1f4fd8", ms=4); ax.set_xlim(-2.2, 2.6); ax.set_ylim(6, max(40, s[me].max() + 9)); ax.set_title(f"card {i + 1}", fontsize=9, loc="left", pad=1); ax.tick_params(labelsize=6); ax.grid(alpha=.25, lw=.4)
        fig.tight_layout(pad=.4); fig.savefig(out / f"cards{a // 24 + 1}.png"); plt.close(fig)
    print(len(C), "cards")


# ---------------------------------------------------------------- the count
def lot(x, seed, draws=100_000):
    """Share of draws in which every encounter's part keeps or changes its sign by lot and the sum is as high as seen."""
    x = x[x != 0]; rng = np.random.default_rng([SEED, seed]); S = x.sum() - 1e-12; n = sum(int((rng.choice([-1., 1.], (min(10_000, draws), len(x))) @ x >= S).sum()) for _ in range(max(1, draws // 10_000))); return (n + 1) / (draws + 1)


def frame(C):
    """Encounters with a listener after the look, their weight (calls, five at most) and visit."""
    H, no = P.heard(), struck(); V = [r for r in C if (r["deployment"], r["call"]) in H and r["call"] not in no]; U = sorted({int(r["encounter"]) for r in V}); n = np.array([sum(int(r["encounter"]) == u for r in V) for u in U]); span_ = {u: (V0 := [r for r in V if int(r["encounter"]) == u])[0]["deployment"] for u in U}
    T = {u: [float(r["clock"]) for r in C if int(r["encounter"]) == u] for u in U}; visit, v, last = {}, -1, {}
    for u in sorted(U, key=lambda u: (span_[u], min(T[u]))): d = span_[u]; new = d not in last or min(T[u]) - last[d] >= STAY; v += new; visit[u] = v; last[d] = max(T[u])
    return V, np.array(U), np.minimum(n, CAP), np.array([visit[u] for u in U])


def per(U, e, v): return np.array([np.nanmean(x) if np.isfinite(x := v[e == u]).any() else np.nan for u in U])


def test(a, b, w, visit, draws=100_000, lots=10_000):
    """a: encounter means after the call; b: at the quiet places. Mean difference D, limits, chance with encounters and with visits as units."""
    w = np.where(np.isfinite(a), w, 0).astype(float); g = np.isfinite(b); b = np.where(g, b, np.average(b[g], weights=np.maximum(w[g], 1e-9)) if g.any() else 0.); x = w * (np.nan_to_num(a) - b); q = np.random.default_rng([SEED, 1]).integers(0, len(w), (lots, len(w))); W = w[q].sum(1); D = x[q].sum(1)[W > 0] / W[W > 0]
    return dict(D=x.sum() / w.sum(), low=np.percentile(D, 2.5), high=np.percentile(D, 97.5), p=lot(x, 2, draws), visit=lot(np.bincount(visit, x), 3, draws))


def word(o, thin, drift=False):
    if o["p"] <= .01: return "slower after a call than in the minutes before it" if thin["p"] <= .05 and o["visit"] <= .05 and not drift else "slower, but missing clicks, one stay of whales or a drift may explain it"
    return "no slowing shown"


if __name__ == "__main__":
    A = sys.argv[1:]
    if A and A[0] in ("worlds",): import worlds; worlds.main(*A[1:])
    elif A and A[0] in ("after", "score", "again"): import score; getattr(score, A[0])(*A[1:])
    elif A and A[0] in ("draw", "before", "listeners", "places", "cards"): globals()[A[0]](*A[1:])
    else: raise SystemExit(__doc__)
