# Ripeness lab | SL-RP-001 v0.1

Unzip outside Sentinel_EAR (e.g. `$HOME\sentinel_ripeness_lab`). Python 3.12 standard library only; run with `py -3.12 -B` on Windows. No network or trading calls.

Read PROTOCOL.md. Before collecting fresh data, choose and record session schedule and adopt the exact candidate hashes. Run `py -3.12 -B -m unittest -v test_ripeness` (the two archive tests skip unless your original archives are in the parent folder). The included discovery replay files were generated using the original uploaded archives. No market archives are redistributed.

Immediately after a fresh unchanged read-only observation finishes, set `$obs` to its exact folder and from this lab folder run:

```powershell
py -3.12 -B ripeness.py plan --scans "$obs" --out plan_001.json
```

Preserve/send the plan hash and JSON for independent receipt before its deadline. If it refuses or abstains, record the session; do not replace the attempt. Later, after final decision deadline plus 30 minutes, use existing EAR `preflight outcomes --scan-report "$obs\observation_11_scan_report.json" --live-read-only --out <separate folder>` from the approved EAR harness; separate authorization required. Use exact resulting output directory as `$forward`:

```powershell
py -3.12 -B ripeness.py score --plan plan_001.json --outcomes "$forward" --out result_001.json
```

Never overwrite plans/results. Keep failed attempts and all evidence. Replay already seen data only with `--discovery`. The tool is a preliminary research utility, tested on the uploaded report schema and a few unit falsifiers, not a hardened auditor. It does not enforce the 30-attempt schedule, verify source authenticity, or provide independent timestamping. No future evaluation has occurred.
