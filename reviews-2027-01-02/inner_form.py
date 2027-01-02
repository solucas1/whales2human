"""Plan #5595: would its rule see a pull of the form INSIDE one caller when the usual form of callers points elsewhere?

  python3 -I inner_form.py FOLDER_WITH_score.py DATA [studies]

FOLDER is experiments/next-caller-form of #5595 at e7d02d7a. Its score.py does all the scoring, its power.py gives the recipe
of the invented answers (repeated here). The real next callers are never read.
Two things are new: the pull inside a caller and the pull of a caller's usual form may have different directions,
and the forecast is also trained on features from which the caller's own mean in that recording was taken off ("centred").
"""
import sys, warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings("ignore")
sys.path.insert(0, sys.argv[1])
import score as S

rows = [r for r in S.load(sys.argv[2]) if r["next"]]
for r in rows: r["next"] = None
studies = int(sys.argv[3]) if len(sys.argv) > 3 else 40
X = S.table(rows, "timing without R")
rec = np.array([r["rec"] for r in rows]); day = np.array([r["day"] for r in rows]); own = S.own_parts(rows)
base = X[:, [0, 2, 4, 5, 6]].copy(); base[:, 4] = np.log(np.maximum(base[:, 4], 1e-3))
base = np.where(np.isnan(base), np.nanmedian(base, 0), base); base = np.clip((base - base.mean(0)) / base.std(0), -3, 3)
C = np.where(np.isnan(X), np.nanmedian(X, 0), X)
for i in own.values(): C[i] = C[i] - C[i].mean(0)
standard = lambda v: (v - v.mean()) / (v.std() + 1e-12)


def usual(z):
    u = np.zeros(len(z))
    for i in own.values(): u[i] = z[i].mean()
    return u


def answers(rng, form, place, inside, other, sd=.6, rho=.9, each=False):
    """form, place: the two pulls of power.py, along one direction. inside: pull of the departure from the caller's usual form.
    other: pull of the usual form along a second, independent direction. sd, rho: the mood. each: the departure pulls along another direction for every caller."""
    z = standard(base @ rng.normal(size=5)); z2 = standard(base @ rng.normal(size=5))
    luck, drift = np.zeros(len(z)), np.zeros(len(z))
    for i in own.values(): luck[i] = rng.normal(0, .8)
    for f in np.unique(rec):
        i = np.where(rec == f)[0]; e = rng.normal(size=len(i)); m = e[0]
        for k, j in enumerate(i):
            m = m if k == 0 else rho * m + np.sqrt(1 - rho ** 2) * e[k]; drift[j] = sd * m
    away = z - usual(z)
    if each:
        for i in own.values(): e = standard(base @ rng.normal(size=5)); away[i] = e[i] - e[i].mean()
    pull = {d: max(0., rng.normal(1, .5)) for d in np.unique(day)}; p = np.array([pull[d] for d in day])
    lin = p * (form * z + inside * away) + place * standard(usual(z)) + other * standard(usual(z2)) + luck + drift
    lo, hi = -5., 5.
    for _ in range(40):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if (1 / (1 + np.exp(-lin - mid))).mean() < .618 else (lo, mid)
    return (rng.random(len(z)) < 1 / (1 + np.exp(-lin - mid))).astype(int)


WORLDS = {"1 caller and recording only, as in power.py": (0, .7, 0, 0),
          "2 form, the printed edge, as in power.py": (.57, 0, 0, 0),
          "3 nothing inside, a second direction between callers": (0, 0, 0, .7),
          "4 form as in 2, callers also differ along another direction": (.57, 0, 0, .7),
          "5 inside a caller as strong as in 2, between callers only the other direction": (0, 0, .57, .7),
          "6 nothing inside, longer and stronger mood": (0, .7, 0, 0, 1.2, .98),
          "7 form as in 2, longer and stronger mood": (.57, 0, 0, 0, 1.2, .98),
          "8 inside a caller as strong as in 2, but along another direction for every caller": (0, .7, .57, 0, .6, .9, True),
          "9 inside a caller as strong as in 2, between callers the opposite way": (0, -.7, .57, 0)}


def one(job):
    name, k = job
    y = answers(np.random.default_rng([20270102, list(WORLDS).index(name), k]), *WORLDS[name])
    s, fold = S.forecast(X, y, rec); r = S.within_auc(rows, y, s)
    c, _ = S.forecast(C, y, rec); q = S.within_auc(rows, y, c)
    return S.mean_auc(y, s, fold), r["mean"], S.verdict(r, .5, S.FULL_AUC), q["mean"], S.verdict(q, .5, S.FULL_AUC)


MORE = ("FORM", "SMALL REST")


def say(v):
    n = Counter(v); more = n["FORM"] + n["SMALL REST"]
    return f"more {more} · enough {n['CALLER AND RECORDING']} · undecided {n['UNDECIDED']}"


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        for name in WORLDS:
            o = list(pool.map(one, [(name, k) for k in range(studies)], chunksize=5))
            a, b, v, c, w = zip(*o)
            print(f"{name}: {studies} studies, AUC as printed {np.mean(a):.3f}\n   trained as planned: inside {np.mean(b):.3f} · {say(v)}\n   trained centred:    inside {np.mean(c):.3f} · {say(w)}\n   either line says more {sum(a in MORE or b in MORE for a, b in zip(v, w))} · both say enough {sum(a == b == 'CALLER AND RECORDING' for a, b in zip(v, w))}", flush=True)
