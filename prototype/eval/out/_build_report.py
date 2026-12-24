import hashlib, json, pathlib

root = pathlib.Path(r"D:\rq1-work\work-eval")
log = (root / "out" / "run_eval.log").read_text(encoding="utf-8")
manifest = json.loads((root / "out" / "manifest.json").read_text(encoding="utf-8"))
manifest_lines = (root / "out" / "manifest.json").read_text(encoding="utf-8").splitlines()
sample_head = "\n".join(manifest_lines[:78])
yaml_lines = (root / "out" / "manifest.yaml").read_text(encoding="utf-8").splitlines()
yaml_head = "\n".join(yaml_lines[:24])
results = json.loads((root / "out" / "results.json").read_text(encoding="utf-8"))

def h(rel, n=16):
    p = root / rel
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "missing"

def sz(rel):
    p = root / rel
    return p.stat().st_size if p.exists() else 0

# counts table rows
import collections
c = collections.Counter((r["experiment"], r["status"]) for r in results["rows"])
exp_rows = []
for e in ["E1'", "E2'", "E3'", "E4'", "E5'", "E6'", "E7'", "E7'/E11'", "E8'", "E9'", "E10'", "E11'", "E12'"]:
    exp_rows.append(f"| {e} | {c.get((e,'pass'),0)} | {c.get((e,'fail'),0)} | {c.get((e,'blocked'),0)} |")
exp_table = "\n".join(exp_rows)

files_table = "\n".join([
    f"| `eval/run_eval.py` | {sz('eval/run_eval.py')} | `{h('eval/run_eval.py')}…` | runner: budget/cert/toy rows + blocked rows + manifest determinism check |",
    f"| `eval/make_manifest.py` | {sz('eval/make_manifest.py')} | `{h('eval/make_manifest.py')}…` | manifest generator (JSON/YAML) + `--verify` schema checker |",
    f"| `eval/README.md` | {sz('eval/README.md')} | `{h('eval/README.md')}…` | run commands, pass/fail/blocked interpretation, schema, integration, gaps |",
    f"| `eval/preregistration.tsv` | {sz('eval/preregistration.tsv')} | `{h('eval/preregistration.tsv')}…` | static A1–A32 expected verdict tokens + test methods |",
    f"| `eval/preregistration_positive.tsv` | {sz('eval/preregistration_positive.tsv')} | `{h('eval/preregistration_positive.tsv')}…` | static P1–P16 expected tokens + test methods |",
    f"| `eval/artifacts/toy_check_753.txt` | {sz('eval/artifacts/toy_check_753.txt')} | `{h('eval/artifacts/toy_check_753.txt')}…` | captured `work-thm1wire` AnTT check output (753 decls / 15 modules); not re-run |",
    "| `eval/artifacts/toy_library/*.antt` | 15 files | tree `08350dd43c879a3f…` | copy of `work-thm1wire/logic/stack/src` toy library (for hashing) |",
    f"| `out/results.json` | {sz('out/results.json')} | `{h('out/results.json')}…` | 125 row records |",
    f"| `out/run_eval.log` | {sz('out/run_eval.log')} | `{h('out/run_eval.log')}…` | exact run stdout/stderr (135 lines) |",
    f"| `out/manifest.json` | {sz('out/manifest.json')} | `{h('out/manifest.json')}…` | canonical run manifest, schema-verified |",
    f"| `out/manifest.yaml` | {sz('out/manifest.yaml')} | `{h('out/manifest.yaml')}…` | same data, stdlib YAML emission |",
    "| `prototype/budget/**`, `prototype/cert-checker/**` | copied | package tree `f027bfd46e18…` / `489eadf26920…` | unmodified copies of main-repo prototypes (self-contained run) |",
])

# counts in manifest tool hashes
mp = manifest["tools"]["preregistration"]
report = f"""# Evaluation harness skeleton (E1'–E12', dry-run M1) — report (2026-12-24)

Status: harness delivered in `D:\\rq1-work\\work-eval\\eval\\` and executed (dry-run, M1).
`D:\\rq1-work\\rattle-src\\rattle` and the main repo were **not edited** except writing this one
report; `cipher-portfolio/` untouched; nothing committed or pushed; **no `antt` run** by this
harness (the 753-declaration / 15-module check output is parsed from a captured log copied
from `D:\\rq1-work\\work-thm1wire`). All rows are labelled **dry-run**; they are harness-shape
checks, **not paper evaluation results**. M1 is not green: arbitrary-`K` `HasRes`, concrete
`Program`/`InToy`, `L2Sim` inhabitation, `FairMIR`↔`IsFair`, replay hypotheses, the `Allow`
model instance and `Keep_BE` link remain open; `has_res` is proved for `K_toy` only.

Command run (from `D:\\rq1-work\\work-eval`):

```powershell
python eval/run_eval.py --root . > out\\run_eval.log 2>&1
# exit 0; then:
python eval/make_manifest.py --verify out/manifest.json
# manifest OK: 125 rows (69 pass, 0 fail, 56 blocked); residual_channels=8; stack_overflow=OPEN_PENDING_HAS_RES
```

Two consecutive full runs produced byte-identical `out/results.json` and
`out/manifest.json` (no timings or timestamps are recorded).

## 1. Files created (all under `D:\\rq1-work\\work-eval`)

| Path | Bytes | SHA-256 (prefix) | Role |
|---|---:|---|---|
{files_table}

`out/_stats.py` and `out/_build_report.py` are scratch helpers used to prepare this report
(not part of the harness; safe to delete). `out/manifest.json` / `out/manifest.yaml` are
samples of the generated run manifest.

## 2. What rows run vs blocked — 125 rows: 69 pass, 0 fail, 56 blocked

### 2.1 Per-experiment counts

| Experiment | pass | fail | blocked |
|---|---:|---:|---:|
{exp_table}
| **Total** | **69** | **0** | **56** |

### 2.2 Executed rows (all dry-run, all pass)

- **Proof artifact / toy declaration rows (3):** `E4-TOY-CHECK-753`,
  `E4-TOY-PER-MODULE`, `E6-TOY-DECL` — parse `eval/artifacts/toy_check_753.txt`:
  `RattleStack`: 15 modules, 753 declarations admitted, 0 not, 0 rejected, 0 holes;
  per-module `Allow 6, Check 111, HasRes 89, L2Sim 54, L3 50, Lib 0, Replay 79,
  ResJudge 4, StackMachine 72, Term 70, Theorem1 16, Theorem1Closed 14, Theorem1L3 7,
  Toy 124, Witness 57` (sum 753). `E6-TOY-DECL` is explicitly labelled dry-run shape
  only, **not an E6' result**.
- **Budget prototype rows (17 + 1 manifest):** `E4-PHI-HASH` (toy canonical table and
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
  programs) — no compiled Rattle binary (only `antt.exe` under `D:\\rq1-work\\target`),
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
  edits in `D:\\rq1-work\\runtime-handshake` unbuilt); no compiled binary to attack;
  `Handshake_code`/`Handshake_ok` open.
- `E12-ARTIFACT` — full ≥172-image corpus, container digest, two clean builds / second
  machine, `make repro < 2 h` and real build-output `STACK-BOUNDED.json` absent.

## 3. Exact run output

`out/run_eval.log` (135 lines; `python eval/run_eval.py --root . > out/run_eval.log 2>&1`,
exit 0):

```text
{log}```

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
{sample_head}
```

Sample head of `out/manifest.yaml` (same object):

```yaml
{yaml_head}
```

Full samples: `D:\\rq1-work\\work-eval\\out\\manifest.json` and
`D:\\rq1-work\\work-eval\\out\\manifest.yaml`; full rows in `out/results.json`.

## 5. Integration notes

1. **Preferred placement: repo-root `eval/`** (matches `evaluation-plan.md` §9.3
   paths). Copy `D:\\rq1-work\\work-eval\\eval\\` → `<repo>\\eval\\`. The main repo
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
- **No runtime handshake:** preamble edits in `D:\\rq1-work\\runtime-handshake` are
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
"""

out = pathlib.Path(r"C:\Users\Avi\Documents\Default Project\research\eval-harness-2026-12-24.md")
out.write_text(report, encoding="utf-8", newline="\n")
print("wrote", out, out.stat().st_size, "bytes")
