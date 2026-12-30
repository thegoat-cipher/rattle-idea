# RQ1 gated evaluation harness (dry-run, M1)

Self-contained Python 3 **stdlib only** harness for the pre-registered E1'–E12'
matrix (`evaluation-plan.md`), wired to the artifacts that actually exist at M1:

- `prototype/budget/` — P0 canonical budget prototype (P0–P3 threshold checks,
  `phi_hash`, grammar/guard rejections, 27 unit tests);
- `prototype/cert-checker/` — `rq1-stack-cert/1` reference checker prototype
  (**838 unit tests**, 32-case attack table A1-A32, 16 positive/policy fixtures P1-P16; 424
  baseline + 9 E7 + 32 constprop round 7 + 38 real-ELF shapes + 30 hardening round 7 + 19 red-team constprop + 29 red-team ELF = 581, + 22 constprop round 8 + 21 decoder round 8 + 10 fuzz round 8 = 634, + 25 red-team round 8 = 659, + 12 static ET_EXEC + 19 decoder round 9 = 690, + 18 red-team round 9 = 708, + 43 round 10 (`tests/test_round10_decoder.py`: rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups) = 751, + 22 red-team round 10 (`tests/test_redteam_round10.py`: 9 soundness bug classes fixed) = 773, + 15 red-team round 10b (`tests/test_redteam_round10b.py`: 4 soundness bug classes fixed; one stale unsound expectation updated in `tests/test_rbp_fallback_ops.py`) = 788, + 18 red-team round 10c (`tests/test_redteam_round10c.py`: 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation) = 806, + 32 red-team round 10d (`tests/test_redteam_round10d.py`: 8 finding groups fixed: ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched mov rsp,reg restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance; 3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`) = 838 in the 2026-12-30 round 10 + red-team round 10 + round 10b + round 10c + round 10d integration; earlier 79 baseline + 18 hardening cases 2026-12-26);
- `eval/artifacts/toy_check_753.txt` + `eval/artifacts/toy_library/*.antt` — the
  captured 753-declaration / 15-module toy `RattleStack` check output (from
  `D:\rq1-work\work-thm1wire`, 2026-12-24). **The harness never invokes antt.**

**Everything this harness emits is a dry-run shape check, not a paper evaluation
result.** M1 is not green (arbitrary-`K` `HasRes`, concrete `Program`/`InToy`,
`L2Sim` inhabitation, `FairMIR`↔`IsFair`, replay hypotheses, `Allow` model instance,
`Keep_BE` link open; `has_res` proved for `K_toy` only).

---

## Layout

```text
D:\rq1-work\work-eval\
  eval\
    run_eval.py                 # runner: executes rows, writes out/results.json + manifests
    make_manifest.py            # manifest generator + schema verifier (JSON/YAML, stdlib only)
    preregistration.tsv         # pre-registered A1-A32 expected verdict tokens + test methods
    preregistration_positive.tsv# pre-registered P1-P16 expected tokens + test methods
    artifacts\
      toy_check_753.txt         # captured AnTT check output (not re-run)
      toy_library\*.antt        # 15 toy RattleStack source modules (for hashing)
    README.md                   # this file
  prototype\
    budget\...                  # copy of main-repo prototype/budget (unmodified)
    cert-checker\...            # copy of main-repo prototype/cert-checker (unmodified)
  out\
    run_eval.log                # exact stdout/stderr of the recorded run
    results.json                # full row records (machine-readable)
    manifest.json               # canonical run manifest, schema-verified
    manifest.yaml               # same data, human-readable YAML (stdlib emitter)
```

The runner resolves `--root` to the parent of `eval/`; default is the work dir.
`make_manifest.py` reads `out/results.json` and hashes files directly under `eval/`,
`prototype/budget/`, `prototype/cert-checker/`.

---

## Exact run commands

From `D:\rq1-work\work-eval` (PowerShell):

```powershell
# 1. Run the harness (invokes make_manifest.py internally for E12 dry-run row + manifests)
python eval/run_eval.py --root .

# 2. Verify the generated JSON manifest against the section-11-shaped schema
python eval/make_manifest.py --verify out/manifest.json

# 3. Re-emit manifests standalone (optional; deterministic, no timings)
python eval/make_manifest.py --root . --results out/results.json --format json --out out/manifest.json
python eval/make_manifest.py --root . --results out/results.json --format yaml --out out/manifest.yaml

# 4. Capture exact output to a log (the checked-in out/run_eval.log was produced this way)
python eval/run_eval.py --root . > out/run_eval.log 2>&1
```

Expected summary on this tree: **125 rows = 69 pass, 0 fail, 56 blocked**;
manifest verify prints:

```text
manifest OK: 125 rows (69 pass, 0 fail, 56 blocked); residual_channels=8; stack_overflow=OPEN_PENDING_HAS_RES
```

Two consecutive runs produce byte-identical `out/results.json` and
`out/manifest.json` (verified 2026-12-24; no timestamps or timings are recorded).

Optional runner flags: `--out <dir>` (default `out`), `--no-manifest` (skip
`make_manifest.py` calls; then `E12-MANIFEST-DRYRUN` fails with an explicit
"not invoked" actual).

---

## What runs vs what is blocked

### Executed (dry-run) rows — 69

| Rows | What is actually executed |
|---|---|
| `E4-TOY-CHECK-753`, `E4-TOY-PER-MODULE`, `E6-TOY-DECL` | Parse captured `antt check` log: 15 modules, 753 admitted, 0 rejected, 0 holes, per-module counts sum to 753. **Captured output only; antt not run.** |
| `E4-PHI-HASH` | `python -m budget table-hash --phi examples/toy_phi.json`; canonical toy table and `phi_hash=936c608c…3d2e` |
| `E4-P0-*`, `E4-P1-*`, `E4-P2-*`, `E4-P3-*` (11 rows) | `python -m budget check` for P0 96/95/64, P1 112/111, P2 per-x 192/191 at x=3, P2 universal 8256/8255 over x=0..255, P3 104/103 |
| `E4-GRAMMAR-CANON`, `E4-GUARD-REJECT` | `python -m budget canon` normal form and `E_UNGUARDED_SUB` rejection |
| `E4-BUDGET-SUITE` | `python -m unittest discover -s tests` in `prototype/budget`: 27 tests, OK |
| `E7-SUITE` | `python -m unittest discover -s tests` in `prototype/cert-checker`: 838 tests, OK (expects `Ran 838 tests, OK (exit 0)` and `n == 838`; inputs `tests_sha256=309f881f86bc`) |
| `E7-A1` … `E7-A32` | One row per case of the 32-case attack table (`certificate-checker-design` §2.11); each runs its `test_certcheck.py::TestAttackTable` method in-process, capturing every `check()` verdict code in order and comparing against `eval/preregistration.tsv` |
| `E7-P1` … `E7-P16` | Positive controls / policy fixtures in `test_certcheck.py::TestPositives`; compared against `eval/preregistration_positive.tsv` |
| `E11-CHECKER-DESIGN-32` | Derived summary: 32/32 attack rows pass, 16/16 positive rows pass, suite OK, on synthetic ET_DYN fixtures only |
| `E12-MANIFEST-DRYRUN` | Generates manifest twice into temp files, compares bytes, checks parse + section-11 wrapper keys + 8 residual channels + `stack_overflow=OPEN_PENDING_HAS_RES` |

### Blocked-on-artifact rows — 56

Marked `status: "blocked"`, `artifact_hash: null`, with `reason` naming what is
missing. They are **not** passes or fails and must never be reported as results:

- `E1-COVERAGE`, `E1-M1`…`E1-M23`, `E1-R1`…`E1-R8` — no compiled Rattle binary
  (only `antt.exe` exists), no real x86-64 ELF from the Rattle backend, no
  analyzer/verifier CLI, no frozen symbol universe, no micro/real builds.
- `E2-TEETH`, `E2-LEGIT`, `E2-RESIDUALS` — no `pre_res` verifier, `W-*` corpus, or
  compiled executables.
- `E3-FUZZ`, `E3-MUTANTS` — no real ELF images, QEMU/Unicorn HWM observer, or
  20-operator/800-mutant script over 40 images.
- `E4-TIMING`, `E5-FAILURE-UX`, `E6-CONFIGS`, `E8-PRECISION`, `E9-DISPATCH`,
  `E10-INTERFACE` — no compiled binaries, codegen configs, diagnostics pipeline,
  HWM oracle, branch tracing, contract pipeline, or writers.
- `E7-REAL-ELF` — prototype ran synthetic fixtures only; no real backend ELF.
- `E11-TABLETOP` — manual non-execution mapping not produced by this harness.
- `E11-H-1`…`E11-H-10` — runtime unbuilt; handshake preamble unbuilt/unproved;
  no compiled binary to attack; `Handshake_code`/`Handshake_ok` open.
- `E12-ARTIFACT` — full ≥172-image corpus, container/two-machine reproduction
  and real `STACK-BOUNDED.json` build output absent.

---

## Interpreting row fields

Each row in `out/results.json` / manifest `eval_run.rows` has:

`id, experiment, description, command, inputs, expected, actual, status, artifact_hash, reason`

- **`pass`** — the command/fixture executed on this machine and the actual
  observed verdict matched the pre-registered `expected` (dry-run only).
- **`fail`** — executed and did not match `expected` (for an attack row this
  would be stop-the-line: fix before any E3'/E7' claim). The runner exits 1 if
  any row fails.
- **`blocked`** — required artifact is absent; `actual` starts with `blocked:`
  and `reason` states the missing artifact. `artifact_hash` is `null`.
- **`artifact_hash`** — SHA-256 tree hash of the artifact under test
  (`prototype/budget/budget`, `prototype/cert-checker/certcheck`,
  `eval/artifacts/toy_library`, or `eval/make_manifest.py` for the manifest row).
- **`expected`** — pre-registered predicate/verdict, not a measured envelope.
  Attack expectations live in `eval/preregistration.tsv`; positive expectations
  in `eval/preregistration_positive.tsv`; blocked rows quote the plan's pass
  condition.
- For cert rows, `actual` tokens are `accept` or `reject:<code>` in the order
  `check()` returned them; `none` means the test asserted fields/objects without
  calling `check()` (P2).

Attack-table note: rows A12 and P16 include accept/reject halves; A32 records
the old-cert `hash_mismatch`, the rehashed old-cert pc/region mismatch
(`decode_overrun` observed, design allows `extra_pc|missing_pc|decode_overrun|decode`),
and fresh-cert `accept`. A14 uses 65,537 targets (cap check) rather than literal
10^6 entries; same rejection path per cert-checker report. These are prototype
synthetic ET_DYN fixtures, not real Rattle ELF images.

---

## Manifest schema

`out/manifest.json` is canonical JSON (UTF-8, `\n`), **no timings**. Top-level keys:

```yaml
manifest_version: 1                 # matches evaluation-plan section 11 value
kind: "rq1-eval-harness-run-manifest"
stage: "M1-dry-run"
generated: true
generated_by: "eval/make_manifest.py"
note: "..."                         # dry-run disclaimer; M1 not green; 753/15 captured only
tools:                              # Python version + prototype asset/tests hashes + toy counts
  python: {version, implementation}
  budget_prototype: {path, version, package_sha256, tests_sha256, test_count}
  certcheck_prototype: {path, version, package_sha256, tests_sha256, fixtures_sha256, test_count}
  toy_library: {path, source_sha256, module_count, declarations_admitted, rejected, holes, check_output, check_output_sha256, antt_reinvoked: false}
  preregistration: {attack_table, attack_table_sha256, positive_table, positive_table_sha256}
environment: {platform, system, release, machine, python, python_implementation, cwd, env_allowlist_values}
eval_run: {label: "dry-run", stage: "M1-dry-run", harness, rows_total, rows_pass, rows_fail, rows_blocked, rows: [...]}
stack_bounded:                      # section-11-shaped dry-run object (nulls where absent)
  manifest_version: 1
  build:            {rattle_commit, antt_commit, target, opt_level, features, whole_program, config_hash, runtime_config}
  binary:           null
  claim:            {canonical_claim_hash, total, may_panic, detaches, limit_present}
  budget:           {B_root, B_min, E_rt, E_rt_status, E_sig, E_sig_scope, default_policy}
  E_rt_components:  {reserve_bytes: 4112, entry_bytes: 16, ..., bytes_above_path: 9216, room_algebra}
  table:            {phi_hash, function_count: 6, phi_values_sorted, reachability_set_hash, table_agree}
  certificate:      {format_version, sha256: null, ..., checker_kind, dec_instance, checker_verdict: null, probe_obligation}
  proof:            {stack_judgment: "toy_partial", axioms: [], new_trusted_primitives: [], has_res_status, keep_b_link: false, ...}
  calls:            {syscall_table_sha256: null, handshake_calls, new_syscalls: [], excluded_calls, ...}
  residual_channels: [8 entries: stack_overflow OPEN_PENDING_HAS_RES, heap_overflow OPEN, table_overflow OPEN, type_overflow OPEN, user_abort OPEN_WHEN_MAY_PANIC, external_fatal_signal MEETSCLAIM_ONLY, thread_spawn OUT_OF_SCOPE, foreign_code OUT_OF_SCOPE]
  assumptions:       [13 entries incl. L11.vdsoStack.*, L12, L13, L18, L20, probe_obligation, probe_contract, no_code_relocs, memory_premise, signal_regime, no_spawn, u64_well_formed]
  handshake:         {mechanism: claimed_room_check_after_claim_stack_before_main, status: proposed_not_implemented, min_claimed_room_expr, reserve_bytes: 4112, entry_bytes: 16, bytes_above_path: 9216, room_algebra: {option_A, option_B, equivalent: true, reserve_counted_once, entry_bytes_includes_thunk_and_return}, ..., new_syscalls: []}
  reproduce:         {command_hash: null, env_allowlist, seeds, outputs_sha256: {out/results.json, toy log, preregistration, prototype hashes}}
```

Schema notes:

- The **wrapper** (`kind`, `tools`, `environment`, `eval_run`) carries the
  harness run; the inner `stack_bounded` object uses the exact section-11 key
  names and no unknown keys. `make_manifest.py --verify` enforces the wrapper
  key set, all section-11 nested key sets, 8 residual kinds, no
  `CLOSED_BY_THEOREM` on `stack_overflow` at M1, row required fields, unique
  ids, and count consistency.
- `stack_bounded.manifest_version: 1` is the schema value; this is a **dry-run**
  manifest, not the generated build output (`generated: true` refers to the
  harness manifest; build/binary/certificate fields remain `null`).
- `--verify` currently parses JSON only; `manifest.yaml` is emitted from the
  same Python object via the stdlib YAML emitter for human reading.
- `reproduce.outputs_sha256` includes `out/results.json` (hash of the final
  results file) and input artifact hashes; the manifest does not hash itself
  (no circular hash). `tools.preregistration.*_sha256` pin the pre-registered
  predicate tables.

---

## Integration notes

1. **Repo-root `eval/` is the intended path** (matches `evaluation-plan.md`
   §9.3: `eval/run_eval.py`, `eval/make_manifest.py`, `eval/artifacts/`).
   Copy `work-eval/eval/` → `<repo>/eval/`. The main repo already has
   `prototype/budget/` and `prototype/cert-checker/` at the same relative paths
   the scripts expect (`--root` = repo root). Then run from repo root:
   `python eval/run_eval.py --root .`.
2. `work-eval/prototype/budget` and `work-eval/prototype/cert-checker` are
   unmodified copies used to make the harness self-contained. If the main-repo
   prototypes are refreshed, re-copy them into `work-eval/prototype/` (exclude
   `__pycache__`) so the hashes in `out/manifest.json` match the run.
3. Copy `eval/artifacts/toy_check_753.txt` and `eval/artifacts/toy_library/`
   (`*.antt` copied from `D:\rq1-work\work-thm1wire\logic\stack\src`) only if
   the repo copy lacks them; they are required for the dry-run proof-artifact
   rows and hashing (no antt call).
4. If the eval directory must live at `prototype/eval/` instead, the scripts'
   default root (`parent of eval/`) becomes `<repo>/prototype`, so `--root`
   must be supplied and artifact/tool paths adjusted (currently hardcoded
   `prototype/...`, `eval/...` relative to root). Recommended integration is
   root `eval/`, not `prototype/eval/`, unless paths are patched.
5. **Do not** treat the dry-run manifest as `STACK-BOUNDED.json`; when a real
   Rattle build + analyzer + executable checker + runtime exist, replace the
   null build/binary/certificate/proof fields from real artifacts and re-run
   schema/hash-chain checks.

---

## Honest gaps (dry-run, M1)

- No compiled Rattle binary, no real x86-64 ELF from the backend, no analyzer or
  verifier CLI; E1'/E2'/E3'/E4'-timing/E5'/E6'-configs/E7'-real-ELF/E8'/E9'/E10'
  and E11' handshake H-1..H-10 are blocked, not run.
- No runtime handshake preamble build (source edits exist unbuilt in
  `D:\rq1-work\runtime-handshake`); no H-1..H-10 execution, no tabletop mapping
  generated by the harness.
- No 40-image/800-mutant run; no 20-operator mutation script; toy mutation
  replay (§14 step 4) is also not implemented here.
- No timing/statistics, no HWM observer, no external baselines (aiT,
  CompCert/QCC/SAC, `-fstack-usage`, `.stack_sizes`, cargo-call-stack), no
  human-reader study.
- Cert rows cover the prototype's synthetic ELF fixtures only. Known prototype
  interpretations remain (A3 deletes witness rather than patching code bytes;
  A14 uses 65,537 not 10^6 entries; A12 register-indirect alias omission not
  rejected by `V`, assigned to `L2.dyn`/`Cover`; A32 rehashed old cert hits
  `decode_overrun`; A29 `unsupported_rsp`; guard recognition only
  `cmp rsp,r15`; dynamic stage-L1 limited to literal/rodata_const).
- `753 declarations / 15 modules` is a captured `work-thm1wire` check output
  (2026-12-24) parsed from `eval/artifacts/toy_check_753.txt`; antt was not
  re-invoked. `STACK-BOUNDED.md` in the main repo shows the current 1915/41 state
  (2026-12-30); this harness uses the captured 753/15 check output as instructed.
- `stack_bounded` is schema-shaped dry-run data: `binary` null, budget fields
  null/unmeasured, `has_res_status: unproved` for arbitrary `K` (proved for
  `K_toy` only), `keep_b_link: false`, residual `stack_overflow`
  `OPEN_PENDING_HAS_RES`; it is not an E12' artifact result.
