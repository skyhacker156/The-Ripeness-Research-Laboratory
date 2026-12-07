# HFX-001: founder run instructions (Windows PowerShell 5.1)

Authority: FD-HFX-001 at `546ebf21f0ea510e01b7d8fda193b2fdb6e4241c`. Code: `b10c93802ccbacf042c9cd36a8f5bb7f52c00c00`.
**One run.** Activation NONE, Track A HOLD. These blocks have not been executed on Windows.

| Item | Location |
|---|---|
| Archive (read only) | `$HOME\CSL001-Alpaca-Evidence\run-01-attempt-06`, from the Agora Attempt 06 record |
| Backup (not touched) | `$HOME\CSL001-Evidence-Backup\run-01-attempt-06` |
| Code | `$HOME\HFX001-Code` (created by Block 1) |
| Result | `$HOME\HFX001_RESULT.json` (fixed) |

## Block 1: prepare and check

Downloads the code and checks it. Does not read prices or use the run. Paste it all, then press Enter.

```powershell
& {
  $ErrorActionPreference = 'Stop'
  $Code = "$HOME\HFX001-Code"; $Out = "$HOME\HFX001_RESULT.json"
  $Arc = "$HOME\CSL001-Alpaca-Evidence\run-01-attempt-06"
  if (Test-Path -LiteralPath $Out)  { throw 'STOP: the result file already exists.' }
  if (Test-Path -LiteralPath $Code) { throw 'STOP: the HFX001-Code folder already exists.' }
  if (-not (Test-Path -LiteralPath "$Arc\seal.json")) { throw 'STOP: Attempt 06 archive not found.' }
  python --version
  if ($LASTEXITCODE -ne 0) { throw 'STOP: Python not found.' }
  git clone -q -c core.autocrlf=false -b claude/hfx001-protocol https://github.com/skyhacker156/The-Ripeness-Research-Laboratory.git $Code
  if ($LASTEXITCODE -ne 0) { throw 'STOP: download failed.' }
  git -C $Code checkout -q --detach b10c93802ccbacf042c9cd36a8f5bb7f52c00c00
  if ($LASTEXITCODE -ne 0) { throw 'STOP: pinned commit not found.' }
  $Pins = @(
    @("$Code\HFX001_PROTOCOL.md", '115570ed0d9ec555ef13bf43c318576f066969b3b9c7ff465c7b42e2cc3690f9'),
    @("$Code\hfx001\hfx001.py",   'e26678b0a2f14386e3eed0f00b9d84646e7bf70a0f8ea9aa96f393b1e66ad0b8'),
    @("$Arc\seal.json",           'bbe6a85c958df8f52377f53c0370104d643671f50a97ab1cf04d8551837b74e5'))
  foreach ($p in $Pins) {
    if ((Get-FileHash -LiteralPath $p[0] -Algorithm SHA256).Hash -ne $p[1]) { throw "STOP: hash mismatch: $($p[0])" }
  }
  Write-Host 'READY: code, protocol and archive seal match. The run is NOT used.' -ForegroundColor Green
}
```

Continue only if it prints **READY**.

## Block 2: the one run

The script checks every archive file first. It may be silent for several minutes; do not close the window or press Ctrl+C.

```powershell
& {
  $Code = "$HOME\HFX001-Code"; $Out = "$HOME\HFX001_RESULT.json"
  if (Test-Path -LiteralPath $Out) { throw 'STOP: the result file already exists. Do not delete it.' }
  python -I -B "$Code\hfx001\hfx001.py" --archive "$HOME\CSL001-Alpaca-Evidence\run-01-attempt-06" --output $Out --protocol-sha256 115570ed0d9ec555ef13bf43c318576f066969b3b9c7ff465c7b42e2cc3690f9 --script-sha256 e26678b0a2f14386e3eed0f00b9d84646e7bf70a0f8ea9aa96f393b1e66ad0b8
  Write-Host "EXIT CODE: $LASTEXITCODE"
  if (Test-Path -LiteralPath $Out) { Write-Host "RESULT SHA-256: $((Get-FileHash -LiteralPath $Out -Algorithm SHA256).Hash.ToLower())" }
  else { Write-Host 'NO RESULT FILE: the run is NOT used.' }
}
```

| Exit | Meaning | Do |
|---|---|---|
| 0 | Complete | Paste everything back |
| 2 | Refused before the run | Paste everything back; do not retry |
| 3 | Run used, no valid result | Paste everything back; do not retry |
| Other, or interrupted | Unknown | Keep all files; do not retry |

Never delete, rename or move the result file. Do not edit the archive.

## Exposure record

**Effective as soon as any result number is displayed or saved.** Until then, no exposure from HFX-001 has occurred.

- **Exposed:** BTC/USD mean absolute moves at 1h, 4h and 24h, over all windows and the largest tenth, for 2026-09-01 to 2026-11-30.
- **Not exposed:** direction, dates, individual windows, signals, P&L, quote-level data.
- **Binding on CSL-001:** this window is volatility-exposed for its design, including the range filter and choice of *k*. Its parameters must not be tuned from this result. Data collected after CSL-001's freeze stays held out.
- **Admission:** Attempt 06 is used for HFX-001 only, without canonical acceptance.
- **Adoption:** the result stays unadopted until independent recomputation, under a separately scoped procedure.
