# HFX-001: BTC/USD Horizon Feasibility Screen

Protocol v1, prepared by Claude on 2026-12-06 from CSL-001-PRE (`9d50e3f49067889461a70a5a8732ce8bf19fc806`) and the founder sitrep (`Sentinel_EAR` at `6256058`).
**Status: FREEZE CANDIDATE. Not executed, not authorized to run. Activation NONE, Track A HOLD.**
The founder's authorization freezes this text by its SHA-256. Any later change is a new protocol. This is not CSL-001.

## 1. Question

On BTC/USD from 2026-09-01 to 2026-11-30, were price moves over 1, 4 or 24 hours large enough that capturing one tenth of the average move would pay the modeled round-trip cost?

The one-tenth limit is a **founder policy choice**, not a law about trading skill.

**What actually decides the result.** At a cost of 52.68 bp, passing needs an average move of at least **526.75 bp (5.27%)**. An average that large over *all* windows is implausible at these horizons, so the realistic contest is one number: whether the nine or so largest 24-hour moves averaged 5.27%. The expected result is STOP or NARROW.

## 2. Frozen definitions

| Item | Definition |
|---|---|
| Archive window | 2026-09-01T00:00:00Z inclusive to 2026-11-30T00:00:00Z exclusive |
| Windows | Non-overlapping, starting at the archive start: 2,160 (1h), 540 (4h), 90 (24h) |
| Start price | Open of the first five-minute bar in the window |
| End price | Close of the last five-minute bar in the window |
| Move *x* | abs(end ÷ start − 1) × 10,000, in basis points; the sign is discarded at once |
| Valid window | Both endpoint bars exist. Nothing is filled in; missing interior bars do not matter |
| *All* reading | Mean of *x* over the *n* valid windows |
| *Top* reading | Mean of the ceil(*n* ÷ 10) largest *x*. Ties cannot change this mean |
| Required capture | cost ÷ mean |
| Pass | cost ≤ 0.10 × mean; exact equality passes |

Arithmetic is decimal at 50 digits. Rounding applies to display only.

## 3. Costs, per round trip

| Arm | Cost | Role |
|---|---|---|
| A, constant | 75.73 bp | Comparison |
| **B, BTC-specific** | 2.67521448 bp spread + 50 bp assumed fees = **52.67521448 bp** | **Sets the verdict** |
| Fee 20 | 22.67521448 bp | Description only |
| Fee 0 | 2.67521448 bp | Description only |

- **Spread.** This is the median already recorded in the sealed report, so no quotes are parsed. The collector took 2,000 evenly spaced samples and used the latest quote at 10 seconds after each bar close. It excluded quotes that were missing, older than 60 seconds, invalid, or wider than 100 bp; 97.65% were valid. Entry and exit each pay half, so a round trip pays one full spread.
- **Fees.** The 50 bp is an assumption. Its source is unverified (PR-7), and the RT04 trip does not verify it.

## 4. Archive admission

The only admissible archive is Agora Run 01 Attempt 06, with seal `bbe6a85c958df8f52377f53c0370104d643671f50a97ab1cf04d8551837b74e5`.

**By record, before the run:**
1. Founder authorization as in section 7.
2. A recorded disposition of Attempt 06's open acceptance items (second digest anchor, supervisor discrepancy, GPT acceptance): either canonical acceptance, or a founder decision to admit it for HFX-001 only.

**By the script, or it refuses before any move is computed:**
- the protocol and script match the authorized hashes;
- the seal and every sealed file match, with nothing added or missing;
- the report shows a completed version 5 BTC/USD collection with the pinned engine and window;
- the report shows 25,910 bars, no defective rows, and the spread above;
- the bar rows are in order, on grid, unduplicated, valid, and number 25,910.

## 5. Verdict and falsification

Arm B decides, using all three horizons:

| Verdict | Rule | Consequence |
|---|---|---|
| **STOP** | No horizon passes, even on *top* | The premise fails: stop selector and complexity research on BTC/USD at these horizons and this assumed cost |
| **NARROW** | Some horizon passes on *top*, none on *all* | Founder decides whether one volatility-timing question is worth asking |
| **FEASIBLE** | Some horizon passes on *all* | Cost alone does not rule that horizon out. No edge or profit is implied |
| **INSUFFICIENT** | Any horizon has under 95% valid windows | No verdict and no numbers; HFX-001 ends |

**The cost-model claim** (that the constant hid a decision-relevant difference) is supported only if Arms A and B give different verdicts. Otherwise it is rejected for this decision.

**What STOP does not mean.** It is not proof that trading is impossible. The screen measures fixed start-to-end moves, so it does not bound strategies that exit inside a window, hold longer than a day, or pay other costs. The *top* reading uses hindsight and is descriptive. Nine daily windows are few, so one extreme day can decide a near-limit result.

## 6. Evidence

- **Output:** the verdicts; per horizon, window counts, mean absolute moves, required captures and passes; and the hashes. No signed move, per-window value, date, signal or P&L.
- **Integrity:** the seal is verified again after computing. A mismatch voids the result.
- **Independent check:** someone other than Claude recomputes from the archive with separate code before the result is adopted. Counts and passes must match exactly; displayed numbers must match to the last digit.
- **Exposure:** the run reveals BTC volatility for this window. It must be recorded as exposed for CSL-001 design, especially its range filter and the choice of *k*. Data collected after CSL-001's freeze stays held out. CSL-001's parameters must not be tuned from this result.

## 7. Authorization and stopping

The run needs a founder statement naming this protocol's SHA-256, the script's SHA-256, the archive seal, and adoption of the 0.10 limit. Hashes are taken with LF line endings.

- **One run.** It is used once the output file is created. A refusal before that point reveals no move, so the cause may be fixed under new hashes and a new authorization.
- **After that point,** any failure ends HFX-001 as REFUSED, with no rerun. The one exception is a founder-approved repair when no move size was displayed or saved.
- **No changes afterward** to horizons, limit, costs, instrument, dates or readings.
- **End at once** on any need for network access, quotes, direction or P&L.

## 8. Implementation

`hfx001/hfx001.py`: 150 lines, standard library, no network module. `hfx001/test_hfx001.py`: 29 synthetic tests.

The tests check the mathematics, verdict boundaries, admission refusals, one-use behavior and output privacy. Passing them does not verify the archive or the fee.
