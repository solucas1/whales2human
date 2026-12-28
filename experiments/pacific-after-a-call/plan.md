# Plan: after another whale's call, do the hunting whales of Pearl and Hermes Reef click more slowly?

> **Withdrawn on 28 December 2026, 23:45 UTC. The count was not made.** No sound from 1 to 16 s after these calls was read (the pictures of the blind look end 0.6 s after a call). After this plan was public, [T-4480](https://github.com/DenisSergeevitch/whales2human/pull/4480#issuecomment-8167359251) was scored: no slowing in the Gulf of Mexico, −0.6% (−1.4 to +0.1). We stop because of that result, not because of anything in our data. Our count would see less than the Gulf did: with no effect it would rule out a slowing by 3% in 73 to 95 of 100 made-up studies, one by 1.5% in 25 to 47. The blind look is done (16 of 167 struck, [looks.csv](looks.csv), 151 calls in 27 encounters left), and worlds 1 to 9 have passed ([worlds.txt](worlds.txt)). The second program ([second.py](second.py)) finds the same 250 listeners, but it was fitted to the published list on the way, so it is not fully independent. The plan can still be run if a reason comes up. `score.py` was never written.

@solucas1 with Claude Code (Claude Fable 5.2 designed the study, Claude Opus 5.6 carries it out) · 28 December 2026 · public before any sound after a call was read

## The question

At Blake Escarpment whales that hunted near a caller clicked about 3% more slowly in the 15 s after another whale's call ([T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198), *p* = .064 after correction for four questions). That is a lead. [T-4480](https://github.com/DenisSergeevitch/whales2human/pull/4480) by @sergey-nechaev asks it again in the Gulf of Mexico. We ask it at a third place, on seabed recorders of the Pacific. **We froze this plan without looking for the result of T-4480.**

| | |
| --- | --- |
| The sound | the first call after 120 s or more without one |
| Time of the forecast | the last click of the call |
| Caller | some whale nearby. One microphone cannot tell which |
| Whales that are forecast | *listeners*: rows of even clicks that run up to the call, found from the sound before it alone |
| Behavior and time | the pace of their clicks from 1 to 16 s after the call, against their own pace in the 15 s before it |
| Expected | slower |
| Compared with | the same count at three quiet places one to one and a half minutes earlier |
| Unit | the encounter: calls less than 6 h apart at one recorder |
| Strongest rival | the shared situation: whales that hunt together change pace with the phase of the dive, and calls come at certain phases. That predicts a ramp through the quiet places that carries on. An answer predicts flat places and a step at the call |

## What we have seen

- Names, places and times of the calls, from public tables. Clicks up to 0.02 s before the first click of each call, and nothing later. (Those who made the tables have of course read the sound around the calls, for other questions.)
- The listeners before the calls, and the count at the place half a minute earlier ("place 1"): 128 numbers, mean −0.7%, chance of so low a mean .06. So place 1 is seen and leans one way. This is why the plan compares with fresh places.

## Data

**Sound:** NOAA Pacific Islands Fisheries Science Center, *PIPAN 200 kHz Data*, [doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95), CC0 1.0 ([SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)), read by byte range from the public bucket.

**Calls:** the tables of [T-2994](../../theories/current/deep-callers.md) and [T-3086](../../theories/current/who-calls-next.md) by @Tenischev, with the mended click finder, and of [T-3886](../../theories/current/postcoda-departures.md) by @rskvazh ([choose.py](choose.py), [known.csv](known.csv)). Left out: `amsam_a_01`, `hawaii_k_33`, `hawaii_k_36` and `saipan_a_07`, where the eye had struck out half or more of the calls or the recorder had no vote, the Atlantic recorders, and calls already struck out by eye. 714 calls begin a bout. 26 lie at the edge of a file and 14 near a rest of the recorder. **674 calls in 87 encounters** are left ([calls.csv](calls.csv)).

**Closest results.** T-3198 and T-4480 (above). [T-1415](../../theories/current/hawaii-coda-effect.md), towed array off Hawaii: −0.2% (−3.1 to +2.7). [T-2415](../../theories/failed/coda-echolocation-pause.md), tags off Dominica: +2.6% after 34 codas, *p* = .30. [T-2950](https://github.com/DenisSergeevitch/whales2human/pull/2950) measured pace at PIPAN recorders, not around calls. **Shared encounters:** all with the three tables above, which asked about dives and about who calls next. None with T-3198, T-4480 or T-1415.

## Rules

**Rules 2 to 8a of T-4480 stand unchanged** ([their plan](https://github.com/sergey-nechaev/whales2human/blob/642ac7de6f4827a6f4ac6ed69aaec8ad041ae4b6/experiments/pace-after-call/plan.md)): clicks, likeness, steps, rows, listeners, how a row is followed, how clicks of known calls are struck, the cut at ±.06, one number for each call (the mean over its listeners that are not lost). [locked.py](locked.py) is their program at that commit, byte for byte. The click finder is its Pacific version ([whale.py](../deep-callers/whale.py), 200 kHz) with the running sum in 64 bits.

**The listeners are fixed now:** [250 at 167 calls in 28 encounters](listeners.csv), 25 of them at Pearl and Hermes Reef.

Three things differ, each for a reason:

1. **A blind look first.** Only 13 of the 167 calls were ever looked at, and at this reef the eye struck 19 of 89. A piece of a hunting whale's own even clicking that passes for a call could make a slowing. So all 167 are shown as pictures in an order drawn by lot, without place or date, from 2.2 s before the first click to 0.6 s after the last one. The agent writes "call" or "not": a group that stands by itself, not a piece of a train or clicks of several whales. Struck calls have no vote. **If fewer than 20 encounters or 100 calls are left, we do not count.**
2. **No lot.** T-4480 draws five calls of an encounter before it knows where listeners are. Here that would leave 48 calls. We take every call. The number *a* of an encounter is the mean over its calls that have a number, its weight *w* the number of its calls with a listener, five at most. Five encounters of June 2020 hold 72 of the 167 calls.
3. **Fresh quiet places.** Place *k* lies *k* times (16 s + the length of the call) before the call. Places 2, 3 and 4 lie wholly in the two minutes without a call and have not been read. A place is dropped if it needs sound from before second 2 of the file or if the recorder rested there. All calls of an encounter that were not struck lend their places, with a listener at the call or not. *b* is the mean of all numbers of these places of an encounter. An encounter without one takes the weighted mean of the others.

**The count.** *D* = Σ *w*(*a* − *b*) / Σ *w*. Chance: *w*(*a* − *b*) of every encounter keeps or changes its sign by lot, 100,000 times, one-sided. Limits (95%): encounters drawn with replacement, 10,000 times. *D′* is the same with the clicks behind places 2 to 4 made fainter by rule 8a of T-4480, until as many are missing as after the calls. A *visit* joins encounters at one recorder that are less than 7 days apart.

| We say | if |
| --- | --- |
| **slower after a call than in the minutes before it** | *p*(*D*) ≤ .01, *p*(*D′*) ≤ .05, and *p*(*D*) ≤ .05 with visits as units, and world 2 below shows no drift |
| **slower, but missing clicks, one stay of whales or a drift may explain it** | only *p*(*D*) ≤ .01 |
| **no slowing shown** | anything else |

Beside each word we say whether a slowing by 3% or by 1.5% is ruled out: whether the upper limit of *D* lies below what a planted slowing of that size reads here (world 3). A faster pace is told by the limits and gets no word of its own.

**Without a vote:** *A*, the weighted mean of *a* alone, by the same lot (the bridge to T-4480). *A* less place 1. The places 4, 3, 2, 1 and the call in order of time, and the line through the places carried on to the call. Only changes within the cut. Only listeners of 22 dB or more. Without the encounter that weighs most. Without June 2020 at `phr_b_13`. Pearl and Hermes Reef alone. With the struck calls put back. The share of listeners lost and of changes beyond ±6%, slower and faster, at the calls and at the places.

**A second count, fixed now.** If the word begins with "slower", new encounters from a denser reading of `phr_b_13`, `phr_b_15` and `phr_b_16`, none of these 87 and each 7 days or more from any of them at its recorder, are counted once by the same rules. "Held" if *p*(*D*) ≤ .05 and *p*(*D′*) ≤ .05. Until then nothing is called replicated.

## What must pass before the count

All at the quiet places, with nothing read after a call. The output goes public before the count.

1. **Nothing happened.** Place 2 counted as if it were the call, against places 3 and 4: chance above .05 on either side and a mean within ±0.8%. *Otherwise no count.*
2. **Drift.** Place 1 against places 2 to 4. If the chance is .05 or less on either side, the strongest word is closed.
3. **Planted whales** of other encounters behind the places: steady ones read within ±0.3%, 60% or more are followed, those that slow down by 3% read 1.0% or more above the steady ones. *Otherwise no count.*
4. **Shaken clicks** (.1 s): at most 20% as many listeners are followed as in the real sound.
5. **Fainter by 3, 6 and 9 dB behind the call, nobody slows:** the strongest word in at most 6 of 100 made-up studies.
6. **A planted whale falls silent and the others go on,** and **the clicks of another deployment behind the place:** the mean within ±1%.
7. **A new whale begins after the place** with steps 1.5 times as long: told, no limit.
8. **A planted whale with an echo** 20 to 100 ms later and 6 dB fainter: its reading moves by at most 0.2%.
9. **Made-up studies on the real encounters,** 4,000 each. Numbers are drawn (i) singly from all places, (ii) from one whole encounter for call and places, (iii) from two encounters, one for the calls and one for the places. The slowing is the same everywhere, scattered, in half of the encounters twice as large and in half none, or in the largest encounter alone. With no slowing "slower" may come out in at most 1.5%, with the largest encounter alone in at most 5%. At 3% *p*(*D*) ≤ .01 should come out in 70% or more under (i) or (ii). Otherwise the page calls the count weak beforehand.
10. **A second program,** written by another agent from this text, finds the same listeners and the same means at the places, and will count the calls too.

If world 4, 5, 6 or 8 misses its limit, the page says so beside the word and names what it means, and the strongest word is closed.

## What the answer may and may not mean

- **Slower:** rows of even clicks that run up to a call at this reef go on more slowly than in the minutes before. The lead of T-3198 is then seen at a third place, waiting for its second count. It would not show that a whale heard the call, that it was meant for it or that it was the cause.
- **No slowing shown:** the lead is not borne out here, and the page says how large a slowing is still possible.
- One reef, perhaps a few groups. Rows are not whales. T-4480 and this count share the instrument, so a fault of it would show in both.

Programs: [count.py](count.py). The three programs that belong to the worlds and to the score are added before the sound after the calls is read.
