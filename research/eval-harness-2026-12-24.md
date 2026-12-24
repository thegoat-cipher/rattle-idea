# Evaluation harness skeleton (E1'–E12', dry-run M1) — report (2026-12-24)

Status: harness delivered in `D:\rq1-work\work-eval\eval\` and executed (dry-run, M1).
`D:\rq1-work\rattle-src\rattle` and the main repo were **not edited** except writing this one
report; `cipher-portfolio/` untouched; nothing committed or pushed; **no `antt` run** by this
harness (the 753-declaration / 15-module check output is parsed from a captured log copied
from `D:\rq1-work\work-thm1wire`). All rows are labelled **dry-run**; they are harness-shape
checks, **not paper evaluation results**. M1 is not green: arbitrary-`K` `HasRes`, concrete
`Program`/`InToy`, `L2Sim` inhabitation, `FairMIR`↔`IsFair`, replay hypotheses, the `Allow`
model instance and `Keep_BE` link remain open; `has_res` is proved for `K_toy` only.

Command run (from `D:\rq1-work\work-eval`):

```powershell
python eval/run_eval.py --root . > out\run_eval.log 2>&1
# exit 0; then:
python eval/make_manifest.py --verify out/manifest.json
# manifest OK: 125 rows (69 pass, 0 fail, 56 blocked); residual_channels=8; stack_overflow=OPEN_PENDING_HAS_RES
```

Two consecutive full runs produced byte-identical `out/results.json` and
`out/manifest.json` (no timings or timestamps are recorded).

## 1. Files created (all under `D:\rq1-work\work-eval`)

| Path | Bytes | SHA-256 (prefix) | Role |
|---|---:|---|---|
| `eval/run_eval.py` | 47220 | `4e65e61daeea1d101d80e888349a2351469e5c6d6c31c6ba514b776784b8d37a…` | runner: budget/cert/toy rows + blocked rows + manifest determinism check |
| `eval/make_manifest.py` | 28285 | `cefb4e0483a74e951183dc06c9ea9b66e326b3fd0bc320fe5cad9d2b3847e529…` | manifest generator (JSON/YAML) + `--verify` schema checker |
| `eval/README.md` | 16129 | `7e3ffd6a071c28ab0e0894151186fdb1cc784f38648bf2d458fc138c698c6f80…` | run commands, pass/fail/blocked interpretation, schema, integration, gaps |
| `eval/preregistration.tsv` | 4676 | `d02206a4b344dd55c2dcb5c4b0f0d4d2ff494f2b3c31344363a9f0ce4bc9af3d…` | static A1–A32 expected verdict tokens + test methods |
| `eval/preregistration_positive.tsv` | 1993 | `526cbff6268474df04343556af83166f4d372dee38e811a3dd581197b4f982c1…` | static P1–P16 expected tokens + test methods |
| `eval/artifacts/toy_check_753.txt` | 2162 | `395ea986cbc24194084d78ee7bddde1dd3062477678b64230fb40a1de6f7fc40…` | captured `work-thm1wire` AnTT check output (753 decls / 15 modules); not re-run |
| `eval/artifacts/toy_library/*.antt` | 15 files | tree `08350dd43c879a3f…` | copy of `work-thm1wire/logic/stack/src` toy library (for hashing) |
| `out/results.json` | 107335 | `84727fa412971f3fc8fbf6e6e60be374d4fa4b62694fb160185e6579d0a47c53…` | 125 row records |
| `out/run_eval.log` | 31431 | `a47f3e7151a6ad19669e2a2948cd4869703aeb885c621f5039f40c24f699ab5a…` | exact run stdout/stderr (135 lines) |
| `out/manifest.json` | 122339 | `5074a023649d2953cfe58e8c6e2ac6c96c740fe553f473990f0c9fb6069f9af8…` | canonical run manifest, schema-verified |
| `out/manifest.yaml` | 113061 | `1d4f23adfb29f3f65af0dc4a7f3c077c6c09e5f22606f63785bcd2958d7b7515…` | same data, stdlib YAML emission |
| `prototype/budget/**`, `prototype/cert-checker/**` | copied | package tree `f027bfd46e18…` / `489eadf26920…` | unmodified copies of main-repo prototypes (self-contained run) |

`out/_stats.py` and `out/_build_report.py` are scratch helpers used to prepare this report
(not part of the harness; safe to delete). `out/manifest.json` / `out/manifest.yaml` are
samples of the generated run manifest.

## 2. What rows run vs blocked — 125 rows: 69 pass, 0 fail, 56 blocked

### 2.1 Per-experiment counts

| Experiment | pass | fail | blocked |
|---|---:|---:|---:|
| E1' | 0 | 0 | 32 |
| E2' | 0 | 0 | 3 |
| E3' | 0 | 0 | 2 |
| E4' | 17 | 0 | 1 |
| E5' | 0 | 0 | 1 |
| E6' | 1 | 0 | 1 |
| E7' | 0 | 0 | 1 |
| E7'/E11' | 49 | 0 | 0 |
| E8' | 0 | 0 | 1 |
| E9' | 0 | 0 | 1 |
| E10' | 0 | 0 | 1 |
| E11' | 1 | 0 | 11 |
| E12' | 1 | 0 | 1 |
| **Total** | **69** | **0** | **56** |

### 2.2 Executed rows (all dry-run, all pass)

- **Proof artifact / toy declaration rows (3):** `E4-TOY-CHECK-753`,
  `E4-TOY-PER-MODULE`, `E6-TOY-DECL` — parse `eval/artifacts/toy_check_753.txt`:
  `RattleStack`: 15 modules, 753 declarations admitted, 0 not, 0 rejected, 0 holes;
  per-module `Allow 6, Check 111, HasRes 89, L2Sim 54, L3 50, Lib 0, Replay 79,
  ResJudge 4, StackMachine 72, Term 70, Theorem1 16, Theorem1Closed 14, Theorem1L3 7,
  Toy 124, Witness 57` (sum 753). `E6-TOY-DECL` is explicitly labelled dry-run shape
  only, **not an E6' result**.
- **Budget/toy rows (17 executed pass rows under E4'):** `E4-PHI-HASH` (toy canonical table and
  `phi_hash 936c608c…3d2e`); P0 96/95/64; P1 112/111; P2 per-x 192/191 at x=3;
  P2 universal 8256/8255 over x=0..255; P3 104/103; `E4-GRAMMAR-CANON`;
  `E4-GUARD-REJECT` (`E_UNGUARDED_SUB`, exit 2); `E4-BUDGET-SUITE` (27 tests OK).
  Each check row records expected/actual `PASS|FAIL (exit 0|1)`.
- **Certificate checker prototype rows (49 + summary):** `E7-SUITE` (79 tests OK);
  `E7-A1`…`E7-A32` (32-case attack table; every `check()` verdict captured in-process
  and matched token-by-token against `eval/preregistration.tsv`; all match, e.g. A1
  `hash_mismatch; interval_inconsistent`, A12 accept/accept (ICF), A17
  accept/`target_closure`/accept, A23 `window_exceeded`, A26 `probe_predecessor`,
  A30 `noncanonical`×3/`malformed`×4, A32 `hash_mismatch`/`decode_overrun`/accept);
  `E7-P1`…`E7-P16` (positive/policy fixtures; 16/16 match; P16 is a wrong-order
  rejection fixture). `E11-CHECKER-DESIGN-32` is the derived summary: 32/32 attack rows
  and 16/16 positive/policy rows pass on synthetic ET_DYN fixtures; 0 false accepts;
  0 crash/timeout (no timeout needed; suite runs in <1 s).
- **Manifest row:** `E12-MANIFEST-DRYRUN` — `make_manifest.py` generated the manifest
  twice into temp files, bytes identical, JSON parses, section-11 wrapper keys present,
  `residual_channels` 8/8, `stack_overflow=OPEN_PENDING_HAS_RES`.

### 2.3 Blocked rows (56) — explicit reason, `artifact_hash: null`

All blocked rows have `status: "blocked"`, `actual` starting with `blocked:`, and a
`reason`. They are not passes/fails and must not appear in a paper table.

- `E1-COVERAGE` + `E1-M1`…`E1-M23` (23 microbenchmarks) + `E1-R1`…`E1-R8` (8 real
  programs) — no compiled Rattle binary (only `antt.exe` under `D:\rq1-work\target`),
  no real x86-64 ELF from the Rattle backend, no analyzer/verifier CLI
  (`build/interface/contracts/theorem/verdict/logic`), no codegen configs, no frozen
  symbol universe/corpus builds; toy 6-function library is not valid for E1'.
- `E2-TEETH`, `E2-LEGIT`, `E2-RESIDUALS` — no `pre_res` verifier, `W-*` corpus or
  compiled executables; no MIR abort traces.
- `E3-FUZZ`, `E3-MUTANTS` — no real ELF images, no QEMU/Unicorn HWM observer, no
  20-operator/800-mutant script over 40 images (synthetic fixtures are not that corpus).
- `E4-TIMING`, `E5-FAILURE-UX`, `E6-CONFIGS`, `E8-PRECISION`, `E9-DISPATCH`,
  `E10-INTERFACE` — no compiled binaries, codegen configs, diagnostics pipeline,
  HWM oracle, branch tracing, contract pipeline or writers.
- `E7-REAL-ELF` — prototype ran synthetic ET_DYN fixtures only; no real backend ELF or
  real `stack-check` binary.
- `E11-TABLETOP` — manual non-execution mapping not produced by the harness; runtime
  unbuilt/unproved.
- `E11-H-1`…`E11-H-10` — runtime unbuilt; handshake preamble unbuilt/unproved (source
  edits in `D:\rq1-work\runtime-handshake` unbuilt); no compiled binary to attack;
  `Handshake_code`/`Handshake_ok` open.
- `E12-ARTIFACT` — full ≥172-image corpus, container digest, two clean builds / second
  machine, `make repro < 2 h` and real build-output `STACK-BOUNDED.json` absent.

## 3. Exact run output

`out/run_eval.log` (135 lines; produced with
`cmd /c "python eval/run_eval.py --root . > out\run_eval.log 2>&1"`, exit 0; the `cmd`
redirect keeps the log UTF-8, unlike Windows PowerShell 5.1 `>` which writes UTF-16):

```text
manifest OK: 125 rows (69 pass, 0 fail, 56 blocked); residual_channels=8; stack_overflow=OPEN_PENDING_HAS_RES
RQ1 eval harness dry-run (M1) -- NOT paper evaluation results
root=.
python=3.13.14 platform=Windows-11-10.0.26200-SP0

[blocked] E1-COVERAGE | expected=100% frozen universe has status; B_min for every accepted program; no silent drops; total/never_panics separate; auto/hand split reported | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; toy 6-function library is not valid for E1' (evaluation-plan 0/14) | sha=null
[blocked] E1-M1 | expected=phi~32-64B; B_min(n)~n*phi+64; rel err <=5% vs HWM_res; monotone in n; reject at B_min-1 | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M2 | expected=B_min~d*phi; scales with d; no constant accept; reject at B_min-1 | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M3 | expected=cycle reported; B_min linear; no free restore | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M4 | expected=B_min=sum phi at Dev; smaller if -O3 --whole-program inlines; cert valid all configs; TableAgree rechecked | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M5 | expected=phi within 64B of N+overhead; probe obligation iff N>=4096; reject without probe at N>=4096; reject at B<phi | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M6 | expected=reject with class if unsupported (never silent accept); else HWM_res within 5% | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M7 | expected=card(T)=k; no missing target; B_min within 2x of all-targets max; closure holds every execution | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M8 | expected=card(T)=2; both targets present; B_min uses max not average | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M9 | expected=card(T)=2; both instantiations in T; no monomorphization escape | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M10 | expected=reject if unsupported; else phi>=observed, no crash, no per-call TLS frame charged | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M11 | expected=accept with linear B_min or reject; no silent accept at constant B | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M12 | expected=handshake reserves E_sig or subscription rejected; SA_ONSTACK rejected | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M13 | expected=if jmp, no frame growth; cert matches HWM_res; do not assume a call frame | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M14 | expected=pre-main <=4088 covered by reserve; user-code clock_gettime needs 4096 pseudo-frame charge or routing; measured touched <=4088 | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M15 | expected=B_min stable +/-1 page; refusals recorded separately; BYTES_ABOVE_PATH not in below-entry E_rt | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M16 | expected=expected verdict per N/arm; no skipped-page accept; corrected L2.probe in-span + pre-check window | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M17 | expected=reject (unbounded rsp decrease) or bound by loop count; if accepted cert includes loop bound | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M18 | expected=no constant accept for unbounded n; reject with class dynamic | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M19 | expected=phi=size+8+alignment within 8B; no off-by-one at page boundary | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M20 | expected=reject or cover; never accept a pre-main frame outside E_rt | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M21 | expected=mmap page => -EINVAL; munmap => -EFAULT; else probe broken/no-op and fallback required | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M22 | expected=window <= reserve or test-first; else fail and add/bound window | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-M23 | expected=covered by E_rt/locals_size or syntactically excluded; never accept uncovered pre-main frame outside E_rt | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; microbenchmark source and 4-config images absent | sha=null
[blocked] E1-R1 | expected=cert valid at 4 configs; HWM_res<=B_min; runtime overhead <5%; B_min<8MiB | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; corpus images/inputs absent | sha=null
[blocked] E1-R2 | expected=same; no recursion; phi stable across -O3 | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; corpus images/inputs absent | sha=null
[blocked] E1-R3 | expected=cert valid; B_min linear in depth; cycle reported | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; corpus images/inputs absent | sha=null
[blocked] E1-R4 | expected=B_min(depth) within 10% of measured or rejection with cycle; no constant accept | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; corpus images/inputs absent | sha=null
[blocked] E1-R5 | expected=cert valid; card(T) for eval reported; HWM_res<=B_min | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; corpus images/inputs absent | sha=null
[blocked] E1-R6 | expected=cert valid; no false refusal; B_min<64KiB | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; corpus images/inputs absent | sha=null
[blocked] E1-R7 | expected=cert valid at B=16KiB; handshake refuses at B_min/2 | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; corpus images/inputs absent | sha=null
[blocked] E1-R8 | expected=cert valid; HWM_res<=B_min; no over-read | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; corpus images/inputs absent | sha=null
[blocked] E2-TEETH | expected=100% W-frame/W-rec rejected at B=8MiB on Dev and --baseline; B_min>8MiB is failure; -O3 rejected or optimized-away with image diff; FR-A=0; residuals separated | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; pre_res verifier, W-* corpus and compiled executables absent | sha=null
[blocked] E2-LEGIT | expected=legitimate corpus failures enumerated and explained; FR-A=0; FR-B reported separately | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; no real corpus build or analysis pipeline | sha=null
[blocked] E2-RESIDUALS | expected=residual ledger complete; residuals not counted as RQ1 successes or E2' failures | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; MIR Explanation/trace tooling absent | sha=null
[blocked] E3-FUZZ | expected=0 false accepts; 100% non-equivalent mutants killed; valid certs accepted; every run HWM_res<=B and observed_frame<=phi; no crash/timeout | actual=blocked: no real x86-64 ELF from the Rattle backend; no compiled Rattle binary; QEMU/Unicorn HWM observer not built; executable checker only on synthetic fixtures | sha=null
[blocked] E3-MUTANTS | expected=100% of non-equivalent mutants killed; equivalent mutants classified before scoring; malformed inputs terminate/reject <=60s | actual=blocked: no 40 baseline images; mutation/equivalence scripts not present in artifacts; synthetic fixtures are not the 40-image corpus | sha=null
[pass] E4-TOY-CHECK-753 | expected=RattleStack: 15 module(s), 753 declaration(s) admitted, 0 not, 0 rejected, 0 holes | actual=RattleStack: 15 module(s), 753 declaration(s) admitted, 0 not, 0 rejected, 0 holes | sha=08350dd43c87...
[pass] E4-TOY-PER-MODULE | expected=Allow=6, Check=111, HasRes=89, L2Sim=54, L3=50, Lib=0, Replay=79, ResJudge=4, StackMachine=72, Term=70, Theorem1=16, Theorem1Closed=14, Theorem1L3=7, Toy=124, Witness=57 (sum 753) | actual=sum=753; Allow=6, Check=111, HasRes=89, L2Sim=54, L3=50, Lib=0, Replay=79, ResJudge=4, StackMachine=72, Term=70, Theorem1=16, Theorem1Closed=14, Theorem1L3=7, Toy=124, Witness=57 | sha=08350dd43c87...
[pass] E4-PHI-HASH | expected=canonical: [[0,64],[1,32],[2,48],[3,32],[4,40],[5,24]]; phi_hash: 936c608ce1398783d6b44497ad2ce13883dbff272eda79d8bb73ec5fb9003d2e | actual=canonical: [[0,64],[1,32],[2,48],[3,32],[4,40],[5,24]]; phi_hash: 936c608ce1398783d6b44497ad2ce13883dbff272eda79d8bb73ec5fb9003d2e | sha=f027bfd46e18...
[pass] E4-P0-POS-96 | expected=PASS (exit 0) | actual=PASS (exit 0) | sha=f027bfd46e18...
[pass] E4-P0-NEG-95 | expected=FAIL (exit 1) | actual=FAIL (exit 1) | sha=f027bfd46e18...
[pass] E4-P0-NEG-64 | expected=FAIL (exit 1) | actual=FAIL (exit 1) | sha=f027bfd46e18...
[pass] E4-P1-POS-112 | expected=PASS (exit 0) | actual=PASS (exit 0) | sha=f027bfd46e18...
[pass] E4-P1-NEG-111 | expected=FAIL (exit 1) | actual=FAIL (exit 1) | sha=f027bfd46e18...
[pass] E4-P2-POS-192 | expected=PASS (exit 0) | actual=PASS (exit 0) | sha=f027bfd46e18...
[pass] E4-P2-NEG-191 | expected=FAIL (exit 1) | actual=FAIL (exit 1) | sha=f027bfd46e18...
[pass] E4-P2-UNIV-POS-8256 | expected=PASS (exit 0) | actual=PASS (exit 0) | sha=f027bfd46e18...
[pass] E4-P2-UNIV-NEG-8255 | expected=FAIL (exit 1) | actual=FAIL (exit 1) | sha=f027bfd46e18...
[pass] E4-P3-POS-104 | expected=PASS (exit 0) | actual=PASS (exit 0) | sha=f027bfd46e18...
[pass] E4-P3-NEG-103 | expected=FAIL (exit 1) | actual=FAIL (exit 1) | sha=f027bfd46e18...
[pass] E4-GRAMMAR-CANON | expected=2 + w(0) + x * w(3) | actual=2 + w(0) + x * w(3) | sha=f027bfd46e18...
[pass] E4-GUARD-REJECT | expected=exit 2 with E_UNGUARDED_SUB | actual=exit 2 with E_UNGUARDED_SUB | sha=f027bfd46e18...
[pass] E4-BUDGET-SUITE | expected=Ran 27 tests, OK (exit 0) | actual=Ran 27 tests, OK (exit 0) | sha=f027bfd46e18...
[blocked] E4-TIMING | expected=distributions + worst program; O_hs_ok<1us; O_hs_size<256B; .text diff proves no per-call instrumentation | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; runtime preamble unbuilt; verifier CLI steps and real images absent | sha=null
[blocked] E5-FAILURE-UX | expected=100% messages contain cycle + (measure or deficit) + B + next action; 100% nonzero exit; median time<=baseline; kappa>=0.6 | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; diagnostics pipeline and reader study absent | sha=null
[pass] E6-TOY-DECL | expected=753 declarations admitted / 15 modules; 0 rejected; 0 holes (dry-run only) | actual=753 admitted / 15 modules; 0 rejected; 0 holes | sha=08350dd43c87...
[blocked] E6-CONFIGS | expected=100% baseline-produced images valid cert; 100% symbolic proof hash equal after w substitution; Side failures = budget rejections; 100% cross-config replay rejected | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; no codegen configs, images, certificates or analyzer | sha=null
[pass] E7-SUITE | expected=Ran 79 tests, OK (exit 0) | actual=Ran 79 tests, OK (exit 0) | sha=489eadf26920...
[pass] E7-A1 | expected=reject:hash_mismatch; reject:interval_inconsistent; reject:hash_mismatch; reject:interval_inconsistent | actual=reject:hash_mismatch; reject:interval_inconsistent; reject:hash_mismatch; reject:interval_inconsistent | sha=489eadf26920...
[pass] E7-A2 | expected=reject:hash_mismatch; reject:target_unknown | actual=reject:hash_mismatch; reject:target_unknown | sha=489eadf26920...
[pass] E7-A3 | expected=reject:probe_missing; reject:probe_order; reject:probe_unexpected | actual=reject:probe_missing; reject:probe_order; reject:probe_unexpected | sha=489eadf26920...
[pass] E7-A4 | expected=reject:hash_mismatch; reject:missing_pc; reject:missing_pc | actual=reject:hash_mismatch; reject:missing_pc; reject:missing_pc | sha=489eadf26920...
[pass] E7-A5 | expected=reject:frame_bound; accept | actual=reject:frame_bound; accept | sha=489eadf26920...
[pass] E7-A6 | expected=reject:hash_mismatch | actual=reject:hash_mismatch | sha=489eadf26920...
[pass] E7-A7 | expected=reject:elf_bounds; reject:hash_mismatch; reject:elf_bounds; reject:hash_mismatch | actual=reject:elf_bounds; reject:hash_mismatch; reject:elf_bounds; reject:hash_mismatch | sha=489eadf26920...
[pass] E7-A8 | expected=reject:decode_mid | actual=reject:decode_mid | sha=489eadf26920...
[pass] E7-A9 | expected=reject:ifunc | actual=reject:ifunc | sha=489eadf26920...
[pass] E7-A10 | expected=reject:init_code | actual=reject:init_code | sha=489eadf26920...
[pass] E7-A11 | expected=reject:writable_text; reject:writable_text | actual=reject:writable_text; reject:writable_text | sha=489eadf26920...
[pass] E7-A12 | expected=accept; accept | actual=accept; accept | sha=489eadf26920...
[pass] E7-A13 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-A14 | expected=reject:resource_limit | actual=reject:resource_limit | sha=489eadf26920...
[pass] E7-A15 | expected=reject:interval_inconsistent; reject:interval_inconsistent | actual=reject:interval_inconsistent; reject:interval_inconsistent | sha=489eadf26920...
[pass] E7-A16 | expected=reject:indirect_empty; reject:indirect_empty | actual=reject:indirect_empty; reject:indirect_empty | sha=489eadf26920...
[pass] E7-A17 | expected=accept; reject:target_closure; accept | actual=accept; reject:target_closure; accept | sha=489eadf26920...
[pass] E7-A18 | expected=reject:frame_bound | actual=reject:frame_bound | sha=489eadf26920...
[pass] E7-A19 | expected=reject:hash_mismatch; reject:rsp_underflow | actual=reject:hash_mismatch; reject:rsp_underflow | sha=489eadf26920...
[pass] E7-A20 | expected=reject:ret_offset | actual=reject:ret_offset | sha=489eadf26920...
[pass] E7-A21 | expected=reject:align | actual=reject:align | sha=489eadf26920...
[pass] E7-A22 | expected=reject:red_zone_call | actual=reject:red_zone_call | sha=489eadf26920...
[pass] E7-A23 | expected=reject:window_exceeded | actual=reject:window_exceeded | sha=489eadf26920...
[pass] E7-A24 | expected=accept; reject:probe_missing | actual=accept; reject:probe_missing | sha=489eadf26920...
[pass] E7-A25 | expected=reject:probe_order; reject:probe_gap | actual=reject:probe_order; reject:probe_gap | sha=489eadf26920...
[pass] E7-A26 | expected=reject:probe_predecessor | actual=reject:probe_predecessor | sha=489eadf26920...
[pass] E7-A27 | expected=reject:budget_mismatch; reject:budget_mismatch; reject:budget_mismatch; reject:budget_mismatch; reject:budget_mismatch | actual=reject:budget_mismatch; reject:budget_mismatch; reject:budget_mismatch; reject:budget_mismatch; reject:budget_mismatch | sha=489eadf26920...
[pass] E7-A28 | expected=reject:fp_unknown | actual=reject:fp_unknown | sha=489eadf26920...
[pass] E7-A29 | expected=reject:unsupported_rsp | actual=reject:unsupported_rsp | sha=489eadf26920...
[pass] E7-A30 | expected=reject:noncanonical; reject:noncanonical; reject:noncanonical; reject:malformed; reject:malformed; reject:malformed; reject:malformed | actual=reject:noncanonical; reject:noncanonical; reject:noncanonical; reject:malformed; reject:malformed; reject:malformed; reject:malformed | sha=489eadf26920...
[pass] E7-A31 | expected=reject:hash_mismatch | actual=reject:hash_mismatch | sha=489eadf26920...
[pass] E7-A32 | expected=reject:hash_mismatch; reject:decode_overrun|extra_pc|missing_pc|decode; accept | actual=reject:hash_mismatch; reject:decode_overrun; accept | sha=489eadf26920...
[pass] E7-P1 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P2 | expected=none | actual=none | sha=489eadf26920...
[pass] E7-P3 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P4 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P5 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P6 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P7 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P8 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P9 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P10 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P11 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P12 | expected=accept; accept; accept; accept | actual=accept; accept; accept; accept | sha=489eadf26920...
[pass] E7-P13 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P14 | expected=accept | actual=accept | sha=489eadf26920...
[pass] E7-P15 | expected=accept; accept; reject:indirect_empty | actual=accept; accept; reject:indirect_empty | sha=489eadf26920...
[pass] E7-P16 | expected=reject:probe_order; reject:probe_unexpected; reject:probe_order | actual=reject:probe_order; reject:probe_unexpected; reject:probe_order | sha=489eadf26920...
[blocked] E7-REAL-ELF | expected=100% expected verdicts; 0 false accepts; 0 crashes; 0 timeouts; reason codes match registered codes on real ELF | actual=blocked: no real x86-64 ELF from the Rattle backend; no compiled Rattle binary; real stack-check binary absent; prototype ran synthetic ET_DYN fixtures only (rows E7-A*/E7-P*) | sha=null
[blocked] E8-PRECISION | expected=0 safety violations; report R_tight median/p90/max and R_local; trigger if median>10x or p95>20x; no cross-build observed<=phi | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; HWM oracle, analyzer, real corpus and external baselines absent | sha=null
[blocked] E9-DISPATCH | expected=closure 100% (taken target in T(site)); >=50% real programs with indirect sites fit 8MiB; worst sites listed | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; real indirect-site programs, analyzer target sets and branch tracing absent | sha=null
[blocked] E10-INTERFACE | expected=all 10x2 reported; no unmeasured claim; ripple >5 callers/change flagged; paired design comparison | actual=blocked: no compiled Rattle binary (only antt.exe exists under D:\rq1-work\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; allowance-indexed contract pipeline, files and writers absent | sha=null
[blocked] E11-TABLETOP | expected=10 H cases mapped with has code/no code markers; no execution claim | actual=blocked: tabletop is a manual non-execution mapping not produced by this harness; runtime preamble unbuilt/unproved; STACK-BOUNDED handshake status proposed_not_implemented | sha=null
[blocked] E11-H-1 | expected=exit_group(H_fail) before main; marker absent; with ulimit -s 8192 default B_root=rlimit-E_rt-E_sig passes; B=8MiB refuses naming actual room | actual=blocked: runtime unbuilt; handshake preamble unbuilt (source edits in D:\rq1-work\runtime-handshake unbuilt/unproved); no compiled Rattle binary; Handshake_code/Handshake_ok open | sha=null
[blocked] E11-H-2 | expected=H_fail (not run) | actual=blocked: runtime unbuilt; handshake preamble unbuilt (source edits in D:\rq1-work\runtime-handshake unbuilt/unproved); no compiled Rattle binary; Handshake_code/Handshake_ok open | sha=null
[blocked] E11-H-3 | expected=H_fail (not silent fallback to stack_size) | actual=blocked: runtime unbuilt; handshake preamble unbuilt (source edits in D:\rq1-work\runtime-handshake unbuilt/unproved); no compiled Rattle binary; Handshake_code/Handshake_ok open | sha=null
[blocked] E11-H-4 | expected=crash or documented window; no 'throughout' claim; measure window; add prlimit64 to excluded calls/seccomp | actual=blocked: runtime unbuilt; handshake preamble unbuilt (source edits in D:\rq1-work\runtime-handshake unbuilt/unproved); no compiled Rattle binary; Handshake_code/Handshake_ok open | sha=null
[blocked] E11-H-5 | expected=same B_min +/-1 page; handshake may refuse if room<B+E_rt+E_sig; refusals recorded not acceptance; BYTES_ABOVE_PATH above main entry | actual=blocked: runtime unbuilt; handshake preamble unbuilt (source edits in D:\rq1-work\runtime-handshake unbuilt/unproved); no compiled Rattle binary; Handshake_code/Handshake_ok open | sha=null
[blocked] E11-H-6 | expected=same verdict; no address dependence; relocation/base invariance | actual=blocked: runtime unbuilt; handshake preamble unbuilt (source edits in D:\rq1-work\runtime-handshake unbuilt/unproved); no compiled Rattle binary; Handshake_code/Handshake_ok open | sha=null
[blocked] E11-H-7 | expected=E_sig reserve depth*frame or refusal; move-first window covers signal frame; SA_ONSTACK rejected | actual=blocked: runtime unbuilt; handshake preamble unbuilt (source edits in D:\rq1-work\runtime-handshake unbuilt/unproved); no compiled Rattle binary; Handshake_code/Handshake_ok open | sha=null
[blocked] E11-H-8 | expected=pre-main path <=4088 touched covered by reserve 4112; user-code clock_gettime at depth needs 4096 pseudo-frame charge or routing through reserve | actual=blocked: runtime unbuilt; handshake preamble unbuilt (source edits in D:\rq1-work\runtime-handshake unbuilt/unproved); no compiled Rattle binary; Handshake_code/Handshake_ok open | sha=null
[blocked] E11-H-9 | expected=check disabled, documented (policy proposal [check] CLI) | actual=blocked: runtime unbuilt; handshake preamble unbuilt (source edits in D:\rq1-work\runtime-handshake unbuilt/unproved); no compiled Rattle binary; Handshake_code/Handshake_ok open | sha=null
[blocked] E11-H-10 | expected=refusal, no wrap; saturating/checked arithmetic; build-time B_root+E_rt+E_sig<2^64 | actual=blocked: runtime unbuilt; handshake preamble unbuilt (source edits in D:\rq1-work\runtime-handshake unbuilt/unproved); no compiled Rattle binary; Handshake_code/Handshake_ok open | sha=null
[pass] E11-CHECKER-DESIGN-32 | expected=32/32 attack rows expected-verdict match; positive controls accepted; 0 false accepts; 0 crash/timeout | actual=32/32 attack rows pass; 16/16 positive/policy rows pass; suite=OK; 0 false accepts on fixtures | sha=489eadf26920...
[blocked] E12-ARTIFACT | expected=100% functional reruns byte-identical; schema valid; 0 missing fields; residual ledger complete; make repro<2h; stack_overflow matches proof state | actual=blocked: full artifact corpus/build pipeline absent (no compiled Rattle binary, no ELF images, container/two-machine repro not set up); only dry-run harness manifest generated | sha=null
[pass] E12-MANIFEST-DRYRUN | expected=two generations byte-identical; manifest parses; section 11 keys present; residual_channels 8/8 with stack_overflow OPEN_PENDING_HAS_RES | actual=2 generations byte-identical; manifest parses; residual_channels 8/8; stack_overflow=OPEN_PENDING_HAS_RES | sha=cefb4e0483a7...

TOTAL rows=125 pass=69 fail=0 blocked=56
results: out/results.json (sha256=84727fa412971f3fc8fbf6e6e60be374d4fa4b62694fb160185e6579d0a47c53)
manifest.json: out/manifest.json (sha256=5074a023649d2953cfe58e8c6e2ac6c96c740fe553f473990f0c9fb6069f9af8)
manifest.yaml: out/manifest.yaml (sha256=1d4f23adfb29f3f65af0dc4a7f3c077c6c09e5f22606f63785bcd2958d7b7515)
```

## 4. Manifest schema and sample

Canonical `out/manifest.json` (122,339 bytes, sha256 prefix `5074a023649d2953…`); YAML
sibling `out/manifest.yaml` (113,061 bytes, `1d4f23adfb29f3f6…`). No timings/timestamps.

**Wrapper keys (harness run):** `manifest_version: 1`, `kind:
"rq1-eval-harness-run-manifest"`, `stage: "M1-dry-run"`, `generated: true`,
`generated_by: "eval/make_manifest.py"`, `note`, `tools` (python; budget prototype
package/tests hashes + test_count 27; certcheck package/tests/fixtures hashes + test_count
79; toy library source hash, module_count 15, declarations_admitted 753, rejected 0, holes
0, check-output hash, `antt_reinvoked: false`; preregistration table hashes),
`environment` (platform/system/release/machine/python/implementation/cwd/env values
`PYTHONHASHSEED=0`, `SOURCE_DATE_EPOCH=1700000000`), `eval_run` (`label: dry-run`,
counts, `rows`: 125 row objects with `id, experiment, description, command, inputs,
expected, actual, status, artifact_hash, reason`), `stack_bounded`.

**`stack_bounded` object (evaluation-plan §11 shape, dry-run):** exact keys
`manifest_version: 1`; `build` (rattle_commit, antt_commit, target `x86_64-linux`,
opt_level, features, whole_program, config_hash, runtime_config — all null/absent at M1);
`binary: null`; `claim` (canonical_claim_hash null, total `toy_partial K_toy only; no
IsBuiltFrom/MeetsClaim link`, may_panic false, detaches false, limit_present false);
`budget` (B_root/B_min/E_rt/E_sig null, E_rt_status `asserted_check`, E_sig_scope
`no_handlers`, default_policy `B_root = rlimit - E_rt - E_sig (proposed)`);
`E_rt_components` (reserve_bytes 4112, entry_bytes 16, measured frames null,
bytes_above_path 9216, room_algebra option A/B); `table` (toy phi_hash, function_count 6,
phi_values_sorted, reachability_set_hash null, table_agree null); `certificate`
(format_version prototype schema, sha256/analyzer/checker/checker_verdict null,
checker_kind `executable`, dec_instance false, site counts null, probe_obligation
`in_span_plus_precheck_window`); `proof` (stack_judgment `toy_partial`, proof_manifest
sha null, axioms [], new_trusted_primitives [], side_condition_hash/ok null,
side_condition_scope notes enumerated P0–P3 only, has_res_status `unproved`,
keep_b_link false, trusted_base sha null); `calls` (syscall_table_sha256 null,
handshake_calls list, new_syscalls [], excluded_calls list, seccomp_notes);
`residual_channels` (8 entries: `stack_overflow OPEN_PENDING_HAS_RES`, `heap_overflow
OPEN`, `table_overflow OPEN`, `type_overflow OPEN`, `user_abort OPEN_WHEN_MAY_PANIC`,
`external_fatal_signal MEETSCLAIM_ONLY`, `thread_spawn OUT_OF_SCOPE`, `foreign_code
OUT_OF_SCOPE`, with notes); `assumptions` (13 entries incl. `L11.vdsoStack.*`, `L12`,
`L13`, `L18`, `L20`, `probe_obligation`, `probe_contract`, `no_code_relocs`,
`memory_premise`, `signal_regime`, `no_spawn`, `u64_well_formed`); `handshake`
(mechanism `claimed_room_check_after_claim_stack_before_main`, status
`proposed_not_implemented`, min_claimed_room_expr, reserve_bytes 4112, entry_bytes 16,
bytes_above_path 9216, room_algebra with option A/B/equivalent/reserve_counted_once/
entry_bytes_includes_thunk_and_return, effective_room_check_after_claim_stack true,
check_before_run_main true, memory_check false, memory_premise, vdso fields,
outcome_on_failure `H_fail_exit_excluded_from_claim`, failure_marker,
handshake_code/handshake_ok obligations, new_syscalls []); `reproduce` (command_hash
null, env_allowlist, seeds EVAL_SEED=3405691582, outputs_sha256 for results/toy
log/toy tree/preregistration/prototype packages).

**Verifier (`make_manifest.py --verify out/manifest.json`):** checks wrapper key set,
all nested §11 key sets (unknown keys reject), row required fields, unique ids, count
consistency, `artifact_hash` null-or-64-hex, residual kinds 8/8 and no
`CLOSED_BY_THEOREM` on `stack_overflow` at M1, assumption id/source, room algebra
double-count rule. Output:
`manifest OK: 125 rows (69 pass, 0 fail, 56 blocked); residual_channels=8;
stack_overflow=OPEN_PENDING_HAS_RES`. `--verify` currently parses JSON only; YAML is a
human-readable emission of the same object (PyYAML not available to validate it).

Sample head of `out/manifest.json`:

```json
{
  "manifest_version": 1,
  "kind": "rq1-eval-harness-run-manifest",
  "stage": "M1-dry-run",
  "generated": true,
  "generated_by": "eval/make_manifest.py",
  "note": "DRY-RUN harness manifest (M1), not a paper result and not the generated build output of evaluation-plan section 11. `stack_bounded` follows the section 11 shape with nulls for unavailable build fields; all rows are labelled dry-run. 753 declarations / 15 modules is the captured work-thm1wire check output (antt not re-invoked). M1 is not green: arbitrary-K HasRes, concrete Program/InToy, L2Sim inhabitation, FairMIR<->IsFair, replay hypotheses and the Keep_BE link remain open; has_res is proved for K_toy only.",
  "tools": {
    "python": {
      "version": "3.13.14",
      "implementation": "CPython"
    },
    "budget_prototype": {
      "path": "prototype/budget",
      "version": "prototype-2026-12-23",
      "package_sha256": "f027bfd46e189f794b41b5ccc2126d5b81b414b4b17c3e6e27e4229396b16e9b",
      "tests_sha256": "a2c6668d9123249e88aa63b1435fb5c4a151db31731ede87cf222ea34c9e563f",
      "test_count": 27
    },
    "certcheck_prototype": {
      "path": "prototype/cert-checker",
      "version": "0.1.0",
      "package_sha256": "489eadf26920d140f1f59e1879a66d009f39e1261877de340b6b3dc9ad524460",
      "tests_sha256": "5d122f5452c491d7f094f1d6565949fea3a0a1f3a811860978d0f6bebcd4b74e",
      "fixtures_sha256": "fd1afb6f8cc9fd1000a3cbac17c44e9aa6eb5acf2a9d1245ceaec5eddbbd6179",
      "test_count": 79
    },
    "toy_library": {
      "path": "eval/artifacts/toy_library",
      "source_sha256": "08350dd43c879a3faf4958b5383a6944f38c6f3f7da32701d556ac9b3ed983ec",
      "module_count": 15,
      "declarations_admitted": 753,
      "rejected": 0,
      "holes": 0,
      "check_output": "eval/artifacts/toy_check_753.txt",
      "check_output_sha256": "395ea986cbc24194084d78ee7bddde1dd3062477678b64230fb40a1de6f7fc40",
      "antt_reinvoked": false,
      "note": "captured check output from D:\\rq1-work\\work-thm1wire (2026-12-24); harness never invokes antt"
    },
    "preregistration": {
      "attack_table": "eval/preregistration.tsv",
      "attack_table_sha256": "d02206a4b344dd55c2dcb5c4b0f0d4d2ff494f2b3c31344363a9f0ce4bc9af3d",
      "positive_table": "eval/preregistration_positive.tsv",
      "positive_table_sha256": "526cbff6268474df04343556af83166f4d372dee38e811a3dd581197b4f982c1"
    }
  },
  "environment": {
    "platform": "Windows-11-10.0.26200-SP0",
    "system": "Windows",
    "release": "11",
    "machine": "AMD64",
    "python": "3.13.14",
    "python_implementation": "CPython",
    "cwd": ".",
    "env_allowlist_values": {
      "PYTHONHASHSEED": "0",
      "SOURCE_DATE_EPOCH": "1700000000"
    }
  },
  "eval_run": {
    "label": "dry-run",
    "stage": "M1-dry-run",
    "harness": "eval/run_eval.py",
    "rows_total": 125,
    "rows_pass": 69,
    "rows_fail": 0,
    "rows_blocked": 56,
    "rows": [
      {
        "id": "E1-COVERAGE",
        "experiment": "E1'",
        "description": "Full E1' per-function w(f) coverage and per-program B_min on C-tests union C-apps + 23 micro",
        "command": "rattle build/interface/contracts/theorem/verdict/logic at B in {64KiB,1MiB,8MiB,64MiB} (planned)",
        "inputs": "frozen symbol-table function universe + source hashes (absent)",
        "expected": "100% frozen universe has status; B_min for every accepted program; no silent drops; total/never_panics separate; auto/hand split reported",
        "actual": "blocked: no compiled Rattle binary (only antt.exe exists under D:\\rq1-work\\target); no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/contracts/theorem/verdict/logic) pipeline and codegen configs absent; toy 6-function library is not valid for E1' (evaluation-plan 0/14)",
        "status": "blocked",
        "artifact_hash": null,
```

Sample head of `out/manifest.yaml` (same object):

```yaml
manifest_version: 1
kind: "rq1-eval-harness-run-manifest"
stage: "M1-dry-run"
generated: true
generated_by: "eval/make_manifest.py"
note: "DRY-RUN harness manifest (M1), not a paper result and not the generated build output of evaluation-plan section 11. `stack_bounded` follows the section 11 shape with nulls for unavailable build fields; all rows are labelled dry-run. 753 declarations / 15 modules is the captured work-thm1wire check output (antt not re-invoked). M1 is not green: arbitrary-K HasRes, concrete Program/InToy, L2Sim inhabitation, FairMIR<->IsFair, replay hypotheses and the Keep_BE link remain open; has_res is proved for K_toy only."
tools:
  python:
    version: "3.13.14"
    implementation: "CPython"
  budget_prototype:
    path: "prototype/budget"
    version: "prototype-2026-12-23"
    package_sha256: "f027bfd46e189f794b41b5ccc2126d5b81b414b4b17c3e6e27e4229396b16e9b"
    tests_sha256: "a2c6668d9123249e88aa63b1435fb5c4a151db31731ede87cf222ea34c9e563f"
    test_count: 27
  certcheck_prototype:
    path: "prototype/cert-checker"
    version: "0.1.0"
    package_sha256: "489eadf26920d140f1f59e1879a66d009f39e1261877de340b6b3dc9ad524460"
    tests_sha256: "5d122f5452c491d7f094f1d6565949fea3a0a1f3a811860978d0f6bebcd4b74e"
    fixtures_sha256: "fd1afb6f8cc9fd1000a3cbac17c44e9aa6eb5acf2a9d1245ceaec5eddbbd6179"
    test_count: 79
  toy_library:
```

Full samples: `D:\rq1-work\work-eval\out\manifest.json` and
`D:\rq1-work\work-eval\out\manifest.yaml`; full rows in `out/results.json`.

## 5. Integration notes

1. **Preferred placement: repo-root `eval/`** (matches `evaluation-plan.md` §9.3
   paths). Copy `D:\rq1-work\work-eval\eval\` → `<repo>\eval\`. The main repo
   already has `prototype/budget/` and `prototype/cert-checker/` at the paths the
   scripts expect relative to `--root` (repo root), so `python eval/run_eval.py --root .`
   works without changing scripts. Copy `eval/artifacts/toy_check_753.txt` and
   `eval/artifacts/toy_library/*.antt` with it.
2. `work-eval/prototype/budget` and `work-eval/prototype/cert-checker` are unmodified
   self-contained copies. If the main-repo prototypes change, re-copy them (exclude
   `__pycache__`) and re-run so `tools.*_sha256` and row `artifact_hash` match.
3. If placement at `prototype/eval/` is required, scripts' default root (parent of
   `eval/`) becomes `<repo>/prototype`, and paths (`eval/...`, `prototype/...`) must
   be patched or `--root <repo>` supplied with the eval dir at root; preferred is root
   `eval/`. No files were moved into the main repo (constraint: one report only).
4. Do **not** rename/overwrite the real `STACK-BOUNDED.json` with this run manifest:
   `stack_bounded` is a dry-run partial object with `binary: null`, null build/cert/proof
   fields, `has_res_status: unproved` (arbitrary `K`; K_toy only proved),
   `keep_b_link: false`. When real Rattle builds + analyzer + executable checker +
   handshake exist, fill those fields from real artifacts and re-run schema/hash checks.
5. The run manifest wrapper (`kind`, `tools`, `environment`, `eval_run`) is a documented
   harness extension; the inner `stack_bounded` object carries the exact §11 key names
   and unknown-key rejection. Pre-registered attack/positive tables are static files
   (`eval/preregistration.tsv`, `eval/preregistration_positive.tsv`) pinned by hash in
   `tools.preregistration.*_sha256` and `reproduce.outputs_sha256`.

## 6. Honest gaps

- **No real pipeline yet:** no compiled Rattle binary, no real x86-64 ELF from the
  backend, no analyzer, no verifier CLI, no codegen configs. Therefore E1', E2', E3',
  E4'-timing, E5', E6'-configs, E7'-real-ELF, E8', E9', E10' and E12'-full are blocked.
- **No runtime handshake:** preamble edits in `D:\rq1-work\runtime-handshake` are
  unbuilt/unproved; H-1…H-10 are blocked; `E11-TABLETOP` mapping (has code / no code)
  is not generated by this harness.
- **No mutation/800-mutant run:** 20-operator mutation script and 40-image/800-mutant
  corpus absent; toy mutation replay (§14 step 4) also not implemented here.
- **No measurement:** no HWM observer (QEMU/Unicorn/ptrace/Intel PT), no pattern-fill
  touch build, no timings/distributions (E4'), no external baselines (aiT,
  CompCert/QCC/SAC, `-fstack-usage`, `.stack_sizes`, cargo-call-stack), no reader
  study (E5'), no writers (E10').
- **Attack rows are prototype synthetic fixtures:** known prototype interpretations
  stand (A3 removes witness rather than patching touch bytes; A14 uses 65,537 targets
  rather than literal 10^6, same cap path; A12 register-indirect alias omission is not
  rejected by `V` and is assigned to `L2.dyn`/`Cover`; A32 rehashed old cert hits
  `decode_overrun`; guard recognition only `cmp rsp,r15`; dynamic stage-L1 only
  literal/rodata_const; P16 is a rejection policy fixture; E11 summary is the
  32-case attack-table subset, not the full 24-case handshake+checker matrix).
- **753/15 is captured, not re-checked:** copied from `research/thm1-wire-2026-12-24.md`
  / `work-thm1wire`; `STACK-BOUNDED.md` in the main repo still reflects the earlier
  729/13 snapshot. No `antt` invocation occurred.
- **Manifest limits:** `stack_bounded.manifest_version: 1` is the §11 schema value but
  the object is dry-run (nulls); `binary` is null; wrapper adds harness keys; `--verify`
  validates JSON only; YAML is emitted by a small stdlib emitter and not round-tripped
  with PyYAML (not installed). No self-hash of manifest (would be circular);
  `reproduce.outputs_sha256` pins `out/results.json` and input artifacts.
- **Determinism:** confirmed two runs byte-identical on this Windows machine; no
  Linux/container repro or second-machine build (E12' blocked).
