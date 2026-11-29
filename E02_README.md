# Rapid laboratory E02

Add the package files to the existing Ripeness Laboratory root (alongside ripeness.py, baseline e3e04da; E01 compatible). Python standard library only. No network or credentials. No raw market archives distributed. E02_DISCOVERY_SUMMARY.json includes aggregate findings and four illustrative instruments. Complete per-record results generated locally, outside the repository.

PowerShell:

```powershell
cd "$HOME\sentinel_ripeness_lab"
py -3.12 -B -m unittest -v test_rapid_bottleneck
$obs = "$HOME\sentinel_preflight\observe_2026-11-29T053544Z_481725"
$forward = "$HOME\sentinel_forward_I7"
$out = "$HOME\sentinel_ripeness_results"
New-Item -ItemType Directory -Force $out | Out-Null
py -3.12 -B rapid_bottleneck.py --scans "$obs" --outcomes "$forward" --out "$out\E02_replay_001.json"
```

Use the exact original evidence folders or ZIPs. The output must not exist (no overwrite). Two archive-dependent tests skip if the two original ZIPs are absent from the parent of the lab. The recorded tests ran with those ZIPs and the original ripeness.py available. Windows has not been tested here. Review staged files before pushing; keep full generated evidence outside the public repo. See E02_PROTOCOL.md for boundaries.
