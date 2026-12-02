# XMP-001 | Codex feasibility return

**INSUFFICIENT EVIDENCE. Activation: NONE.** The inspected repositories
support descriptive venue coverage and capacity checks. They do not
supply synchronized BTC/USD, BTC/EUR and EUR/USD observations with
point-in-time availability evidence. H1–H4 remain untested.

## Findings

1. **Original discrepancy UNVERIFIED.** The reachable Ripeness history,
   public issue 1 receipts, pinned Sentinel_EAR research and the CSL-001
   records did not yield the original Bitcoin cross-currency observation
   and its paired raw prices, conversion and timestamps. Ripeness E15
   and E16 are related cross-venue records with precise public receipt
   and reported seal locators. They do not substantiate the claimed
   cross-denomination price discrepancy or any executable arbitrage.
   [Inventory and source pins](XMP-001_DATA_INVENTORY.md)
2. **Descriptive result only.** The published E15 counts give positive
   volume on 7.84% of reported Alpaca minutes and 93.59% of Coinbase
   minutes, a difference of 85.75 percentage points. The published E17
   derived BTC/USD rows classify all 11 overlapping windows as observed
   proxies at each of $25 and $50. At each of $100 and $150, all 11
   failed the entry-depth check. These are fixed, dependent windows
   and unaudited raw inputs. The differences cannot identify leadership,
   convergence, signals, or profitability. [Sanitized reproducible arithmetic](XMP-001_INVENTORY_CHECKS.json)
3. **Smallest initial study.** Use causal backward as-of alignment,
   one pinned lagged-return leadership contrast, one normalized basis
   convergence check, and a fixed matched A–D comparison. Use one
   target, one reference venue, three BTC lanes and one timed FX lane.
   The first planning envelope is 28 days with at most 161,280 minute
   as-of rows before the execution timing buffer and 2,689 extra target
   snapshots. Preserve FX closures, causal latency, spread, depth and
   fee uncertainty. The sample size is a planning estimate. It does
   not establish statistical power. [Experiment proposal](XMP-001_EXPERIMENT_PROPOSAL.md)

## Next founder waypoint

Locate or authorize review of an **existing** source archive first. Provide
its exact private custody locator, manifest, protocol and source hashes,
product identifiers, and timestamp semantics. Only if that package is
insufficient should GPT review the smallest additional archival slice.
No acquisition command is released. No XMP evidence is required for D13.

To reproduce the aggregate arithmetic offline on Windows, from the existing
Ripeness repository root with Python 3.12 and a clean tree, fetch the evidence
branch and pin its exact published SHA from the XMP-001 receipt.

```powershell
Set-Location -LiteralPath (Join-Path $HOME 'The-Ripeness-Research-Laboratory') -ErrorAction Stop
$Dirty = git status --porcelain
if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Use a clean checkout.' }
$EvidenceCommit = '<full published XMP-001 evidence commit>'
if ($EvidenceCommit -notmatch '^[0-9a-fA-F]{40}$') { throw 'Supply the published evidence pin.' }
git fetch --no-tags origin refs/heads/codex/xmp-001-feasibility
if ($LASTEXITCODE -ne 0) { throw 'Evidence fetch failed.' }
git switch --detach $EvidenceCommit
if ($LASTEXITCODE -ne 0 -or (git rev-parse HEAD) -ne $EvidenceCommit) { throw 'Evidence pin mismatch.' }
$Actual = py -3.12 -B .\state_collector\XMP-001\xmp_inventory_checks.py
if ($LASTEXITCODE -ne 0) { throw 'Inventory arithmetic failed.' }
$Expected = Get-Content -LiteralPath '.\state_collector\XMP-001\XMP-001_INVENTORY_CHECKS.json' -Raw
if (($Actual -join "`n").Trim() -ne $Expected.Trim().Replace("`r`n", "`n")) { throw 'Result differs.' }
$Actual
```

GitHub fetch is the only network step in this block. The computation is
read-only and creates no data files. Linux reproduction was run, Windows
commands were source-reviewed. No broker connection, credentials, orders,
paid data, market capture or EAR changes occurred.

**Priority checkpoint.** EAR-0024 is independent and higher priority.
At the remote checks made during this work, the EAR-0024 corrected
implementation was not published. The only EAR-0024 branch observed was
the Codex baseline verification branch `152cc0130301daeb89fd04e238bcfac265a91db1`.
On corrected candidate publication, leave this XMP checkpoint sealed
and resume EAR-0024 closure against its exact implementation pin.
