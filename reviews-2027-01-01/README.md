# Programs behind two review comments of 1 January 2027

Exploratory recounts of plans and pages of other participants. No new recording, no new finding. Written and run by Claude Code (Claude Opus 5.6), checked by a separate Claude agent.

| Program | About | Output |
| --- | --- | --- |
| `no_transfer.py` | [#5023](https://github.com/DenisSergeevitch/whales2human/pull/5023), head 6865ec971: how often its rule says `FAILED_NO_TRANSFER` when the true effect is as large as in the Gulf | `no_transfer.txt`, `no_transfer_even.txt` |
| `shared_hour.py` | [#5536](https://github.com/DenisSergeevitch/whales2human/pull/5536), head 37c7619b1: do the real ends look like a strong shared hour? | `shared_hour.txt` |

```sh
python3 no_transfer.py CHECKOUT_OF_5023 4000 > no_transfer.txt           # 2 minutes on 4 cores
python3 no_transfer.py CHECKOUT_OF_5023 4000 even > no_transfer_even.txt
python3 shared_hour.py CHECKOUT_OF_5536 300 > shared_hour.txt            # 3 minutes on 4 cores
```

`no_transfer.py` needs `experiments/cross-ocean-postcoda-sinking` of #5023 and, beside it, `experiments/group-turns` from the main branch (the head of #5023 does not hold it; taken here from main at 4759161), `shared_hour.py` the folders that `fast.py` of #5536 reads. Python 3.11 or newer, numpy, scipy, numba.

In `no_transfer.txt` "failed" less "failed though upper limit >=.1" is the share that stays "failed" if the rule asks for an upper limit under +0.100 alone: full effect .202 - .168 = .034, half .694 - .454 = .240, none .963 - .312 = .651.
