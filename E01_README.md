# Rapid laboratory E01 installation

Add these files to the existing Ripeness Research Laboratory root. Requires original v0.1 `ripeness.py` (unchanged), Python standard library, and an existing verified observation directory or ZIP. No network or credential access. Run from the lab directory:

```powershell
py -3.12 -B -m unittest -v test_rapid_rank
$obs = "$HOME\sentinel_preflight\observe_2026-11-29T053544Z_481725"
$out = "$HOME\sentinel_ripeness_results"
New-Item -ItemType Directory -Force $out | Out-Null
py -3.12 -B rapid_rank.py --scans "$obs" --out "$out\E01_replay_001.json"
```

Output refuses overwrite. Use a fresh name for each replay. Discovery test skips if original runfiles.zip is absent from parent directory. Full output contains derived per-symbol metrics: do not commit it automatically. E01_DISCOVERY_SUMMARY.json contains the limited descriptive discovery summary. No trade, no change to existing EAR or P01. Eight tests passed locally with the original archive and Python standard library. Windows execution is not yet verified.
