# RME-001: does forced trading move prices predictably?

Claude, 2026-12-07. Hub: `Sentinel_EAR` at `76ae0743417e1f833b9308febbebccfc73700cd0`. Documents only: no data, code, test or order. Operational activation NONE, Track A HOLD.

## Conclusion

**Yes, there is credible evidence for one mechanism: institutions selling stocks before month-end to raise cash. It is not worth testing now.**

It is real enough to keep on file, but too small for Sentinel to confirm in a reasonable time, and it concerns stock indexes, not Bitcoin. The other two areas are weaker.

| Rank | Mechanism | Action known ahead? | Price effect shown? | Net profit shown? |
|---|---|---|---|---|
| **Candidate** | Month-end cash selling (stocks) | **Yes, from the calendar** | **Yes, with a rule-change test** | No |
| Not selected | Portfolio rebalancing (stocks, bonds) | Inferred, not seen | Yes, one working paper | Claimed, in-sample |
| Not selected | Mutual fund forced sales (stocks) | Partly; holdings two months old | Disputed | Faded by 2010 |
| Not selected | Crypto liquidations | No | Not predictably | No |

Study results are OBSERVED (retrieved 2026-12-07); comparisons DERIVED; items marked ASSUMED are mine.

## Candidate: month-end cash selling

[Etula et al. 2020](https://doi.org/10.1093/rfs/hhz054), peer-reviewed, most of it read.

| | |
|---|---|
| **Constraint** | Pensions and other payments fall due at month-end. Stock sales then took three days to settle, so cash for the last trading day (T) required selling by T−4 |
| **Seen beforehand** | The calendar and the settlement rule. Not who sells, or how much |
| **Chain** | Payment due → must sell by a known day → prices dip → buyers return → rebound |
| **Evidence: action** | Institutional trade records, 1999–2013: net selling peaks on T−4 |
| **Evidence: price** | US stocks since July 1995, against an average day: −37 bp over T−8 to T−4, then +25 bp over T−3 to T−1 |

**Why this is not ordinary reversal.** Reversal has no reason to care about settlement rules. In October 2014, 13 European countries cut settlement from three days to two. The authors predicted that the turning point would move closer to month-end. Compared with seven countries that did not change, it did (a significant shift in return autocorrelation). **That is the strongest evidence in this screen.**

**Best alternative explanation.** The long-known "turn of the month" effect from salary and pension money being *invested*, or chance among many calendar patterns.

**Falsifiable prediction.** The turning day follows the rule. US settlement became two days in 2017 and one day in 2024, so the last selling day should have moved from T−4 to T−3, then T−2 (DERIVED). If the dip stays at T−4, or vanishes, the mechanism fails.

**Simple comparator.** Holding the same index on the same number of other days, plus a generic short-term reversal rule. No AI is needed: this is a calendar rule.

**Evidence against, and limits**

- US price results end in 2013, and publication may have eroded them. I did not look for later replications.
- Any later drop in settlement days also shortens and may weaken the effect.
- One research team; a search among calendar days invites false finds.
- No trading strategy net of costs is reported in the part I read.
- It needs stock-index data and products Sentinel does not have. Nothing supports carrying it over to Bitcoin.

**Why not test it now.** If the rebound were still the full 25 bp, and three-day returns vary by about 1.8 points (ASSUMED), one test per month would need about **27 years** to confirm it ((2.49 × 180 ÷ 25)² ≈ 321 months). Testing 2014–2026 history instead would have roughly even odds of detecting it, even at full strength. Pooling countries would help, but needs far more data, with rights we have not cleared.

## Not selected

### Portfolio rebalancing

[Harvey et al. 2025](https://doi.org/10.3386/w33554), a working paper, not peer-reviewed; one author works at an asset manager. Funds holding fixed stock/bond mixes must sell whichever rose. When stocks are overweight, the next day's stock return is about 16–17 bp lower. A strategy on this shows a return-to-risk (Sharpe) ratio of 1.11, "close to 1" after costs.

**Larger than the candidate, but less secure:**

- The forced action is never seen. It is *calculated from past returns*, so it is hard to separate from reversal, although the month-end part appears only in the last week.
- Key settings were chosen using the full sample.
- It does not appear before 1997.

**What would change the ranking:** an independent test on data after March 2023 with settings fixed. Even at the published strength, that takes about 5 years to confirm ((2.49 ÷ 1.11)²); at half strength, about 20.

A cleaner relative is leveraged funds, whose daily trades follow a formula. [Zhao 2026](https://doi.org/10.48550/arXiv.2608.03703), a preliminary draft partly read, finds large reversals in two Korean stocks, but the price was already distorted *at the open*. Others knew the formula too. Predictable action is not the same as available profit.

### Mutual fund forced sales

- **For:** [Dyakov and Verbeek 2013](https://doi.org/10.1016/j.jbankfin.2013.08.013), read in its 2011 draft, predicted forced sellers using only public information. Betting against their small stocks earned about 0.5% a month over 1990–2010.
- **Against:** in the same draft, the small-stock gain was about zero after 2000, and trading costs were not modeled.
- **Against:** [Wardlaw 2020](https://doi.org/10.1111/jofi.12962) (not read in full; abstract) found that the usual measure of selling pressure contains the stock's own return by construction. Corrected, the price effect is "fairly negligible".

**Reject.** Stale holdings, a disputed effect and a faded profit.

### Crypto liquidations

This is the closest to what Sentinel trades, and the most clearly forced: exchanges close losing positions automatically. But the trigger depends on price itself, so **predicting the liquidation means predicting the price.**

[Garcia Seuma 2026](https://doi.org/10.48550/arXiv.2607.27070), a one-author preprint, studied seven major Bitcoin cascades. No warning sign worked across all seven, and one that fit October 2025 failed on August 2024. Detailed Binance liquidation records are no longer freely available.

**Reject for prediction.** Trading the rebound *after* a cascade was not examined; at 24 hours or less, it would also fall under the HFX-001 STOP.

## Three different claims

| Claim | Month-end cash | Rebalancing | Fund sales | Liquidations |
|---|---|---|---|---|
| The action can be predicted | Yes | Likely | Weakly | No |
| It moves prices predictably | Supported | Supported, one paper | Disputed | No |
| It pays after costs | Not shown | Claimed | Not shown | Not shown |

**Most claims stop at the second line.** Sentinel should not treat a visible forced seller as an opportunity without the third.

## Disposition

**Candidate recorded; STOP. No protocol proposed.**

Reopen only if an independent study shows the turning day moved after the 2017 or 2024 settlement changes. That is cheap to watch for and needs no work from us.

Scope: six studies, read mostly through automatic summaries of their full text, so check a number before reusing it. Earlier stops and parked work are unchanged.
