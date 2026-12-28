"""Second program for the count of plan.md, written from the texts alone (rule numbers: T-4480).

  python3 second.py listeners FOLDER
  python3 second.py places FOLDER
  python3 second.py score FOLDER
FOLDER holds the click files DEPLOYMENT_CALL.cut.npz, .far.npz and .after.npz.
Another folder with the tables (calls.csv, known.csv, listeners.csv, looks.csv) can be
given as a third word; otherwise they are read beside this program.
"""
import csv
import os
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from numba import njit

HERE = os.path.dirname(os.path.abspath(__file__))
SIDE = 15.0      # seconds before
LAST = 16.0      # seconds after
GAP = 0.02       # clicks are kept up to this long before the first click
CUT = 0.06


# ---------------------------------------------------------------- likeness (rule 3)
# Readings that the text leaves open and that the published list of listeners decided:
# only samples 10 to 399 of both shapes that lie on each other count, also in the norms; the
# main pulse is the peak of the click, sample 48; and "better by more than .08" is asked of
# the best likeness so far, shift after shift.
MAIN = 48


@njit(cache=True, fastmath=True)
def at_shift(a, b, k):
    """Correlation of a with b moved by k, no mean taken off."""
    x = y = z = np.float32(0)
    for i in range(max(10, 10 - k), min(400, 400 - k)):
        x += a[i] * a[i]
        y += b[i + k] * b[i + k]
        z += a[i] * b[i + k]
    return z / np.sqrt(x * y) if x > 0 and y > 0 else 0.0


@njit(cache=True)
def pulses(a):
    """Up to two other pulses: 55% of the height or more, 30 samples or more from the main one
    and from each other, the highest first. -1: none."""
    h = np.abs(a)
    h[:10] = 0
    h[400:] = 0
    floor = 0.55 * h.max()
    far = np.ones(len(h), np.bool_)
    far[MAIN - 29:MAIN + 30] = False
    out = np.full(2, -1)
    for n in range(2):
        for i in range(len(h)):
            if far[i] and h[i] >= floor and (out[n] < 0 or h[i] > h[out[n]]):
                out[n] = i
        if out[n] < 0:
            break
        far[max(0, out[n] - 29):out[n] + 30] = False
    return out


@njit(cache=True)
def likeness(a, b, pa, pb):
    best = -1.0
    for k in range(-6, 7):
        best = max(best, at_shift(a, b, k))
    if best >= 0.72:
        return best
    for n in range(4):                           # other pulses of b on the main one of a, then of a
        other = pb[n] if n < 2 else pa[n - 2]
        if other < 0:
            continue
        shift = other - MAIN if n < 2 else MAIN - other
        for d in range(-3, 4):
            c = at_shift(a, b, shift + d)
            if c > best + 0.08:
                best = c
    return best


# ---------------------------------------------------------------- steps (rule 4)
@njit(cache=True)
def pairs(t, s, w):
    """All pairs in order of their first click: first, second, ln step, worth."""
    n = len(t)
    p = np.empty((n, 2), np.int64)
    for i in range(n):
        p[i] = pulses(w[i])
    A, B, L, V = [0][:0], [0][:0], [0.0][:0], [0.0][:0]
    for i in range(n):
        for j in range(i + 1, n):
            d = t[j] - t[i]
            if d > 4.0:
                break
            if d < 0.3 or abs(s[i] - s[j]) > 9.0:
                continue
            v = 10 * (likeness(w[i], w[j], p[i], p[j]) - 0.45)
            if d <= 2.0:
                A.append(i); B.append(j); L.append(np.log(d)); V.append(v)
            if d >= 0.6:
                A.append(i); B.append(j); L.append(np.log(d / 2)); V.append(v - 3)
    return np.array(A), np.array(B), np.array(L), np.array(V)


# ---------------------------------------------------------------- rows (rule 5)
@njit(cache=True)
def best_row(n, A, B, L, V, free, start, before):
    """The row with the highest worth among free clicks. With start >= 0 it begins there and
    its first step is compared with `before`. Gives the worth and the numbers of the pairs."""
    m = len(A)
    worth = np.full(m, -1e18)
    back = np.full(m, -1)
    head = np.full(n, -1)          # chains of the pairs that end at a click
    after = np.full(m, -1)
    top, end = -1e18, -1
    for q in range(m):             # sorted by first click, so all pairs ending there are done
        i, j = A[q], B[q]
        if not free[j]:
            continue
        if start >= 0:
            if i < start:
                continue
            got = -200 * (L[q] - before) ** 2 if i == start else -1e18
            if i != start and not free[i]:
                continue
        else:
            if not free[i]:
                continue
            got = 0.0
        k = head[i]
        while k >= 0:
            c = worth[k] - 200 * (L[q] - L[k]) ** 2
            if c > got:
                got, back[q] = c, k
            k = after[k]
        if got < -1e17:
            continue
        worth[q] = got + V[q]
        after[q], head[j] = head[j], q
        if worth[q] > top:
            top, end = worth[q], q
    row = []
    while end >= 0:
        row.append(end)
        end = back[end]
    return top, np.array(row[::-1], dtype=np.int64)


# ---------------------------------------------------------------- one call or place
class Clicks:
    """Sorted clicks with all their pairs; each view of them only strikes clicks."""

    def __init__(self, t, s, w):
        o = np.argsort(t, kind="stable")
        self.t, self.s = t[o].astype(float), s[o].astype(float)
        if len(t) > 1:
            self.p = pairs(self.t, self.s, w[o].astype(np.float32))
        else:
            self.p = (np.empty(0, np.int64),) * 2 + (np.empty(0),) * 2

    def struck(self, marks):
        if not len(marks) or not len(self.t):
            return np.zeros(len(self.t), bool)
        k = np.searchsorted(marks, self.t)
        d = np.minimum(np.abs(self.t - marks[np.maximum(k - 1, 0)]),
                       np.abs(self.t - marks[np.minimum(k, len(marks) - 1)]))
        return d <= 0.004


def listeners(c, ok, c0):
    """Rules 5 and 6: the listeners, and which clicks are left when all rows are struck.
    ok: clicks not struck by a mark."""
    A, B, L, V = c.p
    free = ok & (c.t >= c0 - SIDE) & (c.t <= c0 - GAP)
    left = ok.copy()
    found = []
    while len(A):
        worth, row = best_row(len(c.t), A, B, L, V, free, -1, 0.0)
        if worth <= 3:
            break
        clicks = np.append(A[row], B[row[-1]])
        free[clicks] = left[clicks] = False
        x = L[row]
        if worth >= 20 and len(row) >= 6 and np.std(np.diff(x)) <= 0.1 and c.t[clicks[-1]] >= c0 - 2:
            found.append(dict(clicks=clicks, steps=len(row), pace=float(np.median(x)), last=x[-1],
                              rough=float(np.std(np.diff(x))), worth=worth,
                              silent=c0 - c.t[clicks[-1]], level=float(np.median(c.s[clicks]))))
    return found, left


def follow(c, ok, c0, c1, x=0.0):
    """Rule 7: the changes of the listeners (None = lost). x: rule 8a, dB fainter behind c1."""
    A, B, L, V = c.p
    rows, left = listeners(c, ok, c0)
    free = left & (c.t <= c1 + LAST)
    if x:
        free &= ~((c.t > c1) & (c.s - x < 18))
    out = []
    for r in rows:
        worth, row = best_row(len(c.t), A, B, L, V, free, int(r["clicks"][-1]), float(r["last"]))
        out.append(None)
        if worth < 20:
            continue
        free[B[row]] = False
        q = row[(c.t[A[row]] >= c1 + 1) & (c.t[B[row]] <= c1 + LAST)]
        if len(q) >= 6:
            out[-1] = float(np.median(L[q])) - r["pace"]
    return rows, out


def number(changes):
    v = [min(CUT, max(-CUT, d)) for d in changes if d is not None]
    return float(np.mean(v)) if v else None


def missing(c, ok, c0, c1, x=0.0):
    """Rule 8a: ln (n2 + 1) / (n1 + 1)."""
    t = c.t
    late = ok & (t >= c1 + 1) & (t <= c1 + LAST) & (c.s - x >= 18)
    return float(np.log((late.sum() + 1) / ((ok & (t >= c0 - SIDE) & (t <= c0 - GAP)).sum() + 1)))


# ---------------------------------------------------------------- tables and files
def table(name, folder):
    with open(os.path.join(folder, name), newline="") as f:
        return list(csv.DictReader(f))


def load(tables):
    marks = defaultdict(list)
    for r in table("known.csv", tables):
        g = np.array([float(v) for v in r["gaps"].split()]) / 1000
        marks[r["deployment"], r["file"]].extend(float(r["start"]) + np.append(0, np.cumsum(g)))
    calls = []
    for r in table("calls.csv", tables):
        calls.append(dict(enc=int(r["encounter"]), dep=r["deployment"], call=r["call"],
                          c0=float(r["first"]), c1=float(r["last"]), clock=float(r["clock"]),
                          rests=rests(r["rests"]),
                          marks=np.sort(marks[r["deployment"], r["call"].split("@")[0]])))
    return calls


def rests(text):
    out = []
    for part in text.replace(";", " ").replace(",", " ").split():
        ends = [float(v) for v in part.replace("..", "-").split("-") if v]
        out.append((ends[0], ends[-1]))
    return out


def path(folder, r, kind):
    return os.path.join(folder, f"{r['dep']}_{r['call']}.{kind}.npz")


def read(*files):
    z = [np.load(f, allow_pickle=False) for f in files]
    return [np.concatenate([f[k] for f in z]) for k in "tsw"]


def place(r, k):
    """First and last click of place k, or None if there is no sound for it."""
    back = k * (LAST + r["c1"] - r["c0"])
    c0, c1 = r["c0"] - back, r["c1"] - back
    first = c0 - SIDE - 0.5                      # the sound of rule 2 begins half a second earlier
    if first < 2 or any(b > first and a < c1 + LAST for a, b in r["rests"]):
        return None
    return c0, c1, back


def marks_at(r, back):
    return np.sort(np.concatenate([r["marks"], r["marks"] - back])) if back else r["marks"]


# ---------------------------------------------------------------- work on one call
XS = np.arange(0, 12.01, 0.5)


def do_listeners(job):
    r, folder = job
    c = Clicks(*read(path(folder, r, "cut")))
    return [{k: v for k, v in x.items() if k not in ("clicks", "last")}
            for x in listeners(c, ~c.struck(r["marks"]), r["c0"])[0]]


def do_places(job):
    """For places 1 to 4: number, listeners found, listeners lost; and rule 8a at places 2 to 4."""
    r, folder, faint = job
    out = {}
    near = far = None
    for k in (1, 2, 3, 4):
        p = place(r, k)
        file = path(folder, r, "cut" if k == 1 else "far")
        if p is None or not os.path.exists(file):
            continue
        if k == 1:
            c = Clicks(*read(file))
        else:
            far = far or Clicks(*read(file))
            c = far
        c0, c1, back = p
        ok = ~c.struck(marks_at(r, back))
        rows, ch = follow(c, ok, c0, c1)
        out[k] = dict(number=number(ch), rows=len(rows), changes=ch)
        if faint and k > 1:
            out[k]["miss"] = [missing(c, ok, c0, c1, x) for x in XS]
            out[k]["faint"] = [number(follow(c, ok, c0, c1, x)[1]) for x in XS] if rows else [None] * len(XS)
    return out


def do_call(job):
    r, folder = job
    t, s, w = read(path(folder, r, "cut"))
    e = t <= r["c0"] - GAP
    u = read(path(folder, r, "after"))
    f = u[0] > r["c0"] - GAP
    c = Clicks(*(np.concatenate([a[e], b[f]]) for a, b in zip((t, s, w), u)))
    ok = ~c.struck(r["marks"])
    rows, ch = follow(c, ok, r["c0"], r["c1"])
    return dict(number=number(ch), rows=len(rows), changes=ch, miss=missing(c, ok, r["c0"], r["c1"]))


def spread(f, jobs):
    with ProcessPoolExecutor(int(os.environ.get("CORES", 4))) as ex:
        return list(ex.map(f, jobs, chunksize=4))


# ---------------------------------------------------------------- the three commands
def cmd_listeners(folder, tables):
    calls = load(tables)
    calls = [r for r in calls if os.path.exists(path(folder, r, "cut"))]
    mine = {}
    for r, got in zip(calls, spread(do_listeners, [(r, folder) for r in calls])):
        for i, x in enumerate(got):
            mine[r["dep"], r["call"], i] = x
    theirs = {(r["deployment"], r["call"], int(r["listener"])): r for r in table("listeners.csv", tables)}
    both = sorted(set(mine) & set(theirs))
    print(f"call files {len(calls)}   listeners here {len(mine)} at {len({k[:2] for k in mine})} calls"
          f"   published {len(theirs)} at {len({k[:2] for k in theirs})}   in both {len(both)}")
    same = [k for k in both if mine[k]["steps"] == int(theirs[k]["steps"])]
    print("same number of steps", len(same))
    for name, col, tol, f in (("pace", "pace_s", 1e-4, np.exp), ("rough", "rough", 1.01e-3, float),
                              ("silent", "silent_s", 1.01e-3, float), ("worth", "worth", 0.02, float),
                              ("level", "level_db", 0.101, float)):
        print(f"same {name:7s}", sum(abs(f(mine[k][name]) - float(theirs[k][col])) <= tol for k in both))
    odd = sorted(set(mine) ^ set(theirs)) + [k for k in both if k not in same]
    for k in odd[:20]:
        a, b = mine.get(k), theirs.get(k)
        print("  differs", *k, "| here", a and (a["steps"], round(float(np.exp(a["pace"])), 4), round(a["worth"], 2)),
              "| published", b and (b["steps"], b["pace_s"], b["worth"]))


def cmd_places(folder, tables):
    calls = load(tables)
    got = spread(do_places, [(r, folder, False) for r in calls])
    with open(os.path.join(folder, "second-places.csv"), "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["call", "place", "number"])
        for r, g in zip(calls, got):
            for k, v in g.items():
                if v["number"] is not None:
                    out.writerow([f"{r['dep']}_{r['call']}", k, f"{v['number']:.6f}"])
    print("far files", sum(os.path.exists(path(folder, r, "far")) for r in calls), "of", len(calls))
    for k in (1, 2, 3, 4):
        v = [g[k]["number"] for g in got if k in g and g[k]["number"] is not None]
        ch = [c for g in got if k in g for c in g[k]["changes"]]
        print(f"place {k}: read {sum(k in g for g in got)}, listeners {len(ch)}, lost {sum(c is None for c in ch)},"
              f" numbers {len(v)}, mean {100 * np.mean(v) if v else float('nan'):+.4f}%")


def by_lot(v, seed, n=100_000):
    """Chance of so high a sum when every unit keeps or changes its sign."""
    v = np.asarray(v, float)
    if not len(v):
        return 1.0, 1.0
    rng = np.random.default_rng(seed)
    x = np.concatenate([rng.choice([-1.0, 1.0], (n // 10, len(v))) @ v for _ in range(10)])
    e = 1e-12
    return (1 + (x >= v.sum() - e).sum()) / (n + 1), (1 + (x <= v.sum() + e).sum()) / (n + 1)


def visits(calls, encs):
    """Encounters at one recorder less than 7 days apart (end of one to begin of the next)."""
    span = defaultdict(list)
    for r in calls:
        if r["enc"] in encs:
            span[r["dep"], r["enc"]].append(r["clock"])
    out, last = {}, None
    for (dep, enc), lo, hi in sorted(((k, min(v), max(v)) for k, v in span.items()), key=lambda x: (x[0][0], x[1])):
        if last and last[0] == dep and lo - last[1] < 7 * 86400:
            last = (dep, max(hi, last[1]), last[2])
        else:
            last = (dep, hi, enc)
        out[enc] = last[2]
    return out


def compare(calls, a_rows, a_num, b_num, seed):
    """D and what goes with it. a_rows: listeners per call, a_num: its number, b_num: list of numbers."""
    A, W, Q = defaultdict(list), defaultdict(int), defaultdict(list)
    for r, n, a, b in zip(calls, a_rows, a_num, b_num):
        W[r["enc"]] += n > 0
        if a is not None:
            A[r["enc"]].append(a)
        Q[r["enc"]] += b
    encs = sorted(A)
    if not encs:
        return None
    w = np.array([min(5, W[e]) for e in encs], float)
    a = np.array([np.mean(A[e]) for e in encs])
    has = np.array([len(Q[e]) > 0 for e in encs])
    if not has.any():
        return None
    b = np.array([np.mean(Q[e]) if Q[e] else 0.0 for e in encs])
    b[~has] = (w[has] * b[has]).sum() / w[has].sum()
    v = w * (a - b)
    k = np.random.default_rng(seed + 1).integers(0, len(v), (10_000, len(v)))
    d = v[k].sum(1) / w[k].sum(1)
    j = visits(calls, set(encs))
    u = defaultdict(float)
    for e, x in zip(encs, v):
        u[j[e]] += x
    return dict(D=v.sum() / w.sum(), p=by_lot(v, seed), limits=np.percentile(d, [2.5, 97.5]),
                pv=by_lot(list(u.values()), seed + 2), visits=len(u), encs=len(encs),
                numbers=sum(map(len, A.values())), A=(w * a).sum() / w.sum(), B=(w * b).sum() / w.sum(),
                without=int((~has).sum()), pA=by_lot(w * a, seed + 3))


def tell(name, c):
    if c is None:
        return print(name, "has no number")
    print(f"{name} = {100 * c['D']:+.4f}%  limits {100 * c['limits'][0]:+.2f} to {100 * c['limits'][1]:+.2f}"
          f"  p {c['p'][0]:.5f} (other side {c['p'][1]:.5f})  visits as units p {c['pv'][0]:.5f} ({c['visits']} visits)"
          f"  | {c['numbers']} numbers, {c['encs']} encounters, {c['without']} without a quiet place,"
          f" a {100 * c['A']:+.4f}%, b {100 * c['B']:+.4f}%")


def cmd_score(folder, tables):
    calls = load(tables)
    listed = {(r["deployment"], r["call"]) for r in table("listeners.csv", tables)}
    if not os.path.exists(os.path.join(tables, "looks.csv")):
        sys.exit("error: looks.csv is absent")
    eye = {r["call"]: r["eye"].strip() for r in table("looks.csv", tables)}
    for r in calls:
        r["eye"] = eye.get(r["call"], eye.get(f"{r['dep']}_{r['call']}"))
        r["listed"] = (r["dep"], r["call"]) in listed
    bad = [r["call"] for r in calls if r["listed"] and r["eye"] not in ("call", "not")]
    if bad:
        sys.exit(f"error: {len(bad)} calls with a listener have no look (call or not), first {bad[0]}")
    calls = [r for r in calls if r["eye"] != "not"]
    voting = [r for r in calls if r["listed"]]
    encs = {r["enc"] for r in voting}
    print(f"calls with a listener that the eye kept: {len(voting)} in {len(encs)} encounters; calls that lend places: {len(calls)}")
    if len(voting) < 100 or len(encs) < 20:
        return print("WORD: no count (fewer than 100 calls or 20 encounters)")
    for kind, who in (("cut", calls), ("after", voting), ("far", [r for r in calls if place(r, 2)])):
        gone = [r for r in who if not os.path.exists(path(folder, r, kind))]
        if gone:
            sys.exit(f"error: {len(gone)} of {len(who)} .{kind}.npz files are absent, first {path(folder, gone[0], kind)}")

    at = dict(zip([id(r) for r in voting], spread(do_call, [(r, folder) for r in voting])))
    quiet = spread(do_places, [(r, folder, True) for r in calls])
    none = dict(number=None, rows=0, changes=[])
    rows = [at.get(id(r), none)["rows"] for r in calls]
    nums = [at.get(id(r), none)["number"] for r in calls]
    if sum(n > 0 for n in rows) != len(voting):
        print("NOTE: listeners are found here at", sum(n > 0 for n in rows), "of", len(voting), "calls")

    def fresh(key, x=None):
        return [[v for k in (2, 3, 4) if k in q for v in [q[k][key] if x is None else q[k][key][x]]
                 if v is not None] for q in quiet]

    ch = [c for q in at.values() for c in q["changes"]]
    qc = [c for q in quiet for k in (2, 3, 4) if k in q for c in q[k]["changes"]]
    for name, v in (("calls", ch), ("places 2-4", qc)):
        u = [c for c in v if c is not None]
        print(f"{name}: listeners {len(v)}, lost {len(v) - len(u)}, slower by more than 6% {sum(c > CUT for c in u)},"
              f" faster by more than 6% {sum(c < -CUT for c in u)}")

    d = compare(calls, rows, nums, fresh("number"), 1)
    tell("D ", d)

    # rule 8a: at the calls with a listener, and at the fresh places of these calls
    lost = np.mean([q["miss"] for q in at.values()])
    here = [q[k]["miss"] for r, q in zip(calls, quiet) if id(r) in at for k in (2, 3, 4) if k in q]
    level = np.mean(here, axis=0) if here else np.full(len(XS), np.nan)
    x = int(np.argmin(np.abs(level - lost))) if here and lost < level[0] else 0
    print(f"rule 8a: ln clicks after/before {lost:+.4f} at the calls, {level[0]:+.4f} at the places;"
          f" x = {XS[x]:.1f} dB gives {level[x]:+.4f}" + ("" if lost <= level[0] else "  (more clicks after the calls: D may read too low)"))
    e = compare(calls, rows, nums, fresh("faint", x), 11)
    tell("D'", e)
    g = compare(calls, [q[1]["rows"] if 1 in q else 0 for q in quiet],
                [q[1]["number"] if 1 in q else None for q in quiet], fresh("number"), 21)
    tell("place 1 less places 2-4 (world 2)", g)
    if d is None or e is None:
        return print("WORD: nothing can be said")
    print(f"A alone {100 * d['A']:+.4f}%  p {d['pA'][0]:.5f}")
    drift = g is None or min(g["p"]) <= 0.05
    if d["p"][0] > 0.01:
        word = "no slowing shown"
    elif e["p"][0] <= 0.05 and d["pv"][0] <= 0.05 and not drift:
        word = "slower after a call than in the minutes before it"
    else:
        word = "slower, but missing clicks, one stay of whales or a drift may explain it"
    print("WORD:", word)
    if word.startswith("slower after"):
        print("(closed to the weaker word if world 4, 5, 6 or 8 missed its limit; this program does not know them)")
    print(f"upper limit of D {100 * d['limits'][1]:+.3f}%: to compare with what planted slowings of 3% and 1.5% read in world 3")


if __name__ == "__main__":
    commands = dict(listeners=cmd_listeners, places=cmd_places, score=cmd_score)
    if len(sys.argv) not in (3, 4) or sys.argv[1] not in commands:
        sys.exit(__doc__)
    commands[sys.argv[1]](sys.argv[2], sys.argv[3] if len(sys.argv) == 4 else HERE)
