# E07 operating guide — offline, Windows PowerShell

E07 is additive to the Ripeness Laboratory; no changes to E06, EAR, acquisition or execution. It requires the existing `ripeness.py` and `rapid_bottleneck.py` from the published lab. Discovery JSON is retrospective; no new market trial. Dependencies and input digests appear in the JSON.

```powershell
cd "$HOME\sentinel_ripeness_lab"
Expand-Archive -Path "$HOME\Downloads\SL-RP-002-E07_Rapid_Capture_Lab.zip" -DestinationPath "$HOME\sentinel_ripeness_lab"
py -3.12 -B -m unittest -v test_rapid_capture
if ($LASTEXITCODE -ne 0) { throw 'STOP: test failure' }
```

Expected 12 passes with original archives (`runfiles.zip`, `sentinel_forward_I7.zip`) in the lab's parent directory; otherwise 11 passes + 1 skip. The archive test verifies exact output including dependency and protocol bytes. If it fails, investigate hashes/line endings, do not silently regenerate the committed discovery result.

Replay from existing evidence directories:

```powershell
$obs = "$HOME\sentinel_preflight\observe_2026-11-29T053544Z_481725"
$forward = "$HOME\sentinel_forward_I7"
$out = "$HOME\sentinel_ripeness_results"
New-Item -ItemType Directory -Force -Path $out | Out-Null
py -3.12 -B rapid_capture.py --scans "$obs" --outcomes "$forward" --out "$out\E07_replay_001.json"
```

Paths may alternatively be the original ZIP archives. Output refuses overwrite. Replay goes outside the repository; do not commit raw market/account data. All seven E07 artifacts are included:

```powershell
git add rapid_capture.py test_rapid_capture.py E07_*
git diff --cached --stat
git commit -m "SL-RP-002-E07: Economic capture and fixed-exit delay sensitivity"
git push origin main
```

Model assumptions and limitations in E07_PROTOCOL.md. No actual fills, no true half-life estimate, no strategy selection or order authority. Future path experiment requires unseen data and a separately adopted protocol.
