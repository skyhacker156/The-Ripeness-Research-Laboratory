# E03 quick run

Add these files to the existing Ripeness Laboratory root containing `ripeness.py` (RP-001) and `rapid_rank.py` (E01). Python 3.12 standard library only. No network, credentials or orders. Computation takes seconds with the original discovery archive.

```powershell
cd "$HOME\sentinel_ripeness_lab"
py -3.12 -B -m unittest -v test_rapid_redundancy
$obs = "$HOME\sentinel_preflight\observe_2026-11-29T053544Z_481725"
$out = "$HOME\sentinel_ripeness_results"
New-Item -ItemType Directory -Force $out | Out-Null
py -3.12 -B rapid_redundancy.py --scans "$obs" --out "$out\E03_replay_001.json"
```

The output must be a new file. Archive-dependent test skips if `runfiles.zip` is absent beside the laboratory folder. Published JSON is a discovery result generated from the original archive; do not publish raw market/account data. SHA256 manifest covers the six E03 files other than the manifest itself. No change to earlier experiments or EAR. Windows run remains to be verified. See protocol for method and limitations.
