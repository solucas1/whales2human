"""After the public score of T-3198: the same score with each encounter left out, and with other moves. python3 -I after_loo.py ANSWER_FOLDER DATA [SEED]"""
import importlib.util, multiprocessing, pathlib, sys, pickle
import numpy as np
F, D = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); s = importlib.util.spec_from_file_location("answer", F / "answer.py"); A = importlib.util.module_from_spec(s); sys.modules["answer"] = A; s.loader.exec_module(A)
if len(sys.argv) > 3: A.SEED = int(sys.argv[3])
if __name__ == "__main__":
    data = A.load(D); group = A.encounters(data); first = A.names(data, group)
    for r in data: r.sealed = False
    moves = A.draw(data, False)
    with multiprocessing.get_context("fork").Pool(4) as p: got, real = (p.map(A.measure, [(r, m, False) for r, m in zip(data, x)], chunksize=1) for x in (moves, [np.zeros(1)] * len(data)))
    main = {q: (A.table(real, group, q)[0], A.table(got, group, q)) for q in A.QUESTIONS}; limit = A.limits({q: v[1] for q, v in main.items()}); show = lambda j: f"{j['x']:+.4f} ({j['low']:+.4f} to {j['high']:+.4f}) p {j['p']:.3f}"
    print("seed", A.SEED, "limits", limit)
    for q, (t, y) in main.items():
        print(f"{q}: {show(A.judge(t, y))}", flush=True); out = []
        for e in range(len(first)):
            if not t[e, 1]: continue
            k = np.arange(len(first)) != e; j = A.judge(t[k], y[:, k]); out.append((j, first[e], max(-j['low'], j['high']) <= limit[q]))
        for name, key in (("lowest", lambda v: v[0]['x']), ("highest", lambda v: -v[0]['x']), ("smallest p", lambda v: v[0]['p']), ("largest p", lambda v: -v[0]['p'])): v = min(out, key=key); print(f"   {name} without {v[1]}: {show(v[0])}")
        print(f"   within the limit of 'no change' in {sum(v[2] for v in out)} of {len(out)}; p <= .05 in {sum(v[0]['p'] <= .05 for v in out)}; not within without: {[v[1] for v in out if not v[2]]}")
