#!/usr/bin/env python3
"""Gate 1b: a whale that calls deep down, so that its own echo is heard. Its voice in the call against its voice in the clicks with the same echo within 45 s.

    python3 deep.py fetch OUT     100 s of sound around every such call of T-2871 that the eye took for a call
    python3 deep.py read OUT      curves of call and train
"""
import csv, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import numpy as np, soundfile as sf
HERE = pathlib.Path(__file__).resolve().parent; X = HERE.parent / "gulf-fast-start"; sys.path[:0] = [str(HERE.parent / "gulf-mended"), str(X)]
import mended, whale as w, voice as V, fetch as F
w._energy = mended.right


def calls():
    eye = {r["call"]: r["eye"] for n in ("looks.csv", "deep.csv") for r in csv.DictReader(open(X / n))}; o = []
    for r in csv.DictReader(open(X / "calls.csv")):
        k = r["file"] + "@" + r["start"]
        if eye.get(k) != "call": continue
        f = lambda n: float(r[n]) if r[n] not in ("", "None") else np.nan
        strong = f("loud") >= max(4, .8 * f("clicks") - 1e-9); heard = strong or (f("rise") >= 5. and f("db") >= f("clutter") + 4.)       # as in score.py of T-2871
        if heard: o.append(dict(key=k, dep=r["deployment"], file=r["file"], start=float(r["start"]), gaps=[float(g) / 1e3 for g in r["gaps"].split()], ms=f("loud_ms") if strong else f("ms")))
    return o


def names():
    import re
    o = {}
    for p in (X / "recordings.csv",):
        for r in csv.DictReader(open(p)): o[r["deployment"], re.search(r"(\d{8}_\d{6})", r["file"]).group(1)] = r["file"]
    return o


def one(a):
    r, name, out = a; f = out / (r["key"].replace("@", "_") + ".flac")
    if f.exists(): return 1
    z = w.head(name); import urllib.request
    with urllib.request.urlopen(urllib.request.Request(w.BUCKET + name, method="HEAD")) as q: size = int(q.headers["Content-Length"])
    x, t0 = w.sound(name, size, max(0, r["start"] - 50), min(w.length(name), r["start"] + 52)); c = w.clicks(x); y = w._thin(np.concatenate([np.zeros(27, "f4"), x, np.zeros(32, "f4")]), w.THIN, 4); sf.write(f, np.clip(y, -1, 1), 49342, subtype="PCM_24", format="FLAC"); np.savez(f.with_suffix(".npz"), t=c["t"], s=c["s"], t0=t0); return 1


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True, parents=True); R = calls()
    if sys.argv[1] == "fetch":
        N = names(); J = [(r, N[r["dep"], r["file"]], out) for r in R if (r["dep"], r["file"]) in N]; print(len(R), "calls,", len(J), "with a name", flush=True)
        with ProcessPoolExecutor(2, mp_context=mp.get_context("fork")) as p: print(sum(p.map(one, J)), "read")
