# XMP-001 | Bounded cross-market experiment proposal

**Proposed, unfrozen. Activation: NONE.** Existing evidence does not supply
the required point-in-time panel. No signal or outcome test ran.

## Minimum evidence package

First recover the existing E15/E16 archives and original cross-currency
record, if available. If these cannot supply the panel, request founder
review of a small **existing** archive slice before any acquisition. Use two
venues, three spot BTC lanes and one FX lane. The exact product IDs below
are candidates for metadata verification.

| Lane | Purpose |
| --- | --- |
| Alpaca US BTC/USD | Target and sole hypothetical execution lane |
| Coinbase BTC/USD | Same-currency leadership and confirmation |
| Coinbase BTC/EUR | Alternate denomination on the same reference venue |
| EUR/USD spot BBO | Timestamped USD-per-EUR conversion |

The third BTC lane helps distinguish a denomination difference from a
venue difference. An archive with only two BTC/USD lanes can support H1 and
USD confirmation. It cannot establish the cross-currency finding.
Stablecoins are excluded from this first design. Any future substitution
needs a separate timestamped stablecoin/USD basis, conversion spread and
availability. Do not treat USDT/USDC as observed dollars.

**Planning estimate:** one contiguous 28-calendar-day archived slice,
14 development days and 14 untouched evaluation days. One-minute as-of
cutoffs cap the grid at 40,320 per lane and 161,280 across four lanes.
Keep up to 2,689 extra target BBO values at the +30-second offset from
15-minute boundaries, including the terminal endpoint. The +60s and
+120s execution points are on the minute lattice with a short terminal
buffer. FX closure reduces admissible overlap. These are grid counts, not
independent observations or a power calculation. Select minimum eligible
session blocks and triggered observations from development before opening
evaluation. A 28-day slice is an initial feasibility envelope.

Require venue, symbol and currency metadata, both prices and sizes, source
timestamp, receive or publication timestamp, sequence order and clock-error
evidence. Keep source manifests and raw quotes or auditable as-of extracts.
A historical download's present receive time cannot reconstruct historical
availability. An event-time-only archive allows descriptive sensitivity
work. It leaves the causal and economic comparison unverified.

## Causal alignment and hypotheses

Set UTC decision cutoffs. A quote is eligible only when both event time and
availability time are at or before cutoff. Select the latest eligible quote
in receipt or sequence order. Flag ambiguous ties, gaps, future records,
invalid or crossed quotes, and age beyond predeclared limits. Candidate
limits are 15 seconds for BTC quotes and 60 seconds for FX during open
sessions. Retain inter-source timestamp spreads and exclude closed FX
periods. No nearest-time join, forward interpolation, daily FX fixing
applied intraday, or assigning a bar close to its open.

- **H1 leadership:** Compare Coinbase BTC/USD's prior completed 1-minute
  midpoint log return against Alpaca BTC/USD's next 1-minute return. Report
  lag zero and reverse direction descriptively. Use cross-correlation of
  aligned returns, with fixed lags and a clock-error sensitivity.
- **H2 convergence:** Define the basis as `log((Coinbase BTC/EUR mid × EUR/USD mid) / Coinbase BTC/USD mid)`. Examine the
  absolute basis contraction over 15 minutes. Retain sign and spread
  uncertainty; freeze a noise deadband if needed. The basis is a midpoint
  feature. It does not include executable conversion or hedge terms.
- **H3 confirmation:** Use the paired C–A contrast below on the same
  evaluation cutoffs. Report changes in abstention and in exposure.
- **H4 economic persistence:** Compare the same model outcomes after
  manual latency and costs. Report any unresolved execution references
  and the strength of the timing and cost assumptions.

## Four configurations

Use one common 15-minute decision grid, long-only research rules, fixed
exposure and fixed horizon. The primary comparison is C–A. D–C is the
incremental filter check. No fallback to whichever conventional baseline
looks best.

| Arm | Prespecified rule |
| --- | --- |
| A · conventional momentum | Target five-minute as-of log return is positive. |
| B · conventional mean reversion | The same target return is negative. |
| C · cross-market confirmation | Apply A and require a positive reference BTC/USD prior completed one-minute return. Keep the currency basis as separate H2 evidence. |
| D · C plus basic spread and liquidity filters | Apply C with a prespecified target-side spread ceiling and displayed-depth minimum at the information cutoff. Freeze the constants before evaluation. |

Use shared predecision data-quality eligibility. A rule that does not
enter on an eligible cutoff holds cash for comparison. Retain triggered
rows later missing entry or exit evidence as unresolved, with counts by
arm and a prespecified missingness sensitivity. Do not select a pleasant
subsample ex post. Report paired coverage and abstention separately.

## Execution assumptions and inference

- Assume a fixed 60-second manual delay for the primary entry and exit,
  at cutoff +60s and cutoff +15m +60s, with nonoverlapping scheduled holds.
  Use 30s and 120s as frozen sensitivities. Verify quote freshness, depth
  and chronology at both references. Exit depth was unavailable at entry
  and cannot condition initial selection. No later quote substitution.
- Use target entry ask and exit bid with explicit per-side fee and adverse
  slippage assumptions. Spread is already embedded. Prior 25 bps per
  side is a scenario, pending fee provenance. Keep costs, size and any
  execution constraints identical across arms. Report gross, after-spread
  and cost-adjusted proxies. Displayed size alone provides no fill or
  partial-fill evidence. The manual delay is an assumption until measured
  in an authorized workflow.
- Fix all definitions, data-quality rules, comparator order and evaluation
  dates on development. Purge labels crossing the split and embargo at
  least the hold plus maximum latency and longest lookback. Known E15/E16
  periods are exposed. No held-out outcome access before design and input
  pins, no parameter sweep, and no selecting new horizons on evaluation.
- Aggregate paired differences by UTC day or FX session, use
  whole-day/session block resampling or an equivalent predeclared method,
  and report uncertainty and effective block count. Intraday windows and
  repeated sizes are dependent. There is one primary C–A contrast.
  Apply Holm correction across H1, H2 and D–C if making confirmatory
  claims about those secondary tests. Treat clock, latency and cost
  sensitivities as checks, not additional success criteria.

Statistical predictability and cost-adjusted proxies are separate findings.
Neither establishes realized profitability, fill quality or arbitrage.
This proposal changes no EAR logic and supplies no execution authority.
