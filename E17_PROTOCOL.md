# SL-RP-002-E17-v0.1 | Executable opportunity capacity
Classification: RETROSPECTIVE_QUOTE_CAPACITY. No order authority. No network.

Source: E16-001_Evidence.zip; complete 16-slot observation. Require exact archive inventory; re-score with the original E16 source and protocol hashes, verify equality to archived result. No rewriting source or E16 decisions.

Population: all seven E16 symbols, entry indices 0–10, exit index +5 (285–315 seconds). Four hypothetical gross entry notionals USD 25, 50, 100, 150; 77 windows each. Reuse E16 validity and 50 bp maximum entry spread. No selection or external momentum gate: this is ex-post opportunity capacity, not a strategy. All exclusions retained; first failing gate recorded in order: interval, entry validity, spread, ask depth, exit validity, bid depth. No missing result treated as zero. Displayed exit quantity must cover entry quantity N/ask. Round-trip entry-notional capacity = min(ask*ask_size, ask*exit_bid_size). Exit capacity is not knowable at entry time.

Net USD = N * ((exit_bid/entry_ask)*(1-0.0025) - (1+0.0025)). Spread embedded in prices; do not subtract it again. Threshold for target T: exit_bid/entry_ask >= (1+fee+T/N)/(1-fee). Both $1 and $3 targets. Notional excludes entry fee; no minimum order size, tick rounding, slippage, fills, deeper book, latency or order authority modeled. Ungated sensitivity ignores spread/depth only, retaining valid paired quotes and interval.

Report all 308 rows, gate counts, net extrema and medians, target hits, per-symbol summaries. No inference of statistical independence from overlapping windows or sizes. Fixed source already observed; retrospective not prospective; no generalization to other regimes. E16 raw quote validation and custody limitations inherited. Do not use results to change authorized exposure or original decisions.
