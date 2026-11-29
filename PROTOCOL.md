# SL-RP-001 v0.1 — longitudinal Ripeness pilot

**Status: candidate for Founder adoption. No execution authority.** Research only, isolated from Sentinel EAR and its active implementation. Discovery data: observation session `observe_2026-11-29T053544Z_481725` and its eleven forward reports. This session has already been seen and must never count as prospective evidence. Source baseline: EAR `4bea81d`; future acquisition must retain its radar-0.1 definitions and listed limits. Record exact acquisition revision for every session; configuration changes require a new experimental stratum or protocol. The tool cannot verify code equivalence from reports alone.

## Claim and comparison

Does adding recent trajectory information improve the hypothetical net return of a selection relative to the existing snapshot score? Compare B (instantaneous score) vs C (same score plus trajectory). This is an incremental-value pilot, not a test of the full Ripeness concept, existing gate validity, execution quality, or all trading methodologies. An ordinary indicator-only A arm is deferred to avoid confounding this first contrast.

## Fixed observation design

Before the first new session, adopt and preserve this protocol, script hashes, and a schedule of 30 manually initiated ten-minute session attempts across at least 10 dates, spaced at least 45 minutes start-to-start. Do not choose sessions after viewing markets, replace failed attempts, or stop on favorable results. The schedule is a Founder decision; no automation implied. Keep a ledger of every scheduled attempt, actual times, acquisition revision, archive hashes, result (including refusals/missing/abstentions), and plan receipt. Rolling 300-minute histories can still overlap and returns share market regimes; sessions are not guaranteed independent.

Use exactly slots 9, 10 and 11 (one decision per session), all completed and canonically rankable, no reported clock discontinuity, actual cutoff intervals 45–75 seconds. No substitution with an earlier favorable slot. If any required observation is unavailable, abstain/record unavailable. Use original scan records, not I7-D01 transition labels. Read-only acquisition configuration must be consistent across attempts. Data validity as represented in original scans is accepted conditionally; source authenticity and raw return sequences are not reconstructed.

## Matched research-only cohort

Require valid individual metrics in each of the three slots, positive finite cost burden and liquidity; in the final slot require a recognized setup, spread <=50 bp, top-of-book liquidity >=$2,000, and finite existing snapshot score. Include both ranked and economically excluded members in this **counterfactual research cohort**. The cost-burden gate is deliberately *not* a cohort restriction for either arm: otherwise the discovery session has no qualifying candidates. The canonical cost-burden limit remains 1.0, as do all other execution rules. This is not a relaxation of any order policy, nor an alternate executable shortlist. Both arms use the same history-available cohort to isolate the incremental score; this does not measure the effect of history availability itself. If fewer than two candidates, both abstain. Use recorded metrics (rounded precision), not reconstructed prices. Keep all exclusions in the original archive.

## Predetermined scores

For each candidate let S be the existing final-slot snapshot score. Let P be the count (1–3) of consecutive sampled slots backward from slot 11 having any setup in common with the final slot, ending at the first absent common setup. P is not a continuous duration and does not guarantee the same setup label in every slot. L = min(liquidity across 3 slots)/max(liquidity across 3 slots). E = log(burden at slot 9 / burden at slot 11); positive means improving burden. L is stability, not improvement; spread and liquidity eligibility tested at final slot only. Let Q(x) be within-cohort percentile midrank on [0,1], larger is better, ties averaged. B selects highest S. C selects highest 0.5 Q(S) + (Q(P)+Q(L)+Q(E))/6. Ties use ascending symbol string. No fitted weights; 50:50 split and three slots are provisional design choices, not derived optimal parameters. Do not change during pilot. Both choose exactly one hypothetical long position with identical notional; no orders.

## Prospective custody and endpoints

Use `plan` without `--discovery` after the final observation and before its existing common decision deadline (final cutoff +300 seconds). Use only the scan directory/archive, not the outcome directory. Preserve plan JSON, script hash, source archive hash and plan hash in an externally timestamped receipt before the deadline (e.g. submit plan to an independent reviewer); local time and a self-generated hash are not trusted proof of chronology. No forecasts for already viewed outcomes; the script rejects the known discovery session and late local timestamps but cannot detect all leakage, clock tampering or rehashed artifacts. Do not upload identifiers or secrets. If timestamp cannot be established independently label prospective custody UNVERIFIED. No retiming or replacement of late plans.

Collect the original final-slot outcome report after all three horizons mature, using the existing read-only EAR outcome command under separate authorization. Both arms use common-decision-deadline comparison returns (last completed close at decision deadline and horizon, scan-time estimated spread + two taker fees). 15 minutes is the sole primary endpoint; 5 and 30 are descriptive secondary endpoints. Paired effect = C net bps minus B net bps; identical selection contributes zero, not a discarded pair. No slippage, fill probability, size/depth or contemporaneous execution costs modeled. Missing outcome stays missing, not zero. Never use original-reference outcomes as replacements. No portfolio return or actual P&L claim.

At end of all 30 scheduled attempts report counts of unavailable, abstained, valid pairs, distinct choices, positive net per arm, mean/median paired 15-minute difference, win/tie/loss, missingness, dates and acquisition versions. At least 20 valid pairs and at least 10 different-selection pairs are minimum interpretability targets; otherwise inconclusive. Even if met, treat as exploratory/descriptive, not statistical proof; no promotion based on this pilot. A subsequent separately frozen validation with date/session-clustered uncertainty and an appropriate sample-size design is required. Do not optimize weights from the pilot and report the same pilot as validation.

## Operating constraints

No changes to active EAR, no market access from this tool, no credentials, no automated or paper orders, no new scanner indicators, no execution authority. No raw bar sequence retained in supplied discovery evidence; residual volatility/composition tests and independent factor dependence remain deferred. Do not delay first governed BTC/USD paper round trip for this research.

## Discovery replay (not a test)

Both B and C select LINK/USD from three matched candidates ARB, LINK, UNI. Common-deadline returns: -24.84, +37.97, -36.67 bp at 5, 15, 30 minutes respectively. Paired difference zero at every horizon. This replay verifies format compatibility and calculation, not predictive value. No rule was changed to force a divergent selection.
