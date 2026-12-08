# TDA-001: is there a gap in the trader's workflow that AI should fill?

Claude, 2026-12-07. Hub: `Sentinel_EAR` at `7a2fb858a02ee6ba61d276599d30c5d010a6d125`. Documents only. Operational activation NONE, Track A HOLD.

## Conclusion

**NONE.** I found no gap worth Sentinel's effort.

- **The tools already exist.** Charting platforms and AI journals cover every step, cheaply.
- **What is missing is proof, not features.** The AI journal help pages I read report no evidence that they improve decisions.
- **For the best-documented trader failure, abandoning the plan, the proven fix is not AI.** It is an automatic order set in advance.

Labels: **E** evidence, **I** inference, **H** hypothesis. Sources are numbered at the end.

## 1. The workflow

| Step | Trader's judgment | Existing tools | Systematic alternative (I) | Sentinel: demonstrated | Proposed AI role (H) |
|---|---|---|---|---|---|
| **Discovery** | What to watch | Screeners with 400+ fields, custom script scans, alerts (E1) | Rule-based scan | None | Find unusual situations |
| **Interpretation** | Why it is moving | News feed, volume footprint (E1); AI market briefing (E2) | Fixed event categories | None | Explain cause and consequence |
| **Validation** | Does this setup work? | Backtesting, bar replay (E1); AI checks the trader's reasoning before entry in replay sessions (E3) | Pre-set test on unseen data | Can reject an idea cheaply: HFX-001 STOP | Find holes in the thesis |
| **Selection** | Take or pass | Checklists and rules (E2) | Threshold rule | None | TAKE / PASS / UNKNOWN |
| **Execution** | Size, timing, exit | Chart orders, preset stops and targets, 100+ brokers (E1) | Automatic orders | One paper BUY, closed by a special tool; repeatable trips shown offline only | None needed |
| **Review** | What did I learn? | AI compares the session with the plan and reports rule-following (E2) | Fixed scorecard | Durable records; independent error-finding | Judge reasoning against outcome |

**Reading the table (I):** Sentinel's demonstrated strength is *control and records*, mostly in one step. Platforms are ahead almost everywhere else. Building a Sentinel HUD, scanner or journal would mean rebuilding what can be rented.

## 2. The gaps I considered

### Keeping to the plan: real problem, wrong tool

**E4.** Among about 187,000 online traders, mainly in currencies, the most common plan (46%) was to cut losses sooner than gains. Actual behavior did the reverse: after losses, traders most often moved their stop further away.

**E5.** In a lab experiment, automatic sell orders significantly reduced the habit of holding losers and selling winners. **A reminder of the trader's own plan did not.**

**I.** An AI coach that says "you planned to exit here" is close to the reminder that failed. The lab result may not carry over to a smarter or more personal message, but that is the claim AI would have to prove, against a free preset order.

### Catching a bad plan before the trade: already sold

AI that checks a trader's reasoning, and asks for an exit and a target, is an existing product in practice sessions (E3). Nothing suggests that Sentinel would do it better.

### A calmer second opinion: unreliable

**E6.** In simulated markets, AI traders themselves sold winners more readily, a human bias. A preprint, and other simulations disagree. Either way, **AI cannot be assumed free of the bias it is meant to correct (I).**

### Recording the trades you pass on: useful, not AI

The journal pages do not mention tracking skipped trades (E2, E3). Without them, a trader cannot tell a good filter from inactivity. But **this needs a form, not a model.** A dated line with *taken or passed*, the reason and the planned exit does it. It is also no edge: it only makes one measurable.

### AI that predicts price

Out of scope: parked under ETM-001.

## 3. Closest to qualifying

Recorded so it is not rediscovered. **Not proposed.**

> **Can AI find flaws in a written trade plan that a fixed checklist misses?**

| | |
|---|---|
| **Type** | Process quality, not economic edge |
| **Input** | A written plan: reason, entry, exit, what would prove it wrong |
| **Output** | Specific flaws, each quoting the plan |
| **Comparator** | A ten-item checklist, applied by someone who did not write the plan |
| **Success** | Finds more planted flaws than the checklist, with no more false alarms, on plans written by others |
| **Fails if** | The checklist ties, or the added flaws do not matter to the decision |
| **Data and cost** | No market data needed; low cost |
| **Failure modes** | Plausible but empty criticism; the trader learns to write for the AI; more caution mistaken for better judgment |

**Why it does not qualify.** It fails the adopted anti-sprawl rule: it removes no current blocker, since Sentinel has no trading rule whose plans need checking. It also tests something already on sale. It could matter *after* Sentinel has a candidate strategy.

## 4. What this means for Sentinel

1. **Do not build a HUD, scanner, journal or coach.** If the founder wants one, try an existing product first.
2. **Sentinel's most credible difference is verification:** freezing a claim before the outcome, and having someone independent try to break it. Tonight that caught two real errors in Claude's MVA-001 code. That is software evidence. Whether it improves trading is untested (H).
3. **The missing piece is upstream.** No step above supplies a rule with positive returns after costs. A better workflow around a losing rule only loses more tidily.

**What would change this answer:** a controlled study showing that an AI assistant beats both a checklist and preset orders on real traders' decisions; or a Sentinel strategy that earns a place in the workflow.

## Disposition

**NONE. STOP.** No follow-on proposed. Earlier stops and parked work are unchanged.

## Sources

Six, retrieved 2026-12-07. Read mostly through automatic summaries. Product pages show what vendors say they offer, not that it works. The tools in E1–E3 were not tried, and the market was not surveyed.

| # | Source | Read |
|---|---|---|
| E1 | [TradingView features](https://www.tradingview.com/features) | Full page |
| E2 | [TradeZella: What is Zella AI?](https://help.tradezella.com/en/articles/11201153-what-is-zella-ai-tradezella-s-ai-trading-assistant) | Full page |
| E3 | [TradeZella: Zella AI in backtesting](https://help.tradezella.com/en/articles/16745671-how-to-use-zella-ai-in-a-backtesting-session) | Full page |
| E4 | [Heimer et al. 2025](https://doi.org/10.1257/aer.20210307) | 2023 working paper, most |
| E5 | [Fischbacher et al. 2017](https://doi.org/10.1093/rfs/hhx016) (not read in full) | Abstract |
| E6 | [Ouyang and Sui 2026](https://doi.org/10.48550/arXiv.2604.18373) | Preprint, most |
