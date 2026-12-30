# Red-team round 10 review — 2026-12-30

Workdir: `D:\rq1-work\work-redteam-round10` (copy of the 708-test cert-checker tree)
Reviewer: adversarial soundness subagent
Scope: decoder, constprop, analyzer, checker provenance/matchers, window/probe policy,
manifest/verdict logic, ELF policy, CLI edge cases.

## Verdict

**9 soundness bug classes found and fixed**, represented by **22 new tests** in
`tests/test_redteam_round10.py`. Full suite: **730 tests, OK** (708 baseline + 22 new).
`tests/test_certcheck.py` unchanged
(sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`).
On a pristine baseline copy, 20 of the 22 new tests fail (the remaining 2 are positive
controls that pass on both trees), confirming every reject assertion corresponds to a
baseline unsound accept.

## Bugs found and fixed

### RT10-1 — REX.B with mod=0 rm=5 / SIB base=5 misdecoded as RIP/absolute (high)

- Inputs: `49 8b 05 00000000` (`mov rax,[r13+0]`), `49 8b 04 25 00000000`
  (`mov rax,[r13+0]` via SIB), `49 89 05 00000000` (`mov [r13+0],rax`),
  `49 8d 05 00000000` (`lea rax,[r13+0]`).
- Why unsound: `_modrm` ignored REX.B when checking mod=0 rm=5 / SIB base=5. `mov`
  forms were decoded as RIP-relative or absolute accesses with no r13 base, so a
  `lea r13,[rsp-0x100]; mov [r13],rax` store was accepted with `frame_bound = 8`
  (actual depth 16..24 and deeper shapes accepted at phi 8). `lea rax,[r13+0]` also
  lost the source pointer, making later `[rax]` accesses unchecked.
- Fix (`certcheck/decode.py`): mod=0 rm=5 is RIP-relative only when `not rex.B`
  (otherwise `[r13+disp32]`); SIB base_low=5 mod=0 reads disp32 and uses no base when
  REX.B=0, `r13` base when REX.B=1. `_modrm` now returns `base_reg="r13"` and reads
  the disp32 for both forms.
- Tests: `TestRexBR13NoBase` (decode metadata, store bound 24 for stale phi 8 manual
  cert, r13 lea-copy bound 296).

### RT10-2 — push/pop memory operands through lea-derived bases unchecked (high)

- Inputs: `sub rsp,0x20; lea rbx,[rsp+0x20]; pop qword [rbx]; add rsp,0x18; ret`
  (`8f 03`), and deep/deferred variants with `push qword [rbx]` (`ff 33`).
- Why unsound: `_resolve_lea_accesses` resolved non-indexed `base_reg` accesses only
  for `Neutral`/`OtherRbpWrite`, not `Push`/`Pop`; checker/analyzer Push/Pop branches
  checked only literal stack bases. The pop form wrote the return-address slot and was
  accepted at `frame_bound = 40`; push/lea deep reads were accepted at phi 48/40.
- Fix (`certcheck/checker.py`): include `Push`/`Pop` in base_reg provenance resolution;
  checker Pop la access failure for rbp-based provenance is deferred to end of the
  per-PC pass so existing later-error precedence (`unsupported_dynamic`/`unsupported_rsp`
  in baseline tests) is preserved; analyzer does the same deferral for rbp-based Pop la.
- Tests: `TestPushPopLeaBase` (return-slot pop rejected `access_above_entry`; deep pop
  phi 296; deep push phi 296; stale phi 48 manual cert rejected).

### RT10-3 — lea from provenance register not tracked; dynamic-index lea accepted (high)

- Inputs: `sub rsp,0x20; lea rbx,[rsp-0x10]; lea rax,[rbx+0]; mov rcx,[rax]; ...`
  (`48 8d 03`), `lea rax,[rbx+rdx*1]` (`48 8d 04 13`), dynamic
  `lea rax,[rbx+rcx*8]` (`48 8d 04 cb`).
- Why unsound: a 64-bit `lea dest,[active_reg+disp]` was decoded as Neutral with no
  `arith_op`, and the resolver only propagated provenance through `lea reg,[reg+k]`
  or pure 64-bit `mov`. The destination became an untracked non-stack GPR, so
  subsequent `[rax]` accesses were ignored (phi 32 for an actual depth-48 load).
  A lea with dynamic index/scale from a provenance base was likewise unchecked.
- Fix (`certcheck/checker.py`): for 64-bit lea with active `const_src` and no index,
  propagate provenance with the disp adjustment; with a constant index fold
  `disp + c*scale`; any other active-source lea (dynamic index / provenance index)
  rejects at the lea pc via `indexed_stack_access` and drops the destination.
- Tests: `TestLeaProvenancePropagation` (phi 56 copy, phi 54 const-index fold,
  dynamic-index rejection).

### RT10-4 — frame-restore / spilled-origin matchers skip OtherRbpWrite extra writes (high)

- Inputs:
  `lea rax,[rsp-0x20]; xchg rax,rbp; mov rsp,rax; add rsp,0x20; ret` (`48 8d 44 24 e0; 48 95; 48 89 c4; 48 83 c4 20; c3`)
  and `sub rsp,0x20; lea rax,[rsp-0x10]; xchg rax,rbp; mov [rsp+0x10],rax; mov rax,[rsp+0x10]; mov rsp,rax; add rsp,0x30; ret`.
- Why unsound: round-8 `OtherRbpWrite` nodes carry `extra_writes` (xchg/cmpxchg/xadd/mulx).
  `_match_frame_restore` and `_match_slot_origin` skipped `OtherRbpWrite` as only
  setting `rbp_written`, ignoring that `xchg rax,rbp` clobbers `rax` (the tracked
  restore / stored pointer register). Both bodies were accepted as matched restores
  with the forged depth.
- Fix (`certcheck/checker.py`): in both backward scans reject an `OtherRbpWrite` whose
  `_written_gprs(q)` includes the currently tracked register (`cur_reg`).
- Tests: `TestMatcherClobber` (analyzer `unsupported_dynamic`; manual cert
  `unsupported_rsp`; spilled-origin variant).

### RT10-5 — stack-pointer escape to non-stack memory missed for direct/RMW stores (high)

- Inputs: direct `mov [rbx],rsp; mov rcx,[rbx]; mov [rcx+0x20],rax` (`48 89 23`),
  `mov [rdi],rbp` after `mov rbp,rsp` (`48 89 2f`), `cmpxchg [rbx],rsp` (`48 0f b1 23`),
  `xchg [rbx],rbp` after `mov rbp,rsp` (`48 87 2b`).
- Why unsound: the resolver armed `escaped` only when `active` provenance was nonempty
  on a non-stack Neutral write. Direct stores of `rsp`/`rbp`, and RMW forms where the
  stored value was `rsp`/`rbp`, did not set `store_reg`/`active`, so reloading the
  pointer into a GPR and accessing the return slot or deep stack memory was accepted
  (phi 32). `OtherRbpWrite` write branches likewise were not escaped.
- Fix (`certcheck/decode.py`): cmpxchg 8-byte memory forms set `store_reg` to the
  source register; ALU rm-dest 8-byte memory writes record source `store_reg`.
  (`certcheck/checker.py`): resolver escape arming uses `store_carries_sp` (rsp,
  rbp when `rbp_sp`, active provenance regs) and `OtherRbpWrite` writes when `rbp_sp`;
  analyzer/checker raise `stack_ptr_escape`.
- Tests: `TestStackPointerEscapes.test_direct_store_rsp_to_nonstack_memory`,
  `test_direct_store_rbp_after_mov_rbp_rsp`, `test_rmw_cmpxchg_and_xchg_store_stack_pointer`.

### RT10-6 — stack-memory spill/reload and push/pop pointer transfer untracked (high)

- Inputs: `lea rax,[rsp-0x10]; mov [rsp+0x10],rax; mov rcx,[rsp+0x10]; mov rdx,[rcx]; ...`;
  `mov [rsp+0x10],rsp; mov rcx,[rsp+0x10]; mov [rcx+0x20],rax; ...`;
  `mov rbp,rsp; ... mov [rsp+0x10],rbp; mov rcx,[rsp+0x10]; ...`;
  `mov rbp,rsp; push rbp; pop rcx; mov [rcx+0x20],rax; ...`;
  `push rsp; pop rcx; mov [rcx+0x20],rax; ...`.
- Why unsound: only non-stack memory escapes were tracked; storing a known stack
  pointer to stack memory and reloading it into a non-stack GPR (or pushing rsp/rbp
  and popping another register) bypassed all stack-address checks. All bodies accepted
  at phi 32/48 with an actual return-slot write or deep access.
- Fix (`certcheck/decode.py`): register `Push` records its source register (`reg`) for
  0x50-57 and FF /6 register form; ALU/cmpxchg store provenance as above.
  (`certcheck/checker.py`): resolver tracks `rbp_sp` (`mov rbp,rsp`, `lea rbp`,
  invalidated by rbp writes/leave/pop) and `stack_tainted` (set when a stack store/push stores a known
  stack pointer). Once tainted, any non-resolved stack memory access through a non-stack
  GPR base/index (`Neutral`/`OtherRbpWrite`/`Push`/`Pop`, reads or writes) is rejected
  with `stack_ptr_escape`. State resets at incoming targets and terminators.
- Tests: `TestStackPointerEscapes.test_stack_spill_reload_pointer`,
  `test_push_pop_pointer_transfer`, plus positive control
  `test_prologue_push_rbp_still_accepted` (prologue push rbp before rbp is stack-derived
  is not tainted).

### RT10-7 — DynEntry rodata_const witness confused by transformed rsp loads (high)

- Inputs: manual certificate with `dynamic=[{pc:MAIN, kind:"scope", max_delta:4096,
  witness:"rodata_const", source:PTR_SLOT}]` for:
  `F2 0F 38 F1 25 disp32` (`crc32 rsp,[rip+slot]`),
  `F2 48 0F 38 F1 25 disp32` (`crc32 rsp64,[rip+slot]`),
  `48 0F 38 F0 25 disp32` (`movbe rsp,[rip+slot]`),
  `66 8B 25 disp32` (`mov sp,[rip+slot]`).
- Why unsound: `_mem_load_to` gave every `dest == "rsp"`, RIP-base load the
  `mov_rsp_mem_rip` form regardless of `raw_load`/width. Checker `_verify_dyn_witness`
  accepted the slot qword (1024) as the bound, while runtime rsp is a CRC32 result, a
  byte-swapped qword, or only a 16-bit partial overwrite. All four accepted on baseline;
  plain `mov rsp,[rip+slot]` and `mov esp,[rip+slot]` remain accepted.
- Fix (`certcheck/decode.py`): `_mem_load_to` emits `mov_rsp_mem_rip` only when
  `raw_load and width in (4, 8)`; other dest-rsp RIP forms use a non-witness form
  (`alu_rsp_reg`) and are rejected `dynamic_witness` / `unsupported_rsp`.
- Tests: `TestDynamicWitnessShapes` (four transformed forms rejected; plain 64/32-bit
  mov controls accepted).

### RT10-8 — P2 window bypass via rbp when fallback/gap is absent (high)

- Inputs:
  `lea rbp,[rsp-0x2000]; xor eax,eax; lea rsp,[rbp+0]; add rsp,0x2000; ret`
  and `lea rbp,[rsp-0x2000]; jmp next; next: lea rax,[rbp]; mov rsp,rax; add rsp,0x2000; ret`.
- Why unsound: `_check_window` used `rbp_fallback` for `LeaRspRbp`, else `-imm` (0),
  and for matched rbp-based restores used `rbp_gaps[idx]` if present, else delta 0.
  An intervening pure instruction broke `_match_rbp_lea_origin`; a jmp-to-next made the
  instruction an incoming target and cleared the tracked gap. Both bodies lowered rsp
  by 8192 (> reserve 4112) with `w_max = 0` and were accepted on baseline.
- Fix (`certcheck/checker.py`): when fallback/gap is absent but the claimed PcEntry has
  an rbp interval, compute delta from the claimed interval
  `(rbp_hi - disp) - lo` for `LeaRspRbp` and rbp-based matched restores (same style as
  Leave accounting).
- Tests: `TestWindowAndProbePolicy.test_window_bypass_via_rbp_breaking_fallback`,
  `test_window_bypass_rbp_matched_restore` (check rejects `window_exceeded`).

### RT10-9 — P3 explicit probe required-drop undercount for rbp-based restore (medium)

- Input: `lea rbp,[rsp-0x1100]; lea rax,[rbp+0x100]; mov rsp,rax; add rsp,0x1000; ret`.
- Why unsound: `_static_drop_amount` returned `-rest.disp` for matched restores regardless
  of rbp base. Here disp is +0x100 so drop was -256 (<4096), while actual lowering is
  `-(gap+disp) = 4096`; explicit policy accepted a certificate without any ProbeWitness
  and analyzer emitted none.
- Fix (`certcheck/checker.py`): added `_restore_drop_amount(rest, idx, rbp_gaps, lo,
  rbp_lo, rbp_hi)` using gap `-(gap+disp)` or claimed rbp interval `(rbp_hi-disp)-lo`.
  To preserve the existing explicit rbp-restore test (`-disp` already >=4096 uses the
  stored probe gap semantics), the computed value is used when `-disp < 4096 <= actual`.
  `_static_drop_amount` accepts optional gap/claimed-state args; checker probe-required
  and witness validation plus analyzer probe synthesis pass them.
- Tests: `TestWindowAndProbePolicy.test_explicit_probe_missing_on_rbp_restore_positive_disp`
  (claim accepted, explicit rejected `probe_missing`, explicit analyzer fails `probe`).

## Areas audited with no new findings

- `certcheck/decode.py` partial-register/high-byte regs, REX vs no-REX, 32-bit
  zero-extension, 16-bit forms, SSE/VEX width/prefix gates, LOCK/prefix gates: no new
  unsound accept found beyond RT10-1/RT10-7; all existing decoder tests still pass.
- `certcheck/checker.py` `_const_result` arithmetic/shift/bitwise/imul/movx/lea edges:
  re-audited signed-overflow, min-int, shift-count masking, width masks, 32-bit
  zero-extension and constant-index folding; no new soundness bug found.
- ELF policy (`PT_LOAD`/RELRO page granularity/alignment, dynamic tags, symbol
  discovery, ET_EXEC/ET_DYN constraints, section validation): no new unsound accept
  found; existing residuals documented in README remain.
- canonical JSON parser, certificate schema, manifest canonicality/verdict consistency,
  `verify_manifest_bytes`, job parser and CLI argument paths: no new certification
  bypass found. Surrogate handling, BOM/depth/duplicate-key/tamper paths audited.

## Remaining notes

- `CallInd`/`JmpInd` non-stack memory operands (`mem_other`) carry no `base_reg`/`disp`/
  width metadata; a hand-written certificate can claim targets for `call qword [rbx]`
  after `lea rbx,[rsp-0x100]` without the stack read being bound-accounted. Analyzer
  rejects `mem_other` as `unsupported_indirect`; checker accepts well-formed target lists
  (L2 target-claim baseline). Not fixed this round beyond the report.
- RT10-9 deliberately keeps the legacy `-disp` drop value when `-disp >= 4096` to avoid
  changing the existing explicit rbp-restore probe-gap expectation; the bypass is closed
  only for undercounted (<4096 old) actual drops, not full gap-exact witness arithmetic.
- `certcheck/checker.py` Pop rbp-based lea access failures are deferred so the existing
  `test_pop_memory_aborts_spilled_restore_match` precedence (`unsupported_dynamic`/
  `unsupported_rsp`) is preserved; the deferred failure is still raised if no later error.
- No commits/pushes; repo untouched. Temporary baseline verification copy lives outside
  the private tree.
