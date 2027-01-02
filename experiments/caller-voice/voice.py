#!/usr/bin/env python3
"""The spacing of the pulses inside clicks (the "voice"), from many clicks of one echo line or of one call.

clicks_of(chain, others, S) which clicks carry the echo of this line; read(cuts) the spacing and how clearly it stands out.
"""
import pathlib
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import gaussian_filter1d, median_filter, uniform_filter1d
FS = 49342
HIGH = butter(4, (2500, 20000), btype="band", fs=FS, output="sos")
A, B = int(.005 * FS), int(.013 * FS)                            # cut: 5 ms before to 13 ms after the peak
N = 2048; LAG = np.arange(N // 2) / FS * 1e3
LOW, TOP = 1.9, 8.                                               # ms, spacings that are looked for
F = np.fft.rfftfreq(N, 1 / FS); BAND = (F > 3000) & (F < 18000)
STEP = 12                                                        # samples of one step of level, .243 ms
SHARP, TIGHT, NEAR = 6., .5, 2.                                  # dB over the surroundings; ms; ms to another line


class Sound:
    """Several recordings on one clock. files: [(path without ending, start in s)]"""
    def __init__(s, files):
        s.p = []
        for f, c in files:
            z = np.load(str(f) + ".npz"); y, r = sf.read(str(f) + ".flac", dtype="float32"); assert r == FS; y = sosfiltfilt(HIGH, y).astype("f4"); e = uniform_filter1d(np.square(y), STEP)[::STEP]; s.p.append(dict(c=c, y=y, e=10 * np.log10(e + 1e-14), t=z["t"], s=z["s"], end=c + len(y) / FS))
    def part(s, t): return next((p for p in s.p if p["c"] + 1 <= t < p["end"] - 3), None)
    def clicks(s, a, b):
        t = np.concatenate([p["t"] + p["c"] for p in s.p]); l = np.concatenate([p["s"] for p in s.p]); k = (t >= a) & (t < b); return t[k], l[k]
    def peak(s, t, w=.0015):
        """time of the highest level within w of t"""
        p = s.part(t)
        if p is None: return None
        i = int((t - p["c"]) * FS); k = int(w * FS); v = np.abs(p["y"][i - k:i + k + 1]); return p["c"] + (i - k + int(v.argmax())) / FS
    def cut(s, t):
        p = s.part(t)
        if p is None: return None
        i = int(round((t - p["c"]) * FS)); return p["y"][i - A:i + B]
    def echo(s, t, d):
        """best delay within NEAR of d (ms) after the click at t, and how far it stands out of what is around"""
        p = s.part(t)
        if p is None: return None
        q = FS / STEP; i = (t - p["c"]) * q; j = int(round(i + d / 1e3 * q)); k = int(round(NEAR / 1e3 * q)); r = int(.02 * q); v = p["e"][j - k:j + k + 1]; m = int(v.argmax()); u = np.r_[p["e"][j - r:j - 2 * k], p["e"][j + 2 * k:j + r]]; return (j - k + m - i) / q * 1e3, float(v[m] - np.median(u))


def along(c, t): return np.interp(t, c[:, 0], c[:, 1])


def clicks_of(c, others, S, a, b):
    """clicks from a to b with the echo of line c, none of the other lines'. Gives times of click and of echo."""
    t, _ = S.clicks(a, b); o = []
    for x in t:
        d = along(c, x)
        if d < 21: continue
        near = [along(q, x) for q in others if q[0, 0] - 30 <= x <= q[-1, 0] + 30]
        if any(abs(d - e) < 2 * NEAR for e in near): continue
        r = S.echo(x, d)
        if r is None or r[1] < SHARP: continue
        z = [S.echo(x, e) for e in near if e > 21]
        if any(v is not None and v[1] >= SHARP for v in z): continue
        o.append((x, r[0], r[0] - d))
    o = np.array(o).reshape(-1, 3)
    if len(o) < 5: return o[:0, :2]
    keep = np.zeros(len(o), bool)
    for i, (x, _, r) in enumerate(o):                            # the echo lies where most echoes of these 30 s lie
        k = abs(o[:, 0] - x) <= 15; v = o[k, 2]; m = v[np.argmax([(abs(v - u) <= TIGHT).sum() for u in v])]; keep[i] = abs(r - m) <= TIGHT
    return o[keep, :2]


WIN = np.hanning(A + B)


def spectra(S, T):
    """log spectrum of every cut"""
    o = []
    for t in T:
        u = S.peak(t); v = None if u is None else S.cut(u)
        if v is None or len(v) != A + B: continue
        o.append(np.log(np.abs(np.fft.rfft(v * WIN, N)) ** 2 + 1e-14))
    return np.array(o).reshape(-1, N // 2 + 1)


def curve(P):
    """mean log spectrum -> how much repeats after a time (cepstrum, height without its sign)"""
    m = P.mean(0); m = m - gaussian_filter1d(m, 1000 / (FS / N)); w = np.zeros(N // 2 + 1); w[BAND] = np.hanning(BAND.sum()) * m[BAND]; z = np.zeros(N, complex); z[:N // 2 + 1] = w; h = np.abs(np.fft.ifft(z))[:N // 2] * N; h = gaussian_filter1d(h, .03 / 1e3 * FS); return h


def read(P):
    """spacing in ms and height over the spread of the rest"""
    if len(P) < 3: return np.nan, 0.
    h = curve(P); k = np.flatnonzero((LAG >= LOW) & (LAG <= TOP)); v = h[k] / np.maximum(median_filter(h, 151)[k], 1e-9); i = int(v.argmax())
    if 0 < i < len(v) - 1: a, b, c = v[i - 1:i + 2]; f = .5 * (a - c) / (a - 2 * b + c) if a - 2 * b + c < 0 else 0.
    else: f = 0.
    u = v[abs(np.arange(len(v)) - i) > .35 / 1e3 * FS]; return LAG[k[i]] + f / FS * 1e3, float((v[i] - np.median(u)) / (np.percentile(u, 84) - np.median(u)))
