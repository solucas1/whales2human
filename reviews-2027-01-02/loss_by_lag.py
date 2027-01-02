"""Plan #5599: does the loss of near pairs depend on how near they are? Made-up sea of its own rehearsal, no real sound.

  python3 -I loss_by_lag.py FOLDER_WITH_loss.py EMPTY_FOLDER RETAG.csv [plants]

FOLDER is experiments/overlap-loss of #5599 at 45cfe81f with its neighbours. Its program plants, finds and judges.
The sound files that it wants are replaced by silence, because its rehearsal throws them away and draws its own sea.
RETAG.csv is S19A: how the lags of codas on the Dominica tags spread inside the first second.
"""
import csv, pathlib, sys, warnings
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
warnings.filterwarnings("ignore")
sys.path.insert(0, sys.argv[1])
import loss as L

BINS = [.05, .15, .3, .5, .75, 1.]


def tags(path):
    by = defaultdict(lambda: ([], []))
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r["Focal"] in ("0.0", "1.0"): by[r["Tag"], r["Date"]][int(float(r["Focal"]))].append(float(r["TsTo"]))
    d = np.abs(np.concatenate([(np.array(b)[None] - np.array(a)[:, None]).ravel() for a, b in by.values() if a and b]))
    return np.histogram(d, BINS)[0], ((d >= 3) & (d < 10)).sum() / 7


def part(job):
    data, n, seed = job
    site, runs = L.load(data); L.sea(site, runs)
    return [(r["arm"], abs(float(r["lag"])), r["kept"], r["host"]) for r in L.plant(site, runs, {"close": n}, arms=("near", "local"), seed=seed)]


if __name__ == "__main__":
    data, n = pathlib.Path(sys.argv[2]), int(sys.argv[4]) if len(sys.argv) > 4 else 1200
    (data / "s50").mkdir(parents=True, exist_ok=True)
    for _, stem, _, _ in L.files():
        if not (data / "s50" / f"{stem}.npy").exists(): np.save(data / "s50" / f"{stem}.npy", np.random.default_rng(0).normal(0, 5, (3, 3_000_000)).astype("<i2"))
    with ProcessPoolExecutor(3) as pool: got = [x for o in pool.map(part, [(data, n // 3, 900 + k) for k in range(3)]) for x in o]
    lag = np.array([g[1] for g in got]); kept = np.array([g[2] for g in got]); near = np.array([g[0] == "near" for g in got])
    local = kept[~near].mean(); count, base = tags(sys.argv[3])
    print(f"{near.sum()} plants near, {(~near).sum()} local, local pairs kept {local:.3f}, near {kept[near].mean():.3f}, K {kept[near].mean() / local:.3f}")
    K = []
    for a, b, c in zip(BINS, BINS[1:], count):
        q = near & (lag >= a) & (lag < b); K.append(kept[q].mean() / local)
        print(f"  lag {a:.2f} to {b:.2f} s: {q.sum()} plants, K {K[-1]:.3f} · on the tags {c} pairs, {c / (b - a) / base:.2f} times the rate 3 to 10 s apart")
    K, even = np.array(K), np.diff(BINS)
    print(f"K with even lags {np.sum(K * even) / even.sum():.3f}, with the lags of the tags {np.sum(K * count) / count.sum():.3f}")
