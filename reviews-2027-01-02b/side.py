"""Side numbers for #5715, #5719, #5720, #5727.  python3 -I side.py FOLDER (as for limits.py)
1. slope of B's next change on A's last change and on A's later change (B cannot have known it), and their difference.
2. how far a change of B is taken back in the next minute: if real changes were unrelated from minute to minute,
   twice that share of a measured change would be reading error."""
import sys, numpy as np
from pathlib import Path
import importlib.util
here = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location("limits", here / "limits.py"); L = importlib.util.module_from_spec(s); s.loader.exec_module(L)
for pr in (5715, 5717, 5719, 5720, 5727):
    q = L.load(sys.argv[1], pr); cl = sorted({r["cluster"] for r in q}); G = L.grams(q, cl)
    rng = np.random.default_rng(pr)
    def two(G):
        T = G.sum(0); o = []
        for c in ((0, 1, 2), (0, 1, 3)):
            c = list(c); o.append(np.linalg.solve(T[c][:, c], T[c, 4])[2])
        return [*o, o[0] - o[1]]
    b = two(G); B = np.array([two(G[rng.integers(len(cl), size=len(cl))]) for _ in range(4000)])
    lo, hi = np.percentile(B, (2.5, 97.5), axis=0)
    print(f"#{pr}", *(f"{n} {v:+.4g} ({l:+.4g} to {h:+.4g})" for n, v, l, h in zip(("last", "later", "last less later"), b, lo, hi)), sep="  ")
    def back(G):
        T = G.sum(0); n = T[0, 0]
        return -(T[1, 4] / n - T[0, 1] * T[0, 4] / n**2) / (T[1, 1] / n - (T[0, 1] / n)**2)
    k = [back(G[rng.integers(len(cl), size=len(cl))]) for _ in range(4000)]
    print(f"      share of B's change taken back next minute {back(G):.3f} ({np.percentile(k, 2.5):.3f} to {np.percentile(k, 97.5):.3f})")
# 3. the limits of limits.py again with calendar dates drawn whole (two recorders can share a date), in units of each program's plant
print("\nslope in units of the plant, whole calendar dates drawn")
for pr, (kind, dose, *_ ) in L.REQ.items():
    q = L.load(sys.argv[1], pr)
    x, y = np.array([r["x_causal"] for r in q]), np.array([r["y"] for r in q])
    unit = dose * y.std() / x.std() if kind == L.SD else dose
    for r in q: r["cluster"] = r["day"]
    cl = sorted({r["day"] for r in q}); G = L.grams(q, cl); rng = np.random.default_rng(pr)
    k = np.percentile([L.slope(G[rng.integers(len(cl), size=len(cl))])[2] / unit for _ in range(4000)], (2.5, 97.5))
    print(f"#{pr}  {len(cl)} dates  {L.slope(G)[2] / unit:+.2f} ({k[0]:+.2f} to {k[1]:+.2f})")
