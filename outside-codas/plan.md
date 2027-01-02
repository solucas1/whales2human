# Plan: how many unread coda encounters does open sound outside the Gulf of Mexico hold? A blind probe

02 January 2027 14:14 UTC, written after 4 trial files (sample A 1 to 4, no marks in them, they stay in the sample) and before any other. Design by Fable 5.2: architect-design.md, whose rules hold except where named here. Owner @solucas1, by Claude Code (Opus 5.6).

Question: do fresh encounters outside the Gulf reach the 300 that the listener question of the design (does a steadily clicking whale fall silent more often after a coda, rise of 10 in 100, p .01, 80% power) needs? No outcome after a coda is looked at: marks and 2.5 s after them only. Nothing within 6 h of any mark of T-2994, T-3086, T-3886, or of the roster and candidates of #5023 is opened.

Known before: public tables forecast about 209, and the chance of GO at that truth is 3 in 100. The probe is run for a measured rate, and for a list that may help #5023.

Frame (sizes as in the design): A 1,356, B 5,718, C1 38,915, C2 30,415, D 177,325 files of 37.5 min. sample.csv sha256 ab882f18e01098fe7fd1cb5beed87b1bb3403f160e31e2a9f15a06838e5b6769, seed 20270102. Programs: a6d5333e11a189be.
Slice 1: first 160 A, 100 B, 100 C1, 20 C2, 20 D. Slice 2: next 120 A, 80 B, 100 C1.
Start = first verified coda of a sample file with no verified coda in the 6 h before at that deployment. Verified = isolated (written rule of #5023) and both blind judges say "call".
Encounters: N_h x starts / files read. Interval by Gamma(starts + 1/2, n). N_H = A + B + C1.
GO if the 5th percentile of N_H >= 300. STOP if the estimate < 150, or a gate fails. Otherwise slice 2, then GO or STOP by the same 300. No third look.
Gates: judges take >= 80% of each known-good kind, <= 10% of all known-false and <= 20% of each false kind. Recall of plants 3 dB down >= 50%.

Notes, 02 January 2027 14:55 UTC, slice 1 read, before any card was judged: (1) Judges see all marks, isolated or not, at most the first 10 of a file. Only isolated ones count by the plan. (2) Known-false cards: 15 amsam_a_01, 15 phr_b, 10 Kona, and 10 of Kauai, Pearl and Hermes A and Saipan instead of 10 inside humpback song. (3) Recall of plants: 68 of 120 (57%) 3 dB down, 99 of 120 (83%) at their own level: passed. (4) Two files had a piece that could not be cut out; they were read again in one go, nothing is lost. (5) 400 files hold at most 8 starts in A, 1 in B, 0 in C1, so N_H is at most 8 x 1,356/160 + 1 x 5,718/100 = 125: STOP by the plan whatever the judges say. Judging goes on only to report a verified rate. No key file is written before the words are in.

## Result, 02 January 2027 15:00 UTC

400 sample files (250 h of sound, no second lost) and 34 files before the finds read. 41 marks in 13 files, 16 of them isolated, in 9 files; 26 taken by both judges. Six encounter starts by the plan: A 5 of 160, B 1 of 100, C1 0 of 100, C2 0 of 20, D 0 of 20. Two more files with a verified coda lie 33 and 90 minutes after an earlier verified one.
N_H = 5 x 1,356/160 + 1 x 5,718/100 + 0 = 100, 5 to 95%: 76 to 896. Under 150: **STOP**. With C2 and D the range is 463 to 18,273, which says nothing.
One of the six (kauai_a_01, 10 December 2009) has no sound under about 8 kHz and speeds up; it is most likely another species. Without it 5 starts, N_H 91 (69 to 884). Marks that are not isolated counted too: 8 starts, 117.
What the range leaves open: no start in 100 files of C1 still allows several hundred there. The probe does not show that few encounters exist, it shows that they are too thin to collect 300 at a price we know: A 32 files an encounter (90% range 15 to 81), B 100 (one find, 21 to 1,950), C1 none in 100.
Judges: first batch good 24 of 30, plants 30 of 30, known-false 4 of 50 (2 of 10 in the kind "other"): passed, at the limit twice. Second batch (read-back, part of the same cards): good 6 of 8, known-false 2 of 18: under the gate. It would only change which starts are struck by an earlier mark.
Nothing after 2.5 s behind a mark was drawn, no outcome looked at.

Corrections after the independent check (Fable 5.2, same day; it recounted strata, draw, distances, starts and interval and found them the same):
- 100 is a count of what finder and judges let through. The finder finds 83% of plants at their own level, the judges keep 80% of known calls, so the true number in A and B is about 1.5 times larger, and larger still with codas that are not isolated. In A alone plants 3 dB down were found in 20 of 42, under the gate that holds only for all strata together.
- STOP rests on the best estimate, in which C1 (38,915 files of new recorders at Pearl and Hermes Reef) counts as zero. 100 files cannot say that: about 0.4 finds were expected there. The middle of the interval is about 237. A and B came out above the forecast (99 against 53).
- 57 of the 100 come from one find in B (hawaii_k_30), five fading clicks inside other clicking: doubtful. The kauai_a_01 find is no coda. Three or four starts are sure: cross_a_02, phr_b_10, saipan_a_03, and phr_b_11 probably.
- The 300 is soft by about a factor of two either way.
- The second batch of cards is under the gate. Without it 8 starts and 117.
