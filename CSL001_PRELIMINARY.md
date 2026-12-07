# CSL-001-PRE: Economic Opportunity Frontier

Research reconnaissance by Claude. Base `97b03da01eb018e1640dc9c39cf2d3fbb3c5e19e`. Activation NONE, Track A HOLD.
No acquisition, broker access or Sentinel EAR change. No profitability claim. The experiment below is proposed, not authorized.

## Conclusion

**Trading cost has been far more predictable than returns, and it has been large compared with the price moves.** The next question is therefore not which selector is better. It is whether any holding period has moves large enough for a believable amount of skill to pay the cost. One small offline test can answer that for BTC/USD, up to one day. If it fails, research on more complex selectors at this cost and these horizons should stop.

## 1. What is settled and what survives

| Path | Status | Reason |
|---|---|---|
| Altcoin selection, 5–30 min (E07, E10–E13) | Exhausted | E12/E13: 0 of 14 qualified 15-min candidates profitable even at zero fee. E11: 0 of 612 positive |
| Capacity-scaled selection (E16/E17) | Exhausted; not reproducible | 0 of 59 windows profitable; E16 source package missing |
| RP-001 member-selection contrast | NO-GO recommended | The compared selections differed in 0 of 2 windows |
| Coinbase 4-hour line (E20–E22) | Criteria not met, or insufficient coverage | E22 lost $13.798 net |
| E23–E29 and E30-R | Exposed, closed | Terminated per this dispatch; no disposition is recorded at the base commit |
| XMP-001 | Insufficient evidence | `codex/xmp-001-feasibility` at 579bdac |
| **Cost and horizon feasibility** | **Survives; untested above 30 min** | Sections 3 and 5 |
| CSL-001 range filter | Survives; untested, unfrozen | Only worth running if a horizon is feasible |

## 2. Relative gain is not profit

- E12 at 5 minutes: of 14 qualified candidates, 10 beat BTC and 7 beat their peers. None made money.
- E22: $0.0471 better per decision than matched random selection, while losing $13.798.
- E27's exposed relative result is a median 31.7 bp of notional. The same cost is charged to both sides, so it cancels. A result built that way cannot show whether either side covers its cost.

F01 already states the rule: relative loss reduction is not economic viability.

## 3. The constant cost hides real differences

- **Origin.** 75.73 bp is the median modeled cost of 14 qualified rows from one Alpaca episode. It was later applied to every instrument on Coinbase data.
- **Spread.** In that session, modeled cost ran from 52.4 bp (ETH) to 123.5 bp (BONK). That 71 bp range is more than twice the 31.7 bp relative result.
- **Stability.** Across two sessions on the same date, 33 instruments kept nearly the same cost ranking (Spearman 0.968, median change 1.5 bp). Two sessions on one day is thin evidence.
- **Opposite error for BTC.** The constant overstates modeled BTC cost by about 23 bp.
- **Capacity tradeoff.** The cheapest instruments showed the least depth: median displayed ask depth was $60 for BTC and $55 for ETH, against $25,626 for ONDO.

All of these costs assume 50 bp of round-trip fees plus recorded spread. The fee is unverified.

**Correcting cost does not rescue short horizons.** In published E07 and E13 rows, the move exceeded cost in either direction in 2 of 313 cases at 5 min, 14 at 15 min and 9 at 30 min.

## 4. What can be reused

| Asset | Use | Limit |
|---|---|---|
| Agora Attempt 06: 25,910 five-minute BTC/USD bars, 1,041,783 sampled quotes, Sep–Nov 2026 | Primary data | On the founder's PC; canonical acceptance pending; needs permission to read |
| `rapid_feasibility.py`, `ripeness.py` | Boundary and sealing methods | Reference only |
| `csl001/reproduce.py` | Reproduces the statistics computed in sections 2, 3 and 5 | Exposed, descriptive data |

**First Contact** gave one real cost observation: an 89.2 bp price move, with 50.0 bp lost to unattributed friction. One cent was 9.8 bp at that size. It is consistent with the assumed cost, but is not evidence of a fee rule.

**Bedrock** gives feasibility limits rather than prices: a $10.03 entry floor, cent reporting precision, and possible stranded balances after partial fills. With BTC depth, the practical test size is roughly $25–$50.

## 5. The one proposed experiment: can skill pay the cost?

**Question.** On BTC/USD, what share of the typical price move would a rule need to capture to break even?

> required capture = round-trip cost ÷ average absolute move

A value of 0.10 means keeping one tenth of the move, on average, just to break even. If wins and losses are the same size, that is a 55% hit rate.

| Design | Fixed before running |
|---|---|
| Arm A, simple baseline | Inherited constant, 75.73 bp |
| Arm B, informed | Median BTC quoted spread + 50 bp assumed fees |
| Sensitivity, no verdict | Total fees of 0 and 20 bp |
| Verdict horizons | 1 hour, 4 hours, 1 day; non-overlapping, UTC-aligned |
| Data read | **Absolute** moves and spreads only; no direction, signal or P&L |
| Two readings | *All times*, and *best 10%*: the largest moves, chosen with hindsight |
| Proposed limit | Required capture ≤ 0.10 (founder decision) |

The best-10% reading is deliberately generous. No real rule can time volatility that well, so failing it is strong evidence.

**Falsification, judged on Arm B:**

| Result | Meaning | Action |
|---|---|---|
| **STOP**: every horizon fails even at best 10% | The skill needed exceeds the limit | Stop selector research at this cost and these horizons; cash is the benchmark to beat |
| **NARROW**: a horizon passes only at best 10% | Only good volatility timing could work | Founder decides whether one timing test is worth it |
| **FEASIBLE**: a horizon passes at all times | Cost is not the barrier there | CSL-001 may be considered at that horizon; no edge is implied |

If Arm A gives the same result, the constant cost was inaccurate but did not change the decision.

**My prediction:** STOP at 1 and 4 hours; 1 day is the only real contest. At Arm B's cost, the average move must reach about 526 bp to pass.

**Evidence required.** Archive seal verified before and after; code commit and limits fixed before reading; at least 95% of windows valid per horizon, otherwise INSUFFICIENT; counts and exclusions reported; independent recomputation before adoption.

**Complexity budget.** One standard-library script of at most 150 lines, with tests. No network. One run.

**Stopping conditions.** Seal mismatch, insufficient coverage, or any need for direction or P&L ends the run. No added horizons, instruments or thresholds afterward. A code crash before any output may be fixed and rerun.

**Limits.** One instrument and 90 days. About 90 daily windows leave nine in the best 10%, so a near-limit daily result is weak. Longer holds and unusual cost tiers are not judged.

## 6. Missing inputs and founder decisions

1. **Archive permission.** Allow an offline read of Attempt 06 for absolute moves only. This exposes volatility in data CSL-001 may use, and its filter depends on range, so the exposure must be disclosed there.
2. **Skill limit.** Accept or change 0.10 before the run.
3. **Name.** D02 made Agora-CSL- the home of CSL-001. Give this test a separate ID to avoid collision.

Also missing, but not blocking: a verified fee source (PR-7) and a recorded E30-R disposition. The Ripeness acquisition gates stay closed; this test needs no acquisition.
