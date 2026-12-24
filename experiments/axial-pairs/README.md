# Two whales at once on the OOI Axial Base hydrophones: stopped before any score

**Question.** Does a sperm whale end its hunt sooner after another ends its own? HYDBBA303 (190 m deep) hangs over HYDBBA302 (2,607 m), so two whales separate by the delay between the two. Rules: [plan.md](plan.md), with amendment 1.

**Outcome: abstained.** The program cannot place the ends of dives well enough on days with a group. No whale's end was compared with another's on any day, and no day of 2023 or later was turned into dives. This says nothing about what whales do.

| check, 2022 days only | result | limit |
|---|---|---|
| planted copies back as one dive, end within 60 s (v1) | 18 of 40 (45%) | 80% |
| no false second dive (v1) | 31 of 40 (77.5%) | 95% |
| copies cut on one hydrophone that are refused (v1) | 2 of 20 | 18 of 20 |
| caller ends confirmed by two model judges who saw pictures only | 16 of 20 | 16 |
| mid-dive moments they called an end | 1 of 20 | at most 4 |

**Why there was no second run.** Amendment 1 allowed one repair. A narrow search along the found lines (v2) did no better on the tuning plants. Then the program was given each planted whale's true line (`v2/ceiling2.py`): the best of eight search rules put the end within 60 s for 53% of the copies v1 finds (62% if the point where the planted clicks thin out also counts), still below 80%. These rules use click times only; another method might do better. The final draw (seed 20261231) was not used.

**A shortcut that would have passed for the wrong reason.** Choosing clicks by sound kept 83 to 100% of a planted whale's top clicks and mostly 0 to 8% of the others (ten copies tried). But copies come mostly from other days and carry that day's noise; the one checked copy from the same day gave 83% against 27%. Among real whales of one day the figures are 55 to 65% against 39 to 42% (`v2/vreal.py`). It was dropped.

**What may be useful to others.** `census-2022.csv` and `census.csv` (2023 and 2024) list each slot: 2022 has 270 days with sound, 64 with a whale, 20 with two or more; 2023 and 2024 have 682, 170 and 52, from four 5-minute slots a day. On the bottom hydrophone the surface echo of the same clicks makes a second line and looks like a second whale.

**What is missing.** A third hydrophone in time with these two, or an array that gives direction, so that a whale can be followed through the clicks of a group. Of 49 usable ends found in 2022, 33 came from the two busiest days, where the planting was done; quieter days were not tested by themselves and gave few ends.

**Limits.** One site, 2022 only. No human has listened to this sound; the judges were models. Copies are click times and spectra placed in a real day, not sound.
