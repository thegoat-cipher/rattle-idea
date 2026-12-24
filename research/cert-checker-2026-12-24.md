# rq1-stack-cert/1 checker prototype — implementation report (2026-12-24)

Status: prototype implemented in Python 3 (stdlib only) in the scratch tree
`D:\rq1-work\work-checker`; 79 unittest cases green; no AnTT run; no files in the main repo
touched except this report; `D:\rq1-work\rattle-src\rattle` and `cipher-portfolio` untouched;
nothing committed or pushed.

Design sources read: `research/certificate-checker-design-2026-12-23.md` (all sections),
`research/esig-probing-memo-2026-12-23.md` §3, `research/runtime-handshake-impl-2026-12-23.md`.
Budget arithmetic adopted: `reserve == 4112`, `E_rt >= 16` (reserve NOT inside `E_rt`,
`E_rt^A = 16 + X_rt`), `threshold == B_root + E_rt + E_sig` (checked, `<= 2^63-1`),
`main entry rsp = S0 - 8` is an L3 `Handshake_code` fact not checked by `V`.

---

## 1. Files created (all under `D:\rq1-work\work-checker`)

| Path | Size (bytes) | Content |
|---|---:|---|
| `certcheck/__init__.py` | 169 | exports `check`, `Verdict`, `CODES` |
| `certcheck/errors.py` | 2062 | 50 frozen reject codes (§2.10), `Reject`, `Verdict`, `accept`/`reject` |
| `certcheck/canonical.py` | 18846 | strict JSON parser (depth 8, duplicate keys, no floats/null/bool in typed slots), typed schema records, canonical writer (schema key order, no whitespace, UTF-8, no BOM, no trailing newline) |
| `certcheck/elf.py` | 11005 | ELF64 ET_DYN x86-64 reader: program headers, PT_LOAD validation, PT_INTERP/PT_DYNAMIC/RELA checks, vaddr→file translation, read-only pointer-slot reads with `R_X86_64_RELATIVE` addends |
| `certcheck/decode.py` | 32289 | bounded x86-64 decoder subset; full supported opcode list in `README.md` and §5 below |
| `certcheck/checker.py` | 39790 | `V(E, C)`: parse/version/caps/canonicality/hash/budget/ELF/ordering/overlap/root, per-function region decode + pc alignment + interval post-fixpoint + call/ret/tail/align + targets/closure + dynamic + P2 window, Stage-C probe policy (`claim`/`explicit`), `E_sig + W_max <= reserve` |
| `certcheck/analyzer.py` | 18482 | untrusted reference analyzer: forward worklist (Bot + completion pass, crude widening after 64 updates), target resolution (RIP-relative slots, linear `mov reg,[rip+disp]` provenance, explicit hints), explicit probe-witness synthesis, canonical certificate emission |
| `certcheck/__main__.py` | 958 | CLI `python -m certcheck <elf> <cert> [--policy claim|explicit]` (JSON verdict) |
| `tests/elfbuild.py` | 3556 | synthetic ET_DYN ELF64 builder (text/rodata/data/dynamic, PT_INTERP, flags, RELA entries) |
| `tests/fixtures.py` | 12737 | base 4-function fixture (`main`→`f`→indirect `g`, plus `f44`), manual-cert builder, rebinding helpers, and 15 special-purpose fixtures |
| `tests/test_certcheck.py` | 44446 | 79 unittest cases |
| `tests/last_run.txt` | 9055 | exact verbose output of the last run |
| `README.md` | — | module map, supported opcode table, prototype interpretations |

Run: `cd /d D:\rq1-work\work-checker && python -m unittest discover -s tests`.

---

## 2. What is implemented vs the design

### 2.1 Certificate schema (§1)

- **Canonical JSON** (`canonical.py`): strict recursive parser depth ≤ 8 (`resource_limit` above);
  rejects BOM/invalid UTF-8/duplicate keys/unknown keys/missing keys/wrong JSON type/null/bool
  for integer slots; integers only, decimal, no sign/leading zeros; `u64 ≤ 2^64−1`, `u32 ≤ 2^32−1`;
  64-lowercase-hex hashes; optional `covers` accepted only when empty (v1), non-empty rejects
  `malformed`; `rbp_lo`/`rbp_hi` both-or-neither; `targets` optional; `DynEntry.source` present iff
  `witness == "rodata_const"`.
- **Canonicality**: typed record is re-serialized with the canonical writer (fixed key order
  `format,image,root,budget,functions,analyzer`; `FuncCert`: `mir_id,entry,size,frame_bound,pcs,probes,dynamic[,covers]`;
  `PcEntry`: `pc,lo,hi[,rbp_lo,rbp_hi][,targets]`; `ProbeWitness`: `drop_pc,touch_pcs,ks`;
  `DynEntry`: `pc,kind,max_delta,witness[,source]`) and compared byte-for-byte → else `noncanonical`.
- **Caps** (`_check_caps`, before canonicality): functions `2^20`, pcs `2^20`/function,
  `size ≤ 64 MiB`, `frame_bound ≤ 2^40` (`MAX_PHI`), address cap `MAX_ADDR = 2^40`, targets
  `65536`/site, probes `65536`, touch list `4096`, dynamic entries `65536`, cert `64 MiB`,
  image `1 GiB`, total instructions `2^26`. `MAX_B = 2^40` is a prototype choice (design left
  `MAX_B` numeric open).
- **Budget** (`_check_budget`): `reserve == 4112`; `E_rt >= 16`; `B_root <= MAX_B`;
  `B_root + E_rt + E_sig <= 2^63−1`; `threshold == B_root + E_rt + E_sig` → else
  `budget_mismatch`.
- **Ordering**: functions strictly ascending/unique (`duplicate_id`/`unsorted_id`); pcs exact
  decoded-start list (`missing_pc`/`extra_pc`); targets ascending unique (`target_set`);
  probes ascending unique (`probe_order`); dynamic ascending unique (`malformed`).
  Function regions: no distinct function entry strictly inside another region (`decode_mid`);
  equal entries (ICF alias) allowed. `root.entry` must equal the entry of the FuncCert with
  `root.mir_id` and lie in a `PF_X` PT_LOAD → else `entry_unknown`.
- **`V` checks all functions**, not just root-reachable; `φ(mir_id) = frame_bound` derived map
  returned in `Verdict.meta["phi"]`.

### 2.2 ELF (§2.2 steps 3–5)

Implemented in `elf.py` with exact step order: magic/class/data/version (`elf_header`),
truncated header/phdr table (`elf_bounds`), `e_phentsize==56`, `e_phnum` bounds, `PT_INTERP`
(`interp`), each `PT_LOAD`: `filesz<=memsz`, file bounds, vaddr wrap / range, `p_offset ≡ p_vaddr
(mod 4096)` (`elf_bounds`), `PF_X && PF_W` (`writable_text`), overlapping `PF_X` segments with
different file contents (`elf_bounds`). `PT_DYNAMIC`: 16-byte entries, `DT_NULL` required;
`DT_NEEDED` → `dynamic_needed`; `DT_INIT`/`DT_FINI` nonzero or non-empty `DT_INIT_ARRAY`/
`DT_FINI_ARRAY` → `init_code`; `DT_TEXTREL` → `writable_text`; 32-bit `DT_REL` → `elf_bounds`.
RELA tables (`DT_RELA`/`DT_RELASZ`, `DT_JMPREL`/`DT_PLTRELSZ`): only `R_X86_64_RELATIVE`
accepted (recorded as `r_offset → r_addend`); `R_X86_64_IRELATIVE` → `ifunc`; any other type
(including `NONE`) → `elf_bounds`. Section headers and symbols are never read. Executable byte
access only from `PF_X` PT_LOAD file bytes; pointer slots only from `PF_W`-clear PT_LOAD bytes
(or their `R_X86_64_RELATIVE` addend).

### 2.3 Decoder (§2.3)

Implemented instruction classes: `Push`, `Pop`, `SubRspImm`, `AddRspImm`, `LeaRsp`,
`MovRbpRsp`, `LeaRbp`, `OtherRbpWrite`, `CallRel`, `CallInd`, `JmpRel`, `JmpInd`, `Jcc`, `Ret`,
`Guard`, `StackOp`, `Neutral`, `NonConstRsp` (non-immediate rsp write, decided by the checker
against `dynamic[]`). Decoder returns `(pc, length, class, imm/disp/width/base/mem_kind/rip_disp,
is_write/is_read, reg, form, writes_rbp, dest_reg)`. Supported opcodes are tabulated in §5 and
`README.md`. `decode_region` decodes a whole function region sequentially; truncation mid-instruction
is `decode_overrun`; invalid encodings are `decode`; recognized-but-outside-subset are
`unsupported_instr`; stack-index/derived-stack-pointer operands are `unsupported_operand`.

### 2.4 Interval post-fixpoint and ABI (§2.4, §2.5)

- State `(lo, hi, rbp: None=Top | [rbp_lo,rbp_hi])`; per-PC domain `lo <= hi <= frame_bound`,
  `lo <= MAX_PHI`, rbp domain; entry: `pcs[0].lo == 0`, entry `rbp` must be absent (Top).
- Transfer table implemented as written: `Push` (`hi+8 <= φ` and access `[hi+8, hi+16) <= φ`,
  out `[lo+8, hi+8]`), `Pop` (`8 <= lo`, read `hi+8 <= φ`, out `[lo−8,hi−8]`, `pop rbp → Top`),
  `SubRspImm` (`hi+imm <= MAX_PHI → else interval_overflow`), `AddRspImm` (`imm > lo →
  rsp_underflow`), `LeaRsp` (`disp >= 0` raises rsp → depth decreases guarded by `lo`;
  `disp < 0` lowers rsp → depth `+(-disp)`, `interval_overflow` guard),
  `MovRbpRsp` (`rbp := dr`), `LeaRbp` (`rbp := [lo−disp, hi−disp]`, negative → Top),
  `OtherRbpWrite` (Top), `CallRel`/`CallInd` (exact `lo==hi` → `rsp_not_exact`, `lo%16==8` →
  `align`, `lo+8 <= φ` → `frame_bound`; out unchanged; rbp presumed callee-preserved),
  `JmpRel` intra (target must be a decoded start → `decode_mid`), `JmpRel` tail (target a
  certified entry → `target_unknown`; exact depth 0 → `rsp_not_exact`/`tail_call`),
  `Jcc` intra targets (`decode_mid` otherwise, except guard trap), `Ret` (exact 0 →
  `rsp_not_exact`/`ret_offset`), `Guard`, `StackOp`, `Neutral`.
- Edge closure: every intra edge `out(pc) ⊆ claimed(next)` (interval subset; rbp Top/Some
  containment: Top only in Top, Some fits Top, Some in Some by subset) → else
  `interval_inconsistent` at source pc. Entry `[0,0] ⊆ claimed(entry)` and rbp Top at entry.
- Accesses (§2.4 literal): `loD=lo−disp`, `hiD=hi−disp`, `max(0, hiD+w) <= φ → frame_bound`;
  store with `hiD < 0 → access_above_entry`; `[rbp+disp]` with rbp Top → `fp_unknown`;
  `rsp`-relative `disp < 0` in a function containing any `CallRel`/`CallInd` → `red_zone_call`.
  Reads above entry allowed. Non-stack-base memory operands are ignored for the stack bound.
- CFG termination: any fall-through past `entry+size` → `decode_overrun`.
- Calls: `CallRel` target must equal ≥1 `FuncCert.entry` (`target_unknown`); `CallInd`/`JmpInd`
  targets present/ascending/unique/ids exist (`indirect_empty`/`target_set`/`target_unknown`).
  Static closure for `call/jmp [rip+disp]` (and any indirect whose `mem_kind == "mem_rip"`):
  read 8-byte slot from `PF_W`-clear PT_LOAD at link time (RELATIVE addend if present, else raw
  bytes); value must be an entry and every alias id at that entry must be listed → else
  `target_closure`. Register-indirect `call rax`: well-formedness only (closure is `L2.dyn`).

### 2.5 Probe / window / dynamic (§2.6, §1.4)

- **P1** is the interval/access/call/ret checks above.
- **P2 (move-first window)** in both policies: forward hull of net rsp lowering since the last
  guard reset (`s ∈ [0, reserve]`, clamped at 0; push/sub/lea-lowering/call add, pop/add/lea-raising
  subtract, dynamic site adds `max_delta`; join = max). A `Guard` is `cmp rsp,r15` (REX.W, either
  operand order, `39`/`3B`) whose fall-through next instruction is a `Jcc` whose target is outside
  the function region (trap branch exits; allowed for a `Jcc` only when directly preceded by such
  a Guard). On the fall-through edge `s := 0`. Any `out_s > 4112` → `window_exceeded` at the pc.
  `W_max = max s` returned in `Verdict.meta`; `E_sig + W_max > 4112` → `window_exceeded`.
- **P3 explicit policy** (`probe_policy="explicit"`): every `SubRspImm imm >= 4096` and
  `LeaRsp` lowering `-disp >= 4096` needs a `ProbeWitness` (`probe_missing`); probes ascending
  unique (`probe_order`); witness `drop_pc` must be a positive lowering (`probe_unexpected`);
  `touch_pcs` non-empty, `len(ks)==len(touch_pcs)`, `touch_pcs` exactly the consecutive preceding
  instructions of `drop_pc` (`probe_order`); `k1 <= 4096`, strictly increasing, gaps `<= 4096`,
  `drop − k_m <= 4096` (`probe_gap`; non-increasing → `probe_order`); each touch pc is a stack
  store (`StackOp` with `is_write`) whose implied depth interval (rsp or rbp) contains `k_i`
  (`probe_order`); no control transfer collected in `branch_map` from outside the sequence
  targets any `q_i` or `drop_pc` → `probe_predecessor` (branch_map includes direct `JmpRel`/`Jcc`
  targets, `CallRel` targets, resolved RIP-relative indirect targets, and register `JmpInd`
  target entries). `claim` policy requires `probes == []` → else `probe_unexpected`.
- **Dynamic (stage L1 prototype interpretation)**: `NonConstRsp` pc with no `DynEntry` →
  `unsupported_rsp` (A29). `DynEntry` pc must be a decoded `NonConstRsp` instruction (not a start →
  `dynamic_uncovered`; listed on non-dynamic instruction → `dynamic_witness`); ordering/dupes →
  `malformed`. `kind == "tls"` → `tls_charge`. `scope`/`alloc`: witness `literal` accepted only for
  `mov rsp, imm` with `imm <= max_delta`; witness `rodata_const` accepted only for
  `mov rsp, [rip+disp]` (8-byte load) where `source` equals the effective address and the 8-byte
  (or 4-byte) word at `source` is readable from a `PF_W`-clear PT_LOAD and `<= max_delta`; else
  `dynamic_witness`. State hull `[lo, hi + max_delta]` (then edge containment enforces `<= φ`).

### 2.6 Reference analyzer (§3, optional deliverable — implemented for small fixtures)

`analyzer.py` emits a real canonical certificate for hand-built ELF fixtures and `V` accepts it:
- decode each function region (same decoder subset; failures are `AnalyzerFailure` diagnostics);
- forward worklist over rsp intervals from entry with Bot for unreached pcs, hull join, crude
  widening after 64 updates per pc to `MAX_PHI`; completion pass seeds unreached pcs with `[0,0]`
  and enlarges until a post-fixpoint on every edge; non-convergence → failure, no partial cert;
- rbp is always claimed Top (absent) — a sound over-approximation; functions accessing through rbp
  fail as `fp_unknown`-class diagnostic (no certificate); bracketed rbp certificates are covered
  by a hand-built positive (P13);
- indirect targets: `call/jmp [rip+disp]` resolved from read-only slot; register-indirect resolved
  by a linear last-write heuristic on `mov reg,[rip+disp]` plus optional `hints` dict; unresolved →
  `unsupported_indirect`;
- `NonConstRsp` → `unsupported_dynamic` (no dynamic cert emitted by analyzer);
- explicit policy: witnesses synthesized from maximal consecutive preceding rsp-based stores,
  gap constraints checked, else diagnostic;
- `φ(f) = max(8, claimed hi over pcs, push hi+16, pop hi+8, call lo+8, access hiD+w)`; design §1.7
  fixture gives `φ(main)=32, φ(f)=48, φ(g)=8, φ(f44)=44` matching the hand calculation;
- analyzer metadata `name="certcheck-analyzer"`, `version="0.1.0"`, `sha256 = SHA-256 of analyzer.py`.
- CLI `python -m certcheck <elf> <cert>` smoke-tested on the base fixture: rc 0, accepted JSON.

---

## 3. Test suite and exact output

Command: `cd /d D:\rq1-work\work-checker && python -m unittest discover -s tests -v`
(saved byte-for-byte in `D:\rq1-work\work-checker\tests\last_run.txt`).

```text
test_A10_init_array (test_certcheck.TestAttackTable.test_A10_init_array) ... ok
test_A11_writable_text (test_certcheck.TestAttackTable.test_A11_writable_text) ... ok
test_A12_icf_alias (test_certcheck.TestAttackTable.test_A12_icf_alias) ... ok
test_A13_stripped_symbols (test_certcheck.TestAttackTable.test_A13_stripped_symbols) ... ok
test_A14_huge_targets_array_resource_limit (test_certcheck.TestAttackTable.test_A14_huge_targets_array_resource_limit) ... ok
test_A15_lo_plus_minus_one (test_certcheck.TestAttackTable.test_A15_lo_plus_minus_one) ... ok
test_A16_targets_empty (test_certcheck.TestAttackTable.test_A16_targets_empty) ... ok
test_A17_target_omitted_closure (test_certcheck.TestAttackTable.test_A17_target_omitted_closure) ... ok
test_A18_frame_bound_47 (test_certcheck.TestAttackTable.test_A18_frame_bound_47) ... ok
test_A19_add_rsp_over_restore (test_certcheck.TestAttackTable.test_A19_add_rsp_over_restore) ... ok
test_A1_patch_sub_rsp_imm8 (test_certcheck.TestAttackTable.test_A1_patch_sub_rsp_imm8) ... ok
test_A1b_patch_sub_rsp_imm32_to_0x2000 (test_certcheck.TestAttackTable.test_A1b_patch_sub_rsp_imm32_to_0x2000) ... ok
test_A20_ret_at_depth_8 (test_certcheck.TestAttackTable.test_A20_ret_at_depth_8) ... ok
test_A21_misaligned_call_depth_32 (test_certcheck.TestAttackTable.test_A21_misaligned_call_depth_32) ... ok
test_A22_red_zone_with_call (test_certcheck.TestAttackTable.test_A22_red_zone_with_call) ... ok
test_A23_makeroom_window (test_certcheck.TestAttackTable.test_A23_makeroom_window) ... ok
test_A24_plain_drop_explicit_missing (test_certcheck.TestAttackTable.test_A24_plain_drop_explicit_missing) ... ok
test_A25_probe_non_monotone_and_gap (test_certcheck.TestAttackTable.test_A25_probe_non_monotone_and_gap) ... ok
test_A26_jmp_into_probe_sequence (test_certcheck.TestAttackTable.test_A26_jmp_into_probe_sequence) ... ok
test_A27_budget_mutations (test_certcheck.TestAttackTable.test_A27_budget_mutations) ... ok
test_A28_rbp_unknown_after_pop (test_certcheck.TestAttackTable.test_A28_rbp_unknown_after_pop) ... ok
test_A29_sub_rsp_rax_no_dynamic (test_certcheck.TestAttackTable.test_A29_sub_rsp_rax_no_dynamic) ... ok
test_A2_patch_direct_call_target (test_certcheck.TestAttackTable.test_A2_patch_direct_call_target) ... ok
test_A30_noncanonical_json (test_certcheck.TestAttackTable.test_A30_noncanonical_json) ... ok
test_A31_data_byte_changed_outside_code (test_certcheck.TestAttackTable.test_A31_data_byte_changed_outside_code) ... ok
test_A32_old_cert_on_opt_image (test_certcheck.TestAttackTable.test_A32_old_cert_on_opt_image) ... ok
test_A3_explicit_probe_deleted (test_certcheck.TestAttackTable.test_A3_explicit_probe_deleted) ... ok
test_A4_insert_nop_and_shift_pcs (test_certcheck.TestAttackTable.test_A4_insert_nop_and_shift_pcs) ... ok
test_A5_swap_frame_bounds (test_certcheck.TestAttackTable.test_A5_swap_frame_bounds) ... ok
test_A6_certificate_from_another_build (test_certcheck.TestAttackTable.test_A6_certificate_from_another_build) ... ok
test_A7_truncated_elf (test_certcheck.TestAttackTable.test_A7_truncated_elf) ... ok
test_A8_jmp_into_middle_of_instruction (test_certcheck.TestAttackTable.test_A8_jmp_into_middle_of_instruction) ... ok
test_A9_irelative (test_certcheck.TestAttackTable.test_A9_irelative) ... ok
test_R_access_above_entry (test_certcheck.TestExtraRejects.test_R_access_above_entry) ... ok
test_R_budget_math (test_certcheck.TestExtraRejects.test_R_budget_math) ... ok
test_R_decode_overrun (test_certcheck.TestExtraRejects.test_R_decode_overrun) ... ok
test_R_duplicate_and_unsorted_ids (test_certcheck.TestExtraRejects.test_R_duplicate_and_unsorted_ids) ... ok
test_R_dynamic_entries (test_certcheck.TestExtraRejects.test_R_dynamic_entries) ... ok
test_R_dynamic_needed_and_init (test_certcheck.TestExtraRejects.test_R_dynamic_needed_and_init) ... ok
test_R_elf_bounds_variants (test_certcheck.TestExtraRejects.test_R_elf_bounds_variants) ... ok
test_R_elf_header_variants (test_certcheck.TestExtraRejects.test_R_elf_header_variants) ... ok
test_R_entry_unknown (test_certcheck.TestExtraRejects.test_R_entry_unknown) ... ok
test_R_frame_bound_access (test_certcheck.TestExtraRejects.test_R_frame_bound_access) ... ok
test_R_frame_bound_below_8 (test_certcheck.TestExtraRejects.test_R_frame_bound_below_8) ... ok
test_R_interp (test_certcheck.TestExtraRejects.test_R_interp) ... ok
test_R_interval_domain (test_certcheck.TestExtraRejects.test_R_interval_domain) ... ok
test_R_interval_overflow (test_certcheck.TestExtraRejects.test_R_interval_overflow) ... ok
test_R_malformed_schema (test_certcheck.TestExtraRejects.test_R_malformed_schema) ... ok
test_R_missing_pc_and_extra_pc (test_certcheck.TestExtraRejects.test_R_missing_pc_and_extra_pc) ... ok
test_R_overlap_function_region (test_certcheck.TestExtraRejects.test_R_overlap_function_region) ... ok
test_R_rsp_not_exact_call (test_certcheck.TestExtraRejects.test_R_rsp_not_exact_call) ... ok
test_R_sig_plus_wmax_exceeds_reserve (test_certcheck.TestExtraRejects.test_R_sig_plus_wmax_exceeds_reserve) ... ok
test_R_tail_call_and_rsp_not_exact (test_certcheck.TestExtraRejects.test_R_tail_call_and_rsp_not_exact) ... ok
test_R_target_set_and_unknown (test_certcheck.TestExtraRejects.test_R_target_set_and_unknown) ... ok
test_R_targets_on_non_indirect (test_certcheck.TestExtraRejects.test_R_targets_on_non_indirect) ... ok
test_R_unsorted_or_duplicate_dynamic (test_certcheck.TestExtraRejects.test_R_unsorted_or_duplicate_dynamic) ... ok
test_R_unsupported_instr_and_decode (test_certcheck.TestExtraRejects.test_R_unsupported_instr_and_decode) ... ok
test_R_unsupported_instr_before_pc_mismatch (test_certcheck.TestExtraRejects.test_R_unsupported_instr_before_pc_mismatch) ... ok
test_R_unsupported_operand (test_certcheck.TestExtraRejects.test_R_unsupported_operand) ... ok
test_R_unsupported_rsp_forms (test_certcheck.TestExtraRejects.test_R_unsupported_rsp_forms) ... ok
test_R_version (test_certcheck.TestExtraRejects.test_R_version) ... ok
test_R_window_accumulates_without_guard (test_certcheck.TestExtraRejects.test_R_window_accumulates_without_guard) ... ok
test_R_window_exceeded_via_guard_reset_small (test_certcheck.TestExtraRejects.test_R_window_exceeded_via_guard_reset_small) ... ok
test_P10_memcall_pointer_slot_accepts (test_certcheck.TestPositives.test_P10_memcall_pointer_slot_accepts) ... ok
test_P11_sections_ignored_accepts (test_certcheck.TestPositives.test_P11_sections_ignored_accepts)
A13: garbage section header fields are ignored; symbols are never read. ... ok
test_P12_budget_corrected_arithmetic_accepts (test_certcheck.TestPositives.test_P12_budget_corrected_arithmetic_accepts)
E_rt >= 16 (not including reserve); threshold = B_root + E_rt + E_sig. ... ok
test_P13_bracketed_rbp_tracking_and_pop_rbp (test_certcheck.TestPositives.test_P13_bracketed_rbp_tracking_and_pop_rbp)
A certificate with rbp_lo/rbp_hi claims and pop rbp -> Top is accepted. ... ok
test_P14_dynamic_scope_hull_accepts (test_certcheck.TestPositives.test_P14_dynamic_scope_hull_accepts)
Stage-L1 dynamic site listed with a verifiable rodata_const witness. ... ok
test_P15_conditional_branch_intra_and_jump_table (test_certcheck.TestPositives.test_P15_conditional_branch_intra_and_jump_table)
Jcc intra-function edges and an intra-function jump-table JmpInd target. ... ok
test_P16_explicit_probe_witness_wrong_order_paths (test_certcheck.TestPositives.test_P16_explicit_probe_witness_wrong_order_paths) ... ok
test_P1_base_fixture_accepts (test_certcheck.TestPositives.test_P1_base_fixture_accepts) ... ok
test_P2_worked_example_bytes_and_hand_calculation (test_certcheck.TestPositives.test_P2_worked_example_bytes_and_hand_calculation)
Design section 1.7: f is 38 bytes, entry 0x401100, phi(f)=48. ... ok
test_P3_alias_two_ids_one_entry_accepts (test_certcheck.TestPositives.test_P3_alias_two_ids_one_entry_accepts)
A12: ICF alias ids 2 and 4 at 0x401200; targets list both. ... ok
test_P4_red_zone_without_call_accepts (test_certcheck.TestPositives.test_P4_red_zone_without_call_accepts)
A22 half 2: red-zone store without a call is accepted when phi covers it. ... ok
test_P5_probe_explicit_one_touch_accepts (test_certcheck.TestPositives.test_P5_probe_explicit_one_touch_accepts) ... ok
test_P6_probe_explicit_two_touches_accepts (test_certcheck.TestPositives.test_P6_probe_explicit_two_touches_accepts) ... ok
test_P7_plain_drop_accepted_under_claim_policy (test_certcheck.TestPositives.test_P7_plain_drop_accepted_under_claim_policy)
A24 positive half. ... ok
test_P8_inserted_nop_reanalyzed_accepts (test_certcheck.TestPositives.test_P8_inserted_nop_reanalyzed_accepts)
A4 positive half: nop inserted at f entry, fresh certificate accepts. ... ok
test_P9_opt_variant_reanalyzed_accepts (test_certcheck.TestPositives.test_P9_opt_variant_reanalyzed_accepts)
A32 positive half: -O3-style main reanalyzed accepts. ... ok

----------------------------------------------------------------------
Ran 79 tests in 0.258s

OK
```

(`python -m unittest discover -s tests` without `-v` prints only `Ran 79 tests in 0.2xx s / OK`.)

---

## 4. Attack-table coverage (design §2.11)

All 32 rows have a dedicated test; observed primary codes after mutation:

| ID | Test | Observed primary code(s) | Expected per design |
|---|---|---|---|
| A1 | `test_A1_patch_sub_rsp_imm8`, `test_A1b_patch_sub_rsp_imm32_to_0x2000` | old cert `hash_mismatch`; rehashed imm8 `0x20→0x7f` → `interval_inconsistent`; rehashed imm32 `0x20→0x2000` → `interval_inconsistent` | `hash_mismatch`; rehashed `interval_inconsistent` |
| A2 | `test_A2_patch_direct_call_target` | old cert `hash_mismatch`; rehashed → `target_unknown` | `hash_mismatch`; `target_unknown` |
| A3 | `test_A3_explicit_probe_deleted` | witness removed → `probe_missing`; corrupted `touch_pcs` → `probe_order`; explicit cert under claim → `probe_unexpected` | `probe_missing`/`probe_order` (+`probe_unexpected` under claim) |
| A4 | `test_A4_insert_nop_and_shift_pcs` | nop-prefixed f: old cert `hash_mismatch`; rehashed old cert `missing_pc`; cert-only pc shift `missing_pc`; fresh cert accepts (P8) | `hash_mismatch`/`missing_pc` |
| A5 | `test_A5_swap_frame_bounds` | swapped φ f↔f44 (48↔44) → `frame_bound` | `frame_bound` |
| A6 | `test_A6_certificate_from_another_build` | `hash_mismatch` | `hash_mismatch` |
| A7 | `test_A7_truncated_elf` | 50% and 90% truncation (cert rebound) → `elf_bounds`; old cert → `hash_mismatch` | `elf_bounds`/`decode` |
| A8 | `test_A8_jmp_into_middle_of_instruction` | `decode_mid` | `decode_mid` |
| A9 | `test_A9_irelative` | `ifunc` | `ifunc` |
| A10 | `test_A10_init_array` | `init_code` | `init_code` |
| A11 | `test_A11_writable_text` | `PF_W|PF_X` segment and `DT_TEXTREL` both → `writable_text` | `writable_text` |
| A12 | `test_A12_icf_alias`, P3 | alias ids 2,4 at one entry with targets [2,4] accepts; targets [2] (register `call rax`, no static closure) also accepts | Accept if both pass V |
| A13 | `test_A13_stripped_symbols`, P11 | fixture has no sections/symbols; garbage section-header fields ignored → accepts | Accept |
| A14 | `test_A14_huge_targets_array_resource_limit` | 65,537-entry targets array → `resource_limit` | `resource_limit` ≤60 s |
| A15 | `test_A15_lo_plus_minus_one` | `lo+1` and `lo−1` at f pc 0x401108 → `interval_inconsistent` | `interval_inconsistent` |
| A16 | `test_A16_targets_empty` | `targets: []` and missing `targets` at `call rax` → `indirect_empty` | `indirect_empty` |
| A17 | `test_A17_target_omitted_closure` | `call [rip+slot]` fixture: targets [1,2] accepts; targets [2] (true target id 1 omitted) → `target_closure`; targets [1] accepts | `target_closure` |
| A18 | `test_A18_frame_bound_47` | `frame_bound` 48→47 → `frame_bound` at call pc | `frame_bound` |
| A19 | `test_A19_add_rsp_over_restore` | `add rsp,0x20`→`0x21`, rehashed cert → `rsp_underflow` (old cert `hash_mismatch`) | `rsp_underflow` |
| A20 | `test_A20_ret_at_depth_8` | `push rbp; ret`, claimed ret [8,8] → `ret_offset` | `ret_offset` |
| A21 | `test_A21_misaligned_call_depth_32` | call at depth 32 (φ 40) → `align` | `align` |
| A22 | `test_A22_red_zone_with_call`, P4 | `[rsp−16]` store + call → `red_zone_call`; same store without call, φ 32 → accepts | `red_zone_call`; accept without call |
| A23 | `test_A23_makeroom_window` | `lea rsp,[rsp−0x2000]; cmp rsp,r15; jb trap` → `window_exceeded` at lea pc | `window_exceeded` |
| A24 | `test_A24_plain_drop_explicit_missing`, P7 | `sub rsp,0x1000` no probes: claim policy accepts; explicit policy → `probe_missing` | `probe_missing` explicit; accept claim |
| A25 | `test_A25_probe_non_monotone_and_gap` | witness `ks=[4096,4095]` → `probe_order`; `ks=[2048,6200]` → `probe_gap` | `probe_order` |
| A26 | `test_A26_jmp_into_probe_sequence` | `jmp` at pc0 → touch pc4 → `probe_predecessor` at (0, 0x40100c) | `probe_predecessor` |
| A27 | `test_A27_budget_mutations` | reserve 0, threshold+1, `E_rt=15` → `budget_mismatch`; plus overflow and `B_root > MAX_B` in `test_R_budget_math` | `budget_mismatch` |
| A28 | `test_A28_rbp_unknown_after_pop` | `[rbp+0x10]` after `pop rbp` with absent rbp fields → `fp_unknown` at (0, 0x401005) | `fp_unknown` |
| A29 | `test_A29_sub_rsp_rax_no_dynamic` | `sub rsp,rax` no DynEntry → `unsupported_rsp` | `unsupported_rsp` |
| A30 | `test_A30_noncanonical_json` | extra space / trailing newline / swapped image key order → `noncanonical`; scientific number, leading zero, duplicate key, null → `malformed` | `noncanonical`/`malformed` |
| A31 | `test_A31_data_byte_changed_outside_code` | one gap byte in text segment changed, size equal → `hash_mismatch` | `hash_mismatch` |
| A32 | `test_A32_old_cert_on_opt_image` | old cert on 19-byte optimized main → `hash_mismatch`; rehashed old cert → `decode_overrun` (pc/region mismatch; test accepts extra/missing/decode_overrun); fresh analyzer cert accepts (P9) | `hash_mismatch`; then pc/function-map mismatch |

**Test-side substitutions / notes (for transparency):**
- A1 imm8 `0x20→0x7f` (largest positive imm8) plus separate A1b `imm32 0x20→0x2000` to exercise the
  exact design value.
- A3 "delete touch" is tested by removing the witness (`probe_missing`) and corrupting `touch_pcs`
  (`probe_order`); the code bytes are not patched.
- A5 uses an extra fixture function `f44` with `φ=44` (claimed max hi 40, access bound 44) so the
  swap 48↔44 keeps claimed states inside the new φ and the rejection is specifically `frame_bound`
  at f's call site (swapping 48 with main's 32 would fail earlier as `interval_domain` hi > φ).
- A7: the initial fixture's 0x4000-byte file had unreferenced tail padding such that a 90%
  truncation was still a structurally valid ELF (accepted). `PT_DYNAMIC` was moved to file offset
  `0x3f00` so both 50% and 90% truncations cut referenced segment bytes → `elf_bounds`.
- A12: for register `call rax`, omitting an alias id from `targets` is **not** rejected by V (no
  static slot closure; design §2.5(4) assigns containment to `L2.dyn`/`Cover`). Alias closure for
  `call [rip+slot]` is only structurally covered by the memcall closure code, not by an alias test.
- A14 uses 65,537 targets (one over the cap) rather than literal 10^6 entries for suite speed;
  caps are checked before canonical re-serialization/closure, so a 10^6-entry JSON follows the same
  path (`resource_limit`).
- A17 is tested on a separate `call [rip+disp32]` fixture (memcall); the §1.7 `call rax` is
  register-indirect.
- A32's rehashed old certificate produces `decode_overrun` because the old main region size (24)
  runs past the new 19-byte optimized body into zero padding; this is a pc/region mismatch.

Additional rejection codes exercised by `TestExtraRejects` (16 tests) and `TestPositives` (16):
`malformed` (unknown/missing key, bool, null, rbp pair, duplicate key, BOM, unpaired rbp),
`version`, `resource_limit` (targets cap), `duplicate_id`, `unsorted_id`, `entry_unknown`,
`target_set`, `target_unknown` (bad id and bad direct call/jmp), `malformed` targets-on-non-indirect,
`missing_pc`/`extra_pc`, `interval_domain`, `interval_overflow`, `rsp_not_exact`,
`unsupported_rsp` (mov rsp,rbp; pop rsp), `unsupported_operand` (lea GPR from rbp; indexed stack
operand), `unsupported_instr` (leave, ret imm16, ud2, syscall, int3, SSE), `decode` (0x06, FF /3),
`decode_overrun`, `access_above_entry`, `frame_bound` (access, φ<8), `budget_mismatch` (threshold+1,
reserve 4111, E_rt 15, reserve double-counted), `elf_header` (magic/class/data/type/machine),
`elf_bounds` (misaligned PT_LOAD, bad e_phoff, reloc type 99), `interp`, `dynamic_needed`,
`init_code` (DT_INIT/DT_FINI), `ifunc`, `writable_text`, `tls_charge`, `dynamic_witness` (word >
max_delta, wrong source, literal mismatch, writable source), `malformed` (duplicate dynamic),
`window_exceeded` (E_sig+W_max), `tail_call`, `rsp_not_exact` (tail jmp), `decode_mid` (overlapping
region), plus accepts for Guard-reset small drop, dynamic hull self-loop, Jcc intra, and
intra-function jump-table `jmp [rip+slot]`.

Coverage of the 50 frozen codes in source: every code of §2.10 is emitted by at least one branch;
`missing_pc_invariant` is a defensive branch (unreachable while pc alignment rejects first);
`window_exceeded` doubles for `E_sig + W_max > reserve`.

---

## 5. Supported opcodes, rejected opcodes, known gaps

### 5.1 Supported opcode table (decoder `decode.py`; optional single REX `40–4F`)

| Encoding | Instruction | Class / note |
|---|---|---|
| `90` (+REX) | nop / xchg rax,rax | Neutral |
| `50–57` | push r64 | Push |
| `58–5F` | pop r64 (`5C` pop rsp → NonConstRsp/pop_rsp) | Pop; `pop rbp` rbp := Top |
| `68`, `6A` | push imm32 / imm8 | Push |
| `E8` | call rel32 | CallRel |
| `E9`, `EB` | jmp rel32 / rel8 | JmpRel |
| `70–7F`, `0F 80–8F` | jcc rel8 / rel32 | Jcc |
| `C3` | ret | Ret |
| `88 89 8A 8B` | mov r/m,r / r,r/m (8/32/64) | Neutral / StackOp / MovRbpRsp / OtherRbpWrite / NonConstRsp |
| `C6 /0`, `C7 /0` | mov r/m, imm8/imm32 | Neutral / StackOp / OtherRbpWrite / NonConstRsp (`mov rsp,imm`) |
| `B0–B7` | mov r8, imm8 | Neutral; REX+spl/bpl → NonConstRsp/OtherRbpWrite |
| `B8–BF` | mov r32/64, imm32/imm64 | Neutral / OtherRbpWrite / NonConstRsp |
| `8D` | lea r, m | LeaRsp (`lea rsp,[rsp+disp]`), LeaRbp (`lea rbp,[rsp+disp]`), Neutral, OtherRbpWrite, NonConstRsp, `unsupported_operand` for GPR←stack address |
| `80 81 83` /0–/7 | group-1 imm ALU (add,or,adc,sbb,and,sub,xor,cmp) | SubRspImm/AddRspImm (add/sub rsp imm with REX.W), Neutral/OtherRbpWrite/StackOp/NonConstRsp |
| `00–3D` r/m forms, `84 85` | add/or/adc/sbb/and/sub/xor/cmp, test | Neutral / StackOp / OtherRbpWrite / NonConstRsp / Guard (`cmp rsp,r15`, REX.W, `39`/`3B`) |
| `F6 F7` /0–/7 | test/not/neg/mul/imul/div/idiv | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `FE FF` /0,/1 | inc/dec r/m8 / r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `FF /2`, `FF /4` | call/jmp r/m64 | CallInd/JmpInd (reg, [rip+disp], [rsp/rbp+disp], other memory) |
| `FF /6` reg | push r/m64 (register) | Push (`FF /6` memory → `unsupported_instr`) |
| `C0 C1 D0–D3` /4–/7 | shl/shr/sar imm8/1/CL | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `63` | movsxd | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `0F B6 B7 BE BF`, `0F AF` | movzx/movsx, imul r,r/m | Neutral / StackOp / OtherRbpWrite / NonConstRsp |
| `0F 1F /0` | multi-byte nop | Neutral |
| `98 99 9E 9F F5 F8 F9 FC FD` | cbw/cwde/cdqe, cdq/cqo, sahf/lahf, cmc/clc/stc/cld/std | Neutral |
| `F3 0F 1E FA` | endbr64 | Neutral (special case) |

`NonConstRsp` forms produced: `mov_rsp_reg`, `mov_rsp_mem_rip`, `mov_rsp_mem_other`, `pop_rsp`,
`lea_rsp_base`, `alu_rsp_reg`, `movzx_rsp`, `mov_rsp_imm`, `partial_rsp` (spl partial writes),
`sub_rsp_reg`-style ALU through `alu_rsp_reg`. `push r/m64 register`, `FF /6` mod=3 is Push.

### 5.2 Rejected outright

- `unsupported_instr`: `enter`, `leave`, `ret imm16` (`C2`), far call/jmp/ret (`9A EA CA CB`),
  string ops `A4–AF`, `xlat`, `syscall` (`0F 05`), `int` (`CD`), `int3` (`CC`), `ud2` (`0F 0B`),
  `hlt`, `pushfq/popfq` (`9C/9D`), `loop*`/`jrcxz` (`E0–E3`), `xchg` (`86/87`), `FF /6` memory,
  `8F` pop r/m, `8C/8E` segment moves, `cli/sti` (`FA/FB`), all SSE/AVX/x87 (`0F xx` not listed),
  rotations (`D0–D3 /0–/3`), `0x66`/`0x67`/segment/LOCK/`F2` prefixes (except endbr64), `F3`
  without endbr64.
- `decode`: invalid long-mode opcodes (`06,07,0E,16,17,1E,1F,27,2F,37,3F,60,61,62,82,9A,CE,D4,D5,
  D6,EA,F1`), bad ModRM extension (`C6/C7 ≠ /0`, `FE ∉ {/0,/1}`, `FF /3,/5,/7`, group-3 ext > 7,
  `0F 1F ≠ /0`), `lea` with register operand, instructions > 15 bytes, plus unlisted single-byte
  opcodes falling through to the final `decode`.
- `unsupported_operand`: `[rsp/rbp + index*scale]` (stack base with non-none index);
  `lea GPR,[rsp/rbp+disp]`; `mov/alu GPR ← rsp/rbp` (stack pointer escape into another GPR);
  byte `spl/bpl` read into another GPR.
- `decode_overrun`: instruction extends past the certified region end (and `size == 0`).
- Register-indirect behaviour: `call rax` (CallInd reg) well-formed targets only; `jmp rax`
  (JmpInd reg) treated as indirect tail jump requiring exact depth 0 (`rsp_not_exact`/`tail_call`).

### 5.3 Known gaps / prototype interpretations vs the design

1. **P2 window semantics.** Kept in both policies (per design §2.6/task instruction) even though
   `esig-probing-memo` §3.2 recommends dropping `W_max` from the default. `s` is implemented as the
   net lowering hull clamped at 0 (adds/pops undo), joined by max; `E_sig + W_max > reserve` rejects
   `window_exceeded` (design lists it as verdict metadata; no dedicated code exists).
2. **Guard recognition.** Only `cmp rsp,r15` (REX.W, `39`/`3B`, either order) immediately followed
   by a `Jcc` whose target is **outside** the function region. `cmp rax,r15` test-first `LowerStack`
   guards and in-function trap blocks are not recognized as resets (the former hits
   `unsupported_rsp` at `mov rsp,rax` unless a `DynEntry` exists).
3. **Dynamic entries (stage L1).** Only `mov rsp, imm` (literal witness) and `mov rsp,[rip+disp]`
   (rodata_const witness) are verifiable; `sub rsp, reg`, `lea rsp,[rbp−reg]`, and other non-constant
   forms have no lowering semantics under a DynEntry (`literal` on them → `dynamic_witness`).
   `scope`/`alloc` both use the `[lo, hi+max_delta]` hull. `dynamic_uncovered` is emitted only for a
   `DynEntry.pc` that is not a decoded start; an unlisted dynamic site rejects `unsupported_rsp`
   (A29 pre-registered). This matches the design's "stage L1, outside M2 first fragment" status.
4. **Indirect targets.** Static closure only for `[rip+disp]` read-only pointer slots. Register
   `call rax` cannot be resolved from bytes; `CallInd` target list is not checked against a
   register provenance. `JmpInd` register jump tables inside a function are not modeled (treated as
   tail jump). `JmpInd [rip+slot]` pointing to a decoded pc inside the function is accepted as an
   intra jump table if `targets` contains the containing function's id; the window pass does not
   follow that resolved intra edge (it only propagates along fall-through/Jcc/JmpRel edges).
   `JmpInd` with an unreadable/writable slot is accepted on well-formedness alone.
5. **Unreachable pcs.** The checker requires every pc's `out` to fit its successor's claim even when
   unreachable; the analyzer's completion pass seeds unreached pcs with `[0,0]` and enlarges claims
   to a post-fixpoint. No least-fixpoint / narrowing is done; widening after 64 updates is crude
   (loops with positive net lowering widen to `MAX_PHI` and then fail exactness).
6. **rbp precision.** Analyzer always claims rbp Top (absent); it cannot emit certificates for
   functions with `[rbp+disp]` accesses or rbp reads (diagnostic `fp_unknown`). `V` supports
   `rbp_lo/rbp_hi` claims fully (P13 positive uses a hand-built cert; bracketed access bound uses
   `[rbp_lo−disp, rbp_hi−disp]`).
7. **Push bound.** Implemented literally as design table: `hi+8 <= φ` and push access
   `[hi+8, hi+16) <= φ` (so `φ ≥ 16` at depth 0 for a push). Return slot at call is `lo+8 <= φ`.
8. **Access-range convention.** Implemented literally `[loD, hiD+w)` with `loD = lo−disp`,
   `hiD = hi−disp`, `max(0, hiD+w) <= φ`, store-above-entry iff `hiD < 0`. (This is the design's
   convention; it is conservative by `w` and does not flip with address direction.)
9. **ELF/relocation details.** `R_X86_64_NONE` is rejected as an unknown relocation type (strict
   reading of "other RELATIVE accepted; unknown types → elf_bounds"). PT_LOAD `p_vaddr+memsz` is
   bounded by `MAX_ADDR = 2^40` (design mentions `< 2^48`); `p_align`/`e_phoff` alignment not checked.
   `DT_INIT_ARRAY` non-empty requires both nonzero val and nonzero size tag.
10. **Resource step budget.** The `10^8` elementary-step wall-clock cap is not literally counted;
    work is bounded structurally (cert/image byte caps, total instructions `2^26`, JSON depth 8,
    window fixpoint step cap 2,000,000 per function, analyzer step cap 20,000,000). JSON parser is
    recursive with bounded depth ≤ 8 rather than iterative.
11. **`L3` items out of scope.** `Handshake_code(E, B)` (preamble bytes vs threshold, `exit_group`,
    `S0−r15` compare, `main entry rsp = S0−8`, `E_rt^A = 16+X_rt`), `TableAgree(φ,w,p)`, `Cover`,
    `Side`, vDSO/signal regime are not checked by `V` (only budget arithmetic + `reserve == 4112`).
    `covers` non-empty rejects `malformed` (v1 keeps covers empty/absent).
12. **Instruction subset breadth.** Real Rattle output may contain SSE/AVX moves (design lists
    `sse/avx load/store` as `StackOp`), `leave` (design `[check]`), `rep movs`, `xchg`, `pushfq`,
    `popfq`, `cmov*` (`0F 4x`), `bt*`, `setcc`, `0F B0/B1 cmpxchg/xadd`, `66`-prefixed forms —
    all currently `unsupported_instr`. The 0F two-byte table only has Jcc, 1F nop, B6/B7/BE/BF,
    AF. `0x66 0x90`/multi-byte alignment nops with 66 prefix are rejected.
13. **Memory operand base tracking.** Only `rsp`/`rbp` bases are stack accesses; `lea`/`mov`/`alu`
    that copy `rsp`/`rbp` into another GPR are rejected conservatively; loads from `[rsp]` into
    `rsp` (`mov rsp,[rsp+disp]`) are NonConstRsp without the stack-read bound being checked.
14. **`call [mem_stack]`/`jmp [mem_stack]`** check an 8-byte stack read; `call [mem_other]` has no
    stack effect and is well-formedness only.
15. **Analyzer limits:** no jump-table synthesis for `JmpInd` `[reg*8+table]`; only provenance from
    `mov reg,[rip+disp]`; no widening-narrowing; no rbp precision; no dynamic entries; explicit
    probe synthesis picks the maximal contiguous store run immediately before the drop and refuses
    if gap conditions fail.

---

## 6. Integration notes (copy into `prototype/cert-checker/`)

1. Copy the two directories preserving the flat layout:
   `D:\rq1-work\work-checker\certcheck\` → `<target>/prototype/cert-checker/certcheck/`
   and `D:\rq1-work\work-checker\tests\` → `<target>/prototype/cert-checker/tests/`
   (drop `tests/last_run.txt` or keep as recorded output). `README.md` may go alongside.
   No build step, no third-party packages; Python ≥3.10 (tested on 3.13.14), stdlib only.
2. Run from `prototype/cert-checker/`: `python -m unittest discover -s tests`. The tests add
   `ROOT` and `tests/` to `sys.path` themselves, so flat `import fixtures` / `import elfbuild`
   works under `discover -s tests` without `tests/__init__.py`.
3. Programmatic entry points:
   - `from certcheck.checker import check; v = check(elf_bytes, cert_bytes, probe_policy="claim")`
     returns `certcheck.errors.Verdict(accepted, code, at=(mir_id, pc)|None, detail, meta)`;
     `meta` has `phi` (dict mir_id→frame_bound), `w_max`, `E_sig`, `threshold`, `reserve`.
   - CLI: `python -m certcheck path/to/prog.elf path/to/prog.cert [--policy claim|explicit]`
     (exit 0 accept, 1 reject; prints one JSON line).
   - Reference analyzer: `from certcheck.analyzer import analyze, FuncSpec, AnalyzerFailure;
     cert, cert_bytes = analyze(elf_bytes, [FuncSpec(mir_id, entry, size), ...], root_id,
     hints={pc: [ids]}, probe_policy="claim")`. It raises `AnalyzerFailure(cls, detail, at)` and
     never returns a partial certificate. Call `check(elf_bytes, cert_bytes)` after emission;
     `cert_bytes` is already canonical, `cert_sha256 = sha256(cert_bytes)`.
4. `Verdict.at` is `(mir_id, pc)` for function-level rejects, `None` for parse/image/budget/ELF/
   global ordering rejects. Codes are the frozen §2.10 strings; the test suite asserts the exact
   primary code for every attack row (A12/A24/A22 have both accept and reject assertions).
5. Keep the prototype as a reference model only: the design's §5 order calls for formal `Cert`/
   `Elf`/`Decode`/`Dom`/`Valid` modules and `V_sound` in AnTT; this Python checker is the
   behavioral oracle for those proofs (`L2.decode` agreement can be tested by differential
   decoding against this table). The analyzer is untrusted by construction and its diagnostics
   map to the design §3.6 classes (`unsupported_dynamic`, `unsupported_indirect`, `decode`,
   `interval`, `probe`, `elf`, `root`, `rsp_not_exact`, `align`, `fp_unknown`, `red_zone_call`,
   `access_above_entry`, `target_unknown`, `tail_call`, `ret_offset`, `rsp_underflow`).
6. Fixture ELF layout assumptions (builder `tests/elfbuild.py`): ET_DYN, text PT_LOAD at file
   `0x1000`/vaddr `0x401000` (R|X), rodata at `0x2000`/`0x402000` (R), optional data at
   `0x3000`/`0x403000` (R|W), `PT_DYNAMIC` at `0x3f00`/`0x403f00` (R|W), file size `0x4000`.
   The worked-example pointer slot is at `0x402000` with `R_X86_64_RELATIVE` addend `0x401200`
   and the RELA table at `0x402100` (the design's example displacement `0xee3` was adjusted to
   `0xee2` so `mov rax,[rip+disp]` at `0x401117` reads `0x402000` exactly: next RIP `0x40111e`).
