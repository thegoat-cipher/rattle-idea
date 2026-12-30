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
Write-Host 'Expected output: RattleStack: 41 modules, 1915 declarations admitted (H1Link 39, H1StepSound 6, L2SimBridge 8), 0 rejected, 0 holes, 229 dependency modules elaborated, 0 warnings; exit 0.'
Write-Host 'Peak process/job 18431.2 MB at the 18.0 GB Job Object cap (16 GiB OOMs at this size; unused imports trimmed at 2f972ab, no headroom recovered; 2026-12-30 sw-lemmas adds L2SimBridge 8 callFitsState_calls/callFitsState_calls_of_le and H1Link 37 AllowSoundSt_credit; sw-lemmas2 adds H1Link 38 AllowSoundSt_used_credit and H1StepSound 4 stepMatch_AllowSoundSt_credit/stepBMatch_AllowSoundSt_credit; sw-lemmas3 adds H1Link 39 AllowSoundSt_calls_credit and H1StepSound 6 stepMatch_used_le/stepBMatch_used_le).'
Write-Host 'Cert-checker prototype: 838/838 tests OK, no skips (reference model; includes tests/test_constprop_round7.py, tests/test_round7_elf_shapes.py, tests/test_hardening_round7.py, tests/test_tooling.py, tests/test_redteam_constprop.py, tests/test_redteam_elf_shapes.py, tests/test_constprop_round8.py, tests/test_round8_decoder.py, tests/test_fuzz_round8.py, tests/test_e7_backend_forms.py, tests/test_redteam_round8.py, tests/test_elf_exec_static.py, tests/test_round9_decoder.py, tests/test_redteam_round9.py, tests/test_round10_decoder.py, tests/test_redteam_round10.py, tests/test_redteam_round10b.py, tests/test_redteam_round10c.py, tests/test_redteam_round10d.py; round 10: rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 66 0F 60-6D/74-76 read-only decode + 66 0F 71-73 imm8 shift groups; red-team round 10: 9 soundness bug classes fixed (RT10-1..RT10-9), +22 tests; red-team round 10b: 4 soundness bug classes fixed (xchg r64 provenance swap; transformed slot loads/stores not raw pointer spills via raw_mov; P3 probe drop on lea rsp,[rbp+disp]; rbp spill/push-pop/XMM/cmov laundering taint), +15 tests (one stale unsound expectation updated in tests/test_rbp_fallback_ops.py); red-team round 10c: 4 soundness bug classes fixed (xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation), +18 tests; red-team round 10d: 8 finding groups fixed (atomic ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR<->XMM/float-convert laundering; matched mov rsp,reg restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance), +32 tests (3 stale expectations updated in tests/test_pointer_arith.py, tests/test_lea_access_and_crossbase.py, tests/test_leave_ripmem.py); E7-SUITE expects Ran 838 tests, OK (exit 0), n == 838, tests_sha256=309f881f86bc).'
Write-Host 'Artifact checksums: 282 entries in checksums.sha256 now (including research/docs-806-2026-12-30.md, research/sw-lemmas3-2026-12-30.md and research/redteam-round10d-2026-12-30.md); 283 after research/docs-838-2026-12-30.md; verify.py expects 41 modules / 1915 declarations / 0 warnings / peak 18431.2 MB / 18.0 GB cap / 838 cert tests.'
Write-Host 'Memory: 18 GiB Job Object cap via check-stack.ps1 (default -CapGb 18) + antt --memory-limit 8GiB; never above the 18 GiB cap.'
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
