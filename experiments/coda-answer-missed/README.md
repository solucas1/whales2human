# T-3198: calls that the search missed, and whales beside the caller

Two checks of the plan of [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) by @sergey-nechaev and @lemonleks, made on 27 December 2026 before its score. Moved moments and planted answers only: no listener at a true moment is measured or printed, and `score` is not called. The supposed calls may fall within 20 s of a true row. There the program only plants an answer.

Needs numpy and scipy, `experiments/coda-answer` of #3198 at `0293cf2941` with its data fetched into DATA (`answer.py fetch DATA`), and `near.csv` of [#3312](https://github.com/DenisSergeevitch/whales2human/pull/3312).

```sh
python3 -I hidden.py ANSWER_FOLDER DATA silent 0.10 0 1.17 near    # one line of output.txt; the first run takes seven minutes on four cores and keeps usual.pkl in DATA
python3 -I close.py near.csv ANSWER_FOLDER/rows.csv                # close.txt
```

The option `unasked` of hidden.py was not run.

## Can the whales beside the caller be asked at all?

Added on 27 December 2026, before the score, after the plan of #3198 had taken over the sentence about them. **Not with these recordings, if the answer is to decide something.** Moved moments, planted answers and the mean places of whales over a recording, no listener at a true moment.

- **Echoes** ([copies.txt](copies.txt)): of two steady trains 6 to 8 degrees apart along the horizon 7% repeat each other at one delay (5 of 71 pairs), from 8 to 10 none of 61, from 10 to 15 none of 152.
- **How the rows were found.** 48 of the 445 rows come from the rule of T-1524. It wants no other click within 8 degrees of the row for 0.3 s before it and 0.45 s after. With the 3 degrees of a listener that reaches 11 degrees, so silence there could come from the search (not measured). Listeners of T-3198, 15 degrees away, are not touched.
- **Few encounters** ([beside_places.txt](beside_places.txt)): of the 80 pairs under 1 km that are left out, 63 come from two encounters.
- **Power** ([beside.txt](beside.txt)), the score of T-3198 with other listeners: from 6 to 15 degrees 64 listeners a move, and 3 in 10 falling silent are read as a change in 72% of 200 tries, 1 in 10 in 9%. From 10 to 15 degrees 29 listeners, and 3 in 10 are read in 30%. "No change" is never said for silence.

```sh
python3 -I copies.py ANSWER_FOLDER DATA                            # copies.txt, a second
python3 -I beside_places.py near.csv ANSWER_FOLDER/rows.csv        # beside_places.txt
python3 -I beside.py ANSWER_FOLDER DATA                            # beside.txt, LOW 6, about 13 minutes
python3 -I beside.py ANSWER_FOLDER DATA 200 10 silent 0.3 0        # beside.txt, LOW 10, four minutes
```

## After the score

Added on 28 December 2026, after the score of T-3198 was [public](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8134098674). Nothing here has a vote, and the looks with one encounter left out were chosen after the score.

- [after_score.txt](after_score.txt): `answer.py score` of `b3a80b1bfc`, run again from the public tables.
- [after_loo.txt](after_loo.txt): the four answers with each encounter left out, and with other random moves (seed 7).
- [after_near.txt](after_near.txt): the split at 2 km of [#4260](https://github.com/DenisSergeevitch/whales2human/pull/4260), with the join to near.csv written anew from its plan, each encounter left out, and for the near listeners the looks before the coda.

```sh
python3 -I after_loo.py ANSWER_FOLDER DATA [7]                     # after_loo.txt, 2.5 minutes each
python3 -I after_near.py ANSWER_FOLDER DATA NEAR.csv near before   # after_near.txt, five minutes
python3 -I after_near.py ANSWER_FOLDER DATA NEAR.csv far           # after_near.txt, two minutes
```
