"""Do whales that are heard from different sides start codas together (Blake Escarpment)? Rules in plan.md

    python3 apart.py find CLICKS ROWS.pkl JOBS          rows of every recording. CLICKS: the tables of ../near-starts/voices.py scan
    python3 apart.py same CLICKS FRESH                  the same tables, made again from the sound?
    python3 apart.py gate ROWS.pkl                      cases within 10 s and made-up studies on them, no lag is printed
    python3 apart.py partners CLICKS ROWS.pkl           added after the gate: are the callers apart codas at all? No lag is printed
    python3 apart.py single CLICKS JOBS                 listed codas alone: does one coda make a pair of callers apart?
    python3 apart.py plant CLICKS SOUND PLANTS.csv.gz JOBS NUMBER
    python3 apart.py read PLANTS.csv.gz
    python3 apart.py score ROWS.pkl PLANTS.csv.gz CASES.csv   once"""

import collections
import csv
import gzip
import multiprocessing
import pathlib
import pickle
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("near-starts", "whale-minutes", "adeon", "start-stop")]
import plants
import voices

SEED, DRAWS, WORLDS, MOVE, LONGEST = 20261231, 2000, 400, 3.0, 10.0
SIDE, WAY, GAP, GUARD = 8.0, 4.0, 0.1, 0.5  # degrees of bearing, degrees in all, usual gap s, s after a row from the same direction


def slim(some, up):
    """What the rules need of the rows of one recording. use: 5 to 20 clicks, a calm pace, not the rest of a row from the same direction"""
    import lander

    out = []
    for r in some:
        bearing = float(lander.azel(r["way"][None], up)[0][0])
        rest = any(q is not r and q["t"][0] < r["t"][0] < q["t"][-1] + GUARD and q["way"] @ r["way"] > np.cos(np.radians(WAY)) for q in some)
        calm = np.median(np.diff(r["t"])) >= GAP
        out.append(dict(t=r["t"], way=r["way"], bearing=bearing, clean=r["clean"], spacing=float(r["spacing"]), loud=r["loud"], high=float(r["high"]), use=bool(calm and not rest)))
    return out


def apart(a, b):
    return abs((a["bearing"] - b["bearing"] + 180) % 360 - 180) >= SIDE and a["way"] @ b["way"] < np.cos(np.radians(WAY))


def pairs(some, both=False):
    """(earlier, later) rows of one recording from two sides, numbers in the list. The seconds between them play no part up to 10 s"""
    out = []
    for i, a in enumerate(some):
        for j in range(i + 1, len(some)):
            b = some[j]
            if b["t"][0] - a["t"][0] >= LONGEST + 2 * MOVE:
                break
            if a["use"] and b["use"] and (a["clean"] and b["clean"] if both else a["clean"] or b["clean"]) and apart(a, b) and not voices.echo(a, b):
                out.append((i, j))
    return out


def find_one(path):
    import listen

    recorder, stamp = path.stem.split("_")
    with np.load(path) as z:
        some = voices.rows({k: z[k] for k in ("t", "snr", "u", "c")})
    return (recorder, stamp), slim(some, listen.array(recorder, stamp)["up"])


def find(clicks, out, jobs):
    files = sorted(pathlib.Path(clicks).glob("*Z.npz"))
    with multiprocessing.get_context("fork").Pool(int(jobs)) as pool:
        got = pool.map(find_one, files, chunksize=8)
    pathlib.Path(out).write_bytes(pickle.dumps(got))
    print(len(got), "recordings,", sum(len(s) for _, s in got), "rows,", sum(r["use"] for _, s in got for r in s), "usable,", sum(r["use"] and r["clean"] for _, s in got for r in s), "of them clean")


def same(clicks, fresh):
    n = bad = 0
    for path in sorted(pathlib.Path(fresh).glob("*Z.npz")):
        with np.load(path) as a, np.load(pathlib.Path(clicks) / path.name) as b:
            few = max(len(a["t"]), len(b["t"])) < 5  # makes no row. The older tables keep these clicks, voices.py scan writes none
            n, bad = n + 1, bad + (not few and any(not np.array_equal(a[k], b[k]) for k in ("t", "snr", "u", "c")))
    print(n, "tables made again from the sound,", bad, "of them differ")


def days():
    """Days on which #2069 heard other animals"""
    with (HERE.parent / "whale-minutes/days.csv").open() as f:
        return {(r["recorder"], r["day"]) for r in csv.DictReader(f) if r["kind"] == "other"}


class Study:
    """Starts of all rows with a partner, and which start is whose. Lags stay inside"""

    def __init__(self, got, both=False, keep=lambda a, b: True):
        bad, of = days(), plants.encounters([k[1] for k, _ in got])
        self.start, self.of, self.name, pair = [], [], [], []
        for key, some in got:
            if (key[0], key[1][:8]) in bad:
                continue
            p = [(i, j) for i, j in pairs(some, both) if keep(some[i], some[j])]
            at = {}
            for i in sorted({i for v in p for i in v}):
                at[i] = len(self.start)
                self.start.append(some[i]["t"][0])
                self.of.append(of[key[1]])
                self.name.append((key, i))
            pair += [(at[i], at[j]) for i, j in p]
        self.start, self.pair = np.array(self.start), np.array(pair, int).reshape(-1, 2)
        names = sorted(set(self.of))
        self.of = np.array([names.index(e) for e in self.of], int)
        self.names, self.n = names, len(names)

    def lags(self, start):
        d = start[self.pair[:, 1]] - start[self.pair[:, 0]]
        return np.where(d >= 0, self.pair[:, 1], self.pair[:, 0]), abs(d)

    def cells(self, start, low=0.0, high=1.0):
        """By encounter: later codas with a partner in the first second; cells (later coda, second 1 or 2) with one"""
        later, d = self.lags(start)
        g = (d >= low) & (d < high)
        j = np.bincount(self.of[np.unique(later[g])], minlength=self.n)
        g = (d >= 1) & (d < 3)
        k = np.unique(later[g] * 2 + (d[g] >= 2))
        return j, np.bincount(self.of[k // 2], minlength=self.n)

    def cases(self, start):
        """Later codas with a partner within 10 s, by encounter"""
        later, d = self.lags(start)
        return np.bincount(self.of[np.unique(later[d < LONGEST])], minlength=self.n)

    def moved(self, start, rng):
        return start + rng.uniform(-MOVE, MOVE, len(start))


ratio = lambda j, w, width=1.0: j / width / np.maximum(w / 2, 0.5)


def result(study, start, rng, draws=DRAWS, low=0.0, high=1.0):
    """Ratio, 95% interval (encounters drawn again), p (every start moved by up to 3 s either way)"""
    j, w = study.cells(start, low, high)
    width = high - low
    r = ratio(j.sum(), w.sum(), width)
    k = rng.integers(0, study.n, (draws, study.n))
    lo, hi = np.percentile(ratio(j[k].sum(1), w[k].sum(1), width), [2.5, 97.5])
    chance = np.array([ratio(*(v.sum() for v in study.cells(study.moved(start, rng), low, high)), width) for _ in range(draws)])
    return dict(j=j, w=w, ratio=r, lo=lo, hi=hi, p=(1 + (chance >= r).sum()) / (1 + draws), chance=float(np.median(chance)))


TAGS = 2.98


def reading(v, study):
    if v["p"] < 0.05 and v["lo"] > 1:
        ones = min(ratio(v["j"].sum() - v["j"][i], v["w"].sum() - v["w"][i]) for i in range(study.n))
        return "found" + (", rests on one encounter" if ones < 1.5 else "")
    return "weaker than on the tags" if v["hi"] < TAGS else "undetermined"


def world(study, strength, rng):
    """Starts moved by up to 3 s, which wipes out any joining. Then later codas are pulled into the first second after their partner: strength 1 adds as many as chance puts there"""
    start = study.moved(study.start, rng)
    if strength > 0:
        w = study.cells(start)[1].sum()
        later, d = study.lags(start)
        first = np.where(later == study.pair[:, 1], study.pair[:, 0], study.pair[:, 1])
        want, done = rng.poisson(strength * w / 2), set()
        for k in rng.permutation(np.flatnonzero(d >= 1)):
            if len(done) >= want:
                break
            if later[k] not in done and first[k] not in done:
                start[later[k]] = start[first[k]] + rng.uniform(0, 1)
                done.add(later[k])
    return start


def strength(study, true, rng):
    """What to put into world() so that all cells of many made-up studies together show the true ratio"""
    lo, hi = 0.0, 6.0
    for _ in range(9):
        mid = (lo + hi) / 2
        j, w = np.sum([[v.sum() for v in study.cells(world(study, mid, rng))] for _ in range(100)], 0)
        lo, hi = (mid, hi) if 2 * j / w < true else (lo, mid)
    return (lo + hi) / 2


def gate(rows):
    got = pickle.loads(pathlib.Path(rows).read_bytes())
    if len(got) < 12900:
        print("ONLY", len(got), "recordings, not the gate")
    for name, both in (("one row or both clean", False), ("both rows clean", True)):
        s = Study(got, both)
        n = np.sort(s.cases(s.start))[::-1]
        n = n[n > 0]
        print(f"{name}: {n.sum()} later codas with a caller apart in the 10 s before, {len(n)} encounters, {n.tolist()}")
        if both:
            break
        enough = n.sum() >= 75 and len(n) >= 10
        rng, power = np.random.default_rng(SEED), {}
        for true in (1, 1.6, 2.54, 3.58):
            words, cells, much = collections.Counter(), [], strength(s, true, rng) if true > 1 else 0
            for _ in range(WORLDS):
                start = world(s, much, rng)
                v = result(s, start, rng, 200)
                words[reading(v, s).split(",")[0]] += 1
                cells.append(v["j"].sum() + v["w"].sum())
            power[true] = words["found"] / WORLDS
            print(f"  true ratio {true}: found {power[true]:.1%}, weaker than on the tags {words['weaker than on the tags'] / WORLDS:.1%}, undetermined {words['undetermined'] / WORLDS:.1%}, cells in 3 s {np.median(cells):.0f}", flush=True)
        print("GATE A:", "pass" if len(got) >= 12900 and enough and power[1] <= 0.05 and power[2.54] >= 0.6 else "stop")


def partners(clicks, rows):
    """Every clean row and each usable row from another side within 10 s of it: does that other row show pulses as often as known codas do, or as seldom as any row?"""
    got, known = pickle.loads(pathlib.Path(rows).read_bytes()), collections.defaultdict(list)
    for c in plants.listed(clicks):
        known[c["key"]].append(c["t"])
    hit = lambda key, r: any(np.mean(np.abs(t[:, None] - r["t"][None]).min(1) < 0.004) >= 0.5 for t in known.get(key, []))
    bad = days()
    got = [(k, s) for k, s in got if (k[0], k[1][:8]) not in bad]
    use = [(k, r) for k, s in got for r in s if r["use"]]
    test = {"clean": lambda r: r["clean"], "peak 3.5 or more": lambda r: r["high"] >= 3.5, "peak 5 or more": lambda r: r["high"] >= 5}
    coda, rest = [r for k, r in use if hit(k, r)], [r for k, r in use if k not in known]
    other = {}
    for k, s in got:
        for i, j in pairs(s):
            if s[j]["t"][0] - s[i]["t"][0] < LONGEST:
                for a, b in ((i, j), (j, i)):
                    if s[a]["clean"]:
                        other[k, b] = s[b]
    print(f"{len(use)} usable rows. Known codas {len(coda)}, rows of recordings without a known coda {len(rest)}, partners of a clean row {len(other)}")
    share = lambda some, f: np.mean([f(r) for r in some])
    for name, f in test.items():
        a, b, c = share(coda, f), share(rest, f), share(other.values(), f)
        print(f"  {name}: known codas {a:.0%}, other rows {b:.0%}, partners {c:.0%}, so codas among the partners about {max(0, (c - b) / (a - b)):.0%}")


def single_one(job):
    import listen

    c, hosts = job
    own, t = c["alone"], c["alone"]["t"]
    up, rng = listen.array(*c["key"])["up"], np.random.default_rng([SEED, int(t[0] * 1000)])
    some = slim(voices.rows(own), up)
    k = plants.found(some, t)
    out = [(k is not None, k is not None and some[k]["use"], bool(pairs(some)))]
    for path in hosts:
        with np.load(path) as z:
            z = {v: z[v] for v in ("t", "snr", "u", "c")}
        if len(z["t"]) < 60:
            continue
        a = rng.uniform(0, max(z["t"][-1] - 20, 1))
        g = (z["t"] >= a) & (z["t"] < a + 20)
        host = {v: z[v][g] for v in z}
        if any(r["use"] for r in slim(voices.rows(host), up)):  # a coda of its own there, nothing to learn
            continue
        moved = t - t[0] + a + 8
        both = {v: np.concatenate([host[v], moved if v == "t" else own[v]]) for v in host}
        order = np.argsort(both["t"], kind="stable")
        some = slim(voices.rows({v: both[v][order] for v in both}), up)
        k = plants.found(some, moved)
        out.append((k is not None, k is not None and some[k]["use"], bool(pairs(some))))
    return out


def single(clicks, jobs):
    codas, rng = plants.listed(clicks), np.random.default_rng(SEED)
    taken = {"_".join(c["key"]) for c in codas}
    free = {r: sorted(p for p in pathlib.Path(clicks).glob(f"{r}_*Z.npz") if p.stem not in taken) for r in voices.RECORDERS}
    work = [(c, [free[c["key"][0]][i] for i in rng.integers(len(free[c["key"][0]]), size=20)]) for c in codas]
    with multiprocessing.get_context("fork").Pool(int(jobs)) as pool:
        got = pool.map(single_one, work, chunksize=8)
    alone, more = np.array([g[0] for g in got]), np.array([v for g in got for v in g[1:]])
    print(f"{len(alone)} listed codas alone: found {alone[:, 0].sum()}, usable {alone[:, 1].sum()}, with a caller apart {alone[:, 2].sum()}")
    print(f"put into {len(more)} stretches without a coda: found {more[:, 0].sum()}, usable {more[:, 1].sum()}, with a caller apart {more[:, 2].sum()}")
    print("GATE C:", "pass" if not alone[:, 2].any() and more[:, 2].sum() <= 0.002 * more[:, 1].sum() else "stop")


def plant_one(job):
    import listen

    e, a, b, folder, lags = job
    x0, start = plants.sound(folder, a["key"], a["t"][0] - 2, a["t"][0] + 9)
    y, first = plants.sound(folder, b["key"], b["t"][0] - 0.1, b["t"][-1] + 0.2)
    out, cal, ta, taper = [], listen.array(*a["key"]), a["t"] - start, plants.TAPER
    for lag in lags:
        tb = ta[0] + lag + b["t"] - b["t"][0]
        if tb[-1] + 0.5 > x0.shape[1] / voices.FS:
            continue
        x = x0.copy()
        for t, v in zip(b["t"], tb, strict=True):
            i, j = int(round((t - first) * voices.FS)) - 32, int(round(v * voices.FS)) - 32
            if i >= 0 and i + len(taper) <= y.shape[1]:
                x[:, j : j + len(taper)] += y[:, i : i + len(taper)] * taper
        some = slim(voices.rows(voices.table(x, cal)), cal["up"])
        i, j = plants.found(some, ta), plants.found(some, tb)
        ok = i is not None and j is not None and i != j and (min(i, j), max(i, j)) in pairs(some)
        out.append((e, f"{lag:.4f}", int(i is not None), int(j is not None), int(ok), int(ok and some[i]["clean"] and some[j]["clean"])))
    return out


def plant(clicks, folder, out, jobs, number):
    import base64
    import hashlib

    import inputs
    import lander
    import listen

    codas = [c for c in plants.listed(clicks) if c["t"][0] > 3 and np.median(np.diff(c["t"])) >= GAP]
    of = plants.encounters([p.stem.split("_")[1] for p in pathlib.Path(clicks).glob("*Z.npz")])
    for c in codas:
        w = c["alone"]["u"].mean(0)
        c["way"] = w / np.linalg.norm(w)
        c["bearing"] = float(lander.azel(c["way"][None], listen.array(*c["key"])["up"])[0][0])
    choice = collections.defaultdict(list)
    for a in codas:
        for b in codas:
            if a is not b and a["key"][0] == b["key"][0] and of[a["key"][1]] == of[b["key"][1]] and apart(a, b) and (a["clean"] or b["clean"]) and not voices.echo(a, b):
                choice[of[a["key"][1]]].append((a, b))
    need = {c["key"] for v in choice.values() for p in v for c in p}
    pathlib.Path(folder).mkdir(parents=True, exist_ok=True)
    with (HERE.parent / "start-stop/inputs.csv").open() as f:
        folders = {r["recorder"]: r["folder"] for r in csv.DictReader(f)}
    lost = [k for k in sorted(need) if not (pathlib.Path(folder) / f"{k[0]}_{k[1]}.flac").exists()]
    names = {(r, k.split(".")[1]): v for r in voices.RECORDERS for k, v in inputs.listing(folders[r]).items()} if lost else {}
    for key in lost:
        name, md5, _ = next(v for v in names[key] if v[0].endswith(".flac"))
        b = lander.fetch(name)
        if base64.b64encode(hashlib.md5(b).digest()).decode() != md5:
            sys.exit(f"{name}: not the file of the list")
        (pathlib.Path(folder) / f"{key[0]}_{key[1]}.flac").write_bytes(b)
    rng, work, size = np.random.default_rng(SEED), [], 5
    for _ in range(int(number) // size):  # every encounter as often
        e = sorted(choice)[rng.integers(len(choice))]
        a, b = choice[e][rng.integers(len(choice[e]))]
        work.append((e, a, b, folder, rng.uniform(0, 3, size)))
    print(len(codas), "listed codas,", sum(map(len, choice.values())), "pairs from two sides in", len(choice), "encounters", flush=True)
    with multiprocessing.get_context("fork").Pool(int(jobs)) as pool:
        rows = [r for some in pool.imap(plant_one, work, chunksize=4) for r in some]
    with gzip.open(out, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("encounter lag earlier_found later_found pair both_clean".split())
        w.writerows(rows)
    read(out)


def read(path):
    x, rng = plants.load(path), np.random.default_rng(SEED)
    print(len(x), "plants in", len(np.unique(x[:, 0])), "encounters")
    for a, b in ((0, 0.5), (0.5, 1), (0, 1), (1, 2), (2, 3), (1, 3)):
        g = x[(x[:, 1] >= a) & (x[:, 1] < b)]
        print(f"  {a} to {b} s: {len(g)} plants, earlier found {g[:, 2].mean():.0%}, later found {g[:, 3].mean():.0%}, a pair {g[:, 4].mean():.1%}, both clean {g[:, 5].mean():.1%}")
    lo, hi = np.percentile(plants.draws(x, DRAWS, rng), [2.5, 97.5])
    r = plants.recovery(x)
    print(f"recovery, first second over seconds 1 to 3: {r:.2f} ({lo:.2f} to {hi:.2f})")
    print("GATE B:", "pass" if r >= 0.8 and hi <= 1.10 else "stop")


show = lambda v: f"{v['j'].sum()} and {v['w'].sum()} cells, ratio {v['ratio']:.2f} ({v['lo']:.2f} to {v['hi']:.2f}), p {v['p']:.4f}, by chance {v['chance']:.2f}"


def score(rows, planted, out):
    got, rng = pickle.loads(pathlib.Path(rows).read_bytes()), np.random.default_rng(SEED)
    s = Study(got)
    v = result(s, s.start, rng)
    print("by encounter:", " ".join(f"{a}/{b}" for a, b in zip(v["j"], v["w"], strict=True)))
    print("RESULT", show(v))
    print("READING:", reading(v, s))
    print("\nNo vote")
    ones = [ratio(v["j"].sum() - v["j"][i], v["w"].sum() - v["w"][i]) for i in range(s.n)]
    print(f"a. each encounter left out: {min(ones):.2f} to {max(ones):.2f}")
    r = plants.recovery(plants.load(planted))
    print(f"b. over the recovery of the plants ({r:.2f}): {v['ratio'] / r:.2f} ({v['lo'] / r:.2f} to {v['hi'] / r:.2f})")

    def more(name, study):
        print(name, show(result(study, study.start, rng)) if len(study.pair) and study.cells(study.start)[1].sum() else "too few")

    more("c. both rows clean:", Study(got, True))
    print("d. 0.15 to 1 s against 1 to 3 s:", show(result(s, s.start, rng, low=0.15)))
    align = lambda a, b: max(int((np.abs(a["t"][:, None] + d - b["t"][None]).min(1) < 0.0015).sum()) for d in (b["t"][:, None] - a["t"][None]).ravel())
    more("e. no three clicks with the same delay:", Study(got, keep=lambda a, b: align(a, b) < 3))
    for r in voices.RECORDERS:
        more(f"f. {r} alone:", Study([g for g in got if g[0][0] == r]))
    more("g. whales 20 degrees or more apart:", Study(got, keep=lambda a, b: abs((a["bearing"] - b["bearing"] + 180) % 360 - 180) >= 20))
    _, d = s.lags(s.start)
    print(f"h. pairs for each second: 0 to 1 s {(d < 1).sum()}, 1 to 3 s {((d >= 1) & (d < 3)).sum() / 2:.1f}, 3 to 10 s {((d >= 3) & (d < 10)).sum() / 7:.1f}")
    of = dict(got)
    with open(out, "w", newline="") as f:
        q = csv.writer(f, lineterminator="\n")
        q.writerow("encounter recorder recording earlier later lag bearing_earlier bearing_later clicks_earlier clicks_later clean_earlier clean_later".split())
        for i, j in s.pair:
            (key, a), (_, b) = s.name[i], s.name[j]
            a, b = of[key][a], of[key][b]
            if (lag := b["t"][0] - a["t"][0]) < LONGEST:
                q.writerow((s.names[s.of[i]], *key, f"{a['t'][0]:.3f}", f"{b['t'][0]:.3f}", f"{lag:.3f}", f"{a['bearing']:.1f}", f"{b['bearing']:.1f}", len(a["t"]), len(b["t"]), int(a["clean"]), int(b["clean"])))


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    steps = {"find": (find, 3), "same": (same, 2), "gate": (gate, 1), "partners": (partners, 2), "single": (single, 2), "plant": (plant, 5), "read": (read, 1), "score": (score, 3)}
    steps[step][0](*rest) if step in steps and len(rest) == steps[step][1] else sys.exit(__doc__)
