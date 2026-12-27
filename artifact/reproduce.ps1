# RQ1 artifact skeleton reproduction (non-AnTT checks only; NEVER invokes antt).
# Usage:
#   powershell -NoProfile -File D:\rq1-work\work-artifact\artifact\reproduce.ps1
# Optional overrides:
#   -Repo <path> -Tree <path> -Python <exe> -Artifact <dir> -Anntt <exe>
param(
    [string]$Repo = 'C:\Users\Avi\Documents\Default Project',
    [string]$Tree = 'D:\rq1-work\rattle-src\rattle',
    [string]$Python = 'python',
    [string]$Artifact = $PSScriptRoot,
    [string]$Anntt = 'D:\rq1-work\target\debug\antt.exe'
)
$ErrorActionPreference = 'Stop'

Write-Host '=== RQ1 artifact skeleton verification (verify.py; does not run antt) ==='
& $Python (Join-Path $PSScriptRoot 'verify.py') --repo $Repo --tree $Tree --artifact $Artifact --antt $Anntt
$code = $LASTEXITCODE
if ($code -ne 0) {
    Write-Host "verify.py FAILED with exit code $code"
    exit $code
}

Write-Host ''
Write-Host '=== Manual AnTT toy-library check (NOT executed by this script) ==='
Write-Host 'Expected output: RattleStack: 41 modules, 1887 declarations admitted, 0 rejected, 0 holes, 0 warnings; exit 0.'
Write-Host 'Peak process/job 18431.8 MB at the 18.0 GB Job Object cap (16 GiB OOMs at this size; unused imports trimmed, no headroom recovered).'
Write-Host 'Cert-checker prototype: 424/424 tests OK (reference model; includes tests/test_widen_and_forms.py, tests/test_forms_round2.py, tests/test_hardening_round3.py, tests/test_index_constfold.py and tests/test_index_constprop.py).'
Write-Host 'Memory: 18 GiB Job Object cap via check-stack.ps1 (default -CapGb 18) + antt --memory-limit 8GiB; NEVER 32GiB.'
Write-Host ''
Write-Host 'Recommended wrapper (global mutex + 18 GiB Job Object cap):'
Write-Host '  powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\rattle-src\rattle'
Write-Host ''
Write-Host 'Raw command (same 8GiB flags; prefer the wrapper):'
Write-Host '  Set-Location D:\rq1-work\rattle-src\rattle'
Write-Host '  D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src'
Write-Host ''
Write-Host 'Artifacts regenerated in:'
Write-Host "  $(Join-Path $Artifact 'manifest.json')"
Write-Host "  $(Join-Path $Artifact 'checksums.sha256')"
Write-Host "  $(Join-Path $Artifact 'verify-output.txt')"
exit 0
