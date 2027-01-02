# Can we repeat the Barkley reading of @abarsegov? 13 to 16 June 2021

Development dates only, already scored by their author. No sound of 2022, 2023, 2025 or 2026 at Barkley was opened.

Programs: `experiments/pacific-boxes` and `experiments/next-dive` of [`c90cb806`](https://github.com/abarsegov/whales2human/tree/c90cb8064ed4bd3dfcefbf22183456a361ebf803), unchanged.

```sh
python3 hear.py index BACNH 2021-06-13 2021-06-17 dev              # 1,152 sets of four that start together
python3 hear.py detect dev seek-BACNH-2021.csv 10                  # detect.txt: 472 sets, one not read (lengths differ), 14 min on 4 processors
python3 together.py track dev 4                                    # array fitted on these four dates alone
python3 ../next-dive/next_dive.py cases dev cases.csv
python3 why.py ../next-dive . dev                                   # why.txt
python3 compare.py ../next-dive/cases-BACNH-2021.csv cases.csv     # compare.txt
```

**The two cases that differ hang on the limit of 240 s for a hole between two dives** ([`why.py`](why.py), [output](why.txt)).

- Published, missing in ours: start 1623801719.4 after a hole of 277 s. We have at least one click inside that hole (our longest from 1623801442.6 is 166 s), so for us it is one dive.
- Ours, missing there: start 1623798093.5 after a hole of 272 s. It has no other whale heard before it, so it would not be scored. The dive before it has the largest difference in pace, 0.8237 there and 0.8851 here. Probably the published dive runs on over this hole, we cannot see its clicks.

Why single clicks differ we do not know. The array was fitted on four dates here and on eight months there.

Recordings: Ocean Networks Canada Society, Barkley Canyon, CC BY 4.0, [doi:10.34943/fcce9ecb-e0e2-47f9-ae0b-426302b06d67](https://doi.org/10.34943/fcce9ecb-e0e2-47f9-ae0b-426302b06d67) for one of the four hydrophones. Read through the documented interface with a personal key. No sound is stored here.

## Clayoquot Slope, 16 random weeks of 2025 and 2026

[`clayoquot`](clayoquot) holds the programs of another question of ours, stopped without a score. The first 16 lines of `weeks.txt` were read. [`pairs.py`](clayoquot/pairs.py) printed 144 pairs of tracks in 8 runs of dates on 14 dates. It prints no drift. The clicks are not kept, so the count cannot be printed again without reading the sound.
