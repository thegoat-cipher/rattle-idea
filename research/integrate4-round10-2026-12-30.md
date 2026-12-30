# Integration report — red-team round 10 onto round-10 tree — 2026-12-30

Workdir: `D:\rq1-work\work-integrate4` (copy of repo `prototype/cert-checker` at HEAD `ec4b9d5`, 751 tests)
Red-team source: `D:\rq1-work\work-redteam-round10` (708-test baseline `7b53bb8` + RT10-1..RT10-9, 22 tests)
Repo untouched; no commit/push.

## Result

- Baseline copy in work-integrate4: **751 tests OK**.
- After integration: **773 tests OK** (751 + 22 red-team tests).
- `tests/test_redteam_round10.py` alone: **22 tests OK**.
- `tests/test_round10_decoder.py` alone: **43 tests OK**.
- `tests/test_certcheck.py` sha256 unchanged:
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`.
- Fixtures untouched.
- `tests/last_run.txt` refreshed with full `unittest discover -v` output (UTF-8 LF, no BOM).
- All modified/added files UTF-8 LF, no BOM.

## How each RT10 fix was applied

### RT10-1 — REX.B mod=0 rm=5 / SIB base=5 (`certcheck/decode.py`)
- `_modrm`: `base_name` initialized to `None`; SIB `base_low == 5 and mod == 0` now reads disp32 and sets `base_name = "other" if rex.B else None` (so `sib_base_reg`/`base_reg` become `r13` with REX.B).
- Direct `elif rm_low == 5 and mod == 0 and not rex.B:` keeps RIP-relative only when REX.B=0; the `else` branch now reads disp32 for `mod == 0 and rm_low == 5` and gives base `r13`.
- Round-10 decode additions (C0/C1/D0-D3, F7 one-operand const metadata, packed SSE2) are in disjoint opcode blocks and untouched.

### RT10-2 — push/pop lea-derived bases (`certcheck/checker.py`, `certcheck/analyzer.py`)
- `_resolve_lea_accesses`: base_reg resolution class tuple extended to `("Neutral", "OtherRbpWrite", "Push", "Pop")`.
- Checker Pop branch: wrapped the `lea_accesses` check in try/except `Reject`; only `la.base == "rbp"` failures are deferred (stored in `pending_reject`, raised before `_check_window`), `rsp` and other failures re-raise immediately. `pending_reject` initialized before the per-PC loop.
- Analyzer: copied red-team `analyzer.py` (round 10 had zero diff vs baseline) — `pending_failure` deferral for rbp-based Pop lea failures, raised before frame-bound/probe logic.
- Existing later-error precedence preserved (suite passes).

### RT10-3 — lea provenance propagation and dynamic-index rejection (`certcheck/checker.py`)
- In `_resolve_lea_accesses`, after the provenance adjust/copy handling and before `new_consts = _const_updates(...)`: for `Neutral` 64-bit `lea` (`const_op == "lea"`, `const_width == 8`, `arith_op != "lea"`, non-rsp/rbp dest):
  - active `const_src`, no index: propagate provenance with `+ const_arg`;
  - active `const_src` + constant index (`consts`, not active, scale 1/2/4/8): fold `const_arg + c*const_scale`;
  - any other active source/index case: add pc to `extra["indexed"]` and drop dest from `active`.
- Interacts cleanly with round-10 `_const_updates` (lea const folding was already computed pre-write; provenance block uses pre-write `active`/`consts` and adds dest to `handled` so the write loop neither kills it nor kills constants).

### RT10-4 — matcher `OtherRbpWrite` extra_writes clobber (`certcheck/checker.py`)
- `_match_slot_origin`: `if reg == "rbp" or cur_reg == "rbp": return None;` plus `if cur_reg in _written_gprs(q): return None`.
- `_match_frame_restore`: added `if cur_reg in _written_gprs(q): return None` (the `or cur_reg == "rbp"` check already existed in baseline).
- Both matchers were unchanged by round 10.

### RT10-5 — stack-pointer escape stores (`certcheck/decode.py`, `certcheck/checker.py`)
- decode: ALU rm-dest block adds `rm_src = REGS[m["reg"]] if (not byte and w == 8) else None` and passes `store_reg=rm_src` to both `StackOp` RMW and `_other_mem`; cmpxchg/xadd block adds `cm_store = src_canon if (not is_xadd and w == 8) else None` and passes `store_reg=cm_store` to StackOp and `_other_mem`.
- checker `_resolve_lea_accesses`: added `rbp_sp`, `stack_tainted`, `known_sp()`, `store_value_regs()`, `store_carries_sp()`; Non-stack Neutral/OtherRbpWrite write arms `escaped` when `active or store_carries_sp(ins) or (cls == "OtherRbpWrite" and rbp_sp)`; Pop non-resolved write arms `escaped` when `active or rbp_sp`.
- `store_reg` extraction honors resolved LeaAccess `store_reg` first, else `q.store_reg`, plus `q.extra_writes` (so round-10 F7 `extra_writes=("rdx",)` and RMW `store_reg` metadata both coexist).

### RT10-6 — stack spill/reload and push/pop pointer taint (`certcheck/decode.py`, `certcheck/checker.py`)
- decode: `0x50-0x57` Push now carries `reg=REGS[rd]` (with REX.B); `FF /6` register Push now carries `reg=REGS[m["rm"]]`.
- checker: `rbp_sp` set on `MovRbpRsp`/`LeaRbp`, cleared on any written rbp (write loop plus entry/terminator/leave resets); `stack_tainted` set by Push of `known_sp(ins.reg)`, by resolved stack store whose `store_carries_sp`, and by `StackOp` write whose `store_carries_sp`; reset at incoming targets and terminators/leave.
- `extra["escaped_reads"]` now includes non-resolved `Neutral`/`OtherRbpWrite`/`Push`/`Pop` memory accesses with `ptr_regs` (now includes `ins.base_reg`) while `stack_tainted`. This raises `stack_ptr_escape` via existing per-PC checks.
- `ptr_regs` now includes `base_reg` (red-team) alongside `sib_base_reg`, `index_reg`.

### RT10-7 — DynEntry rodata witness rsp RIP loads (`certcheck/decode.py`)
- `_mem_load_to`: `dest == "rsp"` and RIP base emits `form="mov_rsp_mem_rip"` only when `raw_load and width in (4, 8)`; all other transformed RIP loads use `NonConstRsp form="alu_rsp_reg"` and fail witness/rsp validation.
- Round-10 packed SSE2 `_other_mem` paths are later in the decoder and unaffected.

### RT10-8 — P2 window rbp interval fallback (`certcheck/checker.py`)
- `_check_window`: for `LeaRspRbp` without `rbp_fallback`, uses claimed rbp interval `(p.rbp_hi - imm) - p.lo` when `p.rbp_lo is not None`, else `-(imm or 0)`.
- For matched rbp-based restores (`NonConstRsp` with restore): uses `-(gap + rest[1])` when gap known, else `(p.rbp_hi - rest[1]) - p.lo` when claimed rbp interval present, else 0.

### RT10-9 — P3 probe drop amount on rbp restores (`certcheck/checker.py`)
- Added `_restore_drop_amount(rest, idx, rbp_gaps, lo, rbp_lo, rbp_hi)`: uses `-disp` for rsp-based or when `-disp >= 4096` (preserves legacy explicit rbp-restore probe-gap semantics); otherwise uses `-(gap + disp)` or `(rbp_hi - disp) - lo` when `-disp < 4096 <= actual`.
- `_static_drop_amount` extended with optional `rbp_gaps, idx, lo, rbp_lo, rbp_hi` and calls `_restore_drop_amount`.
- Callers updated: `_check_probes` (passes claimed state), `_check_probe_witness` NonConstRsp branch.

## Conflicts and resolution

1. **`_resolve_lea_accesses` (checker.py)** — the only true textual/semantic overlap. Round 10 replaced `new_const = _const_result(...)` with `new_consts = _const_updates(ins, consts)` and added the round-10 constant helpers above the function; red-team added state resets, Push/Pop resolution, taint flags, escaped_reads/escape arming, and the lea provenance block in the same loop. Resolved by keeping both: red-team's lea provenance block sits directly before the round-10 `new_consts` computation; the write loop still runs after both; taint/rbp_sp updates happen at the end of the loop after constant tracking. No round-10 constant path was altered.
2. **decode ALU/cmpxchg store_reg metadata vs round-10 F7/rotate changes** — disjoint code blocks (F7 at `0xF6/F7`, rotates at `0xC0..0xD3`, ALU rm-dest at the ALU group, cmpxchg at `0F B0/B1/C0/C1`). No conflict; `store_reg` is set only for 8-byte non-compare ALU writes and 8-byte cmpxchg (not xadd), matching red-team exactly while round-10 F7 emits its own `extra_writes=("rdx",)`/`const_*` metadata.
3. **Push/Pop metadata** — decode Push now carries `reg`; checker/analyzer resolve Push/Pop lea bases and checker taints from Push reg. Round-10 had no Push/Pop changes; all existing push/pop/lea baseline tests pass.
4. **README docs** — red-team `README.md` and `tests/fixtures_elf/README.md` diff against baseline was empty (0 lines), so nothing needed importing; current round-10 README text left untouched.

## Round-10 preservation checks

- `tests/test_round10_decoder.py`: 43 tests OK (rol/ror decode + const metadata, F7 one-operand mul/imul/div/idiv, packed SSE2 66 0F 60-6D/74-76 and 66 0F 71-73, prefix/ext gates).
- Round-10 constprop tests (rol/ror by imm/1/CL, F7 rax/rdx results) remain in the full suite and pass unchanged.
- `tests/test_certcheck.py` untouched (sha256 verified above); fixtures untouched.
- Existing explicit rbp-restore probe-gap test and Pop precedence tests pass, confirming RT10-9 / RT10-2 deferral rules preserved legacy expectations.

## Final test tails

Full suite:
```
Ran 773 tests in 22.410s

OK
```
Verbose run saved to `tests/last_run.txt` ends:
```
Ran 773 tests in 22.426s

OK
```
`tests.test_redteam_round10`:
```
Ran 22 tests in 0.021s

OK
```
`tests.test_round10_decoder`:
```
Ran 43 tests in 0.040s

OK
```

## Files changed (vs repo copy in work-integrate4)

- `certcheck/decode.py` — MOD (RT10-1, RT10-5, RT10-6, RT10-7)
- `certcheck/checker.py` — MOD (RT10-2, RT10-3, RT10-4, RT10-5, RT10-6, RT10-8, RT10-9)
- `certcheck/analyzer.py` — MOD (RT10-2 Pop deferral + RT10-9 probe synthesis; identical to red-team analyzer)
- `tests/test_redteam_round10.py` — NEW (copied from red-team tree)
- `tests/last_run.txt` — refreshed full verbose run
