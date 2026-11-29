# E05 rapid development laboratory

Install these seven additive files into the existing Ripeness Laboratory. Requires the previously published `ripeness.py`, `rapid_rank.py`, `rapid_bottleneck.py`, and `rapid_redundancy.py` (unchanged), Python 3.12+ standard library. Tested in Python 3.13.5; Windows/3.12 not independently run here.

```powershell
py -3.12 -B -m unittest -v test_rapid_development
$obs = "$HOME\sentinel_preflight\observe_2026-11-29T053544Z_481725"
$forward = "$HOME\sentinel_forward_I7"
$out = "$HOME\sentinel_ripeness_results"
New-Item -ItemType Directory -Force $out | Out-Null
py -3.12 -B rapid_development.py --scans "$obs" --outcomes "$forward" --out "$out\E05_replay_001.json"
```

Output path must not exist. The archive-dependent test skips if the original ZIPs are not beside the lab directory; seven synthetic tests still run. Source data remains private; the included JSON contains computed diagnostics and hypothetical returns. No network, credentials or order capability. See E05_PROTOCOL.md. All results are known-data discovery only.
