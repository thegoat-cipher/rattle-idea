# cert-checker analyzer jump-table CFG edges + explicit matched-restore probes (2026-12-26)

Working copy: `D:\rq1-work\work-checker4\prototype\cert-checker`
Private copy only. Nothing under `C:\Users\Avi\Documents\Default Project`, `D:\rq1-work\work-checker3`, or any `.antt` file was modified. No antt tool was run.

## Result

- Test count before: **113** (113 passed)
- Test count after: **125** (125 passed, 0 failed, 0 errors)
- New test file: `tests/test_analyzer_jumptable_probes.py` with **12** test methods (net +12).

Exact unittest tail (`python -m unittest discover -s tests -v`, exit 0; `tests/last_run.txt` updated with this output):

```text
----------------------------------------------------------------------
Ran 125 tests in 0.342s

OK
```

(Time varies per run; `unittest` in Python 3.13 emits the blank line before `OK`.)

## Files changed

- `certcheck/analyzer.py`
- `certcheck/checker.py`
- `tests/test_analyzer_jumptable_probes.py` (new)
- `README.md` (test count/layout, analyzer jump-table note, explicit probe rule, work-checker4 run path)
- `tests/last_run.txt` (refreshed verbose output; previously stale 97-test run)

## Rules added (precise semantics)

### 1. Analyzer: intra-function jump-table CFG successor synthesis (`certcheck/analyzer.py`)

`_func_successors(ins, pc_index, ninstr, starts, f, instrs, elf, entries_map)` now matches the checker's `JmpInd mem_rip` rules:

- For `JmpInd` with `mem_kind == "mem_rip"`: `slot = pc + length + rip_disp`, `val = _ro_pointer(elf, slot)` (8-byte read from a PF_W-clear PT_LOAD, RELATIVE addend preferred over raw bytes).
- `val is None` (writable/unreadable slot): **no edge** (unchanged `[]`); validation still raises `unsupported_indirect` conservatively in `_resolve_indirect`.
- `val in entries_map` (certified function entry, including the same entry): **no intra-function edge**; treated as external tail jump, validated separately (exact depth, depth 0 in analyzer's `JmpInd` validation).
- `entry <= val < entry + size` and `val in starts`: **intra-function edge `[val]`**. The pc's `targets` list from `_resolve_indirect` is `[fs.mir_id]` (containing function id), matching the checker requirement `mid in tlist`. Dataflow phase 1/2 now propagates state across this edge; emitted `PcEntry` claims at `val` contain the `jmp` out-state.
- `entry <= val < entry + size` but `val not in starts` (mid-instruction pointer): `AnalyzerFailure("target_closure", ...)`.
- `val` outside the function and not an entry: `AnalyzerFailure("target_closure", ...)`.
- In `_resolve_indirect`, a readable `mem_rip` pointer value that is neither an entry nor an in-function instruction start now fails `target_closure` (was `unsupported_indirect`), matching the checker's `target_closure` for `call/jmp [rip+slot]` values that match no target.
- Non-`mem_rip` `JmpInd` (`reg`, `mem_stack`, `mem_other`) behaviour is unchanged (`[]`).
- `_incoming_targets` already included resolved `jmp [rip+slot]` in-range targets, so the shared `_match_frame_restore` now also refuses a matched restore whose `(lea, mov]` interval is entered by a resolved jump-table edge; analyzer fails `unsupported_dynamic`, checker fails `unsupported_rsp` (tested).

### 2. Checker + analyzer: explicit probe witnesses for matched frame-restore drops

Shared helper in `certcheck/checker.py`:

```python
def _static_drop_amount(ins, restores, dyn_map=None) -> int:
    # SubRspImm -> imm; LeaRsp -> -imm;
    # NonConstRsp matched mov rsp,reg restore (no DynEntry on pc) -> -(disp)
    # everything else -> 0
```

- `_check_probes` explicit scan now requires a `ProbeWitness` at any pc where `_static_drop_amount(ins, st.restores, st.dyn_map) >= 4096`. This adds matched `mov rsp,reg` restores whose shared-matcher delta `-disp >= 4096` (both `base="rsp"` and `base="rbp"`, matching the P2 window delta `-disp`) to the existing `SubRspImm >= 4096` / `LeaRsp <= -4096` lowering set. A `DynEntry` on the same pc keeps precedence: dynamic lowering, so no static probe is required there.
- `_check_probe_witness` accepts `drop_pc` on a `NonConstRsp` matched restore (when no `DynEntry` covers it) with `drop_amt = -(rest[1])`; positive lowering / touch-list ordering / depth-implied `ks` / 4096 gap rules / predecessor avoidance are unchanged. `probe_unexpected` detail now reads `SubRspImm/LeaRsp/matched-restore lowering`; a witness on an unmatched or DynEntry-covered `NonConstRsp` rejects `probe_unexpected`.
- Analyzer explicit probe synthesis now calls `_static_drop_amount(ins, restores)` for every instruction, so it synthesizes `ProbeWitness` entries for matched frame-restore drops >= 4096 from consecutive preceding rsp-based stack stores exactly as for `SubRspImm` / `LeaRsp`.
- P2 window rules are unchanged and still run before P3: an unguarded matched restore with drop > `RESERVE` (4112) rejects `window_exceeded` under both `claim` and `explicit` (even if a probe witness is present or omitted); a guarded test-first-restore frame resets `s := 0` at the checked `mov rsp,reg` and then requires the explicit witness, accepting with `w_max == 0` when the witness is present.

No invariant was loosened: both changes either synthesize evidence the checker already knew how to verify or add a strictly stronger explicit-policy requirement.

### 3. Analyzer/checker agreement demonstrated by the new tests

`TestAnalyzerJumpTable` (7 tests):
- single intra-function raw-slot jump-table edge propagates depth-16 state to the target pc, checker accepts, and a tampered target claim `(0,0)` rejects `interval_inconsistent`;
- two in-range jump-table edges in one function (both targets propagated);
- RELATIVE-addend (RELA) jump-table slot accepted;
- out-of-range pointer (`MAIN+0x4000`) and mid-instruction pointer (`MAIN+12`) both fail analyzer `target_closure` and checker `target_closure`;
- external-entry pointer at depth 16 fails analyzer/checker `tail_call`; depth-0 external tail jump through the same slot accepts;
- jump-table target inside a matched restore's `(lea, mov]` interval blocks the matcher: analyzer `unsupported_dynamic`, checker `unsupported_rsp`;
- pointer slot in writable PT_LOAD: analyzer `unsupported_indirect`; checker manual certificate applies well-formedness only and adds no edge (existing checker semantics preserved).

`TestExplicitMatchedRestoreProbes` (5 tests):
- guarded rsp-based matched restore drop 8192 with touch at 4096: analyzer explicit emits `drop_pc=MAIN+21, touch_pcs=[MAIN+13], ks=[4096]`, checker explicit accepts `w_max=0`, checker claim rejects `probe_unexpected`, claim analyzer emits no probes and claim check accepts;
- same guarded frame without preceding touch store: analyzer explicit fails `probe`, claim cert check accepts, explicit check rejects `probe_missing` at the restore pc;
- unguarded matched restore drop 8192: analyzer explicit emits witness, checker rejects `window_exceeded` under both policies and also when probes are stripped (P2 precedes P3);
- rbp-based matched restore (`lea rbp,[rsp-8]; lea rax,[rbp-0x2000]; guard rax; touch; mov rsp,rax; lea rsp,[rbp+8]; ret`): analyzer explicit emits witness, `frame_bound=8200`, checker explicit accepts `w_max=0`;
- touch at 2048 with drop 8192: analyzer explicit fails `probe` (gap 6144), manual certificate with witness `ks=[2048]` rejects `probe_gap`.

## Required eval updates (`prototype/eval/eval/run_eval.py`, NOT edited)

Observed in `C:\Users\Avi\Documents\Default Project\prototype\eval\eval\run_eval.py` (current checkout still has the older 97-test literal, not 113):

- Line 6 docstring: `* prototype/cert-checker -- 97-test suite, ...` -> `* prototype/cert-checker -- 125-test suite, ...`
- Line 446:
  `expected = "Ran 97 tests, OK (exit 0)"`
  -> `expected = "Ran 125 tests, OK (exit 0)"`
- Line 450:
  `expected, actual, "pass" if (ok and n == 97) else "fail", artifact_hash,`
  -> `expected, actual, "pass" if (ok and n == 125) else "fail", artifact_hash,`

(If a staged eval copy already carries the 113-test literal from the previous round, replace 113 with 125 in those same three places.)

`E7-SUITE` computes `tests_hash = sha256_file(test_certcheck.py)` at runtime; `tests/test_certcheck.py` was **not** modified this round, so that hash is unchanged. The new file `tests/test_analyzer_jumptable_probes.py` is picked up by `python -m unittest discover -s tests`; the eval row description/hash references only `test_certcheck.py`, so no hardcoded hash or manifest edit is required beyond the count literals above.

## Remaining gaps / notes

- Jump-table synthesis covers only the concrete single-value `jmp [rip+slot]` form the checker/decoder supports; indexed jump-table loads (`jmp [rip+index*8+disp]`) remain outside the decoder subset, and `PcEntry.targets` still carries function ids, not target addresses. Hints remain function-id lists and do not synthesize pc edges.
- For writable/unreadable `jmp [rip+slot]` slots, the checker continues to accept the certificate on well-formedness only (no edge, closure rests on L2/dyn), while the analyzer remains conservative and refuses (`unsupported_indirect`). No certificate-supplied address witness exists to close that split.
- Explicit matched-restore probe gaps use the static `-disp` delta (like P2), not the absolute current depth; analyzer probe collection only gathers rsp-based consecutive touch stores (the checker witness can validate rbp-based touches if a certificate supplies them).
- No optional widening/provenance changes were made this round. Existing notes still stand: analyzer widening after 64 updates is crude (`rsp_hi -> MAX_PHI`, unstable rbp -> `[0, MAX_PHI]`); register-indirect provenance (`prov`) is a linear last-write map without invalidation on later writes (left unchanged to avoid destabilizing); saved stack pointers reloaded from memory (`mov reg,[slot]; mov rsp,reg`) and `mov reg,rsp` copies are not matched restores; `LeaStackAddr`-derived memory accesses are not tracked as stack accesses; `ud2`/`syscall` remain runtime-only `unsupported_instr`; other x87/MMX/unknown SSE/AVX/`leave`/`ret imm16`/far/string/loop forms remain rejected.
