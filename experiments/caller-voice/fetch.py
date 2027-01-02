#!/usr/bin/env python3
"""Recordings at a quarter of their rate, and their clicks.

    python3 fetch.py LIST OUT [PROCESSES]     LIST: csv with a column "file"

OUT/<name>.flac: 49,342 Hz, 24 bit; <name>.npz: times and levels of clicks by the finder of T-2871 (mended), size, SHA-256. The recording itself lies on disk only while it is read.
"""
import csv, hashlib, pathlib, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing as mp
import numpy as np, soundfile as sf
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / "gulf-mended"), str(HERE.parent / "gulf-fast-start")]
import mended, whale as w
w._energy = mended.right
import urllib.request
FS, CHUNK, EDGE = 197368, 300, 3


def get(name, to):
    for k in range(6):
        try:
            h = hashlib.sha256(); m = 0
            with urllib.request.urlopen(w.BUCKET + name, timeout=180) as r, open(to, "wb") as f:
                n = int(r.headers["Content-Length"])
                while b := r.read(1 << 22): f.write(b); h.update(b); m += len(b)
            if m == n: return m, h.hexdigest()
        except Exception as e: err = e
        time.sleep(2 * k + 1)
    raise RuntimeError(f"{name}: not read")


def one(job):
    name, out = job; f = pathlib.Path(out) / name.replace("/", "__")
    if f.with_suffix(".npz").exists(): return
    raw, h = f.with_name("raw_" + f.name), f.with_name("half_" + f.name); size, sha = get(name, raw); T, S = [], []; n = CHUNK * FS; e = EDGE * FS
    with sf.SoundFile(raw) as s, sf.SoundFile(h, "w", 49342, 1, "PCM_24", format="FLAC") as o:
        assert s.samplerate == FS and s.channels == 1; total = s.frames; at = 0
        while at < total - FS:
            a, b = max(0, at - e), min(total, at + n + e); s.seek(a); x = s.read(b - a, dtype="float32"); y = w._thin(np.concatenate([np.zeros(27, "f4"), x, np.zeros(32, "f4")]), w.THIN, 4); k = (at - a) // 4; o.write(np.clip(y[k:k + (min(total, at + n) - at) // 4], -1, 1))
            z = w.clicks(x); t = z["t"] + a / FS; j = (t >= at / FS) & (t < min(total, at + n) / FS); T.append(t[j]); S.append(z["s"][j]); at += n
    raw.unlink(); h.replace(f.with_suffix(".flac")); np.savez_compressed(f.with_suffix(".npz"), t=np.concatenate(T), s=np.concatenate(S), size=size, sha=sha)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); J = [(n, out) for n in dict.fromkeys(r["file"] for r in csv.DictReader(open(sys.argv[1])))]; t = time.time(); bad = 0
    with ProcessPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 4, mp_context=mp.get_context("fork")) as p:
        F = {p.submit(one, j): j[0] for j in J}
        for i, f in enumerate(as_completed(F)):
            try: f.result()
            except Exception as e: bad += 1; print("BAD", F[f], repr(e)[:200], flush=True)
            if i % 10 == 9: print(i + 1, "of", len(J), round(time.time() - t), "s", flush=True)
    print(len(J), "recordings,", bad, "failed", flush=True)
