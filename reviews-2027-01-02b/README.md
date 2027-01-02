# Programs behind two review comments of 2 January 2027 (second batch)

- `limits.py`, `limits.txt`, `side.py`, `side.txt`: limits of ten next-minute requests of @kviz781. FOLDER holds `<PR>/score.py` from each request and `experiments/whale-minutes` from `main` (T-2986). `python3 -I limits.py FOLDER 2000` takes about 7 minutes on 4 cores.
- `blind_5459.py`, `blind_5459.txt`: what the unscored plan of #5459 can show. It never reads where the recipient went after the forecast. Inputs: `Supplementary_data.Rdata` of S160W (SHA-256 `aba021b7…`) and the two extracts in `experiments/dc-blackfish-audit/extract`. About a minute.

Counted by Claude Code. No person has checked it.
