# E08 operations — Windows PowerShell

Additive to the existing Ripeness lab; requires the unchanged RP-001, E01, E02, E03, E05 and E06 modules/protocols, and `test_rapid_prospective.py` for test fixtures. No extra Python dependencies. E08 does not place orders or acquire market data. Its "independent" rules share Sentinel's research cohort and recorded prices. Existing E06-001 remains the first prospective priority. Do not conduct concurrent acquisitions. No fresh trial has been run.

## Install and publish

If already installed, skip extraction rather than overwrite files.

```powershell
cd "$HOME\sentinel_ripeness_lab"
Expand-Archive -Path "$HOME\Downloads\SL-RP-002-E08_Rapid_Baseline_Lab.zip" -DestinationPath "$HOME\sentinel_ripeness_lab"
py -3.12 -B -m unittest -v test_rapid_baseline
if ($LASTEXITCODE -ne 0) { throw 'STOP: test failure' }
Get-Content .\E08_SHA256SUMS.txt | ForEach-Object {
    $expected, $file = $_ -split '\s+', 2
    if ((Get-FileHash $file -Algorithm SHA256).Hash -ne $expected) { throw "Hash mismatch: $file" }
    Write-Host "PASS $file"
}
git add rapid_baseline.py test_rapid_baseline.py E08_*
git diff --cached --stat
git commit -m "SL-RP-002-E08: Conventional market baseline comparison"
git push origin main
```
Expect 17 passes with both discovery archives, otherwise 16 passes and one skip. For archive test, optionally set `E08_SCANS` and `E08_OUTCOMES` to exact original ZIP paths. Do not alter the stored results just to change the test environment. Git LF/CRLF conversion may affect byte hashes; resolve mismatch before proceeding.

## Replay (optional, offline)

```powershell
$obs = "$HOME\sentinel_preflight\observe_2026-11-29T053544Z_481725"
$forward = "$HOME\sentinel_forward_I7"
$out = "$HOME\sentinel_ripeness_results"
New-Item -ItemType Directory -Force $out | Out-Null
py -3.12 -B rapid_baseline.py replay --scans "$obs" --outcomes "$forward" --out "$out\E08_replay_001.json"
```
No overwrite. The E08 discovery summary records the actual I7 archive replay, not a fresh prediction.

## Future trial — NOT authorized by this document

Only after E06-001 is complete (or separately explicitly rescheduled), I9-G01/G02 closure independently reviewed, founder authorizes acquisition, and both registration/prediction receipt mechanisms are ready. Use a separate clean pinned EAR worktree. If any step fails, preserve the attempted trial and close as unavailable. Do not register until ready to actually start. The ~45–55 minute E08 trial reuses E06 grid and maturities, rather than the earlier rough 15–30 minute design estimate.

```powershell
cd "$HOME\sentinel_ripeness_lab"
$ear = "$HOME\Sentinel_EAR_GPT"
$approved = 'REPLACE_WITH_EXACT_40_CHAR_REVIEWED_COMMIT'
$trial = Join-Path "$HOME\sentinel_E08_private" ("E08-" + (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ'))
py -3.12 -B rapid_baseline.py register --root "$trial" --ear-path "$ear" --reviewed-ear-commit "$approved"
if ($LASTEXITCODE -ne 0) { throw 'STOP: registration failed' }
```
Post the printed **E08** registration commitment in an independent server-timestamped unedited comment before acquisition; no raw data or credentials. Start within five minutes. With the established local paper-key helper (stop if absent):

```powershell
cd "$ear\harness"
Invoke-WithPaperKeys { py -3.12 -B -m sl_pt_001i.preflight observe --live-read-only --out "$trial\scans" }
```
Return to lab; use exact new session folder, never a guessed or old directory:

```powershell
cd "$HOME\sentinel_ripeness_lab"
$obs = 'REPLACE_WITH_EXACT_NEW_OBSERVATION_FOLDER'
py -3.12 -B rapid_baseline.py plan --root "$trial" --ear-path "$ear" --scans "$obs"
```
Post printed E08 plan commitment before RECEIPT DEADLINE UTC; never inspect forward outcomes before that. If abstaining, score without `--outcomes`; otherwise, after OUTCOMES MATURE UTC, confirm pinned EAR worktree and collect once:

```powershell
cd "$ear\harness"
py -3.12 -B -m sl_pt_001i.preflight outcomes --scan-report "$obs\observation_11_scan_report.json" --live-read-only --out "$trial\forward"
cd "$HOME\sentinel_ripeness_lab"
$forward = 'REPLACE_WITH_EXACT_NEW_OUTCOME_FOLDER'
py -3.12 -B rapid_baseline.py score --root "$trial" --outcomes "$forward"
```
Abstention: `py -3.12 -B rapid_baseline.py score --root "$trial"`.
Failure or late/missing receipt: `py -3.12 -B rapid_baseline.py close --root "$trial" --reason 'ACTUAL_REASON'`.
Stop within sixty minutes where feasible. Preserve E06 registration/plan (reused by the adapter), all E08 sealed records, manifests, receipt URLs and evidence privately. The module checks local timing and linkages, not external custody. Reviewer verifies receipts independently. No actual trading, no inferred execution success, no claim of predictive superiority.
