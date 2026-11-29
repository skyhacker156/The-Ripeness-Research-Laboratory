# E06 quick operating guide — Windows PowerShell

Candidate only; install and test now. Do not run live acquisition until independent I9-G01/G02 closure and Founder authorization. Current remote at development: EAR `11fcb3b3` (blocked). No new market evidence. All trial files stay outside repositories. Use a dedicated clean worktree pinned to the independently reviewed commit; no concurrent Claude acquisition. Existing `ripeness.py` is required unchanged (SHA-256 a5e94b06f6d222e65c1909545c44f239f96a578690b79ecb9645b2d31da04a63). If the hash differs, stop and resolve exact bytes, including line endings; don't silently normalize the baseline.

## Install and publish

```powershell
cd "$HOME\sentinel_ripeness_lab"
Expand-Archive -Path "$HOME\Downloads\SL-RP-002-E06_Rapid_Prospective_Lab.zip" -DestinationPath "$HOME\sentinel_ripeness_lab"
py -3.12 -B -m unittest -v test_rapid_prospective
if ($LASTEXITCODE -ne 0) { throw 'STOP: test failure' }
git add rapid_prospective.py test_rapid_prospective.py E06_*
git diff --cached --stat
git commit -m "SL-RP-002-E06: Single-trial prospective Ripeness protocol and controls"
git push origin main
```

## Start one trial (only after readiness is reviewed)

Create a dedicated GitHub issue for hash commitments before starting. No raw prices, private account information or credentials in that issue. A private authenticated independent timestamp service/reviewer can substitute. Use an unedited comment with the printed exact commitment line. Do not rely on git author timestamps. Send the two receipt URLs and sealed records to the independent reviewer later. The controller never verifies external receipts itself.

```powershell
cd "$HOME\sentinel_ripeness_lab"
$ear = "$HOME\Sentinel_EAR_GPT" # must be the clean reviewed worktree
$approved = 'REPLACE_WITH_EXACT_40_CHAR_REVIEWED_COMMIT'
$trial = Join-Path "$HOME\sentinel_E06_private" ("E06-" + (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssZ'))
py -3.12 -B rapid_prospective.py --root "$trial" register --ear-path "$ear" --reviewed-ear-commit "$approved"
if ($LASTEXITCODE -ne 0) { throw 'STOP: registration failed' }
```

Post registration commitment BEFORE acquisition. Within five minutes of registration, run the following ONLY using the established local paper-key helper (if absent, stop; do not paste credentials into chat):

```powershell
cd "$ear\harness"
Invoke-WithPaperKeys { py -3.12 -B -m sl_pt_001i.preflight observe --live-read-only --out "$trial\scans" }
```

If it fails, close the trial. Use exact printed observation folder, not a previous session or guessed latest folder:

```powershell
cd "$HOME\sentinel_ripeness_lab"
$obs = 'REPLACE_WITH_EXACT_NEW_OBSERVATION_FOLDER'
py -3.12 -B rapid_prospective.py --root "$trial" plan --ear-path "$ear" --scans "$obs"
if ($LASTEXITCODE -ne 0) { throw 'STOP: plan refused; close this trial' }
```

Post the printed plan commitment before RECEIPT DEADLINE UTC. If receipt absent/late, close with actual reason; no replacement. If choices are empty, score immediately without --outcomes. Otherwise return after OUTCOMES MATURE UTC; no background automation. Only one final-slot outcome acquisition, no repeated attempts. Confirm same reviewed worktree before fetching. Do not fetch before the printed time.

```powershell
cd "$ear\harness"
py -3.12 -B -m sl_pt_001i.preflight outcomes --scan-report "$obs\observation_11_scan_report.json" --live-read-only --out "$trial\forward"
cd "$HOME\sentinel_ripeness_lab"
$forward = 'REPLACE_WITH_EXACT_OUTCOME_FOLDER'
py -3.12 -B rapid_prospective.py --root "$trial" score --outcomes "$forward"
```

Abstain: `py -3.12 -B rapid_prospective.py --root "$trial" score`.
Failure, overrun, or unavailable custody: `py -3.12 -B rapid_prospective.py --root "$trial" close --reason 'ACTUAL_REASON'`.

Keep registration.json, plan.json (if any), result.json, raw evidence, receipt URLs and console failures. Never overwrite. Stop at the one-hour operator budget and record unavailable rather than wait indefinitely. The controller enforces local time bounds on scoring, not hard process termination or independent custody. The synthetic control JSON is NOT market evidence. No trade or strategy claim.
