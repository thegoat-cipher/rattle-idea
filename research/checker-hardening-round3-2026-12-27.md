# report-checker13 — 2026-12-27 (round 3: hardening / differential / coverage)

Subagent work-checker13. Private copy: `D:\rq1-work\work-checker13` (clean copy of
the cert-checker root at HEAD `f529373`: `certcheck/`, `tests/`, `README.md`).
No commits, no pushes, no edits outside this copy. `certcheck/` was NOT modified.

## Verification

- Command: `cd D:\rq1-work\work-checker13; python -m unittest discover -s tests`
- Exit code 0; run twice back-to-back, identical results.
- Exact final output tail (captured to UTF-8 files `cc13_run1.txt` / `cc13_run2.txt`):

```
----------------------------------------------------------------------
Ran 348 tests in 6.756s

OK
```

(second run: `Ran 348 tests in 6.721s` + `OK`)

- Count: **348 tests, OK** = 335 existing (unchanged) + 13 new
  (`tests/test_hardening_round3.py`).
- `tests/test_certcheck.py` untouched; sha256 unchanged:
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`.
- No soundness bug was found; no `certcheck/` semantics or source changed
  (contract item 4: nothing to fix).

## Files changed / new (relative to `D:\rq1-work\work-checker13`)

| File | Status | Size | sha256 |
|---|---|---|---|
| `tests/test_hardening_round3.py` | **new** (13 tests) | 37046 B | `923c5bdd75bb9d5916a4401e3bfcbce2fef696379d633fa9d3db530b03fa2a35` |
| `tests/test_certcheck.py` | untouched | 44482 B | `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035` |
| everything else (`certcheck/*.py`, other `tests/*`, fixtures, README) | untouched | — | — |

## Per-file summary

### `tests/test_hardening_round3.py` (new, 13 tests, ~4.4 s of the 6.75 s suite)

Self-contained module (imports only stdlib + existing `tests/elfbuild.py`,
`tests/fixtures.py` helpers + `certcheck` public API; no external deps). Four
test classes:

1. **`TestRandomizedDifferential` (4 tests)** — fixed-seed `random.Random`
   straight-line x86-64 stack-discipline generators:
   - `gen_structured` (160 samples, seed `0x51C0FFEE`): random prologue
     (`push rbp` / `mov rbp,rsp` / `sub rsp,imm` with frame 0..128), 2..7 random
     body ops, random epilogue (`leave`, `add rsp`+`pop rbp`, matched-shape
     `mov rsp,rbp` or unmatched, `ret`). Body alphabet: balanced `push/pop`
     regs, `sub/add rsp` imm 8/16/24, `lea reg,[rsp/rbp+disp8/32]`,
     `mov [rsp/rbp+disp],reg`, `mov reg,[rsp/rbp+disp]`, `mov reg,rsp/rbp`
     copies, `leave`, `call rel32` (to a leaf `ret` at `LEAF`), `ret`, neutral
     `shld`/`shrd`/`movbe`/`crc32`/`lfence`/`mfence`/`sfence`/multi-byte
     `nop`/`endbr64`/`66 90`.
   - `gen_random` (100 samples, seed `0xBADF00D5`): unstructured 3..10-instruction
     sequences from the same alphabet (mostly rejects; exercises every reject
     path).
   - Per sample: analyzer+checker never raise an uncaught exception;
     analyzer output is byte- and object-deterministic across two runs;
     `check(claim)` / `check(explicit)` are deterministic; `policy_report`
     agrees with `check` for both policies; with no probes `claim` and
     `explicit` verdicts identical, with probes `claim` is never accepted;
     every accepted cert re-verifies and (since probes are empty) also accepts
     under `explicit`; an independently recomputed conservative stack bound
     (`required_bound`, using `decode_region` metadata and exact depth/rbp
     tracking, bailing out to `None` on unmodeled shapes) is `<=` the emitted
     `frame_bound`; and tampering `frame_bound` down to `req - 1` is rejected
     with `frame_bound` or `interval_domain`. Non-vacuous thresholds asserted
     (>= 60 accepted, >= 60 bound-checked; unstructured >= 1 accepted).
   - `test_single_byte_mutations_never_false_accept`: 10 accepted structured
     programs × 2 random single-bit flips (seed `0x4D07A7E5`, 20 mutants):
     either `AnalyzerFailure` or a cert that goes through the full pipeline
     property check; any accepted mutant re-verifies under `check()` and its
     `frame_bound` still dominates the independent bound.
   - `test_explicit_probe_policy_on_random_probe_program`: probe-drop program
     (`mov [rsp-4096],rdi; sub rsp,4096; add rsp,4096; ret`): `claim` analyzer
     emits no probes → accepts claim, rejects `explicit` with `probe_missing`;
     `explicit` analyzer emits witness `drop_pc=MAIN+8`, `touch_pcs=[MAIN]`,
     `ks=[4096]`, `frame_bound=4104` → accepts explicit, rejects claim with
     `probe_unexpected`; byte-deterministic across two explicit runs.

2. **`TestOutOfFrameBounds` (4 tests)**:
   - `test_out_of_frame_accesses_bound_and_tamper`: 8 hand-built programs with
     negative displacements / below-r15 accesses: `[rsp-0x200]` load+store
     (req 520), unaligned `[rsp-0x101]` (265), `[rbp-0x100]` inside a
     `push rbp; mov rbp,rsp; …; leave` frame (272), `sub rsp,0x40` +
     `[rsp-0x100]` (328), `movbe rax,[rsp-0x200]` (520), `clflush [rsp-0x200]`
     (513), `shld qword [rsp-0x200],rdx,3` (520), `crc32 rax,[rsp-0x200]`
     (520). For each: independent `req` equals expected value, emitted
     `phi >= req`, policy pipeline properties hold, tampered `frame_bound =
     req - 1` is rejected with `frame_bound`/`interval_domain`.
   - `test_above_entry_store_rejected`: `mov [rsp],rax`, `mov [rsp+8],rdi`
     (non-callee-saved), `mov [rsp+0x20],rax` all fail analyzer
     `access_above_entry`.
   - `test_red_zone_with_call_rejected`: `mov [rsp-0x10],rax; call leaf; ret`
     fails analyzer `red_zone_call`.
   - `test_random_large_disp_negative_accesses`: 30 seeded samples, `disp` in
     −{8,33,64,255,256,511,1024,4095,4096,4097}, store+load pair: exact
     `frame_bound == |disp| + 8`, accepted under both `claim` and `explicit`.

3. **`TestRejectCodeAudit` (3 tests)**:
   - `test_codes_unique_and_reject_validates_unknown`: `CODES` has 52 unique
     lowercase strings; `Reject("not_a_frozen_code")` raises `ValueError`.
   - `test_every_code_has_raise_site_or_is_reserved`: AST-scans
     `certcheck/*.py` (excluding `errors.py`) for first-argument string
     literals of calls named `Reject`, `AnalyzerFailure`, `DecodeError`,
     `reject`; asserts every `CODES` entry is found or in `RESERVED_CODES`
     (currently empty), no reserved entry has a raise site, and any raise-site
     literal outside `CODES` is in the documented `ANALYZER_ONLY_CLASSES`
     (`elf`, `interval`, `probe`, `root`, `unsupported_dynamic`,
     `unsupported_indirect`). Result: **52/52 frozen codes have a literal raise
     site; 0 dead, 0 reserved** (see audit below).
   - `test_decode_error_codes_reach_analyzer_and_checker_verdicts`: byte `06`
     and `48 8b 04 c4` (`mov rax,[rsp+rax*8]`) raise `DecodeError` `decode` /
     `unsupported_operand`, propagate to `AnalyzerFailure` with the same
     class, and a hand-built minimal certificate for each yields the same
     reject code from `check()` (`decode` / `unsupported_operand`).

4. **`TestCliRoundTripHardening` (2 tests)** — CLI subprocess round trips on the
   current 11-function `tests/fixtures_elf/rattle_shapes_pie.elf` fixture:
   - `test_cli_roundtrip_both_policies_and_byte_determinism`: for both `claim`
     and `explicit`: `emit --policy` run twice into two dirs → exit 0, status
     `verified`, cert bytes and manifest bytes byte-identical across runs;
     manifest strict-parsed (`format`, `policy`, `status`, image sha/size,
     certificate sha/size, function ids `0..10`, requested policy accepted,
     other policy `probe_missing` / `probe_unexpected`); `verify --policy` exit
     0 accepted true with both-policy report; `verify-manifest --cert` exit 0
     `{"ok": true, "problems": []}`.
   - `test_cli_tamper_single_byte_detected`: flip one bit at `len//2` of
     (1) cert file → `verify` exit 1 rejected, `verify-manifest --cert` exit 1
     with `certificate sha256/size differs`; (2) manifest file →
     `verify-manifest` exit 1 `ok=false`; (3) ELF copy → `verify` exit 1
     rejected, `verify-manifest` exit 1 with `image sha256/size differs`.

   **Existing coverage note**: `tests/test_tooling.py::TestEmitCli` already
   covered `emit → verify → verify-manifest` for `claim` and `explicit`,
   cross-policy direction, missing `--cert`, semantic manifest tamper
   (`policy_report...w_max`), malformed manifest, and exit codes 0/1/2. What
   was missing — and is added here — is (a) raw manifest/cert byte
   determinism across two independent CLI emits, (b) single-byte raw tamper of
   the certificate/manifest/ELF through the CLI (`verify` and
   `verify-manifest`), and (c) full manifest field assertions on the 11-id
   fixture for both policies.

## CODES audit (`certcheck/errors.py`, 52 codes)

Static AST audit of raise sites (`Reject` / `AnalyzerFailure` / `DecodeError` /
`reject` first string argument) across `certcheck/`:

- **All 52 frozen codes are raised somewhere in `certcheck/`**. `RESERVED_CODES`
  is empty; none are dead or legacy.
- `decode` and `unsupported_operand` are raised only in `certcheck/decode.py`
  via `DecodeError` (not `Reject`); both propagate through `decode_region` into
  checker verdicts (`decode` / `unsupported_operand`) and into analyzer
  `AnalyzerFailure(cls=...)`; runtime reachability is asserted by
  `test_decode_error_codes_reach_analyzer_and_checker_verdicts`.
- Codes with raise sites in `analyzer.py` (in addition to checker):
  `resource_limit`, `decode_mid`, `target_unknown`, `target_closure`,
  `rsp_underflow`, `rsp_not_exact`, `align`, `access_above_entry`,
  `fp_unknown`, `red_zone_call`, `ret_offset`, `tail_call`,
  `indexed_stack_access`, `stack_ptr_escape`.
- Non-frozen `AnalyzerFailure` classes (untrusted-analyzer diagnostics, never a
  checker `Verdict` code; carried in manifest `failure.class`): `elf`,
  `interval`, `probe`, `root`, `unsupported_dynamic`, `unsupported_indirect`.
  The audit test pins this set so any new unclassified literal fails the test.

| Code | Raise site file(s) |
|---|---|
| malformed | canonical.py, checker.py, tooling.py |
| noncanonical | checker.py |
| version | checker.py |
| resource_limit | analyzer.py, canonical.py, checker.py |
| hash_mismatch | checker.py |
| budget_mismatch | checker.py |
| elf_header | elf.py |
| elf_bounds | checker.py, elf.py |
| interp | elf.py |
| dynamic_needed | elf.py |
| init_code | elf.py |
| ifunc | elf.py |
| writable_text | elf.py |
| decode | decode.py (DecodeError; propagated) |
| unsupported_instr | checker.py, decode.py |
| unsupported_rsp | checker.py |
| decode_mid | analyzer.py, checker.py |
| decode_overrun | checker.py, decode.py |
| missing_pc | checker.py |
| extra_pc | checker.py |
| duplicate_id | checker.py |
| unsorted_id | checker.py |
| entry_unknown | checker.py |
| target_unknown | analyzer.py, checker.py |
| indirect_empty | checker.py |
| target_set | checker.py |
| target_closure | analyzer.py, checker.py |
| missing_pc_invariant | checker.py |
| interval_domain | checker.py |
| interval_inconsistent | checker.py |
| rsp_underflow | analyzer.py, checker.py |
| interval_overflow | checker.py |
| rsp_not_exact | analyzer.py, checker.py |
| align | analyzer.py, checker.py |
| frame_bound | checker.py |
| access_above_entry | analyzer.py, checker.py |
| fp_unknown | analyzer.py, checker.py |
| red_zone_call | analyzer.py, checker.py |
| ret_offset | analyzer.py, checker.py |
| tail_call | analyzer.py, checker.py |
| unsupported_operand | decode.py (DecodeError; propagated) |
| probe_missing | checker.py |
| probe_unexpected | checker.py |
| probe_order | checker.py |
| probe_gap | checker.py |
| probe_predecessor | checker.py |
| window_exceeded | checker.py |
| dynamic_uncovered | checker.py |
| dynamic_witness | checker.py |
| tls_charge | checker.py |
| indexed_stack_access | analyzer.py, checker.py |
| stack_ptr_escape | analyzer.py, checker.py |

## Demonstrated bugs found

**None.** No soundness bug was demonstrated, so `certcheck/` was left
byte-identical. Evidence from the differential suite across 260 generated
programs + 20 mutants + targeted out-of-frame cases:

- emitted `frame_bound` was always `>=` the independently recomputed
  conservative bound (never a too-small frame claim); lowering any accepted
  cert's `frame_bound` to `req - 1` was always rejected
  (`frame_bound`/`interval_domain`);
- every accepted certificate re-verified deterministically under `check()` and
  agreed with `policy_report` under both policies; no accepted claim-policy
  cert carried probes or failed `explicit` when probe-free;
- analyzer emission was byte- and object-deterministic across repeated runs;
- single-byte program mutations never produced a cert that passed `check()`
  wrongly (any accepted mutant re-verified through the full property set);
- red-zone-with-call, above-entry store, `decode`, and `unsupported_operand`
  paths reject as documented.

Observed (by-design, not a soundness bug): the untrusted analyzer can emit a
certificate that the checker then refuses — e.g. a straight-line program whose
last instruction falls off the end of the function region emits a cert rejected
with `decode_overrun`, and a probe-drop program analyzed under `claim` is
rejected under `explicit` with `probe_missing`. The tooling wrapper records
these as `status="rejected"`, never `verified`; the differential tests assert
the checker (not analyzer success) is the arbiter.

## Remaining limits

- Randomized differential testing is bounded (fixed seeds, straight-line
  programs, <= 10 body instructions, two `mir_id`s: main + leaf `ret`),
  covers only the frozen decoder subset, and does not explore branches, loops,
  jump tables, indirect calls, matched `mov rsp,reg` restore shapes beyond the
  generator's `mov rsp,rbp` variant, lea-derived memory accesses,
  `indexed_stack_access`/`stack_ptr_escape`, or `DynEntry` dynamic forms —
  those remain covered by the targeted existing suites.
- `required_bound` is intentionally a simple independent walker: it returns
  `None` (skips the bound assertion) on branches, non-stack base registers,
  indexed operands, `NonConstRsp`/unmatched restores, rbp Top gaps, and
  `rbp`-relative accesses after `pop rbp`; it only asserts `phi >= req` (phi may
  legitimately be larger because of claimed interval hi), plus the downward
  tamper check.
- The CODES audit is static (AST literal raise sites), not a runtime proof that
  every one of the 52 codes is reachable from `check()` on some input; two
  `DecodeError`-only codes get a runtime reachability assertion, the rest are
  already exercised by the existing 335-test suite per prior rounds.
- CLI round-trip tests spawn subprocesses (~0.14 s each); the new module adds
  ~4.4 s, bringing the full suite from ~3.4 s to ~6.75 s.
- The fixture remains synthetic (11 certified functions + 6 probes); no real
  Rattle ELF is exercised in this round.
- `tests/last_run.txt` (stale from a previous round) and `README.md` were not
  updated.
