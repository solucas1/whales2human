#!/usr/bin/env python3
"""python3 jobs.py > jobs.csv      the 160 old calls and, in every block of T-PRNUM with a fresh mark, the first mark that both readers took, else the first that both struck out"""
import csv, gzip, sys
import chains as C, fetch as F
U = C.units(); N = [(r["file"].split("/")[0], F.w.clock(r["file"]), r["file"]) for r in csv.DictReader(gzip.open(C.CM / "recordings.csv.gz", "rt"))]; W = csv.writer(sys.stdout, lineterminator="\n"); W.writerow("unit what at file".split())
def files(u, at): c = U[u]["zero"] + at; return " ".join(f for d, t, f in sorted(N, key=lambda x: x[1]) if d == U[u]["rec"] and t < c + 51 * 60 and t + 3600 > c - 34 * 60)
for i in range(160): W.writerow([f"case_{i}", "old", 0., files(f"case_{i}", 0.)])
a, b = [{r["card"]: r["word"].strip() for r in csv.DictReader(open(C.CM / f))} for f in ("words_A.csv", "words_B.csv")]; K = [r for r in csv.DictReader(open(C.CM / "cards-key.csv")) if r["what"] == "fresh"]; K.sort(key=lambda r: (int(r["block"]), float(r["at"]))); seen = set()
for word in ("call", "not"):
    for r in K:
        if a[r["card"]] == b[r["card"]] == word and r["block"] not in seen: seen.add(r["block"]); u = "pool_" + r["block"]; W.writerow([u, "fresh" if word == "call" else "struck", r["at"], files(u, float(r["at"]))])
