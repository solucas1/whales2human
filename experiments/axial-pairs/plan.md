# Plan: after one whale's dive ends, does a group mate end sooner? (OOI Axial Base, written before any outcome)

**Status.** Pre-registration, 24 Dec 2026. No relation between two whales has been computed on any day. Seen: presence in four 5-minute slots a day, 2022 to 2024; whole days of 2022 (development: pictures, dive lists, counts of who qualifies).

**Source.** OOI Regional Cabled Array hydrophones `RS03AXPS/PC03A/HYDBBA303` (190 m, "top") and `RS03AXBS/LJ03A/HYDBBA302` (2,607 m, "bottom"), 2,858 m apart, with each day's `addendum/` folder; ledger entry S296O. **Closest results:** #2599 (87 of 254 against 66.7, +8.0, −0.7 to +16.9, undecided), T-1274, T-1229, and T-1523 (joint dive starts). **Shared encounters:** none; another site and instrument.

## Question and why this one

**After the last click of whale A's dive (t0, at the earlier hydrophone), does whale B, still hunting, end its own dive in (t0 + 15 s, t0 + 300 s] more often than the group's own dive starts and dive lengths give?** Caller: A. Recipient: B. Horizon 5 min. Expected direction: more often. Whales here come alone or in groups of three to five followed side by side for hours; nearly all events are in groups (2022, six random two-whale days: 3, 1, 0, 1, 9, 7 pairs; ten other whale days: 2 in all).

Rejected: *B at the surface starts its next dive sooner after another's first click*, and *silence length*. Both need B identified across a silence. In a group the delay lines lie 0.1 to 0.3 s apart, so a wrong link is common and shortens the silence, which is the sign of the effect; a weak start is found late. The dive-end question needs no such link: a linking error makes a false end, which dilutes.

## Who qualifies

- **Whale in a window** (60 s, every 30 s): 12 or more top clicks matched on the bottom at one delay d (±4 ms, drift up to 1.5 ms/s), 6 SD above the chance count. Echo line: 8 or more of the same top clicks at a second delay 0.03 to 1.0 s above d and not one or two click intervals (±0.03 s) away; sep = echo minus direct.
- **Dive:** windows linked along d (within 12 ms plus 0.6 ms per second waited, wait at most 300 s; pieces joined if 0.05 s apart or less); 8 min or longer, median 12 clicks, median unevenness (interval-to-interval change over median interval) 0.4% to 10%. Below 0.4% is a machine (2022-02-07). A track lying on another's line (0.04 s), echo line (0.05 s) or one interval away for half their common time is dropped.
- **Whole dive:** starts 60 s or more after a recording gap on either hydrophone or a day edge, ends 600 s or more before one, no 3 dB noise rise at the end, and its **own train does not go on**: on each hydrophone alone, the regular train (20 or more clicks in 90 s) that holds 5 or more of the dive's last 10 clicks has no click later than 30 s after the last matched click. Trains that do not hold those clicks belong to others and refuse nothing. (Replaces "any train with a similar interval goes on", which in a group refuses most ends.) Dives that are not whole can be listeners, never callers, and never count as ended.
- **Pair:** median direct delays 0.06 s or more apart; neither median d within 0.03 s of the other's median echo line; where they really overlap, no lag within ±2 s holds 25% or more of one's top clicks against the other's.
- **Event:** A whole, B a paired dive begun before t0, heard with A for 300 s or more, going on at t0 + 15 s; the 5 minutes after t0 are recorded on both. B's end 0 to 15 s after t0 is counted apart (one event or one whale).
- **Passage:** dives chained while one begins within 3 h of another's end. **Stay:** whale days with at most one empty day between.

## Days, fixed before any outcome

Census: four 5-minute slots a day; a *whale day* has a whale in 2 or more minutes of a slot, a *rich day* two whales in 2 or more minutes of a slot. **Test: every rich day of 2023 and 2024 (about 40), plus 20 other whale days drawn with seed 20261224 from the sorted list.** If gate 3 fails on these, and only then, 2019 to 2021 and 2025 to 2026 are censused and added by the same rule before scoring, as one pooled test. If gate 3 passes, those years stay closed as the replication set. 2015 to 2018 and Slope Base stay closed.

## Score and chance

**Unit:** one caller end. Its score is the share of its listeners that end in the window, so an A with three Bs weighs as much as an A with one. **Statistic:** mean score over caller ends, minus its mean in the chance worlds, in points.

**Chance (the vote):** inside each passage the real lengths of whole dives are exchanged at random among them; every start stays where it was. Events are formed again by the rules above, 4,000 times. This keeps turn-taking and diving together at the start, each passage's own lengths and the gaps, and removes only the tie between one whale's end and another's. Passages with fewer than 4 whole dives give no events (counted). p: share of worlds at or above the real value. 95% interval: passages redrawn 2,000 times.

**Not separated, said plainly:** a prey patch that fails for all, a ship, or a group that agrees to leave by any other means would give the same excess. Start-coupling is removed; end-coupling by a shared cause is not. Printed, no vote: the excess against caller ends borrowed from other stays; its difference from the vote is the part owed to shared starts.

## Gates before scoring (each under an hour)

1. **Planted ends.** 40 real 2022 dives with their echo line, copied as click times at a free delay (0.15 s from every line) into 2022-02-13 and 2022-03-29; planted clicks within 3 ms of a real click removed. Stop unless: 80% return as one dive with the end within 60 s; no false second whale in 95%; of 20 copies cut 5 min early on one hydrophone, 18 refused by the own-train rule; of the uncut, at most 20% refused.
2. **Blind eyes.** 20 caller ends of 2022 and 20 mid-dive moments, as pictures of raw window delays ±20 min and ±0.3 s around the line, order mixed, shown to a person or two judges without the code. Stop unless 16 ends are confirmed and at most 4 mid-dive moments called ends.
3. **Power with dose**, on test dives in chance worlds only: in a share q of events the listener's dive is cut 15 to 180 s after t0, times the found share of gate 1. Score only if q = 20% is found (one-sided .05) in 80% of 2,000 worlds and q = 0 in at most 5%. Print the points added at q = 5, 10, 20, 30%.

## Verdicts

- **Abstain**, scoring nothing and publishing the dive table: fewer than 60 caller ends, 15 passages or 8 stays, or gate 3 failing with all years open.
- **"Ends sooner":** p ≤ .05, interval above 0, also without the heaviest passage and without the heaviest stay, earlier and later half of passages both not negative. Allowed wording: *a dive end is followed by a group mate's end more often than starts and lengths give*; not "listens".
- **"No habit of 1 in 5" (the prediction fails):** upper end of the interval below the points a planted 20% adds.
- Otherwise **undecided**.
- **Distinguishing observation**, only after "ends sooner": the same excess for pairs apart (median d 0.3 s or more apart, or largest sep differing by 0.15 s or more). Interval above 0: not one shared spot. Upper end below half the overall excess: shared spot. Else open.
- **No vote:** windows of 2 and 10 min; listeners whose sep was already closing over the 120 s before t0; ends 0 to 15 s; the old "similar train goes on" rule; the 20 other whale days alone; counts of surface silences.

**Limits.** No bearing or range; a dive line is not an individual; no human has listened to this source; a null bounds this site and group days only. Honest odds: abstain 25%, undecided 45%, a verdict 30%.

---

## Amendment 1, 2026-12-24, before any score

No listener outcome has been computed on any day, and no day of 2023 or later has been turned into dives. The design role (Fable 5.2) set these terms; the text above is unchanged.

**What happened.** The first tracker (v1) fails gate 1. Of 40 uncut copies 18 return as one dive with the end within 60 s (45%, limit 80%), 8 are not found, 31 show no false second dive (77.5%, limit 95%). Eleven of the 32 found end 61 to 1,043 s early and still count as whole. Of the first 5 copies cut on one hydrophone 2 are not found and none of the other 3 is refused (limit 18 of 20). Gate 2 passes at its limit: 16 of 20 ends confirmed by both of two model judges who saw pictures only, 1 of 20 mid-dive moments called an end.

**One repair.** Allowed: the tracker (search along a line already found, at one fixed threshold; placing of ends; joining; removal of ghost dives) and the own-train rule. Not allowed: the planting method, host days, pool of 97 source dives, any choice of plants by loudness, the blind threshold of 6. Tuning uses the v1 plants (seeds 100 to 139) only. The code is then frozen by commit, and all gates run **once**: gate 1 on a new draw (seed 20261231), gate 2 on new pictures with the same limits, and gate 1b. Sources can repeat between the two draws, delays and times do not. Any limit missed: abstain, no second repair, and 2023 onward stays unscored under this plan.

**Gate 1, new wording.** A copy never found makes no event and only weakens the test (gate 3 already multiplies the dose by the found share), so it gets its own limit. v1 fails the new wording too. Stop unless: (i) at least 60% of uncut copies are found; (ii) of the found, 80% return as one dive with the end within 60 s; (iii) no false second whale in 95% of all copies; (iv) at least 15 of 20 cut copies are found, and 90% of the found are refused; (v) at most 20% of the found uncut copies are refused.

**Gate 1b, does one whale's end make the program lose another?** 150 copies planted on 2022 days, each running from at least 300 s before a real whole caller's end t0 to at least 900 s after it: 100 at a free delay (0.15 s or more from every line), 50 at 0.06 to 0.15 s from the caller's line. Control: the same copy at the same delay, shifted so that the moment falls at least 600 s before that caller's end. Counted: found copies, heard from 300 s before the moment and going on at +15 s, that are marked ended and whole within (15, 300] s. U is the one-sided 95% upper bound of the rate after ends minus the rate in mid-dive. Stop if the rate after ends exceeds 8%, or U exceeds half the points that gate 3 gives for q = 20%. "Ends sooner" then needs an interval above U, not above 0.

**Corrections of the text above.** Rich days of 2023 and 2024 number 52, not about 40 (72 test days in all). "2 or more minutes" of a census slot means 2 or more of its five one-minute windows. The same-clicks check between two dives refuses a pair when more than 25% of common minutes share 35% or more of the top clicks. The noise rise compares 5-minute files, so a rise inside one file is not seen. Day edges count as gaps.

**Stopped, 2026-12-24, before any score.** The tuning plants show that the repair cannot reach 80%: with the true line given, the best of eight search rules places the end within 60 s in 53% of the found copies. The code was not frozen, the fresh draw was not used, gate 1b and gate 3 were not run, and the days of 2023 and 2024 stay unscored. Click files of some test days had been downloaded; none was opened as dives. See README.md.
