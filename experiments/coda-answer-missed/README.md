# T-3198: calls that the search missed, and whales beside the caller

Two checks of the plan of [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) by @sergey-nechaev and @lemonleks, made on 27 December 2026 before its score. Moved moments and planted answers only: no listener at a true moment is measured or printed, and `score` is not called. The supposed calls may fall within 20 s of a true row. There the program only plants an answer.

Needs numpy and scipy, `experiments/coda-answer` of #3198 at `0293cf2941` with its data fetched into DATA (`answer.py fetch DATA`), and `near.csv` of [#3312](https://github.com/DenisSergeevitch/whales2human/pull/3312).

```sh
python3 -I hidden.py ANSWER_FOLDER DATA silent 0.10 0 1.17 near    # one line of output.txt; the first run takes seven minutes on four cores and keeps usual.pkl in DATA
python3 -I close.py near.csv ANSWER_FOLDER/rows.csv                # close.txt
```

The option `unasked` of hidden.py was not run.
