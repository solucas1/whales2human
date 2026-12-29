# Plan · Do sperm whales heard from different sides start codas together?

@solucas1 with Claude Code, 29 December 2026. Chosen by Claude Fable 5.2, carried out by Claude Opus 5.6. Main `ee763cfd00`. **Public before any count of these pairs over the whole material.** One score, after three gates. A gate that says stop ends the work, unscored.

## 1. Question

At Blake Escarpment, after a coda begins, does a whale **in another direction** start one in the first second more often than in seconds 1 to 3? This asks about starting together, not about answering. It passes no listener check and moves no progress bar.

- **Closest result:** our [near-starts](../near-starts/plan.md), the same recorders and finder, for whales under 4 degrees apart. Undetermined, because it hangs on a correction for pairs the finder misses: 1.33 as counted, 3.19 corrected. It did not count pairs from two sides.
- Others: T-737 and T-865 (tags off Dominica, 2.54; 3.58 in these bins). T-1437 (Hawaii, by direction, 1.19, 0.63 to 2.25). #1475 (Hawaii, one day: 1.08; after the fact 1.46, 1.14 to 1.86, for whales 4 degrees or more apart, against 0.67 for nearer ones). That second number is the lead this study tests on new whales.
- **Shared encounters:** all of them with near-starts, T-3198, T-3213 and T-1524. Independent of Dominica and Hawaii only.
- **New here:** direction tells the two callers apart even when their codas overlap, so no correction is needed.

| If this is true | Side by side | From two sides (this study) |
| --- | --- | --- |
| Whales of a group join each other | excess | excess |
| Only a shared busy moment | 1 | 1 |
| The finder makes up second voices, or its correction is wrong | excess | 1 |
| Only whales side by side join | excess | 1 |

The last two rows cannot be told apart here.

## 2. Data and pairs

BLE2018-384 and BLE2019-705, the 13,075 recordings within three hours of whales, as in near-starts (285 GB from NOAA's open bucket, streamed, no sound kept). The click tables of near-starts are used again; `apart.py same` compares them with fresh ones. Rows of clicks by `voices.rows`, unchanged. Days on which #2069 heard other animals are out.

**A row counts** if it has 5 to 20 clicks and a usual gap of 0.1 s or more (many faster rows are no codas), and does not begin during or within 0.5 s after a row from the same direction (under 4 degrees). The last rule stops the second half of a split coda from being a start of its own.

**A pair** is two such rows of one recording:

- horizontal bearings 8 degrees or more apart, and 4 degrees or more in all. An echo off the surface keeps the bearing;
- at least one row *clean* (steady pulse spacing of a sperm whale, near-starts section 2). Both clean: beside it, no vote;
- not the same rhythm (`voices.echo`).

No rule looks at the time between the two. **Encounter:** recordings under 48 h apart, both recorders together, chained over **all** recordings read.

## 3. Count and test

- J: later codas with a partner starting 0 to 1 s before. W: cells (later coda, second 1 or 2) with one. **Ratio = J / (W/2).** No correction.
- **p:** every start moved on its own by up to 3 s either way, 2,000 times. This keeps the busy moments and the whales, and wipes out joining.
- **Interval:** 95%, encounters drawn again 2,000 times.

| Outcome | Words |
| --- | --- |
| p under .05 and the interval above 1 | **Found:** whales heard from different sides start codas together |
| the same, but under 1.5 without some one encounter | add: rests on one encounter |
| otherwise, upper end under 2.98 | **Weaker than on the tags** |
| otherwise | **Undetermined** |

2.98 is the tags' number without pairs that share a click (T-1437), as in near-starts.

## 4. Gates

- **A. Enough cases, lags hidden** (`apart.py gate`): 12,900 recordings read, 75 later codas with a partner within 10 s, 10 encounters. And made-up studies on these very rows (starts moved, then joining put in): a true ratio of 2.54 is found in 60% or more, a ratio of 1 in 5% or less. The program prints no lag and no real J or W.
- **B. The finder sees overlap** (`plant`): listed codas put 0 to 3 s after another from 8 degrees or more away, in the sound. Recovery in the first second over seconds 1 to 3: 0.80 or more, upper end 1.10 or less.
- **C. One coda does not make two callers** (`single`): listed codas alone give no pair. Among the clicks of other recordings at most 0.2% do.

## 5. Beside the score, no vote

Each encounter left out. Over the plants' recovery. Both rows clean. Lags from 0.15 s on. Without pairs in which three clicks share one delay (echo off a slope). Each recorder. Bearings 20 degrees apart. Pairs per second out to 10 s.

## 6. How it can fool us

- **Echoes from the slope** come from another bearing. Rhythm rule, gate C, and the stricter rule beside the score.
- **Callers apart may belong to other groups.** Then "weaker" says little about joining inside a group.
- **Rows that are no codas.** One clean row is enough for the vote, so the both-clean count stands beside it.
- **Not separable:** both answering a third whale or an outside event.

## 7. Seen before this plan

In 12 recordings with the most listed codas: 17 later codas with a caller 4 degrees or more apart within 10 s (both clean), 38 (one clean), 71 (any), in 3 recordings. The rules above are stricter. No lag was seen. The finder's thresholds were tuned on this place. The programs were tried on made-up rows only.

After the score: a second program from this text alone and a check by another model, then publication, whatever it says.

## 8. Outcome, 29 December 2026: stopped before the score

No lag was printed and no score made. The question stays **open** at this place.

- Gate A passed as written ([gate.txt](gate.txt)): 211 later codas in 21 encounters. **But the gate counted rows, and most of the callers apart are no codas.** Both rows clean: 10 later codas in 4 encounters, 6 of them in one.
- How we know ([partners.txt](partners.txt), written after the gate): of the rows from another side near a clean row 7% are clean. Known codas are clean in 68%, any other row of the place in 2%. By three measures of the pulses about 6 to 17% of these partners are codas, so some 14 to 38 of 225.
- A score would mostly compare codas with pieces of hunting trains, which join nobody. It would read "weaker than on the tags" even if whales join. The power in gate.txt holds only if every row is a coda, so it does not count.
- Gate C passed ([single.txt](single.txt)): one coda never made a second caller from another side, 0 of 382 found alone and 0 of 1,711 among other clicks. Gate B was not run.
- The tables of near-starts are right where we made them again: 345 recordings, no difference that can make a row ([same.txt](same.txt)).

**Missing:** recordings with direction in which two whales in clearly different directions exchange codas, 75 or more later codas with both callers shown to be codas, in 10 or more encounters. These two recorders do not have them. So the near-starts lead has no control here.
