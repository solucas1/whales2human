"""After the public score of T-3198: its listeners nearer than 2 km to the caller and farther, by the rule of #3312, written anew. python3 -I after_near.py ANSWER_FOLDER DATA NEAR.csv near|far [before]"""
import collections, csv, importlib.util, multiprocessing, pathlib, sys
import numpy as np
F, D = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); s = importlib.util.spec_from_file_location("answer", F / "answer.py"); A = importlib.util.module_from_spec(s); sys.modules["answer"] = A; s.loader.exec_module(A)
WHICH = sys.argv[4]; LINES = collections.defaultdict(list); plain = A.Recording.listeners
for r in csv.DictReader(open(sys.argv[3])): LINES[r["recorder"], r["recording"], float(r["first"])].append((int(r["whale"]), A.unit(float(r["bearing"]), float(r["height"])), float(r["apart"]) if r["apart"] else np.nan))
def listeners(self, clicks, a, row):
    lines = sorted(LINES.get((self.recorder, self.name, float(self.rows[row]["first"])), []), key=lambda v: v[0]); out = []
    for g, m in plain(self, clicks, a, row) if lines else []:
        c = np.array([g @ v[1] for v in lines]); k = int(c.argmax()); d = lines[k][2]
        if c[k] > np.cos(np.radians(6)) and (d < 2000 if WHICH == "near" else d >= 2000): out.append((g, m))
    return out
A.Recording.listeners = listeners
if __name__ == "__main__":
    data = A.load(D); group = A.encounters(data); first = A.names(data, group)
    for r in data: r.sealed = False
    moves = A.draw(data, False)
    with multiprocessing.get_context("fork").Pool(4) as p: got, real = (p.map(A.measure, [(r, m, False) for r, m in zip(data, x)], chunksize=1) for x in (moves, [np.zeros(1)] * len(data)))
    show = lambda j: f"{j['n']:.0f} cases, {j['e']} encounters, {j['x']:+.4f} ({j['low']:+.4f} to {j['high']:+.4f}) p {j['p']:.3f}"
    with multiprocessing.get_context("fork").Pool(4) as p: past, real2 = (p.map(A.measure, [(r, m, True) for r, m in zip(data, x)], chunksize=1) for x in (moves, [np.zeros(1)] * len(data))) if "before" in sys.argv else (None, None)
    for q in ("silent", "head"):
        t, y = A.table(real, group, q)[0], A.table(got, group, q); print(f"{WHICH} {q}: {show(A.judge(t, y))}", flush=True)
        print("  one encounter left out: " + "; ".join(f"{first[e]} ({t[e, 1]:.0f} cases) {show(A.judge(t[k], y[:, k])).split(', ')[2]}" for e in range(len(first)) if t[e, 1] for k in [np.arange(len(first)) != e]))
        if past: print("  before the coda, closest look and all looks: " + " | ".join(show(A.judge(a[0], b)) for a, b in zip(A.looks(real, real2, group, q), A.looks(got, past, group, q))))
