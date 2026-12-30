# Red-team round 10b — integrated 773-tree soundness audit — 2026-12-30

Workdir: `D:\rq1-work\work-redteam-round10b` (copy of repo `prototype/cert-checker` 773-test tree).
Pristine comparison copy: `D:\rq1-work\work-redteam-round10b-pristine` (repo copy, untouched).
Private tree result: **788 tests OK** (773 baseline + 15 new in `tests/test_redteam_round10b.py`).
`tests/test_certcheck.py` sha256 unchanged:
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`.
Repo untouched; no commit/push; all edited/added files UTF-8 LF no BOM.

On the pristine 773 tree, `tests/test_redteam_round10b.py` runs 15 tests with **12 failures**
(11 bug tests fail as unsound accepts; 3 positive controls pass on both trees).

## Findings fixed

### 1. 64-bit `xchg r64,r64` provenance swap not modeled (high)
- Inputs:
  - `sub rsp,0x20; lea rax,[rsp-0x10]; xchg rbx,rax; mov rcx,[rbx]; add rsp,0x20; ret`
    (`48 83 ec 20 48 8d 44 24 f0 48 87 c3 48 8b 0b 48 83 c4 20 c3`) accepted at phi 32 for
    actual read depth 48 (correct bound 56).
  - `sub rsp,0x20; lea rax,[rsp+0x30]; xchg rbx,rax; mov [rbx],rdx; add rsp,0x20; ret`
    accepted as `access_above_entry`-free above-entry store (depth -16).
- Why unsound: decode exposes both written regs (`dest_reg`+`extra_writes`) but the resolver
  only dropped both from `active`. `xchg` exchanges the values, so the provenance moves to the
  other register; treating it as a kill leaves that register untracked and later `[rbx]`
  accesses/stores bypass all stack bounds.
- Fix (`certcheck/decode.py`, `certcheck/checker.py`): additive `Instr.xchg_regs` for 64-bit
  register-register `xchg` (90+rd with REX.W, and 86/87 mod=3 w==8); `_resolve_lea_accesses`
  swaps the `active` provenance entries between the pair (32-bit/16-bit `xchg` still kills, as
  zero/partial-extended values are not 64-bit stack pointers).
- Regression tests: `TestXchgProvenanceSwap.test_xchg_read_now_resolved`,
  `test_xchg_above_entry_store_rejected`, control `test_xchg32_kill_is_conservative_control`.
- Stale existing expectation updated in `tests/test_rbp_fallback_ops.py`
  `test_xchg_writes_both_operands_invalidates_provenance`: the 64-bit `xchg` cases had asserted
  the unsound kill-and-accept; they now assert `access_above_entry` where provenance lands on
  the stored register (other 32-bit/one-sided/`r8` cases still accept as analyzed).

### 2. Frame-restore / spilled-origin matchers accept transformed loads/stores as raw pointer spills (high)
- Inputs (all accepted at phi 48 as matched restores on the 773 tree):
  - `sub rsp,0x20; lea rax,[rsp-0x10]; movbe [rsp+0x10],rax; mov rax,[rsp+0x10]; mov rsp,rax; add rsp,0x30; ret`
    (`48 0f 38 f1 44 24 10`)
  - same with `movbe rax,[rsp+0x10]` (`48 0f 38 f0 44 24 10`)
  - same with `popcnt rax,[rsp+0x10]` (`f3 48 0f b8 44 24 10`)
  - same with `imul rax,[rsp+0x10],1` (`48 6b 44 24 10 01`)
  - same with `cvtsd2si rax,[rsp+0x10]` (`f2 48 0f 2d 44 24 10`)
- Why unsound: `movbe`/`popcnt`/`imul`/`cvt*`/cmov generate ordinary `StackOp` read/write
  nodes (and lea-folded `Neutral` nodes) with width 8 and `dest_reg`/`store_reg` set.
  `_match_spilled_origin` / `_match_frame_restore` only checked class/width/base and assumed
  the slot value was the stored pointer unchanged. Runtime `mov rsp,rax` then loads a
  byteswapped/popcount/product/float-converted value, so the claimed depth 48 (and `ret`
  after `add rsp,0x30`) is wrong.
- Fix (`certcheck/decode.py`, `certcheck/checker.py`): additive `Instr.raw_mov` set only by
  the plain 64-bit mov store call and `_mem_load_to(..., raw_load=True)` across stack/RIP/
  absolute/base/indexed forms (`_other_mem`/`_other_rbp_mem` carry it through). Matchers now
  require `raw_mov` on the slot load and slot store (`StackOp` and folded `Neutral`). Plain
  mov spill/reload restores still match.
- Regression tests: `TestTransformLoadStoreNotRawMov` `test_movbe_store_restore_not_matched`
  (plus manual stale phi 48 cert rejects `unsupported_rsp`), `test_movbe_load_restore_not_matched`,
  `test_popcnt_imul_cvtsi_load_restores_not_matched`, control `test_plain_mov_spill_restore_control`.

### 3. P3 explicit probe required-drop omits `lea rsp,[rbp+disp]` (medium)
- Inputs: `lea rbp,[rsp-0x1010]; lea rsp,[rbp+0]; add rsp,0x1010; ret`
  (`48 8d ac 24 f0 ef ff ff 48 8d 65 00 48 81 c4 10 10 00 00 c3`) and the 0x1000 variant.
- Why unsound: `_static_drop_amount` handled only `SubRspImm`, `LeaRsp`, matched restores and
  (separately) `Leave`; `LeaRspRbp` returned 0. P2 window permits lowering up to RESERVE=4112,
  so a 4096..4112 static lowering via `lea rsp,[rbp+disp]` passes P2 while explicit policy
  requires no `ProbeWitness` (analyzer emits none, checker accepts without a probe). The same
  4096 drop via `sub rsp` or `lea rsp,[rsp-...]` requires a probe.
- Fix (`certcheck/checker.py`): `_static_drop_amount` computes `LeaRspRbp` lowering
  `-(gap+disp)` from `rbp_gaps`, else claimed `(rbp_hi-disp)-lo`, else `-disp`; probe-required
  loop already calls it with gap/claimed args, and `_check_probe_witness` now accepts/validates
  `LeaRspRbp` drop_pcs with the same accounting.
- Regression tests: `TestLeaRspRbpProbeRequired.test_explicit_probe_missing_lea_rsp_rbp`
  (claim accepted; explicit analyzer fails class `probe`; explicit checker rejects `probe_missing`).

### 4. rbp spill / push-pop / stack-load laundering without tainting (high)
The round-10 taint model only treated `rbp` as a stack pointer when `rbp_sp` was true
(in-block `mov rbp,rsp`/`lea rbp`). Before that (or without it) the decoder still treats
`mov reg,rbp` as `LeaStackAddr base="rbp"` and direct `mov rcx,rbp; [rcx+d]` rejects
`fp_unknown`; storing rbp to memory then reloading it into a GPR bypassed everything.
- Inputs (all accepted on 773 tree; phi 8/16/40/... despite unchecked rbp-derived access):
  - `mov [rbx],rbp; mov rcx,[rbx]; mov rdx,[rcx+8]; ret` (`48 89 2b 48 8b 0b 48 8b 51 08 c3`)
  - `push rbp; pop rcx; mov rdx,[rcx+8]; ret` (`55 59 48 8b 51 08 c3`)
  - `sub rsp,0x20; mov [rsp],rbp; mov rcx,[rsp]; mov rdx,[rcx+8]; add rsp,0x20; ret`
    (`48 89 2c 24 48 8b 4c 24 00 ...`)
  - `push rbp; push qword [rsp]; pop rcx; mov rax,[rcx+8]; pop rbp; ret`
    (`55 ff 34 24 59 48 8b 41 08 5d c3`)
  - XMM round-trips: `push rbp; movq xmm0,[rsp]; movq [rbx],xmm0; mov rcx,[rbx]; mov rdx,[rcx+8]; pop rbp; ret`
    (`f3 0f 7e 04 24 66 0f d6 03 ...`), and GPR->XMM `push rbp; mov rcx,[rsp]; movq xmm0,rcx; movq [rbx],xmm0; ...`
    (`66 0f 6e c1`)
  - conditional copy: `push rbp; mov rcx,[rsp]; xor eax,eax; cmove rdx,rcx; mov rax,[rdx+8]; pop rbp; ret`
    (`55 48 8b 0c 24 31 c0 48 0f 44 d1 48 8b 42 08 5d c3`)
- Why unsound: a non-`rbp_sp` rbp stored into non-stack memory did not arm `escaped`; a stack
  store/push of rbp did not taint the stack; later spill/reload through GPRs, XMM lanes,
  push-memory copies or cmov returned the saved frame pointer into an untracked GPR whose
  `[reg+disp]` accesses are ignored as non-stack. Direct `mov rcx,rbp` rejects, so this is a
  provenance-laundering bypass.
- Fix (`certcheck/decode.py`, `certcheck/checker.py`):
  - non-stack writes whose stored value regs include `rbp` (or a tainted reg) arm `escaped`;
  - resolver tracks straight-line static rsp `depth` (from entry, reset at incoming/terminator/
    leave/unknown rsp) and a set of tainted stack depth ranges `slot_ranges` for stores/pushes
    of rbp/known-sp/tainted regs (including `push [rsp+disp]` propagation and pop-memory writes),
    plus `tainted_regs` for GPRs loaded (mov/pop/folded loads) from an overlapping tainted slot;
    taint propagates through 64-bit mov copies, self adjust/lea copies, 64-bit `lea [src(+index)]`,
    `xchg` swaps and 64-bit `cmov`; any use of a tainted reg as a non-resolved memory base/index
    raises `stack_ptr_escape`;
  - non-GPR stack loads (XMM) from a tainted slot set the existing conservative `stack_tainted`;
    bitwise movd/movq GPR<->XMM register transfers carry additive `Instr.xmm_gpr` and do the same
    when the GPR is tainted; cmov register forms carry additive `Instr.cond_src`.
  - Ordinary prologue shapes are unaffected: `push rbp; mov rbp,rsp; sub rsp,0x20; mov rax,[rdi]; ...`
    still accepts (slot taint is depth-scoped, not a global stack taint for rbp).
- Regression tests: `TestRbpSpillLaundering` (7 tests: non-stack store, push/pop, stack spill,
  push-memory propagation, XMM two variants, cmov, plus positive control normal prologue).

## Areas audited with no new findings

- DynEntry `_mem_load_to` raw-load restriction: grep confirms `mov_rsp_mem_rip` is emitted only
  at `_mem_load_to` with `raw_load and width in (4,8)` for RIP base; 16-bit `66 8B`, crc32,
  movbe, popcnt/bsf/cvt, cmov and non-RIP `mov rsp,[...]` forms carry non-witness forms; no
  other path claims the witness.
- Round-10 constprop rotate/F7 edge cases (count masking 0x1F/0x3F, CL low byte, 32-bit
  zero-extension, signed/unsigned 64/32 double-width products, div/idiv zero divisor, quotient
  overflow incl. INT_MIN/-1, aliasing rax/rdx source, partial width kills): no unsound
  constant propagation or kill omission found beyond the findings above.
- Packed SSE2 prefix/width/extension gates (`66 0F 60-6D/74-76`, `66 0F 71-73`): no width or
  prefix hole found; no GPR writes; memory reads are read-class width 16 bound-accounted.
- Memory RMW store_reg metadata on round-10 forms (rotate memory, F7 /2-/3 memory, F7 /4-/7
  memory reads, packed SSE2 reads): RMW memory does not store a register value; no missing
  pointer-store metadata found once rbp laundering was addressed.
- Matchers `_match_frame_restore` / `_match_slot_origin` clobber checks: `_written_gprs` covers
  all decoded GPR writes checked (dest_reg, extra_writes, Pop reg, rbp writers, NonConstRsp rsp,
  Leave); raw_mov now closes transformed slot accesses; no additional clobber gap found.
- P2 window rbp interval fallback accounting and negative/zero gaps, multiple restores: formulas
  match transfer lowering delta on claimed rbp intervals/gaps; no unsound accept found beyond
  the P3 LeaRspRbp omission and the documented legacy probe value below.

## Remaining notes

- RT10-9 legacy `-disp` probe drop when `-disp >= 4096` still undercounts `-(gap+disp)` for
  rbp-based matched restores; existing explicit test `test_explicit_rbp_based_matched_restore_probe_accepts`
  expects that legacy behavior (drop 8200 vs witness gap accounting at 8192), kept as documented
  residual (only `<4096` old drops use exact gap/claimed accounting).
- 32-bit `lea dest,[active+index]` (width 4) drops provenance without `indexed_stack_access`
  (truncated low-32 result is treated as non-stack, consistent with the existing 32-bit
  stack-base lea policy); recorded, not changed.
- Cross-branch (incoming target/terminator) resets of taint/provenance remain the baseline
  straight-line-segment conservatism; new slot taint is also depth-reset/disabled at incoming
  targets.
- `CallInd`/`JmpInd` non-stack memory operands remain the documented L2 baseline residual.
