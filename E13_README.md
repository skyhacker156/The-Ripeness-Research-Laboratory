# E13 operator guide

Python standard library only. Requires the already published/installed E12 `rapid_regime.py` with the exact SHA-256 embedded in `rapid_feasibility.py`. Extract E13 into the same research lab. No network. Run `py -3.12 -B -m unittest -v test_rapid_feasibility`. Archive replay test skips if source archives are not in the parent directory of the lab. Source archives are original E11-001_Evidence.zip and E06-002_Evidence.zip, not the later final ZIP.

Run from lab directory:

```powershell
py -3.12 -B rapid_feasibility.py --e11 "$HOME\Desktop\E11-001_Evidence.zip" --e06 "$HOME\Desktop\E06-002_Evidence.zip" --out "$HOME\Desktop\E13_Replay.json"
```

Output must be a new path. Compare record_sha256 with E13_DISCOVERY_SUMMARY.json. No wall-clock inputs. Original source data remain private; computed research summaries are derived from them. Review before publishing. No changes to EAR or E06. Package tests executed in Linux; Windows not yet tested.
