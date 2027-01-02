#!/usr/bin/env python3
"""From sound to curves: for every call the curves of the rows of clicks within 3 minutes of it and of every echo line around it. Nothing is joined or compared here.

    python3 units.py JOBS OUT [PROCESSES]     JOBS: csv with unit, at (s on the unit's clock), file (names, parted by spaces)

OUT/<unit>.npz: rows (start s from the call, clicks, level, colour, kind, sum of first four gaps, cuts) and the cuts of their clicks; M (chain, first and last ridge, delay at both, way, clicks); P (chain, time, delay of every click) and Z, log spectra 3 to 18 kHz of click, echo and the same at a random time.
"""
import csv, os, pathlib, sys, time, traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing as mp
import numpy as np, soundfile as sf
from scipy.signal import sosfiltfilt
from scipy.ndimage import uniform_filter1d
import fetch as F, voice as V, chains as C, match
w = F.w; FS = F.FS
BEFORE, AFTER, NEARBY, LEAST = -34 * 60., 51 * 60., 180., 15


def light(y):
    """the click finder of T-2871 on sound that is thinned already, without shapes"""
    y = np.concatenate([y]).astype("f4"); w._high(y, w.HIGH); e = w._energy(y, 10); n = len(y) // w.BIN * w.BIN; b = e[:n].reshape(-1, w.BIN).max(1); hop = 1028; m = len(b) // hop + 1
    md = np.array([np.median(b[max(0, k * hop - 4 * hop):k * hop + 4 * hop:7]) for k in range(m)]); noise = np.interp(np.arange(len(b)), np.arange(m) * hop, md).astype("f4"); p, r = w._tops(e, noise, w.BIN, np.float32(10 ** (w.CLICK_DB / 10)), w.NEAR); k = (p > w.PRE) & (p < len(y) - w.LONG); return p[k] / w.F4, 10 * np.log10(np.maximum(r[k], 1.))


def rows(x, t0):
    z = w.clicks(x); o = []
    for r in w.groups(z):
        if w.hint(r): o.append(dict(t=t0 + r["T"], s=float(r["s"]), colour=float(r["colour"]), kind={"": 0, "fast": 1, "slower": 2}[w.kind(r)], g=r["g"]))
    return o


def one(job):
    unit, at, files, out, R, zero, every = job; f = out / f"{unit}.npz"
    if f.exists(): return
    tmp = out / "tmp"; tmp.mkdir(exist_ok=True); S = V.Sound.__new__(V.Sound); S.p = []; G = []; gone = []
    try:
        for name in files:
            c = w.clock(name) - zero; raw = tmp / f"{unit}_{len(gone)}.flac"; gone.append(raw); _, sha = F.get(name, raw)
            with sf.SoundFile(raw) as s:
                a0, b0 = max(0., at + BEFORE - c), min(s.frames / FS, at + AFTER - c)
                if b0 - a0 < 30: raw.unlink(); continue
                a0 = int(a0 * FS) // 4 * 4; b0 = int(b0 * FS) // 4 * 4; n = (b0 - a0) // 4; bin_ = raw.with_suffix(".f4"); gone.append(bin_); Y = np.memmap(bin_, "f4", "w+", shape=(n,)); T, L = [], []; q = a0; step, edge = 300 * FS, 3 * FS
                while q < b0:
                    a, b = max(0, q - edge), min(s.frames, q + step + edge); s.seek(a); x = s.read(b - a, dtype="float32"); y = w._thin(np.concatenate([np.zeros(27, "f4"), x, np.zeros(32, "f4")]), w.THIN, 4); k = (q - a) // 4; m = (min(b0, q + step) - q) // 4; t, l = light(y); t += a / FS; j = (t >= q / FS) & (t < (q + 4 * m) / FS); T.append(t[j]); L.append(l[j]); Y[(q - a0) // 4:(q - a0) // 4 + m] = sosfiltfilt(V.HIGH, y)[k:k + m]; q += step
                e = np.concatenate([uniform_filter1d(np.square(Y[i:i + 12 * 10 ** 6]), V.STEP)[::V.STEP] for i in range(0, n, 12 * 10 ** 6)]); S.p.append(dict(c=c + a0 / FS, y=Y, e=10 * np.log10(e + 1e-14), t=np.concatenate(T) - a0 / FS, s=np.concatenate(L), end=c + b0 / FS))
                u, v = at - NEARBY - 5 - c, at + NEARBY + 5 - c; u, v = max(0, u), min(s.frames / FS, v)
                if v - u > 5: s.seek(int(u * FS)); G += rows(s.read(int((v - u) * FS), dtype="float32"), c + int(u * FS) / FS)
            raw.unlink()
        I, W = [], []
        for n, r in enumerate(G):                                # every click of every row, 5 ms before to 13 ms after
            o = [S.cut(u) for u in (S.peak(t) for t in r["t"]) if u is not None]; o = [v for v in o if v is not None and len(v) == V.A + V.B]
            if len(o) >= 4: I.append((r["t"][0] - at, len(r["t"]), r["s"], r["colour"], r["kind"], r["g"][:4].sum(), len(o))); W += o
        Q = [x for x in C.chains(R) if x[-1, 0] - x[0, 0] >= 105] if len(R) else []; M, P, Z = [], [], []
        for i, x in enumerate(Q):
            if x[-1, 0] < at + BEFORE or x[0, 0] > at + AFTER: continue
            head = (i, x[0, 0] - at, x[-1, 0] - at, x[0, 1], x[-1, 1], np.median(x[:, 2]))
            if not every and not match.kind(head): M.append((*head, -1)); continue   # no part of the count
            lo, hi = max(at + BEFORE, x[0, 0] - 30), min(at + AFTER, x[-1, 0] + 30); o = V.clicks_of(x, [y for j, y in enumerate(Q) if j != i], S, lo, hi); M.append((*head, len(o)))
            if len(o) < LEAST: continue
            g = np.random.default_rng(i); z = g.uniform(lo, hi, len(o)); e = o[:, 1] / 1e3
            for t, d, r in zip(o[:, 0], e, z):
                q = [V.spectra(S, [v])[:, V.BAND] for v in ((t, t + d, r, r + d) if every else (t, t + d))]
                if not every: q += [np.zeros_like(q[0])] * 2 if len(q[0]) else []
                if all(len(v) for v in q): P.append((i, t - at, d * 1e3)); Z.append(np.concatenate(q))
        h = f.with_name("half_" + f.name); np.savez_compressed(h, rows=np.array(I).reshape(-1, 7), cuts=np.array(W, "f4").reshape(-1, V.A + V.B), M=np.array(M).reshape(-1, 7), P=np.array(P).reshape(-1, 3), Z=np.array(Z, "f2").reshape(-1, 4, V.BAND.sum())); h.replace(f)
    finally:
        S.p = []
        for p in gone: p.unlink(missing_ok=True)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); R = C.ridges(); U = C.units(); J = [(r["unit"], float(r["at"]), r["file"].split(), out, R.get(r["unit"], np.zeros((0, 4))), U[r["unit"]]["zero"], r["what"] == "gate1") for r in csv.DictReader(open(sys.argv[1]))]; t = time.time(); bad = 0
    with ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 4, mp_context=mp.get_context("fork")) as p:
        X = {p.submit(one, j): j[0] for j in J}
        for i, f in enumerate(as_completed(X)):
            try: f.result()
            except Exception as e: bad += 1; print("BAD", X[f], "".join(traceback.format_exception(e))[-600:], flush=True)
            if i % 10 == 9: print(i + 1, "of", len(J), round(time.time() - t), "s", flush=True)
    print(len(J), "units,", bad, "failed", flush=True)
