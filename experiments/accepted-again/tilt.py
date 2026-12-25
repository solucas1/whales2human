"""After #2968, no vote: the forecast of part 2 again, its weights learned from the corrected tracks of AMAR384.

    python tilt.py          (from this folder; needs ../lander-moved/tables/development-whales.csv of #2968)

AMAR384 tilted in autumn 2019. It is in the learning table only (2018-2019), so only the weights can change; the
whales that are foretold (2017-2018 and 2019-2020) are the same rows as before. Same arithmetic as hour/again.py.
"""
import hashlib
from pathlib import Path
import numpy as np
from widen import again, grouped, show

NEW = Path(__file__).resolve().parents[1] / "lander-moved" / "tables"
NEW_SUM = "dbd862edf3b6d3e7942e819811a20dd1345dba2a94364692213532724ebca08f"


def tables(corrected):
    old, sums = again.TABLES, dict(again.SUMS)
    test = again.load("test")
    if corrected:
        again.TABLES, again.SUMS["development"] = NEW, NEW_SUM
    learn = again.load("development")
    again.TABLES, again.SUMS = old, sums
    return {"development": learn, "test": test}


if __name__ == "__main__":
    for corrected in (False, True):
        t = tables(corrected)
        print(f"\nWEIGHTS LEARNED FROM {'THE CORRECTED TRACKS (#2968)' if corrected else 'THE PUBLISHED TRACKS'}: "
              f"{len(t['development']['hour'])} whales, {sum('AMAR384' in r for r in t['development']['recording'])} of them on AMAR384")
        for far in (False, True):
            for m in again.MEASURES:
                sides = [again.Side(t[n], m, far) for n in ("development", "test")]
                r = again.steps(*sides, *(t[n][m][s.rows][:, None] for n, s in zip(("development", "test"), sides)))
                week = np.asarray(sides[1].t["week"])[sides[1].scored]
                gains = {k: float(again.gain(r[k]["error"], r[k]["square"])[0]) for k in ("G0", "G2")}
                print(f"{m}{', only whales too far to be the same' if far else ''}: weight {r['G0']['w'][0]:.2f}, {sides[0].scored.sum()} whales learned from; "
                      f"published opponent {gains['G0']:.1%}, harder opponent {gains['G2']:.1%}, {gains['G2'] / gains['G0']:.0%} of the gain left")
                low, high = again.interval(r["G2"]["error"], r["G2"]["square"], week)
                print(f"    as in again.py, weeks drawn: harder opponent {gains['G2']:.1%} ({low[0]:.1%} to {high[0]:.1%})")
                show("    by widen.py", *grouped(week, (r["G2"]["square"] - r["G2"]["error"])[:, 0], r["G2"]["square"][:, 0]))
