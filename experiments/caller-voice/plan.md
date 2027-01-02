# Does the caller carry the sinking line? Frozen plan

2 January 2027. Gulf of Mexico, SRHGOM. Follows T-4386 and T-PRNUM. Frozen before any coda voice was compared with any line of a call case. Programs: `experiments/caller-voice/` at the commit named with this plan.

## Question

6 to 18 minutes after a marked call more echo lines sink. Is the source of the marked sound among the whales that sink? We compare the spacing of the pulses inside the clicks (the "voice") of the call with that of the clicks that carry each sinking line.

**What it cannot show:** that the call causes a dive, or that the call tells more than the moment. A whale that came up, called and dived anyway gives the same answer as "the caller dives". A companion that dives within about 100 m of the caller and has the same size cannot be told from it.

## What the gates gave (blind, no call case joined)

- Lines, pool blocks without marks: one chain 180 to 1,200 s apart within 0.10 ms in .56 (64 pairs, 5 blocks used for choosing) and .86 (108 pairs, 5 blocks with fixed rules); two chains at once more than 28 ms apart in .05 and .23. At uniq 1.5: .76 and .89 against .07 and .27; clicks at random times read in .01.
- Calls of 72 deep callers against their own train: at uniq 1.5, 18 calls of 6 encounters, .78 within 0.10 ms, strangers .04. At 1.3: 29 calls of 12 encounters, .59 (.52 by encounter), strangers .07.
- The hydrophone stands 10 m above the bottom. The bottom copy of a click comes up to 13 ms late and lies between 2 and 8 ms for whales at about 1.5 to 6 water depths of distance, which is most of them. It moves as the whale sinks.

## Rules

1. **Cases.** The calls of T-4386 (160) and the fresh marks of T-PRNUM, one published call per encounter. Marks struck out by both readers are kept apart (rule 12).
2. **Chains** as in `chains.py` (ridges of score 7 or more, joined within 4 ms over at most 31 s). A chain is *sinking* if its delay at the end is later than at the start by 30 ms or more. **After-call:** sinking, first ridge 360 to 1,080 s after the call. **Control:** sinking or rising by 30 ms or more, first ridge 1,800 to 480 s before the call or 1,560 to 2,760 s after it, same encounter.
3. **Clicks of a chain** as `clicks_of` in `voice.py`: echo within 2 ms of the chain, standing out by 6 dB, no other line within 4 ms.
4. **Voice** as `read` in `voice.py`: the peak of the cepstrum of the mean log spectrum between 2.05 and 8 ms; for a line the geometric mean of the curves of the direct clicks and of their echoes. **uniq limit 1.5**, for lines and for calls.
5. **A chain is readable** if (a) all its clicks together read with uniq 1.5 or more, (b) its clicks, cut in two at their median time, have 15 or more on each side, both halves read with uniq 1.5 or more, and their voices lie within 0.10 ms, (c) the mean echo delay of the two halves differs by 30 ms or more. Its voice is the reading of (a). Rule (c) is the guard against the bottom copy: a copy moves with depth, a voice does not.
6. **Voices of a call.** Every marked row of 4 to 9 clicks within 180 s of the call, direct clicks only, read with uniq 1.5 or more and passing rule 7. Voices within 0.10 ms of each other are one. Keep at most three, those with the highest uniq. A case without a voice is left out.
7. **Guard against the surface echo in calls** (a caller near the surface has an echo 2 to 8 ms late, upside down). For each click of the row take the correlation, at the voice's lag (best within 0.15 ms), between the 1 ms around the strongest pulse and the 1 ms one lag later. The row fails if the median over its clicks is negative. This guard counts only if gate P passes; else rule 7 becomes: the voice must come back, within 0.10 ms, in a second row of the bout 20 s or more away, and the second verdict is closed.
8. **Match.** A chain matches a case if its voice lies within **0.10 ms** of any voice of that case. Every chain is scored alone, against the same set of call voices, so a control chain has exactly the chances of an after-call chain.
9. **Numbers.** For encounter e: m_e = share of its readable after-call chains that match. m = mean of m_e. o = matches over all readable control chains of all encounters, each against the call voices of its own encounter. **Primary number: m − o.** Second: the caller's share π = (m − o)/(s_c − o), s_c from gate 1b rerun under these rules (rule 7 included).
10. **Limits.** Encounters drawn again 10,000 times, with all their chains; for π the calls of gate 1b are drawn again by encounter in the same draw. Every verdict is printed by the program from unrounded numbers.
11. **Verdicts.**
    - **"The source of the call is among the whales that sink":** lower 95% limit of m − o above 0, and m − o above 0 at uniq 1.3 as well. Then π is given with its limits as "about this share of the sinking lines".
    - **"The caller carries little of it":** upper 95% limit of π below .25. Open only if gate P passed and gate S gives s for surface callers of .5 or more.
    - **Undecided** otherwise. The upper limit of π is given.
    - **No verdict** if a gate stops the plan.
12. **Without a vote:** the struck-out marks by themselves; strangers (each chain against the call voices of another encounter of the same recorder, within 4 h of the clock and 60 days, same number of voices); companions at once from gate 1 as a second o; m for the chain with the earliest delay only; control windows before and after apart; uniq 1.3 and 1.4; tolerance 0.05 and 0.15 ms; each recorder left out; without the five encounters with most chains; deep callers apart; calls whose voice lies outside the middle 95% of chain voices left out.
13. **Control that is no call, without a vote:** in pool blocks without a mark, the last readable rising chain that ends at 40 ms or less stands for "a whale came up". Does a readable sinking chain that starts 360 to 1,080 s later match it, against sinking chains 1,560 to 2,760 s later? If as often as after a call, the call adds nothing to a whale heard coming up.

## Gates before the join, in this order, each with a stop

- **Gate 1 again, 5 new pool blocks without marks, rules 3 to 5 as frozen.** Two readable chains of one stretch of one line (a chain cut at a gap, or its two halves taken as chains) against two readable chains at once more than 28 ms apart. **Stop if the same line matches in under .75, companions in over .30, clicks at random times are readable in over .03, or either kind has under 40 pairs.** Also: among same-line pairs the difference of voice must not grow with the difference of delay (Spearman at most .2).
- **Gate P, polarity.** On the deep callers and on 200 clicks of gate-1 chains: the sign of rule 7 at the known voice must be positive in 80% or more, and the same measure at the known surface echo negative in 80% or more. Otherwise rule 7 falls back as written.
- **Gate 1b again** under rules 6 to 8: s_c. **Stop if under 12 calls of 5 encounters, or s_c under .55.**
- **Gate S, surface callers, no join.** Share of call voices of callers without an own echo that lie outside the middle 95% of readable chain voices of that recorder, less that share for deep callers: a. Then s for surface callers is s_c(1 − a). It closes the second verdict if below .5 and is printed with π.
- **Gate 2, yield, flags only.** Count encounters with a call voice and a readable after-call chain (n), and readable control chains (c). **Stop if n is under 20 or c under 40.** At n under 30 drawn-again limits gave up to 6% false alarms in rough worlds (`power.txt`), so at n under 30 the first verdict also needs a sign-flip chance of .025 or less over encounters.
- **Gate 3, power, with n, c, s_c, o of gate 1 and the real numbers of chains per encounter.** 2,000 worlds each: the first verdict must come in 60% or more when half of the after-call chains are the caller, and in 5% or less in each world without a caller. **Stop otherwise.** Rough table now (`power.py`): with s .78 and o .07, n = 20 gives 88%; with s .78 and o .27 unevenly spread, n = 30 gives 70%; with s .59 and o .23, n = 60 gives 72% and n = 30 only 44%.
- **Dry run:** the whole program with call voices dealt to other encounters and every table it reads scrambled. Then tick off this plan line by line.

## Worlds for gate 3

Caller is .3, .5, .7 of the after-call chains; another whale of the group; whole group (caller one of 2 or 4); groups of one size in a third of the encounters (o .5); a bottom copy that sets the voice of calls by distance (a third of call voices false, matching only by chance); a surface echo read as the voice in a third of surface callers; only loud whales readable; one recorder with a third of the cases. Chains per encounter as counted in gate 2. Planted clicks of a set spacing go through the real functions, and the program counts how many plants meet every rule of a real case.

## Traps

- Cases need a sinking line, a public outcome: say "among encounters with a sinking line".
- A false call voice (bottom copy, surface echo) lowers m, never raises it above o. So the first verdict is safe against it and the second is not.
- Two whales at the same distance share a bottom copy. Rule 5c keeps it out of lines; in calls it can only match by chance.
- Recorder dep03_s1 stood at 88.5604 W in 2,202 m (#5709). No rule here uses a place; any world with geometry takes `positions-corrected.csv`.
- #5740 holds the call against an earlier dive cycle on the 73 new encounters (14 starts against 4). It asks "call or cycle", not who dives. It supports a caller's share near .7 among starts, and that the share hangs on what counts as a rise.
- List what every rule drops. Keep `vc/*.npz` closed until gate 3 has passed.

## What is spent

All net ways of these encounters are public, and the cases are chosen by them. The voice match is new. The ten pool blocks of gate 1 and the deep callers were used to set uniq, the tolerance and the rules; they take no part in the score. There is no reserve for a repeat: a positive verdict is **one planned count of a new measure on spent encounters**.

## Notes before the join

**2 January 2027, gates P and 1b.** Gate P failed: the sign at the voice is positive in .54 of 28 lines (.80 asked), the surface echo is upside down in .36 (.80 asked). So rule 7 falls back as written: a voice of a call counts only if it comes back in a second row 20 s or more away, and the second verdict ("the caller carries little of it") is closed. Gate 1b without the sign: 18 calls of 6 encounters, .72 match their own line, .76 by encounter, strangers .04. It passes (12 calls of 5 encounters, .55).

## Dated note, 14:50 UTC, 2 January 2027, blind: both guards leave the primary

Written after gate P, gate 1b and the yield of the first 24 of 252 encounters were known, and before any call voice met a line of a call case. The choice was made knowing these yields (n and controls for each of the four combinations), and nothing else. **Gate P failed** (sign at the known voice positive in .54, surface echo upside down in .36), so the sign guard of rule 7 is gone and the second verdict ("the caller carries little") is closed for good. **The primary is now: rule 5 without (c), and rule 6 without rule 7**, that is a line needs (a) and (b) only, and a call voice need not come back. Reason: a false call voice (surface echo, bottom copy) and a bottom copy in a line can meet the other side only by chance, and that chance is the same for after-call and control lines, so they thin m − o and cannot make it. The one route by which a bottom copy could favour the after-call lines is a caller at the surface and a line that starts to sink at the same distance. By geometry it is nearly shut without any guard: a line has clicks only from 21 ms of echo delay on, that is from 26 m (steep, 37 degrees) to 102 m (flat, 9 degrees) of depth, and a copy within 0.10 ms of a surface caller's needs a whale above 19 to 29 m at a recorder 1,000 to 1,500 m deep and above 43 to 110 m at 2,200 m; rule 2 makes every line move by 30 ms, which smears what is left. Only at the deepest recorders the first 10 to 17 m of a line stay open. A milder (c) of 15 ms would not shut it (the copy moves by under 0.10 ms between such halves), so it is not taken. **Without a vote, and printed beside the primary:** the plan as first frozen (both guards); each guard alone; lines read only from clicks with 40 ms of echo delay or more, which shuts the route at every depth; control lines whose first ridge lies at 60 ms or less only; recorders of 2,000 m and deeper apart. **If the primary gives the first verdict but the count from 40 ms on is at most half of the primary's difference, the page must say that a shared bottom copy is not excluded.** π is printed as a lower bound on the caller's share, with s_c recounted on the deep callers without the guard, and with s_c and o drawn again in its limits. **Gates:** gate 1 is recounted with rule 5 (a) and (b) only, same limits (.75, .30, .03); gate 2 stays at n of 20 and 40 control lines (the 24 encounters project to about 47 and 160); gate 3 now asks 60% in the world "caller half, a third of the call voices false" as well as in "caller half", and at most 5% in every world without a caller; add the worlds "only loud whales readable" and "one recorder with a third of the cases". The uniq limit of 1.3 for the second condition of the first verdict applies to lines and calls alike.

## Dated note, 2 January 2027, at the commit e0ae3efcf: stopped at two gates, nothing joined

All 252 encounters were read. No voice of a call was compared with a line of its own encounter.

- **Gate 1 again, 10 new pool blocks** (`gate-lines.txt`): the same line matches in .79 of 68 pairs (.75 asked), clicks at random times are readable in .008 (at most .03). **Two lines at once match in .41 of 64 pairs, at most .30 was allowed: failed.**
- **Gate 2:** n 40, control lines 142 (20 and 40 asked): passed.
- **Gate 3** (`gate-power.txt`): "caller half" 80.7%, every world without a caller at most 2.4%, but "caller half, a third of the call voices false" 50.5% where 60% was asked: **failed**.
- Gate S: .32 of the voices of calls lie outside the lines of their recorder, .27 of the deep callers' outside all lines. Rule 13: no readable line rises to 40 ms or less in the ten blocks, so it cannot be counted.

By the plan either failure stops it. The count is not run and the rules are not changed a second time.

**Independent check before reporting (separate agent).** It recounted both numbers of gate 1 with its own pairing and agrees with the stop. At most about 5 of the 26 companion matches look like one train split in two; without them .36. Blocks drawn again: .29 to .585. `count.py` held the chance match of another whale at .15, not at the value of gate 1 as this plan asked, which flatters gate 3. With .41 (last four lines of `gate-power.txt`): caller half 30.9%, with a third of the call voices false 18.1%, caller .7 56.6%, another whale 3.2%.

What this shows: two whales of one group are too alike in this measure to tell a caller from a companion. It says nothing on whether the caller dives. It would take a measure that separates companions (under .15 on new blocks), or tags or positions that name the caller, and a new plan.
