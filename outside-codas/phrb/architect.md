# Plan: blind count of fresh coda encounters in phr_b_13/15/16 (stratum C1)

02 January 2027, by the research architect (Fable 5.2), before any new file is read. Numbers below are computed from `hours.pkl`, `sample.csv`, `known.csv`; no sound was read for this plan.
**Question.** How many fresh verified coda encounters would a full read of C1 yield, and is that read (about 60 h) worth it? Count only: marks and 2.5 s after them, no outcome of a listener test. The earlier decision to stop the listener test stays whatever comes out.

**Is the probe useless?** No, but it is modest. It cannot change the listener decision; it closes the one hole the earlier probe left (C1 counted as zero from 100 files). Against the public forecast of 100 to 150, the likely verdicts are "not worth it" or "undecided"; only a surprise gives "worth it". It costs 2.5 to 4% of the full read and every file read is part of a full read.
## 1. Frame and draw: simple random, not stratified, not systematic
- Frame: 38,915 files = `hours.pkl` strata C1 + H of the three recorders (13: 13,555, 15: 11,159, 16: 14,201; song season 4,683 / 4,560 / 4,618). The 832 K files (within 6 h of a known mark) stay closed.
- Coverage is even: one file each 37.5 min for 10 to 12.5 months per recorder, one 17.6 day hole in phr_b_13.
- The 32 known eye-verified encounters there do not cluster (two-week counts, variance/mean 1.05, 0.55, 1.04) and show no season (41% in song season, which holds 36% of files). Simulated with them as stand-in, n 1,000: sd of the count is 0.88 simple random, 0.85 systematic, 0.90 by recorder. Nothing to gain.
- A start lies in exactly one file, so under a simple random draw the count of starts is hypergeometric whatever the clustering. That is why simple random is kept: the interval needs no model.
- **Old 100 files (0 starts) enter as the first 100 of the same simple random sample**, at full weight. Draw: `sample.csv` C1 order 101 to 200 (committed, unread), then `default_rng(20270103).permutation` of the other 38,715 files sorted by deployment and time: 900 for stage 1, the next 500 for stage 2. List and sha256 committed before reading. Counts printed by recorder and by song season, for description only.

## 2. Size and the one stop rule (s = starts in all files read, old 100 included)
- Stage 1: 1,000 new files, n = 1,100. **s ≤ 3: NOT WORTH IT** (95% upper bound 274 < 300). **s ≥ 9: WORTH IT** (5% lower bound 166 ≥ 150, estimate ≥ 318). **s 4 to 8: read stage 2.**
- Stage 2: 500 more, n = 1,600. s ≤ 6: NOT WORTH IT (upper 288). s ≥ 12: WORTH IT (lower 169). **s 7 to 11: UNDECIDED.** No third look.
- Chance of each verdict (400,000 draws each; N = true number a full read would yield):

| True N | not worth | undecided | worth | stage 2 needed |
| ---: | ---: | ---: | ---: | ---: |
| 50 | 99.6% | 0.4% | 0.0% | 5% |
| 150 | 61% | 35% | 3.6% | 59% |
| 300 | 4.8% | 33% | 63% | 50% |
| 600 | 0.0% | 0.1% | 99.9% | 1% |

- Stage 1 alone would leave 59% undecided at 150 and 50% at 300; that is what the extra 500 buy. Cost: 1.5 h, or 2.3 h with stage 2, plus at most 10 read-back files per file with a taken mark.

## 3. Estimator and interval
- N = s × 38,915 / n, with the exact (Garwood) 5% and 95% bounds, and Gamma(s + ½, n) beside it for comparison with the earlier probe.
- **Does starts × N_h / n_h count encounters right? Yes.** An encounter spread over several files has one start file only (the file of its first verified coda); later files are struck by the read-back. No length bias in the draw. Long encounters are only more likely to be *found* (more codas, more chances), which is a matter of recall, not of sampling.
- Read-back goes by clock (6 h), not by file count, and through holes. A start whose 6 h window touches a closed K file or the deployment's first 6 h is counted and flagged; the verdict must hold with and without flagged starts, else UNDECIDED.
- Each start is listed with clicks, level and number of verified codas in its file. The count without starts resting on a single mark is printed beside the verdict.

## 4. Recall, in C1's own noise
- 240 plants (existing `plants.csv` calls, no new known file opened) into 80 read C1 files: 40 per recorder half-year cell where possible, half at own level, half 3 dB down. Planted copies are never counted.
- Gate inside C1 alone: own level ≥ 70% overall (120 plants) and ≥ 60% per recorder (40 each). Recall 3 dB down and by song season is printed, not gated. The earlier pooled gate hid 20 of 42 in stratum A; here no pooling with other strata.
- **The verdict uses raw counts.** The question is what a full read with this finder would yield, and that is the raw count. No division by recall: a per-coda recall overcorrects encounters with several codas.
- If the gate fails, NOT WORTH IT is not allowed; the result reads "finder too deaf in C1 to say". WORTH IT still stands.

## 5. Judges
- Two blind judges, cards 3 s before to 2.5 s after, no place, no date. Gates as before: ≥ 80% of each good kind, ≤ 10% of all false, ≤ 20% of each false kind.
- **Every batch, read-back included, carries the full hidden set: 30 good (15 eye calls, 15 plants in C1 noise) and 50 false (from phr_b recorders first).** A judge truly at 90% good / 5% false passes 97% / 96% of the time; with the old 8 / 18 cards it was 81% / 77%.
- If a batch misses the gate: once more with a fresh pair of judges and a fresh hidden set. If it misses again, count twice: all isolated marks of that batch taken, and none taken. Same verdict both ways stands; otherwise UNDECIDED (judges). This holds for read-back batches too, where it only decides which starts are struck.

## 6. Wording each verdict allows
- WORTH IT: "a full read of C1 would yield at least 150 fresh verified encounters (95%), best estimate X." Not: that 300 is reached, that a listener test would work, that these are sure sperm whale codas.
- NOT WORTH IT: "a full read with this finder would yield fewer than 300 (95%), best estimate X." Not: that few whales pass Pearl and Hermes, not the number that exists.
- UNDECIDED: the interval only. Not "about 300", not "half way there".
- Never: "N encounters exist". Always: "found by this finder and two judges".

## Errors of the earlier probe this plan avoids
1. A verdict from the best estimate with an unread stratum counted as zero: here verdicts come from bounds only.
2. A raw count read as the number that exists (true number about 1.5 times larger).
3. A recall gate passed pooled while one stratum was under it.
4. A read-back batch too small to test the judges (8 good, 18 false).
5. One doubtful find carrying most of the estimate (57 of 100), and a find of another species counted: starts are listed one by one, single-mark starts shown apart.
6. Forgetting that 300 is soft by a factor of two: the thresholds 150 and 300 are that band.

**Assumed, not verified:** 5.5 s a file; that 50 false cards from phr_b and 15 unused eye calls exist (else fill from phr_b_08 to 12 and say so); that K files are the only closed ones in the frame.
