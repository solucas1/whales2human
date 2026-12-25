# After a call, does a second whale leave the surface, or the caller alone?

A check of one rule, no result about whales and no pull request of its own. It belongs to [#2886](https://github.com/DenisSergeevitch/whales2human/pull/2886) by @Tenischev. The Gulf outcomes were known when it was written, so it is exploratory.

- `worlds.py`: how often count two of the Pacific plan says "not the caller alone" when only the caller dives ([output](worlds.txt)).
- `second.py`: the published Gulf counts with the whole surplus put down to the caller ([output](second.txt)). It also says yes too often when the caller dives with the group, so it is not a better test.

The answer needs the caller to be known. Counts of whales that leave cannot give it. To replay, take the three tables from the head of #2886, 46e965c3d:

```sh
git show 46e965c3d:experiments/after-a-call/after.csv > after.csv
git show 46e965c3d:experiments/after-a-call/surface/key.csv > key.csv
git show 46e965c3d:experiments/after-a-call/surface/words.txt > words.txt
python3 second.py after.csv key.csv words.txt
python3 worlds.py after.csv 600
```

SHA-256 of `after.csv`: `dc725873fe2d67253f78ca04834cd23a0a4e6ee853d0b7f5a1657ab666e6bc12`. Needs Python 3 and numpy.
