# Report — checker10 (work-checker10, B1 + B2)

Private copy: `D:\rq1-work\work-checker10\prototype\cert-checker` (no commits, no pushes).
Base: HEAD 66ca182 copy, 248/248 tests green. Final: **293 tests OK (248 existing + 45 new)**.

## Files changed / new (merge list)

| File | Status |
|---|---|
| `prototype/cert-checker/certcheck/decode.py` | modified |
| `prototype/cert-checker/certcheck/checker.py` | modified |
| `prototype/cert-checker/certcheck/analyzer.py` | modified |
| `prototype/cert-checker/certcheck/errors.py` | modified (2 new reject codes) |
| `prototype/cert-checker/tests/test_widen_and_forms.py` | **new** |
| `prototype/cert-checker/tests/test_certcheck.py` | **unchanged** |

`tests/test_certcheck.py` sha256 (unchanged, all new tests live in the new file):
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`

README.md was intentionally left untouched to avoid merge conflicts with the other subagent; see "README deltas" at the end.

## Per-file summary

### `certcheck/analyzer.py` (B1 + B2)
- **B1 bounded threshold widening**: removed the crude `rsp_hi -> MAX_PHI` / unstable-rbp `(0, MAX_PHI)` jump.
  New constants `WIDEN_AFTER = 64` and `_WIDEN_THRESHOLDS = (64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24, 1<<32, MAX_PHI)` with `_widen_up(v)` / `_widen_down(v)` / `_widen_state(cur, new)`.
  `updates[s]` now counts only real state changes and resets to 0 after each escalation. Only the component that grew is snapped (rsp hi upward; rbp lo downward and rbp hi upward, component-wise). Widening is still only an accelerator: the phase-2 completion pass still requires a post-fixpoint and the checker re-validates containment, so every emitted certificate is sound. A loop with stable depth converges to exact claims (no widening needed); a loop that grows depth per lap escalates to MAX_PHI and is rejected (`interval` for `sub rsp` growth, `rsp_not_exact` for `push` growth).
- **B2 shared-resolver rejections**: `_resolve_lea_accesses(instrs, incoming, lea_extra)` now collects `lea_extra["indexed"]` and `lea_extra["escaped_reads"]`; phase 3 raises `AnalyzerFailure("indexed_stack_access", ...)` / `AnalyzerFailure("stack_ptr_escape", ...)` at those PCs (before per-class validation).
- Docstring updated.

### `certcheck/checker.py` (B2, shared resolver)
- `_resolve_lea_accesses(instrs, incoming, extra=None)`: signature extended with optional `extra` dict (default `None` keeps all existing callers identical).
  - `extra["indexed"]`: PCs of memory operands carrying index metadata (`index_reg`/`sib_base_reg`) where either GPR holds active LeaStackAddr provenance (covers `[base+index*scale]`, `[index*scale+disp]` no-base SIB, and indexed push/pop/movbe/crc32).
  - `extra["escaped_reads"]`: after a stack-derived pointer (active provenance present) is stored to non-stack memory (Neutral write, or non-stack `pop r/m`), any later non-stack `Neutral` read (or non-stack `push r/m` read) in the same straight-line segment is marked; escape state resets at incoming targets, calls/jmps/rets and `leave` (same segment scope as provenance).
- `_check_function`: passes `lea_extra`, raises `Reject("indexed_stack_access", ...)` / `Reject("stack_ptr_escape", ...)` at the start of the per-PC loop. No existing accept/reject behaviour changed (all 248 existing tests pass).

### `certcheck/errors.py` (B2)
- Added two reject codes to `CODES`: `indexed_stack_access`, `stack_ptr_escape`. Nothing else changed.

### `certcheck/decode.py` (B2)
- **Indexed operand metadata**: new `Instr` fields `index_reg`, `scale`, `sib_base_reg` (appended at end; defaults None). `_modrm` computes them from SIB (`has_index` only; `scale` as 1/2/4/8). Indexed forms keep the frozen decode shape `base_reg=None`, `mem_kind=None`; `_index_kw()` plumbs the metadata through `_other_mem`, `_mem_load_to` fallback, indexed Push/Pop `mem_other` forms. Stack base + index still rejects `unsupported_operand` at decode (frozen).
- **`shld`/`shrd` (0F A4/A5/AC/AD)**: dest r/m read+write (flags clobbered), source reg read-only; 16/32/64-bit widths; dest rsp/rbp -> `NonConstRsp`/`OtherRbpWrite`; stack memory -> `StackOp` read+write; other memory -> `_other_mem` read+write; source rsp/rbp -> `unsupported_operand`; LOCK/F2/F3 -> `unsupported_instr`.
- **`movbe` (0F 38 F0/F1 non-VEX)**: pure byte-swapping move (no flags), same shape as `mov` via `_gpr_write` / `_mem_load_to` / `_mem_store_from`; 16/32/64-bit; reg-form source rsp/rbp -> `unsupported_operand`.
- **`crc32` (F2 0F 38 F0/F1)**: dest GPR written via `_gpr_write` (so rsp -> `NonConstRsp`, rbp -> `OtherRbpWrite`, other regs invalidate provenance), source read (`_mem_load_to` for memory, width 1/2/4/8; 16-bit source `66 F2 0F 38 F1` allowed by relaxing the `66`+`F2` gate only for `0F 38 F1`; `66`+`F0` rejected); register source rsp/rbp -> `unsupported_operand`; F3/F0 or other 0F 38 sub-opcodes -> `unsupported_instr`.
- Docstring updated. `enter` (C8) and `ret imm16` (C2) remain `unsupported_instr` (see rejected routes).

### `tests/test_widen_and_forms.py` (new, 45 tests)
Classes: `TestBoundedWidening` (7), `TestIndexedStackDerivedAccess` (8), `TestStackPtrEscape` (6), `TestShldShrd` (7), `TestMovbeCrc32` (11), `TestEnterRetImm16Frozen` (2), `TestRattleEndToEnd` (4) = 45. Test names:

- TestBoundedWidening: `test_widen_helpers_threshold_ladder`, `test_stable_push_pop_loop_accepts`, `test_stable_sub_add_loop_accepts`, `test_nested_balanced_loops_accept`, `test_loop_growing_sub_depth_rejected`, `test_loop_growing_push_depth_rejected`, `test_stable_loop_inside_rattle_leave_frame_accepts`
- TestIndexedStackDerivedAccess: `test_indexed_memory_decode_metadata`, `test_indexed_stack_derived_base_rejected`, `test_indexed_stack_derived_index_rejected`, `test_indexed_absolute_sib_stack_derived_index_rejected`, `test_indexed_push_pop_through_provenance_rejected`, `test_indexed_movbe_crc32_through_provenance_rejected`, `test_indexed_after_provenance_cleared_accepts`, `test_indexed_non_stack_operand_accepts`
- TestStackPtrEscape: `test_rip_store_then_load_after_escape_rejected`, `test_abs_store_then_load_after_escape_rejected`, `test_stack_slot_store_is_not_escape`, `test_read_before_escape_store_accepts`, `test_push_memory_read_after_escape_rejected`, `test_pop_memory_write_is_escape`
- TestShldShrd: `test_shld_shrd_decode_metadata`, `test_shld_shrd_stack_pointer_classes`, `test_shld_shrd_partial_rsp_and_rejections`, `test_shld_rsp_dest_rejected_dynamic`, `test_shld_rbp_dest_clears_rbp`, `test_shld_memory_bounds`, `test_shld_invalidates_lea_provenance`
- TestMovbeCrc32: `test_movbe_decode_metadata`, `test_movbe_stack_bounds`, `test_movbe_dest_rsp_rbp_classes`, `test_movbe_invalidates_provenance`, `test_movbe_decode_rejections`, `test_crc32_decode_metadata`, `test_crc32_stack_read_bounds_accepts`, `test_crc32_dest_rsp_rejected_dynamic`, `test_crc32_dest_rbp_writes_rbp`, `test_crc32_invalidates_provenance`, `test_crc32_decode_rejections`
- TestEnterRetImm16Frozen: `test_enter_and_ret_imm16_decoder_rejected`, `test_enter_and_ret_imm16_checker_analyzer_rejected`
- TestRattleEndToEnd: `test_rattle_leave_prologue_lea_end_to_end`, `test_rattle_spilled_restore_push_pop_rm_end_to_end`, `test_rattle_jump_table_leave_end_to_end`, `test_rattle_matched_restore_lea_end_to_end`

## Exact final test output tail

```
Ran 293 tests in 0.512s

OK
```

(Command: `python -m unittest discover -s tests` from `D:\rq1-work\work-checker10\prototype\cert-checker`; full verbose output was also captured to a temp UTF-8 file, not committed. Eval `run_eval.py` E7-SUITE must be refreshed to `Ran 293 tests, OK (exit 0)` / `n == 293`.)

## Rejected / unsound routes and exact reasons

- **`enter imm16, imm8` (C8) — kept `unsupported_instr`.** For `imm8 == 0` it is expressible as `push rbp; mov rbp,rsp; sub rsp,imm16`, but for `imm8 > 0` it also copies `imm8` frame pointers from `[rbp-8]..[rbp-8*imm8]` to `[rsp-8]..`, which a single `Instr` class cannot express without hidden multi-access semantics the checker never sees. Additionally the frozen tests require `c8000000` and `c8` to reject `unsupported_instr` (`tests/test_certcheck.py:690`, `tests/test_rbp_fallback_ops.py:320`), and no Rattle/backend path emits `enter`.
- **`ret imm16` (C2) — kept `unsupported_instr`.** Intraprocedurally `ret imm16` reads the return slot at depth 0 then leaves `rsp` at `entry_rsp + 8 + imm16`, i.e. depth `-(8+imm16)`; the certificate's non-negative depth domain and the `Ret` exit convention (`lo == hi == 0`, no post-state) cannot represent that post-state, and accepting it would loosen the stack-discipline model for the caller. Frozen tests (`tests/test_certcheck.py:691,724`) require `unsupported_instr`.
- **`[rsp/rbp + index*scale]`** — still rejected at decode as `unsupported_operand` (frozen tests; index value unbounded relative to the frame).
- **Unknown 64-bit pointer arithmetic on a provenance register** (e.g. `add rax,rcx`, 32-bit writes, `imul`, `xor`) — frozen behaviour kept: provenance ends and the subsequent `[rax]` access is non-stack/unchecked (`test_pointer_arith.py::test_unknown_arithmetic_on_provenance_reg_ends_it` requires accept). Not tightened; documented as a remaining limit. `shld/shrd/movbe/crc32` writing the provenance register follow the same rule (invalidate, never invent adjustment metadata).
- **32/16/8-bit register writes** are not treated as carrying stack pointers (existing assumption; no exact-adjustment metadata).
- **`crc32`/`movbe`/`shld`/`shrd` flag effects**: shld/shrd clobber flags, movbe/crc32 do not; flags are not dataflow-tracked (only structural `Guard`→adjacent `Jcc`), so this cannot alter guard/window reasoning. `shld/shrd` with rsp/rbp source rejected (`unsupported_operand`); rsp/rbp destination becomes `NonConstRsp`/`OtherRbpWrite` (no addition to the matched-restore forms).

## Remaining limits

- Escape tracking is straight-line-segment scoped (like LeaStackAddr provenance): it resets at incoming branch targets, calls, jmp/ret and `leave`. A stack-derived pointer stored to non-stack memory and reloaded after a call/branch is not caught by this rule.
- Non-indexed `push qword [reg]` through a provenance register (not stack-based, not indexed) is still treated as non-stack Neutral (frozen Pop analogue `pop qword [rax]` must stay `unsupported_dynamic` per `test_leave_ripmem.py::test_pop_memory_aborts_spilled_restore_match`).
- Storing `rsp`/`rbp` itself (not a lea-derived GPR) to non-stack memory is not treated as an escape (existing `mov [mem], rsp/rbp` Neutral semantics unchanged).
- Provenance/escape is intra-block; memory never carries provenance across calls or through spilled absolute slots by design.
- Checker P2 window pass still accumulates `call` depth around loops (a loop containing `call rel32` at stable depth is rejected `window_exceeded` by the checker; pre-existing, not changed).
- Threshold widening only accelerates dataflow; it does not add new accepted loop shapes beyond what an exact fixpoint already accepts.

## README deltas (not applied; for orchestrator if wanted)

- Test count: 248 → 293; remove "248 cases total".
- Table: add `0F A4/A5/AC/AD` shld/shrd, `0F 38 F0/F1` movbe, `F2 0F 38 F0/F1` crc32 rows; note `66 F2 0F 38 F1` allowed; indexed operands now carry `index_reg`/`scale`/`sib_base_reg` (still `base_reg=None`).
- Lea-provenance section: indexed stack-derived accesses reject `indexed_stack_access`; non-stack reads after escape store reject `stack_ptr_escape`.
- Rejection codes: add `indexed_stack_access`, `stack_ptr_escape`; `enter`/`ret imm16` still rejected with reasons above.
- Widen note: replace "widening after 64 updates ... to MAX_PHI" with the threshold ladder description.
