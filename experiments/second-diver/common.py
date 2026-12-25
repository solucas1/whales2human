"""Shared by worlds.py and second.py: the table of after.py (#2886) and the count of a second whale."""
import csv
import numpy as np
def table(path):
    """Whole moments of every encounter whose call counts: seconds from the call, whales that leave in the next quarter hour, forecast (weights of plan-after.md)."""
    E = {}
    for r in csv.DictReader(open(path)):
        if r['turned'] == '' and r['whole'] == '1': E.setdefault(r['call'], []).append((int(r['moment']), int(r['leave']), np.exp(-8.40 + 1.63 * np.log(1 + int(r['pieces'])) + 1.02 * float(r['rising']))))
    return [np.array(v) for v in E.values() if any(m == 0 for m, _, _ in v)]
def factor(E):
    far = [v[np.abs(v[:, 0]) >= 900] for v in E]; return sum(v[:, 1].sum() for v in far) / sum(v[:, 2].sum() for v in far)
def second(Y, others, g, draws):
    """Y: whales that leave after each call. others: the counts of call-free moments that stand for the rest of the group.
    The whole surplus is put down to the caller, at most one whale for each call. How many leave beyond the first then?"""
    X = np.stack([o[g.integers(0, len(o), draws)] for o in others], 1); q = min(1., max(0., (Y.sum() - X.sum(1).mean()) / len(Y)))
    Z = np.maximum(0, X + (g.random(X.shape) < q) - 1).sum(1); seen = np.maximum(0, Y - 1).sum()
    return dict(usual=X.sum(1).mean(), share=q, seen=seen, alone=np.maximum(0, X - 1).sum(1).mean(), caller=Z.mean(), low=np.percentile(Z, 2.5), high=np.percentile(Z, 97.5), p=(1 + (Z >= seen).sum()) / (draws + 1))
