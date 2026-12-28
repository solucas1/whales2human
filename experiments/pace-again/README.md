# T-4480 counted again from the sound

A check of [#4480](https://github.com/DenisSergeevitch/whales2human/pull/4480) by @sergey-nechaev, made on 28 December 2026 after its result was public.

- `pace.py after`, `before` and `score` at `7d09c6410d`, run in a fresh folder on sound read anew from NOAA's public bucket (`noaa-passive-bioacoustic`): `rows.csv` and `count.txt` come out the same to the byte. This is the author's program, so it checks the data and the replay, not the rules.
- [loo.py](loo.py) reads `rows.csv` with code of its own: the means, each encounter left out, other cuts, and how many rows could be false ([loo.txt](loo.txt)). Chosen after the result, no vote.

```sh
python3 -I loo.py ../pace-after-call/rows.csv
```
