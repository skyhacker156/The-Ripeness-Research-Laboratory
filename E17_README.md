# E17 operating guide
Python 3.12, standard library. Requires the original `rapid_cross_venue.py` and `E16_PROTOCOL.md` beside this controller, unchanged. Source hash verified by E16 scoring. No external API calls or credentials.

From the Ripeness lab directory:

```powershell
$env:E17_SOURCE = "$HOME\Desktop\E16-001_Evidence.zip"
py -3.12 -B -m unittest -v test_rapid_capacity
py -3.12 -B rapid_capacity.py --evidence "$env:E17_SOURCE" --out "$HOME\Desktop\E17-001_Result.json"
```

Output must not already exist. Reproduction seal expected: `2f59d78110076b99b44a636e12b8b573d1dfcf3679fdcc75ee80ae88da8ea619`. Exact floating point serialization may be platform dependent; investigate any mismatch rather than overwrite. Tests skip the archive-dependent check if the original ZIP is absent. `E17_DISCOVERY_RESULT.json` includes all 308 rows and aggregate results, computed from the submitted E16 ZIP. E17 is retrospective; no external preregistration claim. No actual fills, no execution or exposure change.
