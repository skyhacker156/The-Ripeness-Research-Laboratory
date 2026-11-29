# E10 rapid transience laboratory

Offline only, Python standard library. Copy all seven files into the existing Ripeness lab; no EAR changes. The original E06-002_Evidence.zip is private; do not commit it. The source archive used here predates result.json; its sealed plan already specifies abstention. E06's final result was subsequently supplied in the conversation and is not recreated here.

Run from the lab in PowerShell:

```powershell
py -3.12 -B -m unittest -v test_rapid_transience
py -3.12 -B rapid_transience.py --evidence "$HOME\Desktop\E06-002_Evidence.zip" --out "$HOME\Desktop\E10_Replay.json"
```

Adjust only the evidence path if necessary. Output must not already exist. No live requests or keys. The archive replay regression auto-skips if the exact original archive isn't in the lab's parent directory. All other tests are self-contained. The JSON summary records the exact source ZIP SHA-256. No timestamps from a new run are inserted in the summary, allowing deterministic replay of the same ZIP bytes. Use the original ZIP, not a recompressed copy with result.json, for byte-identical summary comparison. The script checks internal linkage and arithmetic but does not independently validate all upstream market data or E06 implementation.

Publication: `git add rapid_transience.py test_rapid_transience.py E10_*`; inspect staged names; commit and push only these seven files. Windows execution remains unverified. No new acquisition or policy adoption.
