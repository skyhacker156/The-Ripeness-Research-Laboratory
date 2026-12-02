# XMP-001 | Data and provenance inventory

**Disposition: INSUFFICIENT EVIDENCE. Activation: NONE.** The available
material supports descriptive coverage checks, not a causal aligned test.
No new market data was acquired.

## Source pins

| Repository | Inspected commit or public record | Evidence available |
| --- | --- | --- |
| Ripeness Research Laboratory | `97b03da01eb018e1640dc9c39cf2d3fbb3c5e19e`, plus its reachable history and public issue 1 | Experiment protocols, derived rows, summaries, checksums, code and receipt references. Originals of quoted private archives were unavailable. |
| Sentinel_EAR | `49b9715fde2775fcf2ef51d81892c44a04d0056a` and EAR-0022 `9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65` | Paper research harness, fixture data, historical diagnostic records, Alpaca quote and 1-minute bar validation. EAR-0024 Codex evidence `152cc0130301daeb89fd04e238bcfac265a91db1` is a verification branch and contains no corrected execution implementation. |
| Agora CSL / SUBUTAI | `86428ae6b0c9b0d5bec01e75e49ab2a9745358bc` | Founder-relayed Attempt 06 custody and summary, SUB-006 liquidity diagnostics, feasibility requirements. Sealed raw response directories are not in the public checkout. |

**DOCUMENTED** denotes a public or founder-relayed record. **COMPUTED**
denotes calculations run here on the visible bytes or explicitly transcribed
aggregate values. **DERIVED** denotes implications of these records.
**UNVERIFIED** denotes unavailable source evidence or an unresolved property.

## Bitcoin series and evidence gaps

| Evidence | Instrument, venue and resolution | Alignment and reuse limits |
| --- | --- | --- |
| Ripeness E15 | **DOCUMENTED.** Alpaca and Coinbase matched-venue retrospective history. Receipt gives positive-volume minutes and strict-window counts. The receipt itself does not identify the complete instrument list, quote currencies, exact sampling interval, request receive times or raw bar timestamps. | Positive-volume rates differ sharply in the reported data. There are no time-aligned per-venue returns or timestamp/error diagnostics in the public receipt. It supports venue observability comparison only. [E15 issue receipt](https://github.com/skyhacker156/The-Ripeness-Research-Laboratory/issues/1#issuecomment-7264442297) |
| Ripeness E16/E17 | **DOCUMENTED.** E16 cross-venue quote snapshots were reported as 16 scheduled observations, with an E17 five-slot / roughly five-minute comparison. E17's published BTC/USD derived rows include Alpaca entry asks, exit bids, depth and repeated size scenarios. | E16's original collector/protocol and source archive were unavailable; E17 cannot be regenerated from raw quotes using the repository alone. E17 rows contain one execution-side representation and relative slots; they do not supply an aligned reference-venue bid/ask or observable FX series. [E16 receipt](https://github.com/skyhacker156/The-Ripeness-Research-Laboratory/issues/1#issuecomment-7264740690) · [E17 protocol](../../E17_PROTOCOL.md) · [Experiment register](../../EXPERIMENT_LOG.md) |
| Ripeness E18–E22 and E30-R | **DOCUMENTED.** Coinbase candle-based longer-horizon discovery, with E30-R specifying five-minute candles. Published artifacts contain summaries, exposed coverage and a limited candidate comparison. The private underlying archives are unavailable. | Coinbase candle closes alone cannot establish Alpaca quote economics or sequence within a bar. The 75.73 bp E30-R cost is inherited and cancels in its matched comparison; it should not be imported as XMP costs. E30-R was corrected as a candidate and unexecuted in this pin. [Register](../../EXPERIMENT_LOG.md) · [Candidate protocol](../../E30R_PROTOCOL.md) |
| Sentinel_EAR | **SOURCE-REVIEWED.** The Mode A market adapter selects Alpaca US BTC/USD, validates latest quotes, and uses 1-minute completed bars. A founder-reported wider scan had 1-minute bars and USD spot eligibility, and its raw report is referenced by hash. Repository synthetic fixtures are present. | The reported initial scan rejected six quotes as future and 14 as stale; BTC/USD was unavailable for ranking in that scan. This is evidence of timestamp/cutoff sensitivity, and not a measured intervenue clock offset. No synchronized foreign denomination or FX feed is supplied by the fixture or scan report. [Market adapter](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/live_market.py#L20-L71) · [First scan](https://github.com/skyhacker156/Sentinel_EAR/blob/49b9715fde2775fcf2ef51d81892c44a04d0056a/experiments/sl-pt-001/SL-PT-001_First_Genuine_Scan_Finding_2026-11-29.md) |
| Agora CSL / SUB-016A and SUB-006 | **DOCUMENTED.** Attempt 06 records Alpaca BTC/USD five-minute bars and Level 1 quotes in ±120-second windows at 2,000 deterministic closes during September–November 2026 UTC. The record reports 25,910/25,920 bars, 1,041,783 sampled quote records, and 97.65% prevailing quote validity at +10 seconds. SUB-006 reports 96.05% both-side displayed coverage at $50 on Attempt 02 at +10 seconds. | Founder reported offline seal verification of Attempt 06 copies. No raw series were available to Codex here. Sparse windows are not a continuous quote stream or a paired cross-market record. Book size is displayed; it does not establish fillability at signal times. Automated fee retrieval got 403, so PR-7 remains unverified at the source pin. [Attempt 06](https://github.com/skyhacker156/Agora-CSL-/blob/86428ae6b0c9b0d5bec01e75e49ab2a9745358bc/evidence/CSL001_FEASIBILITY_RUN_1_ATTEMPT_6.md) · [SUB-006](https://github.com/skyhacker156/Agora-CSL-/blob/86428ae6b0c9b0d5bec01e75e49ab2a9745358bc/evidence/CSL001_SUB006_LIQUIDITY_DIAGNOSTIC.md) |

## Original cross-currency discrepancy

**UNVERIFIED / not located.** The accessible Ripeness tracked tree and
reachable commit history, public issue 1 (18 comments), pinned EAR
source/research paths, and the CSL feasibility records yielded no original
Bitcoin cross-currency discrepancy record containing identifiable paired
prices, denomination, synchronized timestamps and a conversion reference.
The E15 and E16 registrations are the nearest related provenance, but their
public receipts describe venue-level observations and contain no normalized
cross-currency price calculation. They do not establish the specific
discrepancy. No arbitrage opportunity is inferred.

E15's precise public record is
`E15-001-20261129T232045Z`, issue comment `7264442297`, recorded
`2026-11-29T23:24:54Z`, with reported result seal
`6288a27188753adda26cb207780c73df4fe3820bd07b63f2adc687619c268a65`.
E16 is `E16-001-20261129T233038Z`, comment `7264740690`, recorded
`2026-11-29T23:48:26Z`, with reported result seal
`081f4a0f7ff022d875a7e0ce2aae3f1743c42aca023c9c07d4caee534fd2693a`.
These are receipt locators and reported seals; neither original archive was
available for seal verification here. [E15](https://github.com/skyhacker156/The-Ripeness-Research-Laboratory/issues/1#issuecomment-7264442297) · [E16](https://github.com/skyhacker156/The-Ripeness-Research-Laboratory/issues/1#issuecomment-7264740690)

If the founder has the original record or archive, supply its existing
custody location, implementation hash, manifest, raw timestamp definitions,
and feed symbols. Inspect in place or in a private copy. Do not substitute
a later reconstruction for the original observation.

## Costs, negative results, and code reuse

- **DOCUMENTED.** E17 uses 25 bps per side with entry ask and exit bid
  already embedding spread. It omits slippage, minimum-order and tick
  constraints and tests displayed depth only. E13 varies explicit fees
  (25/10/0 bps), and Ripeness F01 reports none of 14 qualified 15-minute
  candidates positive even at zero fees. F01 also reports E07 full-capture
  12/211 positive, none at half capture, E20 failing replication and E21
  failing its primary criterion. These results reject or restrict their
  particular designs, rather than H1–H4 here. [E17 protocol](../../E17_PROTOCOL.md) · [E13 protocol](../../E13_PROTOCOL.md) · [F01](../../SL-RP-002-F01.md)
- **SOURCE-REVIEWED.** Reuse the concepts and isolated pure functions from
  `ripeness.py` for cutoff checks and file hashing, `rapid_baseline.py` for
  a fixed comparison structure, EAR `acquisition.completeness` for grid
  diagnostics and exact UTC parsing from EAR. Use the pure prevailing-quote
  helper and sample-window handling as references from the CSL Alpaca probe.
  Do not import production broker or capture entry points. E17's
  `rapid_capacity.py` imports missing `rapid_cross_venue.py`; treat that as
  a reproducibility dependency, not reusable working acquisition. [Ripeness baseline module](../../rapid_baseline.py) · [EAR completeness](https://github.com/skyhacker156/Sentinel_EAR/blob/9b2b5a4fbb2d027546968d3436a61bb2b8b5fe65/harness/sl_pt_001i/acquisition.py#L97-L120) · [CSL probe](https://github.com/skyhacker156/Agora-CSL-/blob/97b743f8cb9a9e2ce307b63513c0b02160d95e79/scripts/csl001_alpaca_probe.py)
