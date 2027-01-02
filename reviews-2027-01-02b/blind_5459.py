"""Can the written rule of #5459 be met at all?  No recorded future depth of the recipient is read.

python3 -I blind_5459.py S160W.Rdata AUDIT_DW.csv.gz AUDIT_RC_BUZZ.csv.gz [DRAWS]
Needs numpy, pandas, pyreadr. Written from experiments/double-click-partner/plan.md at 55753444.
1. How 116 dc marks narrow down to forecasts. 2. The size of the step that the plan calls an update.
3. Made-up next-minute changes (the plan's own noise: 40 m, AR(1) 0.5, a 10 m shift for each encounter, answer E*s*(flag-q)):
   how often F meets each part of the rule.
"""
import sys
import numpy as np, pandas as pd, pyreadr
E_ = np.einsum
PAIRS = (("sw19_241a", "sw19_241b"), ("sw19_244a", "sw19_245a"), ("sw19_255b", "sw19_255c"), ("sw19_259a", "sw19_259b"))
r = pyreadr.read_r(sys.argv[1]); m = r["mtab"]
m = m.assign(base=r["fitBool_baseline"].iloc[:, 0].astype(bool).to_numpy(), ind=m["ind"].astype(str))
dt = pd.to_datetime(m["datetime"])
m["sec"] = (dt - pd.Timestamp("1970-01-01")).dt.total_seconds()
dw, rc = pd.read_csv(sys.argv[2]), pd.read_csv(sys.argv[3])
DRAWS = int(sys.argv[4]) if len(sys.argv) > 4 else 2000


def tag(name):
    g = m[m.ind == name].sort_values("sec")
    t = g.sec.to_numpy(); n = len(t)
    new = np.r_[True, abs(np.diff(t) - 60) > 1e-5]; run = np.cumsum(new)
    a = rc[rc.ind == name]; end = a.GMTtime + a.duration
    def count(x):
        k = np.searchsorted(t, x.GMTtime.to_numpy(), side="right") - 1
        ok = (k >= 0) & (x.GMTtime.to_numpy() + x.duration.to_numpy() <= t[np.maximum(k, 0)] + 60)
        return k, ok
    b = a[a.label_orig.str.lower().eq("buzz") | a.label.eq("BUZZ")]; k, ok = count(b)
    buzz = np.bincount(k[ok], minlength=n).astype(float)
    sec = np.zeros(n)
    iv = sorted((s, s + d) for s, d in zip(a[a.label == "RC"].GMTtime, a[a.label == "RC"].duration) if d >= 0)
    u = []
    for s, e in iv:
        if u and s <= u[-1][1]: u[-1][1] = max(u[-1][1], e)
        else: u.append([s, e])
    for s, e in u:
        i, j = np.searchsorted(t, s, side="right") - 1, np.searchsorted(t, e, side="left")
        for q in range(max(i, 0), min(j, n)):
            sec[q] += max(0., min(e, t[q] + 60) - max(s, t[q]))
    d = dw[(dw.ind == name) & (dw.label_orig == "dc")]
    note = d.notes.fillna("").str.lower(); kept = d[~note.str.contains("stranger|noise")]
    k, ok = count(kept)
    return dict(t=t, run=run, depth=g.depth_first.to_numpy(float), fl=g.fluken.to_numpy(float), base=g.base.to_numpy(),
                buzz=buzz, rc=sec, dc=np.bincount(k[ok], minlength=n), dc_all=len(d), dc_kept=len(kept), dc_in=int(ok.sum()))


def hist(T, k):
    """14 numbers at the start of minute k from completed minutes k-5 .. k-1"""
    dd = np.diff(T["depth"][k - 5:k + 1])[::-1]
    f, b, c = (T[n][k - 5:k] for n in ("fl", "buzz", "rc"))
    return [T["depth"][k], *dd, abs(dd[0]), dd[:3].sum(), f[-1], f.mean(), b[-1], b.mean(), c[-1], c.mean()]


rows = []
print("recipient <- cue tag: dc marks, without stranger/noise, inside one minute | minutes of B with history, + A, + depth and gap | with a dc minute | without")
for g, (x, y) in enumerate(PAIRS):
    T = {n: tag(n) for n in (x, y)}
    for a, b in ((y, x), (x, y)):
        A, B = T[a], T[b]; c = [0, 0, 0]; pos = 0
        for j in range(5, len(B["t"])):
            if B["run"][j - 5] != B["run"][j] or not B["base"][j - 5:j + 1].all() or not np.isfinite(np.r_[B["depth"][j - 5:j + 1], B["fl"][j - 5:j]]).all():
                continue
            c[0] += 1
            i = np.searchsorted(A["t"], B["t"][j] - 90, side="right") - 1
            if i < 5 or i + 1 >= len(A["t"]) or A["t"][i] + 60 <= B["t"][j] - 90 + 1e-9 or A["run"][i - 5] != A["run"][i + 1] or not A["base"][i - 5:i + 2].all() \
               or not np.isfinite(np.r_[A["depth"][i - 5:i + 2], A["fl"][i - 5:i + 1]]).all():
                continue
            c[1] += 1
            layer = (A["depth"][i] + A["depth"][i + 1]) / 2; d = B["depth"][j]; gap = layer - d
            if layer < 100 or d < 100 or abs(gap) < 50:
                continue
            c[2] += 1; f = int(A["dc"][i] > 0); pos += f
            h = hist(B, j)
            ctx = [*h, *hist(A, i), A["depth"][i + 1] - A["depth"][i], A["fl"][i], A["buzz"][i], A["rc"][i], gap, abs(gap), np.sign(gap),
                   np.log1p((B["t"][j] - B["t"][0]) / 60), np.log1p((A["t"][i] + 60 - A["t"][0]) / 60)]
            rows.append((g, b, f, np.sign(gap), h[1], h, ctx))
        print(f"  {b} <- {a}: {A['dc_all']}, {A['dc_kept']}, {A['dc_in']} | {c[0]}, {c[1]}, {c[2]} | {pos} | {c[2] - pos}")
G = np.array([r[0] for r in rows]); D = np.array([r[1] for r in rows]); flag = np.array([r[2] for r in rows], float)
s, last = np.array([r[3] for r in rows]), np.array([r[4] for r in rows]); H, C = (np.array([r[k] for r in rows], float) for k in (5, 6))
n = len(G); w = np.zeros(n)
for g in range(4):
    for d in np.unique(D[G == g]):
        w[D == d] = 1 / 8 / (D == d).sum()
print(f"all: {n} forecasts, {int(flag.sum())} with a dc minute ({100 * flag.mean():.1f}%)")


def hat(X):
    """matrix that turns outcomes into forecasts of the ridge with the encounter left out"""
    P = np.zeros((n, n))
    for g in range(4):
        tr = G != g; te = ~tr
        mu, sd = X[tr].mean(0), X[tr].std(0); sd[sd == 0] = 1
        Z, Y = (X[tr] - mu) / sd, (X[te] - mu) / sd
        K = np.linalg.solve(Z.T @ Z + 30 * np.eye(X.shape[1]), Z.T)
        K = Y @ K
        P[np.ix_(te, tr)] = 1 / tr.sum() + K - K.mean(1, keepdims=True)
    return P


PH, PC = hat(H), hat(C)
q = np.clip(PC @ flag, 0, 1); u = s * (flag - q); v = (w * u * u).sum()
print(f"mean of (flag - q)^2, weighted as the score: {v:.4f}; by encounter " + " ".join(f"{(w * u * u)[G == g].sum() * 4:.4f}" for g in range(4)))
print("if B really moves E*s*(flag-q) metres, the update of 5 m saves (10 E - 25) times that, in m2:")
for e in (5, 10, 20, 40):
    print(f"   E {e:>2} m: {(10 * e - 25) * v:.2f}")
rng = np.random.default_rng(5459); seqs = [np.flatnonzero(D == d) for d in np.unique(D)]
def rolled():
    """the plan's rotation: flag - q moved by one random nonzero step inside each recipient's sequence, 999 times"""
    R = np.zeros((999, n)); r0 = flag - q
    for k in seqs:
        st = rng.integers(1, len(k), 999)
        R[:, k] = r0[k][(np.arange(len(k)) - st[:, None]) % len(k)]
    return s * R


ROT = rolled(); WR = ROT * w; VR = (WR * ROT).sum(1)
for e in (0, 5, 10, 20, 25, 30, 40, 60):
    hit = dict.fromkeys(("1% under C", "gain in 3 of 4, none lost on 241", "better than reverse and always", "all but the rotation", "rotation p <= .05",
                         "a rule without the 1% and without H and persistence (rotation, below C, 3 of 4, 241, reverse, always)", "retired (no gain, or two encounters lose)",
                         "F below H", "1% under H"), 0); mc, sv, mh = [], [], []
    for _ in range(DRAWS):
        z = rng.normal(size=n); x = np.zeros(n)
        for k in seqs:
            p = 0.
            for j, i in enumerate(k):
                p = z[i] if j == 0 else .5 * p + .75 ** .5 * z[i]
                x[i] = p
        y = 40 * x + 10 * rng.normal(size=4)[G] + e * u
        h, c = PH @ y, PC @ y
        L = lambda f: E_("i,i->", w, (y - f) ** 2)
        lc, lf, lh = L(c), L(c + 5 * u), L(h)
        by = [(w * ((y - c) ** 2 - (y - c - 5 * u) ** 2))[G == g].sum() for g in range(4)]
        t = (lf <= .99 * lc, sum(b > 0 for b in by) >= 3 and by[0] >= 0, lf < L(c - 5 * u) and lf < L(c + 5 * s))
        full = all(t) and lf <= .99 * lh and lf <= .99 * L(last)
        sav = 10 * (WR @ (y - c)) - 25 * VR
        rot = (1 + (sav >= lc - lf - 1e-12).sum()) / 1000 <= .05
        for key, ok in zip(hit, (*t, full, rot, rot and lf < lc and t[1] and t[2], lf >= lc or sum(b < 0 for b in by) >= 2, lf < lh, lf <= .99 * lh)):
            hit[key] += ok
        mc.append(lc); mh.append(lh); sv.append(lc - lf)
    print(f"E {e:>2} m: H {np.mean(mh):.0f}, C {np.mean(mc):.0f} m2, 1% is {np.mean(mc) / 100:.1f}, saved {np.mean(sv):+.2f} (largest of {DRAWS}: {max(sv):+.2f}); "
          + ", ".join(f"{k} {100 * o / DRAWS:.1f}%" for k, o in hit.items()))
