# HFX-001 result: STOP (not yet adopted)

Run once by the founder on 2026-12-06, exit code 0. **The run is used; do not rerun.**
Code `b10c93802ccbacf042c9cd36a8f5bb7f52c00c00`, authority `546ebf21f0ea510e01b7d8fda193b2fdb6e4241c`. Activation NONE, Track A HOLD.

Result SHA-256 `ee7f9d669d922edc489bf096e5a47befabae5e63e1cc552497270ea66cea2fcd`. `HFX001_RESULT.json` here was rebuilt from the founder's pasted output and matches that digest byte for byte, with Windows line endings. Claude did not see the archive.

## Result

Arm B cost 52.68 bp. Passing requires a required capture of 0.10 or less.

| Horizon | Valid windows | Mean move, all | Required capture | Mean move, largest tenth | Required capture |
|---|---|---|---|---|---|
| 1h | 2,157 / 2,160 | 28.12 bp | 1.8734 | 109.36 bp | 0.4817 |
| 4h | 540 / 540 | 55.69 bp | 0.9458 | 215.48 bp | 0.2445 |
| 24h | 90 / 90 | 144.52 bp | 0.3645 | 521.62 bp | **0.1010** |

- **Verdict: STOP.** No horizon passes under Arm B, even on the largest tenth of moves.
- **Cost-model claim: rejected for this decision.** Arms A and B both give STOP.

## How firm is it?

- **Firm in this sample: no horizon is close on all windows.** Across all 1-hour windows, modeled cost exceeds the average move. At 24 hours, a rule trading every window must capture 36% of the average move just to break even. With equal-sized wins and losses, that is a 68% hit rate.
- **Fragile: STOP rather than NARROW.** The 24-hour hindsight reading missed by 5.13 bp on 526.75, about 1%, from nine windows. An assumed fee of 49.48 bp or less instead of 50 would have given NARROW. The fee is unverified (PR-7).
- **The verdict stands as frozen.** The near miss does not reopen it. Even NARROW would have rested on choosing the nine best days with hindsight.

The 20 bp fee case passes only on the 24-hour largest tenth. The 0 bp case passes everywhere. These are descriptive. They show that cost, rather than the choice among BTC cost models, is what binds.

## Consequence

Under the adopted protocol, once the result is adopted: stop selector and complexity research on BTC/USD at 1–24 hours and this assumed cost. This does not show that trading is impossible. Longer holds, exits inside a window and other costs were not tested.

## Exposure

**In effect from 2026-12-06.** BTC/USD absolute-move averages for 2026-09-01 to 2026-11-30 are exposed, as listed in `HFX001_RUN.md`. CSL-001 must not be tuned from them.

## Remaining

Independent recomputation by someone other than Claude, with separate code and separately scoped, before adoption.
