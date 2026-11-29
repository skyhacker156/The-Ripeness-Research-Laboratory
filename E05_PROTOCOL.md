# SL-RP-002-E05 v0.1 | Opportunity development versus forward returns

Status: completed retrospective discovery experiment; no execution authority. Same previously inspected observation session `observe_2026-11-29T053544Z_481725` and eleven outcome reports. No new acquisition or prospective evidence. This protocol describes an exploratory analysis chosen after the discovery outcomes were known. No fitted weights or threshold changes.

## Question and primary endpoint

Does recent development relate to subsequent hypothetical net returns more consistently than the existing snapshot score? Use 15-minute common-decision-deadline net basis points as the focal endpoint; estimated scan-time spread plus two 25 bp taker fees. No fills, slippage, size/depth or realized P&L. Five and thirty minute results are secondary in the paired choice replay only.

## Analysis A: within-transition associations

Reuse E01 for adjacent, rankable, clock-valid, manifest-linked and cutoff-spacing-valid pairs (45–75 s); use E02 for source, population, reference, cost and outcome validation. E02 requires exactly eleven completed observations, and mature outcome reports with one matching parent per slot. Check E01/E02 session and scan hashes agree. Match by slot and symbol, never by row order. Compare the following at the later endpoint, using the earlier endpoint only for changes:

- Snapshot score: recorded final composite score.
- Score change: later minus earlier score.
- Own change: E01 matched-reference own-factor contribution (symmetric algebraic decomposition; not causal or an absolute instrument metric).
- Pressure improvement: log(earlier maximum E02 pressure / later maximum pressure).
- Burden improvement: log(earlier cost burden / later cost burden).

Larger means more favorable in all five diagnostics. Zero/unbounded/nonpositive pressures make the log improvement unavailable. Use identical complete-case rows for all five Spearman rank associations with the later snapshot's 15-minute net return, computed independently per transition using midranks. Retain omitted counts and undefined constant/small-sample correlations. Summarize medians of defined per-transition correlations, not a pooled estimator or p-value. The target is cost-adjusted return, so cost-related features share some mathematical structure with the outcome; these are associations, not independent predictive information. Repeat all associations without LINK/USD as an explicitly post-hoc sensitivity check since the known positive rankable outcomes all came from LINK. Do not treat removal as a selection policy.

## Analysis B: unchanged Ripeness comparator replay

Apply the RP-001 v0.1 B/C score to every available consecutive three-rankable-slot window linked by eligible adjacent comparisons, not just the original final slot. Both use the same history-available cohort, with positive finite burden/liquidity throughout, valid statuses, final setup, spread <=50 bp, liquidity >=$2,000, finite score; burden gate omitted for both research-only arms. Fewer than two candidates -> both abstain. B selects highest snapshot score. C selects highest 0.5 percentile(snapshot score) + one-sixth each of percentile(setup persistence, liquidity min/max stability, log(first/final burden)). Midrank ties; alphabetical symbol tie break. No outcomes enter the selection function. Use the later endpoint's common-deadline outcomes; missing remains null, same selection contributes zero on observed horizons. Compare C minus B net bps. No claim of chronological custody: all data already seen. The additional window is an exploratory extension of RP-001, not a second independent test.

## Integrity and limits

Uses published ripeness.py, rapid_rank.py, rapid_bottleneck.py and rapid_redundancy.py unchanged. Existing verified() checks listed file hashes, not external authenticity; E01 and E02 validate links and configuration. Original I7 comparison outcomes lack explicit per-outcome deadline provenance; common-deadline linkage and recorded arithmetic checked via E02, not original price authentication. Repeated instruments and windows overlap; three transitions and two three-slot decisions come from a single session. No inference of statistical superiority, independence, causal effect, or live/paper P&L. Do not optimize on these data. No automatic execution or modification of Sentinel EAR. A fresh, individually committed, short prospective trial is a separate next step.
