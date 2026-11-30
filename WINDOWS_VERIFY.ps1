param([Parameter(Mandatory=$true)][string]$RepoPath)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $RepoPath
if (git status --porcelain) { throw 'STOP: clone not clean' }
$expected='a5e94b06f6d222e65c1909545c44f239f96a578690b79ecb9645b2d31da04a63'
if ((Get-FileHash -Algorithm SHA256 ripeness.py).Hash.ToLower() -ne $expected) { throw 'Pinned hash mismatch' }
$count=0
Get-ChildItem -File -Filter '*SHA256SUMS.txt' | ForEach-Object {
  $manifest=$_
  Get-Content -LiteralPath $manifest.FullName | ForEach-Object {
    if ($_ -notmatch '^([a-fA-F0-9]{64})\s+\*?(.+)$') { throw "Malformed manifest $manifest" }
    $h=$Matches[1].ToLower(); $p=Join-Path $manifest.DirectoryName $Matches[2]
    if ((Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower() -ne $h) { throw "Mismatch: $p" }
    $count++
  }
}
if ($count -eq 0) { throw 'No manifest entries' }
Write-Output "Verified $count manifest entries and pinned ripeness.py; commit $(git rev-parse HEAD)"
