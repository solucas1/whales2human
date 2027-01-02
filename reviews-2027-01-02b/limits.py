"""What could the next-minute tests of @kviz781 have missed?  Reads their own case lists.

python3 -I limits.py FOLDER [RUNS]
FOLDER/<PR>/score.py is the scoring program of that pull request, FOLDER/experiments/whale-minutes the table.
For each request: the published numbers again, the dose its power check plants in the units of the data,
the 95% limits of the slope (whole recorder-days drawn), and how often a planted answer meets
(a) the rule for P1 alone and (b) the whole written rule with G1 to G4.
Planted worlds: the fitted answer is taken out, a known one is put in, and then either whole days are
drawn with replacement ("drawn") or the leftover of each day gets a random common sign ("signs").
"""
import importlib.util, math, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

V = ("one", "x_self", "x_causal", "x_future", "y")
SD, PLAIN = "sd", "plain"
# request: (kind of plant, size in the program, the filters of G3, name of the G4 group)
REQ = {
    5698: (SD, -.10, "mid", "site"), 5704: (SD, .10, "mid", "site"), 5712: (SD, -.10, "wide", "site"),
    5714: (PLAIN, .50, "mid", "site"), 5715: (PLAIN, .10, "wide", "site"), 5717: (SD, -.10, 2000., "recorder"),
    5719: (PLAIN, .10, 1000., "recorder"), 5720: (PLAIN, .10, 1000., "recorder"),
    5727: (PLAIN, .05, "wide", "site"), 5728: (SD, .10, "wide", "site"),
}


def load(folder, pr):
    spec = importlib.util.spec_from_file_location(f"s{pr}", Path(folder) / str(pr) / "score.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.load_quads(Path(folder) / "experiments" / "whale-minutes")


def grams(rows, clusters):
    """one 5x5 table of products for each cluster: everything below follows from it"""
    at = {c: i for i, c in enumerate(clusters)}
    G = np.zeros((len(clusters), 5, 5))
    if rows:
        M = np.array([[1., r["x_self"], r["x_causal"], r["x_future"], r["y"]] for r in rows])
        k = np.array([at[r["cluster"]] for r in rows])
        for i in range(len(clusters)):
            A = M[k == i]
            G[i] = A.T @ A
    return G


def sse_out(G, cols):
    """squared error of each cluster when the line is fitted on all others. G: clusters x 5 x 5"""
    c = list(cols)
    R = G.sum(0) - G
    b = np.linalg.solve(R[:, c][:, :, c], R[:, c, 4][..., None])[..., 0]
    return G[:, 4, 4] - 2 * np.einsum("ij,ij->i", b, G[:, c, 4]) + np.einsum("ij,ijk,ik->i", b, G[:, c][:, :, c], b)


def gains(G):
    G = G[G[:, 0, 0] > 0]
    if len(G) < 2:
        return None
    s0, sc, sf = sse_out(G, (0, 1)), sse_out(G, (0, 1, 2)), sse_out(G, (0, 1, 3))
    return s0, s0 - sc, sf - sc


def p1(G, rng, n=4000, boots=1000):
    s0, c, net = gains(G)
    S = rng.choice((-1., 1.), (n, len(c)))
    pc = (1 + (abs(S @ c) >= abs(c.sum()) - 1e-12).sum()) / (n + 1)
    pn = (1 + (abs(S @ net) >= abs(net.sum()) - 1e-12).sum()) / (n + 1)
    W = rng.multinomial(len(c), np.full(len(c), 1 / len(c)), boots)
    lo = np.percentile(100 * (W @ c) / (W @ s0), 2.5)
    gc, gn = 100 * c.sum() / s0.sum(), 100 * net.sum() / s0.sum()
    ok = gc >= .5 and lo > 0 and pc < .01 and gn > 0 and pn < .01
    return ok, gc, pc, gn, pn


def gates(Gs, groups):
    for g, G in Gs.items():
        if g == "G4":
            G = np.array([G[groups == k].sum(0) for k in np.unique(groups)])
        r = gains(G)
        if r is None or r[1].sum() <= 0 or r[2].sum() <= 0:
            return False
    return True


def slope(G):
    T = G.sum(0)
    return np.linalg.solve(T[:3, :3], T[:3, 4])


def plant(G, b, size, sign):
    """y = fit without A + size * x_causal + sign * leftover"""
    L = np.eye(5); L0 = np.tile(L, (len(G), 1, 1))
    s = np.broadcast_to(np.asarray(sign, float), (len(G),))
    # new y written in (one, self, causal, future, y): s*y + (1-s)*(b0+b1*self) + (size - s*b2)*causal
    L0[:, 4, 4] = s; L0[:, 4, 0] = (1 - s) * b[0]; L0[:, 4, 1] = (1 - s) * b[1]; L0[:, 4, 2] = size - s * b[2]
    return L0 @ G @ L0.transpose(0, 2, 1)


def work(a):
    folder, pr, runs = a
    kind, dose, g3, g4 = REQ[pr]
    q = load(folder, pr)
    cl = sorted({r["cluster"] for r in q})
    sub = {"P1": q, "G1": [r for r in q if r["kind"] == "sperm"],
           "G2": [r for r in q if r["dpulses"] is not None and r["dpulses"] >= .5],
           "G3": [r for r in q if (round(r["dist3d"], 6) <= g3 if isinstance(g3, float) else
                                    round(r["angle"], 9) >= 45 and (g3 == "wide" or round(r["angle"], 9) <= 135))],
           "G4": q}
    Gs = {k: grams(v, cl) for k, v in sub.items()}
    groups = np.array([{r["cluster"]: r[g4] for r in q}[c] for c in cl])
    rng = np.random.default_rng(pr)
    x, y = np.array([r["x_causal"] for r in q]), np.array([r["y"] for r in q])
    unit = dose * y.std() / x.std() if kind == SD else dose
    out = [f"#{pr}  {len(q)} cases, {len(cl)} days, planted in the program: {unit:+.4g} per unit of A"
           + (f" ({dose:+.2f} of the spreads; spread of A {x.std():.4g}, of B {y.std():.4g})" if kind == SD
              else f" (spread of A {x.std():.4g}, of B {y.std():.4g}; {unit * x.std() / y.std():+.3f} of the spreads)")]
    ok, gc, pc, gn, pn = p1(Gs["P1"], rng, 10000, 5000)
    out.append(f"   as published: gain {gc:+.4f}% p {pc:.4f}, net {gn:+.4f}% p {pn:.4f}")
    P = {k: G.copy() for k, G in Gs.items()}
    L = np.eye(5); L[4, 2] = unit
    P = {k: L @ G @ L.T for k, G in Gs.items()}
    ok, gc, pc, gn, pn = p1(P["P1"], rng, 10000, 5000)
    out.append(f"   its power check: gain {gc:+.4f}% p {pc:.4f}, net {gn:+.4f}% p {pn:.4f};"
               f" rule for P1 {'met' if ok else 'NOT met'}, G1 to G4 {'met' if gates({k: v for k, v in P.items() if k != 'P1'}, groups) else 'NOT met'}")
    b = slope(Gs["P1"])
    bs = []
    for _ in range(4000):
        i = rng.integers(len(cl), size=len(cl))
        bs.append(slope(Gs["P1"][i])[2])
    lo, hi = np.percentile(bs, (2.5, 97.5))
    out.append(f"   slope {b[2]:+.4g} ({lo:+.4g} to {hi:+.4g}), in units of its plant {b[2] / unit:+.2f} ({min(lo / unit, hi / unit):+.2f} to {max(lo / unit, hi / unit):+.2f})")
    top = Gs["P1"][:, 0, 0]; big = int(top.argmax())
    keep = np.arange(len(cl)) != big
    out.append(f"   largest day {cl[big]}: {int(top[big])} cases ({100 * top[big] / top.sum():.0f}%), slope without it in units of the plant {slope(Gs['P1'][keep])[2] / unit:+.2f}")
    for m in (0, 1, 1.5, 2, 3):
        line = f"   {m:>3} x its plant:"
        for how in ("drawn", "signs"):
            a1 = a2 = 0
            for _ in range(runs):
                if how == "drawn":
                    i = rng.integers(len(cl), size=len(cl))
                    W = {k: plant(G[i], b, m * unit, 1.) for k, G in Gs.items()}; gr = groups[i]
                else:
                    s = rng.choice((-1., 1.), len(cl))
                    W = {k: plant(G, b, m * unit, s) for k, G in Gs.items()}; gr = groups
                if p1(W["P1"], rng, 1000, 400)[0]:
                    a1 += 1
                    a2 += gates({k: v for k, v in W.items() if k != "P1"}, gr)
            line += f"  {how}: P1 {100 * a1 / runs:5.1f}%, whole rule {100 * a2 / runs:5.1f}%"
        out.append(line)
    return "\n".join(out)


if __name__ == "__main__":
    runs = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(work, [(sys.argv[1], pr, runs) for pr in (5717, 5719, 5720, 5698, 5704, 5712, 5714, 5715, 5727, 5728)]):
            print(r, flush=True)
