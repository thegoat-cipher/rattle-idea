# RQ1 evaluation plan (E1'–E12') and the `STACK-BOUNDED` manifest

Status: revised draft (2026-12-30) for the paper's §7 and the P3.5 artifact. Paths refer to
`anthropics/rattle` @ `3237c14` unless marked proposed. **[proposed]** = harness design;
**[check]** = depends on how the prototype/M1 lands. All numbers marked *envelope* are
planning targets, **not results**. No proved analyzer, executable checker, real x86-64 ELF
checker, or runtime preamble exists; a Python reference checker prototype
(`prototype/cert-checker/`, **838/838 tests, no skips**: 2026-12-30 round 10 + red-team round 10 + red-team round 10b + red-team round 10c + red-team round 10d (rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups, +43 `tests/test_round10_decoder.py`; 9 soundness bug classes fixed RT10-1..RT10-9, +22 `tests/test_redteam_round10.py`; reports `research/checker-round10-2026-12-30.md`, `research/redteam-round10-2026-12-30.md`, `research/integrate4-round10-2026-12-30.md`; red-team round 10b fixes 4 soundness bug classes (`research/redteam-round10b-2026-12-30.md`, +15 `tests/test_redteam_round10b.py`); red-team round 10c fixes 4 soundness bug classes — xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation (`research/redteam-round10c-2026-12-30.md`, +18 `tests/test_redteam_round10c.py`); red-team round 10d fixes 8 finding groups — ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched mov rsp,reg restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance (`research/redteam-round10d-2026-12-30.md`, +32 `tests/test_redteam_round10d.py`, 3 stale expectations updated)); 2026-12-29 round 7 + red-team fixes + round 8 constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32 in `tests/test_constprop_round7.py`, real-ELF RELRO/dynamic/symbol shapes +38 in `tests/test_round7_elf_shapes.py`, hardening folded const-index restore + component-wise rbp widening + manifest/CODES audit +30 in `tests/test_hardening_round7.py`/`tests/test_tooling.py`, red-team fixes +19+29, round 8 bitwise/not/neg/imul constprop + decoder forms + deterministic fuzz +22+21+10, E7 prep `scripts/e7_real_elf_prepare.sh` + `backend_forms_pie` fixture sha256 `78adf329...` +9 in `tests/test_e7_backend_forms.py`; combined fixture 15 certified functions mir 0..14 (incl. `const_prop_chain` @0x1680 phi 72, `bitwise_const_chain` @0x16C0 phi 72, `backend_ops_round8` @0x1780 phi 72) + 9 probes mir 15..23 (incl. `imul_overflow_probe` @0x1800→0x1811), TEXT_SPAN 0xA00, elf sha256 `ba79a5bf...`, plan sha256 `23e5cce3...`; limits: straight-line const scope only, `.data.rel.ro` not a `ro_bytes` dynamic-witness source, DT_NEEDED/PT_INTERP/TEXTREL/writable+exec PT_LOAD/nonzero init-fini still rejected, symbol discovery needs section headers, `p_align` < 4096 uses 4096 congruence, no proved x86 checker, E7 real-ELF needs Linux x86_64 host; red-team fixes (32-bit stack-base `lea`, high-byte reg canonicalization, page-granular multi-RELRO and overlapping PT_LOAD rejection; reports `research/redteam-constprop-2026-12-29.md`, `research/redteam-elf-2026-12-29.md`) and round 8 (constprop bitwise and/or/xor, not/neg, imul2/imul3 signed with overflow/min-int drops; decoder cmovcc/setcc/bsf/bsr/bt*/prefetch/movq/accumulator-immediate forms; deterministic fuzz suite; reports `research/checker-round8-2026-12-29.md`) extend it to 708/708; the 2026-12-30 round 10 + red-team round 10 + round 10b + round 10c + red-team round 10d extend it to 838/838 (see above); 2026-12-27 round 6 sound intra-block constant propagation — 32 new tests in `tests/test_index_constprop.py` (decode const_op metadata 3, copy propagation 5, zero idiom 3, arithmetic propagation 7, shift propagation 4, kills/partial writes 4, loop/control flow 3, propagation end-to-end 3); decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only; 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`; 2026-12-27 round 5 8 new tests (7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py` `test_fixture_const_index_fold_function`; 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit zero-extension store rejects `access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes kill and reject `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack with escape tracking preserved while provenance index still rejects `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11 (`const_index_fold` @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), TEXT_SPAN 0x800, elf sha256 `48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids 0..11; limits: constants only from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets); round 4 constant-index folding 36 tests in `tests/test_index_constfold.py` (`Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/calls/jumps/rets/leave, `_s64`-reduced folding of `c*scale` into exact stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`; limits: full-width immediate movs only per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets), 2026-12-27 round 3 hardening 13 tests in `tests/test_hardening_round3.py` (fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found), 2026-12-27 round 2 P2 window transient call dip (`CallRel`/`CallInd` peak `s+8` checked against the reserve and included in `W_max`, `s` propagated unchanged; stable-depth loops with call accept, straight-line consecutive calls no longer accumulate, growing loops still reject), decoder `0F AE E8/F0/F8` lfence/mfence/sfence exact bare `Neutral` and `0F AE /7` clflush m8 read-class (other `0F AE` forms reject), expanded deterministic ELF fixture 12 certified functions mir 0..11 + probes mir 12..18, text span 0x800, elf sha256 `48819adf...`, plan `bc978e60...`, 22 tests in `tests/test_forms_round2.py`; 2026-12-27 widening/forms round bounded threshold widening `WIDEN_AFTER = 64` ladder to `MAX_PHI`, per-component snapping, phase-2 post-fixpoint unchanged; decoder forms `shld`/`shrd` `0F A4/A5/AC/AD`, `movbe` `0F 38 F0/F1`, `crc32` `F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`; indexed operand metadata `index_reg`/`scale`/`sib_base_reg` with `indexed_stack_access`/`stack_ptr_escape` reject codes; `enter`/`ret imm16` still `unsupported_instr`; Rattle end-to-end fixtures; 45 tests in `tests/test_widen_and_forms.py`; `tests/test_certcheck.py` unchanged; 2026-12-27 tooling round `certcheck/tooling.py` strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar, `certcheck/emit_cli.py emit|verify|verify-manifest`, 20 tests in `tests/test_tooling.py`, deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`, plus the 2026-12-26 hardening with explicit Leave C9 semantics, RIP-relative/absolute non-branch memory metadata, push/pop r/m64 memory forms; reference model only) and a **dry-run** E1'–E12'
harness New since `docs-1906` (HEAD `393189d`, library unchanged 41/1906; later 2026-12-30 `sw-lemmas` at HEAD `942249a` adds 3 public lemmas: `L2SimBridge` 6 → 8 `callFitsState_calls`/`callFitsState_calls_of_le`, `H1Link` 36 → 37 `AllowSoundSt_credit`, library 41/1909, peak 18431.7 MB at the 18.0 GB cap; report `research/sw-lemmas-2026-12-30.md`; then `sw-lemmas2` adds 3 public lemmas: `H1Link` 37 → 38 `AllowSoundSt_used_credit`, `H1StepSound` 2 → 4 `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit`, library 41/1912; report `research/sw-lemmas2-2026-12-30.md`; then `sw-lemmas3` adds 3 public lemmas: `H1Link` 38 → 39 `AllowSoundSt_calls_credit`, `H1StepSound` 4 → 6 `stepMatch_used_le`/`stepBMatch_used_le`, library 41/1915, peak 18431.2 MB at the 18.0 GB cap; report `research/sw-lemmas3-2026-12-30.md`; later 2026-12-30 cert-checker round 10 + red-team round 10 at HEAD `35842f9`: 708 -> 751 (+43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups) -> 773 (+22 `tests/test_redteam_round10.py`, 9 soundness bug classes fixed RT10-1..RT10-9) -> 788 (+15 `tests/test_redteam_round10b.py`, 4 soundness bug classes fixed) -> 806 (+18 `tests/test_redteam_round10c.py`, 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation) -> 838 (+32 `tests/test_redteam_round10d.py`, 8 finding groups fixed, 3 stale expectations updated), eval refreshed to 838, artifact `M1-toy-partial-1915` 282 checksums now including `research/docs-806-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md` and `research/redteam-round10d-2026-12-30.md`; 283 after `research/docs-838-2026-12-30.md`; reports `research/checker-round10-2026-12-30.md`, `research/redteam-round10-2026-12-30.md`, `research/integrate4-round10-2026-12-30.md`, `research/redteam-round10b-2026-12-30.md`, `research/docs-773-2026-12-30.md`, `research/docs-1912-2026-12-30.md`, `research/docs-788-2026-12-30.md`, `research/redteam-round10c-2026-12-30.md`, `research/docs-806-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md`, `research/redteam-round10d-2026-12-30.md`, `research/docs-838-2026-12-30.md`): red-team round 8 (`research/redteam-round8-2026-12-29.md`, +25 tests: register-offset memory BT/BTS/BTC rejected `unsupported_operand`, imm8 `0F BA` CPU-verified sound, OtherRbpWrite memory metadata preserved in decoder/checker/analyzer, VEX `mulx` rbp/rsp `extra_writes`); static non-PIE ET_EXEC + static-only E7 prepare script (`research/checker-elf-exec-2026-12-29.md`, +12 tests; no PT_INTERP/PT_DYNAMIC, `e_entry` in executable PT_LOAD file bytes; static-pie preferred, `-fno-pie -no-pie -static` fallback, script static-tested only); round 9 legacy SSE decoder forms (`research/checker-round9-2026-12-29.md`, `research/checker-round9-decoder-2026-12-29.md`, +19 tests: packed float arithmetic/converts/logical, comiss/comisd, F2/F3 0F 2D merged with 0F 2C; no XMM state tracking, MMX/x87 rejected); red-team round 9 (`research/redteam-round9-2026-12-29.md`, +18 tests, final 708: `Instr.raw_load` restricts RIP provenance to plain 64-bit mov loads, `prov` popped via `_written_gprs` per instruction; checker-side register-indirect targets remain L2 obligation, section-header SHT_RELA/IRELATIVE on ET_EXEC unparsed/documented residual, ET_EXEC entry unaligned/last-byte allowed but analysis requires decodable regions, script untested on Linux); fixtures unchanged (rattle ELF `ba79a5bf...`/plan `23e5cce3...`, backend ELF `78adf329...`/plan `997f1ff1...`). (`prototype/eval/`: 125 rows, 69 pass, 0 fail, 56 blocked; harness-shape only, not
paper results) exist, as do `prototype/budget/` (27/27 tests), `prototype/manifest/` (sample
only), and an `artifact/` skeleton (refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`)). **M1 is not green** — **1915 declarations in 41
modules** at HEAD `e54370b` (library commit `942249a` `sw-lemmas` + `sw-lemmas2` + `sw-lemmas3`; 0 rejected, 0 holes, 229 dependency modules elaborated, 0 warnings, peak process/job **18431.2 MB** at the 18.0 GB cap; unused-import trim `2f972ab` removes 890 unused names across 29 files, `use` lines only, 0 declaration changes, no headroom recovered so the L2Sim call-budget route stays blocked; 2026-12-30 `sw-lemmas` additions → 1909: `L2SimBridge` 6 → 8 `callFitsState_calls`/`callFitsState_calls_of_le` (canonical direct call-step `CallFitsState` iff the stack-credit guard `st.used + w callee.id ≤ B`), `H1Link` 36 → 37 `AllowSoundSt_credit` (projects `(n : ℕ) × (st.used + n ≡ B)` from `AllowSoundSt`), report `research/sw-lemmas-2026-12-30.md`; then `sw-lemmas2` additions → 1912: `H1Link` 37 → 38 `AllowSoundSt_used_credit`, `H1StepSound` 2 → 4 `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit` (project `(n : ℕ) × (st'.used + n ≡ B)` from the post-step match-soundness results), report `research/sw-lemmas2-2026-12-30.md`; then `sw-lemmas3` additions → 1915: `H1Link` 38 → 39 `AllowSoundSt_calls_credit`, `H1StepSound` 4 → 6 `stepMatch_used_le`/`stepBMatch_used_le` (post-step `st'.used ≤ B` bounds), report `research/sw-lemmas3-2026-12-30.md`; earlier 2026-12-29 additions: `L3Closure` 54 `l3cMeetsClaim_gen_K`/`l3cMeetsClaim_always`, `LeafK` 26 `theorem1_leaf_K_erun_ok`, `H1Link` 36 `AllowSoundSt_of_credit` + proof6 `AllowSoundSt_calls_used`, `Term` visibility-only `pub` marks `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`, `P03Concrete` 96 formal blocker package for old `codeP1`–`codeP3`, `L2SimBridge` 6 `flatCallBudget_of_succ` + visibility-only `pub` marks `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used`, `L2SimBudget.project_calls_callFits` reverted at 4718592 bytes/18429.4 MB; `has_res` is proved for `K_toy` over the inhabited wrapper-aware
`InToyR` in `PortR` and vacuously under legacy `InToy`, which `ToyProgram.intoy_uninhabited`
proves uninhabited; `LeafClose` closes `NoResidualAbort K_toy leafProgram`, supplies concrete
leaf `MIRRun`/`FairMIR`/`IsFair`/`Starts_B`/replay, refutes the universal
`is_built`/`handshake_code` fields over `Exec`, and proves the fully closed
`theorem1_leaf_toy_R_closed`/`_closed_keep`; `ResourcesInst` constructs concrete `modelR`/
`modelT` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates
`allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32 moves,
`res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`,
`leaf_keep_R_model`, `has_res_model` (`ResourcesInst` 17 → 24 in the 1701 batch and
24 → 25 in the 1735 batch; universal P2 at 8256 is added as `P2_universal_model`
(`Toy.P2_universal` is now `pub`); the 2026-12-26 batch adds `ResK` 43 (`KZeroOK`,
`resproof_ignore_K`, generic `has_res_K`/`HasResR_K`, `hasresR_leaf_K_bad_false`),
`H1StepMatch` 8 → 9 (all-constructor `StepMatchPossible` wrapper, plus `StepBMatchPossible`
at `fa9c8f9` for actual and stutter), `H1StepSound` 6 (new module at `fa9c8f9`:
`stepMatch_AllowSoundSt`/`stepBMatch_AllowSoundSt` threading model-level `AllowSoundSt`
through live-to-live `StepMatchPossible`/`StepBMatchPossible` steps) and `L2SimHalting` 17
(non-degenerate halting `l2simHalting` over `leafRun`/`callRun`, `l2simHaltingNoStackFault`,
root-call `valid_phi_leaf_call_fits`, `haltingClosure`), reaching 1806 declarations in 32
modules (`90bc832`/`394d91a`/`fa9c8f9`); the third 2026-12-26 batch (`ff924d5`) adds
`ResKModel` (14: `K_unit`/`k_unit_KZeroOK`, `has_res_K_model`, `HasResR_unit_model`,
`leaf_keep_unit_model`, `leaf_keep_tables_unit_model`, `has_resR_toy_model`,
`leaf_keep_tables_R_model`, `pu_keep_R_model`, `puHasRes_model`, four `modelT` threshold
negatives), `ResKReplay` (5: old-step arbitrary-`K` `Keep_BE_R_old`, `has_res_old_BE_K`,
`has_res_K_old_BE`, `replay_has_res_K_R`, `replay_has_res_fair_K_R`; old-step `RunBE`
only), `ResKLeaf` (1: `lcLeafReplay_unit`), `L2SimBridge` (5: `FlatCallBudget`/
`FlatCallBudgetIndirect`, `brMirCallsStep`, `flat_run_call_fits`/`flat_run_indirect_call_fits`
under explicit flat call-budget guards; guard derivation from a run reverted at the 18 GiB
cap), `L2SimValidR` (1: `valid_sound_to_no_stack_fault_R`) and `L2SimValidRLeaf` (1:
`leaf_valid_sound_to_no_stack_fault_R`), with visibility-only `pub` marks in
`ResK`/`P03Concrete`/`Toy`/`PortR2`/`LeafClose` and six `pub mod` lines in `Lib.antt` (37
exports; `Lib` module 38), reaching 1833 declarations in 38 modules; the fourth
2026-12-26 batch (`061c136` on `9b2bfae` on `ff924d5`) leaves the library unchanged and
advances `prototype/cert-checker` 125 → **145 tests** (spilled stack-pointer restore
provenance, 64-bit `mov GPR,rsp` copy origins, targeted rbp fallbacks; eval `E7-SUITE` 145,
results sha256 `e2057567...`, manifest `1fb8c356...`); the fifth 2026-12-26 batch (`71713cc`
on `d29e743` on `d60dad8`) adds `TableWitness.antt` 18 (`pub mod TableWitness`; `Lib.antt`
38 exports / 43 lines / 795 bytes): concrete `for_tables` reserve thread `twTablesSt`, actual
`table_exhausts` step `twStep2`, concrete `twRun`/`twRuns`/`twEnds` at `leafProgramT` and
`twEndClause` for any `K`, reaching **1851 declarations in 39 modules** (generic
table-overflow inevitability/refutation not claimed); it advances `prototype/cert-checker`
145 → **168 tests** (cross-base spilled restore slots canonicalized via the tracked in-block
rbp-rsp gap and exact static rsp drift, `LeaStackAddr`-derived stack accesses) and refreshes
the dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` 168; results
sha256 `824f6fc6...`, manifest `52edc9ab...`); the sixth 2026-12-26 batch (`7826f32` on `a908441` on `71713cc`) leaves the library unchanged at **1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances `prototype/cert-checker` 168 → **195 tests** (`tests/test_pointer_arith.py`, 27 cases; minimal frozen assertions updated in `tests/test_hardening.py` and `tests/test_frame_restore_provenance.py`, method counts unchanged): 64-bit `mov GPR,rbp` copy origins, `Instr` `src_reg`/`arith_op`/`arith_imm`, and provenance-preserving pointer arithmetic (exact 64-bit `add/sub reg,imm` incl. accumulator `05`/`2D`, `lea reg,[reg+k]`, `inc/dec reg`, pure 64-bit `mov reg2,reg` copies) feeding `LeaStackAddr`-derived accesses, matched frame restores and spilled-slot origins; it refreshes the dry-run eval outputs (125 rows = 69/0/56; `E7-SUITE` 195; results sha256 `818d1700...`, manifest `7c99a856...`), adds `research/checker-pointerarith-2026-12-26.md` and the documentary-only `research/e11-tabletop-2026-12-26.md` (manual mapping of blocked `E11-TABLETOP`/`E11-H-1`..`E11-H-10`; not execution evidence, not a pass row; `E11-TABLETOP` stays blocked; eval rows unchanged), and refreshes the artifact to 1851/39 (195 cert tests, 187 checksum entries, `RESULT: PASS`); the seventh 2026-12-26 batch (`d5b4e30` on `ed3fd28` on `7826f32`) leaves the library unchanged at **1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances `prototype/cert-checker` 195 → **218 tests** (`tests/test_rbp_fallback_ops.py`, 23 cases; one frozen assertion updated in `tests/test_pointer_arith.py` for the in-block `mov rbp,rsp` gap fallback; `tests/test_certcheck.py` unchanged, sha256 `b7f8013c143d`): rbp-Top gap fallback in checker+analyzer (`_rbp_gap_map` tracks the in-block gap `rbp - rsp`; when rbp is Top but the gap is known, rbp-based `LeaStackAddr` accesses, direct rbp `StackOp`s, `call`/`jmp [rbp+disp]`, probe-witness rbp touches, matched restores and rbp-slot spilled origins resolve via rsp depth `eff = gap + disp`, P2 window delta `-(gap + disp)`; unmatched rbp Top still rejects `fp_unknown`), and decoder neutral codegen forms (`xchg` accumulator 90–97 with REX.B/66/REX.W, `98`/`99` cbw/cwde/cdqe and cwd/cdq/cqo, `9F` lahf, `9B` wait, `66` allowed on 90–99, bare `F3 90` pause only, endbr64/multi-byte nop; `leave` and privileged/runtime forms still rejected); it refreshes eval outputs (125 rows = 69/0/56; `E7-SUITE` 218; results sha256 `d0ab4336...`, manifest `bac868b6...`), adds `research/checker-rbpfallback-ops-2026-12-26.md` and `research/docs-218-2026-12-26.md`, and refreshes the artifact to 1851/39 (218 cert tests, 190 checksum entries, `RESULT: PASS`); the eighth 2026-12-26 batch (`7a793f8` on `25465b6` on `d5b4e30`) leaves the library unchanged at **1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances `prototype/cert-checker` 218 → **248 tests** (`tests/test_leave_ripmem.py`, 30 cases; two frozen `leave` assertions replaced in `tests/test_certcheck.py` by `c8 00 00 00` enter and `c2 08 00` ret imm16, sha256 now `1ea045d8b83c...`; one frozen `c9` rejection entry in `tests/test_rbp_fallback_ops.py` replaced by `c8`): explicit `Leave` class for `C9` with checker/analyzer transfer (`rsp := rbp; pop rbp`; under the checker depth convention the new depth is `rbp_depth - 8`, rbp resets to Top; saved-rbp read bound `rbp_hi + 8`; rbp-Top in-block gap fallback; non-singleton interval bounds; P2 window drop accounting; P3 explicit probe requirement/synthesis via `_leave_drop_amount`), RIP-relative/absolute non-branch memory metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`, Neutral with width/read/write/dest/store; branch RIP handling unchanged), and push r/m64 memory (`FF /6`) / pop r/m64 register-memory (`8F /0`) forms with stack bounds, red-zone, `fp_unknown` gap fallback and spilled-restore matcher abort on memory pop; it refreshes eval outputs (125 rows = 69/0/56; `E7-SUITE` 248; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256 `f9a5cc9c...`, manifest `39b1f977...`), adds `research/checker-leave-ripmem-2026-12-26.md` and `research/docs-248-2026-12-26.md`, and refreshes the artifact to 1851/39 (248 cert tests, 193 checksum entries, `RESULT: PASS`); the 2026-12-27 ninth batch (`0034605` on `66ca182`) leaves the library unchanged at **1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances `prototype/cert-checker` 248 → **268 tests** (all new files; `tests/test_certcheck.py` unchanged, sha256 `1ea045d8b83c`): `certcheck/tooling.py` strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar with `parse_manifest_bytes`/`verify_manifest_bytes`; `certcheck/emit_cli.py` (`emit|verify|verify-manifest`); 20 new tests in `tests/test_tooling.py`; deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/` (`rattle_shapes_pie.elf`, 16384 B, sha256 `76b8090c...`; `rattle_pie.py`, `build_fixtures.py`, `rattle_shapes_pie.plan.json`, `README.md` with 12 remaining real-Rattle-ELF rejection points); it refreshes eval outputs (125 rows = 69/0/56; `E7-SUITE` 268; `tests_sha256=1ea045d8b83c`; results sha256 `d60c1fe3...`, manifest `529ee270...`), adds `research/checker-tooling-elf-2026-12-27.md` and `research/docs-268-2026-12-27.md`, and refreshes the artifact to 1851/39 (268 cert tests, 204 checksum entries, `RESULT: PASS`); the 2026-12-27 tenth batch lands in `07276ef` (on `1737bfa` on `0034605`), advancing the library from 1851/39 to **1876 declarations in 40 modules** by adding `LeafK.antt` 25 (`pub mod LeafK` in `Lib.antt`, 39 exports + `Lib` = 40 modules; visibility-only `pub` marks in `ResK` 2 and `TableWitness` 5; `leafCoreK`/`leafWitnessRK`/`theorem1_leaf_K_core`/`theorem1_leaf_unit_R_core`/`theorem1_leaf_toy_K_core`/`leafNoResidualK`/`theorem1_leaf_K_closed` for arbitrary `K` under `KZeroOK K` and `K.total ≡ some A`; private `twToStepBE`/`twOldOf`/`twIsMoveBE`/`twFairBE`/`twOldStepBE`, public `twRunBE`/`twRunsBE`/`twEndsBE` embedding `TableWitness.twRun`, `twEndClauses_K`/`tw_table_ends_K`/`tw_table_total_K`/`tw_ends_table_K`/generic `tw_table_overflow_clause`/`tw_table_overflow_unit`/`tw_table_overflow_toy`/`twRun_keep_K`/`tw_table_total_unit`/`tw_table_total_toy`; canonical wrapper check on `rattle-src` exit 0, 40 modules / 1876 declarations admitted, 0 rejected, 0 holes, peak process/job 18431.3 MB at the 18.0 GB cap; report `research/leafk-2026-12-27.md`), and `6bd11dd` (on `07276ef`), advancing `prototype/cert-checker` 268 → **313 tests** (bounded threshold widening in the analyzer, `shld`/`shrd`/`movbe`/`crc32`, indexed operand metadata, `indexed_stack_access`/`stack_ptr_escape` reject codes (52 codes), `enter`/`ret imm16` still `unsupported_instr` with exact reasons, Rattle end-to-end fixtures, 45 new tests in `tests/test_widen_and_forms.py`, `tests/test_certcheck.py` unchanged sha256 `1ea045d8b83c`) and refreshing eval outputs (125 rows = 69/0/56; `E7-SUITE` 313; `tests_sha256=1ea045d8b83c`; results sha256 `579a57b4...`, manifest `b247fb14...`, eval manifest.yaml sha256 `713c2c18...`) and the artifact to 1876/40 (313 cert tests, 208 checksum entries before this docs pass, 209 after; `RESULT: PASS`; reports `research/checker-widen-forms-2026-12-27.md`, `research/docs-1876-2026-12-27.md`); the 2026-12-27 eleventh batch (`7dedf3f` on `522bc86` on `6bd11dd`) advances `prototype/cert-checker` 313 → **335 tests** (22 new tests in `tests/test_forms_round2.py`; `tests/test_certcheck.py` unchanged sha256 `1ea045d8b83c`: P2 window transient call dip, decoder `0F AE E8/F0/F8` lfence/mfence/sfence exact bare `Neutral` and `0F AE /7` clflush m8 read-class, other `0F AE` forms reject; ELF fixture expanded to 11 certified functions mir 0..10 + probes mir 11..16, text span 0x800, elf sha256 `e6f85991...`, plan `6ec9d87a...`) and refreshes eval outputs (125 rows = 69/0/56; `E7-SUITE` 335; `tests_sha256=1ea045d8b83c`; results sha256 `d0cf4677...`, manifest `16b3cef0...`, eval manifest.yaml sha256 `53a99a24...`; reports `research/checker-forms-round2-2026-12-27.md`, `research/docs-1885-2026-12-27.md`); the 2026-12-27 twelfth batch (`f529373` on `7dedf3f`) advances the library from 1876/40 to **1885 declarations in 40 modules** with misc2 (+9 in three existing modules; no new module; `Lib.antt` unchanged): `Term.antt` 70 → 75 (private `p2_fuel`, `p2_rec_fd`, `rootfuel_P2`, `run_terminates_P2`, `ends_exists_P2`; P2 root fuel at 8256 via `P2_universal`, completing the P0–P3 `RootFuel` family; adds `◌*◌` to the `Prim.Native.Nat` use line and `P2_universal` to the `RattleStack.Toy` use line), `L3Closure.antt` 49 → 52 (`abbrev pub l3cMeetsClaim_gen` general `MeetsClaim_φ` constructor + `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends` projections), `H1Link.antt` 33 → 34 (`abbrev pub AllowSoundSt_used`); two-declaration H1Link batch (`AllowSoundSt_used` + `AllowSoundSt_of_credit`) reverted after `memory allocation of 41664 bytes failed` at 18431.9 MB, single `AllowSoundSt_of_credit` after `memory allocation of 22528 bytes failed` at 18431.5 MB; canonical wrapper check on `rattle-src` exit 0, 40 modules / 1885 declarations admitted, 0 rejected, 0 holes, peak process/job 18431.3 MB at the 18.0 GB cap; report `research/misc2-2026-12-27.md`; artifact refreshed to 1885/40 (`M1-toy-partial-1885`, 335 cert tests, 212 checksum entries before that docs pass, 213 after; `RESULT: PASS`; `research/docs-1885-2026-12-27.md`); the 2026-12-27 thirteenth batch lands in `ca72f75` (on `518c805` docs-1885 on `f529373`) adding the new module `L2SimBudget.antt` 2 (`callFitsState_brMirCallsStep` — canonical scheduled `brMirCallsStep` satisfies `CallFitsState w B (live st world)` × `NotStackExhaustStep` under `st.used + w callee.id ≤ B` — and `runB_step_match` — single-step `RunB` `MatchPossible` → `StepBMatchPossible` at `r.step t`, section args `⦃R⦄ (T)`), `pub mod L2SimBudget` in `Lib.antt` (between `L2SimBridge` and `L2SimHalting`; 40 `pub mod` exports + `Lib` = 41 modules) and visibility-only `pub` on existing `L2SimBridge.brMirCallsStep`, reaching **1887 declarations in 41 modules** (canonical wrapper check on `rattle-src` exit 0, peak process/job 18431.3 MB at the 18.0 GB cap; blocked/reverted routes at the cap: `cdStepLeLive` 1408 B at 18432.0 MB, `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset 45056 B at 18431.5 MB, `flatCallBudget_callRun` 22528 B at 18431.6 MB, `flatCallBudget_of_succ` with `Check` pub marks 22528 B at 18431.5 MB; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark open; `research/l2sim3-2026-12-27.md` reconciled 41/1878 snapshot → 41/1887 merged), and `aa661f6` (on `ca72f75`) advancing `prototype/cert-checker` 335 → **348 tests** (+13 new tests in `tests/test_hardening_round3.py`; `certcheck/` untouched; `tests/test_certcheck.py` unchanged sha256 `1ea045d8b83c`: fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; no bugs found), refreshing eval outputs (125 rows = 69/0/56; `E7-SUITE` 348; `tests_sha256=1ea045d8b83c`; results sha256 `d64c875b...`, manifest `620117f5...`, eval manifest.yaml sha256 `bb4c3c83...`; reports `research/checker-hardening-round3-2026-12-27.md`, `research/docs-1887-2026-12-27.md`) and the artifact to 1887/41 (`M1-toy-partial-1887`, 348 cert tests, 217 checksum entries before this docs pass, 218 after; `RESULT: PASS`); the 2026-12-27 fourteenth batch (`2f972ab` on `a1679d9` docs-1887) trims 890 wrapper-reported unused import names across 29 `logic/stack/src/*.antt` files (`use` lines only, 0 declaration changes, 0 warnings, peak 18431.8 MB; no headroom recovered, L2Sim call-budget route stays blocked: `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe`, 8-declaration helper subset; report `research/trim-imports-2026-12-27.md`), and `01c2527` advances `prototype/cert-checker` 348 → **384 tests** (+36 new tests in `tests/test_index_constfold.py`; `tests/test_certcheck.py` unchanged sha256 `1ea045d8b83c`): round 4 constant-index folding (`Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses` with kill/clear rules, `_s64`-reduced folding of `c*scale` into exact stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`; limits: full-width immediate movs only per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets), refreshing eval outputs (125 rows = 69/0/56; `E7-SUITE` expects `Ran 384 tests, OK (exit 0)`, `n == 384`; `tests_sha256=1ea045d8b83c`; results sha256 `27f1b943...`, manifest `bcba6f55...`, eval manifest.yaml sha256 `8ef1c034...`; reports `research/trim-imports-2026-12-27.md`, `research/checker-index-constfold-2026-12-27.md`, `research/docs-384-2026-12-27.md`); the fifteenth 2026-12-27 batch keeps **1887 declarations in 41 modules** at `2f972ab` (0 warnings, peak 18431.8 MB; no headroom recovered so the L2Sim call-budget route stays blocked) and `4b4db4f` advances the cert-checker 384 → **392 tests** (round 5: 8 new tests — 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`; 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit zero-extension store rejects `access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes still kill and reject `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack with escape tracking preserved while provenance index still rejects `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11 (`const_index_fold` @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), TEXT_SPAN 0x800, elf sha256 `48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids `range(11)` -> `range(12)`; limits: constants only from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets), refreshes the dry-run eval outputs (125 rows = 69/0/56; `E7-SUITE` expects `Ran 392 tests, OK (exit 0)`, `n == 392`; `tests_sha256=1ea045d8b83c`; results sha256 `df41e828...`, manifest `17361a33...`, manifest.yaml `3736da83...`; reports `research/checker-const-index-2026-12-27.md`, `research/docs-392-2026-12-27.md`) and the artifact to 1887/41 (`M1-toy-partial-1887`, zero warnings, peak 18431.8 MB, 392 cert tests, 223 checksum entries before this docs pass, 224 after; `RESULT: PASS`); the sixteenth 2026-12-27 batch keeps **1887 declarations in 41 modules** at `2f972ab` (0 warnings, peak 18431.8 MB; no headroom recovered so the L2Sim call-budget route stays blocked) and `64e5b2a` advances the cert-checker 392 -> **424 tests** (round 6: sound intra-block constant propagation — 32 new tests in `tests/test_index_constprop.py` (decode const_op metadata 3, copy propagation 5, zero idiom 3, arithmetic propagation 7, shift propagation 4, kills/partial writes 4, loop/control flow 3, propagation end-to-end 3); `certcheck/decode.py` additive defaulted `Instr` fields `const_op`/`const_src`/`const_width`/`const_arg` on pure register Neutral forms: reg-reg mov `89`/`8B` w=4/8 `"mov"` copy (64-bit `src_reg` provenance unchanged, 32-bit copies `const_width=4`), `xor`/`sub` same-reg zero idiom `28`/`29`/`30`/`31` mod=3 dest==src `"zero"`, add/sub imm `81`/`83` and accumulator `05`/`2D` w=4/8 signed imm8/imm32 (64-bit keeps `arith_op`/`arith_imm`, 32-bit gets `const_op` only), `FF /0 /1` inc/dec reg, `C1 /4 /5` shl/shr imm8 and `D1 /4 /5` by-1 w=4/8 only; `certcheck/checker.py` single shared helper `_const_result(ins, consts)` computed before the `_written_gprs(ins)` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit result: mov copy mask; zero 0; add/sub/inc/dec accepted only if 0 <= result <= mask; shl only if count < 8*width and no shifted-out bits; shr exact; counts >= width unknown; overflow/underflow/wrap drop to unknown), then `const_imm` or `new_const` sets dest; branch-target/call/jump/ret/leave clears and partial/unknown write kills unchanged; `certcheck/analyzer.py` docstring-only; `tests/test_index_constfold.py` 3 stale no-propagation expectations updated to non-propagated killers `4883e201`/`4883ca01`/`48f7da` (43 cases unchanged); no ELF fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); `tests/test_certcheck.py` unchanged `1ea045d8b83c`; limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`), refreshes the dry-run eval outputs (125 rows = 69/0/56; `E7-SUITE` expects `Ran 424 tests, OK (exit 0)`, `n == 424`; `tests_sha256=1ea045d8b83c`; results sha256 `50f1b276...`, manifest `8e819e1d...`, manifest.yaml `6e66b924...`; reports `research/checker-const-prop-2026-12-27.md`, `research/docs-424-2026-12-27.md`) and the artifact to 1887/41 (`M1-toy-partial-1887`, zero warnings, peak 18431.8 MB, 424 cert tests, 226 checksum entries before this docs pass, 227 after; `RESULT: PASS`); `H1Link` (34 at `f529373`, 33 at commit
`76e1a9f`; adds `AllowSoundSt_used`) adds concrete carrier semantics `AllowHolds n g` on `modelR.Carrier`,
`AllowPossible`/`allow_possible`, carrier moves, credit `AllowCredit_calls`/`AllowSound`/
`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`, and the `Saved`/`CtxPossible`
split/rejoin invariant (`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/
`CtxPossible_allow`/`model_ctx_nil`), proving the possibility-level stack-credit link from
`Allow modelT n` to `StackThread.used`/`B`; `L3Closure` (52 at `f529373`; 49 at `aaabd75`; adds `l3cMeetsClaim_gen` + projections) refutes
`HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf, inhabits `LeafHypPointed`/`T1CoreR`/
`SequentialSubset leafProgram`/`MeetsClaim_φ` at the leaf, and supplies returned-run-restricted
witnesses; `P03Concrete` proves old `codeP0`–`codeP3` blocked (P0 by `p0_no_codeP0`/
`p0_not_intoy_nil`; P1–P3 blockers documented) and supplies a new non-empty-argument `InToyR`
inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`),
but arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption (`ResK` proves
`has_res_K`/`HasResR_K` for every `K` with `KZeroOK K` and refutes unrestricted arbitrary-K
`HasResR` at the leaf via `hasresR_leaf_K_bad_false`), arbitrary-program
`L3ModelL3R`/`HypToyL3R`
(unrestricted legacy `L3ModelL3` at the leaf not refuted), the remaining H1 residuals
(cell-level iff/countermodel for the old restore — blocked: `RattleSep.Proofs.Model` exports
only `build_model`; exact needed trusted lemma in `research/h1-link-2026-12-25.md` — and
concrete-state `AllowSound` (specific carrier state `g`) threading; `H1StepMatch` 9 proves
the all-constructor `StepMatchPossible` wrapper and `StepBMatchPossible`, `H1StepSound` 6
threads model-level `AllowSoundSt` through both; call/return semantics are
`CtxPossible_call`/`CtxPossible_return`), old `codeP0`–`codeP3` `InToyR` inhabitants
(P0–P3 threshold realizations unachieved), the generic all-step `Valid` + `PhiAgree` →
`CallFitsState` bridge and compiled flat/tree simulation (`L2SimHalting` 17 proves the
non-degenerate halting `l2simHalting`), `NotStackExhaustStep` and executable/MIR
correspondence remain open ([`m1-status.md`](m1-status.md), [`README.md`](README.md)). No paper
evaluation has been run; dry-run harness rows are not results.

**Reading key.** `B_min` = least budget satisfying the checked side conditions;
`HWM_res` = observed maximum *reserved* stack depth; `HWM_touch` = observed deepest *written*
byte; `φ(f)` = certified local frame bound for function `f` (see §7.1; it includes accessed/
touched offsets and the return-address slot, not merely `max hi` of an interval). Stage names
in this plan are evaluation stages, not kill-gate milestones: **M1** = toy only (current),
**M2** = real checker exists, **M3** = real programs and harness. The kill-gate's M1–M5 are
proof milestones in [`m1-killgate.md:376–381`](m1-killgate.md).

---

## 0. Status, gates, and what runs at M1

**Stop rule (unchanged).** Per [`m1-killgate.md` §6](m1-killgate.md) and
[`m1-status.md`](m1-status.md): do not build the analyzer, real x86 checker, runtime
preamble, or executable E1'–E12' harness until the remaining item-3 gaps (arbitrary-`K`
`HasRes`/`Keep_BR` without a K-side `ensures` assumption — with `KZeroOK K` proved in `ResK`,
without it refuted at the leaf — arbitrary-program `L3ModelL3R`/`HypToyL3R` — refuted at the leaf by
`L3Closure` with unrestricted legacy `L3ModelL3` at the leaf not refuted —
`theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R`
unclosed because their universal fields are false over arbitrary `Exec`, old
`codeP0`–`codeP3` `InToyR` inhabitants (P0 blocked by `P03Concrete`; P1–P3 blockers
documented; new non-empty-argument `puInToy` supplied; P0–P3 threshold realizations
unachieved), legacy `Replay`/`KeepBE`/`Theorem1*` copies on legacy
`InToy`, the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled
flat/tree simulation (`L2SimHalting` 17 proves the non-degenerate halting `l2simHalting`),
`NotStackExhaustStep` and executable/MIR
correspondence; legacy `InToy` is proved uninhabited and `LeafClose` closes
`NoResidualAbort K_toy leafProgram` and proves the fully closed leaf theorem), the remaining
item-2 H1 residuals (the concrete `Resources`/`Table` model instance is constructed by
`ResourcesInst`, and all four P-code tables have concrete `ResProof`/`ResRow` instances at
`modelT`: `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`; `Term` 75 at `f529373` completes the P0–P3 `RootFuel` family with `rootfuel_P2` at 8256 via `P2_universal`; `H1Link.antt` (34 at `f529373`, 33 at
`76e1a9f`; adds `AllowSoundSt_used`) adds concrete carrier semantics `AllowHolds`/`AllowPossible`/`allow_possible`,
carrier moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and
the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level stack-credit
link from `Allow modelT n` to `StackThread.used`/`B`; still open: the cell-level
iff/countermodel for the old restore — blocked: `RattleSep.Proofs.Model` exports only
`build_model`; exact needed trusted lemma in `research/h1-link-2026-12-25.md` — and
concrete-state `AllowSound` (specific carrier state `g`) threading; the all-constructor
`StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch` 9 and
model-level `AllowSoundSt` is threaded through both by `H1StepSound` 6; call/return
semantics are `CtxPossible_call`/`CtxPossible_return`;
`ResK` 43 adds arbitrary-K `HasRes` under `KZeroOK` and leaf refutation, `ResKModel` 14 /
`ResKReplay` 5 / `ResKLeaf` 1 add model instances, old-step replay and leaf `K_unit` replay,
`L2SimBridge` 5 adds the generic all-step bridge under explicit guards (canonical
`brMirCallsStep` only; guard derivation reverted at the 18 GiB cap), `L2SimBudget` 2 at
`ca72f75` adds `callFitsState_brMirCallsStep` and `runB_step_match` (single-step `RunB` →
`StepBMatchPossible`; `L2SimBridge.brMirCallsStep` `pub`; `Lib` 40 exports + `Lib` = 41
modules), and `L2SimValidR` 1 /
`L2SimValidRLeaf` 1 give the `InToyR` B4 port and leaf instance; the 1735 batch adds
universal P2 at 8256 as `P2_universal_model` (`Toy.P2_universal` is now `pub`)), the `allocate_stack`/`find_thread_local`
repertoire gap, the restricted Theorem 1 hypotheses, and criteria 1–4 are green. The proof
work is the priority; evaluation is not a paper result yet.

**What to run at M1 only** (label every output `dry-run`; do not put these in a paper
evaluation table):

- **toy E4'**: AnTT check time and declaration count of the toy library (current checked
  status: 41 modules, 1915 declarations admitted, 0 rejected, 0 holes, 229 dependency modules; 0 warnings, peak 18431.2 MB at the 18.0 GB cap;
  command in §14; the safe wrapper defaults to an 18 GiB Job Object cap, 16 GiB OOMs at this
  size);
- **toy E3' mutation replay**: 20 operators on `fixtCert`/`certN1`, 6 functions, ~20 mutants;
  every non-equivalent mutant rejects; equivalent mutants classified;
- **E11' tabletop**: map H-1..H-10 to the corrected handshake algebra and `runtime-notes`
  (each marked `has code` / `no code`); no execution claim; a documentary-only mapping report
  exists at `research/e11-tabletop-2026-12-26.md` (manual mapping of `E11-TABLETOP` and
  `E11-H-1`..`E11-H-10`; not execution evidence, not a pass row; `E11-TABLETOP` stays blocked;
  eval rows unchanged);
- freeze `preregistration.md`, `golden/pass_fail.tsv`, and the record schema.

Existing M1 dry-run artifacts (shape checks only, not paper results): `prototype/eval/`
implements the labelled E1'–E12' dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked;
deterministic manifest; parses captured 753/15 log; never invokes `antt`);
`prototype/budget/` passes 27/27 tests; `prototype/cert-checker/` passes **838/838 tests, no
skips** (Python reference model only; 2026-12-30 round 10 + red-team round 10 + round 10b + round 10c + round 10d: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9; +15 `tests/test_redteam_round10b.py` 4 soundness bug classes fixed; +18 `tests/test_redteam_round10c.py` 4 soundness bug classes fixed; +32 `tests/test_redteam_round10d.py`, 8 finding groups fixed, 3 stale expectations updated; 2026-12-29 round 7 + red-team + round 8: constprop `lea`/`movzx`/`movsx`/
`movsxd`/`sal`/`sar` +32, real-ELF RELRO/dynamic/symbol shapes +38, hardening folded const-index
restore + component-wise rbp widening + manifest/CODES audit +30, E7 prep Linux script +
`backend_forms_pie` fixture +9; 2026-12-27 round 6: sound intra-block constant propagation, 32 new tests
in `tests/test_index_constprop.py` — decode additive `const_op`/`const_src`/`const_width`/
`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec,
shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs`
kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend,
overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only; 3 stale
no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated
killers (43 cases unchanged); no fixture changes (12 certified functions mir 0..11 + probes
mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no
memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and
hardware shift-count masking unknown, no-base SIB never folded stack-relative, folded
spilled-slot restores `unsupported_dynamic`; 2026-12-27 round 5: 8 new tests — 7 in `tests/test_index_constfold.py`
`TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`: 32-bit `B8`/`C7`
zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit zero-extension
store rejects `access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy
writes still kill and reject `indexed_stack_access`, no-base SIB constant/no-provenance index
stays ordinary non-stack with escape tracking preserved while provenance index still rejects
`indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11
(`const_index_fold` @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740),
TEXT_SPAN 0x800, elf sha256 `48819adf...`, plan `bc978e60...`,
`tests/test_hardening_round3.py` manifest ids 0..11; limits: constants only from full-width
immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation,
no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`,
far offsets >= 2^63 like directly encoded far offsets; 2026-12-27 round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py`
— `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in
`_resolve_lea_accesses` with kill/clear rules, `_s64`-reduced folding of `c*scale` into exact
stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer
phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects
`indexed_stack_access`; limits: full-width immediate movs only per straight-line segment, no
copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot restores
`unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets;
2026-12-27 round 3 hardening: 13 tests in `tests/test_hardening_round3.py`
— fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20
single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement,
accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1`
rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry
store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites,
0 dead/reserved; CLI/manifest byte determinism across two emits for both policies and
single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found;
2026-12-27 round 2: P2 window transient call dip, `0F AE E8/F0/F8`
fences + `0F AE /7` clflush, 12-function ELF fixture + probes mir 12..18, 22 tests in
`tests/test_forms_round2.py`; 2026-12-27 widening/forms round: bounded threshold widening
`WIDEN_AFTER = 64` ladder to `MAX_PHI`, per-component snapping, phase-2 post-fixpoint
unchanged; `shld`/`shrd` `0F A4/A5/AC/AD`, `movbe` `0F 38 F0/F1`, `crc32` `F2 0F 38 F0/F1`
incl. `66 F2 0F 38 F1`; indexed operand metadata `index_reg`/`scale`/`sib_base_reg` with
`indexed_stack_access`/`stack_ptr_escape` reject codes; `enter`/`ret imm16` still
`unsupported_instr` with exact reasons; Rattle end-to-end fixtures; 45 tests in
`tests/test_widen_and_forms.py`; 2026-12-27 tooling round: strict `rq1-stack-cert-job/1` job parser,
P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical
`rq1-stack-cert-manifest/1` sidecar, `emit_cli emit|verify|verify-manifest`, 20 tests in
`tests/test_tooling.py`, deterministic byte-built x86-64 ELF64 static PIE fixture
`tests/fixtures_elf/` with 12 remaining real-Rattle-ELF rejection points; hardened
2026-12-26: decoder forms, P2 window in claim/explicit,
dynamic-edge tests, synthesized realistic ELF fixtures, Rattle frame shape with
`LeaStackAddr`/non-VEX `movaps`/above-entry callee-saved frame saves/protected return slot
`[0,8)`/matched `mov rsp,reg` restores/analyzer rbp intervals, analyzer intra-function
jump-table CFG edges for resolved `jmp [rip+slot]` read-only slots, explicit probe witnesses
for matched restore drops >= 4096, 64-bit `mov GPR,rsp` copy origins, spilled stack-pointer
restore provenance with exact static rsp drift, targeted rbp fallbacks, cross-base spilled
restore slots canonicalized via the tracked in-block rbp-rsp gap and exact static rsp drift,
`LeaStackAddr`-derived stack access resolution, 64-bit `mov GPR,rbp` copy origins, and
provenance-preserving pointer arithmetic (exact 64-bit add/sub reg,imm incl. accumulator
05/2D, lea reg,[reg+k], inc/dec, pure 64-bit mov reg,reg copies) feeding accesses, matched
restores and spilled-slot origins, rbp-Top gap fallback for rbp-based accesses/restores/spilled
slots with P2 window delta `-(gap + disp)` (unmatched rbp Top still `fp_unknown`), decoder
neutral integer codegen forms (xchg accumulator 90–97, cbw/cwde/cdqe, cwd/cdq/cqo, lahf, wait,
endbr64, multi-byte nop), explicit `Leave` for C9 (transfer `rsp := rbp; pop rbp`, depth
`rbp_depth - 8`, rbp Top, saved-rbp read bound `rbp_hi + 8`, rbp-Top gap fallback,
non-singleton interval bounds, P2 window drop accounting, P3 explicit probe
requirement/synthesis via `_leave_drop_amount`), RIP-relative/absolute non-branch memory
metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`, Neutral with width/read/write/dest/store;
branch RIP handling unchanged), and push r/m64 memory / pop r/m64 register-memory forms with
stack bounds, red-zone, `fp_unknown` gap fallback and spilled-restore matcher abort on memory
pop; remaining
`enter` (C8) and `ret imm16` rejected, privileged/runtime forms rejected, non-constant indexed
stack-derived accesses rejected `indexed_stack_access` (constant-index folding for full-width
immediate movs in round 4), post-escape non-stack reads rejected `stack_ptr_escape`
(straight-line-segment scoped; non-indexed `push qword [reg]` through provenance still
Neutral; storing rsp/rbp itself is not escape), non-exact/unknown pointer arithmetic, drift through unknown
writes, no proved x86 checker; not the proved
checker);
`prototype/manifest/` is sample output only; `artifact/` is refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, zero warnings, peak 18431.2 MB, 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`); never invokes `antt`).

Do **not** run E1'/E2'/E8'/E9' on the toy as if they were results: the toy has 6 functions,
no ELF, no codegen, no analyzer, and no real runtime; percentages would not generalize and
would violate the stop rule. Every M1 output stays in a clearly labelled `dry-run/`
directory.

**Evaluation gates (evaluation stages; not kill-gate milestones):**

| Gate | Stage | Experiments worth running | Go if | No-Go action |
|---|---|---|---|---|
| **G0** | M1 (now) | E4' toy AnTT check; E3' toy mutation replay; E11' tabletop | M1 criteria green (`m1-killgate.md:353–360`); no new axiom; `has_res` path understood | Stop per `m1-killgate.md:360`; do not build analyzer/real checker/preamble/harness; rescope |
| **G1** | M2 (real checker) | E3', E7', E11' H/C, E6' micro, E8' micro | 0 false accepts; 0 handshake bypasses; 100% cert valid on baseline-produced images (any failure triaged as recorded limitation, not silently excluded); checker terminates on malformed inputs | Fix checker; do not run E1'/E2'/E9' until green |
| **G2** | M3 (real programs) | E1', E2', E5', E8' real, E9', E10' | E2' rejects 100% of `W-frame`/`W-rec` at 8 MiB and ≥90% of stack-class `W-*` variants (residuals reported separately); `FR-A = 0`; E9' ≥50% of real programs with indirect sites fit 8 MiB; E8' median `R_tight ≤ 10×` | Rescope per §12.2; do not write the headline claim |
| **G3** | Paper | E12' | Functional outputs byte-identical; manifest schema valid; residual ledger complete; `make repro < 2 h` | Artifact-only paper; no evaluation claims |

**G0 is currently blocked.** M1 is not green as of 2026-12-30 (1915 declarations in 41
modules at HEAD `e54370b` (library commit `942249a`); `has_res` proved for `K_toy` over `InToyR` and vacuously under legacy `InToy`;
`LeafClose` closes `NoResidualAbort K_toy leafProgram`, supplies concrete leaf
`MIRRun`/`FairMIR`/`IsFair`/`Starts_B`/replay, refutes the universal `is_built`/
`handshake_code` fields and proves the fully closed leaf theorem; `ResourcesInst` constructs
concrete `modelR`/`modelT` from trusted `build_model (a_table ℕ zero)` and instantiates the
`Allow` moves/`Res`/`ResProof`/`Keep_BR`/`HasRes` at it (plus `P1_model`–`P3_model` (P2
per-`x`) and `rowP0_model`–`rowP3_model` from the 1701 batch, and `P2_universal_model` from
the 1735 batch; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is
now `pub`)), closing the "no concrete model
instance" residual; `H1Link` (37 at HEAD `942249a`, 34 at `f529373`, 33 at `76e1a9f`; adds `AllowSoundSt_used`, then `AllowSoundSt_of_credit` as a cheaper direct tuple proof on 2026-12-29, then `AllowSoundSt_credit` on 2026-12-30) adds concrete carrier semantics
`AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/
`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and the `Saved`/`CtxPossible`
split/rejoin invariant, proving the possibility-level stack-credit link from `Allow modelT n`
to `StackThread.used`/`B`; `L3Closure` (54 at HEAD `942249a`; 52 at `f529373`; 49 at `aaabd75`; adds `l3cMeetsClaim_gen` + projections, then `l3cMeetsClaim_gen_K` + `l3cMeetsClaim_always`) refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf and
inhabits `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ` at the leaf;
`P03Concrete` (96 at HEAD `942249a`; 83 at `4c6d887`) proves old `codeP0`–`codeP3` blocked (P0 by `p0_no_codeP0`/`p0_not_intoy_nil`;
P1–P3 formally blocked as structurally impossible with concrete MIR `Program` via the 2026-12-29 formal blocker package `toyA_call_const`/`codeP1_zero_shape`/`codeP2_zero_shape`/`codeP2_base_shape`/`codeP2_rec_shape`/`codeP3_zero_shape`/`codeP1_enter_required`/`codeP2_enter_required`/`codeP3_enter_required`/`res_no_fault`/`res_no_handled_call`) and supplies a new non-empty-argument `InToyR` inhabitant
`puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`;
arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption (`ResK` proves
`has_res_K`/`HasResR_K` under `KZeroOK` and refutes unrestricted arbitrary-K `HasResR` at
the leaf), arbitrary-program `L3ModelL3R`/`HypToyL3R`, old
`codeP0`–`codeP3` inhabitants (P0–P3 threshold realizations unachieved), the generic
all-step `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled flat/tree simulation
(`L2SimHalting` 17 proves the non-degenerate halting `l2simHalting`), `NotStackExhaustStep`, executable/MIR
correspondence, the remaining H1 residuals (cell-level iff/countermodel for the old restore —
blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in
`research/h1-link-2026-12-25.md` — and concrete-state `AllowSound` (specific carrier state
`g`) threading; the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are
proved in `H1StepMatch` 9 and model-level `AllowSoundSt` is threaded through both by
`H1StepSound` 6; call/return
semantics are `CtxPossible_call`/`CtxPossible_return`; all four P-code tables have
concrete `ResProof`/`ResRow` instances at `modelT`: `P0_model`–`P3_model` (P2 per-`x`),
`rowP0_model`–`rowP3_model`; the 1735 batch adds universal P2 at 8256 as `P2_universal_model`
(`Toy.P2_universal` is now `pub`)) and restricted Theorem 1 hypotheses open). The dry-run harness
exists but no evaluation stage below can start as a paper result.

**1915 proof-state notes at HEAD `e54370b` (1735 → 1803 → 1806 → 1833 → 1851 → 1876 → 1885 → 1887 → 1906 → 1909 → 1912 → 1915; 2026-12-30 `sw-lemmas` adds `L2SimBridge` 8 `callFitsState_calls`/`callFitsState_calls_of_le` and `H1Link` 37 `AllowSoundSt_credit` → 1909, then `sw-lemmas2` adds `H1Link` 38 `AllowSoundSt_used_credit` and `H1StepSound` 4 `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit` → 1912, then `sw-lemmas3` adds `H1Link` 39 `AllowSoundSt_calls_credit` and `H1StepSound` 6 `stepMatch_used_le`/`stepBMatch_used_le` → 1915; 2026-12-29 adds `L3Closure` 54 `l3cMeetsClaim_gen_K`/`l3cMeetsClaim_always`, `LeafK` 26 `theorem1_leaf_K_erun_ok`, `H1Link` 36 `AllowSoundSt_of_credit` + proof6 `AllowSoundSt_calls_used` + proof6 `AllowSoundSt_calls_used`, `Term` visibility-only `pub` marks, `P03Concrete` 96 formal blocker package for old `codeP1`–`codeP3`, `L2SimBridge` 6 `flatCallBudget_of_succ` + visibility-only `pub` `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used`, `L2SimBudget.project_calls_callFits` reverted at 4718592 bytes/18429.4 MB; canonical wrapper check exit 0, 41 modules / 1915 declarations admitted, 0 rejected, 0 holes, 229 dependency modules, 0 warnings, peak 18431.2 MB at 18.0 GB cap; cert-checker 838/838 tests, no skips (round 10 + red-team round 10/10b/10c/10d); artifact `M1-toy-partial-1915`, 282 checksums now including `docs-806`, `sw-lemmas3` and `redteam-round10d`; 283 after `docs-838`); `LeafK` 25 at `07276ef` closes the leaf theorem for arbitrary `K` under `KZeroOK K` and `K.total ≡ some A`, embeds `TableWitness.twRun` into the extended machine and adds arbitrary-`K` table-ending corollaries; misc2 at `f529373` adds `Term` P2 root fuel `p2_fuel`/`p2_rec_fd`/`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` completing the P0–P3 `RootFuel` family at 8256 via `P2_universal`, `L3Closure` general `l3cMeetsClaim_gen` + `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends` projections, and `H1Link.AllowSoundSt_used`; `L2SimBudget` 2 at `ca72f75` adds `callFitsState_brMirCallsStep` and `runB_step_match`, `L2SimBridge.brMirCallsStep` is `pub`, and `Lib.antt` adds `pub mod L2SimBudget` → 40 exports + `Lib` = 41 modules).** `InToyFix` defines the inhabited wrapper-aware `InToyR`
(`leafInToy`/`leafInToyTables`, `leafResProof`); legacy `InToy` is proved uninhabited
(`ToyProgram.intoy_uninhabited`), so legacy-premise theorems are vacuous. `Vacuity` proves
`T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Keep_BE` for `leafProgram` empty for all
`K`/`B` (`keepBE_leaf_false`), `Keep_B` at `B = 0` empty, leaf `henter` empty, and `HasRes`
inhabited only vacuously. `PortR`/`PortR2` port the match/HasRes/replay/fairness/Theorem 1
wiring to `InToyR` (`has_res` for `K_toy`, concrete `leaf_keep_R`/`leaf_keep_tables_R`/
`leaf_keep_toyw_R` for `64 ≤ B`, `theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy
leafProgram` left); `LeafClose` closes that hypothesis (`lcLeafNoResidual`), gives concrete
leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`,
refutes the universal `is_built`/`handshake_code` fields, and proves the fully closed
`theorem1_leaf_toy_R_closed`/`_closed_keep`. `ResourcesInst` (25) constructs concrete
`modelW`/`model`/`modelR`/`modelResources`/`modelT` from trusted
`RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates `allowModel`/
`allowModel_zero`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32
moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`,
`leaf_keep_R_model`, `has_res_model` (model-only; legacy `InToy` remains vacuous; report
`research/modelp-2026-12-25.md`); the 1735 batch adds `P2_universal_model` (commit `b3d0f13`,
`ResourcesInst` 24 → 25), so universal P2 at 8256 is added as `P2_universal_model`
(`Toy.P2_universal` is now `pub`). `H1Link` (34 at `f529373`, 33 at `76e1a9f`; adds `AllowSoundSt_used`, with `AllowSoundSt_of_credit` reverted at 18431.5–18431.9 MB allocation failure) adds `drop_cells`/`allow_drop`/
`fresh_supply_zero`/`split_supply`/`split_fresh`, `Saved`/`CtxPossible` (`CtxPossible_allow`/
`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`model_ctx_nil`), `AllowHolds n g`
on `modelR.Carrier`, `AllowPossible`/`allow_possible`, `AllowHolds_drop`/`AllowHolds_rejoin`/
`AllowHolds_split_upd`/`AllowHolds_spend_upd`, `AllowCredit`/`AllowCredit_calls`/`AllowSound`/
`AllowSound_zero`/`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`,
`AllowPossible_drop`/`AllowPossible_drop_model`, `LivePossible`/`LivePossible_sound`/
`MatchPossible`, proving the possibility-level credit link; cell-level iff/countermodel
(blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in
`research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier state `g`)
threading remain open (`StepMatchPossible` and `StepBMatchPossible` are proved in
`H1StepMatch.antt` 9 and model-level `AllowSoundSt` is threaded through both by
`H1StepSound.antt` 2; `ResK` 43 adds
the `KZeroOK` arbitrary-K layer and leaf refutation; `ResKModel` 14 adds `K_unit`/`K_toy`
model instances and four `modelT` threshold negatives; `ResKReplay` 5 adds old-step
`Keep_BE_R_old` and arbitrary-`K` `replay_has_res_K_R`/`replay_has_res_fair_K_R` (old-step
`RunBE` only); `ResKLeaf` 1 adds `lcLeafReplay_unit`; `L2SimHalting` 17 adds the non-degenerate
halting `l2simHalting`; `L2SimBridge` 5 gives the generic all-step bridge under explicit
`FlatCallBudget`/`FlatCallBudgetIndirect` guards (canonical `brMirCallsStep` only; guard
derivation from a run reverted at the 18 GiB cap); `L2SimValidR` 1 ports B4 to `InToyR`
(`valid_sound_to_no_stack_fault_R`) and `L2SimValidRLeaf` 1 instantiates it at the leaf). `L3Closure` (52 at `f529373`; 49 at `aaabd75`; adds `l3cMeetsClaim_gen` + projections) refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at
the leaf, inhabits `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ` at
the leaf and supplies returned-run-restricted witnesses and `l3cLeafConcl`. `P03Concrete` (83)
proves old `codeP0`–`codeP3` blocked (P0 by `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3
blockers documented) and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with
`puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes` (P0–P3 threshold realizations
unachieved). `TableWitness` (18, commit `d29e743`) gives a concrete `table_exhausts` step/run at `leafProgramT` (`twStep2 : StackStep leafProgramT port_zero_w 64 (live twTablesSt worldEmpty) (StackState.halted (aborted table_overflow) [])`, `twRun`/`twRuns`/`twEnds`) plus `twEndClause` for any `K`, while generic table-overflow obligations remain open. Runtime fixes in `D:\rq1-work\work-runtime`/`work-runtime2` (full 33-file
patch on fresh `rattle-src` + 5 comment-only markers; missing exit-125 `Prepares` case and
`TheConstants` listing copy recorded) are source-level and unbuilt/unproved; **do not merge
yet** (`research/runtime-integration-2026-12-26.md`). `research/real-elf-2026-12-26.md`
records no genuine x86-64 ELF produced and zero blocked eval rows solely on an ELF; P3.5
remains blocked.

**Go/No-Go hinges (planning targets, not results):** (1) E2' rejects 100% of `W-frame`/
`W-rec` at 8 MiB (plus ≥90% of stack-class `W-*`); (2) E3'/E11' produce 0 false accepts and
0 handshake bypasses; (3) E9' shows ≥50% of real programs with indirect sites fit 8 MiB;
(4) E8' median `R_tight ≤ 10×`. If any fails, rescope before writing the paper.

**What changed from E1–E10 (summary; full findings in §2):** four old pass conditions could
not fail (E2's "rejected *or* forced to a larger budget", E6's "valid target code", E9's
"must be reported", E10's "no unmeasured claim"); three observation methods contradicted the
same-image requirement (E3/E8 shadow-stack or same-layout instrumentation; E9 instrumented
build); two used the wrong unit/denominator (E1 per-program budget for per-function coverage;
E3 max `observed/φ` per function vs per-run safety / per-program precision); the plan lacked
a same-binary external baseline (AbsInt aiT/StackAnalyzer), a ground-truth `φ` audit, a
frozen universe, pre-registration, denominator discipline, power analysis, and a checker DoS
bound. E11' (falsification-first) and E12' (artifact/conjunction) are new arms.

**Coverage of the three proposal pieces:**

| Piece | Experiments | Evidence that would support it | Evidence that would falsify it |
|---|---|---|---|
| (i) `⊢_res^w` stack-abort-forbidding judgment | E1', E2', E5', E10'; toy `has_res`/P0–P3 at M1 | Every reachable total function has a weight or reported cycle; `W-*` lose verdict at 8 MiB; messages name cycle; contracts do not ripple. | A `W-*` retains `total`; a legitimate program is rejected with a valid derivation; recursion accepted at constant budget. |
| (ii) analyzer + checked certificate over final ELF | E3', E6', E7', E8', E9' | 0 false accepts; cert valid on every produced image; `HWM_res ≤ φ`; target closure; `B_min` usable. | A mutated cert is accepted; a valid image has no cert; `HWM_res > φ`; a taken target is outside `ρ`. |
| (iii) runtime handshake | E11' H-1..H-10; E5' `handshake` class | Refusal when effective room `< B + E_rt + E_sig`; no bypass; refusal pre-`main` and outside the claim. | Program runs with room `< B`; check bypassed by `getrlimit` failure, `prlimit`, or env size; refusal mistaken for a return. |
| Conjunction (paper's claim) | E12' + E2' + E8' | Manifest complete and byte-identical; vacuous programs rejected; every accepted program's observed high-water mark ≤ certified budget. | Any accepted program crashes with a stack fault; manifest incomplete or non-deterministic; residual ledger hides a reachable channel. |

---

## 1. Corpus and common harness

Corpus grades:

- `C-tests`: everything under `rattle/tests/programs` only.
- `C-apps`: `rattle/examples` (zlib, ray tracer, recursive crates confirmed at `3237c14`)
  and any named application benchmarks; if an example is not present at the commit, record
  it as `unavailable` with path, commit, and command rather than silently dropping it.
  E2'/E8'/E9' use the deduplicated union `C-tests ∪ C-apps`; dedup by SHA-256 of the source
  tree, not by path; record symlink aliases (`witness-notes.md:101–104`). No program counted
  twice.
- `C-vacuous`: the `W-*` witnesses from E2' (old-verdict programs that only made progress if
  the walk did not overflow), plus `R-*` residuals reported separately.
- `C-synthetic`: the microbenchmarks M1–M23 below, against analyzer/checker.
- **Authored programs** are labelled `A` in every table and are not counted as independent
  evidence of external validity. Freeze authored source hashes before measuring; if an
  authored program changes after a pilot, re-run everything for that program and report the
  change.
- **Inputs:** 30 deterministic inputs per program (seeded; §10.2), plus 3 hand-written edge
  cases; store generator and input hashes. For `W-*`, missing-data rule: if a `W-drop` or
  other variant does not compile, record `unavailable` with the failing command and error.

For every corpus program record a row (`out/programs.csv`, Appendix C): `program_id`,
`kind` (existing|authored|micro|adversarial), `source_sha256`, `build_recipe_sha256`,
`rattle_commit`, `antt_commit`, `config` (`dev|o3|baseline|o3-wp`), `features`
(recursion|indirect|dyn|generic|tls|scope|drop|signal|vdso|asm), `loc`, `modules`, `claim`
(`total|never_panics|ensures|always|detaches|limit`), `B_root`, `B_min`, `E_rt`, `E_sig`,
`phi_hash`, `phi_count`, `cert_sha256`, `cert_verdict`, `checker_verdict`,
`proof_verdict_pre_res`, `proof_verdict_res`, `budget_auto` (inferred|annotated|hand|
rejected), `hwm_res_max`, `hwm_touch_max`, `inputs_sha256`, timing fields, `notes`.

All machine-generated harness tables are produced from a single command and checked for
reproducibility: two clean runs with the same seeds and inputs must produce identical rows
(functional outputs byte-identical; timings excluded). Human-reader timings (E5') and
qualitative friction notes (E10') are kept in separate labelled files, not under the
byte-identical rule. No evaluation result is read into the proof; the report is checked
output, not a proof (P3.5).

### 1.1 Microbenchmarks M1–M23

Each microbenchmark is a small program (≤50 LOC, one file) with a parameter sweep; compiled
at the four repo configs (`Dev`, `-O3`, `--baseline`, `-O3 --whole-program`) and, where
relevant, with `--main-stack-budget` on the grid `{64 KiB, 1 MiB, 8 MiB, 64 MiB}`. Pass/fail
is per (program, config, input), not per aggregate. M1–M20 are from the 2026-12-22 expansion;
M21–M23 are added from the source-verification corrections (§8).

| ID | Construct | Sweep | Stresses | Expected envelope | Pass/fail |
|---|---|---|---|---|---|
| **M1** `rec-linear` | `f(n) = if n==0 {0} else {f(n−1)+1}` | `n ∈ {10, 100, 1k, 10k}` | Recursion, `Allow`, `Measure`, frame-per-call | `φ ≈ 32–64 B`; `B_min(n) ≈ n·φ + 64` | Relative error ≤5% vs measured `HWM_res`; monotone in `n`; reject at `B_min−1`. |
| **M2** `rec-tree` | Binary tree traversal, depth `d` | `d ∈ {10, 15, 20}` | Data-dependent recursion | `B_min ≈ d·φ` | `B_min` scales with `d`; no constant accept; reject at `B_min−1`. |
| **M3** `mutual` | `f→g→f`, 3 functions | depth `n ∈ {10, 100, 1k}` | Mutual recursion, call cycle | `B_min ≈ n·(φf+φg)` | Cycle reported; `B_min` linear; no free restore. |
| **M4** `deep-chain` | 256 generated functions `f0→…→f255` | none | Call-graph sum, inlining | `B_min = Σφ` at `Dev`; smaller at `-O3 --whole-program` if inlined | Cert valid at all configs; if whole-program inlines, record reachability change and re-check `TableAgree`. |
| **M5** `large-frame` | `[u8; N]` local, kept live | `N ∈ {1024, 4095, 4096, 4097, 8192, 64 Ki, 1 Mi, 8 Mi, 16 Mi}` | Frame size, probe boundary, DCE | `φ ≈ N + 16–64 B`; probe obligation iff `N ≥ 4096` under toy rule | `φ` within 64 B of `N + overhead`; reject without probe at `N ≥ 4096` under the toy/checker shape; reject at `B < φ`. |
| **M6** `dyn-scope` | Nested `for_scope` with sizes `1024, 2048, 4096` | 1–3 scopes | Dynamic stack, cumulative `H_dynstack` | `φ` includes max cumulative scope sum | If construct unsupported: reject with class, never silently accept; if supported: `HWM_res` within 5%. |
| **M7** `indirect-k` | Table of `k` functions, frames `32…4096` | `k ∈ {2, 8, 64}` | Indirect target set, `ρ` | `card(T) = k`; `φ(site) = max` | No missing target; `B_min` within 2× of all-targets max; closure assertion holds every execution. |
| **M8** `dyn-trait` | Trait with 2 impls, one large frame | 2 impls | `dyn` dispatch, witness table | `card(T) = 2`; `φ = max` | Both targets present; `B_min` uses max, not average. |
| **M9** `generic-2` | Generic `f<T>` instantiated at `u8` and `[u8; 8192]` | 2 instantiations | Generic witness/table | `card(T) = 2`; `φ = max` | Both instantiations in `T`; no monomorphization escape. |
| **M10** `tls` | `thread_local` 4 KiB, accessed at depth 10 | 1–2 TLS vars | TLS init/access, `find_thread_local` | `φ` includes TLS access; `main` uses static copy (`r14 = 0`); child copy in `locals_size` at thread start, not a per-call frame charge (D2) | If unsupported: reject; if supported: `φ ≥` observed; no crash; no per-call TLS frame charged. |
| **M11** `drop-list` | Linked list of 10k nodes with recursive `Drop` | 1k/10k nodes | Destructors, recursion at exit | `B_min` linear in depth | Accept with linear `B_min` or reject; no silent accept at constant `B`. |
| **M12** `sig` | Install `SIGUSR1` handler with 4 KiB local; `raise` at depth 100 | 0/1 handler; `SA_ONSTACK` off/on; AVX-512 variant | `E_sig`, signal frame depth | `E_sig ≥` measured kernel frame + handler frame × nesting depth (or no-handler side condition); AVX-512 XSAVE | Handshake reserves it or subscription rejected; `SA_ONSTACK` rejected (out of scope). |
| **M13** `tail` | Last action is a self-call | `n ∈ {10, 100, 1k}` | Tail-call `jmp`, frame elision | At `-O3`, `jmp` may replace `call`; `φ` unchanged or smaller | If `jmp`, no frame growth; cert matches `HWM_res`; do not assume a `call` frame. |
| **M14** `vDSO` | `clock_gettime` 1000× at depth 10 | 1/1000 calls | vDSO caller stack, `reserve = 4112`, user-code path | Pre-main `record_clock` ≤4088 covered by `reserve`; user-code `try_clock` at depth needs a 4096-byte pseudo-frame charge at the call site (or routing through reserve) | If accepted at `B = Σφ` without a charge and touched > `B`, soundness bug (R3-02); measured touched ≤4088; if >, `E_rt`/charge wrong. |
| **M15** `argv-env` | `main` with `env -i` vs 1 MiB env; 1 vs 10k argv | 4 combinations | Initial stack layout, `BYTES_ABOVE_PATH = 9216` (above `main` entry) | `B_min` stable ±1 page; handshake may refuse if effective room `< B + E_rt + E_sig` | `B_min` does not depend on env size beyond one page; record refusals separately; `BYTES_ABOVE_PATH` not in below-entry `E_rt`. |
| **M16** `probe-boundary` | Two arms: (a) toy/checker shape `sub rsp, N` + write `[rsp]` with/without page-spaced touches; (b) real shape `sub` inside certified frame/claimed span, and a move-first window | `N ∈ {4095, 4096, 4097, 8192, 16384}` | Stack-clash/probe, `L2.probe` (corrected) | (a) reject without page-spaced touches at `N ≥ 4096` (toy `ProbeWitness`); (b) accept in-span access without codegen probes (claim_stack probe maps claimed span), reject a pre-check window > `reserve` | Expected verdict per `N`/arm; no skipped-page accept; do not require probes on normal prologues unless backend emits them. |
| **M17** `push-loop` | `push` in a 1000-iteration loop | 10/1000 | Dynamic `rsp`, no static frame | Reject (unbounded `rsp` decrease) or bound by loop count | If accepted, cert includes loop bound; otherwise reject. |
| **M18** `alloca-sym` | `for_scope(n)` with `n` from input | `n = 0, 1, 4096, 1 Mi` | Symbolic dynamic stack | Reject unless `n` bounded by `requires` | No constant accept for unbounded `n`; reject with `class = dynamic`. |
| **M19** `frame-align` | Frames `8, 16, 24, 4088, 4096, 4104` | 6 sizes | Alignment, return slot | `φ` = size + 8 (return slot) + alignment | Within 8 B; no off-by-one at page boundary. |
| **M20** `init` | Constructor/`_init` with 8 MiB frame (if build supports it) | 1 | Pre-`main` code, `DT_INIT`/`init_array` | Either covered by `φ`/`E_ctor` or rejected | Reject or cover; never accept a pre-`main` frame outside `E_rt`. |
| **M21** `probe-contract` `[proposed]` | `rt_sigprocmask(3, rbx, 0, 8)` probe at a mapped vs unmapped address | 2 variants | Probe contract (`copy_from_user` vs `how` validation ordering; `-EINVAL`/`-EFAULT`) | `mmap` page at probe address ⇒ `-EINVAL`; `munmap` ⇒ `-EFAULT`; or use `mincore`/`msync` fallback | Probe contract holds on the target kernel; if not, probe broken/no-op (R3-04) and fallback required. |
| **M22** `move-first-window` `[proposed]` | Deliver a signal in the window after `MakeRoom`/`OpenFrame` moves `rsp` and before `CheckStack` (large `count`/`nparams`) | 4 window sizes | Pre-check window vs `reserve`, `L2.sig`/`E_sig` | Window ≤ `reserve` (or test-first reordering); signal frame lands in mapped reserve | If signal frame lands below claimed bottom or crashes: fail; add / bound window. |
| **M23** `ctor-tls` `[proposed]` | Static constructor/`init_array` frame + TLS access at startup | 1 ctor, 1 TLS var | `E_ctor`/`E_tls` in `E_rt`, `locals_size` | Covered by `E_rt`/`locals_size` or syntactically excluded | Never accept an uncovered pre-`main` constructor/TLS frame outside `E_rt`. |

**Microbenchmark pass rule:** for every image and input, either (a) certificate valid and
`Side` true at `B ≤ 8 MiB` (or the config's budget grid), with `HWM_res ≤ φ` and
`HWM_touch ≤ φ` on the same image; or (b) a recorded rejection with a class and `B_min` if
finite. Any crash, any `HWM_res > φ`, or any acceptance with `B_min > 8 MiB` counted as a
pass is a failure.

### 1.2 Real programs R1–R8

"Real" means ≥300 LOC or ≥3 modules. Three are confirmed at `3237c14`; five must be authored
and are labelled `A` (not independent external-validity evidence).

| ID | Program | Source | LOC (target) | Features | Workload | Expected `B_min` envelope | Pass/fail |
|---|---|---|---|---|---|---|---|
| **R1** | zlib | existing `rattle/examples` | ~3k | Compression, loops, buffers | Compress/decompress 1 MiB | 64–256 KiB | Cert valid at 4 configs; `HWM_res ≤ B_min`; runtime overhead <5%; `B_min < 8 MiB`. |
| **R2** | Ray tracer | existing | ~1k | Floating point, deep calls | 512×512 scene | 32–128 KiB | Same; no recursion; `φ` stable across `-O3`. |
| **R3** | Recursive crates | existing | ~1k | Cross-crate recursion, measures | Tree depth 10–20 | 1–16 KiB | Cert valid; `B_min` linear in depth; cycle reported. |
| **R4** `A` | JSON parser | authored | ~400 | Recursive descent, data-dependent depth | Depth 10/100/1000; malformed inputs | 0.5–2 MiB at depth 1000 | `B_min(depth)` within 10% of measured or rejection with cycle; no constant accept. |
| **R5** `A` | Lisp interpreter | authored | ~800 | `eval` mutual recursion, `dyn` dispatch, allocation | 10k-node AST | 64–512 KiB | Cert valid; `card(T)` for `eval` reported; `HWM_res ≤ B_min`. |
| **R6** `A` | SHA-256 + ChaCha20 | authored | ~300 | Fixed loops, word arrays, no recursion | 1 MiB | 8–32 KiB | Cert valid; no false refusal; `B_min < 64 KiB`. |
| **R7** `A` | Embedded state machine | authored | ~200 | No heap, fixed buffers, 16 KiB target | 1M transitions | 4–16 KiB | Cert valid at `B = 16 KiB`; handshake refuses at a budget below `B_min` (e.g. `B_min/2`). |
| **R8** `A` | LZ4 decompressor | authored | ~250 | Parsing, bounds checks, small frames | 1 MiB compressed | 16–64 KiB | Cert valid; `HWM_res ≤ B_min`; no over-read. |

**Real-program pass rule:** same as micro, plus: if the program uses indirect calls, closure
assertion (`taken target ∈ T(site)`) must hold on every execution; if it uses recursion,
`B_min` must be reported as a function of the input or documented as a fixed bound with the
input range.

### 1.3 Adversarial cases A1–A24

Every case has a pre-registered expected verdict and a reason code. "Unsupported" is a valid
expected verdict (out of scope or rejected construct), but it must be explicit, not a silent
accept. Reason codes in Appendix B. Expected entries marked **†** are corrected per the
source verification (§8); do not run the old expectations.

| ID | Case | Construction | Expected | Pass criterion |
|---|---|---|---|---|
| **A1** | Branch into probe | `jmp` into the middle of a probe sequence | Reject | Reason `probe_predecessor`; no accept. |
| **A2** | Under-approximated frame | Cert `φ(f) = true − 1` | Reject | Reason `frame_bound`; `HWM_res > φ` would be a soundness bug. |
| **A3** | Data-dependent recursion | `rec(n)` with `n` from `argv`, no bound | Reject or symbolic `B(n)` | If accepted with a constant, fail. |
| **A4†** | Stack clash / large descent | `sub rsp, 1 MiB` then write `[rsp]`; separately a move-first `MakeRoom`/`OpenFrame` window | (a) Reject only if access leaves certified frame/`[r15, entry_rsp]` or toy `sub ≥ 4096` without page touches; (b) an in-span access after `claim_stack` probe is **not** a clash (claimed span mapped); (c) move-first window > `reserve` is a signal-window failure, not a page-probe fact | Follow corrected `L2.probe` (in-span + pre-check window); expected verdict registered per variant; no skipped-page accept inside span; no acceptance of uncovered out-of-span access. |
| **A5** | `ret` mismatch | `add rsp, 8; ret` | Reject | Reason `ret_offset`. |
| **A6** | `push`/`pop` imbalance | `push` without matching `pop` | Reject | Reason `rsp_interval`. |
| **A7** | Indirect omission | Remove a reachable target from `cert.targets` | Reject | Reason `target_closure`; toy `N1_rejected` shape (`STACK-BOUNDED.md`). |
| **A8** | Extra target | Add an unreachable target to `cert.targets` | Accept only with recomputed `φ`; otherwise reject | If accepted, `φ` must be `max` over new set. |
| **A9** | IFUNC | ELF with `R_X86_64_IRELATIVE` | Reject/unsupported | No accept; reason `ifunc`; add relocation classification / `NoCodeRelocs` (R3-07). |
| **A10** | ICF aliases | Two symbols at same address | Accept with correct `φ` | No double count; no missed function. |
| **A11** | `DT_INIT` | Constructor with 8 MiB frame | Reject or cover (E_ctor/E_rt) | No pre-`main` frame outside `E_rt`. |
| **A12** | Writable text | `mprotect`/ELF flags make `.text` writable | Reject | Reason `writable_text`. |
| **A13** | Truncated ELF/cert | Cut bytes at 50%, 90% | Reject, terminate | No crash; ≤60 s. |
| **A14** | Wrong build cert | Cert from another build | Reject | Reason `hash_mismatch`. |
| **A15** | Oversized handler | Handler frame > `E_sig` | Reject subscription or reserve | No crash under signal. |
| **A16** | `sigaltstack` | `SA_ONSTACK` handler | Reject/unsupported | Out of scope, not silently accepted. |
| **A17** | `spawn` / process-creating syscall | Reachable `spawn`, or `clone`/`fork`/`execve` via `system_call` | Reject | `E25` premise and `NoSpawn(p,K)`/`K.limit` forbidding process-creating calls (R3-06). |
| **A18** | `asm` outside subset | Inline asm with `rsp` change | Reject | `L2.decode`/`Subset`. |
| **A19** | Huge cert | 10^6 target entries | Reject or terminate ≤60 s | Resource bound (`resource_limit`). |
| **A20** | Post-link patch | `dd` changes `sub rsp, 32` to `8192` | Reject old cert | Reason `bytes_changed`. |
| **A21†** | vDSO deep | `clock_gettime` at max depth (user-code path) | Reject unless a 4096-byte pseudo-frame is charged at the call site (or routed through reserve); pre-main `record_clock` covered by `reserve = 4112` | If accepted at `B = Σφ` without charge and touched depth > `B`: soundness bug (R3-02); measure touched ≤4088. |
| **A22†** | Huge env/argv | 1 MiB env, 10k argv | `B_min` stable ±1 page; handshake may refuse if effective room `< B + E_rt + E_sig` | No shift of `B_min` beyond a page; `BYTES_ABOVE_PATH = 9216` is above `main` entry and not in below-entry `E_rt`; refusals recorded, not counted as acceptance. |
| **A23†** | Limit lowered mid-run | Parent `prlimit` after check | Document point-in-time TOCTOU; no "throughout" claim; measure window | Assumption E6; add `prlimit64` to excluded calls/seccomp; if paper claims runtime guarantee without E6 premise, falsifies it. |
| **A24†** | ASLR/RNG | 1000 runs with `setarch -R` vs default | Verdict identical | No address-dependent accept; include relocation/base-invariance check (R3-07). |

**Adversarial pass rule:** 100% expected-verdict match; 0 false accepts; 0 crashes; 0
timeouts >60 s; reason codes match the registered code. Any mismatch is a stop-the-line bug.

### 1.4 Corpus assembly and counts

- **Unit:** a *program* is a source tree with a `main` and a build recipe; a *function* is a
  MIR `FunctionId`; a *site* is a `(function, PC)` pair in the final image. State the unit in
  every table header.
- **Counts (target, envelopes):** 23 microbenchmarks × 4 configs = 92 images; 8 real programs
  × 4 configs = 32 images; 24 adversarial cases × 2 variants = 48 images. Total **≥172
  images**. Cert mutants: 20 operators × 40 images = 800.
- **Missing-data / unavailable rule:** if a named example is absent at the commit, record
  `unavailable` with path, commit, and command; never drop. Same for a `W-*`/M-row that does
  not compile (`W-drop` may use async/futures/`impl Trait` nesting that Rattle lacks).

---

## 2. Audit of E1–E10 and what changed in E1'–E10'

| Old ID | Defect in the 2026-12-22 draft (evidence) | Fix in this revision |
|---|---|---|
| **E1** | Unit mismatch: per-program `main_stack_budget` applied to per-function coverage (`:49–52`); binary `budget_auto`; "no minimum %" makes headline descriptive; "environment max" depends on `pick_most`/`pick_sizes`; moving universe. | Freeze function universe from baseline symbol table + source hash; per-function status enum; two tables (per-function `w(f)` coverage; per-program `B_min` on grid `{64 KiB, 1 MiB, 8 MiB, 64 MiB}`); separate `total`/`never_panics`; drop "environment max"; no silent drops. |
| **E2** | "Rejected **or** forced to a larger handshake budget" cannot fail; `W-heap` expected to survive contaminate denominator; `--baseline` codegen flag confused with pre-`⊢_res` verifier; `-O3` tail-call can remove frame; `W-drop` may not compile. | Pass = 100% `W-frame`/`W-rec` rejected at default `B = 8 MiB` on `Dev` and `--baseline`; `B_min > 8 MiB` reported as failure not pass; `-O3` rejected or `optimized-away` with image diff; residuals split to `R-*`; rename baseline verifier `pre_res`; compile-check `W-drop` first; MIR trace hash. |
| **E3** | "Shadow-stack tracker inserted without changing frame layout" self-contradictory; no independent `φ` oracle; equivalent mutants; MIR-level `φ` sum conflated with observed stack; `max observed/φ` wrong unit. | External QEMU/Unicorn replay of exact ELF for `HWM_res` + ptrace cross-check; ptrace/Intel PT for depth; pre-registered 20 operators; independent equivalence filter; ELF cases; Wilson CI; per-function `observed/φ` and per-run `HWM_res/B` separated. |
| **E4** | `p95 over 5 runs` is max of 5; annotation tokens undefined; "no per-call instrumentation" measured by timing cannot falsify a 1% effect. | `n=30` after 3 warmups, `taskset`, performance governor, bootstrap median CI; AST token count; `.text` diff to prove no per-call instrumentation; report worst program; no fixed gate. |
| **E5** | 2–3 readers cannot estimate a median; expected class known to authors; "no message claims total" nearly vacuous; logic-stage vs codegen-stage diagnostics conflated (`φ` only after codegen). | `n=8` blinded readers, counterbalanced; structured JSON diagnostics; script-check cycle against MIR call graph; two authors label expected class, report Cohen's κ; separate `measure`/`side_symbolic`/`side_concrete`/`handshake` classes; `φ` only where it exists. |
| **E6** | "100% of produced images for valid target code have a valid cert" circular; "valid target code" defined by analyzer handling. | Denominator = every image baseline compiler produces and runs to completion on fixed input; any analyzer failure counts; reachability-set equality; cross-config cert replay must reject; proof hash modulo `w`; `Side` failures classified as budget rejections. |
| **E7** | "Accepted with sound cert or rejected with reason" lets wrong reason pass; positive control too weak; real-ELF part deferred; probe/move-first rule outdated. | Pre-register expected verdict + reason code for A1–A24; 5 positive controls; add ELF/linker cases; 60 s timeout + resource bound; corrected A4/A21/A22/A23 from source verification; toy first then real ELF. |
| **E8** | `B_cert` undefined for recursion; HWM method ambiguous; no independent baseline; cross-build comparison risk; safety check vs reporting trigger conflated. | Define `B_min`/`W_dag` (undefined on cycles); two metrics `HWM_res`/`HWM_touch`; ≥20 inputs + 1 CPU-hour worst-input search; per-function `R_local`; aiT/`-fstack-usage` reference; report max not mean; trigger at median >10×/p95 >20×. |
| **E9** | "A collapse must be reported" cannot fail; instrumented build ≠ analyzed build; devirtualization/inlining at `-O3`. | Same-image Intel PT or QEMU plugin; map target to `FunctionId` via cert function map; closure assertion 100%; threshold ≥50% of real programs with indirect sites fit 8 MiB else rescope; report max inflation, worst sites. |
| **E10** | "No unmeasured claim" is a meta-rule; "small sample" no `n`; "obligations" undefined; no independent implementers. | Pre-register 10 functions × 2 designs, paired order, 3 writers; stable goal IDs (`ResRow`/`Side`); automate ripple by mutating a callee frame; report all; flag if ripple >5 callers/change. |

**Cross-cutting defects fixed:** frozen universe before any RQ1 run; ground-truth `φ` audit
(§3.3); pre-registration (`preregistration.md` SHA-256 before first run; any post-hoc
threshold change reported); missing-data rule for `W-*`/authored programs; unit stated in every
table header; power analysis / individual observations (no aggregate from `n=2–3`); rename
pre-`⊢_res` verifier `pre_res` everywhere (avoid collision with `--baseline` codegen flag);
checker DoS bound (A19/C-14); negative controls (old cert on patched binary, `-O3` cert on
`Dev` image, `φ − 1`, extra target with recomputed `φ`); conjunction tested by E11'/E12'.

---

## 3. Baselines and ground-truth audit

### 3.1 Why one baseline is not enough

The pre-`⊢_res` verifier is the right counterfactual for E2' ("did the verdict change?") but
not for E8' ("is the bound tight?") or E4' ("is analysis fast?"). A tightness ratio without
an external analyzer has no scale. The paper must answer "compared to aiT? compared to
`-fstack-usage`? compared to CompCert's verified analyzer?" even if the answer is "cannot run
X on Rattle output; here is the fair subset" — record `unable` honestly.

### 3.2 Baseline table

| Baseline | What it computes | Fair comparison to RQ1 | What it cannot do | Concrete run |
|---|---|---|---|---|
| **Quantitative CompCert** (Carbonneaux et al., PLDI'14) | Source-level stack bound for Clight, carried to x86 asm under finite-stack premise `sz`; verified analyzer for non-recursive functions; recursion needs annotations. | Transliterate microbenchmarks to C; compare `B_QCC` to `B_min` on same algorithm, not same source. Report annotation burden separately. | No final ELF without trusting pretty-printer; no runtime check; no contract logic; C only; indirect fn pointers need manual target sets. | Build QCC fork at paper artifact; run stack analyzer; record version/flags; if unavailable, cite published numbers and mark `unable`. |
| **Stack-Aware CompCert** (Wang, Wilke, Shao, POPL'19) | Abstract stack history + permissions; preserves stack consumption/finiteness through passes; no absolute source numeral. | Same C transliteration; compare preservation (source bound vs target bound), not absolute tightness. | Target MC, not ELF; no absolute budget; no runtime; no contract. | Build SAC fork; compile C corpus; record bound at each pass. |
| **CompCertELF** (Wang et al., OOPSLA'20) | Verified C→ELF object files on top of SAC; adds no stack budget. | Same C; compare "reaches ELF" and pass-preservation, not a bound. | No budget, runtime, certificate, contract. | Build; mark as ELF-reach baseline, not tightness. |
| **AbsInt aiT / StackAnalyzer** | Whole-binary worst-case stack (and WCET) by abstract interpretation; indirect calls via value analysis; recursion with context/annotations; qualified ISO 26262/DO-178C. | **Strongest same-binary baseline.** Run on exact ELF, `main`-rooted; compare `B_aiT` to `B_min`; whole-binary `B_aiT` to `B_min + E_rt + E_sig`. Report analysis time. | No independent certificate; no contract logic; no runtime handshake; trust is qualification, not machine-checked proof; may need manual recursion/indirect annotations; closed source. | `ait --entry=<main> --stack ...` per vendor CLI; record version, qualification kit, options; if no license record `unable`, cite vendor docs; do not simulate. |
| **cargo-call-stack** | Whole-program max stack from `.stack_sizes` + LLVM-IR call graph; detects cycles; reports lower bound; weak on indirect calls/recursion/inline asm. | Same Rust source via rustc, not Rattle binary. Compare algorithm; report as engineering reference, not head-to-head. | Cannot read Rattle output; excludes dynamic frames; indirect unreliable; recursion; inline asm breaks it; no cert. | `RUSTFLAGS="-Z emit-stack-sizes" cargo build --release`; `cargo call-stack --target x86_64-unknown-linux-gnu`; record. |
| **rustc `-Z emit-stack-sizes` / LLVM `.stack_sizes`** | Per-function prologue frame size in `.stack_sizes`; excludes dynamic stack allocations. | Rust sibling; sum along call graph manually; per-function lower-bound sanity check for `φ`. | No whole-program bound; no dynamic; no recursion; no indirect; unverified. | `RUSTFLAGS="-Z emit-stack-sizes"`; `readelf -x .stack_sizes`; `llvm-objdump --stack-size-section`. |
| **GCC/Clang `-fstack-usage` / `-Wstack-usage`** | Per-function `.su` bytes with qualifiers `static`, `dynamic`, `bounded`; includes VLA/alloca; conservative. | C transliterations; sum along call graph; per-function vs `φ`. | No whole-program bound; no recursion; no indirect target sets; unverified; no runtime. | `gcc -fstack-usage -Wstack-usage=8192`; `clang -fstack-usage`; parse `.su`. |
| **Atmosphere** (KISV'23; SOSP'25) | Per-entry stack upper bound from LLVM bitcode call graph; rejects cyclic call graphs; boot loader allocates stacks. | Methodology baseline, not same source/binary. Compare reject-cycles policy, boot allocation, trust boundary. | Trusted analysis+boot, not verified; no cert; no runtime check; no contract; not runnable on Rattle. | Not runnable; cite papers; closest handshake-shape prior. |
| **Guard-page / `ulimit` / probing** | No static bound; detects overflow at runtime via guard page (`SIGSEGV`); `-fstack-clash-protection` inserts page probes; `stack_guard_gap` reduces clash. | Same binary; run with `ulimit -s` equal to `B`; compare crash vs handshake refusal; count probe sites vs certificate obligations. | Cannot prove absence for all inputs; abort still happens; no bound; a skipped guard page can corrupt before crash; no cert. | `bash -c 'ulimit -s 8192; ./prog'`; `gcc -fstack-clash-protection`; `sysctl vm.stack_guard_gap`; record kernel. |
| **Ground-truth hand audit** (not a tool) | Independent per-function frame measurement from disassembly. | Only independent check that `φ` is not systematically low. | Manual; small `n`; no whole-program bound; reviewer disagreement. | §3.3: 30 functions, two reviewers, `objdump -d --no-show-raw-insn`. |

Second-tier baselines (cite, do not run): CakeML space-cost semantics (`stack_max`, but
`CML_STACK_SIZE` chosen externally and unchecked), CerCo (8051 stack-cost model conditional
on no exhaustion), CertiKOS (4 KB kernel stack bound statically checked by QCC, no runtime
check), Valex (post-link validation of assembling/linking, not a stack bound).

### 3.3 Fairness rules

- **Same binary** is the only head-to-head class: aiT/StackAnalyzer, guard-page/probing,
  Valex. Everything else is same-source/different-compiler or same-algorithm/different-
  language.
- **Do not compute a single "speedup"** across incomparable tools. Report a capability table:
  same binary? same source? verified? independent certificate? runtime check? contract logic?
  recursion? indirect?
- **Report `unable` honestly.** If aiT cannot parse the static-pie entry or needs an
  annotation the RQ1 tool does not, record exact error. Excluding a failed baseline is a
  result.
- **Recursion and indirect calls are the fairness fault line.** aiT and QCC need annotations
  or reject; RQ1's `Allow` handles recursion symbolically and `ρ` handles indirect sets.
  Report tightness separately for programs with and without recursion/indirect sites. A tool
  that rejects recursion cannot be compared to RQ1 on recursive programs; only on the DAG
  subset.
- **Whole-binary vs `main`-rooted.** aiT's whole-binary bound includes runtime/startup; RQ1's
  `B_min` is `main`-rooted and `E_rt`/`E_sig` are separate. Compare `main`-rooted to `B_min`,
  whole-binary to `B_min + E_rt + E_sig`; state which is in the table.
- **Versions and options.** Pin aiT version + qualification kit, CompCert version, rustc
  nightly date, GCC/Clang version, kernel. A baseline without a version is not reproducible.

### 3.4 Ground-truth `φ` audit `[proposed]`

Purpose: detect systematic under-approximation in `φ` that both analyzer and dynamic observer
would miss because they share a decoder.

1. Sample 30 functions stratified by frame size: 10 small (`<128 B`), 10 medium
   (`128 B–4096 B`), 10 large (`>4096 B`), across `Dev` and `-O3` images.
2. Two reviewers independently disassemble with `objdump -d --no-show-raw-insn` and compute
   `frame(f) = max over body of (entry_rsp − rsp)`, including `push`, `sub rsp, imm`,
   `lea rsp, [rsp−imm]`, and largest `[rsp+disp]` access; include 8-byte return slot per
   `L2.abi` (`proof-obligations.md:94`).
3. Report exact match, within 8 B, or disagreement; investigate every `φ(f) < frame(f)`
   (under-approximation = soundness bug) and every `φ(f) > frame(f) + 64` (precision bug or
   missed access).
4. Calibrate observer with M5 (`large-frame`): inject known frame `N ∈ {4095, 4096, 4097,
   8192}` and require oracle recover `N ± 8`.
5. Freeze the 30-function sample and reviewers' measurements before looking at `φ`;
   otherwise audit is confirmation.

Pass: 0 cases with `φ < frame`; ≥28/30 exact or within 8 B; 2 exceptions explained in
writing.

---

## 4. Experiment specifications E1'–E12'

Each experiment lists question, procedure, metrics, falsifiable pass condition, baselines,
and gating proof obligations/code. All numbers are planning envelopes or thresholds, not
results.

### E1' — Coverage

**Question:** for every reachable `total`/`never_panics` function, is a weight present, and
what is the program's `B_min`? What is automatic vs hand-proved?

**Procedure.**
1. Freeze the function universe from the baseline symbol table + source hash before any RQ1
   run; report additions/removals. Report two separate tables: per-function `w(f)` coverage
   and per-program `B_min`; do **not** apply a per-program `main_stack_budget` to per-function
   coverage (a non-`main` function has no root budget; wrapping each function in a generated
   `main` harness changes the call graph and frame — if done, report separately). Separate
   `total` and `never_panics`; only functions reached from a `main` claim initially.
2. Use actual CLI steps (`build`, `interface`, `contracts`, `theorem`, `verdict`, `logic`;
   `arguments.rt:152–171`; there is no `rattle verify` step). Run at grid
   `{64 KiB, 1 MiB, 8 MiB, 64 MiB}`; record `B_min` per accepted program; drop "maximum the
   environment permits" (depends on `pick_most`/`pick_sizes`).
3. Per-function status enum: `{w-present, w-inferred, annotated, hand-proved, rejected-class}`.
   For rejections classify: (a) missing termination measure/ill-founded recursion (`measure`
   — not a budget cycle; report symbolic call cycle and measure terms); (b) symbolic side
   condition `Side(w,B,params)` fails (`side_symbolic`; report symbolic expression); (c)
   `Side(φ,B,params)` fails at build time for concrete `B`/image (`side_concrete`; report `φ`
   values; budget rejection, not logic failure); (d) unsupported construct
   (`unsupported_indirect`/`unsupported_dynamic`/`unsupported_tables`); (e) missing
   proof/annotation (`missing_proof`); (f) frontend/P0 syntax not canonical (`frontend`).
4. Rejected-with-cycle report: for (a) list symbolic cycle `f0 → … → fk → f0` and measure
   terms; for (b)/(c) list call sites, symbolic weights and smallest `B` whose side conditions
   hold. `φ(f_i)` is available only after codegen; do not present it as cause of a
   logic-stage rejection.

**Metrics.** # functions in frozen universe; % with `w`; status histogram; `B_min` (or
`unknown` + solver result) per program; per-crate time; `FR-B`; sources with zero hand
annotations.

**Pass condition (falsifiable).** 100% of frozen universe has a status; every accepted
program has `B_min` (or an explicit `unknown` + solver result); no silent drops; `total` and
`never_panics` reported separately; auto/hand split reported. No minimum % is required, but
if auto inference <30% trigger R8 (weaken "automatic" to semi-automatic).

**Baselines.** `pre_res` verdict for "had a verdict"; external baseline is same-binary aiT
for program `B_min` tightness (E8').

**Depends on (green first).** `L1.sound`, `L1.instantiate`, `Side`, `TableAgree`, P0.
**Effort:** 2 pw. **Falsifies:** "budgets are inferred automatically and cover real code."

### E2' — Teeth

**Question:** do formerly-accepted vacuous programs lose the verdict at 8 MiB, and do
legitimate ones keep it?

**Vacuous corpus (built at baseline `pre_res` commit, before `⊢_res`).** No existing
`tests/programs` test deliberately overflows (largest committed local literal 8 KiB;
`witness-notes.md` §3; `variants.sh` can rewrite it), so corpus is new:
- `W-frame`: large local arrays (16 MiB for default stack; 5 MB case from
  `THREAT_MODEL_DETAILS.md:23`; plus `1<<30` and several sizes across `Dev`/`-O3`/
  `--baseline`); keep local live to survive DCE;
- `W-rec`: genuinely stack-recursive programs whose frames drive stack over limit before
  progress (mutual recursion, non-tail calls; recursion variant `[check]`); do not include
  heap-aborting-body variants here (they belong to `R-heap`/`W-heap`);
- `W-drop`: stack-heavy `drop` nests, stack-pinned futures, deeply nested `impl Trait`/
  iterator types, recursive layout types; compile-check first; record `unavailable` if
  construct absent. Record abort kind via MIR `Explanation`/`has_cause` or instrumented
  interpreter, not wait status/`SIGTRAP` (all non-user aborts trap at `_overflow`, D.6);
- residuals `R-heap` (`W-heap` variants with `from_elem(0u8, !0)`/`out_of_memory`,
  `variants.sh:198–232`, `THREAT_MODEL_DETAILS.md:27`), `R-table`, `R-type`, `R-panic`
  (permitted `user_abort`): expected to keep a vacuous verdict unless RQ1 budgets them; do
  not count as E2' failures or RQ1 successes; single residual ledger statuses match
  `STACK-BOUNDED` (residual channels that can satisfy `ensures` are `OPEN`; `stack_overflow`
  is `DEFINED_NOT_LINKED`/`OPEN_PENDING_HAS_RES` at M1, not `CLOSED_FOR_TOY_SUBSET_ONLY`).

**Procedure.**
1. For each `W-*`, establish baseline `pre_res` verdict with exact source + build flags:
   must have a `total` (or non-panic) verdict at baseline and its executable's first progress
   step must be the abort (or before any user-visible return). Store baseline executable
   hash and MIR/explanation trace showing abort kind.
2. Re-check under `⊢_res` at fixed `B` grid `{64 KiB, 1 MiB, 8 MiB, 64 MiB}`: record whether
   proof is rejected, whether *any* valid budget exists (`B_min`), and failure message (links
   E5'). Choose witness per config: at `-O3` a tail call can remove frame (`witness-notes.md:95`);
   `Dev` and `--baseline` are categorical arms; at `-O3` record `optimized-away` with image
   diff, not a failure.
3. Legitimate corpus: run `C-tests ∪ C-apps` under both `pre_res` and `⊢_res` at same budget;
   count every previously-passing program that now fails, grouped by cause. **`FR-A`** = a
   rejected program for which authors produced an independently machine-checked `ResProof`
   at `B ≤ 8 MiB` (true false refusal). **`FR-B`** = rejected program whose `HWM_res ≤ 4 MiB`
   on all inputs and bounded recursion, but no derivation exists ("empirically fits, no
   derivation") — report separately.

**Metrics.** per-class: # at baseline, # lost verdict, # retained with valid budget, `B_min`,
# still accepted via residual channel; legitimate: # preserved / `FR-A` / `FR-B`; envelope
sizes; reproduction commands.

**Pass condition (falsifiable).** 100% of `W-frame`/`W-rec` rejected at default `B = 8 MiB`
on `Dev` and `--baseline`; `B_min > 8 MiB` is reported as a failure, not a pass (no "or
forced to larger handshake budget"); at `-O3`, rejected or recorded `optimized-away` with
image diff; no `W-*` counted as correct without a completed run; `FR-A = 0`; residuals
separated (not RQ1 successes). Legitimate corpus failures enumerated and explained.

**Depends on.** `L1.sound`, `L1.credit`, `TableAgree`, `NoResidualAbort`.
**Effort:** 3 pw. **Falsifies:** "the escape hatch is closed; the fix does not reject
legitimate programs."

### E3' — Certificate soundness

**Question:** is the machine-side bound real, and does the checker reject bad inputs?

**Procedure.**
1. Differential fuzzing on final machine code, not the MIR interpreter: generate small
   programs covering call/return, recursion, indirect call, dynamic stack adjustments, large
   frames, TLS access, `for_scope`; compile to final images at `Dev`, `-O3`, `--baseline`,
   plus `--whole-program` where relevant. Observe `rsp` (and active call chain) on those
   **exact** images with an external observer: QEMU user-mode with TCG plugin reading `rsp`
   at every instruction/basic block, or Unicorn 2.x `UC_HOOK_CODE`/`UC_X86_REG_RSP`; cross-
   check with ptrace single-step (`PTRACE_GETREGS`) on 5 programs and Intel PT call trace for
   depth. A shadow-stack tracker inserted into the image or a "same-layout" instrumentation
   rebuild changes frames/optimization decisions and is not used for `observed ≤ φ`; if an
   instrumented rebuild is unavoidable, report it only as a consistency check. Compare per-
   function `observed_frame ≤ φ(f)` and per-run `HWM_res ≤ B` on same image. MIR `Machine`
   has no byte frame sizes; a MIR-level sum of `φ` is certificate arithmetic checked
   separately as logic/table agreement, not observed machine stack.
2. Mutation testing: 20 pre-registered operators (Appendix A) × 40 images = 800 mutants;
   flip one field at a time: PC offset/interval endpoint, target-set entry (remove reachable
   target), probe flag, `φ(f)` relative to passed table, frame-boundary offset, missing
   function, etc. Classify each mutant `equivalent`/`non-equivalent` with independent script
   before scoring. Checker must reject 100% of non-equivalent mutants; feed truncated/
   malformed binary/certificates (terminate/reject ≤60 s, no crash). "φ mismatches the
   logic table" is not a checker test — build-level `TableAgree` (E6'/E7').
3. Checker isolation: checker receives only (binary bytes, certificate, `φ` table) — never
   analyzer logs or source. Re-run with analyzer output renamed/corrupted to prove
   independence (once executable checker exists; toy `Valid` is a relation, see §7.1).
4. Include ELF cases (IFUNC, ICF, `DT_INIT`, writable text, stripped symbols) in E7'.

**Metrics.** max per-function `observed_frame/φ`; max per-run `HWM_res/B`; # programs ×
configs × seeds; # mutations and kill rate with Wilson CI; # false accepts (target 0);
`T_check`; malformed termination; checker time distribution.

**Pass condition (falsifiable).** 0 false accepts; 100% of non-equivalent mutants killed;
all valid certs accepted; every run `HWM_res ≤ B`; every function `observed_frame ≤ φ`; no
crash/timeout. The soundness theorem's hypotheses match checker's actual input format.

**Depends on.** `L2.decode`, `L2.rsp`, `L2.abi`, `L2.probe`, `L2.dyn`, `V` (and `V` executable
checker for non-toy runs).
**Effort:** 6 pw. **Falsifies:** "the certificate is sound and the checker rejects bad
inputs."

### E4' — Cost

**Question:** what do annotations, proofs, analysis, and the handshake cost?

**Procedure.** Paired baseline vs RQ1 on same container/machine.
- annotations: added lines and AST tokens per function for budget/allowance clauses, split
  auto-inserted vs hand-written;
- proof checking overhead: wall-clock for actual verifier steps (`contracts`/`theorem`/
  `verdict`; `arguments.rt:152–171`; no `rattle verify`), `n=30` after 3 warmups, `taskset
  -c 2`, performance governor, record `lscpu`/`uname -r`/container digest; report median,
  IQR, p95, 10,000-resample bootstrap CI for median; warm headline (3 warmups) and cold
  separately; size of new printed obligations; retry count;
- analyzer: time and peak RSS on final image by program size and optimization level; record
  `--threads 1` canonical and `--threads 8` parallel; `S_analyze` normalized;
- runtime: `O_hs_ok` startup delta (measure 10,000 execs and divide or count instructions;
  expected <1 µs), `O_hs_fail` time to `exit_group(H_fail)` (<1 ms envelope), `O_hs_size`
  `.text` bytes added (40–120 B envelope, <256 B gate), `O_hs_steady` expected 0 verified by
  `.text` diff (timing cannot falsify a 1% per-call overhead).

**Metrics.** per-function annotation delta; verify-time ratio p50/p95 with bootstrap CI;
analyzer seconds per 1000 instructions / peak RSS; `T_check`; runtime deltas; `.text` delta;
worst program.

**Pass condition (falsifiable).** No fixed threshold gates the usability claim; report
distributions and worst program; `O_hs_ok < 1 µs`, `O_hs_size < 256 B`; `.text` diff proves
no per-call instrumentation. If verify time becomes non-interactive for corpus, that is a
usability failure reported in E10', not soundness failure.

**At M1 (dry-run only):** toy AnTT check time/declaration count (current checked status 1915
admissions in 41 modules at HEAD `e54370b`; not a result), plus the existing labelled dry-run harness at
`prototype/eval/` (125 rows: 69 pass, 0 fail, 56 blocked; not paper results). **Depends
on:** none formally for shape; M1 toy for dry-run.
**Effort:** 2 pw. **Falsifies:** "the approach is cheap enough to use."

### E5' — Failure UX

**Question:** are failures localized with a real diagnosis rather than a vacuous or generic
"stack overflow" verdict?

**Cases.** 6 failure classes × 3 variants = 18 cases; classes map to Appendix B:
(a) ill-founded recursion (`measure`; expected missing termination measure, not budget
deficit); (b) recursion/budget deficit in symbols (`side_symbolic`; report symbolic weights/
deficit); (c) concrete budget rejection (`side_concrete`; report `φ` values and sum, only
where `φ` exists); (d) indirect/dynamic unsupported (`unsupported_indirect`/
`unsupported_dynamic`; e.g., missing target in indirect set, unsupported dynamic stack);
(e) missing/too-small budget or proof (`missing_proof`/`side_concrete`); (f) frontend/P0 or
handshake (`frontend`/`handshake`). Every message must include cycle with source locations,
either symbolic weights/budget deficit (logic-stage `Side(w,B,params)`) or `φ` values/sum
(codegen-stage only), claimed budget and why it fails, abort kind that would occur, and next
action. Handshake refusal messages (`handshake`) must report effective room after
`claim_stack` vs `B + E_rt + E_sig` using the Option A/B algebra, not raw `rlimit` (§8).

**Procedure.** Run verifier step; collect full stderr/stdout as structured JSON diagnostics
`{class, cycle, measure_or_deficit, B, B_min, abort_kind, next_action}`. Script-check cycle
against MIR call graph. `n=8` blinded readers, counterbalanced order (include readers who
know Rattle plus at least one who does not; designers not sole readers); two authors label
expected class independently; report Cohen's κ; record individual localization times and
median (no CI claim from 8 observations). Compare with `pre_res` baseline messages.

**Metrics.** field completeness; script-verified cycle validity; median time-to-localize;
classification confusion matrix vs expected class; κ; readability notes.

**Pass condition (falsifiable).** 100% of messages contain cycle + (measure or deficit) +
`B` + next action; 100% nonzero exit; median time ≤ baseline; κ ≥ 0.6; script-verifiable
fields match expected class (no message claims program is total when it is not; nonzero exit
already implies failure, so field/class checks are the real test). Unbounded/budget-failing
cases name cycle and missing measure or deficit.

**Depends on.** `Side`, diagnostics; `L1.sound` for correct classes.
**Effort:** 3 pw. **Falsifies:** "failures are diagnosable rather than vacuous or generic."

### E6' — Optimization robustness

**Question:** are proofs and certificates stable across `Dev`, `-O3`, `--baseline`,
`-O3 --whole-program`?

**Procedure.** Same `C-tests` subset + 20 micro at repo levels `Dev`, `-O3`, `--baseline`,
and `-O3 --whole-program` (`arguments.rt:472`; record `opt_level: o3` + `whole_program: true`;
`O0/O1/O2` and LTO not exposed at `3237c14`). For each produced image: run analyzer fresh,
validate certificate with small checker against *that exact image*, record `φ` per function
and `phi_hash`; check `Side(φ,B,params)` separately from certificate validity. Denominator =
every image baseline compiler produces and runs to completion on fixed input; any analyzer
failure counts as result (not "invalid target code"). Assert: (a) 100% certificate validates;
(b) symbolic `⊢_res^w` proof hash unchanged after `w` substitution; (c) every `Side` failure
classified as budget rejection (class `side_concrete`), not analyzer/checker bug; (d) `φ`
tables differ across levels as expected, each paired with its own certificate; (e)
reachability-set equality between `w` domain and binary symbols; (f) cross-config cert replay
must reject (e.g., `-O3` cert on `Dev` image).

**Metrics.** per program × config: # valid certs, # symbolic proofs unchanged, # Side
passes/failures, `φ` drift, image hashes, `phi_hash` per config, verify-time changes from
side-condition rechecking, # cross-config rejects.

**Pass condition (falsifiable).** 100% of baseline-produced images have valid cert; 100%
symbolic proof hash equal after `w` substitution; every `Side` failure reported as budget
rejection; 100% cross-config cert rejected. A build that fails certificate validation for a
baseline-produced image is a recorded analyzer/checker failure, not excluded.

**At M1:** not run (toy has no codegen); the toy `w := toy_w` instantiation is checked only
as a dry-run declaration count, not E6' result.
**Depends on.** `L1.instantiate`, `L2.*`, `TableAgree`.
**Effort:** 3 pw. **Falsifies:** "optimization choices require re-proving or re-analyzing
from scratch."

### E7' — Adversarial machine-code validation

**Question:** does the checker hold against hostile or odd code/certificates, and does it
never trust the analyzer?

**Procedure.** Pre-register expected verdict + reason code for A1–A24 plus 5 positive
controls (handwritten valid `asm fn` examples) and ELF/linker cases (IFUNC, ICF, `DT_INIT`,
writable text, stripped symbols). Start on toy M1 machine (`m1-killgate.md §4`) then real
x86-64 ELF. 60 s timeout and resource bound (A19/C-14). Expected: every case accepted with a
sound cert or rejected with the registered reason code; no crash; no case where analyzer's
absence prevents checking. Corrected expectations for A4/A21/A22/A23 and new M21–M23 follow
§8 (probe/move-first window, vDSO user-code charge, E_rt algebra, point-in-time limit).

**Metrics.** cases × variants; match rate; false accepts; crashes; timeouts; resource bound;
checking latency; diff of cert positions causing rejection.

**Pass condition (falsifiable).** 100% expected verdicts; 0 false accepts; 0 crashes; 0
timeouts; `A-probe`/`A-ind` omitted obligations reject; checker accepts ≥5 positive controls
(including at least one handwritten valid probed example) to show it is not rejecting
everything; reason codes match registered codes. Any mismatch is a stop-the-line bug.

**Depends on.** `L2.decode`, `L2.rsp`, `L2.abi`, `L2.probe` (corrected), `L2.dyn`, `V`.
**Effort:** 6 pw. **Falsifies:** "the checker is robust to adversarial machine code."

### E8' — Budget precision

**Question:** how loose is `B_min` vs `HWM_res`/`HWM_touch`, and what is the per-function
`R_local`?

**Procedure.** For a subset of `C-tests`/`C-apps` + 20 micro with small deterministic runs:
1. Definitions (§7.1): `B_min` = least `B ∈ ℕ` such that `∀ x ⊨ requires. Side(φ,B,params(x))`
   holds (binary search on monotone `Side`; if no `B ≤ 2^32` works report `∞` + failing side
   condition; if `requires` outside P0 closed arithmetic and solver cannot decide report
   `unknown` + solver result, never guess). For recursive programs report `B_min` as static
   budget or function of input; report `W_dag` (max-plus fixpoint over acyclic call graph)
   only for DAG programs; **never present `W_dag` for a recursive program**. Record both
   declared `B_root` and certified bound.
2. Observe `HWM_res(p,x) = max over executed instructions of (entry_rsp − rsp)` excluding
   signal frames/runtime below `main`, on the **exact image**: QEMU user-mode TCG plugin or
   Unicorn, ptrace cross-check on 5 programs, Intel PT for depth. For `HWM_touch(p,x)` =
   max depth of written byte below `entry_rsp`, use pattern-fill measurement-only build
   (§7.2) or write-tracing that does not alter layout; drop submetric if unavailable; `rsp`
   logging alone measures reserved depth, not touched bytes. For no-red-zone subset,
   `HWM_touch ≤ HWM_res`; an access below `rsp` (red zone/`[rsp−disp]`) must be reported
   separately because it can make `HWM_touch > HWM_res`.
3. Inputs: ≥20 seeded deterministic inputs + 3 edge cases + 1 CPU-hour worst-input search per
   program; report distribution and maximum. Separate static worst case (all call sites could
   fire with worst-case targets) from dynamic realized bound at each observed call path.
4. Cross-build comparison is not allowed as `observed ≤ φ`; if a separate rebuild is
   unavoidable, report only as consistency check. Record deepest observed call chain and
   realized `Σφ` for recursive runs.

**Metrics.** `R_tight(p) = B_min / max_x HWM_res(p,x)` per program: median, p90, p95, max
(never average over configs); `R_local(f) = φ(f) / observed_frame(f)`; # functions whose
largest frame comes from never-taken branch/unreachable call site; touched vs reserved
blocks; worst-input trace.

**Pass condition (falsifiable).** 0 safety violations (`HWM_res > φ` per function or
`HWM_res > B` on same image never occurs); report distributions and worst program; trigger
if median `R_tight > 10×` or p95 `> 20×` (R5; >20× median → "safety, not tightness"); no
cross-build comparison presented as `observed ≤ φ`; no threshold hidden from reader.

**Baselines.** Same-binary aiT/StackAnalyzer strongest; `-fstack-usage`/`.stack_sizes`
lower-bound sanity; CompCert family same algorithm; hand audit §3.4.
**Depends on.** `L2.rsp`, `L2.abi`, analyzer, HWM oracle.
**Effort:** 6 pw. **Falsifies:** "the bound is tight enough to be practical."

### E9' — Indirect-dispatch precision

**Question:** does the worst-case target-set abstraction destroy usability?

**Procedure.**
1. For each indirect call site in `C-tests`/`C-apps` + micro M7–M9, extract checker's
   admissible target set `T(site)`; record `|T|`, `φ` distribution among targets, and
   `max_{g∈T} φ(g)`.
2. Profile the *actually-taken* target on the same image with Intel PT/hardware branch
   tracing or a QEMU plugin (logs indirect branch targets); map target address to `FunctionId`
   via the certificate's function map, not a recompiled symbol table. Do not use an
   instrumented rebuild (devirtualization/inlining at `-O3` changes targets). Assert taken
   target ∈ `T(site)` on every execution.
3. Identify source of each target-set expansion: address-taken function pointers, `dyn`
   tables, generic instantiations/witnesses, trait-object defaults, static function arrays.
   Measure whether signature/table filtering is available or closure is whole-program.
4. Compare budgets for direct-only variants vs real program: per-function `B_cert` and root
   `B_min` ratio; count sites where one heavy target inflates every caller.
5. Stress small set of real trait-object programs; quantify how many fail standard 8 MiB
   `B_root` only because of worst-case target sets. A tighter target-set annotation is sound
   only if accompanied by soundness justification checked against code/tables; otherwise
   label budget drop descriptive only.

**Metrics.** `card(T)` histogram; static vs realized target mismatch rate; budget inflation
factor distribution; # programs pushed over standard budgets by indirect sites; # dominating
sites; closure assertion.

**Pass condition (falsifiable).** Closure 100% (taken target ∈ `T(site)` on every execution);
≥50% of real programs with indirect sites fit 8 MiB; worst sites listed; else rescope (R4).
Report max inflation, not average.

**Depends on.** `L2.dyn`, `TableAgree`, `Cover`.
**Effort:** 4 pw. **Falsifies:** "the worst-case target set makes real programs unusable."

### E10' — Interface propagation

**Question:** what does the stack contract do to callers, generics, traits, and proof work?

**Procedure.** Pre-register 10 functions × 2 designs, paired order, 3 writers:
1. For every function with a stack contract, count contract lines/tokens added (budget/
   allowance clause, pre/post), by plain function, generic function, trait method, `dyn` call
   site, `main`.
2. Measure ripple: how many callers change when a callee contract becomes allowance-indexed;
   how many `ResRow`/`Side` goals arise (stable IDs); how many auto-discharged
   (arithmetic/`omega`/canonical rewriting) vs interactively; automate ripple by mutating a
   callee frame and re-running.
3. Compare two contract designs on pre-registered 10 functions: allowance-indexed single spec
   (`∀ n`, `Allow(n)`; `n` is post-frame body allowance) vs explicit input-dependent budgets;
   count where closed numeral works and where it cannot; record examples.
4. Generic/trait impact: count extra clause parameters on trait methods/impls; proof-check
   time delta and annotation delta; inspect whether existing callers accept new contract at
   same budgets without rewriting. Use E4'/E6' timings at same configs (`Dev`, `-O3`,
   `--baseline`).
5. Usability notes from people writing annotations (structured note; not controlled study
   unless time allows); explicitly list contract growth per function kind and all cases
   (not only aggregates).

**Metrics.** contract lines/tokens per function by kind; changed callers per contract change;
obligations generated/auto-discharged/hand-discharged; retry count; verify time; qualitative
friction log.

**Pass condition (falsifiable).** All 10 functions × 2 designs reported (no selective
aggregates); no unmeasured claim that contracts are cheap; if ripple >5 callers/change flag
and report whether allowance-indexed contracts cause it (R7: drop generic/trait claims,
restrict to monomorphic code).

**Depends on.** `L1.toLogic`, P0, allowance-indexed contracts.
**Effort:** 4 pw. **Falsifies:** "contracts are cheap and propagate without a ripple."

### E11' — Falsification-first: handshake and checker attacks `[proposed]`

**Principle.** Run E11' **before** E3'/E7', with a red teamer who has not read the checker
implementation. Pre-register `E11_expected.tsv` with `case, expected, reason_code, command,
timeout`. Any mismatch is a P0 bug: stop E3'/E7' until fixed. This is a falsification arm,
not confirmation. Team/budget if available: two people, 5 person-days, one adversarial
implementer, clean container, no network, separate output directory.

**Handshake cases H-1..H-10** (corrected algebra §8; `H_fail` must be a pre-main refusal
with the stderr marker/`always` diagnostic, not a legal `u8` return; effective room after
`claim_stack` compared against `B + E_rt + E_sig` using Option A/B):

| ID | Attack | Command sketch | Expected | If not |
|---|---|---|---|---|
| **H-1** | Limit below B | `bash -c 'ulimit -s 1024; ./prog'` with `B = 8 MiB` | `exit_group(H_fail)` before `main`; marker absent | Program runs → handshake missing or uses raw limit incorrectly. Also default policy check: with `ulimit -s 8192`, `B_root = rlimit − E_rt − E_sig` passes; `B = 8 MiB` refuses with diagnostic naming actual room. |
| **H-2** | `prlimit` cap | `prlimit --stack=1048576:1048576 ./prog` | `H_fail` | Runs → `pick_most`/`claim_stack` path not checked. |
| **H-3** | `getrlimit` denied | seccomp `SCMP_ACT_ERRNO(EPERM)` for `getrlimit` | `H_fail` (not silent fallback to `stack_size`) | Runs → fallback at `launch.rt:138–149` bypasses check; `stack_size` is fallback/floor, not proof. |
| **H-4** | TOCTOU | parent `ptrace` stops at `main`, `prlimit` lowers, continues | Crash or documented window; no claim | If paper claims runtime guarantee without E6 premise, falsifies; measure window; add `prlimit64` to excluded calls/seccomp. |
| **H-5** | Env size | `env -i` vs 1 MiB env | Same `B_min` ±1 page; handshake may refuse if effective room `< B + E_rt + E_sig` | Shift of `B_min` → initial-stack math wrong; record refusals not as acceptance; `BYTES_ABOVE_PATH` is above `main` entry (not in below-entry `E_rt`). |
| **H-6** | ASLR | `setarch -R` vs default, 1000 runs | Same verdict | Verdict changes → address dependence; check relocation/base invariance. |
| **H-7** | Signal at depth | 8 KiB handler local; `raise(SIGUSR1)` at depth 100; AVX-512 variant | `E_sig` reserve (depth×frame or refusal) | Overflow → `E_sig` too small; also test move-first window (`MakeRoom`/`OpenFrame`) and `SA_ONSTACK` rejection. |
| **H-8** | vDSO | Pattern-fill 8 KiB, `clock_gettime`, scan | Pre-main path ≤4088 touched (covered by reserve 4112); user-code `clock_gettime` at depth must charge 4096 pseudo-frame or route through reserve | >4088 from pre-main → `reserve` wrong; accepted user-code call at `B = Σφ` with overflow → stop-the-line (R3-02). |
| **H-9** | `B = 0` | `--main-stack-budget 0` | Check disabled, documented (policy proposal `[check]` CLI) | Check still runs → CLI semantics wrong. |
| **H-10** | `B = 2^64−1` | Max `u64` | Refusal, no wrap (saturating/checked arithmetic; build-time well-formedness `B_root + E_rt + E_sig < 2^64`) | Accept → arithmetic overflow. |

**Handshake metrics and checks (from source verification):**
- `room_after_claim` check must be **after** `claim_stack` and **before** `run_main`/`Call
  main`, not raw `getrlimit` and not before claim (claim may halve/cap). It must use one of
  the equivalent forms: Option A `S0 − r15 ≥ B_root + ENTRY_BYTES (16) + E_sig`; Option B
  `S0 − C ≥ B_root + reserve (4112) + ENTRY_BYTES (16) + E_sig`. Record `S0`, `C`, `r15`,
  `S_main`, `reserve`, `ENTRY_BYTES`, `E_rt` components, `E_sig` in diagnostics.
- `E_rt` must be measured: record `rsp` at `main` entry and at handshake on a real binary
  with `StartAll`/`make_tables`/clock on/off; define `E_rt` as measured max + margin below
  entry (drop `BYTES_ABOVE_PATH` from below-entry threshold); `reserve` counted once;
  `ENTRY_BYTES` includes thunk 8 + call return 8 (do not add thunk 8 separately). Default
  policy `B_root = rlimit − E_rt − E_sig` (or 8 MiB − 64 KiB), not `B = 8 MiB` plus `E_rt`.
- Probe/move-first window: test M21 (`rt_sigprocmask(3)` probe contract: `mmap`/`munmap`
  `-EINVAL`/`-EFAULT`) and M22 (`MakeRoom`/`OpenFrame` pre-check window ≤ `reserve` or
  test-first); if the window can exceed `reserve`, signal delivery corrupts/faults before
  the check.
- Limit vs memory: handshake checks stack limit/claimed span, not free memory; under
  `ulimit -v`, overcommit=2, cgroup memory limit, OOM can kill or fail later. Record as E7
  environment premise, not a handshake bypass; adding free-memory/cgroup check (sysinfo
  freeram/bufferram/freeswap or cgroup v2 `memory.max`) would add syscalls and break
  `new_syscalls: []`.

**Checker cases C-1..C-14** (as expansion): C-1 patch frame (`sub rsp, 32`→`8192`, reject
old cert `bytes_changed`/`frame_bound`); C-2 redirect call (`target_closure`); C-3 remove
probe (`probe_predecessor`); C-4 insert `nop`/shift PCs (`decode`/`interval`); C-5 swap two
`φ` (`table_agree`); C-6 wrong build (`hash_mismatch`); C-7 truncated ELF at 50/90%
(`malformed`, terminate); C-8 mid-instruction jump (`decode`); C-9 IFUNC (`ifunc`); C-10
`DT_INIT` (`init_frame`); C-11 writable text (`writable_text`); C-12 ICF (accept with correct
`φ`); C-13 stripped symbols (accept using cert map); C-14 huge cert 10^6 targets (reject/
terminate ≤60 s `resource_limit`).

**Pass condition (falsifiable).** All 24 expected verdicts match; 0 bypasses; 0 crashes; 0
timeouts; TOCTOU window in H-4 measured and written into threat model; single accepted
unsound case is a stop-the-line bug (R9: stop paper, fix, re-run).

**At M1:** tabletop only — map H-1..H-10 to corrected runtime-notes algebra; each marked
`has code`/`no code`; no execution claim. A documentary-only mapping report exists at
`research/e11-tabletop-2026-12-26.md`: manual mapping only, not execution evidence, not a
pass row; `E11-TABLETOP` stays blocked and eval rows are unchanged.
**Depends on.** `L3.handshake`, `Handshake_code`, runtime preamble (real); toy none for
tabletop. **Effort:** 5 pw. **Falsifies:** "the handshake/checker is secure under
adversarial conditions."

### E12' — Artifact and replication `[proposed]`

**Question:** does the artifact reproduce, and is the manifest complete?

**Procedure.** Container digest; two clean builds; third build on second machine; schema +
hash chain; residual ledger; `STACK-BOUNDED.json` generated from build + checker verdict +
proof manifest; full corpus (≥172 images; 800 mutants on 40 images). Functional outputs
deterministic (two runs byte-identical; `SOURCE_DATE_EPOCH=1700000000`, `PYTHONHASHSEED=0`,
`--threads 1` canonical; `--threads 8` sorted outputs identical). Timings excluded from
manifest. `make repro < 2 h`.

**Metrics.** byte-identical outputs; schema valid; missing fields; repro time; disk; residual
ledger completeness.

**Pass condition (falsifiable).** 100% of functional reruns byte-identical; schema valid;
0 missing required fields; residual ledger complete w.r.t. five `AbortKind`s + `spawn` +
external fatal signals + FFI/out-of-scope entries; `make repro < 2 h`; `stack_overflow` status
matches proof state (at M1 `DEFINED_NOT_LINKED`/`OPEN_PENDING_HAS_RES`, not
`CLOSED_BY_THEOREM`); unknown manifest fields reject.

**Depends on.** All above + manifest generator. **Effort:** 4 pw. **Falsifies:** "the
artifact is available and the manifest is complete."

---

## 5. Revised experiment matrix (E1'–E12')

Legend: `pw` = person-weeks for one experienced engineer, including integration; add 30%
contingency. "Depends on" = proof obligations that must be green and code that must exist
before the experiment can produce a paper result. Mentions of "M1" in experiments refer to
the toy stage; M1 is currently not green (§0).

| ID | Question | Setup | Inputs | Metrics | Pass condition | Depends on (green first) | Effort | What it would falsify |
|---|---|---|---|---|---|---|---|---|
| **E1'** | For every reachable `total`/`never_panics` function, is a weight present, and what is `B_min`? What is auto vs hand? | Freeze universe from baseline symbol table + source hash; run at `B ∈ {64 KiB, 1 MiB, 8 MiB, 64 MiB}`; per-function status; per-program `B_min`. | `C-tests ∪ C-apps`, dedup by source hash; 23 micro. | # functions; % with `w`; status histogram; `B_min`; per-crate time; `FR-B`. | 100% of universe has a status; `B_min` (or explicit `unknown` + solver result) for every accepted program; no silent drops; `total`/`never_panics` separate; auto/hand split reported. | `L1.sound`, `L1.instantiate`, `Side`, `TableAgree`, P0. | 2 pw | "Budgets are inferred automatically and cover real code." |
| **E2'** | Do vacuous programs lose verdict at 8 MiB; do legitimate ones keep it? | `W-frame`/`W-rec`/`W-heap`/`W-drop`; baseline `pre_res` at parent commit; fixed `B` grid; MIR trace hash; legit corpus. | 4 classes × 8 variants; `C-tests ∪ C-apps`. | # lost/retained by class; `B_min`; `FR-A`; `FR-B`; residual ledger. | 100% of `W-frame`/`W-rec` rejected at default `B = 8 MiB` on `Dev` and `--baseline`; `-O3` rejected or recorded `optimized-away` with image diff; no `W-*` counted correct without completed run; `FR-A = 0`; residuals separated. | `L1.sound`, `L1.credit`, `TableAgree`, `NoResidualAbort`. | 3 pw | "Escape hatch closed; fix does not reject legitimate programs." |
| **E3'** | Is machine bound real; does checker reject bad certs? | Differential fuzz on final images; QEMU/Unicorn `HWM_res`; 20 mutation operators × 40 images; checker isolation. | 23 micro, 8 real, 4 configs; 800 mutants on 40-image stratified subset of 112 valid images. | max per-function `observed_frame/φ`; max per-run `HWM_res/B`; kill rate; false accepts; `T_check`; malformed termination. | 0 false accepts; 100% non-equivalent mutants killed; all valid certs accepted; every run `HWM_res ≤ B`; every function `observed_frame ≤ φ`; no crash/timeout. | `L2.decode`, `L2.rsp`, `L2.abi`, `L2.probe`, `L2.dyn`, `V`. | 6 pw | "Certificate is sound and checker rejects bad inputs." |
| **E4'** | What do annotations, proofs, analysis, handshake cost? | Paired baseline vs RQ1; `n=30`; `.text` diff; AST token count. | Corpus; 5 deep-timing programs. | Annotation lines/tokens; `T_proof` p50/p95; `T_analyze`; `T_check`; `S_check`/`S_analyze`; `O_hs`; `.text` delta. | No fixed gate; distributions + worst program; `O_hs_ok < 1 µs`, `O_hs_size < 256 B`; text diff proves no per-call instrumentation. | None formally; M1 toy for shape. | 2 pw | "Approach is cheap enough to use." |
| **E5'** | Are failures localized with real diagnosis? | 6 failure classes × 3 variants; JSON diagnostics; 8 blinded readers; two labelers. | 18 cases; 8 readers. | Field completeness; cycle validity; time-to-localize; confusion matrix; κ. | 100% messages contain cycle + (measure or deficit) + `B` + next action; 100% nonzero exit; median time ≤ baseline; κ ≥ 0.6. | `Side`, diagnostics; `L1.sound` for correct classes. | 3 pw | "Failures are diagnosable rather than vacuous or generic." |
| **E6'** | Are proofs/certs stable across `Dev`, `-O3`, `--baseline`, `-O3 --whole-program`? | Fresh analyzer per image; cross-config cert replay; reachability equality. | `C-tests` subset; 23 micro; 4 configs. | Cert valid %; proof hash equality; `Side` pass/fail; `φ` drift; recheck time. | 100% cert valid for baseline-produced images; 100% symbolic proof hash equal after `w` substitution; every `Side` failure classified as budget rejection; cross-config cert rejected 100%. | `L1.instantiate`, `L2.*`, `TableAgree`. | 3 pw | "Optimization choices require re-proving or re-analyzing from scratch." |
| **E7'** | Does checker hold on hostile/odd ELF and certs? | A1–A24; 5 positive controls; expected verdict + reason code; 60 s timeout. | 24 cases × 2 variants. | Match rate; false accepts; crashes; timeouts; resource bound. | 100% expected; 0 false accepts; 0 crashes; 0 timeouts. | `L2.decode`, `L2.rsp`, `L2.abi`, `L2.probe`, `L2.dyn`, `V`. | 6 pw | "Checker is robust to adversarial machine code." |
| **E8'** | How loose is `B_min` vs `HWM_res`/`HWM_touch`? | QEMU/Unicorn `HWM_res`; pattern-fill `HWM_touch`; ≥20 inputs; 1 CPU-hour worst-input search; per-function `R_local`. | 8 real, 23 micro, 4 configs. | `R_tight` median/p90/max; `R_local`; % `φ` from never-taken branches; touched/reserved. | 0 safety violations; report distributions; trigger if median >10× or p95 >20×; no cross-build comparison. | `L2.rsp`, `L2.abi`, analyzer, HWM oracle. | 6 pw | "Bound is tight enough to be practical." |
| **E9'** | Does indirect-target closure destroy usability? | `card(T)` per site; same-image Intel PT; closure assertion; inflation vs direct-only. | Real programs with indirect sites; micro M7–M9. | `card(T)` histogram; static vs realized mismatch; inflation factor; # programs over 8 MiB; dominating sites. | Closure 100%; ≥50% of real programs with indirect sites fit 8 MiB; worst sites listed; else rescope. | `L2.dyn`, `TableAgree`, `Cover`. | 4 pw | "Worst-case target set makes real programs unusable." |
| **E10'** | What does contract do to callers, generics, traits, proof work? | Pre-register 10 functions × 2 designs, paired order; count goals with IDs; automate ripple by mutating callee frame. | 10 functions; 2 designs; 3 writers. | Lines/tokens by kind; changed callers; obligations auto/hand; retry count; `T_proof`. | Report all; no unmeasured claim; if ripple >5 callers/change flag; paired design comparison. | `L1.toLogic`, P0, allowance-indexed contracts. | 4 pw | "Contracts are cheap and propagate without a ripple." |
| **E11'** | Can handshake and checker be bypassed? | 10 handshake attacks + 14 checker attacks; pre-registered expected verdicts; red team; run before E3'/E7'. | 24 cases; clean container; no network. | Match rate; bypasses; crashes; timeouts; TOCTOU window; probe/move-first/vDSO/room checks. | 24/24 expected; 0 bypass; 0 crash; TOCTOU documented. | `L3.handshake`, `Handshake_code`, runtime preamble. | 5 pw | "Handshake/checker is secure under adversarial conditions." |
| **E12'** | Does artifact reproduce; is manifest complete? | Container digest; two clean builds; two machines; schema + hash chain; residual ledger. | Full corpus; ≥172 images; 800 mutants on 40 images. | Byte-identical outputs; schema valid; missing fields; repro time; disk. | 100% functional byte-identical; schema valid; 0 missing fields; residual ledger complete; `make repro < 2 h`. | All above + manifest generator. | 4 pw | "Artifact is available and manifest is complete." |

**Matrix notes.**
- E3' and E7' overlap on mutation vs hostile input — keep separate: E3' is "is the bound real
  on valid images"; E7' is "does the checker reject hostile images/certs"; both need same `V`.
- E8' is the only experiment producing a *tightness* number; without aiT/`-fstack-usage` in
  the same table it has no external scale.
- E9' is the only experiment producing a *usability* number for indirect calls; threshold
  tied to Go/No-Go, not generic "report it".
- E11' tests the *assumptions* (limit changes, signals, loader, probe contract, move-first
  window) before E3'/E7' claims are believed.
- E12' tests the *conjunction* end-to-end via the manifest, not a summary.
- **Minimum paper set:** E2', E3', E7', E8', E9', E11', E12' = 34 pw. Full artifact: 48 pw.
  With three people, minimum set ~11 weeks; full set ~16 weeks. Do not promise full set in
  the paper unless people are funded.

---

## 6. Metrics, instruments, methodology, statistics

### 6.1 Definitions

Let `p` be a program, `E` its final ELF, `f` a function, `x` an input.

- **`entry_rsp`**: value of `rsp` at verified `main` entry (after the thunk), point against
  which `B_root` is defined. Under the corrected algebra, `S0` = `rsp` at handshake, `C` =
  `rbx` after `claim_stack` (claimed bottom page + 4096), `r15 = C + reserve`, `S_main = S0 −
  16`; Option A uses `S0 − r15`, Option B uses `S0 − C`; they are equivalent.
- **`φ(f)`**: certified local frame bound in bytes, including the return-address slot,
  alignment, and every accessed/touched offset below entry `rsp` (`proof-obligations.md:94`;
  `first-actions.md:394–396`). Not `max hi` of an interval without access bounds. At a `dyn`
  call site, `φ(site) = max_{g ∈ ρ(site)} φ(g)`.
- **`B_min(p, config)`**: least `B ∈ ℕ` such that `∀ x ⊨ requires. Side(φ,B,params(x))`
  holds. Binary search on monotone `Side`; if no `B ≤ 2^32`, report `∞` + failing side
  condition; if `requires` outside P0 closed arithmetic and solver cannot decide, report
  `unknown` + solver result; never guess.
- **`B_root`**: declared `RuntimeConfig.main_stack_budget` (proposed; not `RuntimeConfig.stack_size`).
- **`W_dag`**: max-plus fixpoint over acyclic call graph; undefined if reachable graph has a
  cycle; never report for recursive program.
- **`HWM_res(p,x)`**: `max over executed instructions of (entry_rsp − rsp)`, excluding
  signal frames and runtime code below `main`; measure on exact image.
- **`HWM_touch(p,x)`**: max depth of written byte below `entry_rsp`, measured by pattern
  fill or write tracing; for no-red-zone subset `HWM_touch ≤ HWM_res`; access below `rsp`
  (red zone/`[rsp−disp]`) reported separately.
- **`R_tight(p)`**: `B_min / max_x HWM_res(p,x)`; report median and max per program; never
  average over configs.
- **`R_local(f)`**: `φ(f) / observed_frame(f)` where `observed_frame` = max
  `entry_rsp − rsp` while active function is `f` (excluding callees); separates frame
  imprecision from call-graph imprecision.
- **`T_check`, `T_analyze`, `T_proof`**: wall-clock seconds for checker, analyzer, verifier
  step, `n=30` after 3 warmups.
- **`S_check`, `S_analyze`**: normalized rates `T_check / (instructions/1000)` and
  `T_analyze / (instructions/1000)`; report against program size to detect superlinear
  growth. Fit residual >2× at largest program is usability finding, not soundness.
- **`FR-A`**: rejected program for which authors produced independently machine-checked
  `ResProof` at `B ≤ 8 MiB` (true false refusal). **`FR-B`**: rejected program whose
  `HWM_res ≤ 4 MiB` on all inputs and bounded recursion, but no derivation ("empirically fits,
  no derivation"); report separately.
- **`reuse_symbolic`**: 1 if same proof term (hash) accepted for config after substituting
  `w`; 0 if re-proving required. `reuse_cert` is 0 by design: certificate is per-image; do
  not claim cert reuse.
- **`O_hs`**: `O_hs_ok` startup delta passing program (measure 10,000 execs or instruction
  count); `O_hs_fail` time to `exit_group(H_fail)`; `O_hs_size` `.text` bytes added;
  `O_hs_steady` expected 0 verified by text diff.
- **`room_after_claim`**: effective claimed room after `claim_stack`; Option A `S0 − r15`;
  Option B `S0 − C`; condition `≥ B + E_rt + E_sig` with Option A `E_rt = ENTRY_BYTES (16)`
  or Option B `E_rt = reserve (4112) + ENTRY_BYTES (16)`; `reserve` counted once;
  `BYTES_ABOVE_PATH` above entry not in below-entry `E_rt`.
- **`E_rt` components (envelope):** `reserve = 4112` (covers pre-main vDSO page/helpers),
  `ENTRY_BYTES = 16` (thunk 8 + call return 8), runtime helpers ≤16 B or clock page,
  `StartAll`/`make_tables`/`fill_in_pointers`/`rt_sigaction` frames unknown `[check]`,
  `E_ctor`/`E_tls` for constructors/init_array/TLS `[check]`, `BYTES_ABOVE_PATH = 9216`
  above `main` entry. Default policy `B_root = rlimit − E_rt − E_sig` (proposed).
- **Security claims SC-1..SC-5:** SC-1 no accepted (cert, handshake) program takes
  `StackFault`/`aborted stack_overflow` on valid input; SC-2 checker rejects every unsound
  cert in mutation/attack set; SC-3 handshake refuses when effective room `< B + E_rt +
  E_sig`; SC-4 residual ledger complete, no residual channel counted as stack success; SC-5
  trusted-base diff empty (no new axiom/trusted primitive beyond declared list).

### 6.2 Instruments

| Metric | Primary instrument | Cross-check | Notes |
|---|---|---|---|
| `HWM_res` | QEMU user-mode with TCG plugin reading `rsp` at every instruction/basic block; or Unicorn 2.x `UC_HOOK_CODE` + `UC_X86_REG_RSP`. | ptrace single-step (`PTRACE_GETREGS`) on 5 programs; Intel PT call trace for depth. | Must replay exact ELF bytes; syscalls handled by QEMU user-mode or stubbed; record QEMU/Unicorn version. |
| `HWM_touch` | Pattern fill of `[r15, entry_rsp)` with `0xAA` before `main`, scan after `main` returns, write result to pipe before `exit_group`. | `mprotect` write watchpoints (4 hardware slots) on small programs. | Measurement-only build, not certified binary; touches every page; report as touched-byte lower bound. |
| `φ` | Certificate decoder. | Hand audit (§3.4); `-fstack-usage`/`.stack_sizes` on siblings as lower-bound sanity check. | Never compare `φ` to a rebuild's `φ` and call it observed. |
| `T_check` | `hyperfine --warmup 3 --runs 30` around checker. | `perf stat -e instructions` for size-normalized number. | Pin CPU; performance governor; no other load. |
| `T_analyze` | `/usr/bin/time -v` + `hyperfine`; record peak RSS. | None. | Deterministic analyzer; `--threads 1` canonical, `--threads 8` parallel. |
| `T_proof` | `antt check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1` for M1 toy; full verifier `contracts`/`theorem`/`verdict` steps for full system. | None. | Same command as M1 check; record exit code and declaration count. |
| `O_hs` | `hyperfine` on no-op program with `--main-stack-budget 0` vs budget; `size`/`objdump` for `.text`. | `perf stat -e instructions`. | Timing not a correctness gate; text diff is. `O_hs_ok` below single-run noise: measure 10,000 execs and divide or count instructions. |
| Determinism | Two clean builds, `sha256sum` all outputs, `diff -r`. | Third build on second machine. | Functional outputs only; timings excluded. |

**Pattern-fill protocol (concrete):**
1. In measurement-only runtime build, after `claim_stack` succeeds and before `run_main`:
   `cld; mov rdi, r15; mov rcx, rsp; sub rcx, rdi; mov al, 0xAA; rep stosb`.
2. Run program to completion.
3. Before `exit_group`, scan upward from `r15` to `entry_rsp` for first non-`0xAA` byte;
   distance from `entry_rsp` is `HWM_touch`.
4. Write result to fd 3 or pipe; parent records.
5. Do not use this build for `φ`/cert validation; only for `HWM_touch`.
6. Caveats: fill writes `0xAA`, so program writing `0xAA` can hide a byte; scan reports a
   lower bound; require `r15 < rsp` before fill and run only when `Handshake_ok` and
   `B ≥ B_min`; otherwise fill may fault and measurement invalid.

**QEMU plugin sketch:** register `qemu_plugin_register_vcpu_insn_exec_cb`; in callback
`qemu_plugin_read_register` for `RSP` (or per-TB callback reading once per TB); log
`(pc, rsp)` to binary file; post-process with certificate's function map; run
`qemu-x86_64 -plugin ./libstackhwm.so -one-insn-per-tb ./prog`. **QEMU is not Linux:** initial
stack layout, `getrlimit`, `stack_guard_gap` can differ; calibrate on 5 programs native under
ptrace vs QEMU on same input, require `HWM_res` agreement within one page; if not, use ptrace
as primary and QEMU for coverage only; record QEMU version and `-R`/`-E` environment.

### 6.3 Measurement methodology and statistics

- **Functional outputs deterministic.** Two runs byte-identical; if not, experiment fails
  before any statistics; find non-determinism (hash-map iteration, parallel analyzer,
  timestamps, paths) and fix. `SOURCE_DATE_EPOCH=1700000000`, `PYTHONHASHSEED=0`,
  `--threads 1` canonical; also `--threads 8` and require identical sorted target sets.
- **Timing:** `n=30` after 3 warmups; `taskset -c 2`; `cpupower frequency-set -g
  performance`; record `lscpu`, `uname -r`, container digest. Report median, IQR, p95, and a
  10,000-resample bootstrap CI for median. Lead with warm (3 warmups); cold (first run or
  `drop_caches` if permitted) separately; do not mix in one distribution. Paired baseline vs
  RQ1: ratio of medians with bootstrap CI; report p-value only if directional claim is made
  (two-sided Wilcoxon signed-rank with Holm correction over pre-registered family).
- **Precision:** `n ≥ 20` inputs per program, seeded; report distribution and maximum.
  Safety is a max claim (`HWM_res ≤ φ`), so do not average. For `R_tight`, report per-program
  values and max; mean hides worst.
- **Rates:** Wilson 95% CI. A pass at 0/N requires upper bound ≤ 3/N (rule of three); N=800
  mutants ⇒ 0.37% upper bound; N=24 adversarial cases is weak alone (0/24), so combine with
  mutation set.
- **Readers:** `n=8`, counterbalanced order, blinded expected class; report individual times
  and median; no CI claim from 8 observations. Two authors label expected class
  independently; report Cohen's κ.
- **Mutation:** 600–1000 mutants; report kill rate with Wilson CI; inspect every survivor;
  classify equivalent (independent pre-registered script) or bug. 100% kill claim requires
  pre-registered equivalence filter.
- **Multiple comparisons:** evaluation is descriptive, not hypothesis testing. Any
  directional claim pre-registers family and uses Holm.
- **Reporting:** raw data (`CSV`/`JSON`) + human table; no rounding before pass/fail; every
  figure has script and seed.

### 6.4 Expected orders of magnitude (envelopes — planning only, not results)

| Quantity | Envelope | Basis |
|---|---|---|
| `φ(f)` micro | 32 B–16 MiB | M1–M23; large-frame dominates |
| `φ(f)` real | 16 B–4 KiB | Typical Rust-like frames; large locals excluded |
| `B_min` micro | 96 B–16 MiB | P0 toy 96 B; large-frame to 16 MiB |
| `B_min` real | 4 KiB–2 MiB | zlib/interpreter; JSON depth 1000 high end |
| `T_check` | 1–100 ms per 100 KB `.text` | Certificate checking linear in instructions |
| `T_analyze` | 0.1–10 s per program | Abstract interpretation; record peak RSS |
| `T_proof` | 1–300 s per program | AnTT check; M1 toy seconds; record declaration count |
| `O_hs_ok` | <1 µs | A few compares before `main` |
| `O_hs_fail` | <1 ms | `exit_group` path |
| `O_hs_size` | 40–120 B `.text` | Compare + branch + exit_group immediate |
| `O_hs_steady` | 0 | No per-call instrumentation; verify by text diff |
| `E_rt` | `reserve` 4112 + `ENTRY_BYTES` 16 + runtime helper frames (≤16 B or clock page) + unknown `StartAll`/`make_tables` `[check]` | Corrected algebra §8; `BYTES_ABOVE_PATH` above entry not in below-entry threshold; measure |
| `R_tight` DAG median | 1.2–3× | Frame + call-graph over-approximation |
| `R_tight` DAG p95 | 3–8× | Indirect sets, never-taken branches |
| `R_tight` recursive | 2–50× | Depends on input range; report per input |
| `FR-A` | 0 | True false refusal is a bug |
| `FR-B` | 0–10% | Empirically fits, no derivation |
| Mutation kill | 100% non-equivalent; ≥95% overall | 800 mutants |
| Reproducibility | 100% functional | Two builds, two machines |

These are planning envelopes. Replace each with measured distribution; if measured value
outside envelope by >2×, investigate before reporting.

---

## 7. Source-verification corrections applied to this plan

The Rattle source verification (`research/rattle-source-verification-2026-12-22.md`) found
several load-bearing corrections. This plan applies them as follows; do not use old
expectations.

| Source-verification item | Correction | Where applied here |
|---|---|---|
| **D1** `E_rt`/effective-room double count | `room = S0 − r15` already excludes `reserve`; Option A `S0 − r15 ≥ B_root + ENTRY_BYTES(16) + E_sig`; Option B `S0 − C ≥ B_root + reserve(4112) + ENTRY_BYTES(16) + E_sig`; equivalent. `ENTRY_BYTES=16` includes thunk 8 + call return 8 (do not add 8 separately); `reserve` counted once; `BYTES_ABOVE_PATH` is above `main` entry and a category error in below-entry threshold. Measure `entry_main_rsp − r15` with `StartAll`/`make_tables`/clock; define `E_rt` measured max + margin; default `B_root = rlimit − E_rt − E_sig` (not `B = 8 MiB` + `E_rt`). | §0, §4 E11' H-1/H-5/H-7/H-8, E5' handshake messages, §6.1 `room_after_claim`/`E_rt`, §11 manifest, §12 gates, §14 dry-run; A22/H-5 |
| **D2** `find_thread_local` not a per-call frame charge | `main` reads static copy with `r14 = 0` (`thread.rt:155–156`); spawned thread copy is part of region `locals_size` at thread start (`thread.rt:349–369,405–418`); charge TLS to `locals_size`/thread startup, not `φ(f)`; `Machine.runs_out` still lists it as a stack site. | §1.1 M10, §4 E1'/E8', §10 manifest `assumptions`/`certificate.tls_sites`, §9 threat row 6; paper §3/§5 |
| **D3** probe rule/move-first window | `claim_stack` probe grows VMA to lowest claimed page so in-span `[r15, entry_rsp]` accesses are mapped; `L2.probe` = (i) in-span access + (ii) pre-check window ≤ `reserve` or test-first. Move-first sites `MakeRoom` (`call.rt:202–204`, window `16*(count−3)`) and thunk `OpenFrame` (`thunks.rt:250–252`, `fixed_size = 80+32*nparams`). No codegen page probes exist; page-touch rule as stated rejects safe prologue/dynamic allocations unless backend changes (defence-in-depth only). | §1.1 M16/M22, §1.3 A4, §4 E7'/E11' H-7, §6.2, §9 threat rows 11/16, §11 manifest `probe_obligation`/`assumptions` |
| **D4–D9, D10–D17** citation/range/wording fixes | `Claim.antt` ranges `52–57`/`59–97`/`102–116`; `Program.antt:78–88`; `CLAIM.md` L13 sentence `:264` (`:262` header); `DETAILS.md:44` policy; `with_id` in `codegen/lemmas/Theorem.antt:58,131–140`; `DETAILS.md:68` "program can break these"; `reserve=4112` literal `reserve.rt:12`; commit date 2026-12-17 (memo read 2026-12-20); `stack_size` is thread default and main-path requested/default size after `config_at`, fallback/floor, not root budget; `locals_size` per-thread locals room not spawn-only; `claim_stack` arithmetic `rsi = round_down(r12); rbx = rbp − rsi; rbx += 4096`; `reserve=4112` for verified `Starter::Linux` build (hosted may be larger); `thread_overhead` also read by `Budget.thread_size`/`asks`. | §6.1 definitions, §11 manifest fields, paper-outline §5/§8; no old citation ranges retained |
| **R3-02** vDSO user-code 4088 | `reserve=4112` covers pre-main `record_clock`; user-code `try_clock` at depth uses up to 4088 uncharged bytes below caller `rsp`; charge 4096-byte pseudo-frame at every user `clock_gettime` call site or route through reserve. | §1.1 M14, §1.3 A21, §4 E11' H-8, §9 threat row 8, §11 manifest `handshake.vdso_user_charge` |
| **R3-01** limit vs memory | Handshake checks stack limit/claimed span; `pick_most` uses total mem+swap; `claim_stack` probes one page; OOM/cgroup/overcommit can kill/fail later; E7 memory is environment premise; adding free-memory/cgroup check adds syscalls. | §4 E11' note, E5' handshake message, §9 threat row 22, §11 manifest `memory_premise`/`memory_check:false` |
| **R3-03** `E_rt` asserted not measured; default budget | Measure `rsp` at `main` entry and handshake with `StartAll`/`make_tables`/clock on/off; define `E_rt` below entry; drop `BYTES_ABOVE_PATH` from below-entry threshold; default `B_root = rlimit − E_rt − E_sig` (or 8 MiB − 64 KiB). | §6.4 envelope, §11 manifest, M22/M23, H-1, §4 E4'/E11' |
| **R3-04** `rt_sigprocmask(3)` probe contract | Probe relies on `copy_from_user` before `how` validation; `-EFAULT`/`-EINVAL` conflated; add `ProbeContract` premise and `mmap`/`munmap` runtime test or `mincore`/`msync` fallback. | §1.1 M21, §4 E11' handshake metrics, §9 threat row 11, §11 manifest `probe_contract` |
| **R3-05** signal envelope depth | `E_sig` one frame not nesting depth; `rt_sigaction` allowed by `none` limit; handler stack unchecked (L12); `sigaltstack` excluded not forbidden; child unmap/no-handler window (`thread.rt:314–338`); `E_sig = depth × frame` or syntactic no-handler side condition; AVX-512 XSAVE. | §1.1 M12, §4 E11' H-7, §9 threat row 5, §11 manifest `E_sig_scope` |
| **R3-06** process-creating calls | `clone`/`fork`/`execve` via `system_call` bypass syntactic `spawn` exclusion; define `NoSpawn(p,K)` with `K.limit` forbidding process-creating calls. | §1.3 A17, §9 threat row 14, §11 manifest `assumptions`/`excluded_calls`; paper §6 |
| **R3-07** relocations/IFUNC/base invariance | Certificate over file bytes; loaded image has kernel relocations/IFUNC; static-pie only; classify relocations, prove base-invariance, add `NoCodeRelocs(E)` to `V`. | §1.3 A9/A24, §4 E7'/E11' checker cases, §9 threat rows 2/10, §11 manifest `binary.no_code_relocs` |
| **R3-08** `u64` overflow | Build-time well-formedness `B_root + E_rt + E_sig < 2^64`; saturating/checked arithmetic. | §4 E11' H-10, §11 manifest `assumptions.u64_well_formed` |
| **R3-09** `H_fail` indistinguishable from legal `u8` | No reserved status; `main` returns any `u8`; use stderr marker/`always` clause; refusal pre-main outside claim. | §4 E11' H-1..H-3, §11 manifest `failure_marker`/`outcome_on_failure` |
| **R3-10 / R3-11 / R3-12 / R3-13** | `RLIMIT_STACK` point-in-time (add `prlimit64` excluded, weaken "throughout"); `MAP_GROWSDOWN`/`mprotect` own stack/`sigaltstack` excluded but state; `claim_stack` pre-existing mapping caveat relies on L13/`stack_guard_gap` or `mincore`/maps check; dynamic `for_scope`/`allocate_stack` may move `rsp` below `r15` without check (certificate only defense). | §1.3 A23, §9 threat rows 12/21, §11 manifest `excluded_calls`/`assumptions`, §6.1 |
| **R3-14** constructors/TLS/dtors | `StartAll`/`make_tables`/`fill_in_pointers`/`rt_sigaction` frames not in `E_rt`; `.init_array`/constructors run before `main`; `cleans_up`/dtors; add `E_ctor`/`E_tls` to `E_rt` and measure, or exclude syntactically. | §1.1 M20/M23, §9 threat rows 6/7, §11 manifest `E_rt_components` |
| **New sites d.1–d.3, d.6–d.8, d.12** | dynamic `with_storage` (`storage.rt:169–192`), open-type local (`prologue.rt:282–292`), witness pool (`pools.rt:271–291`, product guard uses `Runtime::Overflow`), `trap_for` all non-user aborts same trap (`statement.rt:654–662`), child unmap/no-handler (`thread.rt:314–338`), TLS/region arithmetic (`thread.rt:349–369,405–418`), reserve arithmetic 4112 covers `stack_bytes=3896` + return 8 or vDSO 4112. | M6/M10/M22, A4/A17, §9 threat rows 7/14/16/22, §11 manifest `dynamic_stack_sites`/`assumptions`/`reserve_bytes`, §4 E2' abort-kind read from MIR `Explanation` |

---

## 8. Threat model and validity

### 8.1 What could make a bound wrong

Organized by where threat enters: post-link, loader, runtime, program, environment.
"Covered by" names obligation/assumption in `proof-obligations.md`; "Test" names case in
§1.3 or §4 E11'.

| # | Threat | Mechanism | Covered by | Test | If violated |
|---|---|---|---|---|---|
| 1 | Post-link rewriting | `objcopy`, `dd`, `patchelf`, build step changes bytes after certificate | Certificate binds `sha256(E)` and checks final bytes; `V` decodes same bytes | C-1, A20 | Old cert accepted → unsound; checker not checking artifact it claims |
| 2 | IFUNC/relocations | Loader resolves `R_X86_64_IRELATIVE` to function not in `ρ` | `L2.dyn`, `Cover(ρ, crates)`; `NoCodeRelocs(E)`/relocation classification (R3-07); reject unknown relocations | A9 | Accepted → missing target, bound too small |
| 3 | `ld.so`/dynamic loader | Loader uses stack before `main`, unknown `E_rt` | Static-pie only; dynamic linking rejected (`proof-obligations.md:189`, E4) | Build test: link dynamic, expect reject | Dynamic binary accepted → `E_rt` wrong |
| 4 | Kernel loader | Initial stack, auxv, ASLR, `stack_guard_gap`, `mmap_base` | `L13`, E5 (`proof-obligations.md:190`); handshake after `claim_stack` | H-5, H-6, A24 | `B_min`/`HWM_res` shift with ASLR/kernel → model wrong |
| 5 | Signal handlers | Kernel `rt_sigframe` + handler body frame, nesting depth | `L2.sig`, `E_sig = depth × frame` or no-handler side condition (`proof-obligations.md:100`); no `SA_ONSTACK`; handler stack not strictly checked (L12) | M12, H-7, A15, A16 | Handler overflows → `E_sig` too small; handshake claim false |
| 6 | TLS init | Static TLS setup or `tdata`/`tbss` init uses stack; `find_thread_local` not per-call for `main` (static copy `r14=0`), child in `locals_size` at thread start (D2) | `find_thread_local`; `E_tls`/`locals_size`; runtime startup | M10, M23 | Under-approx at startup → crash before `main`; wrong `φ` TLS charge |
| 7 | Constructors/destructors | `.init_array`/`StartAll` constructors before `main`; `Drop` at exit, `DT_FINI`, nested drops | `φ` covers reachable code; `E_ctor`/`E_rt`; `NoResidualAbort` | M11, M20, M23, A11 | Uncovered frame at exit/start → crash after/before `main` |
| 8 | vDSO | `__vdso_clock_gettime` up to 4088 caller bytes; pre-main covered by `reserve=4112`; user-code `try_clock` runs above `r15` and is uncharged (R3-02) | `L2.vdso`, `reserve=4112`; 4096-byte pseudo-frame charge at user `clock_gettime` or route through reserve | M14, H-8, A21 | Pre-main >4088 → `E_rt`/reserve wrong; uncharged user-code call accepted → soundness bug |
| 9 | Environment size | `argv`/`env` push initial `rsp` lower; `BYTES_ABOVE_PATH=9216` above `main` entry | `launch::find_top`; handshake uses effective room; `BYTES_ABOVE_PATH` not in below-entry `E_rt` | M15, H-5, A22 | `B_min` shifts > page → initial-stack math wrong; refusal recorded separately |
| 10 | RNG/ASLR | Addresses vary; `φ` address-independent? | Certificate on bytes, `ρ` by `FunctionId`, base-invariance/`NoCodeRelocs` (R3-07) | A24 | Verdict changes across runs → non-determinism |
| 11 | Kernel probing/stack clash | `growStack` only on access; `claim_stack` probe maps claimed span to lowest page; move-first window (`MakeRoom`, `OpenFrame`) can move `rsp` before `r15` check; `rt_sigprocmask(3)` probe contract relies on copy_from_user order | `L2.probe` two-part (in-span + pre-check window ≤ reserve or test-first); `L2.sig`/`E_sig`; `ProbeContract` (M21) | A4, M16, M21, M22 | Out-of-span access accepted → crash; window > reserve → signal-frame fault; broken probe → claim_stack no-op (R3-04) |
| 12 | `mprotect`/`mmap` | Program changes stack mapping or code permissions; `MAP_GROWSDOWN`/own-stack `mprotect` not forbidden (R3-11) | `NeedsCall` excludes; `RunsWell.keeps_to_subset`; state exclusions | A12 | Allowed → escape from model; state limitation |
| 13 | `sigaltstack` | Handler runs on alternate stack | Out of scope (`proof-obligations.md:100`) | A16 | Accepted → unsound |
| 14 | `spawn`/process-creating syscalls | Second thread or `clone`/`fork`/`execve` via `system_call` bypasses syntactic spawn exclusion (R3-06) | E25; `NoSpawn(p,K)` with `K.limit` forbidding process-creating calls; `StackStep` no spawn | A17 | Accepted → unsound |
| 15 | `asm` outside subset | Inline asm changes `rsp` without certificate entry | `L2.decode`, `Subset`, `asm fn` contracts | A18 | Accepted → unsound |
| 16 | alloca/VLA/dynamic storage | Dynamic frame not in static `φ`: `for_scope`/`allocate_stack`/`with_storage`/open-type locals/witness pools (`H_dynstack`) (d.1–d.3) | `H_dynstack`; cumulative dynamic room ≤ frame weight; `InToy` excludes or charges | M6, M18, M22 | Under-approximation → crash; product guard uses same `Runtime::Overflow` trap |
| 17 | Recursion | Unbounded depth, data-dependent; `Allow`/`Measure` | `Measure`, `Allow`, `B_min`; per-`x` vs universal | M1–M3, A3 | Constant accept for unbounded recursion → unsound |
| 18 | Indirect calls | Target not in `ρ`; `dyn`/fn pointer/generic witness | `L2.dyn`, `Cover` (`proof-obligations.md:96`) | M7–M9, A7 | Missing target → bound too small |
| 19 | Inlining | Callee frame moves into caller; `φ` post-inline | `φ` per final image (`p0-budget-interface.md:263–265`) | M4, E6' | Pre-inline `φ` used → wrong |
| 20 | ICF | Two symbols at one address; double count or miss | Function map in cert; `TableAgree` | A10, C-12 | Double count (loose) or miss (unsound) |
| 21 | `ulimit` change/TOCTOU | External `prlimit` lowers limit after check; `RLIMIT_STACK` point-in-time (R3-10) | E6/E15: no external change; handshake point-in-time; `prlimit64` excluded/seccomp | H-1, H-4, A23 | Check passes with room < B → guarantee false if paper claims "throughout"; measure window |
| 22 | Memory pressure | `RLIMIT_AS`, overcommit, cgroup, no swap; `claim_stack` halves; handshake checks limit not memory (R3-01) | E7 environment premise; handshake limit/claimed-span check only | H-2, overcommit/cgroup test | OOM abort mistaken for stack success; refusal should occur; document not handshake bypass |
| 23 | Arithmetic overflow | `B + E_rt + E_sig` wraps in 64-bit | E24: checked `ℕ` arithmetic; saturating/checked; build-time well-formedness (`proof-obligations.md:209`) | H-10 | Wrap → accept with huge `B` |
| 24 | AVX-512 signal frame | XSAVE area larger than default `E_sig` | E1/E11; `uses_avx512` flag; `E_sig` includes kernel XSAVE/AVX-512 | M12 AVX-512 variant, H-7 | `E_sig` too small → handler overflow |

### 8.2 Validity threats (state in §7)

- **Construct validity.** E2' measures "old verdict is lost", not "no vacuous run exists";
  latter needs MIR `Explanation` + `NoResidualAbort`; report both. E8' measures `B_min /
  HWM_res`, not "bound is semantically tight"; a large ratio can be worst-case input, not
  analyzer imprecision; report `R_local` and worst-input search separately.
- **Internal validity.** Biggest confounds: observation method (E3'/E8'), profiling build
  (E9'), author-as-reader (E5'/E10'). Pre-registration, blinding, same-image tracing address.
- **External validity.** Three confirmed real programs; five authored; 23 micro; not a
  benchmark of all Rust-like code; E9'/E10' most exposure-sensitive; label as such; do not
  generalize from microbenchmarks to "real code".
- **Conclusion validity.** Descriptive statistics, no p-hacking, Wilson CIs for rates,
  bootstrap for medians; 0/24 adversarial weak alone, combine with 800 mutants; `n=8`
  readers no CI claim.
- **Trust validity.** Trusted base listed in `proof-obligations.md:164–181` and
  `STACK-BOUNDED.md`; E11' tests assumptions (limit changes, signals, loader, probe contract,
  move-first window), not proofs; new axiom/trusted primitive is SC-5 failure.

---

## 9. Artifact and replication plan

### 9.1 Container and hardware

- **Base:** `debian:bookworm-slim` or `ubuntu:24.04`, pinned by digest (record in paper and
  manifest). Install `build-essential`, `binutils`, `python3.12`, `python3-pip`, `jq`,
  `hyperfine`, `linux-perf`, `qemu-user`, `qemu-user-binfmt`, `gdb`, `valgrind` (optional),
  `time`, `cpufrequtils`, `seccomp`/`libseccomp-dev`, `rustup` (baselines), `gcc`, `clang`,
  `llvm`, `readelf`, `elfutils`.
- **Rattle/AnTT:** pin `rattle` @ `3237c14`, build `antt` from `antt/` at same commit
  (`m1/README.md`); record binary SHA-256.
- **Baselines:** CompCert fork version; aiT/StackAnalyzer version + qualification kit (if
  licensed); rustc nightly date; GCC/Clang versions. Unavailable baseline → record `unable`
  and exact error, do not omit row.
- **Hardware:** x86-64-v3, ≥8 cores, ≥16 GiB RAM, ≥50 GiB disk. Record `lscpu`, microcode,
  `uname -r`, `cat /proc/sys/vm/stack_guard_gap`, `ulimit -s`. Timing on bare metal; if VM,
  record hypervisor and pin vCPUs. Run threat tests on at least two kernels (e.g., 6.1 and
  6.18) to catch `stack_guard_gap`/`mmap_base` differences.
- **No AVX-512** unless build sets `uses_avx512`; run one M12 variant with AVX-512 enabled
  to test signal frame (`proof-obligations.md:186`).

### 9.2 Seeds and inputs

- `EVAL_SEED = 3405691582` (0xCAFEBABE); `INPUT_SEED` and `MUT_SEED` derived by SHA-256 of
  `EVAL_SEED || program_id || config`.
- 30 inputs per program, generated by deterministic script; store input hashes.
- Mutation: 20 operators × 40 images; operator order and RNG seed fixed; store mutant hashes.
- `SOURCE_DATE_EPOCH = 1700000000`; `PYTHONHASHSEED = 0`; `--threads 1` for canonical
  analyzer runs; `--threads 8` parallel; outputs identical after sorting.

### 9.3 Scripts and expected outputs

| Script | Produces | Checked by | Expected |
|---|---|---|---|
| `eval/build_corpus.sh` | `out/corpus/manifest.json` | `eval/verify_corpus.py` | All programs build or are `unavailable` with error |
| `eval/run_e1.py` | `out/e1_coverage.csv` | `eval/check_e1.py` | Every universe row has status; `B_min` for accepted programs |
| `eval/run_e2.py` | `out/e2_teeth.csv` | `eval/check_e2.py` | `W-frame`/`W-rec` rejected at 8 MiB; residual ledger complete |
| `eval/run_e3.py` | `out/e3_fuzz.json`, `out/e3_mutants.csv` | `eval/check_e3.py` | 0 false accepts; kill rate; no crash |
| `eval/run_e4.py` | `out/e4_cost.csv` | `eval/check_e4.py` | Distributions reported; text diff proves no per-call instrumentation |
| `eval/run_e5.py` | `out/e5_messages/`, `out/e5_readers.csv` | `eval/check_e5.py` | 100% message fields; κ |
| `eval/run_e6.py` | `out/e6_configs.csv`, `phi/*.json` | `eval/check_e6.py` | 100% cert valid; proof hash equal; cross-config reject |
| `eval/run_e7.py` | `out/e7_adversarial/` | `eval/check_e7.py` | 24/24 expected; 0 crash |
| `eval/run_e8.py` | `out/e8_precision.csv` | `eval/check_e8.py` | 0 safety violations; ratios |
| `eval/run_e9.py` | `out/e9_dispatch.csv` | `eval/check_e9.py` | Closure 100%; fit rate |
| `eval/run_e10.py` | `out/e10_interface.csv` | `eval/check_e10.py` | Ripple and obligations |
| `eval/run_e11.py` | `out/e11_expected.tsv`, `out/e11_results.tsv` | `eval/check_e11.py` | 24/24; 0 bypass |
| `eval/run_e12.py` | `out/STACK-BOUNDED.json`, `out/repro.sha256` | `eval/check_e12.py` | Byte-identical; schema valid |
| `eval/hwm_qemu.py` | `out/hwm/*.jsonl` | `eval/check_hwm.py` | `rsp` trace; max; function map |
| `eval/mutate_cert.py` | `out/mutants/*.cert` | `eval/check_mutants.py` | 20 operators; equivalence labels |
| `eval/verify_manifest.py` | `out/manifest_check.txt` | itself | 0 missing fields; hash chain |

**Golden outputs.** Only *predicates* are golden: `golden/pass_fail.tsv` with `case,
expected, reason_code`. Numbers depending on codegen (`φ`, `B_min`, `HWM_res`) are generated
and stored with hashes; not hand-written. Reviewer can regenerate and diff.

### 9.4 CI

- `ci/determinism.yml`: build twice, `diff -r out1 out2`, `sha256sum`; fail on any difference;
  no timing.
- `ci/nightly.yml`: run E1'–E12' on self-hosted x86-64 runner; timeout 6 h; upload `out/` and
  logs; fail on pass-condition violation.
- `ci/schema.yml`: validate `STACK-BOUNDED.json` against JSON schema; unknown fields reject.
- Do not put timing gates in shared CI; timing is self-hosted, pinned-CPU experiment.

### 9.5 Generated vs checked

| Artifact | Generated by | Checked by | Human review |
|---|---|---|---|
| `φ` table | Analyzer | Certificate checker + hand audit (§3.4) | Sample of 30 |
| Certificate | Analyzer | `V(φ,E,π,ρ)` checker | No |
| `STACK-BOUNDED.json` | Manifest generator | Schema + hash chain + `verify_manifest.py` | Fields/residual ledger |
| `Side` conditions | P0/proof pipeline | AnTT `∀ x ⊨ requires` | No |
| E1'–E12' CSV/JSON | Harness | Pass-condition scripts | Worst cases |
| E5'/E10' notes | Humans | Two reviewers | Yes |

### 9.6 Replication

`make repro` in container:
1. `docker build --platform linux/amd64 -t rattle-eval .`
2. `docker run --rm -v "$PWD/out:/out" rattle-eval make all`
3. `docker run --rm -v "$PWD/out:/out" rattle-eval make verify`
4. `scripts/verify_repro.py out/` compares `out/repro.sha256` to checked-in hash list; prints
   `OK` or first mismatch.

Expected runtime: 90 min on 8 cores for full set; 20 min minimum paper set; disk 20 GB
(binaries, mutants, traces). Artifact tarball includes only sources, scripts, golden
predicates, hashes; binaries rebuilt.

---

## 10. Command cookbook (proposed interface; `[check]` names)

All commands run in Linux container; paths relative to artifact root. Flags shown
(`--config`, `--main-stack-budget`, `./stack-check`) are proposed interface, not current CLI;
substitute actual `arguments.rt` names at commit.

```bash
# Build corpus
./eval/build_corpus.sh --config dev,o3,baseline,o3-wp --out out/corpus
python3 eval/verify_corpus.py out/corpus/manifest.json

# Run verifier step (CLI steps: build, interface, contracts, theorem, verdict, logic; no `rattle verify`)
./rattle build   --config "$CFG" --main-stack-budget "$B" -o out/bin/prog
./rattle verdict --config "$CFG" --main-stack-budget "$B" out/bin/prog

# Check certificate (checker takes only binary, cert, φ)
./stack-check --binary out/bin/prog --cert out/certs/prog.cert --phi out/phi/prog.phi.json \
  --max-steps 100000000 --timeout 60

# HWM by QEMU plugin
qemu-x86_64 -one-insn-per-tb -plugin ./libstackhwm.so -d plugin ./prog > out/hwm/prog.jsonl
python3 eval/hwm_qemu.py --trace out/hwm/prog.jsonl --phi out/phi/prog.phi.json

# HWM by ptrace cross-check
gdb -q -batch -ex 'set pagination off' -ex 'source eval/hwm_gdb.py' --args ./prog

# Pattern-fill touched bytes (measurement-only build)
./prog-patternfill > out/touch/prog.txt

# Timing
taskset -c 2 hyperfine --warmup 3 --runs 30 --export-json out/timing/prog.json \
  './prog' './prog --main-stack-budget 0'

# Handshake refusal / default policy (corrected algebra: B_root = rlimit - E_rt - E_sig)
bash -c 'ulimit -s 1024; ./prog'; echo "exit=$?"
bash -c 'ulimit -s 8192; ./prog'; echo "exit=$?"
prlimit --stack=1048576:1048576 ./prog; echo "exit=$?"

# Probe-contract test (M21) and seccomp deny getrlimit (H-3)
./eval/seccomp_deny getrlimit ./prog; echo "exit=$?"

# vDSO measurement (pre-main vs user-code path; charge 4096 pseudo-frame for user-code)
./prog-vdso --pattern-fill --calls 1000 > out/vdso/prog.txt

# Manifest and reproducibility
./eval/gen_manifest.py --binary out/bin/prog --cert out/certs/prog.cert \
  --phi out/phi/prog.phi.json --proof out/proof/prog.json --out out/STACK-BOUNDED.json
python3 eval/verify_manifest.py out/STACK-BOUNDED.json
sha256sum out/STACK-BOUNDED.json out/bin/prog out/certs/prog.cert > out/repro.sha256

# Baselines
gcc -fstack-usage -Wstack-usage=8192 -c prog.c -o prog.o
clang -fstack-usage -c prog.c -o prog.o
RUSTFLAGS="-Z emit-stack-sizes" cargo build --release
readelf -x .stack_sizes target/release/prog
cargo call-stack --target x86_64-unknown-linux-gnu
ait --entry=main --stack --report out/ait/prog.rpt out/bin/prog
./qcc --stack-analyzer --stack-size 8388608 prog.c -o prog.s
```

---

## 11. `STACK-BOUNDED` manifest schema (P3.5; expanded)

The manifest is a deterministic record checked against the build; output, not a proof. The
current [`STACK-BOUNDED.md`](STACK-BOUNDED.md) is a hand-authored design-stage partial
manifest (`manifest_version: 0`), not this generated output; it must not be presented as
build evidence. Proposed schema (JSON canonical, sorted keys, integers in hex where byte
counts):

```
manifest_version: 1
build: { rattle_commit, antt_commit, target: x86_64-linux, opt_level: "dev|o3|baseline",
         features, whole_program, config_hash,
         runtime_config: { main_stack_budget, main_runtime_reserve, stack_size,
         thread_overhead, table_space, uses_avx512 } }
binary: { sha256, size, entry, elf_flags, text_hash, rodata_hash,
          pie: true, interpreter: false, writable_text: false,
          relocations_classified: true, no_code_relocs: true|false,
          ifunc_present: true|false }
claim: { canonical_claim_hash, total, may_panic, detaches, limit_present }
budget: { B_root, B_min, E_rt, E_rt_status: "measured|asserted_check", E_sig,
          E_sig_scope: "depth_times_frame|no_handlers",
          default_policy: "B_root = rlimit - E_rt - E_sig (proposed)" }
E_rt_components: { reserve_bytes: 4112,
                   entry_bytes: 16,   -- includes thunk 8 + call return 8; do not add 8 again
                   runtime_helpers_max, startall_frames, make_tables_frames,
                   fill_in_pointers_frames, rt_sigaction_frames,
                   ctor_bytes, tls_bytes,
                   bytes_above_path: 9216,  -- above verified main entry; NOT in below-entry threshold
                   room_algebra: "option_A: S0 - r15 >= B_root + ENTRY_BYTES + E_sig; option_B: S0 - C >= B_root + reserve + ENTRY_BYTES + E_sig" }
table: { phi_hash, function_count, phi_values_sorted: [[fn_id, bytes], ...],
         reachability_set_hash, table_agree: true }
certificate: { format_version, sha256, analyzer_sha256, checker_sha256,
               checker_kind: "relation|executable", dec_instance: true|false,
               checker_verdict: "valid", per_function_entries, indirect_sites,
               probe_sites, tls_sites, dynamic_stack_sites, probe_obligation:
               "in_span_plus_precheck_window" }
proof: { stack_judgment: "symbolic_proved|toy_partial", proof_manifest_sha256, axioms: [],
         new_trusted_primitives: [], side_condition_hash, side_conditions_ok: true,
         side_condition_scope: "forall x satisfying requires",
         has_res_status: "unproved|proved", keep_b_link: true|false,
         trusted_base_manifest_sha256 }
calls: { syscall_table_sha256, syscalls_needed: [...], runtime_calls: [...],
         handshake_calls: ["sysinfo", "getrlimit", "rt_sigprocmask(arg0=3)",
         "rt_sigaction", "exit_group"], new_syscalls: [],
         excluded_calls: ["prlimit64", "clone", "fork", "execve", "sigaltstack",
         "mprotect_on_own_stack", "mmap_growsdown"], seccomp_notes }
residual_channels: [
  { kind: "stack_overflow", status: "DEFINED_NOT_LINKED|OPEN_PENDING_HAS_RES|CLOSED_BY_THEOREM",
    blocks_progress: "pending_has_res|false", note: "Keep_B forbids; has_res proved for K_toy only; arbitrary-K HasRes/L1.sound/L3 open at M1" },
  { kind: "heap_overflow", status: "OPEN", blocks_progress: true, note: "P3.2" },
  { kind: "table_overflow", status: "OPEN", blocks_progress: true, note: "generic/witness tables" },
  { kind: "type_overflow", status: "OPEN", blocks_progress: true, note: "layout/type depth" },
  { kind: "user_abort", status: "OPEN_WHEN_MAY_PANIC", blocks_progress: "depends_on_claim" },
  { kind: "external_fatal_signal", status: "MEETSCLAIM_ONLY", blocks_progress: false },
  { kind: "thread_spawn", status: "OUT_OF_SCOPE", blocks_progress: "if reachable" },
  { kind: "foreign_code", status: "OUT_OF_SCOPE", blocks_progress: "if reachable", note: "P3.3" }
]
assumptions: [ { id: "L11.vdsoStack.model", source: "CLAIM.md L11/Settings", value: 256 },
               { id: "L11.vdsoStack.compiler_assumption", source: "DETAILS.md:46", value: 4088,
                 covered_by: "reserve 4112 (pre-main); user-code clock_gettime charge 4096 pseudo-frame or route through reserve" },
               { id: "L12.handler_stacks_not_strictly_checked", source: "CLAIM.md:261" },
               { id: "L13.stack_limit", source: "CLAIM.md:264", ... },
               { id: "L18.growth", ... },
               { id: "L20.program_duties", ... },
               { id: "probe_obligation", source: "RQ1 L2", checked: true,
                 shape: "in_span_access + precheck_window_le_reserve_or_test_first" },
               { id: "probe_contract", source: "RQ1 M21/R3-04", checked: true|false },
               { id: "no_code_relocs", source: "RQ1 L2/R3-07", checked: true|false },
               { id: "memory_premise", source: "RQ1 E7/R3-01", checked_by_handshake: false },
               { id: "signal_regime", source: "RQ1 E11/R3-05" },
               { id: "no_spawn", source: "RQ1 E25 + NoSpawn(p,K)/R3-06", checked: true },
               { id: "u64_well_formed", source: "RQ1 E24/R3-08", expr: "B_root + E_rt + E_sig < 2^64", checked: true },
               ... ]
handshake: { mechanism: "claimed_room_check_after_claim_stack_before_main",
             status: "proposed_not_implemented",
             min_claimed_room_expr: "B_root + E_rt + E_sig",
             reserve_bytes: 4112, entry_bytes: 16, bytes_above_path: 9216,
             room_algebra: { option_A: "S0 - r15 >= B_root + ENTRY_BYTES + E_sig",
                             option_B: "S0 - C >= B_root + reserve + ENTRY_BYTES + E_sig",
                             equivalent: true, reserve_counted_once: true,
                             entry_bytes_includes_thunk_and_return: true },
             effective_room_check_after_claim_stack: true,
             check_before_run_main: true,
             memory_check: false,
             memory_premise: "E7 environment premise; handshake checks limit/claimed span only",
             vdso_pre_main_covered_by_reserve: true,
             vdso_user_code_charge: "4096_pseudo_frame_at_clock_gettime_or_route_through_reserve",
             outcome_on_failure: "H_fail_exit_excluded_from_claim",
             failure_marker: "stderr_marker_or_always_clause_not_reserved_status",
             handshake_refusal_excluded_from_claim: true,
             handshake_code: "Handshake_code(E,B) obligation",
             handshake_ok: "Handshake_ok launch host world B premise",
             new_syscalls: [] }
reproduce: { command_hash, env_allowlist, seeds, outputs_sha256 }
```

**Manifest rules.**
- Two clean rebuilds on same machine produce byte-identical manifests (no `timing` section;
  E4' timing kept outside `STACK-BOUNDED`); hashes computed over final bytes, not
  intermediate terms.
- Any change to syscall table, certificate, checker, runtime preamble, `phi`, side-condition
  proof, or claim changes manifest hash chain (binary → cert → φ → symbolic proof → side
  conditions → manifest).
- Residual-channel list complete w.r.t. five `AbortKind`s + `spawn` + external fatal signals
  + foreign code; `stack_overflow` status must not be `CLOSED_BY_THEOREM` while `has_res`/
  L1.sound/L3 are open; at M1 use `DEFINED_NOT_LINKED`/`OPEN_PENDING_HAS_RES`; each remaining
  channel marked `blocks_progress` when it can still satisfy `ensures`; an entry with
  `blocks_progress: true`/`depends_on_claim` blocks a `total` non-vacuity claim for a program
  that can reach it (`NoResidualAbort(K,p)` required).
- `handshake_calls` lists calls already used by startup/`claim_stack`; new check adds
  `new_syscalls: []`; if free-memory/cgroup check is added, manifest must record new syscalls
  and remove `[]`.
- `E_rt_components` record measured values; `reserve` counted once; `ENTRY_BYTES = 16`
  includes thunk 8 + return 8; `BYTES_ABOVE_PATH` noted as above-entry only, not added to
  below-entry threshold; default policy recorded and must make `ulimit -s 8192` default build
  pass (H-1).
- `room_algebra` must be one of Option A/B; manifest fails validation if both `room = S0 −
  r15` and `E_rt = reserve + 16` appear (double count).
- `binary.no_code_relocs` true or relocation classification recorded; `ifunc_present` must be
  false for accepted images (or rejected).
- Unknown fields reject parsing; schema version checked by harness.
- The `STACK-BOUNDED` report is generated from manifest + checker verdict; signed by its
  hash only (no keys). Paper artifact includes manifest and commands regenerating it.

---

## 12. Evaluation matrix summary and stop/go triggers

### 12.1 Matrix (summary)

| ID | Unit | Primary metric | Artifact |
|---|---|---|---|
| E1' | total functions, frozen corpus | budgets & auto/hand split, reject classes, `B_min` | `e1_coverage.csv`, cycle report |
| E2' | vacuous + legit corpus | vacuous lost vs retained; `FR-A`/`FR-B` | `e2_teeth.csv`, baseline `pre_res` verdicts |
| E3' | generated programs + cert mutants | max observed/φ; max `HWM_res/B`; mutation kill rate | `e3_fuzz.json`, mutant log |
| E4' | whole build | annotations; verify/analyzer/runtime times; `.text` delta | `e4_cost.csv` |
| E5' | failure cases | cycle/measure/deficit in message; time-to-localize; κ | `e5_messages/`, `e5_readers.csv` |
| E6' | program × Dev/`-O3`/`--baseline`/`-O3 --whole-program` | 100% cert validation; symbolic proof unchanged; Side recheck | `e6_configs.csv`, `phi_hash` per config |
| E7' | adversarial images/certs | unsound accepts = 0; rejection reasons | `e7_adversarial/` |
| E8' | executed programs | certified bound / observed max; `R_local` | `e8_precision.csv` |
| E9' | indirect call sites | `|T|`, inflation, programs over budget, closure | `e9_dispatch.csv` |
| E10' | contracts/call sites | added lines, ripple, obligations auto/hand | `e10_interface.csv` |
| E11' | handshake + checker attacks | 24/24 expected; 0 bypass; TOCTOU window | `e11_expected.tsv`, `e11_results.tsv` |
| E12' | build | manifest byte-identical rep; residual ledger complete | `STACK-BOUNDED.json`, `repro.sha256` |
| P3.5 | build | manifest schema/hash chain | `STACK-BOUNDED.json` |

### 12.2 Rescope triggers

| Trigger | Observation | Rescope |
|---|---|---|
| **R1** | `has_res`/restricted S1 not green by the time real checker exists (evaluation stage M2; killgate M4–M5) | Drop "verified logic" claim; publish L2 certificate + runtime handshake as design/engineering result; keep toy as shape evidence |
| **R2** | Checker implemented but not proved (`V` validator, not theorem) | Call it "validated checker", not "verified checker"; claim becomes "certificate + runtime", not "end-to-end verified" |
| **R3** | E2' rejects <100% of `W-frame`/`W-rec` at 8 MiB or <90% of stack-class `W-*` | Escape hatch not closed for tested fragment; rescope to stack safety for sub-fragment and list survivors |
| **R4** | E9' <50% of real programs with indirect sites fit 8 MiB | Drop "real programs" claim; focus on embedded/microbenchmarks; report indirect-set blowup |
| **R5** | E8' median `R_tight > 20×` | Claim "safety, not tightness"; add headroom section; do not claim practical budgets. 10–20× median is reported precision limitation (G2 fails its ≤10× target) but does not by itself force safety-only |
| **R6** | E6' symbolic proof reuse <100% | Weaken D5: report per-config proof cost; "one symbolic proof, per-image certificate" selling point false as stated |
| **R7** | E10' ripple >5 callers/change | Drop generic/trait claims; restrict to monomorphic code; report ripple |
| **R8** | E1' auto inference <30% of functions | Weaken "automatic"; report annotation burden; usability claim becomes semi-automatic |
| **R9** | E11' finds handshake bypass or checker false accept | **Stop the paper.** Fix bug; re-run E11'; no submission until 0. Only trigger that blocks everything else |
| **R10** | E12' not reproducible (non-deterministic φ/cert) | Artifact-only; fix determinism before any timing/precision claim |

**What is worth running at each stage.** M1: only toy-shape experiments (E4' toy, E3' toy
mutation replay, E11' tabletop); E1'/E2'/E8'/E9' on toy are category errors. M2: E3', E7',
E11' priority (soundness/security cannot be repaired by better benchmark); E6' micro and E8'
micro cheap. M3: E1', E2', E5', E9', E10' (usability/coverage; exposure-sensitive). Paper:
E12' only after G3.

**What would falsify the paper's thesis (concrete falsifiers):**
1. A valid certificate + handshake program crashes with stack fault on valid input
   (E3'/E8'/E11') — stop.
2. Checker accepts cert with missing target and program later crashes (E3'/E7' C-2/A7) —
   `L2.dyn`/`Cover` false.
3. Handshake passes when effective room `< B` (E11' H-1/H-2/H-3) — `L3.handshake`/
   `Handshake_code` false.
4. `B_min < HWM_res` for any input on same image (E8') — `Side`/`φ`/model false.
5. A `W-*` program retains `total` at 8 MiB (E2') — escape hatch not closed for that class.
6. A real program accepted at 8 MiB has `HWM_res > 8 MiB` on valid input (E8'/E9') — `φ`
   under-approximates; cert unsound.
7. aiT finds bound smaller than `B_min` by >2× on non-recursive program (E8' baseline) —
   RQ1 imprecise, not unsound; tightness claim weak.
8. `-fstack-usage` reports `static` frame larger than `φ` for function with no dynamic
   allocation (E8' baseline) — analyzer under-approximates; investigate (`dynamic`/`bounded`
   not comparable; do not use for this falsifier).
9. Certificate from `-O3` accepted on `Dev` image (E6') — cert not bound to final bytes.
10. Manifest changes on clean rebuild (E12') — non-determinism; artifact claim fails.

If none of 1–10 occurs, paper can claim the conjunction for the tested fragment; if any
occurs, report it, do not hide.

---

## 13. Threats to validity

- Corpus small and selected from Rattle tests/examples; results not a benchmark of all
  Rust-like code; E9'/E10' most exposure-sensitive; authored programs labelled `A`.
- Baseline verdicts for `C-vacuous` require pre-`⊢_res` verifier at same commit; later commits
  may change syntax; pin commit and ship baseline binary hashes. Rename pre-`⊢_res` verifier
  `pre_res` to avoid collision with `--baseline` codegen flag.
- Empirical stack depth (E8') observes chosen inputs only; lower bound on real maxima, so
  `observed ≤ φ` is consistency check, not proof `φ` is achieved; worst-input search is
  heuristic (1 CPU-hour) and may miss worst case.
- E5' reader timings small uncontrolled sample (`n=8`); label as such; no CI claim.
- `W-heap`, `R-heap`, `R-table`, `R-type`, `R-panic` are residual, not RQ1 successes; a
  reader who suppresses residual ledger must not read E2' headline as "all vacuity removed".
- No paper evaluation results exist (only the labelled dry-run harness at `prototype/eval/`);
  M1 not green; toy numbers/thresholds are toy-only; no claim of real bound or evaluation.
- Baseline availability: aiT may be unavailable/unlicensed or fail on static-pie images;
  CompCert/QCC/SAC may need source transliteration; report `unable` honestly; no simulated
  results.
- `φ` hand audit is small (`n=30`), manual, subject to reviewer disagreement; calibration
  and pre-freeze mitigate.
- Trust assumptions (model, kernel, signals, memory, no debugger/foreign code) are outside
  evaluation; E11' tests some assumptions but not proofs; new axiom/trusted primitive is
  SC-5 failure.

---

## 14. M1 dry-run protocol (no paper results)

The toy can validate the *harness shape*, not evaluation claims. Run exactly this and label
every output `dry-run`:

| Step | Command / input | Expected | What it validates |
|---|---|---|---|
| 1. AnTT check | `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src` (`STACK-BOUNDED.md`; safe wrapper defaults to an 18 GiB Job Object cap) | `RattleStack`: 41 modules, **1915 declarations admitted**, 0 rejected, 0 holes; 229 dependency modules; per-module `Allow` 6, `Check` 111, `ConcreteT1` 87, `H1Link` 39, `H1StepMatch` 9, `H1StepSound` 6, `HasRes` 90, `InToyFix` 62, `KeepBE` 89, `L2Sim` 54, `L2SimBridge` 8, `L2SimBudget` 2, `L2SimHalting` 17, `L2SimInhabit` 47, `L2SimValidR` 1, `L2SimValidRLeaf` 1, `L3` 50, `L3Closure` 54, `LeafClose` 80, `LeafK` 26, `Lib` 0, `P03Concrete` 96, `PortR` 171, `PortR2` 124, `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5, `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18, `Term` 75, `Theorem1` 16, `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92, `Witness` 57 (2026-12-30 status at HEAD `e54370b`, library commit `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 on `0773c1c` docs on `393189d` on `2f972ab` (trim imports, 0 warnings) on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605`; 0 warnings, peak 18431.2 MB at the 18.0 GB cap; docs/artifact at `e54370b`; 2026-12-30 `sw-lemmas` additions `L2SimBridge` 8, `H1Link` 37 → 1909; `sw-lemmas2` additions `H1Link` 38, `H1StepSound` 4 → 1912; `sw-lemmas3` additions `H1Link` 39, `H1StepSound` 6 → 1915; 2026-12-29 additions `L3Closure` 54, `LeafK` 26, `H1Link` 36, `Term` pub marks, `P03Concrete` 96, `L2SimBridge` 6 + visibility-only `pub` marks; not an evaluation result) | Proof artifact checks; timing harness records stable declaration count |
| 2. Toy positives | P0–P3 (`Toy.antt`) | P0/P1/P3 universal over `ToyArgs` at 96/112/104; P2 per-`x` at `64+(x+1)·32` and universal at 8256; `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B`; all derive | `ResProof`/`Admitted` path and threshold reporting |
| 3. Toy negatives | `N1_rejected`, `drop_rejected`, `jump_probe_rejected_d`, `jump_valid_rejected_all`, stored `no_P0_at_64`/`no_P2_at_96`/`no_P0_at_95`/`no_P1_at_111`/`no_P3_at_103`/`no_P2_x1_at_96`, `no_gaps_desc`; `fixtValid` accepts | All reject (`¬ Valid`/`¬ ResProof`) or accept (`fixtValid` is `Valid` proof fixture); `has_res` is proved for `K_toy` (`HasRes.antt`/`PortR.antt`) and for every `K` with `KZeroOK K` in `ResK.antt`, with unrestricted arbitrary-K `HasResR` refuted at the leaf (`hasresR_leaf_K_bad_false`) | Rejection/acceptance harness and reason codes; do not claim decidable `check` or arbitrary-`K` `has_res` |
| 4. Toy mutation | 20 operators on `fixtCert`/`certN1`; applicable subset; 6 functions | Every non-equivalent mutant rejects; equivalent mutants classified | Mutation script and equivalence filter on finite object |
| 5. E11' tabletop | 10 H cases mapped to corrected `runtime-notes` algebra (`Option A/B`, `room_after_claim`, probe/move-first window, vDSO user-code charge, `E_rt` measurement); documentary-only report `research/e11-tabletop-2026-12-26.md` exists; `E11-TABLETOP` stays blocked | Each marked `has code`/`no code`; no execution claim | Handshake test plan without pretending preamble exists |
| 6. Freeze | `preregistration.md`, `golden/pass_fail.tsv`, `out/programs.csv` schema | SHA-256 recorded; predicates only | Artifact reproducibility contract |

Existing dry-run artifacts implement the protocol shape and are labelled `dry-run`:
`prototype/eval/` (125 rows: 69 pass, 0 fail, 56 blocked; deterministic manifest; parses
captured 753/15 log; never invokes `antt`; harness-shape checks only, **not paper results**),
`prototype/budget/` (27/27 tests), `prototype/cert-checker/` (**838/838 tests, no skips**; Python reference
model, not the proved checker; 2026-12-30 round 10 + red-team round 10 + round 10b + round 10c + round 10d: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9; +15 `tests/test_redteam_round10b.py` 4 soundness bug classes fixed; +18 `tests/test_redteam_round10c.py` 4 soundness bug classes fixed (xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation); +32 `tests/test_redteam_round10d.py` 8 finding groups fixed, 3 stale expectations updated; 2026-12-29 round 7 + red-team + round 8: constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32, real-ELF RELRO/dynamic/symbol shapes +38, hardening folded const-index restore + component-wise rbp widening + manifest/CODES audit +30, E7 prep `scripts/e7_real_elf_prepare.sh` + `backend_forms_pie` fixture +9; 2026-12-27 round 6: sound intra-block constant propagation, 32 new tests in `tests/test_index_constprop.py` — decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only; 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`; 2026-12-27 round 5: 8 new tests — 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`: 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit zero-extension store rejects `access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes kill and reject `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack with escape tracking preserved while provenance index still rejects `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11 (`const_index_fold` @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), TEXT_SPAN 0x800, elf sha256 `48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids 0..11; limits: constants only from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets; 2026-12-27 round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py` — `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses` with kill/clear rules, `_s64`-reduced folding of `c*scale` into exact stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`; limits: full-width immediate movs only per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets; 2026-12-27 round 3 hardening: 13 tests in `tests/test_hardening_round3.py` — fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found; 2026-12-27 round 2: P2 window transient call dip, `0F AE E8/F0/F8` fences + `0F AE /7` clflush, 12-function ELF fixture + probes mir 12..18, 22 tests in `tests/test_forms_round2.py`; 2026-12-27 widening/forms round: bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`, indexed operand metadata with `indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py`; 2026-12-27 tooling round `certcheck/tooling.py`, `certcheck/emit_cli.py`, 20 tests in `tests/test_tooling.py`, deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`; hardened 2026-12-26: explicit Leave C9 semantics, RIP-relative/absolute non-branch memory metadata, push/pop r/m64 memory forms), `prototype/manifest/` (sample only) and `artifact/` (refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, zero warnings, peak 18431.2 MB, 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`); earlier twenty-fourth pass 1915/41 806 cert tests 280 entries; earlier twentieth pass 1915/41 708 cert tests 265 entries; earlier nineteenth pass `M1-toy-partial-1906`, 263 entries; earlier sixteenth pass `M1-toy-partial-1887`, 424 cert tests, 227 entries; earlier fifteenth pass `M1-toy-partial-1887`, 392 cert tests, 224 entries; earlier fourteenth pass `M1-toy-partial-1887`, 384 cert tests, 222 entries; earlier thirteenth pass `M1-toy-partial-1887`, 348 cert tests, 218 entries; earlier tenth pass `M1-toy-partial-1876`, 313 cert tests, 209 entries; earlier ninth pass `M1-toy-partial-1851`, 268 cert tests, 204 entries; earlier eighth pass `M1-toy-partial-1851`, 248 cert tests, 193 entries; seventh pass `M1-toy-partial-1851`, 218 cert tests, 190 entries; sixth pass `M1-toy-partial-1851`, 195 cert tests, 187 entries; 1806/32 `M1-toy-partial-1806`, 160 entries, and 1803/31 `M1-toy-partial-1803`, 157 entries).

Do **not** run E1'/E2'/E8'/E9' on toy (no ELF, no codegen, 6 functions); percentages would
be category error. Do not put M1 toy numbers in paper evaluation table; keep in clearly
labelled `dry-run/` directory. M1 is not green: step 1 checks proof artifact only;
arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption (`ResK` proves
`has_res_K`/`HasResR_K` under `KZeroOK` and refutes unrestricted arbitrary-K `HasResR` at
the leaf), arbitrary-program `L3ModelL3R`/`HypToyL3R` (refuted at the
leaf by `L3Closure`; unrestricted legacy `L3ModelL3` at the leaf not refuted), old
`codeP0`–`codeP3` inhabitants (P0 blocked by `P03Concrete`; P1–P3 blockers documented; new
non-empty-argument `puInToy` supplied; P0–P3 threshold realizations unachieved),
the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled flat/tree
simulation (`L2SimHalting` 17 proves the non-degenerate halting `l2simHalting`),
`NotStackExhaustStep`, executable/MIR
correspondence, the remaining H1 residuals (cell-level iff/countermodel for the old restore —
blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in
`research/h1-link-2026-12-25.md` — and concrete-state `AllowSound` (specific carrier state `g`)
threading (`StepMatchPossible`/`StepBMatchPossible` are proved in `H1StepMatch` 9;
model-level `AllowSoundSt` is threaded through both by `H1StepSound` 6;
call/return semantics are `CtxPossible_call`/`CtxPossible_return`; `H1Link.antt` 34 at `f529373` (33 at `76e1a9f`; adds `AllowSoundSt_used`, with `AllowSoundSt_of_credit` reverted at 18431.5–18431.9 MB allocation failure),
adds concrete carrier `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves,
`AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and the
`Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level stack-credit link
from `Allow modelT n` to `StackThread.used`/`B`; `ResourcesInst` constructs the concrete
`Resources`/`Table` model instance and instantiates
`allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32
moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`,
`leaf_keep_R_model`, `has_res_model`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)) and the restricted S1
hypotheses remain open before G0 can pass (`LeafClose` closes `NoResidualAbort K_toy leafProgram`
and proves the fully closed leaf theorem; `L3Closure` refutes `HypToyL3R`/`HypL3R` and
`L3ModelL3R` at the leaf and inhabits `LeafHypPointed`/`T1CoreR`/`SequentialSubset
leafProgram`/`MeetsClaim_φ` at the leaf; legacy `InToy` is proved uninhabited).

---

## Appendix A — Mutation operators (20)

Each operator changes one certificate field; mutant classified `equivalent`/`non-equivalent`
by independent pre-registered script before scoring.

1. `φ(f) += 1` (loose).
2. `φ(f) -= 1` (under-approx; must reject).
3. `φ(f) = 0` (under-approx).
4. `δ(f, pc) = none` for reachable PC.
5. `δ(f, pc) = some (d+1)` for straight-line PC.
6. `δ(f, pc) = some (d-1)` where `d > 0`.
7. Remove first `touch` of probe sequence.
8. Remove last `touch`.
9. Change probe depth `k` to `k+1`.
10. Move probe after `sub`.
11. Remove target from `targets(f, pc)`.
12. Add unreachable target to `targets(f, pc)`.
13. Swap two targets.
14. Change target `FunctionId` to nonexistent id.
15. Remove function entry from cert.
16. Duplicate function entry.
17. Change return offset to nonzero.
18. Change call-site interval to non-singleton.
19. Change `φ` hash/table link (stale `TableAgree`).
20. Change certificate format version.

## Appendix B — Failure-class taxonomy

Use these codes in E5' and E7'; do not invent codes at reporting time.

| Code | Meaning | Stage |
|---|---|---|
| `measure` | Missing/ill-founded termination measure; not a budget failure | Logic (`Measure`) |
| `side_symbolic` | `Side(w,B,params)` fails; budget deficit in symbols | Logic |
| `side_concrete` | `Side(φ,B,params)` fails for image; budget rejection, not logic failure | Build/codegen |
| `unsupported_indirect` | Indirect dispatch target set cannot be closed | Logic/codegen |
| `unsupported_dynamic` | `for_scope`/`allocate_stack`/TLS not covered | Logic |
| `unsupported_tables` | `for_tables`/witness table overflow residual | Logic |
| `frontend` | P0 syntax/elaboration not canonical | Frontend |
| `missing_proof` | No derivation/annotation | Proof |
| `probe` | Probe/move-first obligation missing or window > reserve | Checker (`L2.probe`) |
| `decode` | Bytes do not decode to model instruction | Checker (`L2.decode`) |
| `interval` | Per-PC `rsp` interval inconsistent | Checker (`L2.rsp`) |
| `frame_bound` | Access outside `φ(f)` | Checker (`L2.abi`) |
| `target_closure` | Runtime target outside `ρ` | Checker (`L2.dyn`) |
| `table_agree` | `φ` and `w` disagree on reachable id | Build (`TableAgree`) |
| `hash_mismatch` | Cert/binary/`φ` hash does not match | Checker |
| `malformed` | Truncated/reordered/duplicated input | Checker |
| `resource_limit` | Cert exceeds checker step/time bound | Checker |
| `handshake` | Effective room after `claim_stack` `< B + E_rt + E_sig`; report Option A/B fields | Runtime (`L3.handshake`) |
| `residual` | Heap/table/type/user abort; not a stack success | Manifest |

## Appendix C — Per-program record template

```
program_id, kind (existing|authored|micro|adversarial), source_sha256, build_recipe_sha256,
rattle_commit, antt_commit, config (dev|o3|baseline|o3-wp), features (recursion|indirect|dyn|
generic|tls|scope|drop|signal|vdso|asm), loc, modules,
claim (total|never_panics|ensures|always|detaches|limit), B_root, B_min, E_rt, E_sig,
phi_hash, phi_count, cert_sha256, cert_verdict, checker_verdict,
proof_verdict_pre_res, proof_verdict_res, budget_auto (inferred|annotated|hand|rejected),
hwm_res_max, hwm_touch_max, inputs_sha256, runtime_seconds, analyzer_seconds,
checker_seconds, notes
```

Row is machine-generated; `notes` is only human text; any empty required field fails E12'.

---

*Prepared 2026-12-23; reaffirmed 2026-12-30 (twenty-fifth pass) at the 1915/41 state (HEAD `e54370b`, library commit `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3, cert-checker 838/838, artifact `M1-toy-partial-1915` 282 checksums now including `docs-806`, `sw-lemmas3` and `redteam-round10d`; 283 after `docs-838`). This is a design
document, not a result; every number marked envelope or threshold must be replaced by a
measured value before entering the paper. No paper evaluation has been run (only the
labelled dry-run harness); M1 is not green.*
