# E12 — offline regime diagnostic

Extract the seven package files into the existing Ripeness lab. Python 3.12+ standard library only. No network or credentials. Run `py -3.12 -B -m unittest -v test_rapid_regime`. Expect 13 passing tests if the original E11 and E06 ZIPs are together in the parent directory, lab directory or Desktop; otherwise 12 passing, one skip. Reproduce using PowerShell:

```powershell
cd "$HOME\sentinel_ripeness_lab"
py -3.12 -B rapid_regime.py --e11 "$HOME\Desktop\E11-001_Evidence.zip" --e06 "$HOME\Desktop\E06-002_Evidence.zip" --out "$HOME\Desktop\E12-001_Result.json"
```

Use the original E06-002 archive, not the later final evidence ZIP. The controller refuses changed archive bytes and existing output paths. Compare the output record seal to the packaged E12_DISCOVERY_SUMMARY.json. Evidence ZIPs remain private. Publish only the seven research artifacts (`git add rapid_regime.py test_rapid_regime.py E12_*`). See protocol for scope and limitations. Runtime normally seconds, no new observation window. All results are retrospective and derived from the same episode, not predictive validation.
