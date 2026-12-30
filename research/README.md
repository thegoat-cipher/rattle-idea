# Research expansion — 2026-12-22

Previous status (2026-12-29, batch 9 final / nineteenth pass, HEAD `393189d`): the toy library is unchanged and green at **1906 declarations in 41 modules** (0 rejected, 0 holes, 229 dependency modules elaborated, **0 warnings**, canonical wrapper check on `rattle-src` exit 0, peak process/job **18431.5 MB** at the 18.0 GB cap; `Lib.antt` still 40 `pub mod` exports + `Lib` = 41 modules; per-module `Allow` 6, `Check` 111, `ConcreteT1` 87, `H1Link` 36, `H1StepMatch` 9, `H1StepSound` 2, `HasRes` 90, `InToyFix` 62, `KeepBE` 89, `L2Sim` 54, `L2SimBridge` 6, `L2SimBudget` 2, `L2SimHalting` 17, `L2SimInhabit` 47, `L2SimValidR` 1, `L2SimValidRLeaf` 1, `L3` 50, `L3Closure` 54, `LeafClose` 80, `LeafK` 26, `Lib` 0, `P03Concrete` 96, `PortR` 171, `PortR2` 124, `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5, `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18, `Term` 75, `Theorem1` 16, `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92, `Witness` 57; sum 1906). New since the `docs-1906` reconciliation at HEAD `393189d`: red-team round 8 (`redteam-round8-2026-12-29.md`, +25 `tests/test_redteam_round8.py`) rejects register-bit-offset memory BT/BTS/BTC (`0F A3/AB/BB` mod!=3) as `unsupported_operand` (actual address base+disp+(offset/width)*width) while imm8 `0F BA` stays CPU-verified sound; OtherRbpWrite memory metadata is preserved and checked in decoder/checker/analyzer for rbp-destination loads/rmw/VEX/round-8 forms (`mov rbp,[mem]`, cmovcc/imul/bsf/bsr/movzx/movsx/movsxd/mov bpl/xchg/xadd/VEX); VEX `mulx` rbp/rsp destinations preserve `extra_writes`; static ET_EXEC + E7 script (`checker-elf-exec-2026-12-29.md`, +12 `tests/test_elf_exec_static.py`) accepts strict static non-PIE ET_EXEC only when no PT_INTERP, no PT_DYNAMIC, and `e_entry` lies inside executable PT_LOAD file bytes (ET_DYN policy and structural rejects unchanged), and `scripts/e7_real_elf_prepare.sh` static-only policy (preferred `-fPIE -pie -static-pie`, fallback `-fno-pie -no-pie -static`, else exit 2 with static-ELF failure; deterministic job/emit/verify/verify-manifest/cmp flow unchanged; static-tested only, host still has no WSL distro/gcc/nm); round 9 decoder SSE coverage (`checker-round9-2026-12-29.md`, `checker-round9-decoder-2026-12-29.md`, +19 `tests/test_round9_decoder.py`) adds legacy non-VEX read-class or XMM-only forms: packed float arithmetic `0F 58/59/5C/5E/51` bare(ps)/66(pd) width 16, converts `0F 5A` bare cvtps2pd width 8 / `66` cvtpd2ps width 16 (F2/F3 scalar unchanged 8/4), packed logical `0F 54/55/56/57` bare/66 and `66 0F DB/DF/EB/EF` pand/pandn/por/pxor (bare MMX rejected), `0F 2F`/`66 0F 2F` comiss/comisd width 4/8 with existing `0F 2E`, F2/F3 `0F 2D` rounded float->GPR merged with existing `0F 2C` path (GPR dest kill, rsp NonConstRsp, rbp OtherRbpWrite, read width 8/4); limits: no XMM state tracking, no packed-int arithmetic/shuffles/movlps/movhps/streaming stores, MMX/x87 still rejected; red-team round 9 (`redteam-round9-2026-12-29.md`, +18 `tests/test_redteam_round9.py`, final 708) fixes two analyzer/provenance soundness bugs: `Instr.raw_load` restricts RIP-relative pointer provenance to plain 64-bit mov loads (transformed RIP loads F2/F3 0F 2C/2D, popcnt family, crc32, movbe, narrower loads kill provenance) and analyzer `prov` is popped via shared `_written_gprs` every instruction (GPR writes kill stale provenance); ET_EXEC/SSE adversarial audit found no unsound accepts; open notes: checker-side register-indirect targets remain an L2 obligation (hand-written cert can claim target lists; baseline contract), section-header SHT_RELA/IRELATIVE on ET_EXEC unparsed/documented residual, ET_EXEC entry unaligned/last-byte policy allowed but analysis requires decodable regions, script untested on Linux; fixtures unchanged (rattle elf `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8` plan `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`, 15 funcs mir 0..14 + 9 probes 15..23, text span 0xA00; backend elf `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558` plan `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`). Cert-checker **708/708 tests, OK, no skips** (pure Python reference model; 424 baseline + 9 E7 (`tests/test_e7_backend_forms.py`, 433) + 32 constprop round 7 + 38 real-ELF shapes + 30 hardening round 7 = 533; + 19 red-team constprop + 29 red-team ELF = 581; + 22 constprop round 8 + 21 decoder round 8 + 10 fuzz round 8 = 634; + 25 red-team round 8 = 659; + 12 `tests/test_elf_exec_static.py` + 19 `tests/test_round9_decoder.py` = 690; + 18 `tests/test_redteam_round9.py` = 708; `tests/test_certcheck.py` unchanged sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`). Eval: 125 rows = 69 pass / 0 fail / 56 blocked; `run_eval.py` E7-SUITE expects `Ran 708 tests, OK (exit 0)` and `n == 708`, inputs `tests_sha256=1ea045d8b83c`; results.json sha256 `33f7acf2acf86fa249cf8284943a7d4c88f534e2091478201017f91774afa55a`, manifest.json sha256 `660751a5db0174f60142061745fc34c66a31ac978224d3b22b50d2ce621c168b`, manifest.yaml sha256 `b8121e3f17172a445eb3a31c60324b0da816b3ff7602e08c2dc7740168fa927c`; budget 27/27. Artifact refreshed to `M1-toy-partial-1906` (41 modules / 1906 declarations, 708 cert tests, **262 checksum entries before `research/docs-1906-round9-2026-12-29.md`, 263 after**, `RESULT: PASS`). Reports: `leafk2-2026-12-29.md`, `h1link2-2026-12-29.md`, `aux-p2-2026-12-29.md`, `p03-realizability-2026-12-29.md`, `l2sim4-2026-12-29.md`, `proof6-2026-12-29.md`, `checker-round7-2026-12-29.md`, `redteam-constprop-2026-12-29.md`, `redteam-elf-2026-12-29.md`, `checker-round8-2026-12-29.md`, `checker-e7-prep-2026-12-29.md`, `docs-1906-2026-12-29.md`, `redteam-round8-2026-12-29.md`, `checker-elf-exec-2026-12-29.md`, `checker-round9-2026-12-29.md`, `checker-round9-decoder-2026-12-29.md`, `redteam-round9-2026-12-29.md`, `docs-1906-round9-2026-12-29.md`; see the last section, **2026-12-29 batch 9 final (round 9; 1906 declarations, cert-checker 708, artifact 263 checksums)**, for the latest reports and artifact state.

Current status (2026-12-30, batch 13 / twenty-fifth pass, HEAD `e54370b`): the toy library is green at **1915 declarations in 41 modules**  (0 rejected, 0 holes, 229 dependency modules elaborated, **0 warnings**, canonical wrapper check on `rattle-src` exit 0, peak process/job **18431.2 MB** at the 18.0 GB cap; `Lib.antt` still 40 `pub mod` exports + `Lib` = 41 modules; per-module counts as in the previous line except `H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8; sum 1915). New since the 1906 state: `sw-lemmas-2026-12-30.md` adds 3 public declarations (one per check): `L2SimBridge.callFitsState_calls` and `L2SimBridge.callFitsState_calls_of_le` (canonical direct call-step `CallFitsState` iff the stack-credit guard `st.used + w callee.id <= B`) and `H1Link.AllowSoundSt_credit` (projects `(n : N) x (st.used + n === B)` out of `AllowSoundSt`) → 1909; then `sw-lemmas2-2026-12-30.md` adds 3 more public declarations → 1912 (`H1Link` 37 -> 38 `AllowSoundSt_used_credit`; `H1StepSound` 2 -> 4 `stepMatch_AllowSoundSt_credit`, `stepBMatch_AllowSoundSt_credit`); then `sw-lemmas3-2026-12-30.md` adds 3 more public declarations → 1915 (`H1Link` 38 -> 39 `AllowSoundSt_calls_credit`; `H1StepSound` 4 -> 6 `stepMatch_used_le`, `stepBMatch_used_le`); cert-checker **838/838** (round 10: `checker-round10-2026-12-30.md`, 43 new tests in `tests/test_round10_decoder.py`: rol/ror constprop incl. by-CL, F7 /4-/7 32/64-bit one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode and `66 0F 71-73` imm8 shift groups; red-team round 10: `redteam-round10-2026-12-30.md` + `integrate4-round10-2026-12-30.md`, 9 soundness bug classes fixed, 22 new tests in `tests/test_redteam_round10.py`; red-team round 10b: `redteam-round10b-2026-12-30.md`, 4 more bug classes fixed, 15 new tests in `tests/test_redteam_round10b.py`; red-team round 10c: `redteam-round10c-2026-12-30.md`, 4 more bug classes fixed (xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation), 18 new tests in `tests/test_redteam_round10c.py`; red-team round 10d: `redteam-round10d-2026-12-30.md`, 8 finding groups fixed (atomic ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched `mov rsp,reg` restore depth; dropped rbp/rsp pointer copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance), 32 new tests in `tests/test_redteam_round10d.py`, 3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`); eval 125 rows = 69 pass / 0 fail / 56 blocked, E7-SUITE 838, tests_sha256=309f881f86bc, results.json sha256 d95fe4ed16faeb1fc413c5bcd16074358d53936b16b6517d74812d8a4b1cf12c, manifest.json sha256 8bbe22e86bce45bbbb1486a6eb186d5e73a656b631b007ef600b70bd08f573f8, manifest.yaml sha256 3930022ecb907be27738c7a0cf0bf954aab64d6c034264aa25312fdd56651456; artifact `M1-toy-partial-1915`, **282 checksum entries now, including `research/docs-806-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md` and `research/redteam-round10d-2026-12-30.md`; 283 after `research/docs-838-2026-12-30.md`**, `RESULT: PASS`. Linux host: none (runtime and real-ELF remain blocked on this Windows host; `E11-TABLETOP` stays blocked).
Six independent audits/research passes over the working set, run against the repository and
the Rattle checkout at `3237c14`. Each report is self-contained; none of the root notes were
modified by the agents. This index records what landed, what it changes, and what to do next.

Previous status (2026-12-29, batch 9 / eighteenth pass, HEAD `4226ca9`, 1906/634/253): the toy library is green at **1906 declarations in 41 modules** (0 rejected, 0 holes, 229 dependency modules elaborated, **0 warnings**, canonical wrapper check on `rattle-src` exit 0, peak process/job **18431.5 MB** at the 18.0 GB cap; `Lib.antt` still 40 `pub mod` exports + `Lib` = 41 modules; per-module `Allow` 6, `Check` 111, `ConcreteT1` 87, `H1Link` 36, `H1StepMatch` 9, `H1StepSound` 2, `HasRes` 90, `InToyFix` 62, `KeepBE` 89, `L2Sim` 54, `L2SimBridge` 6, `L2SimBudget` 2, `L2SimHalting` 17, `L2SimInhabit` 47, `L2SimValidR` 1, `L2SimValidRLeaf` 1, `L3` 50, `L3Closure` 54, `LeafClose` 80, `LeafK` 26, `Lib` 0, `P03Concrete` 96, `PortR` 171, `PortR2` 124, `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5, `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18, `Term` 75, `Theorem1` 16, `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92, `Witness` 57; sum 1906). 2026-12-29 additions (all merged, verified): `L3Closure` +2 (52 → 54: `l3cMeetsClaim_gen_K`, `l3cMeetsClaim_always`; `l3cMeetsClaim_gen` unchanged); `LeafK` +1 (25 → 26: `theorem1_leaf_K_erun_ok`); `H1Link` +1 (34 → 35: `AllowSoundSt_of_credit`, direct tuple proof `(n, credit, hp)`), then proof6 adds `AllowSoundSt_calls_used` (35 → 36: `(B) → {st st'} → {w} → st.used + w ≡ st'.used → st.used + w ≤ B → AllowSoundSt B st → AllowSoundSt B st'`, transfer across call credit using `AllowSoundSt_calls` + `AllowSoundSt_used`; report `proof6-2026-12-29.md`); `Term` visibility-only `pub` marks `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` (0 new declarations, P2 termination exportable); `P03Concrete` +13 (83 → 96: formal blocker package for old `codeP1`–`codeP3` — `toyA_call_const`, `codeP1_zero_shape`, `codeP2_zero_shape`, `codeP2_base_shape`, `codeP2_rec_shape`, `codeP3_zero_shape`, `codeP1_enter_required`, `codeP2_enter_required`, `codeP3_enter_required`, private `res_root_not_fault`/`res_at_call_next`, public `res_no_fault`/`res_no_handled_call`, pub `pc_no_toyA_at_call`, and proof6 visibility-only pub `p0_not_intoy_nil`; old `codeP1`–`codeP3` structurally impossible with concrete MIR `Program`; P0 still blocked by `p0_not_intoy_nil`; `puInToy` remains); `L2SimBridge` +1 (5 → 6: `flatCallBudget_of_succ` using public `Check.valid_used`; visibility-only `pub` marks `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used`; failed/reverted `L2SimBudget.project_calls_callFits` at `memory allocation of 4718592 bytes failed`, peak 18429.4 MB; still open: general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `RunB`-level `CallFitsRun`, `cdStepLeLive`/`cdStepLe`/`cdMoveLe`/`flatCallBudget_callRun` cap-blocked). Cert-checker **634/634 tests, OK, no skips** (pure Python reference model; 424 baseline + 9 E7 (`tests/test_e7_backend_forms.py`, 433) + 32 constprop round 7 (`tests/test_constprop_round7.py`) + 38 real-ELF shapes (`tests/test_round7_elf_shapes.py`) + 30 hardening round 7 (`tests/test_hardening_round7.py` 22 + `tests/test_tooling.py` 8) = 533; + 19 red-team constprop (`tests/test_redteam_constprop.py`) + 29 red-team ELF (`tests/test_redteam_elf_shapes.py`) = 581; + 22 constprop round 8 (`tests/test_constprop_round8.py`) + 21 decoder round 8 (`tests/test_round8_decoder.py`) + 10 fuzz round 8 (`tests/test_fuzz_round8.py`) = 634; `tests/test_certcheck.py` unchanged sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; red-team fixes 32-bit stack-base `lea` modeling, high-byte register canonicalization for 8A/88/byte ALU, page-granular multi-RELRO coverage and page-overlapping PT_LOAD rejection (`redteam-constprop-2026-12-29.md`, `redteam-elf-2026-12-29.md`); round 8 constprop bitwise and/or/xor, not/neg, imul2/imul3 signed with overflow/min-int drops, decoder cmovcc/setcc/bsf/bsr/bt*/prefetch/movq/accumulator-immediate forms, deterministic fuzz suite (`checker-round8-2026-12-29.md`); combined fixture `rattle_shapes_pie.elf` sha256 `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8` (16384 B, text span 0xA00, 15 certified functions mir 0..14 + 9 probes mir 15..23), plan sha256 `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d` (1681 B); reports `checker-round7-2026-12-29.md`, `redteam-constprop-2026-12-29.md`, `redteam-elf-2026-12-29.md`, `checker-round8-2026-12-29.md`, `checker-e7-prep-2026-12-29.md`; E7 prep `scripts/e7_real_elf_prepare.sh` Linux x86_64-only, backend fixture `backend_forms_pie.elf` sha256 `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558` + plan `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`, 9 tests; host probe no WSL distro/gcc/clang/nm, bash is WSL stub; limits: straight-line only, 8/16-bit bitwise/not/neg/imul and 66 forms untracked, by-CL/rotate/xchg/one-operand mul/div untracked, memory/spill constants never tracked, imul signed-overflow and neg min-int drop, opcode 0B not in decoder, no XMM state/provenance/const tracking, prefetch approximated 1-byte read, cmov/bsf/bsr/setcc only kill destinations, fixture synthetic, fuzz deterministic sampling, real-ELF Linux host still unavailable). Eval refresh: 125 rows = 69 pass / 0 fail / 56 blocked; `run_eval.py` E7-SUITE expects `Ran 634 tests, OK (exit 0)` and `n == 634`, inputs `tests_sha256=1ea045d8b83c`; results.json sha256 `1371b10c1079712ea5f5f3cb7d572d640b429be2dcac0c6070bc9cbdd44077d3`, manifest.json sha256 `d7790db3e449dd763cbdf323972b60750314e5c229f5842036cb5eccbcd8fe23`, manifest.yaml sha256 `58bc93c0e9de65320affafa778160d195fa713efb8bfbe4340237a0148b029d4`; budget 27/27. Artifact refreshed to `M1-toy-partial-1906` (41 modules / 1906 declarations, 634 cert tests, 252 checksum entries before `research/docs-1906-2026-12-29.md`, **253 after**, `RESULT: PASS`). Reports: `leafk2-2026-12-29.md`, `h1link2-2026-12-29.md`, `aux-p2-2026-12-29.md`, `p03-realizability-2026-12-29.md`, `l2sim4-2026-12-29.md`, `proof6-2026-12-29.md`, `checker-round7-2026-12-29.md`, `redteam-constprop-2026-12-29.md`, `redteam-elf-2026-12-29.md`, `checker-round8-2026-12-29.md`, `checker-e7-prep-2026-12-29.md`, `docs-1906-2026-12-29.md`; see the last section, **2026-12-29 batch 9 (1906 declarations, cert-checker 634, artifact 253 checksums)**, for the latest reports and artifact state.

Previous status (2026-12-29, batch 8 / seventeenth pass, HEAD `311bcd6`): the toy library is green at **1905 declarations in 41 modules** (0 rejected, 0 holes, 229 dependency modules elaborated, **0 warnings**, canonical wrapper check on `rattle-src` exit 0, peak process/job **18431.7 MB** at the 18.0 GB cap; `Lib.antt` still 40 `pub mod` exports + `Lib` = 41 modules; per-module `Allow` 6, `Check` 111, `ConcreteT1` 87, `H1Link` 35, `H1StepMatch` 9, `H1StepSound` 2, `HasRes` 90, `InToyFix` 62, `KeepBE` 89, `L2Sim` 54, `L2SimBridge` 6, `L2SimBudget` 2, `L2SimHalting` 17, `L2SimInhabit` 47, `L2SimValidR` 1, `L2SimValidRLeaf` 1, `L3` 50, `L3Closure` 54, `LeafClose` 80, `LeafK` 26, `Lib` 0, `P03Concrete` 96, `PortR` 171, `PortR2` 124, `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5, `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18, `Term` 75, `Theorem1` 16, `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92, `Witness` 57; sum 1905). 2026-12-29 additions (all merged, verified): `L3Closure` +2 (52 → 54: `l3cMeetsClaim_gen_K` arbitrary-claim constructor, `l3cMeetsClaim_always` projection; `l3cMeetsClaim_gen` unchanged); `LeafK` +1 (25 → 26: `theorem1_leaf_K_erun_ok`); `H1Link` +1 (34 → 35: `AllowSoundSt_of_credit`, successful retry of the earlier blocked route as cheaper direct tuple proof `(n, credit, hp)`); `Term` visibility-only `pub` marks `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` (0 new declarations, P2 termination exportable); `P03Concrete` +13 (83 → 96: formal blocker package for old `codeP1`–`codeP3` — top-level `toyA_call_const`, `codeP1_zero_shape`, `codeP2_zero_shape`, `codeP2_base_shape`, `codeP2_rec_shape`, `codeP3_zero_shape`, `codeP1_enter_required`, `codeP2_enter_required`, `codeP3_enter_required`; section-private `res_root_not_fault`, `res_at_call_next`; public `res_no_fault`, `res_no_handled_call`; visibility-only `pub` on `pc_no_toyA_at_call`; old `codeP1`–`codeP3` structurally impossible to realize with concrete MIR `Program` (extra `frame` wrapper + handled-call continuation + `Res` cannot derive fault), P0 still blocked by `p0_not_intoy_nil`, `puInToy` non-empty `OneU8` `InToyR`/`pu_keep_R` all `B`/`puHasRes` remains); `L2SimBridge` +1 (5 → 6: `flatCallBudget_of_succ` successor-state flat call-budget extraction using public `Check.valid_used`; earlier blocked route now lands; visibility-only `pub` marks `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used`; failed/reverted `L2SimBudget.project_calls_callFits` — `memory allocation of 4718592 bytes failed`, peak 18429.4 MB, reverted byte-for-byte; still open: general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `RunB`-level `CallFitsRun`, `cdStepLeLive`/`cdStepLe`/`cdMoveLe`/`flatCallBudget_callRun` (cap blocked), `project_step` pub mark now done). Cert-checker **533/533 tests, OK, no skips** (pure Python reference model; 424 baseline + 9 E7 (`tests/test_e7_backend_forms.py`, 433) + 32 constprop round 7 (`tests/test_constprop_round7.py`: decoder `const_op` metadata for `lea` `const_index`/`const_scale`, `movzx`/`movsx` 0F B6/B7/BE/BF, REX.W `movsxd` 63, `sal`/`sar` C1/D1 /6 /7; checker `_const_result` exact `lea` folding/overflow rules, movx mask/sign-extend, `sar` non-negative only, `shl`/`sal` no shifted-out bits, count < width; 16-bit `66` forms left untracked/kill; 2 stale sar kill expectations updated; fixture 13 certified functions mir 0..12 (`const_prop_chain` @0x1680 phi 72) + probes 13..20 (`wrap_const_index_probe` @0x1760 rejecting `indexed_stack_access` at 0x1771), elf sha256 `d0f268a8c548dd8bdcce5255e52b4cabc1d09c09ab5d42ebba058b680066709f`, plan sha256 `3f3a148d80a1bdb23f94e2ae7efdbaffeb8a6f257b94758c13a44cf899d16463`) + 38 real-ELF shapes (`tests/test_round7_elf_shapes.py`: optional section parser, validated `.data.rel.ro`/`.data.rel.ro.local` pointer slots PROGBITS ALLOC|WRITE nonexec full `PT_GNU_RELRO` coverage matching PF_W `PT_LOAD` bytes, explicit dynamic tag policy (inert whitelist; reject DT_NEEDED, nonzero DT_INIT/FINI/INIT_ARRAY/FINI_ARRAY/PREINIT, TEXTREL, REL/RELR, unknown/duplicate/malformed; overlapping RELATIVE rejected), `.symtab`/`.dynsym` STT_FUNC `function_symbols` discovery + job `"symbols": {"source": "auto"|"symtab"|"dynsym"}` mutually exclusive with explicit functions (tooling `Job.symbol_source`, `discover_functions`), PT_LOAD `p_align` power-of-two + `p_offset ≡ p_vaddr (mod max(4096,p_align))`, checker `_ro_pointer` delegates to shared `ElfImage.pointer_slot`) + 30 hardening round 7 (22 in `tests/test_hardening_round7.py` + 8 in `tests/test_tooling.py`: folded const-index spilled-slot restore matching `_folded_slot_access`/`_neutral_skippable`/`lea_accesses` plumbing, component-wise rbp widening snapping, manifest canonical key-order + functions/analyzer cross-check + verdict consistency + ascending unique functions, reject-code AST audit) = 533; `tests/test_certcheck.py` unchanged sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; reports `checker-round7-2026-12-29.md`, `checker-e7-prep-2026-12-29.md` (`scripts/e7_real_elf_prepare.sh` Linux x86_64-only; backend fixture `tests/fixtures_elf/backend_forms_pie.elf` sha256 `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558` (16384 B, 7 certified mir 0..6) + plan sha256 `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`, 9 tests; host probe: no WSL distro, no gcc/clang/nm, bash is the WSL stub; real-ELF script static-tested only; limits: straight-line const scope only, `.data.rel.ro` not a `ro_bytes` dynamic-witness source, DT_NEEDED/PT_INTERP/writable+exec PT_LOAD/DT_TEXTREL/nonzero init-fini still rejected, symbol discovery needs valid section headers, `p_align` < 4096 uses 4096 congruence, no proved x86 checker, E7 real-ELF needs Linux x86_64 host). Eval refresh: 125 rows = 69 pass / 0 fail / 56 blocked; `run_eval.py` E7-SUITE expects `Ran 533 tests, OK (exit 0)` and `n == 533`, inputs `tests_sha256=1ea045d8b83c`; results.json sha256 `9288f3dd6a74ebf3bfec1c8c2bcf43501c66ac60ac8a40cc4a50deed2df2ef37`, manifest.json sha256 `47c05a69c830b9e34b5dd5400dff38df39ed2441ddb8e67eda1f6d70e4a75e86`, manifest.yaml sha256 `97e4005fedc0cf45028310d523c4496ad28a2caf554d024c1cf56a3c54566acb`; budget 27/27. Artifact refreshed to `M1-toy-partial-1905` (41 modules / 1905 declarations, 533 cert tests, 243 checksum entries before `research/docs-1905-2026-12-29.md`, **244 after**, `RESULT: PASS`). Reports: `leafk2-2026-12-29.md`, `h1link2-2026-12-29.md`, `aux-p2-2026-12-29.md`, `p03-realizability-2026-12-29.md`, `l2sim4-2026-12-29.md`, `checker-round7-2026-12-29.md`, `checker-e7-prep-2026-12-29.md`, `docs-1905-2026-12-29.md`; see the last section, **2026-12-29 batch (1905 declarations, cert-checker 533, artifact 244 checksums)**, for the latest reports and artifact state.

Previous status (2026-12-27, batch 7 / sixteenth pass): the toy library is green at **1887 declarations in 41 modules** (0 rejected, 0 holes; 229 dependency modules; library commit `2f972ab` on `a1679d9` docs-1887 on `aa661f6` on `ca72f75`), unchanged counts after the unused-import trim `2f972ab` (890 wrapper-reported unused import names removed across 29 `logic/stack/src/*.antt` files, header `use` lines only, 0 declaration changes, `Lib.antt` untouched; canonical wrapper check on `rattle-src` exit 0, **0 warnings**, peak process/job **18431.8 MB** at the 18.0 GB cap; no memory headroom recovered so the cap-blocked L2Sim call-budget route stays blocked: `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe`, 8-declaration helper subset; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark open; report `trim-imports-2026-12-27.md`); cert-checker **424 tests** at `64e5b2a` on `4b4db4f` on `01c2527` on `2f972ab` (2026-12-27 round 6 sound intra-block constant propagation: +32 new tests in `tests/test_index_constprop.py` — decode `const_op` metadata 3, copy propagation 5, zero idiom 3, arithmetic propagation 7, shift propagation 4, kills/partial writes 4, loop/control flow 3, propagation end-to-end 3; `certcheck/decode.py` adds additive defaulted `Instr` fields `const_op`/`const_src`/`const_width`/`const_arg` on pure register `Neutral` forms: reg-reg mov `89`/`8B` w=4/8 `"mov"` copy (64-bit `src_reg` provenance unchanged, 32-bit copies `const_width=4`), `xor`/`sub` same-reg zero idiom `28`/`29`/`30`/`31` mod=3 dest==src `"zero"`, add/sub imm `81`/`83` and accumulator `05`/`2D` w=4/8 signed imm8/imm32 (64-bit keeps `arith_op`/`arith_imm`, 32-bit gets `const_op` only), `FF /0 /1` inc/dec reg, `C1 /4 /5` shl/shr imm8 and `D1 /4 /5` by-1 w=4/8 only (byte/word/by-CL/sal/sar/rotate kill only); `certcheck/checker.py` adds the single shared helper `_const_result(ins, consts)` computed before the `_written_gprs(ins)` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit result: mov copy mask; zero 0; add/sub/inc/dec accepted only if `0 <= result <= mask`; shl only if `count < 8*width` and no shifted-out bits; shr exact; counts `>= width` unknown; overflow/underflow/wrap drop to unknown), then `const_imm` or `new_const` sets dest, branch-target/call/jump/ret/leave clears and partial/unknown write kills unchanged; `certcheck/analyzer.py` docstring-only; `tests/test_index_constfold.py` 3 stale no-propagation expectations updated to non-propagated killers (`4883e201`/`4883ca01`/`48f7da`, 43 cases unchanged); no ELF fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`, plan sha256 `bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`); `tests/test_certcheck.py` unchanged sha256 `1ea045d8b83c`; limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`; report `checker-const-prop-2026-12-27.md`); eval refresh: 125 rows = 69 pass / 0 fail / 56 blocked, `E7-SUITE` expects `Ran 424 tests, OK (exit 0)`, `n == 424`, `tests_sha256=1ea045d8b83c`, results sha256 `50f1b276739f54403a5611e27e263441d9c2eb5534a675099b54d76929762f54`, manifest sha256 `8e819e1d1618c9b7fde77e40a2c700c944ddae589ecfc07de7e3d3a7aa13cf20`, manifest.yaml sha256 `6e66b924b46c521b9a7f2cd4f661e0dc9926f99090ba3158b131261c060be6b7`; artifact refreshed to 1887/41 (`M1-toy-partial-1887`, 424 cert tests, 227 checksum entries after `docs-424`; `RESULT: PASS`); the E11' tabletop documentary report stays documentary-only (`E11-TABLETOP` blocked); see the last section, **2026-12-27 batch 7 (cert-checker 424, round 6 constant propagation)**, for the latest reports and artifact state.

Previous status (2026-12-27, batch 6 / fifteenth pass): the toy library is green at **1887 declarations in 41 modules** (0 rejected, 0 holes; 229 dependency modules; library commit `2f972ab` on `a1679d9` docs-1887 on `aa661f6` on `ca72f75`), unchanged counts after the unused-import trim `2f972ab` (890 wrapper-reported unused import names removed across 29 `logic/stack/src/*.antt` files, header `use` lines only, 0 declaration changes, `Lib.antt` untouched; canonical wrapper check on `rattle-src` exit 0, **0 warnings**, peak process/job **18431.8 MB** at the 18.0 GB cap; trim work-tree peak 18431.9 MB vs baseline 18431.5 MB, so no memory headroom recovered and the cap-blocked L2Sim call-budget route stays blocked: `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe`, 8-declaration helper subset; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark open; report `trim-imports-2026-12-27.md`); cert-checker **392 tests** at `4b4db4f` on `01c2527` on `2f972ab` (2026-12-27 round 5: +8 new tests — 7 in `tests/test_index_constfold.py`, 1 in `tests/test_tooling.py`; 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned (already tracked in `certcheck/decode.py`), partial-width writes still kill, no-base SIB `[index*scale+disp]` with constant/no-provenance index stays ordinary non-stack with escape tracking preserved (provenance index still rejects `indexed_stack_access`), `certcheck/checker.py` docstring-only (no transfer/folding semantic change), deterministic ELF fixture expanded to 12 certified functions mir 0..11 (new mir 11 `const_index_fold` @0x1640 phi 80) + probes mir 12..18 (new probe 18 `killed_const_index_probe` @0x1740 rejecting `indexed_stack_access` at 0x1750), elf sha256 `48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`, plan sha256 `bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`, `tests/test_hardening_round3.py` manifest ids range(11) -> range(12); `tests/test_certcheck.py` unchanged sha256 `1ea045d8b83c`; limits: constants only from full-width immediate movs in straight-line blocks, writes kill, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative, folded spilled-slot restore matching `unsupported_dynamic`; report `checker-const-index-2026-12-27.md`); eval refresh: 125 rows = 69 pass / 0 fail / 56 blocked, `E7-SUITE` expects `Ran 392 tests, OK (exit 0)`, `n == 392`, `tests_sha256=1ea045d8b83c`, results sha256 `df41e8282e94fb013e81a6b0fcb6a9b45e19c7a48818913c91852e3f80af4b17`, manifest sha256 `17361a333f74a34f709a2d631262f6af14fd572cf96dc85bfc5e81dcd33766f5`, manifest.yaml sha256 `3736da83e047ebeacb18a36d4ae7880969e404fbeb94ec7cafa5a6cedc7159d9`; artifact refreshed to 1887/41 (`M1-toy-partial-1887`, 392 cert tests, 224 checksum entries after `docs-392`; `RESULT: PASS`); the E11' tabletop documentary report stays documentary-only (`E11-TABLETOP` blocked); see the last section, **2026-12-27 batch 6 (cert-checker 392, round 5 fixture + 32-bit consts)**, for the latest reports and artifact state.

Previous status (2026-12-27, batch 5 / fourteenth pass): the toy library is green at **1887 declarations in 41 modules** (0 rejected, 0 holes; 229 dependency modules; library commit `2f972ab` on `a1679d9` docs-1887 on `aa661f6` on `ca72f75`), unchanged counts after the unused-import trim `2f972ab` (890 wrapper-reported unused import names removed across 29 `logic/stack/src/*.antt` files, header `use` lines only, 0 declaration changes, `Lib.antt` untouched; canonical wrapper check on `rattle-src` exit 0, **0 warnings** (previously unused-import only), peak process/job **18431.8 MB** at the 18.0 GB cap; trim work-tree peak 18431.9 MB vs baseline 18431.5 MB, so no memory headroom recovered and the cap-blocked L2Sim call-budget route stays blocked: `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe`, 8-declaration helper subset; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark open; report `trim-imports-2026-12-27.md`); cert-checker **384 tests** at `01c2527` on `2f972ab` (2026-12-27 round 4 constant-index folding: 36 new tests in `tests/test_index_constfold.py`; `certcheck/decode.py` adds `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves; `certcheck/checker.py` adds `_s64` and intra-block `consts` state in `_resolve_lea_accesses` (kill on any write to the GPR/partial write, clear at branch targets/calls/jumps/rets/leave) folding constant `c*scale` into exact stack displacement via `_check_access(depth_shift=...)` and folded Push/Pop bounds; `certcheck/analyzer.py` adds folded Push/Pop phase-3 validation with pop post-pop rsp semantics; non-constant index still rejects `indexed_stack_access`; existing 348 tests stay green; `tests/test_certcheck.py` unchanged sha256 `1ea045d8b83c`; limits: only full-width immediate movs tracked per straight-line segment (no copy/arith/xor-zero propagation), no-base SIB `[index*scale+disp]` not folded, folded spilled-slot restores not recognized (`unsupported_dynamic`), far offsets >= 2^63 behave like directly encoded far offsets; report `checker-index-constfold-2026-12-27.md`); eval refresh: 125 rows = 69 pass / 0 fail / 56 blocked, `E7-SUITE` expects `Ran 384 tests, OK (exit 0)`, `n == 384`, `tests_sha256=1ea045d8b83c`, results sha256 `27f1b9430674c8319618b09e227ffe91c6565c98295c02e324d72f55e611b752`, manifest sha256 `bcba6f556504c7ed7c6b17da8c5ee2620f1b99745a9aabfbbefe1bd7dbc0f997`, manifest.yaml sha256 `8ef1c03470f9790d56bf74a47f01408610c71fed310ea53b5bbb6fe1cdcf7332`; artifact refreshed to 1887/41 (`M1-toy-partial-1887`, 384 cert tests, 222 checksum entries after `docs-384`; `RESULT: PASS`); the E11' tabletop documentary report stays documentary-only (`E11-TABLETOP` blocked); see the last section, **2026-12-27 batch 5 (trim imports, cert-checker 384 constant-index folding)**, for the latest reports and artifact state.

Previous status (2026-12-27, batch 4 / thirteenth pass): the toy library is green at **1887 declarations in 41 modules** (0 rejected, 0 holes; library commit `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605`; `L2SimBudget` new module 2: `callFitsState_brMirCallsStep`, `runB_step_match`; `Lib.antt` adds `pub mod L2SimBudget` between `L2SimBridge` and `L2SimHalting` → 40 `pub mod` exports + `Lib` = 41 modules; visibility-only `pub` on `L2SimBridge.brMirCallsStep`; no new axioms; blocked/reverted routes at the 18 GiB cap: `cdStepLeLive` 1408 B at 18432.0 MB, `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset 45056 B at 18431.5 MB, `flatCallBudget_callRun` 22528 B at 18431.6 MB, `flatCallBudget_of_succ` with `Check` pub marks 22528 B at 18431.5 MB; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark open; merged from `misc2` 40/1885 + `L2SimBudget` 2 = 41/1887, reconciling the `l2sim3` work-tree snapshot of 41/1878), canonical wrapper check on `rattle-src` exit 0 peak process/job **18431.3 MB** at the 18.0 GB cap; cert-checker **348 tests** at `aa661f6` on `ca72f75` (2026-12-27 round 3 hardening: 13 new tests in `tests/test_hardening_round3.py` — fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved (`decode`/`unsupported_operand` DecodeError-only, runtime-asserted; analyzer-only classes `elf`/`interval`/`probe`/`root`/`unsupported_dynamic`/`unsupported_indirect` pinned); CLI/manifest byte determinism across two emits for both policies on the 11-function fixture and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found; `tests/test_certcheck.py` unchanged sha256 `1ea045d8b83c`); eval refresh: 125 rows = 69 pass / 0 fail / 56 blocked, `E7-SUITE` 348, `n == 348`, `tests_sha256=1ea045d8b83c`, results sha256 `d64c875bac9e7c2411216b51b581f784a5fe8f5b7a908c13e080edcd8f8a8708`, manifest sha256 `620117f5e096c24bfd1ad0dbec418ac7db02d712045dce9d1d3f12ec7eca20ae`, manifest.yaml sha256 `bb4c3c83086b0224f24f6221174e885504aa94adf4f27697a8eb28a982583049`; artifact refreshed to 1887/41 (`M1-toy-partial-1887`, 348 cert tests, 217 checksum entries before this docs pass, 218 after; `RESULT: PASS`); the E11' tabletop documentary report stays documentary-only (`E11-TABLETOP` blocked); see the last section, **2026-12-27 batch 4 (L2SimBudget 41/1887, cert-checker 348 hardening)**, for the latest reports and artifact state.

Previous status (2026-12-27, batch 3 / twelfth pass): the toy library is green at **1885 declarations in 40 modules** (0 rejected, 0 holes; library commit `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605`; misc2 +9: `Term` 70 → 75 with `p2_fuel`/`p2_rec_fd`/`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` completing the P0–P3 `RootFuel` family at 8256 via `P2_universal`, `L3Closure` 49 → 52 with general `MeetsClaim_φ` constructor `l3cMeetsClaim_gen` + `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends` projections, `H1Link` 33 → 34 with `AllowSoundSt_used`; `Lib.antt` unchanged; no new module; `AllowSoundSt_of_credit` reverted after allocation failure at 18431.5–18431.9 MB; `LeafK` 25, `TableWitness` 18, `ResK` 43 with visibility-only `pub` marks; cert-checker **335 tests** at `7dedf3f` on `522bc86` on `6bd11dd`); 2026-12-27 round 2 — P2 window pass treats `CallRel`/`CallInd` as a transient return-slot dip (peak `s+8` checked against the reserve and included in `W_max`, `s` propagated unchanged; stable-depth loops with call accept, straight-line consecutive calls no longer accumulate, growing loops still reject), decoder adds exact bare `0F AE E8/F0/F8` lfence/mfence/sfence (GPR-free `Neutral`, no prefixes/REX) and `0F AE /7` clflush m8 (read-class; provenance/indexed/red-zone/rbp rules apply; other `0F AE` forms reject), ELF fixture expanded to 11 certified functions mir 0..10 (8 `shld_shrd_forms` phi 40, 9 `movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 `call_loop` phi 32) + probes mir 11..16 (15 `indexed_stack_access_probe`, 16 `stack_ptr_escape_probe`, text span 0x800; elf sha256 `e6f85991...`, plan `6ec9d87a...`), 22 new tests in `tests/test_forms_round2.py` (`tests/test_certcheck.py` unchanged, sha256 `1ea045d8b83c`); earlier 2026-12-27 widening/forms round at `6bd11dd` — bounded threshold widening in the analyzer (`WIDEN_AFTER = 64`, ladder `(64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24, 1<<32, MAX_PHI)`, per-component snapping, phase-2 post-fixpoint still sound; stable-depth loops accepted, growing loops rejected), decoder forms `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe` (`0F 38 F0/F1`), `crc32` (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`), indexed operand metadata (`index_reg`/`scale`/`sib_base_reg`), shared-resolver reject codes `indexed_stack_access`/`stack_ptr_escape`, `enter`/`ret imm16` still `unsupported_instr`, Rattle end-to-end fixtures, 45 new tests in `tests/test_widen_and_forms.py`; earlier 2026-12-27 tooling round at `0034605` (`certcheck/tooling.py` strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar, `certcheck/emit_cli.py`, 20 new tests in `tests/test_tooling.py`, deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/`); refresh eval outputs (`E7-SUITE` 335; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256 `d0cf4677...`, manifest sha256 `16b3cef0...`, eval manifest.yaml sha256 `53a99a24...`); artifact refreshed to 1885/40 (`M1-toy-partial-1885`, 335 cert tests, 213 checksum entries, `RESULT: PASS`; peak 18431.3 MB at the 18.0 GB cap); the E11' tabletop documentary report stays documentary-only (`E11-TABLETOP` blocked); see the last section, **2026-12-27 batch 3 (misc2 40/1885, cert-checker 335)**, for the latest reports and artifact state.

| Report | Scope | Headline |
|---|---|---|
| [`../audit/consistency-audit-2026-12-22.md`](../audit/consistency-audit-2026-12-22.md) | Cross-document consistency, numeric claims, cross-references, LF/byte checks | The 180-declaration check was re-run and confirmed. Gate-definition conflict, non-reproducible 102-declaration note, `φ` formula conflict, commit-date label, dangling refs. |
| [`../audit/m1-library-audit-2026-12-22.md`](../audit/m1-library-audit-2026-12-22.md) | Deep audit of the six `.antt` modules | Checker green, no axioms, but **`has_res` is false as stated** (P2 at `B=96` accepted, `x=1` admitted, run spends 128 and faults). `Allow` guard inert; `GapsOK` admits descending probe sequences; `valid_sound` is a live-state invariant for a different machine and never consumes `Valid.frame`/`Valid.probe`. Contains the dependency-ordered repair plan and a concrete `InToy`. |
| [`../audit/implementation-round-1-2026-12-22.md`](../audit/implementation-round-1-2026-12-22.md) | Round 1 repairs to the toy library | Green at **220 declarations**. `ResProof` is now a family over `Admitted` arguments; `RequiresToy` constrains the invocation; P0/P1/P3 universal; P2 per-`x` plus universal at 8256; stored N2/below-threshold negatives; strict `GapsOK`; root-credit and `used_eq` lemmas. `HasRes` is a checked type with O1–O7; `has_res` itself still open. |
| [`related-work-expansion-2026-12-22.md`](related-work-expansion-2026-12-22.md) | 2023–2026 literature, primary-source verification, BibTeX | 28 new capability rows, 44 sourced entries, 53-query log. Endpoint claims must be softened: verified ELF assemblers exist (APLAS'23), Stack-Aware CompCert continues (POPL'22, PLDI'25), Rust totality exists semantically (Nola/RustHalt 2025), PCC-for-resources is old (Crary–Weirich POPL'00). The conjunction claim survives. |
| [`reviewer-audit-2026-12-22.md`](reviewer-audit-2026-12-22.md) | Hostile peer review (PLDI/POPL, logic, systems) | 43 objections; current scores POPL 1, PLDI 2, OOPSLA 2, CPP 3, ITP 3. Top kills: `has_res` missing; `project_step` direction is decorated→MIR while L3 needs MIR→decorated; `Runs_B`/`Keep_B` omit MIR steps (`performs`, `calls_platform`, `cleans_up`, `allocate_stack`, `find_thread_local`). Recommends a CPP/ITP specification-plus-core paper near-term. |
| [`evaluation-expansion-2026-12-22.md`](evaluation-expansion-2026-12-22.md) | Evaluation design E1–E10 and artifact plan | E2 and E6 cannot fail as written; E3/E8/E9 observation methods contradict the same-image requirement; E1 mixes per-program budgets with per-function coverage. Adds 20 microbenchmarks, 8 real programs, 24 adversarial cases with pre-registered verdicts, full baseline set, 24-row threat model, falsification-first E11', revised E1'–E12' matrix. |
| [`rattle-source-verification-2026-12-22.md`](rattle-source-verification-2026-12-22.md) | Claim-by-claim verification against the checkout | HEAD is exactly `3237c1496...` ("Initial release", 2026-12-17); 18 sampled files byte-identical. `E_rt` double-counts `reserve`; `find_thread_local` is not a per-call frame charge; the probe rule as stated rejects the current safe backend; several citation line fixes; new stack sites (`allocate_storage`, open-type locals, witness pools, move-first signal windows, `trap_for`, child unmapping). |

## The five findings that change the plan

1. **`has_res` is false, not unproved.** `ResProof` stores a single arbitrary `args` while
   `RequiresToy` quantifies over all admitted inputs. A proof for one argument shape cannot
   cover a universal `Keep_B`. Fix: index the proof by an admitted-arguments predicate (or
   require rows for all admitted args) before any soundness work. This is the M1 item-3
   blocker, not a missing lemma.
2. **The simulation runs the wrong way.** `project_step` maps decorated steps to MIR steps.
   L3 needs the actual MIR `Explanation` run to produce a decorated run. The static
   `exhausts` branch makes the naive converse false. The direction and the step repertoire
   must be fixed together.
3. **`Keep_B` is under-specified.** It quantifies over a step relation missing
   `performs`/`calls_platform`/`cleans_up`/`allocate_stack`/`find_thread_local`. As written,
   the "same system calls" clause is unstatable and the definition is vacuous for programs
   that must take a missing step.
4. **The runtime accounting is wrong in the docs.** `room = entry_rsp − r15` already excludes
   `reserve`, so `E_rt = reserve + 16` double-counts it. Correct forms are in the source
   verification report. The probe rule also needs the move-first signal window, not a
   codegen page-probe over already-claimed room.
5. **The novelty language must move from endpoints to the conjunction.** No prior work found
   combines a stack-abort-forbidding judgment, a decidable certificate over the linked image,
   and a checked runtime capacity handshake whose refusal is outside the contract. Every
   individual piece is anticipated.

## What survives intact

- The source reading of the escape hatch (`MayEndAs _ (aborted _) _ = Unit`, `runs_out`
  stack sites, `Limit`/`Fold` gaps) — verified against the checkout.
- The AnTT check: 180 declarations at audit time; **220 after round 1**, 6 modules, 0
  rejected, 0 holes; per-module counts exact.
- No `axiom`/trusted primitive; only `trusted` comments.
- P0–P3 positive derivations (P0/P1/P3 universal over `ToyArgs`); P0/P1/P3 threshold
  necessity; P2 `P2_need`, per-`x` `P2_threshold_args`, and universal `P2_threshold` at 8256;
  stored N2/below-threshold negatives; strict `GapsOK`; root credit and `used_eq`.
- `N1_rejected`, `target_closure`, `drop_rejected`, `jump_probe_rejected(_d)`,
  `jump_valid_rejected(_all)`, `fixtValid`, `valid_sound` (as a live-state invariant).
- The design decisions D1–D6 and the handshake placement analysis.

## Before any paper or harness work

1. ~~Fix `ResProof`/`RequiresToy`~~ — done in round 1 (220 declarations).
2. ~~Fix `GapsOK`; add stored N2a/N2b and below-threshold negatives~~ — done in round 1.
3. ~~Reconcile `Starts_B` root credit with `entry_le`; prove the `used_eq` invariant~~ —
   done in round 1; the `RunB` first-move wrapper remains.
4. Add `InToy`, `ResMatch`/`step_match`/`run_match`, termination/fuel, ending/`MayEndAs`,
   then assemble `has_res`.
5. Repair the step repertoire and projection direction for `Keep_B`; make the
   `Allow`/H1 guard load-bearing.
6. Add full probe/page coverage and decide whether `valid_sound` consumes
   `Valid.frame`/`Valid.probe`.
7. Apply the citation/number fixes from the consistency and source reports.
8. Re-run the full check and update `m1-status.md`, `STACK-BOUNDED.md`, and the README
   together — do not let another status drift.

## Implementation round 1

Landed and independently re-checked on 2026-12-22: 6 modules, **220 declarations admitted, 0
rejected, 0 holes**. The report is
[`../audit/implementation-round-1-2026-12-22.md`](../audit/implementation-round-1-2026-12-22.md).
It changes the toy status: the old `has_res` counterexample is excluded by construction
(`no_P2_at_96`), and `HasRes` is now a checked type with O1–O7 rather than an undefined
obligation. The remaining critical path is unchanged: `InToy`, `ResMatch`/`step_match`/
`run_match`, termination/fuel, ending/`MayEndAs`, then `has_res`; separately, the
`Allow`/H1 guard and the `Keep_B` step repertoire/projection direction.

## 2026-12-23 batch

Landed:

| File | Scope |
|---|---|
| [`../audit/doc-corrections-2026-12-23.md`](../audit/doc-corrections-2026-12-23.md) | Audit corrections applied to the eight theory docs (citation lines, `E_rt` algebra, `find_thread_local`, probe rule, gate wording) |
| [`../audit/paper-eval-revision-2026-12-23.md`](../audit/paper-eval-revision-2026-12-23.md) | `paper-outline.md` and `evaluation-plan.md` rewritten against the reviews (E1'–E12', 38-row claims table, softened conjunction framing) |
| [`allow-h1-design-2026-12-23.md`](allow-h1-design-2026-12-23.md) + [`drafts/Allow.antt`](drafts/Allow.antt) | Guarded `Allow` via a monotone pile of whole ghost cells; free restore underivable; checked at 221 declarations in isolation |
| [`certificate-checker-design-2026-12-23.md`](certificate-checker-design-2026-12-23.md) | `rq1-stack-cert/1` schema, linear-time checker, corrected P1/P2/P3 probe model, 32-case attack table, analyzer blueprint |
| [`no-residual-abort-design-2026-12-23.md`](no-residual-abort-design-2026-12-23.md) | Formal `NoResidualAbort(K,p)`, per-channel source map, residual ledger schema, extension costs |
| [`bibtex-verification-2026-12-23.md`](bibtex-verification-2026-12-23.md) + [`references-2026-12-23.bib`](references-2026-12-23.bib) | 81 deduplicated entries, 7 material metadata corrections |
| [`p0-budget-prototype-2026-12-23.md`](p0-budget-prototype-2026-12-23.md) + [`../prototype/budget/`](../prototype/budget/README.md) | Python 3 stdlib prototype: parser, normalizer, hashing, evaluator, CLI, 27 passing tests |
| [`../audit/implementation-round-2-2026-12-23.md`](../audit/implementation-round-2-2026-12-23.md) | Round-2 library: `InToy`, `ResMatch`/`MatchState`, `step_match`, `run_match`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `has_res_no_faults`; **279 declarations** |
| [`termination-endings-draft-2026-12-23.md`](termination-endings-draft-2026-12-23.md) + [`drafts/Term.antt`](drafts/Term.antt) | Fuel mirror, `fair_no_infinite_stutter`, `run_terminates`, `ends_exists`, ending clauses, first-actual wrapper; checked at 349 in a copy |
| [`theorem1-witness-draft-2026-12-23.md`](theorem1-witness-draft-2026-12-23.md) + [`drafts/Witness.antt`](drafts/Witness.antt), [`drafts/Theorem1.antt`](drafts/Theorem1.antt) | Counterexample witness (`witness_fails_keep_B`, `witness_no_resproof`, abort witness) and restricted Theorem 1 statement with named parameters; checked at 349 in a copy |
| [`l2-probe-valid-sound-2026-12-23.md`](l2-probe-valid-sound-2026-12-23.md) | Page coverage, `valid_sound_strong`, `valid_sound` fault counterexample, `keep_no_faults_with_valid`; checked at 313 in a copy |
| [`esig-probing-memo-2026-12-23.md`](esig-probing-memo-2026-12-23.md) | `E_sig` kernel-frame accounting (legacy/AVX2/AVX-512), probe-model correction (claim_stack maps the VMA; move-first window), handshake inequality |
| [`runtime-handshake-impl-2026-12-23.md`](runtime-handshake-impl-2026-12-23.md) | Source-level runtime/config edits in `D:\rq1-work\runtime-handshake`: `main_stack_budget`/`main_runtime_reserve`, effective-room check, `H_fail`, CLI flag, runtime-spec lemma |
| [`witness-reproduction-2026-12-23.md`](witness-reproduction-2026-12-23.md) + [`../witnesses/`](../witnesses/README.md) | Surface-syntax verification and candidate `w_frame_16m`/`w_frame_5m`/`w_rec`/`w_heap` sources; no prebuilt Rattle binary, so nothing compiled/run |

Round-2 status (historical; superseded by round 3 and the 2026-12-24 batch below):

- **Library was green at 279 declarations** (Allow 2, Check 81, Lib 0, ResJudge 4,
  StackMachine 72, Toy 120), 0 rejected, 0 holes; repo and checker tree byte-identical.
  `has_res_no_faults` proved the two no-fault conjuncts of `Keep_B`; `HasRes` itself was
  still unproved (O2 `K`/return value, O5 fuel, O6 ending/`MayEndAs`, O7 assembly).
- Drafts (`Term.antt`, `Witness.antt`, `Theorem1.antt`, `Allow.antt`) were checked in
  private copies at that point; they were merged in round 3 (commit `5d4a10b`, 457
  declarations) and are no longer pending.
- `python -m unittest discover -s tests` in `prototype/budget` passes 27/27; no `antt`
  process should be left running after a check.
- The four status docs were reconciled to round 3 (457) in
  [`status-reconciliation-2026-12-24.md`](status-reconciliation-2026-12-24.md) and to the
  729 state in [`docs-729-2026-12-24.md`](docs-729-2026-12-24.md).

## 2026-12-24 batch

Landed:

| File | Scope |
|---|---|
| [`merge-round3-2026-12-24.md`](merge-round3-2026-12-24.md) | Round-3 draft merge (commit `5d4a10b`): `Term` (70), `Witness` (57) + `Theorem1` (13), `Allow` pile + split/rejoin (2 → 6), L2 additions (Check 81 → 111, Toy 120 → 124), split `d_call.spend`; **457 declarations in 9 modules** |
| [`status-reconciliation-2026-12-24.md`](status-reconciliation-2026-12-24.md) | Reconciliation of the four status docs to the 457/round-3 state; old→new claim table; out-of-scope stale counts |
| [`l3-2026-12-24.md`](l3-2026-12-24.md) | `L3.antt` (50): record-based `Input`, handshake arithmetic (`r15`, `main_entry_rsp = S0 − 8`, `E_rt_A = 16 + X_rt`, `E_rt_B = reserve + E_rt_A`, `RoomA`/`RoomB`), `PreambleInstr`, `Exec`, `Handshake_code`, `Handshake_ok`, `TableAgree`, `IsBuiltFrom_φ`, `Requires`, `Side`, spawn-free scanners + `SequentialSubset`, `RunOf`, `EnvLedger`, `FairNonKilled`, `NoResidualAbort`, `ResidualLedger`/`ResidualLedgerOK`/`ManifestNoResidual`, `MeetsClaim_φ`; lemmas `room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/`handshake_form_b`/`side_requires`/`side_budget`/`no_residual_*`/`manifest_no_residual_ok`; manifest generator at `prototype/manifest/`; runtime-handshake review (source arithmetic/placement sound under form-B reading; fixes needed before merge; runtime copy not built/re-proved); **507 declarations** |
| [`l2sim-2026-12-24.md`](l2sim-2026-12-24.md) | `L2Sim.antt` (54): absolute-page `PageGapsOK`/`pages_covered_abs`, `PhiAgree`, `L2Sim` record, `ValidNoCallFault`, `l2sim_no_call_fault_to_no_stack_fault`, `valid_sound_to_no_stack_fault` (conditional on `L2Sim`; `Valid`/`PhiAgree` carried but unused in B4), `probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run`; `L2Sim` not inhabited; **561 declarations** |
| [`replay-2026-12-24.md`](replay-2026-12-24.md) | `Replay.antt` (79): `StackStepE`/`StepBE`/`RunBE` extended repertoire (old 7 + `performs`, `violates`, `calls_platform`, `misuses_platform`, `cleans_up`, `wakes_up`, `exhausts_any`), `project_stepE`, `NotStackExhaustStep`, `NoSpawnStep`, `CallFits`, `CallFitsState`, `FramesMirror`, `MIRRun`, `FairMIR`, `ReplayResult`, `replay_step`, `replay_run` (erasure, move/non-pause, `FramesMirror`, `FairMIR → FairBE`), `for_frame_exhaust_rejected`, `call_over_budget_rejected`, `p0_replay_of_run`, `small_replay_example`; toy `StackStep` untouched; no concrete P0 `Program`/`InToy` run; `FairMIR` not connected to trusted `IsFair`; `NotStackExhaustStep`/`CallFits` not discharged from `ResProof`/L2; **640 declarations** |
| [`hasres-2026-12-24.md`](hasres-2026-12-24.md) | `HasRes.antt` (89): O2 `ToyRes` recursive predicate + `toy_res_of_toycode` + `ToyRes (d_ret n v) → v ≡ ret0v`; O5 `theight`/`ToyCtx`/`LiveToy`/`ToyState`, `step_toy_enter` strict decrease, `run_terminates_toy2` from `InToy` + `ResProof` with no `RootFuel` hypothesis; O6 `ending_toy` (every ending is `returned ret0v` or `aborted table_overflow`, never `aborted stack_overflow`, with `∥ MayEndAs K_toy o tr ∥₁`); O7 `has_res_toy`, `has_res : InToy p code → ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B`, `has_res_HasRes : HasRes T p w code K_toy B`; remaining: `HasRes` for arbitrary `K` not proved (only `K_toy` closed), `Term`'s old `RootFuel` unused, `table_exhausts` classified as `aborted table_overflow` not proved impossible; **729 declarations** |
| [`docs-729-2026-12-24.md`](docs-729-2026-12-24.md) | Status-doc reconciliation to the 729 state: files changed, old→new claims, unresolved items |
| [`l2sim-inhabit-2026-12-24.md`](l2sim-inhabit-2026-12-24.md) | `ToyProgram.antt` (35): concrete `leafDecls`/`leafFunction`/`leafCode`/`leafProgram`, **`intoy_uninhabited : (p) (code) → InToy p code → ⊥`** (legacy `InToy` uninhabitable: `enter_all` vs arbitrary `generic_args`, prologue `frame (tablesTree inner)`/`frame (node fault)` not `ToyCode`); `L2SimInhabit.antt` (47): `flatCert`/`callCode`/`callRun`/`validCall`/`phiAgreeCall`/`validNoCallFaultCall`, `stutterRun`, `callR`, `l2simCall` (all eight `L2Sim` fields), `l2simCallNoStackFault`, `l2simCallBundle`, `phiCallBudget`/`flatCallFitsMir`/`concreteFlatCallFits`; limits: `callR` constant, pure-stutter `stutterRun` lacking `Starts_B`/`Runs_B`/`FairB`, no genuine halting flat/tree simulation; **835 declarations in 17 modules** |
| [`intoy-fix-2026-12-24.md`](intoy-fix-2026-12-24.md) | `InToyFix.antt` (60): repaired wrapper-aware `InToyR` parameterised by `Admitted`; `tablesLayer`/`wrap`/`ToyCodeW` (`tw_tables`)/`toycode_to_W`/`wrap_code_toy`/`enter_agreement`/`enter_code_toy`; concrete `NilArgs`/`leafBody`/`leafInToy` (`builds_tables=false`) and `leafInToyTables` (`builds_tables=true`), `leaf_denotation_nil` `frame ret0` / `leaf_denotation_tables` `frame (tablesLayer ret0)`, `leaf_wrap_false_code`; `zero_w`/`wrap_res`/`leaf_row`/`leafResProof` (all `B`)/`leaf_wrapped_res(_tables)`; legacy `Toy.InToy` untouched/deprecated; remaining: main theorems still take legacy `InToy`; port `step_match`/`root_lm`/`HasRes` needs admitted-argument invariants in `ResMatch`/`LiveToy`, wrapper-aware `ToyRes`/`ToyCodeW`, `ToyArgs` → concrete admission; `codeP0`–`codeP3` idealised; concrete `Keep_B`/`Theorem1` witnesses open; **895 declarations in 18 modules** |
| [`keepbe-2026-12-24.md`](keepbe-2026-12-24.md) | `KeepBE.antt` (89) + `Replay` 79→85 (+`OldBy`/`OldMIRStep`/`OldStepE`/`OldStepBE`/`replay_by_old`/`replay_step_old`) + `HasRes` 89→90 (+`toycode_root_call_eq`) + `Theorem1Closed` 14→12 (`OldStepE`/`OldStepBE` moved to `Replay`): `ToyStateInv`, `toy_step_inv`/`toy_inv_start`/`toy_run_inv`/`toy_run_old`, `old_to_nse`/`toy_nse_to_old` (`NotStackExhaustStep ↔ OldMIRStep` for toy states); `live_match_call_fits`/`match_call_fits` (CallFits from `ResProof` credit); `replay_run_res`/`replay_has_res` (four `Keep_BE` clauses with no old-only premise/`CallFitsRun`/`NoSpawnStep`, conditional on `NotStackExhaustStep`); fairness `runOf`/`toy_in_calls_false`/`toy_is_runnable`/`mover_some_schedules`/`fair_to_fairMIR` (`IsFair` → `FairMIR`)/`fairMIR_to_fairBE`/`fair_to_fairBE`/`may_block_toy`/`fair_to_fairBE_may_block`/`replay_has_res_fair`; `keep_BE_false` (unrestricted `Keep_BE` over arbitrary `RunBE` false: toy frame node is a stack-exhaust site); remaining: `NotStackExhaustStep` exact run hypothesis (not derivable from `InToy`/`ToyCode` alone), executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`), concrete `Program`/`InToy`/`ResProof`/`T1Hyp_toy` inhabitants, `L2Sim`/`Valid` bridge, `L3`/`NoResidualAbort`/`MayEndAs` inhabitants; **989 declarations in 19 modules** |
| [`eval-harness-2026-12-24.md`](eval-harness-2026-12-24.md) + [`../prototype/eval/`](../prototype/eval/) | Dry-run E1'–E12' evaluation harness: runner + manifest generator/verifier + static preregistration tables + captured 753/15 toy check log; **125 rows (69 pass, 0 fail, 56 blocked)**; deterministic manifest (byte-identical reruns); parses captured log, never invokes `antt`; all rows labelled dry-run, **not paper evaluation results**; blocked rows: no compiled Rattle binary, no real ELF, no analyzer/verifier pipeline/codegen configs/corpus, runtime unbuilt, full artifact/repro absent |
| [`concrete-t1-2026-12-24.md`](concrete-t1-2026-12-24.md) | `ConcreteT1.antt` (87, `ff8908f`): concrete 4-step leaf run `leafRun`/`leafStarts`/`leafFair`/`leafRuns`, `leafKeepConcrete` (no-fault/no-abort/full ending/total ending), concrete leaf `ResProof`s `leafResProofNil`/`leafResProofToyArgs`/`leafResProof64`, concrete L3 fields `leafExec`/`leafHandshakeCode`/`leafBuilt`/`leafInput`/`leafErun`/`leafFairNonKilled`/`leafHandshakeOk`/`leafEnvLedger`/`leafRunOf`/`leafWitness`/`leafExplains`, `LeafT1Concrete`/`leafT1Concrete`, `T1HypR_toy`/`leafHypR_from`, `leafHypToyL3_uninhabited`, `theorem1_leaf_toy`; remaining: `L3m : L3ModelL3`, `H : HypToyL3` (legacy, uninhabited), `T1HypR_toy` `is_built`/`handshake_code` (universal over `Exec`), `no_residual`; **1076 declarations in 20 modules** |
| [`port-intoyr-2026-12-24.md`](port-intoyr-2026-12-24.md) | `PortR.antt` (171, `a116825`) + `InToyFix` 60 → 62: `ToyCodeA`/`CodeAdm`/`InToyR.code_adm`; wrapper-aware `ToyResR`/`ResMatchR`/`ResCtxR`/`LiveMatchR`/`MatchStateR`; `resmatchR_of_res_codeA`/`toy_res_of_codeA`; `step_match`/`stepB_match`/`run_match`/`root_lm`/`init_match`/`starts_match`; `no_calls_fault`/`no_stack_fault`/`no_stack_abort`/`keep_no_faults`/`has_res_no_faults`; `theightR`/`step_toy_enter`/`run_terminates_toy2`/`ending_toy`; `has_res`/`has_res_HasRes` for `InToyR`; concrete `leaf_keep_R`/`leaf_keep_tables_R` (`Keep_BR PortNilArgs`), `leafInvR`/`leafRequiresR`; remaining: legacy `Toy.InToy` and legacy theorems untouched/vacuous, `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`, `codeP0`–`codeP3` have no concrete `InToyR` inhabitants, no concrete `Runs_B`/`FairB`/`Starts_B` leaf run in `PortR`, `HasRes` for arbitrary `K` open; **1249 declarations in 21 modules** |
| [`vacuity-audit-2026-12-24.md`](vacuity-audit-2026-12-24.md) | `Vacuity.antt` (92, `d75d952`): emptiness `t1hyp_empty`/`t1hyp_toy_empty` (`HypL3`/`HypToyL3` empty), `keepBE_leaf_false` (`Keep_BE leafProgram toy_w K B → ⊥` for all `K`/`B`), `keepB_leaf_zero_false` (`Keep_B` at `B = 0`), `enter_leaf_never_abortTree` (leaf `henter` empty); vacuous `theorem1Statement_witness`/`hasRes_witness`/`hasResNoFaults_witness`; inhabited `Starts_B`/`RunB`/`FairB`/`Runs_B`/`Ends`/`NoStackFault`/`NoStackAbort`/`RequiresToy`/`ToyArgs`/`ResProof`/`Res`/`ResRow`/`ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`/L3 records/`Term` fuel records; unknown: `SequentialSubset`/`RunOf` (inhabited at leaf by `ConcreteT1`), `NoResidualAbort`, `MeetsClaim_φ`, `L3Model`, general `henter`, `Keep_B` high `B`; **1341 declarations in 22 modules** |
| [`docs-1341-2026-12-24.md`](docs-1341-2026-12-24.md) | Status-doc reconciliation to the 1341 state: files changed, old→new claims, unresolved items |
| [`portr2-2026-12-24.md`](portr2-2026-12-24.md) | `PortR2.antt` (124, `1f3068e`): `InToyR` port of the old-only replay/`Keep_BR`/fairness/Theorem 1 wiring; `ToyCallersR`/`ToyThreadR`/`ToyStateInvR`, `toy_step_inv_R`/`toy_inv_start_R`/`toy_run_inv_R`/`toy_run_old_R`/`toy_no_spawn_R`, `ToyOldStep`/`replay_step_R` (table-overflow exhaust replayed as old `table_exhausts`), `toy_step_old_MIR_R`/`toy_run_old_MIR_R` under `¬ TableExhaustStep`, `replay_run_res_R`/`replay_has_res_R`/`has_res_old_keep_BE_R`/`replay_has_res_fair_R`, `fair_to_fairMIR_R`/`fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`fair_to_fairBE_may_block_R`, `Keep_BE_R`/`keep_BE_R_false`, `T1HypR`/`T1HypR_toy`/`T1CoreR`/`T1HypR_close`/`theorem1_restricted_R`/`theorem1_restricted_closed_R`/`theorem1_at_witness_R`/`_core_R`/`_toy_R`/`theorem1_with_mir_keep_R`, `theorem1_l3_R`/`theorem1_l3_toy_R`, concrete leaf `leaf_keep_toyw_R : (B) → 64 ≤ B → Keep_BR PortNilArgs leafProgram toy_w K_toy B`, `leafWitnessR`, `leafHypR_toy_from`, `leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (all concrete except `NoResidualAbort K_toy leafProgram`), `theorem1_leaf_toy_R` (also `is_built`/`handshake_code` universal over `Exec`), `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`), `theorem1_leaf_toy_R_from_L3`, `witness_fails_keep_BR`/`witness_fails_keep_BR_leaf` (`Keep_BR` empty for `B < 64`; threshold sharp at 64); visibility-only `pub` in `PortR`/`ConcreteT1`/`Theorem1L3`/`Witness`, `pub mod PortR2`; legacy modules intact; **1465 declarations in 23 modules** |
| [`artifact-2026-12-24.md`](artifact-2026-12-24.md) | Initial `artifact/` package skeleton report (commit `9cc291f`; superseded by the refresh reports): package was refreshed to 1545/24 in `a43e8fd` (129 checksum entries, `RESULT: PASS`) and has since been refreshed to the 1694/27 state (`M1-toy-partial-1694`, 1694 declarations / 27 modules including `P03Concrete` 83; commit `9d71b1f`, 139 checksum entries, `RESULT: PASS`; refreshed to 1701/27 in commit `5e22a45` (`M1-toy-partial-1701`, 141 checksum entries, `RESULT: PASS`), refreshed to 1734/28 in commit `e212334` (`M1-toy-partial-1734`, 144 checksum entries, `RESULT: PASS`), refreshed to 1735/28 in commit `a7efc79` (`M1-toy-partial-1735`, 145 checksum entries, `RESULT: PASS`), refreshed to 1803/31 (`M1-toy-partial-1803`, 157 checksum entries, `RESULT: PASS`) and refreshed to 1806/32 (`M1-toy-partial-1806`, 1806 declarations / 32 modules including `ResK` 43, `H1StepMatch` 9, `H1StepSound` 2 and `L2SimHalting` 17; 2026-12-26 pass, 160 checksum entries, `RESULT: PASS`) for the 1806/32 library) (see `artifact/README.md`); `verify.py` scans the current tree statically (24 modules/1545 at that refresh; now 32 modules/1806 at the artifact snapshot), 27/27 budget tests, 97/97 cert-checker tests, dry-run eval 125 rows 69 pass/0 fail/56 blocked, and manifest generation; never invokes `antt`; not P3.5 build output or paper results |
| [`docs-1465-2026-12-24.md`](docs-1465-2026-12-24.md) | Status-doc reconciliation to the 1465 state (PortR2 + artifact package): files changed, old→new claims, unresolved items |
| [`leaf-close-2026-12-24.md`](leaf-close-2026-12-24.md) | `LeafClose.antt` (80, `8f8487a`): `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` via finite reachability (`LcReach`, `lcStepReach`, `lcStepsReach`, `lcStartEq`, `lcNoAbortKind`, `lcNoAbortAt`); universal `is_built`/`handshake_code` refuted (`lcNotUniversalBuilt`, `lcNotUniversalHandshake`, exact obstruction `lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake`); concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`; `lcLeafReplay`; fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining hypotheses beyond `R`, `T`, `it`); **1545 declarations in 24 modules** |
| [`docs-1545-2026-12-25.md`](docs-1545-2026-12-25.md) | Status-doc reconciliation to the 1545 state (LeafClose): files changed, old→new claims, unresolved items |
### 2026-12-24 final batch (989)

New since the 753 pass:

| File | Scope |
|---|---|
| [`l2sim-inhabit-2026-12-24.md`](l2sim-inhabit-2026-12-24.md) | `ToyProgram.antt` (35, `9e0d50b`) + `L2SimInhabit.antt` (47, `9e0d50b`): concrete leaf `Program`, `intoy_uninhabited` (legacy `InToy` uninhabited), concrete flat/MIR runs and degenerate `l2simCall` inhabiting `L2Sim` (all 8 fields), `l2simCallNoStackFault`, `concreteFlatCallFits`; **835 declarations in 17 modules** |
| [`intoy-fix-2026-12-24.md`](intoy-fix-2026-12-24.md) | `InToyFix.antt` (60, `503de89`): wrapper-aware inhabited `InToyR` (`leafInToy`, `leafInToyTables`), `ToyCodeW`/`toycode_to_W`, `wrap_res`, concrete `leafResProof` on `NilArgs` for every `B`, `leaf_wrapped_res(_tables)`; legacy `InToy` untouched; **895 declarations in 18 modules** |
| [`keepbe-2026-12-24.md`](keepbe-2026-12-24.md) | `KeepBE.antt` (89, `503de89`) + `Replay` +6, `HasRes` +1, `Theorem1Closed` −2: old-only replay lemmas, toy invariant, `old_to_nse`/`toy_nse_to_old`, per-run `Keep_BE` clauses without old-only premise/`CallFitsRun`/`NoSpawnStep`, `IsFair` → `FairMIR` → `FairBE` bridge, credit-based `CallFits`, `keep_BE_false`; **989 declarations in 19 modules** |
| [`eval-harness-2026-12-24.md`](eval-harness-2026-12-24.md) + [`../prototype/eval/`](../prototype/eval/) | Dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked), manifest generator, deterministic; not paper results; no `antt` run |
| [`docs-989-2026-12-24.md`](docs-989-2026-12-24.md) | Status-doc reconciliation to the 989 state: files changed, old→new claims, unresolved items |

2026-12-24 status (989):

- **Library is green at 989 declarations in 19 modules** (Allow 6, Check 111, HasRes 90,
  InToyFix 60, KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, Lib 0, Replay 85, ResJudge 4,
  StackMachine 72, Term 70, Theorem1 16, Theorem1Closed 12, Theorem1L3 7, Toy 124,
  ToyProgram 35, Witness 57), 0 rejected, 0 holes; 180 dependency modules; repo and checker
  tree byte-identical, LF-only, no BOM, no `axiom`/`postulate`/`opaque`/`sorry`/`admit`.
  Exact command: `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1
  logic\stack\src` (exit 0, ~8 s; warnings unused-import only; verified at commit `503de89`).
- **Legacy `InToy` is proved uninhabited** (`ToyProgram.intoy_uninhabited : (p) (code) →
  InToy p code → ⊥`), so legacy-`InToy` theorems (`has_res`, `step_match`/`run_match`,
  `Witness`, `T1Hyp.in_toy`) are vacuous. `HasRes.antt` (90) still proves `has_res` for
  `K_toy` under legacy `InToy`; `HasRes` for arbitrary `K` is not proved (`Theorem1.antt`
  still takes it as a hypothesis). `InToyFix.antt` (60) defines the repaired wrapper-aware
  `InToyR` and inhabits it with `leafInToy` (`builds_tables=false`) and `leafInToyTables`
  (`builds_tables=true`) on `NilArgs`, with concrete `leafResProof` for every `B`; the main
  theorems are not yet ported (need admitted-argument invariants in `ResMatch`/`LiveToy`,
  wrapper-aware `ToyRes`/`ToyCodeW`, `ToyArgs` → concrete admission; `codeP0`–`codeP3`
  idealised; concrete `Keep_B`/`Theorem1` witnesses open).
- `L2SimInhabit.antt` (47) inhabits `L2Sim` with `l2simCall` (all eight fields on concrete
  `flatCert`/`callCode`/`callRun`/`validCall`/`phiAgreeCall`/`validNoCallFaultCall` and
  `stutterRun`/`callR`), proves `l2simCallNoStackFault`/`l2simCallBundle`/`concreteFlatCallFits`;
  the inhabitation is degenerate (`callR` constant across `t`; `stutterRun` is pure stutter
  with no `Starts_B`/`Runs_B`/`FairB`; no genuine halting flat/tree simulation). `Valid`/
  `PhiAgree` are carried but unused in the B4 proof and `flatCallFitsMir`; `valid_sound` →
  `Keep_B` remains open.
- `KeepBE.antt` (89) proves `ToyStateInv`/`toy_step_inv`/`toy_run_inv`/`toy_run_old`,
  `old_to_nse`/`toy_nse_to_old`, credit-based `live_match_call_fits`/`match_call_fits`
  (`CallFits` discharged), `replay_run_res`/`replay_has_res` (four `Keep_BE` clauses with no
  old-only premise/`CallFitsRun`/`NoSpawnStep`, conditional on `NotStackExhaustStep`),
  `fair_to_fairMIR` (trusted `IsFair` → `FairMIR`), `fairMIR_to_fairBE`/`fair_to_fairBE`/
  `may_block_toy`/`fair_to_fairBE_may_block`/`replay_has_res_fair`, and `keep_BE_false`
  (`Keep_BE` over arbitrary `RunBE` is false: toy frame nodes are stack-exhaust sites).
  `Replay` (85) adds `OldBy`/`OldMIRStep`/`OldStepE`/`OldStepBE`/`replay_by_old`/
  `replay_step_old`; `HasRes` (90) adds `toycode_root_call_eq`; `Theorem1Closed` (12) drops
  the moved `OldStepE`/`OldStepBE`. Open: `NotStackExhaustStep` remains the exact run
  hypothesis (not derivable from `InToy`/`ToyCode` alone), executable/MIR correspondence
  (`RunOf`/`Explanation` → `MIRRun`), concrete inhabitants, `FairMIR`→`IsFair` inverse not
  claimed, old-only bridge still conditional.
- `prototype/eval/` is a **dry-run** evaluation harness: 125 rows (69 pass, 0 fail, 56
  blocked), deterministic manifest generator/verifier, static preregistration tables,
  captured 753/15 toy check log; it never invokes `antt` and its rows are harness-shape
  checks, not paper results. `prototype/manifest/` (sample output only), `prototype/budget/`
  (27/27 tests), `prototype/cert-checker/` (79/79 tests; reference model only) unchanged in
  status. Runtime copies `D:\rq1-work\runtime-handshake` and `D:\rq1-work\work-runtime` are
  unbuilt/unproved. No proved analyzer, real x86 checker, runtime preamble or executable
  evaluation exists; M1 is not green.

### 2026-12-24 late batch

Landed:

| File | Scope |
|---|---|
| [`thm1-wire-2026-12-24.md`](thm1-wire-2026-12-24.md) | Theorem 1 wiring in `D:\rq1-work\work-thm1wire` (commit `ba8b7c2`): `Theorem1.antt` 13 → 16 (`T1Hyp_toy`, `T1Hyp_close`, `theorem1_restricted_closed`; `has_res` derived from `HasRes.has_res_HasRes` for `K_toy`); `Theorem1Closed.antt` (14: `replay_keep_BE`, `OldStepE`/`OldStepBE`/`old_to_stepB`/`old_is_move`/`old_runB`/`old_runs_B`/`old_keep_BE`, `has_res_old_keep_BE`, `replay_has_res_old`); `Theorem1L3.antt` (7: `l2model_l3`, `theorem1_l3`, `theorem1_l3_toy`); **753 declarations in 15 modules**; open: `Keep_BE`/`HasRes` over the extended `StepBE` repertoire (old-only premise still required), `theorem1_l3_toy` conditional on `L3ModelL3`/`HypToyL3`/run premises, no concrete inhabitants for `Exec`/`Handshake_code`/`IsBuiltFrom_φ`/`SequentialSubset`/`RunOf`/`NoResidualAbort`/`InToy`/`ResProof` |
| [`runtime-fixes-2026-12-24.md`](runtime-fixes-2026-12-24.md) | Source-level fixes in `D:\rq1-work\work-runtime` (22 files, +192/−67): `MainReserveAtLeast`/`counts_main_reserve`, `is_for`/`with_main_runtime_reserve` checks, bootstrap `0 (reserve + 16)`, tied constants (`entry_bytes`/`signal_envelope`/`GivesUp`/`reserved_stack`), startup `X_rt` lemma stub (`startup_table_bytes = 3904`, `StartupFitsReserve`, `startup_fits_default`), mechanical arity propagation across 22 files; **still unbuilt**; stale runtime theory/answer proofs listed for re-proof/regeneration before merge |
| [`cert-checker-2026-12-24.md`](cert-checker-2026-12-24.md) | Python 3 stdlib `rq1-stack-cert/1` checker prototype in `D:\rq1-work\work-checker` (copied to `prototype/cert-checker/`): canonical JSON, ELF64 reader, x86-64 decoder subset, `V(E,C)` with corrected budget arithmetic (`reserve == 4112`, `E_rt >= 16`, `threshold = B_root + E_rt + E_sig`), interval post-fixpoint, probe policies (`claim`/`explicit`), 50 frozen codes, reference analyzer for small fixtures; **79/79 tests pass** (`python -m unittest discover -s tests` from `prototype/cert-checker`); gaps: decoder subset limits, P2 window in both policies, analyzer no widening/dynamic/register jump tables, A14 tested at 65,537 targets; reference model only, not the proved checker |
| [`docs-753-2026-12-24.md`](docs-753-2026-12-24.md) | Status-doc reconciliation to the 753 state: files changed, old→new claims, unresolved items |

2026-12-24 status (753; superseded by the 989 final-batch status above):

- **Library is green at 753 declarations in 15 modules** (Allow 6, Check 111, HasRes 89,
  L2Sim 54, L3 50, Lib 0, Replay 79, ResJudge 4, StackMachine 72, Term 70, Theorem1 16,
  Theorem1Closed 14, Theorem1L3 7, Toy 124, Witness 57), 0 rejected, 0 holes; 180 dependency
  modules; repo and checker tree byte-identical, LF-only, no BOM, no
  `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact command: `antt.exe check --arena-nodes
  33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src` (exit 0, ~8 s; warnings
  unused-import only).
- `has_res` is proved for `K_toy` (`HasRes.antt`); `HasRes` for arbitrary `K` is not proved
  (`Theorem1.antt` still takes it as a hypothesis). `Theorem1Closed.antt` proves
  `replay_keep_BE` and the old-only bridge (`has_res_old_keep_BE`/`replay_has_res_old`), but
  `Keep_BE`/`HasRes` over the extended `StepBE` repertoire (without the old-only premise)
  remains open. `L2Sim` is not inhabited; `FairMIR` is not connected to trusted `IsFair`;
  `NotStackExhaustStep`/`CallFits` are not discharged from `ResProof`/L2; no concrete
  `Program`/`InToy`; `Term`'s old `RootFuel` is unused; `table_exhausts` is classified as
  `aborted table_overflow`, not proved impossible.
- `L3.antt` defines the executable-side records (`Handshake_code`, `Handshake_ok`,
  `TableAgree`, `IsBuiltFrom_φ`, `Requires`, `Side`, `SequentialSubset`, `RunOf`,
  `EnvLedger`, `FairNonKilled`, `NoResidualAbort`, `ResidualLedger`, `MeetsClaim_φ`) and
  proves the handshake arithmetic lemmas; the records lack concrete `Program`/ELF/run
  inhabitants. `Theorem1L3.antt` instantiates Theorem 1 at those definitions (`l2model_l3`,
  `theorem1_l3`, `theorem1_l3_toy`), conditional on `L3ModelL3`/`HypToyL3` and the run
  premises. The runtime copies `D:\rq1-work\runtime-handshake` and `D:\rq1-work\work-runtime`
  are not built/re-proved; `work-runtime` applies the review fixes at source level and still
  needs re-proof/regeneration of stale runtime theory/answer proofs before merge.
- `prototype/manifest/` holds the Python stdlib manifest-generator prototype (sample
  log/manifest; not the P3.5 generated output). `prototype/cert-checker/` holds the Python 3
  stdlib `rq1-stack-cert/1` checker prototype (79/79 tests; reference model only, decoder
  subset/P2 window/analyzer gaps). `prototype/budget/` still passes 27/27 tests. No proved
  analyzer, real x86 checker, runtime preamble or executable evaluation harness exists (only
  the dry-run `prototype/eval/` skeleton, 125 rows: 69 pass, 0 fail, 56 blocked); M1 is not
  green.

### 2026-12-24 closing batch (1341)

New since the 989 pass:

| File | Scope |
|---|---|
| [`concrete-t1-2026-12-24.md`](concrete-t1-2026-12-24.md) | `ConcreteT1.antt` (87, `ff8908f`): concrete 4-step leaf run `leafRun`/`leafStarts`/`leafFair`/`leafRuns`, `leafKeepConcrete` (no-fault, no-abort, full ending and total-ending clauses), concrete leaf `ResProof`s (`leafResProofNil`/`leafResProofToyArgs`/`leafResProof64`), concrete L3 fields (`leafExec`/`leafHandshakeCode`/`leafBuilt`/`leafInput`/`leafErun`/`leafFairNonKilled`/`leafHandshakeOk`/`leafEnvLedger`/`leafRunOf`/`leafWitness`/`leafExplains`), `LeafT1Concrete`/`leafT1Concrete`, `T1HypR_toy`/`leafHypR_from`, `leafHypToyL3_uninhabited`, `theorem1_leaf_toy`; remaining: `L3m : L3ModelL3`, `H : HypToyL3` (legacy, uninhabited), `T1HypR_toy` `is_built`/`handshake_code` (universal over `Exec`), `no_residual`; **1076 declarations in 20 modules** |
| [`port-intoyr-2026-12-24.md`](port-intoyr-2026-12-24.md) | `PortR.antt` (171, `a116825`) + `InToyFix` 60 → 62: `ToyCodeA`/`CodeAdm`/`InToyR.code_adm`; wrapper-aware `ToyResR`/`ResMatchR`/`ResCtxR`/`LiveMatchR`/`MatchStateR`; `resmatchR_of_res_codeA`/`toy_res_of_codeA`; `step_match`/`stepB_match`/`run_match`/`root_lm`/`init_match`/`starts_match`; `no_calls_fault`/`no_stack_fault`/`no_stack_abort`/`keep_no_faults`/`has_res_no_faults`; `theightR`/`step_toy_enter`/`run_terminates_toy2`/`ending_toy`; `has_res`/`has_res_HasRes` for `InToyR`; concrete `leaf_keep_R`/`leaf_keep_tables_R` (`Keep_BR PortNilArgs`), `leafInvR`/`leafRequiresR`; remaining: legacy `Toy.InToy` and legacy theorems untouched/vacuous, `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`, `codeP0`–`codeP3` have no concrete `InToyR` inhabitants, no concrete `Runs_B`/`FairB`/`Starts_B` leaf run in `PortR`, `HasRes` for arbitrary `K` open; **1249 declarations in 21 modules** |
| [`vacuity-audit-2026-12-24.md`](vacuity-audit-2026-12-24.md) | `Vacuity.antt` (92, `d75d952`): emptiness `t1hyp_empty`/`t1hyp_toy_empty` (`HypL3`/`HypToyL3` empty), `keepBE_leaf_false` (`Keep_BE leafProgram toy_w K B → ⊥` for all `K`/`B`), `keepB_leaf_zero_false` (`Keep_B` at `B = 0`), `enter_leaf_never_abortTree` (leaf `henter` empty); vacuous `theorem1Statement_witness`/`hasRes_witness`/`hasResNoFaults_witness`; inhabited `Starts_B`/`RunB`/`FairB`/`Runs_B`/`Ends`/`NoStackFault`/`NoStackAbort`/`RequiresToy`/`ToyArgs`/`ResProof`/`Res`/`ResRow`/`ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`/L3 records/`Term` fuel records; unknown: `SequentialSubset`/`RunOf` (inhabited at leaf by `ConcreteT1`), `NoResidualAbort`, `MeetsClaim_φ`, `L3Model`, general `henter`, `Keep_B` high `B`; **1341 declarations in 22 modules** |
| [`docs-1341-2026-12-24.md`](docs-1341-2026-12-24.md) | Status-doc reconciliation to the 1341 state: files changed, old→new claims, unresolved items |
| [`portr2-2026-12-24.md`](portr2-2026-12-24.md) | `PortR2.antt` (124, `1f3068e`): `InToyR` port of the old-only replay/`Keep_BR`/fairness/Theorem 1 wiring; `ToyCallersR`/`ToyThreadR`/`ToyStateInvR`, `toy_step_inv_R`/`toy_inv_start_R`/`toy_run_inv_R`/`toy_run_old_R`/`toy_no_spawn_R`, `ToyOldStep`/`replay_step_R` (table-overflow exhaust replayed as old `table_exhausts`), `toy_step_old_MIR_R`/`toy_run_old_MIR_R` under `¬ TableExhaustStep`, `replay_run_res_R`/`replay_has_res_R`/`has_res_old_keep_BE_R`/`replay_has_res_fair_R`, `fair_to_fairMIR_R`/`fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`fair_to_fairBE_may_block_R`, `Keep_BE_R`/`keep_BE_R_false`, `T1HypR`/`T1HypR_toy`/`T1CoreR`/`T1HypR_close`/`theorem1_restricted_R`/`theorem1_restricted_closed_R`/`theorem1_at_witness_R`/`_core_R`/`_toy_R`/`theorem1_with_mir_keep_R`, `theorem1_l3_R`/`theorem1_l3_toy_R`, concrete leaf `leaf_keep_toyw_R : (B) → 64 ≤ B → Keep_BR PortNilArgs leafProgram toy_w K_toy B`, `leafWitnessR`, `leafHypR_toy_from`, `leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (all concrete except `NoResidualAbort K_toy leafProgram`), `theorem1_leaf_toy_R` (also `is_built`/`handshake_code` universal over `Exec`), `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`), `theorem1_leaf_toy_R_from_L3`, `witness_fails_keep_BR`/`witness_fails_keep_BR_leaf` (`Keep_BR` empty for `B < 64`; threshold sharp at 64); visibility-only `pub` in `PortR`/`ConcreteT1`/`Theorem1L3`/`Witness`, `pub mod PortR2`; legacy modules intact; **1465 declarations in 23 modules** |
| [`artifact-2026-12-24.md`](artifact-2026-12-24.md) | Initial `artifact/` package skeleton report (commit `9cc291f`; superseded by the refresh reports): package was refreshed to 1545/24 in `a43e8fd` (129 checksum entries, `RESULT: PASS`) and has since been refreshed to the 1694/27 state (`M1-toy-partial-1694`, 1694 declarations / 27 modules including `P03Concrete` 83; commit `9d71b1f`, 139 checksum entries, `RESULT: PASS`; refreshed to 1701/27 in commit `5e22a45` (`M1-toy-partial-1701`, 141 checksum entries, `RESULT: PASS`), refreshed to 1734/28 in commit `e212334` (`M1-toy-partial-1734`, 144 checksum entries, `RESULT: PASS`), refreshed to 1735/28 in commit `a7efc79` (`M1-toy-partial-1735`, 145 checksum entries, `RESULT: PASS`), refreshed to 1803/31 (`M1-toy-partial-1803`, 157 checksum entries, `RESULT: PASS`) and refreshed to 1806/32 (`M1-toy-partial-1806`, 1806 declarations / 32 modules including `ResK` 43, `H1StepMatch` 9, `H1StepSound` 2 and `L2SimHalting` 17; 2026-12-26 pass, 160 checksum entries, `RESULT: PASS`) for the 1806/32 library) (see `artifact/README.md`); `verify.py` scans the current tree statically (24 modules/1545 at that refresh; now 32 modules/1806 at the artifact snapshot), 27/27 budget tests, 97/97 cert-checker tests, dry-run eval 125 rows 69 pass/0 fail/56 blocked, and manifest generation; never invokes `antt`; not P3.5 build output or paper results |
| [`docs-1465-2026-12-24.md`](docs-1465-2026-12-24.md) | Status-doc reconciliation to the 1465 state (PortR2 + artifact package): files changed, old→new claims, unresolved items |
2026-12-24 closing status (1341):

- **Library is green at 1341 declarations in 22 modules** (Allow 6, Check 111, ConcreteT1 87,
  HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, Lib 0, PortR 171,
  Replay 85, ResJudge 4, StackMachine 72, Term 70, Theorem1 16, Theorem1Closed 12,
  Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92, Witness 57), 0 rejected, 0 holes; 180
  dependency modules; repo and checker tree byte-identical, LF-only, no BOM, no
  `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact command: `antt.exe check --arena-nodes
  33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src` (exit 0, ~8 s; warnings
  unused-import only; verified at commit `d75d952`).
- **History:** 989 → `ConcreteT1` 87 → 1076 (`ff8908f`) → `InToyFix` 60 → 62 + `PortR` 171 →
  1249 (`a116825`) → `Vacuity` 92 → 1341 (`d75d952`).
- **`PortR.antt` (171)** ports the toy match/HasRes layer from legacy `InToy` to the repaired
  `InToyR` (`InToyFix` 62, `code_adm`/`ToyCodeA`/`CodeAdm`): wrapper-aware `ToyResR`/
  `ResMatchR`/`ResCtxR`/`LiveMatchR`/`MatchStateR`, `step_match`/`stepB_match`/`run_match`,
  `root_lm`/`init_match`/`starts_match`, `no_calls_fault`/`no_stack_fault`/`no_stack_abort`/
  `keep_no_faults`/`has_res_no_faults`, `theightR`/`step_toy_enter`/`run_terminates_toy2`/
  `ending_toy`, `has_res`/`has_res_HasRes` for `K_toy`, and concrete non-vacuous `leaf_keep_R`/
  `leaf_keep_tables_R` (`Keep_BR PortNilArgs` for `leafProgram`/`leafProgramT`). Legacy
  `Toy.InToy` and legacy theorems remain untouched/vacuous; `Replay`/`KeepBE`/`Theorem1*`
  still take legacy `InToy`; `codeP0`–`codeP3` have no concrete `InToyR` inhabitants; no
  concrete `Runs_B`/`FairB`/`Starts_B` leaf run in `PortR`; `HasRes` for arbitrary `K` open.
- **`ConcreteT1.antt` (87)** gives a concrete 4-step leaf run (`leafStarts`/`leafRun`/
  `leafFair`/`leafRuns`), `leafKeepConcrete` (no-fault, no-abort, full ending and total-ending
  clauses), concrete leaf `ResProof`s (`leafResProofNil`/`leafResProofToyArgs`/
  `leafResProof64`), concrete L3 fields (`leafExec`/`leafHandshakeCode`/`leafBuilt`/
  `leafInput`/`leafErun`/`leafFairNonKilled`/`leafHandshakeOk`/`leafEnvLedger`/`leafRunOf`/
  `leafWitness`/`leafExplains`), `LeafT1Concrete`/`leafT1Concrete`, `T1HypR_toy`/
  `leafHypR_from`, `leafHypToyL3_uninhabited` and `theorem1_leaf_toy` (all run/process
  premises concrete; conditional on `L3m : L3ModelL3` and `H : HypToyL3`). Open:
  `T1HypR_toy.is_built`/`.handshake_code` (universal over `Exec`) and `.no_residual`; no
  concrete `Theorem1` witness; `Keep_B`/`has_res`/`replay_has_res`/`replay_has_res_fair` not
  instantiated at the leaf (legacy `InToy` premise; `RequiresToy` admits singleton args
  unsupported by `leafFunction.parameters = []`).
- **`Vacuity.antt` (92)** proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty
  (`t1hyp_empty`/`t1hyp_toy_empty`), `Keep_BE` for `leafProgram` empty for all `K`/`B`
  (`keepBE_leaf_false`, no `InToy` premise), `Keep_B` at `B = 0` empty
  (`keepB_leaf_zero_false`), leaf `henter` empty (`enter_leaf_never_abortTree`),
  `Theorem1Statement`/`HasRes`/`HasResNoFaults` inhabited only vacuously, and supplies
  inhabited witnesses for `Starts_B`/`RunB`/`FairB`/`Runs_B`/`Ends`/`NoStackFault`/
  `NoStackAbort`/`RequiresToy`/`ToyArgs`/`ResProof`/`Res`/`ResRow`/`ResMatch`/`ResCtx`/
  `LiveMatch`/`MatchState`/L3 records/`Term` fuel records. Unknown/blocked: `SequentialSubset`
  and `RunOf` (inhabited at leaf by `ConcreteT1.leafSequential`/`leafRunOf`),
  `NoResidualAbort`, `MeetsClaim_φ`, `L3Model`, general `henter`, `Keep_B` at high `B`
  (legacy shape; `PortR.leaf_keep_R` gives `Keep_BR` for all `B`).
- **Still open:** `HasRes` for arbitrary `K`; `Replay`/`KeepBE`/`Theorem1*` on legacy
  `InToy`; `codeP0`–`codeP3` concrete `InToyR` inhabitants; a concrete `Runs_B`/`FairB`/
  `Starts_B` leaf run in `PortR`; `T1HypR_toy` `is_built`/`handshake_code`/`no_residual`; a
  concrete `Theorem1` witness; non-degenerate `L2Sim`/flat-MIR simulation; `NotStackExhaustStep`;
  executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`); unrestricted `Keep_BE`
  false (`keep_BE_false`; `Vacuity.keepBE_leaf_false`); no concrete semantic
  `Resources`/`Table` model instance; runtime copies unbuilt/unproved; dry-run
  `prototype/eval/` only (125 rows: 69 pass, 0 fail, 56 blocked; not paper results). M1 is
  not green.

### 2026-12-24 wrap-up (1465 + artifact package)

New since the 1341 pass:

| File | Scope |
|---|---|
| [`portr2-2026-12-24.md`](portr2-2026-12-24.md) | `PortR2.antt` (124, `1f3068e`): `InToyR` toy invariant and old-only steps (`ToyCallersR`/`ToyThreadR`/`ToyStateInvR`, `toy_step_inv_R`/`toy_inv_start_R`/`toy_run_inv_R`/`toy_run_old_R`/`toy_no_spawn_R`, `ToyOldStep`/`replay_step_R` replaying a `for_tables` exhaust as old `table_exhausts`, `toy_step_old_MIR_R`/`toy_run_old_MIR_R` under `¬ TableExhaustStep`); replay/`Keep_BR`/fairness (`replay_run_res_R`/`replay_has_res_R`/`has_res_old_keep_BE_R`/`replay_has_res_fair_R`, `fair_to_fairMIR_R`/`fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`fair_to_fairBE_may_block_R`, `Keep_BE_R`/`keep_BE_R_false`); Theorem 1R (`T1HypR`/`T1HypR_toy`/`T1CoreR`/`T1HypR_close`, `theorem1_restricted_R`/`theorem1_restricted_closed_R`/`theorem1_at_witness_R`/`theorem1_at_witness_core_R`/`theorem1_at_witness_toy_R`/`theorem1_with_mir_keep_R`, `HypL3R`/`HypToyL3R`/`L3ModelL3R`/`ConclL3R`/`theorem1_l3_R`/`theorem1_l3_toy_R`); concrete leaf (`leaf_keep_toyw_R : (B) → 64 ≤ B → Keep_BR PortNilArgs leafProgram toy_w K_toy B`, `leafWitnessR`, `leafHypR_toy_from`, `leafT1CoreR_from`, `theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy leafProgram`, `theorem1_leaf_toy_R`, `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`), `theorem1_leaf_toy_R_from_L3`); witness (`witness_fails_keep_BR`/`witness_fails_keep_BR_leaf`, `Keep_BR` empty for `B < 64`, threshold sharp at 64); visibility-only `pub` in `PortR`/`ConcreteT1`/`Theorem1L3`/`Witness`; **1465 declarations in 23 modules** |
| [`artifact-2026-12-24.md`](artifact-2026-12-24.md) + [`../artifact/`](../artifact/) | Initial `artifact/` package skeleton report (commit `9cc291f`; superseded by the refresh reports): package was refreshed to 1545/24 in `a43e8fd` (129 checksum entries, `RESULT: PASS`) and has since been refreshed to the 1694/27 state (`M1-toy-partial-1694`, 1694 declarations / 27 modules including `P03Concrete` 83; commit `9d71b1f`, 139 checksum entries, `RESULT: PASS`; refreshed to 1701/27 in commit `5e22a45` (`M1-toy-partial-1701`, 141 checksum entries, `RESULT: PASS`), refreshed to 1734/28 in commit `e212334` (`M1-toy-partial-1734`, 144 checksum entries, `RESULT: PASS`), refreshed to 1735/28 in commit `a7efc79` (`M1-toy-partial-1735`, 145 checksum entries, `RESULT: PASS`), refreshed to 1803/31 (`M1-toy-partial-1803`, 157 checksum entries, `RESULT: PASS`) and refreshed to 1806/32 (`M1-toy-partial-1806`, 1806 declarations / 32 modules including `ResK` 43, `H1StepMatch` 9, `H1StepSound` 2 and `L2SimHalting` 17; 2026-12-26 pass, 160 checksum entries, `RESULT: PASS`) for the 1806/32 library) (see `artifact/README.md`); `verify.py` scans the current tree statically (24 modules/1545 at that refresh; now 32 modules/1806 at the artifact snapshot), 27/27 budget tests, 97/97 cert-checker tests, dry-run eval 125 rows 69 pass/0 fail/56 blocked, and manifest generation; never invokes `antt`; not P3.5 build output or paper results |
| [`docs-1465-2026-12-24.md`](docs-1465-2026-12-24.md) | Status-doc reconciliation to the 1465 state: files changed, old→new claims, unresolved items |

2026-12-24 wrap-up status (1465):

- **Library is green at 1465 declarations in 23 modules** (Allow 6, Check 111, ConcreteT1 87,
  HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, Lib 0, PortR 171,
  PortR2 124, Replay 85, ResJudge 4, StackMachine 72, Term 70, Theorem1 16, Theorem1Closed 12,
  Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92, Witness 57; sum 1465), 0 rejected, 0 holes;
  180 dependency modules; repo and checker tree byte-identical, LF-only, no BOM, no
  `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact command: `antt.exe check --arena-nodes
  33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src` (exit 0, ~8.95 s; native
  code enabled; warnings unused-import only; verified at commit `1f3068e`).
- **History:** 1341 (`d75d952`) → `PortR2.antt` 124 → 1465 (`1f3068e`). `PortR2` is the
  `InToyR` port of the old-only replay/`Keep_BE`/fairness/Theorem 1 wiring: `ToyCallersR`/
  `ToyThreadR`/`ToyStateInvR`, `toy_step_inv_R`/`toy_inv_start_R`/`toy_run_inv_R`/
  `toy_run_old_R`/`toy_no_spawn_R`; `ToyOldStep`/`replay_step_R` replays a `for_tables` exhaust
  as the old decorated `table_exhausts` step so every replayed step is `OldStepBE`, with the
  literal `OldMIRStep` corollary `toy_step_old_MIR_R`/`toy_run_old_MIR_R` under
  `¬ TableExhaustStep`; `replay_run_res_R`/`replay_has_res_R`/`has_res_old_keep_BE_R`/
  `replay_has_res_fair_R` (no old-only premise/`CallFitsRun`/`NoSpawnStep`, conditional on
  `NotStackExhaustStep`); `fair_to_fairMIR_R`/`fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/
  `fair_to_fairBE_may_block_R`; `Keep_BE_R`/`keep_BE_R_false`; `T1HypR`/`T1HypR_toy`/
  `T1CoreR`/`T1HypR_close`, `theorem1_restricted_R`/`theorem1_restricted_closed_R`/
  `theorem1_at_witness_R`/`theorem1_at_witness_core_R`/`theorem1_at_witness_toy_R`/
  `theorem1_with_mir_keep_R`, `HypL3R`/`HypToyL3R`/`L3ModelL3R`/`ConclL3R`,
  `theorem1_l3_R`/`theorem1_l3_toy_R`; at the leaf `leaf_keep_toyw_R : (B) → 64 ≤ B →
  Keep_BR PortNilArgs leafProgram toy_w K_toy B`, `leafWitnessR`, `leafHypR_toy_from`,
  `leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (all fields concrete except
  `NoResidualAbort K_toy leafProgram`), `theorem1_leaf_toy_R` (also exposes universal
  `is_built`/`handshake_code`), `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`),
  `theorem1_leaf_toy_R_from_L3`, and `witness_fails_keep_BR`/`witness_fails_keep_BR_leaf`
  (`Keep_BR` empty for `B < 64`; threshold sharp at 64). Legacy
  `KeepBE`/`Replay`/`Theorem1`/`Theorem1Closed`/`Theorem1L3` remain intact and legacy-`InToy`
  shaped; visibility-only `pub` marks in `PortR`/`ConcreteT1`/`Theorem1L3`/`Witness`,
  `pub mod PortR2` in `Lib`.
- **Still open at the 1465 snapshot** (closed/refuted in `LeafClose` at 1545; see the 2026-12-25
  batch below): `NoResidualAbort K_toy leafProgram` (sole hypothesis of
  `theorem1_leaf_toy_R_core`); universal `is_built`/`handshake_code` in `theorem1_leaf_toy_R`;
  `hseq : SequentialSubset p`/`L3ModelL3R`/`HypToyL3R` in `theorem1_l3_toy_R`;
  `replay_has_res_fair_R` took `InToyR`, `ResProof ... K_toy`, `MIRRun`, `Starts_B`,
  `NotStackExhaustStep`, `IsFair (may_block it) (runOfR T r)` and `RequiresToyR` (no concrete
  leaf `MIRRun`/`IsFair`/`Starts_B` then; now instantiated by `LeafClose.lcLeafReplay` with
  `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`); `HasRes`/`Keep_BR` for arbitrary `K`
  (only `K_toy`); `codeP0`–`codeP3` concrete `InToyR` inhabitants; legacy
  `Replay`/`KeepBE`/`Theorem1*` still on legacy `InToy` (proved uninhabited);
  non-degenerate `L2Sim` (`l2simCall` constant `callR`, pure-stutter `stutterRun`, no
  `Starts_B`/`Runs_B`/`FairB`); `NotStackExhaustStep`; executable/MIR correspondence
  (`RunOf`/`Explanation` → `MIRRun`); `valid_sound` → `Keep_B`; concrete semantic
  `Resources`/`Table` instance for `Allow`; `MeetsClaim_φ`/`L3Model` unknown. At 1545
  `LeafClose` proves `lcLeafNoResidual`, refutes the universal `is_built`/`handshake_code`
  fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`/
  `lcIsBuiltToHandshake`) and proves the fully closed `theorem1_leaf_toy_R_closed`/
  `_closed_keep`.
- **Artifact package:** the `artifact/` skeleton (initial commit `9cc291f`) is now refreshed
  to the **1545/24 state** in commit `a43e8fd`: `verify.py` returns `RESULT: PASS` (static scan
  24 modules/1545 declarations, `Lib` exports 23 modules, 27/27 budget tests, 79/79
  cert-checker tests, manifest generator with stale `M1-toy-L3` stage label and heuristic
  source sum 1515 vs 1545, dry-run eval 125 rows 69 pass/0 fail/56 blocked,
  `checksums.sha256` 129 files); it never invokes `antt` and is not the P3.5 build output.
  Refresh reports: [`artifact-refresh-2026-12-24.md`](artifact-refresh-2026-12-24.md) (1465/23)
  and [`artifact-refresh-1545-2026-12-25.md`](artifact-refresh-1545-2026-12-25.md) (1545/24).
  `prototype/budget/` 27/27 tests; `prototype/cert-checker/` 79/79 tests (reference model
  only, decoder subset/P2 window/analyzer gaps); `prototype/manifest/` sample only;
  `prototype/eval/` dry-run harness only (not paper results). Runtime copies
  `D:\rq1-work\runtime-handshake` and `D:\rq1-work\work-runtime` remain unbuilt/unproved.
  No proved analyzer, real x86 checker, runtime preamble or executable evaluation exists; M1
  is not green.

## 2026-12-25 batch (1545: LeafClose)

Landed:

| File | Scope |
|---|---|
| [`leaf-close-2026-12-24.md`](leaf-close-2026-12-24.md) | `LeafClose.antt` (80, commit `8f8487a`): finite-reachability `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` (`LcReach` `lr0`–`lr5`, `lcStepReach`, `lcStepsReach`, `lcStartEq`, `lcNoAbortKind`, `lcNoAbortAt`; only allowed halt beyond `returned ret0v` is `aborted stack_overflow`; heap/table/type/user aborts unreachable); universal `is_built`/`handshake_code` refuted (`lcNotUniversalBuilt`, `lcNotUniversalHandshake`, exact obstruction `lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake : IsBuiltFrom_φ … → Handshake_code …`); concrete leaf `lcMirRun : MIRRun leafProgram worldEmpty inv0`, `lcFairMIR : FairMIR lcMirRun`, `lcFairRun : (it) → IsFair (may_block it) (runOfR T lcMirRun)`, `lcStartsB`, `lcMirNoStackExhaust`; `lcLeafReplay : (it : Assumptions) → …` instantiates `replay_has_res_fair_R` with all six output fields concrete; fully closed `theorem1_leaf_toy_R_closed : ConclL3R T … leafExec leafErun` and `theorem1_leaf_toy_R_closed_keep` (conclusion + replay package, no remaining hypotheses beyond `R`, `T`, `it`); `pub mod LeafClose` in `Lib`; **1545 declarations in 24 modules**, 0 rejected, 0 holes |
| [`docs-1545-2026-12-25.md`](docs-1545-2026-12-25.md) | Status-doc reconciliation to the 1545/24 state (LeafClose): files changed, old→new claims, unresolved items |
| [`resources-instance-2026-12-25.md`](resources-instance-2026-12-25.md) | `ResourcesInst.antt` (17, commit `30e077f`): concrete closed `modelW`/`model`/`modelR`/`modelResources`/`modelT` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`; `allowModel`/`allowModel_zero`, `allow_spend_model`/`allow_split_model`/`allow_rejoin_model` and ground 96/32 moves; `res_ret_model`, `P0_model`, `leaf_keep_R_model`, `has_res_model`; H1 "no semantic `Resources`/`Table` model instance" residual closed; still open: semantic link `Allow modelT n` ↔ `StackThread.used`/`B`/`w`, `P1_model`–`P3_model`/`rowP0_model` (P-code batch OOM at 16 GiB cap, `res_ret_model` passed at 16,376.4 MB, retry at 18 GiB possible); dependency modules 180 → 229; **1562 declarations in 25 modules** |
| [`l3model-2026-12-25.md`](l3model-2026-12-25.md) | `L3Closure.antt` (49, commit `aaabd75`): at the leaf, `HypToyL3R`/`HypL3R` refuted by the empty-preamble `lcBadExec` (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`), `L3ModelL3R` refuted via the aborting run `l3cErunAbort` (`l3cNotL3ModelL3R`), `LeafHypPointed`/`T1CoreR` inhabited (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`), `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), returned-run-restricted `l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`; `l3cLeafConcl`/`l3cTheorem1_leaf_from_L3m_only`/`l3cTheorem1_l3_toy_R_leaf`/`l3cLeafFromL3_empty`; still open: unrestricted legacy `L3ModelL3` at the leaf, arbitrary-program `L3ModelL3R`, arbitrary-`K` `Keep_B`/`HasRes`, `L2Sim` bridge; **49 declarations** |
| [`docs-cleanup-2026-12-25.md`](docs-cleanup-2026-12-25.md) | Post-`904c267` docs cleanup: `paper-outline.md`/`evaluation-plan.md` updated to 1545/24, `STACK-BOUNDED.md` links repaired, `artifact/README.md` & index fixes, remaining issues (artifact refreshed separately to the later 1694/27 state; see `artifact/README.md`) |
| [`docs-1611-2026-12-25.md`](docs-1611-2026-12-25.md) | Status-doc reconciliation to the 1611/26 state (`ResourcesInst` + `L3Closure`, library commits `30e077f` + `aaabd75`, docs at `350bd44`): files changed, old→new claims, unresolved items, artifact refreshed separately (now 1701/27 with `P03Concrete` 83 and `ResourcesInst` 24) |
| [`p03-intoyr-2026-12-25.md`](p03-intoyr-2026-12-25.md) | `P03Concrete.antt` (83, commit `4c6d887`): concrete P0 MIR `Program` `p0Program` with exact denotation `pc_denotation`/`p0_enter_eq`; handled-continuation values `pc_Cfinal_bool`/`pc_Cfinal_ret0`; formal blockers `p0_no_codeP0`/`p0_not_intoy_nil`; finding: old `codeP0`–`codeP3` cannot get concrete `InToyR` inhabitants (handled-call continuation `finish_with` vs constant `tw_call`/`ta_call`; P3 `choose (fin 1)` not MIR-producible; P1 state-dependent `loop3`; P2 recursion calls); new non-empty-argument `InToyR` inhabitant `puInToy` (`OneU8`) with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; visibility-only `pub wrap` in `InToyFix` (62 unchanged); `pub mod P03Concrete` in `Lib`; P0–P3 threshold realizations unachieved; **1694 declarations in 27 modules** |
| [`docs-1694-2026-12-25.md`](docs-1694-2026-12-25.md) | Status-doc reconciliation to the 1694/27 state (`P03Concrete`, library commit `4c6d887`, docs at `e1da0cb`): files changed, old→new claims, unresolved items, artifact 1694/27 PASS 139 checksums |
| [`artifact-refresh-2026-12-24.md`](artifact-refresh-2026-12-24.md) | Artifact package refresh to 1465/23 (`M1-toy-partial-1465`; 126 checksum entries; `verify.py` `RESULT: PASS`; `antt` not run; superseded by the 1545 refresh) |
| [`artifact-refresh-1545-2026-12-25.md`](artifact-refresh-1545-2026-12-25.md) | Artifact package refresh to 1545/24 (`M1-toy-partial-1545`; 129 checksum entries; `verify.py` `RESULT: PASS`; never invokes `antt`; supersedes the 1465 refresh) |
| [`artifact-refresh-1611-2026-12-25.md`](artifact-refresh-1611-2026-12-25.md) | Artifact package refresh targeting 1611/26, final **1694/27** (`M1-toy-partial-1694`; 139 checksum entries; `verify.py` `RESULT: PASS`; never invokes `antt`; `P03Concrete` 83 landed during the refresh, so the verifier expectations were advanced to 1694/27; supersedes the 1545 refresh) |
| [`final-audit-2026-12-25.md`](final-audit-2026-12-25.md) | Independent consistency/overclaim audit at `8f8487a` plus "still open after `904c267`"; findings F1–F18 and prioritized fix list (read-only, no `antt`) |

2026-12-25 status (1545):

- **Library is green at 1545 declarations in 24 modules** (Allow 6, Check 111, ConcreteT1 87,
  HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, LeafClose 80, Lib 0,
  PortR 171, PortR2 124, Replay 85, ResJudge 4, StackMachine 72, Term 70, Theorem1 16,
  Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92, Witness 57; sum 1545),
  0 rejected, 0 holes; 180 dependency modules; repo and checker tree byte-identical, LF-only,
  no BOM, no `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact command:
  `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src`
  (exit 0, ~14 s; warnings unused-import only; verified at commit `8f8487a`).
- **History:** 1465 (`1f3068e`) → `LeafClose.antt` 80 → 1545 (`8f8487a`); no other file
  changed except `pub mod LeafClose` in `Lib.antt`. `LeafClose` closes the remaining leaf
  hypotheses of `PortR2.theorem1_leaf_toy_R_core`: `lcLeafNoResidual : NoResidualAbort K_toy
  leafProgram`; refutes the universal `is_built`/`handshake_code` fields
  (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`, strongest
  variant `lcIsBuiltToHandshake`); supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/
  `lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`; proves the fully closed
  `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining hypotheses
  beyond `R`, `T`, `it`).
- **Still open:** `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed because their
  `T1HypR_toy` universal `is_built`/`handshake_code` fields are false over arbitrary `Exec`
  (the closed route uses `theorem1_leaf_toy_R_core`/`lcLeafReplay`); `L3ModelL3R`,
  `HypToyL3R`/legacy `HypToyL3`, general `SequentialSubset`/`L3Model`; `HasRes`/`Keep_BR` for
  arbitrary `K` (only `K_toy`); `codeP0`–`codeP3` concrete `InToyR` inhabitants; legacy
  `Replay`/`KeepBE`/`Theorem1*` still on legacy `InToy`; non-degenerate `L2Sim` (`l2simCall`
  constant `callR`, pure-stutter `stutterRun`); `NotStackExhaustStep`; executable/MIR
  correspondence (`RunOf`/`Explanation` → `MIRRun`); `valid_sound` → `Keep_B`; concrete
  semantic `Resources`/`Table` instance for `Allow`; `MeetsClaim_φ`/`L3Model` unknown;
  artifact package was refreshed to 1545/24 in commit `a43e8fd` (129 checksum entries,
  `verify.py` `RESULT: PASS`) and has since been refreshed to the 1694/27 state
  (`M1-toy-partial-1694` with `P03Concrete` 83; commit `9d71b1f`, 139 checksum entries,
  `RESULT: PASS`; see `artifact/README.md`); it never
  invokes `antt`; `prototype/eval/` remains a dry-run harness (125 rows: 69 pass, 0 fail, 56
  blocked; not paper results). Runtime copies unbuilt/unproved; no proved analyzer, real x86
  checker, runtime preamble or executable evaluation. M1 is not green.

---

## 2026-12-25 second batch (1562 → 1611: `ResourcesInst` + `L3Closure`)

New since the 1545 pass:

| File | Scope |
|---|---|
| [`resources-instance-2026-12-25.md`](resources-instance-2026-12-25.md) | `ResourcesInst.antt` (17, commit `30e077f`): concrete closed `modelW`/`model`/`modelR`/`modelResources`/`modelT` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`; `allowModel`/`allowModel_zero`; `allow_spend_model`/`allow_split_model`/`allow_rejoin_model` and ground 96/32 moves; `res_ret_model`, `P0_model`, `leaf_keep_R_model`, `has_res_model`; H1 "no semantic `Resources`/`Table` model instance" residual closed; still open: semantic link `Allow modelT n` ↔ `StackThread.used`/`B`/`w` and `P1_model`–`P3_model`/`rowP0_model` (P-code batch OOM at 16 GiB cap, `res_ret_model` passed at 16,376.4 MB, retry at 18 GiB possible); dependency modules 180 → 229; **1562 declarations in 25 modules** |
| [`l3model-2026-12-25.md`](l3model-2026-12-25.md) | `L3Closure.antt` (49, commit `aaabd75`): at the leaf, `HypToyL3R`/`HypL3R` refuted by the empty-preamble `lcBadExec` (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`), `L3ModelL3R` refuted via the aborting MIR run `l3cErunAbort` (`l3cNotL3ModelL3R`, `l3cNoWitnessAbort`), `LeafHypPointed`/`T1CoreR` inhabited (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`), `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), returned-run-restricted `l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`, `l3cLeafConcl`/`l3cTheorem1_leaf_from_L3m_only`/`l3cTheorem1_l3_toy_R_leaf`/`l3cLeafFromL3_empty`; still open: unrestricted legacy `L3ModelL3` at the leaf, arbitrary-program `L3ModelL3R`, arbitrary-`K` `Keep_B`/`HasRes`, `L2Sim` bridge; **49 declarations** |
| [`docs-cleanup-2026-12-25.md`](docs-cleanup-2026-12-25.md) | Post-`904c267` docs cleanup: `paper-outline.md`/`evaluation-plan.md` updated to 1545/24, `STACK-BOUNDED.md` links repaired, `artifact/README.md` & index fixes, remaining issues (artifact refreshed separately to the later 1694/27 state; see `artifact/README.md`) |
| [`docs-1611-2026-12-25.md`](docs-1611-2026-12-25.md) | Status-doc reconciliation to the 1611/26 state (`ResourcesInst` + `L3Closure`, library commits `30e077f` + `aaabd75`, docs at `350bd44`): files changed, old→new claims, unresolved items, artifact refreshed separately (now 1701/27 with `P03Concrete` 83 and `ResourcesInst` 24) |

2026-12-25 second-batch status (1611):

- **Library is green at 1611 declarations in 26 modules** (Allow 6, Check 111, ConcreteT1 87,
  HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, L3Closure 49, LeafClose
  80, Lib 0, PortR 171, PortR2 124, Replay 85, ResJudge 4, ResourcesInst 17, StackMachine 72,
  Term 70, Theorem1 16, Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92,
  Witness 57; sum 1611), 0 rejected, 0 holes; 229 dependency modules; repo and checker tree
  byte-identical, LF-only, no BOM, no `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact
  command: `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1
  logic\stack\src` (exit 0, ~13 s; warnings unused-import only; verified at library commits
  `30e077f` + `aaabd75`, docs at `350bd44`). The safe wrapper `D:\rq1-work\check-stack.ps1`
  now defaults to an 18 GiB Job Object cap because a 16 GiB cap OOMs at this size; the
  `antt.exe` command keeps `--memory-limit 8GiB`.
- **History:** 1545 (`8f8487a`) → `ResourcesInst.antt` 17 → 1562 (`30e077f`) → `L3Closure.antt`
  49 → 1611 (`aaabd75`). `ResourcesInst` imports `RattleSep.Proofs.Model`, raising the
  dependency count from 180 to 229 modules; `L3Closure` keeps 229. `Lib.antt` adds
  `pub mod ResourcesInst` and `pub mod L3Closure` (25 re-exported modules; `Lib` is module 26).
  Visibility-only `pub` marks were added in `ConcreteT1` (`leafHandshakeCode`, `leafBuilt`,
  `leafEndsShape`), `LeafClose` (`lcS0`, `lcStepReach`, `lcStepsReach`, `lcStartEq`,
  `lcLeafNoResidual`, `lcNotUniversalHandshake`, `lcNotUniversalBuilt`) and `PortR2`
  (`HypL3R`); no trusted `logic/semantics`, `logic/triples`, `logic/guarantees` or `logic/sep`
  file was edited; no `axiom`/postulate/opaque/sorry/admit added.
- **`ResourcesInst.antt` (17)** constructs closed `modelR : Resources` and `modelT : Table
  ⦃R = modelR⦄ ℕ` from the trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`,
  with `allowModel`/`allowModel_zero`, `allow_spend_model`/`allow_split_model`/
  `allow_rejoin_model` and ground 96/32 moves, `res_ret_model`, `P0_model`,
  `leaf_keep_R_model : Keep_BR PortNilArgs leafProgram port_zero_w K_toy 64` and
  `has_res_model : HasRes ⦃R = modelR⦄ modelT p w code K_toy B`. This closes H1's specific
  audit residual "no semantic `Resources`/`Table` model instance is constructed"; still open:
  no theorem links `Allow modelT n` to `StackThread.used`/`B`/`w` (the model is the trusted
  generic model, not a bespoke interpretation of the toy's allowance cells), and
  `P1_model`/`P2_model`/`P3_model`/`rowP0_model` are not in the tree (an attempt adding them
  with `res_ret_model` hit the 16 GiB cap and was reverted; `res_ret_model` alone passed at
  16,376.4 MB; a retry at the 18 GiB cap is possible). Legacy `InToy` remains vacuous.
- **`L3Closure.antt` (49)** settles the leaf L3 hypotheses: `HypToyL3R`/`HypL3R` are refuted
  by the empty-preamble `lcBadExec` (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/
  `l3cNotHypL3R`); `LeafHypPointed`/`l3cLeafHypPointed` (strongest inhabitable pointed variant)
  and `T1CoreR`/`l3cLeafCore` are inhabited; `L3ModelL3R` at the leaf is refuted
  (`l3cNotL3ModelL3R`) via the aborting run `l3cErunAbort` (`l3cNoWitnessAbort` against
  `leaf_keep_toyw_R T 64 omega`); returned-run-restricted `l3cModelR_returned` and
  `l3cLegacyModel_returned` (with `l3cLeafWitnessLegacy`) are supplied; `SequentialSubset
  leafProgram` (`l3cSequential`) and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec`
  (`l3cMeetsClaim`, via finite `LcReach`/`l3cMayEndAs`) are inhabited while universal
  `SequentialSubset` is refuted (`l3cNotUniversalSequential`); `l3cLeafConcl` re-exports
  `theorem1_leaf_toy_R_closed`, `l3cTheorem1_leaf_from_L3m_only` reduces the leaf conclusion
  to `L3m` alone, `l3cTheorem1_l3_toy_R_leaf` instantiates `theorem1_l3_toy_R` at the leaf,
  and `l3cLeafFromL3_empty` shows both premises are empty at the leaf. Still open: unrestricted
  legacy `L3ModelL3` at the leaf is not refuted (missing `Runs_B`-uninhabited for singleton
  `ToyArgs`; the fault-after-frame run fails `FairB`); arbitrary-program `L3ModelL3R`,
  arbitrary-`K` `Keep_B`/`HasRes`, and the `L2Sim` bridge remain open.
- **Artifact/prototype status:** `artifact/` was refreshed to 1545/24 in commit `a43e8fd`
  and has since been refreshed to the 1694/27 state (`M1-toy-partial-1694`, 1694 declarations
  / 27 modules including `P03Concrete` 83, commit `9d71b1f`, 139 checksum entries,
  `RESULT: PASS`, never invokes `antt`; the refresh targeted 1611/26 and was advanced to
  1694/27 when `P03Concrete` landed, recorded in `artifact-refresh-1611-2026-12-25.md`).
  `prototype/eval/` remains
  a dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; not paper results);
  `prototype/budget/` 27/27 tests; `prototype/cert-checker/` 79/79 tests (reference model
  only); `prototype/manifest/` sample only. Runtime copies
  `D:\rq1-work\runtime-handshake` and `D:\rq1-work\work-runtime` remain unbuilt/unproved. No
  proved analyzer, real x86 checker, runtime preamble or executable evaluation exists; M1 is
  not green.

---

## 2026-12-25 closing batch (1694: `P03Concrete`)

New since the 1611 pass:

| File | Scope |
|---|---|
| [`p03-intoyr-2026-12-25.md`](p03-intoyr-2026-12-25.md) | `P03Concrete.antt` (83, commit `4c6d887`): concrete P0 MIR `Program` `p0Program` with exact denotation `pc_denotation`/`p0_enter_eq`; handled-continuation values `pc_Cfinal_bool : pc_Cfinal (bool true) ≡ node fault` and `pc_Cfinal_ret0 : pc_Cfinal ret0v ≡ ret0`; formal blockers `p0_no_codeP0` and `p0_not_intoy_nil : (code) (Admitted) → Admitted [] → InToyR p0Program code Admitted → ⊥`; `pc_no_toyA_at_call`; finding: old `codeP0`–`codeP3` cannot get concrete `InToyR` inhabitants — a concrete MIR `Statement.call` denotation continues with `finish_with` (returns `ret0` for `u8`, `node fault` for ill-typed values), while `ToyCodeW.tw_call`/`ToyCodeA.ta_call` only allow constant continuations `call_tree g args (λ _. t)`; P0 formally blocked, P1–P3 blockers documented (handled-call obstruction; P2 recursion calls; P1 state-dependent `loop3`; P3 `choose (fin 1)` not MIR-producible); new non-empty-argument `InToyR` inhabitant `puInToy : InToyR puProgram puBody OneU8` (`OneU8 args = args ≡ (ret0v ∷ [])`), `puRequires : RequiresToyR OneU8 puInv`, `puResProof`, `pu_keep_R : (B : ℕ) → Keep_BR OneU8 puProgram pu_zero_w K_toy B` via `PortR.has_res`, `puHasRes` via `PortR.has_res_HasRes`; visibility-only `pub wrap` in `InToyFix` (62 unchanged); `pub mod P03Concrete` in `Lib`; P0–P3 threshold realizations unachieved; **1694 declarations in 27 modules** |
| [`artifact-refresh-1611-2026-12-25.md`](artifact-refresh-1611-2026-12-25.md) | Artifact package refresh targeting 1611/26, final **1694/27** (`M1-toy-partial-1694`; 139 checksum entries; `verify.py` `RESULT: PASS`; never invokes `antt`; `P03Concrete` 83 landed during the refresh, so verifier expectations were advanced to 1694/27; static scan only, manual 8 GiB / 18 GiB Job Object wrapper check remains manual) |
| [`docs-1694-2026-12-25.md`](docs-1694-2026-12-25.md) | Status-doc reconciliation to the 1694/27 state (`P03Concrete`, library commit `4c6d887`, docs at `e1da0cb`): files changed, old→new claims, unresolved items, artifact 1694/27 PASS 139 checksums |

2026-12-25 closing status (1694):

- **Library is green at 1694 declarations in 27 modules** (Allow 6, Check 111, ConcreteT1 87,
  HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, L3Closure 49, LeafClose
  80, Lib 0, P03Concrete 83, PortR 171, PortR2 124, Replay 85, ResJudge 4, ResourcesInst 17,
  StackMachine 72, Term 70, Theorem1 16, Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram
  35, Vacuity 92, Witness 57; sum 1694), 0 rejected, 0 holes; 229 dependency modules; repo and
  checker tree byte-identical, LF-only, no BOM, no
  `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact command:
  `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src`
  (exit 0, ~12 s; warnings unused-import only; verified at library commit `4c6d887` on top of
  `30e077f` + `aaabd75`, docs at `e1da0cb`). The safe wrapper `D:\rq1-work\check-stack.ps1`
  defaults to an 18 GiB Job Object cap because a 16 GiB cap OOMs at this size; the
  `antt.exe` command keeps `--memory-limit 8GiB`.
- **History:** 1611 (`aaabd75`) → `P03Concrete.antt` 83 → 1694 (`4c6d887`). `InToyFix.antt`
  changed visibility-only (`abbrev wrap` → `abbrev pub wrap`, 62 declarations unchanged);
  `Lib.antt` adds `pub mod P03Concrete` (26 re-exported modules; `Lib` is module 27); no
  trusted `logic/semantics`, `logic/triples`, `logic/guarantees` or `logic/sep` file was
  edited; no `axiom`/postulate/opaque/sorry/admit added.
- **`P03Concrete.antt` (83)** proves the concrete P0 MIR `Program` `p0Program` has exact
  denotation `pc_denotation`/`p0_enter_eq`; the handled continuation takes `bool true` to
  `node fault` and `ret0v` to `ret0` (`pc_Cfinal_bool`/`pc_Cfinal_ret0`), so it is not
  extensionally constant; `p0_no_codeP0` and `p0_not_intoy_nil` formally block old `codeP0`
  at empty main arguments; P1–P3 blockers are documented (handled-call continuation; P2
  recursion calls; P1 state-dependent `loop3`; P3 `choose (fin 1)` not MIR-producible). It
  supplies a new concrete non-vacuous `InToyR` inhabitant with non-empty arguments `puInToy`
  (`OneU8 args = args ≡ (ret0v ∷ [])`) with `puRequires`, `puResProof`, `pu_keep_R` for all
  `B` and `puHasRes`; its code is trivial `ret0` and no concrete `Runs_B`/fair run for
  `puProgram` is supplied. P0–P3 threshold realizations for concrete programs remain
  unachieved.
- **Still open:** `HasRes`/`Keep_BR` for arbitrary `K` (only `K_toy`); arbitrary-program
  `L3ModelL3R`/`HypToyL3R` (leaf refuted by `L3Closure`; unrestricted legacy `L3ModelL3` at
  the leaf not refuted); old `codeP0`–`codeP3` concrete `InToyR` inhabitants (P0 blocked,
  P1–P3 blockers documented, new non-empty-argument `puInToy` supplied; P0–P3 threshold
  realizations unachieved); legacy `Replay`/`KeepBE`/`Theorem1*` still on legacy `InToy`;
  non-degenerate `L2Sim` (`l2simCall` constant `callR`, pure-stutter `stutterRun`);
  `NotStackExhaustStep`; executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`);
  `valid_sound` → `Keep_B`; the H1 semantic link from `Allow modelT n` to
  `StackThread.used`/`B`/`w` (`P1_model`–`P3_model`/`rowP0_model` absent at the 1694 snapshot;
  superseded by the 1701 batch: `P1_model`–`P3_model` (P2 per-`x`) and `rowP0_model`–
  `rowP3_model` now instantiated at `modelT`, universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)); general `MeetsClaim_φ`/`L3Model` unknown beyond leaf
  `S1`; general `MeetsClaim_φ`/`L3Model` unknown beyond leaf
  instances; runtime copies unbuilt/unproved; no proved analyzer, real x86 checker, runtime
  preamble or executable evaluation. M1 is not green. (Superseding this snapshot: the 1701
  batch instantiates `P1_model`–`P3_model`/`rowP0_model`–`rowP3_model` at `modelT`, the 1734
  `H1Link` batch proves the possibility-level stack-credit link, and the 1735 batch adds
  universal P2 at 8256 as `P2_universal_model` (`Toy.P2_universal` is now `pub`).)
- **Artifact/prototype status:** `artifact/` was at `M1-toy-partial-1694` at this pass (1694
  declarations / 27 modules including `P03Concrete` 83; commit `9d71b1f`, 139 checksum entries,
  `RESULT: PASS`, never invokes `antt`; static scan only) and was later refreshed to 1701/27 in
  commit `5e22a45` (141 checksum entries), to 1734/28 in commit `e212334` (`M1-toy-partial-1734`,
  144 checksum entries), and to 1735/28 in commit `a7efc79` (`M1-toy-partial-1735`, 145 checksum
  entries, `RESULT: PASS`) for the 1735/28 library. `prototype/eval/` remains a
  dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; not paper results);
  `prototype/budget/` 27/27 tests; `prototype/cert-checker/` 79/79 tests (reference model
  only); `prototype/manifest/` sample only.

---

## 2026-12-25 final batch (1701: `modelp`)

New since the 1694 pass:

| File | Scope |
|---|---|
| [`modelp-2026-12-25.md`](modelp-2026-12-25.md) | `ResourcesInst.antt` 17 → 24 (commit `1270a29`): `P1_model` (all `B ≥ 112`), `P2_model` (per-`x`, `x < 256`, `B ≥ 64 + (x + 1) * 32`), `P3_model` (all `B ≥ 104`), `rowP0_model`/`rowP1_model`/`rowP3_model : (args : List Value) → ResRow ⦃R = modelR⦄ modelT toy_w codeP{0,1,3} 0 args`, `rowP2_model : (x : ℕ) → ResRow ⦃R = modelR⦄ modelT toy_w codeP2 0 [ Value.int u8 (pos x) ]`; all four P-code tables now have concrete `ResProof`/`ResRow` instances over `modelR`/`modelT`; universal P2 at 8256 is added later in the 1735 batch as `P2_universal_model` (`Toy.P2_universal` is now `pub`); no new module, no `Lib.antt` change, no trusted file edited; **1701 declarations in 27 modules** |
| [`docs-1701-2026-12-25.md`](docs-1701-2026-12-25.md) | Status-doc reconciliation to the 1701/27 state (`modelp`, library commit `1270a29` on top of `4c6d887`, docs at `29ca193` + this pass): files changed, old→new claims, unresolved items, artifact still at 1694/27 (refreshed separately) |

2026-12-25 final status (1701):

- **Library is green at 1701 declarations in 27 modules** (Allow 6, Check 111, ConcreteT1 87,
  HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, L3Closure 49, LeafClose
  80, Lib 0, P03Concrete 83, PortR 171, PortR2 124, Replay 85, ResJudge 4, ResourcesInst 24,
  StackMachine 72, Term 70, Theorem1 16, Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram
  35, Vacuity 92, Witness 57; sum 1701), 0 rejected, 0 holes; 229 dependency modules; repo and
  checker tree byte-identical, LF-only, no BOM, no
  `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact command:
  `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src`
  (exit 0, ~13 s; warnings unused-import only; verified at library commit `1270a29` on top of
  `4c6d887`, docs at `29ca193` + this pass). The safe wrapper `D:\rq1-work\check-stack.ps1`
  defaults to an 18 GiB Job Object cap (peak 18,430.8 MB) because a 16 GiB cap OOMs at this
  size; the `antt.exe` command keeps `--memory-limit 8GiB`.
- **History:** 1694 (`4c6d887`) → `ResourcesInst.antt` +7 (17 → 24) → 1701 (`1270a29`). Only
  `logic/stack/src/ResourcesInst.antt` changed (new imports plus the seven declarations); no
  new module, no `Lib.antt` change, no trusted `logic/semantics`, `logic/triples`,
  `logic/guarantees` or `logic/sep` file edited; no `axiom`/postulate/opaque/sorry/admit added.
- **`ResourcesInst.antt` (24)** now instantiates all four P-code tables at `modelR`/`modelT`:
  `P1_model` (all `B ≥ 112`), `P2_model` (per-`x`, `x < 256`, `B ≥ 64 + (x + 1) * 32`),
  `P3_model` (all `B ≥ 104`) and the root rows `rowP0_model`–`rowP3_model`, alongside the
  existing `P0_model`, `res_ret_model`, `leaf_keep_R_model`, `has_res_model` and the `Allow`
  moves. Universal P2 at 8256 is added in the later 1735 batch as `P2_universal_model`
  (`Toy.P2_universal` is now `pub`; `ResourcesInst` then 25).
- **Still open:** `HasRes`/`Keep_BR` for arbitrary `K` (only `K_toy`); arbitrary-program
  `L3ModelL3R`/`HypToyL3R` (leaf refuted by `L3Closure`; unrestricted legacy `L3ModelL3` at
  the leaf not refuted); old `codeP0`–`codeP3` concrete `InToyR` inhabitants (P0 blocked,
  P1–P3 blockers documented, new non-empty-argument `puInToy` supplied; P0–P3 threshold
  realizations unachieved); legacy `Replay`/`KeepBE`/`Theorem1*` still on legacy `InToy`;
  non-degenerate `L2Sim` (`l2simCall` constant `callR`, pure-stutter `stutterRun`);
  `NotStackExhaustStep`; executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`);
  `valid_sound` → `Keep_B`; the H1 semantic link from `Allow modelT n` to
  `StackThread.used`/`B`/`w` (all four P-code tables now have concrete `ResProof`/`ResRow`
  instances at `modelT`; universal P2 at 8256 is added in the 1735 batch as
  `P2_universal_model` (`Toy.P2_universal` is now `pub`); the 1734 batch (`H1Link.antt`
  33) proves the possibility-level stack-credit link, leaving the cell-level
  iff/countermodel and the reverted `step_match_enter` wrapper theorem open); general `MeetsClaim_φ`/`L3Model`
  unknown beyond leaf instances; runtime copies unbuilt/unproved; no proved analyzer, real
  x86 checker, runtime preamble or executable evaluation. M1 is not green.
- **Artifact/prototype status:** `artifact/` is still at `M1-toy-partial-1701` (1701
  declarations / 27 modules including `P03Concrete` 83 and `ResourcesInst` 24; commit
  `5e22a45`, 141 checksum entries, `RESULT: PASS`, never invokes `antt`; static scan only),
  refreshed separately for the 1734/28 library (commit `e212334`, 144 checksum entries) and
  then the 1735/28 library (commit `a7efc79`, 145 checksum entries). `prototype/eval/` remains a dry-run harness
  (125 rows: 69 pass, 0 fail, 56 blocked; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 79/79 tests (reference model only); `prototype/manifest/` sample only.

---

## 2026-12-25 closing batch (1734: `H1Link`)

New since the 1701 pass:

| File | Scope |
|---|---|
| [`h1-link-2026-12-25.md`](h1-link-2026-12-25.md) | `H1Link.antt` (33, commit `76e1a9f`): concrete carrier semantics `AllowHolds n g` on `modelR.Carrier`, `AllowPossible n := Possible (Allow modelT n)`, `allow_possible : (n : ℕ) → AllowPossible n` (from trusted `model.1.2` via `fresh_supply_zero`/`split_supply`/`split_fresh`), `drop_cells`/`allow_drop`, `AllowPossible_drop`/`AllowPossible_drop_model`, carrier moves `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`, credit `AllowCredit`/`AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`, `Saved`/`CtxPossible` (`CtxPossible_nil`/`CtxPossible_call` (split)/`CtxPossible_return` (rejoin)/`CtxPossible_allow`/`model_ctx_nil`), `LivePossible`/`LivePossible_sound`/`MatchPossible`; `pub mod H1Link` in `Lib` (27 re-exported modules; `Lib` is module 28); 1727/28 when checked on the 1694/27 baseline, merged with the 1701 tree it is **1734 declarations in 28 modules**; open: cell-level iff (`Allow modelT n` iff cells `0..n-1`) and semantic countermodel for the old restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted lemmas: public `holds_table_cells`, public carrier access/constructor, or public `not_restore : ¬ (Allow T (m - w) ⊢ upd (Allow T m))`), and the reverted all-constructor `step_match_enter` wrapper theorem (`StepMatchPossible`: kernel check unfolded `each_below` and hit `ResourceLimit` at 18 and 20 GiB; call/return semantics are `CtxPossible_call`/`CtxPossible_return`; `AllowSound` not threaded through `step_match_enter`); no trusted file edited |
| [`docs-1734-2026-12-25.md`](docs-1734-2026-12-25.md) | Status-doc reconciliation to the 1734/28 state (`H1Link`, library commit `76e1a9f` on top of `1270a29`, docs at `cb1ef8a` + this pass): files changed, old→new claims, unresolved items, artifact refreshed to 1734/28 (commit `e212334`) (refreshed separately) |

2026-12-25 closing status (1734):

- **Library is green at 1734 declarations in 28 modules** (Allow 6, Check 111, ConcreteT1 87,
  H1Link 33, HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, L3Closure 49,
  LeafClose 80, Lib 0, P03Concrete 83, PortR 171, PortR2 124, Replay 85, ResJudge 4,
  ResourcesInst 24, StackMachine 72, Term 70, Theorem1 16, Theorem1Closed 12, Theorem1L3 7,
  Toy 124, ToyProgram 35, Vacuity 92, Witness 57; sum 1734), 0 rejected, 0 holes; 229
  dependency modules; repo and checker tree byte-identical, LF-only, no BOM, no
  `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact command:
  `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src`
  (exit 0, ~13 s; warnings unused-import only; verified at library commit `76e1a9f` on top of
  `1270a29`, docs at `cb1ef8a` + this pass). The safe wrapper `D:\rq1-work\check-stack.ps1`
  defaults to an 18 GiB Job Object cap (peak 18,430.3 MB in `work-h1link`) because a 16 GiB cap
  OOMs at this size; the `antt.exe` command keeps `--memory-limit 8GiB`.
- **History:** 1701 (`1270a29`, 27 modules) → `H1Link.antt` 33 (new module) + `pub mod H1Link`
  in `Lib` → 1734 (`76e1a9f`, 28 modules). Only `logic/stack/src/H1Link.antt` (new) and
  `logic/stack/src/Lib.antt` (one `pub mod H1Link` line) differ from the 1701 tree; no trusted
  `logic/semantics`, `logic/triples`, `logic/guarantees` or `logic/sep` file edited; no
  `axiom`/postulate/opaque/sorry/admit added.
- **`H1Link.antt` (33)** supplies the concrete carrier semantics and the stack-credit link that
  `ResourcesInst` left open: `AllowHolds n g` is the semantic truth of `Allow modelT n` at
  `no_accesses` on `g : modelR.Carrier`; `AllowPossible n := Possible (Allow modelT n)` and
  `allow_possible : (n) → AllowPossible n` show every allowance is satisfiable in the model;
  `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd` apply
  `allow_drop`/`allow_rejoin`/`allow_split`/`allow_spend` at the carrier level;
  `AllowCredit`/`AllowCredit_calls` preserve `used + n ≡ B` with the `used + w ≤ B` guard;
  `AllowSound`/`AllowSound_zero` and `AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`
  track stack credit at the concrete-state and possibility levels (`AllowSoundSt B st = (n) ×
  (st.used + n ≡ B) × AllowPossible n`); `model_live_sound` carries `LivePossible` from a
  `LiveMatch` to `AllowSoundSt` for the corresponding `StackThread`; `Saved ctx` /
  `CtxPossible ctx = Possible (Allow T n ∗ Saved ctx)` with `CtxPossible_nil`/`CtxPossible_call`/
  `CtxPossible_return`/`CtxPossible_allow`/`model_ctx_nil` is the semantic split/rejoin context
  invariant (the rejoin path needs a saved `Top` slice); `AllowPossible_drop(_model)` weakens
  `Possible (Allow m)` to `Possible (Allow (m - w))` under `w ≤ m`. Failed/reverted attempts
  recorded: `modelResources` import ambiguity; `fresh_supply_zero` implicit-type fix;
  polymorphic `split_supply` retried at `T : Table ℕ`; `StepMatchPossible` reverted at the
  kernel `ResourceLimit` (18 and 20 GiB); opaque `Saved`/`CtxPossible` kept;
  `model_live_sound` binder rename; interim 18 GiB peaks while debugging.
- **Still open:** `HasRes`/`Keep_BR` for arbitrary `K` (only `K_toy`); arbitrary-program
  `L3ModelL3R`/`HypToyL3R` (leaf refuted by `L3Closure`; unrestricted legacy `L3ModelL3` at
  the leaf not refuted); old `codeP0`–`codeP3` concrete `InToyR` inhabitants (P0 blocked,
  P1–P3 blockers documented, new non-empty-argument `puInToy` supplied; P0–P3 threshold
  realizations unachieved); legacy `Replay`/`KeepBE`/`Theorem1*` still on legacy `InToy`;
  non-degenerate `L2Sim` (`l2simCall` constant `callR`, pure-stutter `stutterRun`);
  `NotStackExhaustStep`; executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`);
  `valid_sound` → `Keep_B`; the remaining H1 residuals: cell-level iff/countermodel for the old
  restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier
  cells/`holds`/`table_at` private; exact needed trusted lemma in `h1-link-2026-12-25.md`) and
  the reverted all-constructor `step_match_enter` wrapper theorem (`StepMatchPossible` hit
  kernel `ResourceLimit` unfolding `each_below` at 18 and 20 GiB; call/return semantics are
  `CtxPossible_call`/`CtxPossible_return`); universal P2 at 8256 is added in the later 1735
  batch as `P2_universal_model` (`Toy.P2_universal` is now `pub`); general `MeetsClaim_φ`/`L3Model` unknown beyond leaf instances;
  runtime copies unbuilt/unproved; no proved analyzer, real x86 checker, runtime preamble or
  executable evaluation. M1 is not green.
- **Artifact/prototype status:** `artifact/` was refreshed to 1734/28 in commit `e212334`
  (`M1-toy-partial-1734`, 1734 declarations / 28 modules including `H1Link` 33; 144 checksum
  entries, `RESULT: PASS`, never invokes `antt`; static scan only), and later refreshed to
  1735/28 in commit `a7efc79` (`M1-toy-partial-1735`, 145 checksum entries) for the 1735/28
  library. `prototype/eval/` remains a dry-run harness
  (125 rows: 69 pass, 0 fail, 56 blocked; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 79/79 tests (reference model only); `prototype/manifest/` sample only.

---

## 2026-12-25 final batch (1735: `P2_universal_model`)

New since the 1734 pass:

| File | Scope |
|---|---|
| [`docs-1735-2026-12-25.md`](docs-1735-2026-12-25.md) | Status-doc reconciliation to the 1735/28 state (`ResourcesInst` 24 → 25 adding `P2_universal_model` with `Toy.P2_universal` now `pub`, library commit `b3d0f13` on top of `76e1a9f`, docs at `a7efc79` + this pass): files changed, old→new claims, unresolved items; artifact refreshed to 1735/28 (commit `a7efc79`) |

2026-12-25 final status (1735):

- **Library is green at 1735 declarations in 28 modules** (Allow 6, Check 111, ConcreteT1 87,
  H1Link 33, HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, L3Closure 49,
  LeafClose 80, Lib 0, P03Concrete 83, PortR 171, PortR2 124, Replay 85, ResJudge 4,
  ResourcesInst 25, StackMachine 72, Term 70, Theorem1 16, Theorem1Closed 12, Theorem1L3 7,
  Toy 124, ToyProgram 35, Vacuity 92, Witness 57; sum 1735), 0 rejected, 0 holes; 229
  dependency modules; repo and checker tree byte-identical, LF-only, no BOM, no
  `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact command:
  `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src`
  (exit 0, ~13 s; warnings unused-import only; verified at library commit `b3d0f13` on top of
  `76e1a9f`, docs at `a7efc79` + this pass). The safe wrapper `D:\rq1-work\check-stack.ps1`
  defaults to an 18 GiB Job Object cap (peak 18,430.3 MB in `work-h1link`) because a 16 GiB cap
  OOMs at this size; the `antt.exe` command keeps `--memory-limit 8GiB`.
- **History:** 1734 (`76e1a9f`, 28 modules) → `ResourcesInst.antt` +1 (24 → 25:
  `P2_universal_model`) + `Toy.antt` `P2_universal` made `pub` → 1735 (`b3d0f13`). Only
  `logic/stack/src/ResourcesInst.antt` (new import `P2_universal` plus one declaration) and
  `logic/stack/src/Toy.antt` (one-word `pub` on `P2_universal`) differ from the 1734 tree; no
  new module, no `Lib.antt` change, no trusted `logic/semantics`, `logic/triples`,
  `logic/guarantees` or `logic/sep` file edited; no `axiom`/postulate/opaque/sorry/admit added.
- **`ResourcesInst.antt` (25)** adds `P2_universal_model : (B : ℕ) → 8256 ≤ B → ResProof
  ⦃R = modelR⦄ modelT toy_w codeP2 K_toy ToyArgs B` (`P2_universal_model = P2_universal
  ⦃R = modelR⦄ modelT`), so universal P2 at 8256 is added as `P2_universal_model`
  (`Toy.P2_universal` is now `pub`). All four P-code tables now have concrete `ResProof`/`ResRow`
  instances at `modelT` (`P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`),
  alongside the concrete `modelR`/`modelT` instance, `allowModel`/`allow_spend_model`/
  `allow_split_model`/`allow_rejoin_model`, ground 96/32 moves, `res_ret_model`,
  `leaf_keep_R_model` and `has_res_model`. No trusted file edited.
- **Still open:** `HasRes`/`Keep_BR` for arbitrary `K` (only `K_toy`); arbitrary-program
  `L3ModelL3R`/`HypToyL3R` (leaf refuted by `L3Closure`; unrestricted legacy `L3ModelL3` at
  the leaf not refuted); old `codeP0`–`codeP3` concrete `InToyR` inhabitants (P0 blocked,
  P1–P3 blockers documented, new non-empty-argument `puInToy` supplied; P0–P3 threshold
  realizations unachieved); legacy `Replay`/`KeepBE`/`Theorem1*` still on legacy `InToy`;
  non-degenerate `L2Sim` (`l2simCall` constant `callR`, pure-stutter `stutterRun`);
  `NotStackExhaustStep`; executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`);
  `valid_sound` → `Keep_B`; the remaining H1 residuals: cell-level iff/countermodel for the old
  restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier
  cells/`holds`/`table_at` private; exact needed trusted lemma in `h1-link-2026-12-25.md`) and
  the reverted all-constructor `step_match_enter` wrapper theorem (`StepMatchPossible` hit
  kernel `ResourceLimit` unfolding `each_below` at 18 and 20 GiB; call/return semantics are
  `CtxPossible_call`/`CtxPossible_return`); general `MeetsClaim_φ`/`L3Model` unknown beyond leaf
  instances; runtime copies unbuilt/unproved; no proved analyzer, real x86 checker, runtime
  preamble or executable evaluation. M1 is not green.
- **Artifact/prototype status:** `artifact/` is refreshed to 1735/28 (`M1-toy-partial-1735`,
  1735 declarations / 28 modules including `H1Link` 33 and `ResourcesInst` 25; commit
  `a7efc79`, 145 checksum entries, `RESULT: PASS`, never invokes `antt`; static scan only),
  refreshed separately from the 1734/28 state (commit `e212334`, 144 checksum entries).
  `prototype/eval/` remains a dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; not paper
  results); `prototype/budget/` 27/27 tests; `prototype/cert-checker/` 79/79 tests (reference
  model only); `prototype/manifest/` sample only.


---

## 2026-12-26 batch (1803)

New reports and artifact state for the 2026-12-26 pass:

| File | Scope |
|---|---|
| [`checker-hardening-2026-12-26.md`](checker-hardening-2026-12-26.md) | `prototype/cert-checker` hardened 79 → 97 tests: legacy prefixes/16-bit forms, `cmov`/`setcc`/`bswap`/prefetch/bit ops, `xchg`/`xadd`/`cmpxchg`, SSE/SSE2, VEX subset, any-GPR `Guard`, `LeaRspRbp`; P2 window in claim/explicit; dynamic-edge tightening; synthesized realistic PIE/backend-shaped ELF fixtures (`tests/realfixtures.py`, `tests/test_hardening.py`); remaining `lea GPR,[rbp+disp]`, non-VEX `movaps`, dynamic `mov rsp,reg`, analyzer rbp/jump tables, no real ELF |
| [`arbk-2026-12-26.md`](arbk-2026-12-26.md) | `ResK.antt` 43 (commit `90bc832`, library 1778/29): `ResProof` K-agnostic (`resproof_ignore_K`), `KZeroOK K := (trace) → K.ensures zero (calls_in trace)`, generic `has_res_K`/`HasResR_K`/`has_res_HasRes_K`, concrete zero-weight leaf run `zRun`/`zRuns`/`zEnds`, and `hasresR_leaf_K_bad_false` refuting unrestricted arbitrary-K `HasResR` at the leaf (`B=64`, `K_bad` with `ensures = ⊥`); `KZeroOK` sufficient, not claimed necessary; 3f candidate list |
| [`proof-closures-2026-12-26.md`](proof-closures-2026-12-26.md) | `H1StepMatch.antt` 8 + `L2SimHalting.antt` 17 (commit `394d91a`, library 1803/31): all-constructor `StepMatchPossible` wrapper (per-constructor lemmas + dispatcher; single-term route hit 18 GiB cap), non-degenerate halting `l2simHalting` over `ConcreteT1.leafRun`/`L2SimInhabit.callRun` (phase-changing `simEqR`, `Runs_B`, all 8 fields), `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits`, `haltingClosure`; H1 cell-level iff/countermodel still blocked on trusted `Model` API; failed/reverted routes and exact cap evidence |
| [`runtime-integration-2026-12-26.md`](runtime-integration-2026-12-26.md) | Fresh `work-runtime2` carries the full 33-file runtime patch on `rattle-src` (22-file delta needed 11 first-round files) + 5 comment-only markers = 38 files; only green check is the pre-existing stack library (29/1778 at that time); `behavior/src`/`Budget.antt` exceed 12 GiB cap; new blockers: exit-125 `Prepares` case in `compiler/backend/refinement/threads/src/Start.antt`, `TheConstants` listing copy in `bootstrap/mounts/generate.sh`; per-file re-prove-vs-build list; **do not merge yet** |
| [`real-elf-2026-12-26.md`](real-elf-2026-12-26.md) | No genuine x86-64 ELF produced: no prebuilt Rattle/stage0 artifact; host lacks Linux toolchain; debug `antt.exe` exceeds 12 GiB cap even for `RattleReference.Prelude`/`std.Path`; extracted missing `x86-model` from git store (576/576 lock hashes), ported mounts generator to Python (509 files) in `work-elf`; eval unchanged 125 = 69/0/56; zero blocked rows solely on an ELF; P3.5 blocked; addendum records hardened 97-test decoder compatibility re-check |
| [`docs-1803-2026-12-26.md`](docs-1803-2026-12-26.md) | Status-doc reconciliation to 1803/31 and the 2026-12-26 batch: old→new claims, files changed, unresolved items, artifact refresh (`M1-toy-partial-1803`, 157 checksum entries), verification |

2026-12-26 status (1803):

- **Library is green at 1803 declarations in 31 modules** (Allow 6, Check 111, ConcreteT1 87,
  H1Link 33, H1StepMatch 8, HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54, L2SimHalting 17,
  L2SimInhabit 47, L3 50, L3Closure 49, LeafClose 80, Lib 0, P03Concrete 83, PortR 171,
  PortR2 124, Replay 85, ResJudge 4, ResK 43, ResourcesInst 25, StackMachine 72, Term 70,
  Theorem1 16, Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92,
  Witness 57; sum 1803), 0 rejected, 0 holes; 229 dependency modules; repo and checker tree
  byte-identical, LF-only, no BOM, no `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact
  command `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src`
  via `check-stack.ps1 -Tree D:\rq1-work\rattle-src\rattle` → exit 0, ~11.9 s, peak
  18430.8 MB at the 18.0 GiB Job Object cap; warnings unused-import only. Verified at
  library commits `394d91a` on `90bc832` on `e36a3c4`, 2026-12-26.
- **History:** 1735 (`b3d0f13`, 28 modules) → `ResK.antt` 43 (new module, 29 modules) →
  1778 (`90bc832`) → `H1StepMatch.antt` 8 + `L2SimHalting.antt` 17 (two new modules,
  31 modules) → 1803 (`394d91a`); `e36a3c4` carries the cert-checker hardening and refreshed
  dry-run eval outputs.
- **Still open:** arbitrary-K `HasRes`/`Keep_BR` without a K-side `ensures` assumption
  (proved under `KZeroOK` in `ResK`, refuted without it at the leaf); arbitrary-program
  `L3ModelL3R`/`HypToyL3R` (leaf refuted by `L3Closure`; unrestricted legacy `L3ModelL3` at
  the leaf not refuted); old `codeP0`–`codeP3` concrete `InToyR` inhabitants (P0 blocked;
  P1–P3 blockers documented; `puInToy` supplied; P0–P3 threshold realizations unachieved);
  legacy `Replay`/`KeepBE`/`Theorem1*` still on legacy `InToy`; the generic all-step
  `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled flat/tree simulation
  (`L2SimHalting` proves the non-degenerate halting `l2simHalting`); `NotStackExhaustStep`;
  executable/MIR correspondence; `valid_sound` → `Keep_B`; H1 cell-level iff/countermodel
  (blocked: trusted `RattleSep.Proofs.Model` exports only `build_model`) and
  `StepBMatchPossible`/`AllowSound` threading (`StepMatchPossible` wrapper proved);
  general `MeetsClaim_φ`/`L3Model` unknown beyond leaf instances; runtime copies unbuilt
  (**do not merge yet**); no real ELF, proved analyzer, real x86 checker, handshake preamble
  or executable evaluation. M1 is not green.
- **Artifact/prototype status:** `artifact/` refreshed to 1803/31 in the 2026-12-26 pass
  (`M1-toy-partial-1803`, 1803 declarations / 31 modules including `ResK` 43,
  `H1StepMatch` 8 and `L2SimHalting` 17; 157 checksum entries, `RESULT: PASS`, never
  invokes `antt`; static scan only). `prototype/eval/` remains a dry-run harness (125 rows:
  69 pass, 0 fail, 56 blocked; refreshed hashes `3b70664a...` / `1b4d8bd7...`; not paper
  results); `prototype/budget/` 27/27 tests; `prototype/cert-checker/` 97/97 tests
  (reference model only, synthesized fixtures); `prototype/manifest/` sample only.

---

## 2026-12-26 second batch (1806)

New reports and artifact state for the second 2026-12-26 pass (library commit `fa9c8f9` on
`394d91a` on `90bc832` on `e36a3c4`):

| File | Scope |
|---|---|
| [`h1-step-sound-2026-12-26.md`](h1-step-sound-2026-12-26.md) | `H1StepMatch.antt` 8 → 9 and new `H1StepSound.antt` 2 (commit `fa9c8f9`, library 1806/32): `StepBMatchPossible` (actual dispatches to `StepMatchPossible`; stutter returns `hp`, via `Toy.stepB_match_enter`); `stepMatch_AllowSoundSt` and `stepBMatch_AllowSoundSt` thread model-level `AllowSoundSt B st = (n) × (st.used + n ≡ B) × AllowPossible n` through every live-to-live `StepMatchPossible`/`StepBMatchPossible` step (proof via `model_live_sound`); `Lib.antt` adds `pub mod H1StepSound` (31 exports); limits: concrete-state `AllowSound` (specific carrier state `g`) still not threaded, cell-level iff/countermodel still blocked on trusted `RattleSep.Proofs.Model` (only `build_model` public); file sizes, check output, fixed drafts |
| [`docs-1806-2026-12-26.md`](docs-1806-2026-12-26.md) | Status-doc reconciliation to 1806/32 (second 2026-12-26 pass): verified state, old→new claims, files changed, unresolved items, verification; artifact refresh (`M1-toy-partial-1806`, 160 checksum entries, `RESULT: PASS`) |

2026-12-26 second-batch status (1806):

- **Library is green at 1806 declarations in 32 modules** (Allow 6, Check 111, ConcreteT1 87,
  H1Link 33, H1StepMatch 9, H1StepSound 2, HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54,
  L2SimHalting 17, L2SimInhabit 47, L3 50, L3Closure 49, LeafClose 80, Lib 0, P03Concrete 83,
  PortR 171, PortR2 124, Replay 85, ResJudge 4, ResK 43, ResourcesInst 25, StackMachine 72,
  Term 70, Theorem1 16, Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92,
  Witness 57; sum 1806), 0 rejected, 0 holes; 229 dependency modules; repo and checker tree
  byte-identical, LF-only, no BOM, no `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact
  command `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src`
  via `check-stack.ps1 -Tree D:\rq1-work\rattle-src\rattle` → exit 0, peak process/job
  18431.0 MB at the 18.0 GB Job Object cap; warnings unused-import only. Verified at
  library commit `fa9c8f9` on `394d91a` on `90bc832` on `e36a3c4`, 2026-12-26.
- **History:** 1735 (`b3d0f13`, 28 modules) → `ResK.antt` 43 (new module, 29 modules) →
  1778 (`90bc832`) → `H1StepMatch.antt` 8 + `L2SimHalting.antt` 17 (two new modules,
  31 modules) → 1803 (`394d91a`); `e36a3c4` carries the cert-checker hardening and refreshed
  dry-run eval outputs; then `H1StepMatch.antt` 8 → 9 (+`StepBMatchPossible`) and new
  `H1StepSound.antt` 2 (`pub mod H1StepSound` in `Lib.antt`, 31 exports) → **1806 in 32
  modules** (`fa9c8f9`). `Lib.antt` is 36 lines / 656 bytes; `H1StepMatch.antt` is
  13,376 bytes / 242 lines (was 12,658 / 229); `H1StepSound.antt` is 2,582 bytes / 52 lines.
- **Still open:** arbitrary-K `HasRes`/`Keep_BR` without a K-side `ensures` assumption
  (proved under `KZeroOK` in `ResK`, refuted without it at the leaf); arbitrary-program
  `L3ModelL3R`/`HypToyL3R` (leaf refuted by `L3Closure`; unrestricted legacy `L3ModelL3` at
  the leaf not refuted); old `codeP0`–`codeP3` concrete `InToyR` inhabitants (P0 blocked;
  P1–P3 blockers documented; `puInToy` supplied; P0–P3 threshold realizations unachieved);
  legacy `Replay`/`KeepBE`/`Theorem1*` still on legacy `InToy`; the generic all-step
  `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled flat/tree simulation
  (`L2SimHalting` proves the non-degenerate halting `l2simHalting`); `NotStackExhaustStep`;
  executable/MIR correspondence; `valid_sound` → `Keep_B`; H1 cell-level iff/countermodel
  (blocked: trusted `RattleSep.Proofs.Model` exports only `build_model`) and concrete-state
  `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible`,
  `StepBMatchPossible` and model-level `AllowSoundSt` threading are proved in `H1StepMatch`
  9 / `H1StepSound` 2); general `MeetsClaim_φ`/`L3Model` unknown beyond leaf instances;
  runtime copies unbuilt (**do not merge yet**); no real ELF, proved analyzer, real x86
  checker, handshake preamble or executable evaluation. M1 is not green.
- **Artifact/prototype status:** `artifact/` refreshed to 1806/32 in the second 2026-12-26
  pass (`M1-toy-partial-1806`, 1806 declarations / 32 modules including `ResK` 43,
  `H1StepMatch` 9, `H1StepSound` 2 and `L2SimHalting` 17; 160 checksum entries, `RESULT:
  PASS`, never invokes `antt`; static scan only; `Lib.antt` exports 31 modules; generator
  `modules_declared: 31` + `Lib` = 32). `prototype/eval/` remains a dry-run harness (125
  rows: 69 pass, 0 fail, 56 blocked; refreshed hashes `3b70664a...` / `1b4d8bd7...`; not
  paper results); `prototype/budget/` 27/27 tests; `prototype/cert-checker/` 97/97 tests
  (reference model only, synthesized fixtures); `prototype/manifest/` sample only.

---

## 2026-12-26 third batch (1833)

New reports and artifact state for the third 2026-12-26 pass (library commit `ff924d5` on
`fa9c8f9` on `394d91a` on `90bc832` on `e36a3c4`):

| File | Scope |
|---|---|
| [`reskmodel-2026-12-26.md`](reskmodel-2026-12-26.md) | `ResKModel.antt` (14, new module): `K_unit` (`ensures = λ _ _. Unit {0}`) + `k_unit_KZeroOK`, `has_res_K_model`, `HasResR_unit_model`, `leaf_keep_unit_model`, `leaf_keep_tables_unit_model`, `has_resR_toy_model`, `leaf_keep_tables_R_model`, `pu_keep_R_model`, `puHasRes_model`, and the four `modelT` threshold negatives (`no_P0_at_64_model`/`no_P1_at_111_model`/`no_P2_at_96_model`/`no_P3_at_103_model`); visibility-only `pub` marks in `ResK`/`P03Concrete`/`Toy`; limits: concrete-model corollaries only, P0–P3 threshold realizations unachieved, `KZeroOK` sufficient not necessary |
| [`reskreplay-2026-12-26.md`](reskreplay-2026-12-26.md) | `ResKReplay.antt` (5, new module): `Keep_BE_R_old`, `has_res_old_BE_K`, `has_res_K_old_BE`, `replay_has_res_K_R`, `replay_has_res_fair_K_R` (arbitrary `K` under `KZeroOK K`, old-step `RunBE` only; `Keep_BE_R` over arbitrary `RunBE` remains false as in `PortR2`); visibility-only `pub` marks in `ResK` and `PortR2` (`toy_run_inv_R`, `may_block_toy_R`); no concrete leaf instantiation in this module (added in `ResKLeaf`) |
| [`reskleaf-2026-12-26.md`](reskleaf-2026-12-26.md) | `ResKLeaf.antt` (1, new module): `lcLeafReplay_unit`, the concrete leaf replay for `K_unit` (four `Keep_BE_R` clauses) via `replay_has_res_fair_K_R` at `modelR/modelT`, with `leafInToyC`, `resproof_ignore_K` of `leafResProofNil`, `lcMirRun`, `lcStartsB`, `lcMirNoStackExhaust`, `lcFairRun`, `leafRequiresR`; visibility-only `pub` marks in `LeafClose` (`lcMirRun`, `lcMirNoStackExhaust`, `lcStartsB`, `lcFairRun`); limits: `K_unit` only, no fair-replay result for arbitrary MIR programs beyond the leaf |
| [`l2sim-generic-2026-12-26.md`](l2sim-generic-2026-12-26.md) | `L2SimBridge.antt` (5, new module): `FlatCallBudget`, `FlatCallBudgetIndirect`, `brMirCallsStep`, `flat_run_call_fits`, `flat_run_indirect_call_fits` (generic all-step, all-time bridge under explicit flat call-budget guards; canonical `brMirCallsStep` with side premises `st.used ≡ used` and `callee.id ≡ g`); `L2SimValidR.antt` (1): `valid_sound_to_no_stack_fault_R` (`InToyR` B4 port); `L2SimValidRLeaf.antt` (1): `leaf_valid_sound_to_no_stack_fault_R` (concrete leaf instance); guard derivation from a run reverted at the 18 GiB cap, actual-`RunB` step correspondence, all-time `CallFitsRun`, replay discharge and compiled flat/tree correspondence open |
| [`checker-rattleframe-2026-12-26.md`](checker-rattleframe-2026-12-26.md) | cert-checker 97 → 113 tests (`tests/test_rattle_frame.py`, 16 cases, updated frozen assertions): decoder `LeaStackAddr` (`lea GPR,[rsp/rbp+disp]`), non-VEX `movaps`/`movapd` 0F28/0F29, explicit runtime-only `ud2`/`syscall`; checker above-entry callee-saved frame-save rule protecting return slot `[0,8)`, shared store rule, matched `mov rsp,reg` restore typing from `lea reg,[rsp/rbp+disp]` without `DynEntry`, guarded window accounting; analyzer rbp interval tracking and matched restores; remaining saved-pointer loads, `lea rsp,[rbp+disp]` with rbp Top, `LeaStackAddr` later GPR accesses, crude widening |
| [`checker-analyzer-2026-12-26.md`](checker-analyzer-2026-12-26.md) | cert-checker 113 → 125 tests (`tests/test_analyzer_jumptable_probes.py`, 12 cases): analyzer intra-function jump-table CFG successor synthesis for resolved `jmp [rip+slot]` read-only slots (`target_closure` for mid/out-of-range, tail validation for external entries, `unsupported_indirect` for unreadable slots, jump-table targets block matched restores); explicit probe witnesses extended to matched `lea reg,[rsp/rbp+disp]; ...; mov rsp,reg` restores with drops >= 4096 via shared `_static_drop_amount`/`_match_frame_restore`; eval `E7-SUITE` refreshed to 125 (`results` sha256 `febaa63b...`, `manifest` sha256 `ac09c46c...`); remaining indexed jump tables, writable-slot checker/analyzer split, saved-pointer loads, crude widening, no proved x86 checker |
| [`docs-1833-2026-12-26.md`](docs-1833-2026-12-26.md) | Status-doc reconciliation to 1833/38 and checker 125 (third 2026-12-26 pass): verified state, new-module summaries, old→new claims, files changed, unresolved items, verification; artifact refresh (`M1-toy-partial-1833`, 175 checksum entries, `RESULT: PASS`) |
| [`checker-restoreprov-2026-12-26.md`](checker-restoreprov-2026-12-26.md) | cert-checker 125 → 145 tests (`tests/test_frame_restore_provenance.py`, 20 cases; two updated frozen assertions): decoder 64-bit `mov GPR,rsp` as `LeaStackAddr(base="rsp", imm=0, dest_reg=GPR)` (32-bit `mov GPR,esp` still `unsupported_operand`; pure stack loads record `StackOp.dest_reg`), checker spilled stack-pointer restore provenance (`mov [slot],reg ... mov reg,[same slot] ... mov rsp,reg` within 64-instruction lookback, exact static rsp drift, strict rejects), targeted rbp fallbacks (`mov rsp,rbp` from `mov rbp,rsp`; `lea rsp,[rbp+disp]` from in-block `lea rbp`/`mov rbp,rsp` when rbp Top, checker+analyzer); remaining cross-base/drifted slots, ALU-derived pointer values, `mov GPR,rbp` copies, `LeaStackAddr` later GPR accesses, crude widening, `ud2`/`syscall` runtime-only rejects, no proved x86 checker |

2026-12-26 third-batch status (1833):

- **Library is green at 1833 declarations in 38 modules** (Allow 6, Check 111, ConcreteT1 87,
  H1Link 33, H1StepMatch 9, H1StepSound 2, HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54,
  L2SimBridge 5, L2SimHalting 17, L2SimInhabit 47, L2SimValidR 1, L2SimValidRLeaf 1, L3 50,
  L3Closure 49, LeafClose 80, Lib 0, P03Concrete 83, PortR 171, PortR2 124, Replay 85,
  ResJudge 4, ResK 43, ResKLeaf 1, ResKModel 14, ResKReplay 5, ResourcesInst 25,
  StackMachine 72, Term 70, Theorem1 16, Theorem1Closed 12, Theorem1L3 7, Toy 124,
  ToyProgram 35, Vacuity 92, Witness 57; sum 1833), 0 rejected, 0 holes; 229 dependency
  modules; repo and checker tree byte-identical, LF-only, no BOM, no
  `axiom`/`postulate`/`opaque`/`sorry`/`admit`. Exact command
  `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src`
  via `check-stack.ps1 -Tree D:\rq1-work\rattle-src\rattle` → exit 0, peak process/job
  18431.1 MB at the 18.0 GB Job Object cap; warnings unused-import only. Verified at
  library commit `ff924d5` on `fa9c8f9` on `394d91a` on `90bc832` on `e36a3c4`,
  2026-12-26.
- **History:** 1735 (`b3d0f13`, 28 modules) → `ResK` 43 → 1778/29 (`90bc832`) →
  `H1StepMatch` 8 + `L2SimHalting` 17 → 1803/31 (`394d91a`) → `H1StepMatch` 9
  (+`StepBMatchPossible`) + `H1StepSound` 2 → 1806/32 (`fa9c8f9`) → `ResKModel` 14,
  `ResKReplay` 5, `ResKLeaf` 1, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1
  (six new modules, +27 declarations) → **1833/38** (`ff924d5`); `Lib.antt` 774 bytes /
  42 lines / 37 `pub mod` exports (37 + Lib = 38).
- **Still open:** arbitrary-K `HasRes`/`Keep_BR` without a K-side `ensures` assumption
  (`ResK` proves it under `KZeroOK` and refutes the unrestricted form at the leaf;
  `ResKModel`/`ResKReplay`/`ResKLeaf` add model instances, old-step replay and leaf
  `K_unit` replay only; arbitrary `Keep_BE_R` stays false); arbitrary-program
  `L3ModelL3R`/`HypToyL3R` (leaf refuted by `L3Closure`; unrestricted legacy `L3ModelL3` at
  the leaf not refuted); old `codeP0`–`codeP3` concrete `InToyR` inhabitants (P0 blocked;
  P1–P3 blockers documented; `puInToy` supplied; P0–P3 threshold realizations unachieved);
  legacy `Replay`/`KeepBE`/`Theorem1*` still on legacy `InToy`; `L2SimBridge` guards
  `FlatCallBudget`/`FlatCallBudgetIndirect` are premises (run-based guard derivation reverted
  at the 18 GiB cap), actual-`RunB` step correspondence, all-time `CallFitsRun` and compiled
  flat/tree simulation remain open (`L2SimHalting` proves `l2simHalting`; `L2SimValidR`/
  `L2SimValidRLeaf` give the `InToyR` B4 port and leaf instance); `NotStackExhaustStep`;
  executable/MIR correspondence; `valid_sound` → `Keep_B`; H1 cell-level iff/countermodel
  (blocked: trusted `RattleSep.Proofs.Model` exports only `build_model`) and concrete-state
  `AllowSound` (specific carrier state `g`) threading (`H1StepMatch` 9 / `H1StepSound` 2
  prove the wrappers and model-level `AllowSoundSt` threading); general
  `MeetsClaim_φ`/`L3Model` unknown beyond leaf instances; runtime copies unbuilt (**do not
  merge yet**); no real ELF, proved analyzer, real x86 checker, handshake preamble or
  executable evaluation. M1 is not green.
- **Artifact/prototype status:** `artifact/` refreshed to 1833/38 in the third 2026-12-26
  pass (`M1-toy-partial-1833`, 1833 declarations / 38 modules including `ResK` 43,
  `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 2,
  `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 175 checksum
  entries, `RESULT: PASS`, never invokes `antt`; static scan only; `Lib.antt` exports 37
  modules; generator `modules_declared: 37` + `Lib` = 38). `prototype/eval/` remains a
  dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; refreshed hashes `febaa63b...` /
  `ac09c46c...`; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 125/125 tests (reference model only, synthesized fixtures);
  `prototype/manifest/` sample only.

---

## 2026-12-26 fourth batch (cert-checker 145)

New reports and artifact state for the fourth 2026-12-26 pass (commit `061c136` on `9b2bfae`
on `ff924d5`; library unchanged at 1833 declarations in 38 modules):

| File | Scope |
|---|---|
| [`checker-restoreprov-2026-12-26.md`](checker-restoreprov-2026-12-26.md) | cert-checker 125 → 145 tests (`tests/test_frame_restore_provenance.py`, 20 cases; two updated frozen assertions in `tests/test_certcheck.py`/`tests/test_hardening.py`): decoder 64-bit `mov GPR,rsp` decodes as `LeaStackAddr(base="rsp", imm=0, dest_reg=GPR)` (32-bit `mov GPR,esp` still `unsupported_operand`; pure stack loads record `StackOp.dest_reg` for width 8/16/32/64 into non-`rbp` GPR; loads into `rbp` keep `writes_rbp`, no `dest_reg`); checker spilled stack-pointer restore provenance via `_match_frame_restore`/`_match_spilled_origin`/`_match_slot_origin` (`mov [slot],reg ... mov reg,[same slot] ... mov rsp,reg` on a straight-line segment within the 64-instruction lookback, exact static rsp drift from origin through `push`/`pop`/`sub`/`add`/`lea rsp`, strict rejects for intervening rsp writes, slot overwrites, wrong width/reg/base/disp, missing origin, rbp-slot clobber, post-load slot store, incoming branches; arithmetic effective disp `d0 + delta`; rbp-based origin requires no rbp write); targeted rbp fallbacks (`mov rsp,rbp` from `mov rbp,rsp`; `lea rsp,[rbp+disp]` from in-block `lea rbp,[rsp+d]`/`mov rbp,rsp` when rbp Top, checker+analyzer share helpers, P2 window delta `-eff`; unmatched forms still reject `unsupported_rsp`/`unsupported_dynamic`/`fp_unknown`); remaining cross-base slots, rsp drift between store and reload, ALU-derived pointer values, `mov GPR,rbp` copies, `LeaStackAddr` later GPR accesses, crude widening, `ud2`/`syscall` runtime-only rejects, no proved x86 checker |
| [`docs-145-2026-12-26.md`](docs-145-2026-12-26.md) | Status-doc reconciliation to cert-checker 145 (fourth 2026-12-26 pass): verified state, old→new claims, files changed, unresolved items, verification; artifact refresh (`M1-toy-partial-1833`, 1833/38, 145 cert tests, 178 checksum entries, `RESULT: PASS`) |

2026-12-26 fourth-batch status (cert-checker 145):

- **Library unchanged:** 1833 declarations in 38 modules, 0 rejected, 0 holes, 229 dependency
  modules; canonical check exit 0, peak process/job 18431.1 MB at the 18.0 GB Job Object cap;
  verified at library commit `ff924d5` on `fa9c8f9` on `394d91a` on `90bc832` on `e36a3c4`,
  docs/artifact at `061c136` on `9b2bfae`, 2026-12-26.
- **History:** 1833/38 (`ff924d5`) → docs reconcile to 1833/38 and checker 125 (`9b2bfae`) →
  cert-checker 145, eval refresh, artifact 1833/38 checker 145 (`061c136`).
- **Cert-checker:** 145/145 tests (`prototype/cert-checker`); new
  `tests/test_frame_restore_provenance.py` (20 cases) plus two updated frozen assertions;
  decoder 64-bit `mov GPR,rsp` copy origins and stack-load `dest_reg`; checker spilled
  stack-pointer restore provenance with exact static rsp drift and strict rejects; targeted
  rbp fallbacks (`mov rsp,rbp` from `mov rbp,rsp`; `lea rsp,[rbp+disp]` from in-block
  `lea rbp`/`mov rbp,rsp` when rbp Top, shared by checker and analyzer); remaining gaps:
  cross-base slots, rsp drift between store and reload, ALU-derived pointer values,
  `mov GPR,rbp` copies, `LeaStackAddr` later GPR accesses, crude widening, `ud2`/`syscall`
  runtime-only rejects, no proved x86 checker.
- **Eval refresh:** 125 rows = 69 pass / 0 fail / 56 blocked; `run_eval.py` `E7-SUITE`
  expected `"Ran 145 tests, OK (exit 0)"` and `n == 145`; results sha256
  `e2057567c5880874c4267aebbb61788aeb5613589b97e2604018e97851d49ba4`, manifest sha256
  `1fb8c356a2f616d398f396138a17d25238bfc3af8d18c4b33c48ee26bbcddc47`.
- **Artifact/prototype status:** `artifact/` refreshed to 1833/38 in the fourth 2026-12-26
  pass (`M1-toy-partial-1833`, 1833 declarations / 38 modules including `ResK` 43,
  `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 2,
  `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 145 cert
  tests, 178 checksum entries, `RESULT: PASS`, never invokes `antt`; static scan only).
  `prototype/eval/` remains a dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked;
  refreshed hashes `e2057567...` / `1fb8c356...`; not paper results);
  `prototype/budget/` 27/27 tests; `prototype/cert-checker/` 145/145 tests (reference model
  only, synthesized fixtures); `prototype/manifest/` sample only.
- **Still open:** unchanged from the third batch (arbitrary-`K` `HasRes`/`Keep_BR` without a
  K-side `ensures` assumption; arbitrary-program `L3ModelL3R`/`HypToyL3R`; old
  `codeP0`–`codeP3` concrete `InToyR` inhabitants; legacy `Replay`/`KeepBE`/`Theorem1*` on
  legacy `InToy`; `L2SimBridge` guards and compiled flat/tree simulation; `NotStackExhaustStep`;
  executable/MIR correspondence; `valid_sound` → `Keep_B`; H1 cell-level iff/countermodel and
  concrete-state `AllowSound` threading; general `MeetsClaim_φ`/`L3Model`; runtime copies
  unbuilt, **do not merge yet**; no real ELF, proved analyzer, real x86 checker, handshake
  preamble or executable evaluation; M1 is not green).

---

## 2026-12-26 fifth batch (1851, cert-checker 168)

New reports and artifact state for the fifth 2026-12-26 pass (commit `71713cc` on `d29e743`
on `d60dad8`; library 39 modules / 1851 declarations, cert-checker 168 tests):

| File | Scope |
|---|---|
| [`table-witness-2026-12-26.md`](table-witness-2026-12-26.md) | `TableWitness.antt` (18, new module, `pub mod TableWitness` in `Lib.antt`; library 39 modules / 1851 declarations): concrete `for_tables` reserve thread `twTablesSt = at_node (op (inl (reserve for_tables)) (λ _. ret0)) (pure ∷ [])`; `twStarts`/`twStep0`/`twStep1`/`twStep2 : StackStep leafProgramT port_zero_w 64 (live twTablesSt worldEmpty) (StackState.halted (aborted table_overflow) [])`; `twState`/`twRunStep`/`twRun : RunB leafProgramT port_zero_w 64 inv0`/`twFair`/`twRuns : Runs_B leafProgramT port_zero_w 64 inv0 twRun`/`twEnds : Ends twRun (aborted table_overflow) []` (time 3; time 2 takes actual `twStep2`; stutters after); `twEndClause : {K : Claim {0,0}} {trace : List Event} → ¬ (aborted table_overflow ≡ aborted stack_overflow) × ∥ MayEndAs K (aborted table_overflow) trace ∥₁` (local equivalent because `ResK.ending_clause_tableK`/`may_end_as_tableK` remain private); meaning: concrete non-vacuous witness that `table_exhausts` is inhabited/reachable; limits: only `leafProgramT`, generic table-overflow inevitability/refutation not claimed, no `Keep_BR`/Theorem1 statement changed |
| [`checker-crossbase-lea-2026-12-26.md`](checker-crossbase-lea-2026-12-26.md) | cert-checker 145 → 168 tests (`tests/test_lea_access_and_crossbase.py`, 23 cases; no existing test files changed, `tests/test_certcheck.py` sha256 unchanged `b7f8013c143d`): decoder `Instr` gains `base_reg`/`extra_writes`, non-stack GPR memory accesses decode as `Neutral` with access metadata across mov/ALU/SSE/VEX forms, GPR writes record canonical `dest_reg` and `extra_writes`; checker/analyzer `_rbp_gap_map` tracks exact in-block rbp-rsp gap through mov/lea/push/pop/sub/add/lea rsp (reset at entry/incoming branch/rbp writes/unknown rsp writes/call/ret/jmp), `_resolve_lea_accesses` maps `[reg+k]` accesses through `LeaStackAddr` provenance to stack depth (rsp drift tracked; rbp writes kill rbp provenance; overwrite/branch/call end it; rbp Top rejects `fp_unknown`), spilled restore slots canonicalized across rbp/rsp using tracked gap and exact static rsp drift between store and reload folded into slot comparison and restore displacement; remaining gaps: indexed `[reg+index*scale]` and absolute/rip-base accesses not converted, ALU-derived pointer copies (non-lea) unsupported, provenance ends at unknown rsp writes, crude widening, `ud2`/`syscall` runtime-only rejects, no proved x86 checker |
| [`docs-1851-2026-12-26.md`](docs-1851-2026-12-26.md) | Status-doc reconciliation to 39/1851 and checker 168 (fifth 2026-12-26 pass): verified state, TableWitness summary, checker 168 summary, old→new claims, files changed, unresolved items, verification; artifact refresh (`M1-toy-partial-1851`, 39/1851, TableWitness 18, 168 cert tests, 183 checksum entries, `RESULT: PASS`) |

2026-12-26 fifth-batch status (1851 / 39 modules, cert-checker 168):

- **Library is green at 1851 declarations in 39 modules** (Allow 6, Check 111, ConcreteT1 87,
  H1Link 33, H1StepMatch 9, H1StepSound 2, HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54,
  L2SimBridge 5, L2SimHalting 17, L2SimInhabit 47, L2SimValidR 1, L2SimValidRLeaf 1, L3 50,
  L3Closure 49, LeafClose 80, Lib 0, P03Concrete 83, PortR 171, PortR2 124, Replay 85,
  ResJudge 4, ResK 43, ResKLeaf 1, ResKModel 14, ResKReplay 5, ResourcesInst 25, StackMachine
  72, TableWitness 18, Term 70, Theorem1 16, Theorem1Closed 12, Theorem1L3 7, Toy 124,
  ToyProgram 35, Vacuity 92, Witness 57; sum 1851), 0 rejected, 0 holes; 229 dependency
  modules; all 39 `.antt` files in `m1` and `rattle-src` byte-identical, LF-only, no BOM,
  zero CR, no `axiom`/`postulate`/`opaque`/`sorry`/`admit`; no trusted file edited. Exact
  command `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src`
  via `check-stack.ps1 -Tree D:\rq1-work\rattle-src\rattle` → exit 0, 39 modules, 1851
  declarations admitted, 0 not, peak process/job 18431.2 MB at the 18.0 GB Job Object cap;
  warnings unused-import only. Verified at library commit `d29e743` on `d60dad8`,
  docs/artifact at `71713cc`, 2026-12-26.
- **History:** 1833/38 (`ff924d5`) → cert-checker 145 (`061c136`) → docs 1833/38 + checker 145
  (`d60dad8`) → `TableWitness.antt` 18 + `pub mod TableWitness` in `Lib.antt` → **39 modules
  / 1851 declarations** (`d29e743`; `Lib.antt` 795 bytes / 43 lines / 38 `pub mod` exports,
  38 + Lib = 39 modules) → cert-checker **168 tests**, eval refresh, artifact 1851/39 checker
  168 (`71713cc`) → docs reconcile to 39/1851 and checker 168 (this pass).
- **TableWitness:** concrete `for_tables` reserve thread `twTablesSt`, actual
  `table_exhausts` `StackStep` `twStep2`, concrete `twRun`/`twRuns`/`twEnds` at
  `leafProgramT`, `twEndClause` for any `K`; `table_exhausts` is now demonstrated
  inhabited/reachable (no longer only "classified aborted, not refuted"); generic
  table-overflow inevitability/refutation is not claimed and generic table-overflow
  obligations stay open; local tag lemmas used because `ResK`'s
  `ending_clause_tableK`/`may_end_as_tableK` remain private; no `Keep_BR`/Theorem1 statement
  changed.
- **Cert-checker:** 168/168 tests (`prototype/cert-checker`); new
  `tests/test_lea_access_and_crossbase.py` (23 cases); decoder `base_reg`/`extra_writes` and
  access metadata; checker/analyzer cross-base spilled restore slots via tracked in-block
  rbp-rsp gap and exact static rsp drift; `LeaStackAddr`-derived stack access resolution;
  remaining gaps: indexed/absolute/rip-base accesses, ALU-derived pointer copies, provenance
  through unknown rsp writes, crude widening, `ud2`/`syscall` runtime-only rejects, no proved
  x86 checker.
- **Eval refresh:** 125 rows = 69 pass / 0 fail / 56 blocked; `run_eval.py` `E7-SUITE`
  expected `"Ran 168 tests, OK (exit 0)"` and `n == 168`; results sha256
  `824f6fc624b155f6199dd6918b767f3e414382987eae9e90363888b0ae6f3871`, manifest sha256
  `52edc9ab9f93e7615cc74d261702dfc7905a8befef2603f0c14e0fcd09c65c13`.
- **Artifact/prototype status:** `artifact/` refreshed to 1851/39 in the fifth 2026-12-26
  pass (`M1-toy-partial-1851`, 1851 declarations / 39 modules including `TableWitness` 18,
  `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 2,
  `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 168 cert
  tests, 183 checksum entries, `RESULT: PASS`, never invokes `antt`; static scan only;
  `Lib.antt` exports 38 modules; generator `modules_declared: 38` + `Lib` = 39).
  `prototype/eval/` remains a dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked;
  refreshed hashes `824f6fc6...` / `52edc9ab...`; not paper results);
  `prototype/budget/` 27/27 tests; `prototype/cert-checker/` 168/168 tests (reference model
  only, synthesized fixtures); `prototype/manifest/` sample only.
- **Still open:** unchanged from the fourth batch except that `table_exhausts` now has a
  concrete `leafProgramT` witness (generic table-overflow obligations remain open):
  arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption; arbitrary-program
  `L3ModelL3R`/`HypToyL3R`; old `codeP0`–`codeP3` concrete `InToyR` inhabitants; legacy
  `Replay`/`KeepBE`/`Theorem1*` on legacy `InToy`; `L2SimBridge` guards and compiled
  flat/tree simulation; `NotStackExhaustStep`; executable/MIR correspondence; `valid_sound`
  → `Keep_B`; H1 cell-level iff/countermodel and concrete-state `AllowSound` threading;
  general `MeetsClaim_φ`/`L3Model`; runtime copies unbuilt, **do not merge yet**; no real
  ELF, proved analyzer, real x86 checker, handshake preamble or executable evaluation; M1 is
  not green.


---

## 2026-12-26 sixth batch (cert-checker 195, E11 tabletop report)

New reports and artifact state for the sixth 2026-12-26 pass (commit `7826f32` on `a908441`
on `71713cc`; library unchanged at 39 modules / 1851 declarations, cert-checker 195 tests):

| File | Scope |
|---|---|
| [`checker-pointerarith-2026-12-26.md`](checker-pointerarith-2026-12-26.md) | cert-checker 168 → 195 tests (`tests/test_pointer_arith.py`, 27 cases; minimal frozen assertions updated in `tests/test_hardening.py` and `tests/test_frame_restore_provenance.py`, method counts unchanged; `tests/test_certcheck.py` sha256 unchanged `b7f8013c143d`): decoder decodes 64-bit `mov GPR,rbp` as `LeaStackAddr(base="rbp", imm=0, dest_reg=GPR)` (32/16-bit forms still `unsupported_operand`); `Instr` gains `src_reg`/`arith_op`/`arith_imm`; provenance-preserving pointer arithmetic for provenance registers (exact 64-bit `add/sub reg,imm` incl. accumulator `05`/`2D`, `lea reg,[reg+k]`, `inc/dec reg`, pure 64-bit `mov reg2,reg` copies) feeds `LeaStackAddr`-derived accesses, matched frame restores and spilled-slot origins; other writes/unknown arithmetic still invalidate; rbp Top still rejects `fp_unknown`; remaining gaps: indexed/absolute forms, non-exact/unknown pointer arithmetic, drift through unknown writes, `ud2`/`syscall` runtime-only rejects, crude widening, no proved x86 checker |
| [`e11-tabletop-2026-12-26.md`](e11-tabletop-2026-12-26.md) | Documentary-only mapping of the blocked E11' rows `E11-TABLETOP` and `E11-H-1`..`E11-H-10` to exact toy definitions/lemmas, prototype rules and docs (added in `7826f32`); **manual documentary mapping only — NOT execution evidence, NOT a pass row**; eval row `E11-TABLETOP` stays blocked and eval rows are unchanged (125 = 69/0/56); key gaps: runtime unbuilt/unmerged, no real ELF/P3.5, no execution/measurements for H-1..H-10 (no `E_rt`/`E_sig`/`B_root` values; no TOCTOU/ASLR/signal/vDSO/refusal observations), no manual-row mechanism in `run_eval.py`, B=0 witness threshold 16 caveat, `proposed_not_proved` vs `proposed_not_implemented` wording mismatch |
| [`docs-195-2026-12-26.md`](docs-195-2026-12-26.md) | Status-doc reconciliation to 39/1851 and checker 195 (sixth 2026-12-26 pass): verified state, pointer arithmetic summary, E11 tabletop report summary, old→new claims, files changed, unresolved items, verification; artifact refresh (`M1-toy-partial-1851`, 39/1851, TableWitness 18, 195 cert tests, 187 checksum entries, `RESULT: PASS`) |

2026-12-26 sixth-batch status (1851 / 39 modules, cert-checker 195):

- **Library unchanged:** 1851 declarations in 39 modules, 0 rejected, 0 holes, 229 dependency
  modules; canonical check exit 0, peak process/job 18431.2 MB at the 18.0 GB Job Object cap;
  all 39 `.antt` files byte-identical, LF-only, no BOM, zero CR; `TableWitness` 18 stays;
  `Lib.antt` 795 bytes / 43 lines / 38 exports.
- **History:** 39/1851 (`d29e743`) → cert-checker 168, eval refresh, artifact 1851/39 checker
  168 (`71713cc`) → docs reconcile to 39/1851 and checker 168 (`a908441`; `docs-1851`) →
  cert-checker 195, eval refresh (`E7-SUITE` 195), E11-tabletop documentary report, artifact
  1851/39 checker 195 (`7826f32`) → docs reconcile to checker 195 + tabletop report (this
  pass; `docs-195`).
- **Cert-checker:** 195/195 tests (`prototype/cert-checker`); new
  `tests/test_pointer_arith.py` (27 cases); minimal frozen assertions updated in
  `tests/test_hardening.py` and `tests/test_frame_restore_provenance.py` (method counts
  unchanged); `tests/test_certcheck.py` unchanged (`b7f8013c143d`); 64-bit `mov GPR,rbp`
  copy origins and provenance-preserving pointer arithmetic for `LeaStackAddr`-derived
  accesses, matched restores and spilled-slot origins; remaining gaps unchanged (indexed/
  absolute forms, non-exact/unknown pointer arithmetic, drift through unknown writes,
  `ud2`/`syscall` runtime-only rejects, crude widening, no proved x86 checker).
- **Eval refresh:** 125 rows = 69 pass / 0 fail / 56 blocked; `run_eval.py` `E7-SUITE`
  expected `"Ran 195 tests, OK (exit 0)"` and `n == 195`; results sha256
  `818d170019e46e694030222a3915363ead2d2b9f895479963890c74d2174d12f`, manifest sha256
  `7c99a8565d0ec9ac4e05d3974a22ed751dbc184291dbd20e767efe84ab16f332`.
- **E11' tabletop:** documentary-only mapping report; no eval row change, `E11-TABLETOP`
  stays blocked, no execution evidence; full gap list in
  [`e11-tabletop-2026-12-26.md`](e11-tabletop-2026-12-26.md).
- **Artifact/prototype status:** `artifact/` refreshed to 1851/39 (`M1-toy-partial-1851`,
  1851 declarations / 39 modules including `TableWitness` 18; 195 cert tests, 187 checksum
  entries, `RESULT: PASS`, never invokes `antt`; static scan only; `Lib.antt` exports 38
  modules; generator `modules_declared: 38` + `Lib` = 39). `prototype/eval/` remains a
  dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; refreshed hashes `818d1700...` /
  `7c99a856...`; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 195/195 tests (reference model only, synthesized fixtures);
  `prototype/manifest/` sample only.
- **Still open:** unchanged from the fifth batch (arbitrary-`K` `HasRes`/`Keep_BR` without a
  K-side `ensures` assumption; arbitrary-program `L3ModelL3R`/`HypToyL3R`; old
  `codeP0`–`codeP3` concrete `InToyR` inhabitants; legacy `Replay`/`KeepBE`/`Theorem1*` on
  legacy `InToy`; `L2SimBridge` guards and compiled flat/tree simulation;
  `NotStackExhaustStep`; executable/MIR correspondence; `valid_sound` → `Keep_B`; H1
  cell-level iff/countermodel and concrete-state `AllowSound` threading; general
  `MeetsClaim_φ`/`L3Model`; runtime copies unbuilt, **do not merge yet**; no real ELF,
  proved analyzer, real x86 checker, handshake preamble or executable evaluation; E11'
  tabletop rows stay blocked; M1 is not green).

---

## 2026-12-26 seventh batch (cert-checker 218, rbp-Top gap fallback + neutral codegen ops)

New reports and artifact state for the seventh 2026-12-26 pass (commit `d5b4e30` on `ed3fd28`
on `7826f32`; library unchanged at 39 modules / 1851 declarations, cert-checker 218 tests):

| File | Scope |
|---|---|
| [`checker-rbpfallback-ops-2026-12-26.md`](checker-rbpfallback-ops-2026-12-26.md) | cert-checker 195 -> 218 tests (`tests/test_rbp_fallback_ops.py`, 23 cases; one frozen assertion updated in `tests/test_pointer_arith.py` for the in-block `mov rbp,rsp` gap fallback; `tests/test_certcheck.py` unchanged, sha256 `b7f8013c143d`): rbp-Top gap fallback in checker+analyzer (`_rbp_gap_map` tracks in-block gap `rbp - rsp` through `mov rbp,rsp`, `lea rbp,[rsp+d]` and `lea rsp,[rbp+disp]` with exact rsp drift; when claimed rbp is Top but gap known, rbp-based `LeaStackAddr` accesses, direct rbp `StackOp`s, call/jmp `[rbp+disp]`, probe-witness rbp touches, matched restores and rbp-slot spilled origins resolve via rsp depth `eff = gap + disp`, P2 window delta `-(gap + disp)`; unmatched rbp Top still rejects `fp_unknown`), and decoder neutral integer codegen forms (`xchg` accumulator 90–97 with REX.B/66/REX.W and `dest_reg`/`extra_writes`, `98`/`99` cbw/cwde/cdqe and cwd/cdq/cqo GPR-write metadata, `9F` lahf, `9B` wait; `66` allowed on 90–99; bare `F3 90` pause only, REX-prefixed `F3 90` rejected; endbr64 and multi-byte nop covered by tests; `leave` and privileged/runtime forms `syscall`/`ud2`/`hlt`/`int`/`in`/`out`/`rdtsc` still rejected); remaining gaps: indexed/absolute forms, non-exact/unknown pointer arithmetic, drift through unknown writes, leave, crude widening, no proved x86 checker |
| [`docs-218-2026-12-26.md`](docs-218-2026-12-26.md) | Status-doc reconciliation to 39/1851 and checker 218 (seventh 2026-12-26 pass): verified state, rbp-fallback/neutral-ops summary, old->new claims (218 vs 195; eval hashes `d0ab4336`/`bac868b6` vs `818d1700`/`7c99a856`; checksums 190 vs 187), files changed, unresolved items unchanged, verification; artifact refresh (`M1-toy-partial-1851`, 39/1851, TableWitness 18, 218 cert tests, 190 checksum entries, `RESULT: PASS`) |

2026-12-26 seventh-batch status (1851 / 39 modules, cert-checker 218):

- **Library unchanged:** 1851 declarations in 39 modules, 0 rejected, 0 holes, 229 dependency
  modules; canonical check exit 0, peak process/job 18431.2 MB at the 18.0 GB Job Object cap;
  all 39 `.antt` files byte-identical, LF-only, no BOM, zero CR; `TableWitness` 18 stays;
  `Lib.antt` 795 bytes / 43 lines / 38 exports.
- **History:** 39/1851 (`d29e743`) -> cert-checker 168, eval refresh, artifact 1851/39 checker
  168 (`71713cc`) -> docs reconcile to 39/1851 and checker 168 (`a908441`; `docs-1851`) ->
  cert-checker 195, eval refresh (`E7-SUITE` 195), E11-tabletop documentary report, artifact
  1851/39 checker 195 (`7826f32`) -> docs reconcile to checker 195 + tabletop report
  (`ed3fd28`; `docs-195`) -> cert-checker 218, eval refresh (`E7-SUITE` 218), artifact
  1851/39 checker 218 (`d5b4e30`) -> docs reconcile to checker 218 (this pass; `docs-218`).
- **Cert-checker:** 218/218 tests (`prototype/cert-checker`); new
  `tests/test_rbp_fallback_ops.py` (23 cases); one frozen assertion updated in
  `tests/test_pointer_arith.py` (`test_mov_rbp_direct_restore_known_and_top` now accepts via
  the in-block `mov rbp,rsp` gap fallback; the no-origin body still rejects `fp_unknown`);
  `tests/test_certcheck.py` unchanged (`b7f8013c143d`); rbp-Top gap fallback in checker+analyzer;
  decoder neutral integer codegen forms; remaining gaps unchanged (indexed/absolute forms,
  non-exact/unknown pointer arithmetic, drift through unknown writes, leave, crude widening,
  no proved x86 checker).
- **Eval refresh:** 125 rows = 69 pass / 0 fail / 56 blocked; `run_eval.py` `E7-SUITE`
  expected `"Ran 218 tests, OK (exit 0)"` and `n == 218`; results sha256
  `d0ab4336d8e341740bb66d895350d925727d7a655b19688bdf601b7072ce799b`, manifest sha256
  `bac868b68c80702fe12ea75a8de319dd14681c3a7b9dd1a3d700136830772d94`.
- **Artifact/prototype status:** `artifact/` refreshed to 1851/39 (`M1-toy-partial-1851`,
  1851 declarations / 39 modules including `TableWitness` 18; 218 cert tests, 190 checksum
  entries, `RESULT: PASS`, never invokes `antt`; static scan only; `Lib.antt` exports 38
  modules; generator `modules_declared: 38` + `Lib` = 39). `prototype/eval/` remains a
  dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; refreshed hashes `d0ab4336...` /
  `bac868b6...`; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 218/218 tests (reference model only, synthesized fixtures);
  `prototype/manifest/` sample only.
- **Still open:** unchanged from the sixth batch (arbitrary-`K` `HasRes`/`Keep_BR` without a
  K-side `ensures` assumption; arbitrary-program `L3ModelL3R`/`HypToyL3R`; old
  `codeP0`–`codeP3` concrete `InToyR` inhabitants; legacy `Replay`/`KeepBE`/`Theorem1*` on
  legacy `InToy`; `L2SimBridge` guards and compiled flat/tree simulation;
  `NotStackExhaustStep`; executable/MIR correspondence; `valid_sound` -> `Keep_B`; H1
  cell-level iff/countermodel and concrete-state `AllowSound` threading; general
  `MeetsClaim_φ`/`L3Model`; runtime copies unbuilt, **do not merge yet**; no real ELF,
  proved analyzer, real x86 checker, handshake preamble or executable evaluation; E11'
  tabletop rows stay blocked; M1 is not green).

---

## 2026-12-26 eighth batch (cert-checker 248, leave C9 semantics, RIP-relative/absolute memory, push/pop r/m64)

New reports and artifact state for the eighth 2026-12-26 pass (commit `7a793f8` on `25465b6`
on `d5b4e30`; library unchanged at 39 modules / 1851 declarations, cert-checker 248 tests):

| File | Scope |
|---|---|
| [`checker-leave-ripmem-2026-12-26.md`](checker-leave-ripmem-2026-12-26.md) | cert-checker 218 -> 248 tests (`tests/test_leave_ripmem.py`, 30 cases; two frozen `leave` assertions in `tests/test_certcheck.py` replaced by `c8 00 00 00` enter and `c2 08 00` ret imm16, sha256 `1ea045d8b83c` vs old `b7f8013c143d`; one frozen `c9` rejection entry in `tests/test_rbp_fallback_ops.py` replaced by `c8`, hash `f91d3265...`; new test file hash `d30005fb...`): explicit `Leave` class for `C9` with checker/analyzer transfer (`rsp := rbp; pop rbp`; new depth `rbp_depth - 8` under the checker depth convention, rbp Top; saved-rbp read bound `rbp_hi + 8`; rbp-Top in-block gap fallback; non-singleton interval bounds; P2 window drop accounting; P3 explicit probe requirement/synthesis via `_leave_drop_amount`), RIP-relative/absolute non-branch memory metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`, Neutral with width/read/write/dest/store; branch RIP handling unchanged), and push r/m64 memory (`FF /6`) / pop r/m64 register-memory (`8F /0`) forms with stack bounds, red-zone, `fp_unknown` gap fallback and spilled-restore matcher abort on memory pop; remaining gaps: `enter` (`C8`) and `ret imm16` rejected, privileged/runtime forms rejected, indexed forms, non-exact/unknown pointer arithmetic, drift through unknown writes, crude widening, no proved x86 checker |
| [`docs-248-2026-12-26.md`](docs-248-2026-12-26.md) | Status-doc reconciliation to 39/1851 and checker 248 (eighth 2026-12-26 pass): verified state, leave/ripmem/push-pop summary, old->new claims (248 vs 218; eval hashes `f9a5cc9c`/`39b1f977` vs `d0ab4336`/`bac868b6`; checksums 193 vs 190), files changed, unresolved items unchanged, verification; artifact refresh (`M1-toy-partial-1851`, 39/1851, TableWitness 18, 248 cert tests, 193 checksum entries, `RESULT: PASS`) |

2026-12-26 eighth-batch status (1851 / 39 modules, cert-checker 248):

- **Library unchanged:** 1851 declarations in 39 modules, 0 rejected, 0 holes, 229 dependency
  modules; canonical check exit 0, peak process/job 18431.2 MB at the 18.0 GB Job Object cap;
  all 39 `.antt` files byte-identical, LF-only, no BOM, zero CR; `TableWitness` 18 stays;
  `Lib.antt` 795 bytes / 43 lines / 38 exports.
- **History:** 39/1851 (`d29e743`) -> cert-checker 168, eval refresh, artifact 1851/39 checker
  168 (`71713cc`) -> docs reconcile to 39/1851 and checker 168 (`a908441`; `docs-1851`) ->
  cert-checker 195, eval refresh (`E7-SUITE` 195), E11-tabletop documentary report, artifact
  1851/39 checker 195 (`7826f32`) -> docs reconcile to checker 195 + tabletop report
  (`ed3fd28`; `docs-195`) -> cert-checker 218, eval refresh (`E7-SUITE` 218), artifact
  1851/39 checker 218 (`d5b4e30`) -> docs reconcile to checker 218 (`25465b6`; `docs-218`) ->
  cert-checker 248, eval refresh (`E7-SUITE` 248), artifact 1851/39 checker 248 (`7a793f8`) ->
  docs reconcile to checker 248 (this pass; `docs-248`).
- **Cert-checker:** 248/248 tests (`prototype/cert-checker`); new
  `tests/test_leave_ripmem.py` (30 cases); two frozen assertions updated in
  `tests/test_certcheck.py` (`c9` replaced by `c8 00 00 00` enter and `c2 08 00` ret imm16;
  sha256 now `1ea045d8b83c...` vs old `b7f8013c143d...`); one frozen `c9` rejection entry
  replaced by `c8` in `tests/test_rbp_fallback_ops.py`; explicit `Leave` class for `C9` with
  checker/analyzer transfer and P2/P3 accounting; RIP-relative/absolute non-branch memory
  metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`, Neutral); push r/m64 memory and
  pop r/m64 register/memory forms; remaining gaps (enter C8, ret imm16, privileged/runtime
  forms, indexed forms, non-exact/unknown pointer arithmetic, drift through unknown writes,
  crude widening, no proved x86 checker).
- **Eval refresh:** 125 rows = 69 pass / 0 fail / 56 blocked; `run_eval.py` `E7-SUITE`
  expected `"Ran 248 tests, OK (exit 0)"` and `n == 248`; `E7-SUITE` inputs hash
  `tests_sha256=1ea045d8b83c`; results sha256
  `f9a5cc9c0f4320290cd3331859fdc88d49f473d132ea48c2ec4b6d5675ee4c67`, manifest sha256
  `39b1f977a5fb01361f6ab500d8a295fb4017e44177747054106e915d7250d3e3`.
- **Artifact/prototype status:** `artifact/` refreshed to 1851/39 (`M1-toy-partial-1851`,
  1851 declarations / 39 modules including `TableWitness` 18; 248 cert tests, 193 checksum
  entries, `RESULT: PASS`, never invokes `antt`; static scan only; `Lib.antt` exports 38
  modules; generator `modules_declared: 38` + `Lib` = 39). `prototype/eval/` remains a
  dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; refreshed hashes `f9a5cc9c...` /
  `39b1f977...`; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 248/248 tests (reference model only, synthesized fixtures);
  `prototype/manifest/` sample only.
- **Still open:** unchanged from the seventh batch (arbitrary-`K` `HasRes`/`Keep_BR` without a
  K-side `ensures` assumption; arbitrary-program `L3ModelL3R`/`HypToyL3R`; old
  `codeP0`–`codeP3` concrete `InToyR` inhabitants; legacy `Replay`/`KeepBE`/`Theorem1*` on
  legacy `InToy`; `L2SimBridge` guards and compiled flat/tree simulation;
  `NotStackExhaustStep`; executable/MIR correspondence; `valid_sound` -> `Keep_B`; H1
  cell-level iff/countermodel and concrete-state `AllowSound` threading; general
  `MeetsClaim_φ`/`L3Model`; runtime copies unbuilt, **do not merge yet**; no real ELF,
  proved analyzer, real x86 checker, handshake preamble or executable evaluation; E11'
  tabletop rows stay blocked; M1 is not green).

---

## 2026-12-27 batch (cert-checker 268, tooling + ELF fixtures)

New reports and artifact state for the 2026-12-27 ninth pass (commit `0034605` on `66ca182`
on `7a793f8`; library unchanged at 39 modules / 1851 declarations, cert-checker 268 tests):

| File | Scope |
|---|---|
| [`checker-tooling-elf-2026-12-27.md`](checker-tooling-elf-2026-12-27.md) | cert-checker 248 -> 268 tests (all new files; `tests/test_certcheck.py` unchanged, sha256 `1ea045d8b83c`): `certcheck/tooling.py` (strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring `claim`/`explicit`, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar with `serialize_manifest`/`parse_manifest_bytes`/`verify_manifest_bytes`), `certcheck/emit_cli.py` (`python -m certcheck.emit_cli emit|verify|verify-manifest`), 20 new tests in `tests/test_tooling.py`, and deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/` (`rattle_pie.py`, `build_fixtures.py`, `rattle_shapes_pie.elf` 16384 B sha256 `76b8090cd7df3e821ed14ca4e013cd4a9ba7f8b944c5c0f5a7825729793e9471`, `rattle_shapes_pie.plan.json`, `README.md`): 8 certified functions covering Rattle prologue/`lea` stack accesses/`leave`/matched restore/spilled slot/push-pop r/m64/raw+RELA jump tables/P3 probe drop, plus 4 uncertified probe functions; fixture results: frame bounds `{0:64, 1:24, 2:72, 3:40, 4:40, 5:48, 6:56, 7:4104}`, `w_max = 4096`, `claim` accepts / `explicit` rejects `probe_missing` at `(7, 0x1408)` and conversely `probe_unexpected`; 12 remaining real-Rattle-ELF rejection points (ELF container static PIE only, relocations RELATIVE only, address/segment caps, runtime-only/unsupported opcodes incl. outlined panic paths, stack-pointer escapes, unmatched `NonConstRsp`, large lowerings/P2 window, control flow/call depth/targets, indirect CFG/jump tables, rbp/frame provenance, store policy, function-region metadata); remaining limits: prototype/reference scope only, synthetic fixture only, job document structure only (no semantic validation), manifests unsigned/not in certificate schema, 2x checker work per emission |
| [`docs-268-2026-12-27.md`](docs-268-2026-12-27.md) | Status-doc reconciliation to 39/1851 and checker 268 (2026-12-27 ninth pass): verified state, tooling/ELF-fixture summary, old->new claims (268 vs 248; eval hashes `d60c1fe3`/`529ee270` vs `f9a5cc9c`/`39b1f977`; checksums 204 vs 193), files changed, unresolved items unchanged, verification; artifact refresh (`M1-toy-partial-1851`, 39/1851, TableWitness 18, 268 cert tests, 204 checksum entries, `RESULT: PASS`) |

2026-12-27 ninth-batch status (1851 / 39 modules, cert-checker 268):

- **Library unchanged:** 1851 declarations in 39 modules, 0 rejected, 0 holes, 229 dependency
  modules; canonical check exit 0, peak process/job 18431.2 MB at the 18.0 GB Job Object cap;
  all 39 `.antt` files byte-identical, LF-only, no BOM, zero CR; `TableWitness` 18 stays;
  `Lib.antt` 795 bytes / 43 lines / 38 exports.
- **History:** 39/1851 (`d29e743`) -> cert-checker 168, eval refresh, artifact 1851/39 checker
  168 (`71713cc`) -> docs reconcile to 39/1851 and checker 168 (`a908441`; `docs-1851`) ->
  cert-checker 195, eval refresh (`E7-SUITE` 195), E11-tabletop documentary report, artifact
  1851/39 checker 195 (`7826f32`) -> docs reconcile to checker 195 + tabletop report
  (`ed3fd28`; `docs-195`) -> cert-checker 218, eval refresh (`E7-SUITE` 218), artifact
  1851/39 checker 218 (`d5b4e30`) -> docs reconcile to checker 218 (`25465b6`; `docs-218`) ->
  cert-checker 248, eval refresh (`E7-SUITE` 248), artifact 1851/39 checker 248 (`7a793f8`) ->
  docs reconcile to checker 248 (`66ca182`; `docs-248`) -> cert-checker 268, eval refresh
  (`E7-SUITE` 268), artifact 1851/39 checker 268 (`0034605`) -> docs reconcile to checker 268
  (this pass; `docs-268`).
- **Cert-checker:** 268/268 tests (`prototype/cert-checker`); all new files (`certcheck/tooling.py`,
  `certcheck/emit_cli.py`, `tests/test_tooling.py`, `tests/fixtures_elf/`); no existing
  `certcheck/` analyzer/decoder/checker file changed; `tests/test_certcheck.py` unchanged,
  sha256 `1ea045d8b83c`; strict `rq1-stack-cert-job/1` job parser (exact keys/types, `mir_id`
  u32, size positive u64, unique functions, optional hints/policy/budget), P2/P3 policy wiring
  (`claim` = P1+P2, `explicit` = P1+P2+P3; `policy_report` runs both), analyzer driver
  (`verified` only if checker accepts under the requested policy; `rejected` still returns
  certificate bytes for diagnosis; `analyzer_failed` records class/detail/at), canonical
  `rq1-stack-cert-manifest/1` sidecar (image+certificate sha256/size binding, per-function
  summary, both policy verdicts, recomputed in `verify_manifest_bytes`), CLI `emit|verify|
  verify-manifest` with exit 0/1/2, deterministic byte-built static PIE fixture with 8
  certified + 4 uncertified probe functions; remaining gaps: no real Rattle ELF, 12 documented
  real-Rattle-ELF rejection points, prototype/reference scope only, no proved x86 checker, no
  semantic validation of job documents, unsigned manifests.
- **Eval refresh:** 125 rows = 69 pass / 0 fail / 56 blocked; `run_eval.py` `E7-SUITE`
  expected `"Ran 268 tests, OK (exit 0)"` and `n == 268`; `E7-SUITE` inputs hash
  `tests_sha256=1ea045d8b83c` (`tests/test_certcheck.py` unchanged; new tests are in
  `tests/test_tooling.py`); results sha256
  `d60c1fe370518a2a7bb36cea41c84f5db07ececb36de8801abb1b228823c0134`, manifest sha256
  `529ee2708d33badde9abcafd9fe9df745514d7478af7821354adaab8bfb39ff1`.
- **Artifact/prototype status:** `artifact/` refreshed to 1851/39 (`M1-toy-partial-1851`,
  1851 declarations / 39 modules including `TableWitness` 18; 268 cert tests, 204 checksum
  entries after this report (203 before), `RESULT: PASS`, never invokes `antt`; static scan
  only; `Lib.antt` exports 38 modules; generator `modules_declared: 38` + `Lib` = 39).
  `prototype/eval/` remains a dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; refreshed
  hashes `d60c1fe3...` / `529ee270...`; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 268/268 tests (reference model only, synthesized + deterministic
  byte-built fixtures); `prototype/manifest/` sample only.
- **Still open:** unchanged from the eighth batch (arbitrary-`K` `HasRes`/`Keep_BR` without a
  K-side `ensures` assumption; arbitrary-program `L3ModelL3R`/`HypToyL3R`; old
  `codeP0`–`codeP3` concrete `InToyR` inhabitants; legacy `Replay`/`KeepBE`/`Theorem1*` on
  legacy `InToy`; `L2SimBridge` guards and compiled flat/tree simulation;
  `NotStackExhaustStep`; executable/MIR correspondence; `valid_sound` -> `Keep_B`; H1
  cell-level iff/countermodel and concrete-state `AllowSound` threading; general
  `MeetsClaim_φ`/`L3Model`; runtime copies unbuilt, **do not merge yet**; no real ELF,
  proved analyzer, real x86 checker, handshake preamble or executable evaluation; E11'
  tabletop rows stay blocked; M1 is not green).

---

## 2026-12-27 batch 2 (LeafK 40/1876, cert-checker 313)

New reports and artifact state for the 2026-12-27 tenth pass: library commit `07276ef` (on
`1737bfa` on `0034605`) adds `LeafK` 25 reaching **40 modules / 1876 declarations**;
cert-checker commit `6bd11dd` (on `07276ef`) reaches **313 tests**; artifact refreshed to
`M1-toy-partial-1876` (313 cert tests, 208 checksum entries before this docs pass, 209 after):

| File | Scope |
|---|---|
| [`leafk-2026-12-27.md`](leafk-2026-12-27.md) | New module `LeafK.antt` (25 declarations; `pub mod LeafK` in `Lib.antt`, 39 exports + `Lib` = 40 modules; visibility-only `pub` marks in `ResK` 2 and `TableWitness` 5): `leafCoreK`, `leafWitnessRK`, `theorem1_leaf_K_core`, `theorem1_leaf_unit_R_core`, `theorem1_leaf_toy_K_core`, `leafNoResidualK`, `theorem1_leaf_K_closed` (closed leaf theorem for arbitrary `K` under `KZeroOK K` and `K.total ≡ some A`); private `twToStepBE`/`twOldOf`/`twIsMoveBE`/`twFairBE`/`twOldStepBE`, public `twRunBE`/`twRunsBE`/`twEndsBE` (embedding `TableWitness.twRun` into the extended decorated machine); `twEndClauses_K`, `tw_table_ends_K`, `tw_table_total_K`, `tw_ends_table_K`, generic `tw_table_overflow_clause`, `tw_table_overflow_unit`/`tw_table_overflow_toy`, `twRun_keep_K`, `tw_table_total_unit`/`tw_table_total_toy`; canonical wrapper check on `rattle-src` exit 0, 40 modules / 1876 declarations admitted, 0 rejected, 0 holes, peak process/job 18431.3 MB at the 18.0 GB cap; failed routes/reverts documented; no new axioms/trusted edits |
| [`checker-widen-forms-2026-12-27.md`](checker-widen-forms-2026-12-27.md) | cert-checker 268 -> 313 tests (45 new tests in `tests/test_widen_and_forms.py`; `tests/test_certcheck.py` unchanged, sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): bounded threshold widening in the analyzer (`WIDEN_AFTER = 64`, `_WIDEN_THRESHOLDS = (64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24, 1<<32, MAX_PHI)`, per-component snapping, phase-2 post-fixpoint still sound; stable-depth loops accepted, growing loops rejected); decoder forms `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe` (`0F 38 F0/F1`), `crc32` (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`); indexed operand metadata (`index_reg`/`scale`/`sib_base_reg`; `base_reg`/`mem_kind` shape preserved); shared-resolver reject codes `indexed_stack_access`/`stack_ptr_escape` in `errors.py` (52 codes); `enter`/`ret imm16` still `unsupported_instr` with exact reasons; Rattle end-to-end fixtures (leave prologue/lea, spilled restore + push/pop r/m, jump table + leave, matched `mov rsp,reg` restore); remaining limits (segment-scoped escape tracking, non-indexed `push qword [reg]` Neutral, P2 call-in-loop window, no proved x86 checker); README deltas section applied to `prototype/cert-checker/README.md` |
| [`docs-1876-2026-12-27.md`](docs-1876-2026-12-27.md) | Status-doc reconciliation to 40/1876 and checker 313 (2026-12-27 tenth pass): verified state, LeafK and widening/forms summaries, eval hashes (`579a57b4...`/`b247fb14...`/`713c2c18...`), artifact 40/1876 checker 313 209 checksums, tests/hashes, limits, commit chain, files changed, verification |

2026-12-27 batch-2 status (1876 / 40 modules, cert-checker 313):

- **Library:** 1876 declarations in 40 modules (`LeafK` 25 new; per-module counts otherwise
  unchanged: `TableWitness` 18, `ResK` 43, etc.), 0 rejected, 0 holes, 229 dependency modules;
  canonical check exit 0, peak process/job 18431.3 MB at the 18.0 GB Job Object cap; all 40
  `.antt` files byte-identical, LF-only, no BOM, zero CR; `Lib.antt` adds `pub mod LeafK`
  (39 `pub mod` exports, `Lib` module 40; 39 + Lib = 40 modules); visibility-only `pub` marks
  in `ResK` (2: `may_end_as_tableK`, `ending_clause_tableK`) and `TableWitness` (5: `twStarts`,
  `twRun`, `twFair`, `twRuns`, `twEnds`). Closed leaf theorem for arbitrary `K` under
  `KZeroOK K` and `K.total ≡ some A` (`theorem1_leaf_K_closed`, generic `leafNoResidualK`),
  `TableWitness.twRun` embedded into the extended machine (`twRunBE`/`twRunsBE`/`twEndsBE`),
  arbitrary-`K` table-ending corollaries (`twEndClauses_K`/`tw_table_ends_K`/`tw_table_total_K`/
  `tw_table_overflow_clause`/`twRun_keep_K`).
- **History:** 39/1851 (`d29e743`) -> ... -> cert-checker 268, eval refresh (`E7-SUITE` 268),
  artifact 1851/39 checker 268 (`0034605`) -> docs reconcile to checker 268 (`1737bfa`;
  `docs-268`) -> `LeafK` 25, 40 modules / 1876 declarations (`07276ef`) -> cert-checker 313,
  eval refresh (`E7-SUITE` 313, tests_sha256 `1ea045d8b83c`, results `579a57b4...`, manifest
  `b247fb14...`, manifest.yaml `713c2c18...`), artifact 1876/40 checker 313 (`6bd11dd`) -> docs
  reconcile to 40/1876 + checker 313 (this pass; `docs-1876`).
- **Cert-checker:** 313/313 tests (`prototype/cert-checker`); 268 existing + 45 new tests in
  `tests/test_widen_and_forms.py` (`TestBoundedWidening` 7, `TestIndexedStackDerivedAccess` 8,
  `TestStackPtrEscape` 6, `TestShldShrd` 7, `TestMovbeCrc32` 11, `TestEnterRetImm16Frozen` 2,
  `TestRattleEndToEnd` 4); `tests/test_certcheck.py` unchanged, sha256
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; bounded threshold widening
  (`WIDEN_AFTER = 64`, ladder to `MAX_PHI`, per-component snapping, phase-2 post-fixpoint
  unchanged), `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe` (`0F 38 F0/F1`), `crc32`
  (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`), indexed operand metadata
  (`index_reg`/`scale`/`sib_base_reg`; `base_reg`/`mem_kind` shape preserved), shared-resolver
  reject codes `indexed_stack_access`/`stack_ptr_escape` (52 codes); `enter`/`ret imm16` still
  `unsupported_instr` with exact reasons; Rattle end-to-end fixtures; remaining gaps: escape
  tracking straight-line-segment scoped, non-indexed `push qword [reg]` through provenance
  still Neutral, storing `rsp`/`rbp` itself is not escape, P2 window still accumulates call
  depth around loops, no proved x86 checker.
- **Artifact/prototype status:** `artifact/` refreshed to 1876/40 (`M1-toy-partial-1876`, 1876
  declarations / 40 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14,
  `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 2, `L2SimBridge` 5,
  `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 313 cert tests, 209 checksum
  entries after this report (208 before), `RESULT: PASS`, never invokes `antt`; static scan
  only; `Lib.antt` exports 39 modules; generator `modules_declared: 39` + `Lib` = 40; docstring
  40/1876 and 313/313; `verify.py` manifest generator `modules_declared` check 39).
  `prototype/eval/` remains a dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; refreshed
  hashes `579a57b4...` / `b247fb14...`; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 313/313 tests (reference model only, synthesized + deterministic
  byte-built fixtures); `prototype/manifest/` sample only.
- **Still open:** arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption
  (arbitrary-`K` `HasResR` unrestricted refuted at the leaf; `KZeroOK K` sufficient and
  `theorem1_leaf_K_closed` closes the leaf theorem for arbitrary `K` under `KZeroOK K` and
  `K.total ≡ some A`); arbitrary-program `L3ModelL3R`/`HypToyL3R`; old `codeP0`–`codeP3`
  concrete `InToyR` inhabitants; legacy `Replay`/`KeepBE`/`Theorem1*` on legacy `InToy`;
  `L2SimBridge` guards and compiled flat/tree simulation; `NotStackExhaustStep`;
  executable/MIR correspondence; `valid_sound` -> `Keep_B`; H1 cell-level iff/countermodel and
  concrete-state `AllowSound` threading; general `MeetsClaim_φ`/`L3Model`; runtime copies
  unbuilt, **do not merge yet**; no real ELF, proved analyzer, real x86 checker, handshake
  preamble or executable evaluation; E11' tabletop rows stay blocked; M1 is not green.

---

## 2026-12-27 batch 3 (misc2 40/1885, cert-checker 335)

New reports and artifact state for the 2026-12-27 eleventh/twelfth pass: cert-checker commit
`7dedf3f` (on `522bc86` on `6bd11dd`) reaches **335 tests**; library commit `f529373` (on
`7dedf3f`) adds misc2 +9 reaching **40 modules / 1885 declarations**; artifact refreshed to
`M1-toy-partial-1885` (335 cert tests, 212 checksum entries before this docs pass, 213 after):

| File | Scope |
|---|---|
| [`misc2-2026-12-27.md`](misc2-2026-12-27.md) | misc2 proof-engineering report (work tree `D:\rq1-work\work-misc2`; only `check-stack.ps1` wrapper used; no trusted edits; no new axioms): green at **40 modules / 1885 declarations admitted**, 0 rejected, 0 holes, 229 dependency modules (baseline 40/1876); +9 declarations in three existing modules (no new module, `Lib.antt` unchanged, no visibility-only `pub` edits): `Term.antt` 70 → 75 (private `p2_fuel`, `p2_rec_fd`, `rootfuel_P2` (P2 at universal threshold 8256 via `P2_universal`), `run_terminates_P2`, `ends_exists_P2`, completing the P0–P3 `RootFuel` family; adds `◌*◌` to the `Prim.Native.Nat` use line and `P2_universal` to the `RattleStack.Toy` use line), `L3Closure.antt` 49 → 52 (`abbrev pub l3cMeetsClaim_gen` general `MeetsClaim_φ` constructor: `Handshake_code exec B → NoResidualAbort K_toy p → ((o)(tr) → MayEnd p (main_call main) o tr → (o ≡ returned ret0v) × (tr ≡ [])) → MeetsClaim_φ p main K_toy B exec`; `abbrev pub l3cMeetsClaim_no_residual : MeetsClaim_φ → NoResidualAbort K p`; `abbrev pub l3cMeetsClaim_ends : MeetsClaim_φ → MayEnd → MayEndAs K o tr`), `H1Link.antt` 33 → 34 (`abbrev pub AllowSoundSt_used : {B : ℕ} → {st st' : StackThread} → st.used ≡ st'.used → AllowSoundSt B st → AllowSoundSt B st'`); failed/reverted routes: two-declaration H1Link batch (`AllowSoundSt_used` + `AllowSoundSt_of_credit`) hit `memory allocation of 41664 bytes failed` at 18431.9 MB; single `AllowSoundSt_of_credit` hit `memory allocation of 22528 bytes failed` at 18431.5 MB (reverted; exact blocked type in report); work-tree log peak 18431.5 MB, canonical `rattle-src` wrapper check exit 0 peak process/job 18431.3 MB at the 18.0 GB cap; remaining limits unchanged (H1 cell-level iff/countermodel blocked by trusted `Model` API; concrete-state `AllowSound` threading blocked; `valid_sound -> Keep_B` open; arbitrary-program `L3ModelL3R` open; old `codeP0`–`codeP3` threshold realizability unchanged; `RootFuel` separate from `ResProof` and vacuous over legacy `InToy`) |
| [`checker-forms-round2-2026-12-27.md`](checker-forms-round2-2026-12-27.md) | cert-checker 313 -> 335 tests (22 new tests in `tests/test_forms_round2.py`; `tests/test_certcheck.py` unchanged, sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; existing methods in `tests/test_tooling.py` extended in place): `certcheck/checker.py` P2 window pass treats `CallRel`/`CallInd` as a transient return-slot dip (at a call pc with incoming lowering `s`: `call_peak = s + 8`, `delta = 0`, `out_s = s` propagated; `peak = max(out_s, call_peak)` checked against `RESERVE` (`window_exceeded` above 4112); `w_max` records `max(s, call_peak, out_s)`; stable-depth loop with call accepts, straight-line consecutive calls no longer accumulate, growing loops still reject; rejected routes: reset `s := 0` at calls (weakens `E_sig + W_max` margin), composing callee frame bounds into caller window); `certcheck/decode.py` adds `0F AE E8/F0/F8` lfence/mfence/sfence (exact bare encodings, GPR-free `Neutral`, no legacy/REX prefix, other mod=3/prefix forms reject) and `0F AE /7` clflush m8 (read-class: `StackOp(base=rsp|rbp, disp, width=1, is_read=True)` or `_other_mem(..., width=1, is_read=True, is_write=False)` metadata; provenance/`indexed_stack_access`/`stack_ptr_escape`/`fp_unknown`/`red_zone_call` rules apply; REX.B/X allowed, REX.W/REX.R reject; all other `0F AE` forms and `66 0F AE /7` clflushopt/`66 0F AE /6` clwb reject `unsupported_instr`); `tests/fixtures_elf/rattle_pie.py` `TEXT_SPAN` 0x600 -> 0x800, certified `FUNCS` mir 0..10 (8 `shld_shrd_forms` phi 40, 9 `movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 `call_loop` phi 32 exercising the P2 fix), `EXTRA_FUNCS` renumbered mir 11..16 (new probes 15 `indexed_stack_access_probe` @0x1700 failing `indexed_stack_access` at (15, 0x1709) and 16 `stack_ptr_escape_probe` @0x1720 failing `stack_ptr_escape` at (16, 0x1730)); fixture hashes elf sha256 `e6f8599166b12948337ab6d5c7865e01d5397bb9c7a0b9d119edfefc77a78e18` (16384 B), plan `6ec9d87ad884f294b5a96b51b2b72b56ce444cac34943eebb5b2d92d1f6334d1` (1256 B); 22 new tests (`TestWindowLoopWithCall` 10, `TestFencesAndClflush` 9, `TestLzcntTzcnt` 3); limits: P2 window per-function (callee frame not composed into caller `w_max`), `clflush` approximated as 1-byte read (no cache-line crossing), `clflushopt`/`clwb`/other cache forms rejected, fences decoded only bare, fixture synthetic only (mir 15/16 one shape each), escape/provenance straight-line-segment scoped; README deltas section applied to `prototype/cert-checker/README.md` |
| [`docs-1885-2026-12-27.md`](docs-1885-2026-12-27.md) | Status-doc reconciliation to 40/1885 and cert-checker 335 (2026-12-27 eleventh/twelfth pass): verified state, misc2 and round-2 checker summaries, eval hashes (`d0cf4677...`/`16b3cef0...`/`53a99a24...`), artifact 40/1885 checker 335 213 checksums, tests/hashes, limits, commit chain, files changed, verification |

2026-12-27 batch-3 status (1885 / 40 modules, cert-checker 335):

- **Library:** 1885 declarations in 40 modules (`Term` 75, `L3Closure` 52, `H1Link` 34; all other
  per-module counts unchanged from 40/1876: `Allow` 6, `Check` 111, `ConcreteT1` 87,
  `H1StepMatch` 9, `H1StepSound` 2, `HasRes` 90, `InToyFix` 62, `KeepBE` 89, `L2Sim` 54,
  `L2SimBridge` 5, `L2SimHalting` 17, `L2SimInhabit` 47, `L2SimValidR` 1, `L2SimValidRLeaf` 1,
  `L3` 50, `LeafClose` 80, `LeafK` 25, `Lib` 0, `P03Concrete` 83, `PortR` 171, `PortR2` 124,
  `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5,
  `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18, `Theorem1` 16, `Theorem1Closed` 12,
  `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92, `Witness` 57), 0 rejected, 0 holes,
  229 dependency modules; `Lib.antt` unchanged (39 `pub mod` exports + `Lib` = 40 modules; 44
  lines / 809 bytes); canonical check on `rattle-src` exit 0, peak process/job 18431.3 MB at the
  18.0 GB cap. New: `Term` P2 root fuel (`p2_fuel`, `p2_rec_fd`, `rootfuel_P2`,
  `run_terminates_P2`, `ends_exists_P2`, P2 at 8256 via `P2_universal`, completing P0–P3
  `RootFuel`), `L3Closure` general `MeetsClaim_φ` constructor `l3cMeetsClaim_gen` +
  `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends` projections, `H1Link` `AllowSoundSt_used`;
  `AllowSoundSt_of_credit` reverted at `memory allocation of 22528 bytes failed` (18431.5 MB;
  two-declaration batch `memory allocation of 41664 bytes failed` at 18431.9 MB).
- **History:** ... -> cert-checker 313, eval refresh (`E7-SUITE` 313, results `579a57b4...`,
  manifest `b247fb14...`, manifest.yaml `713c2c18...`), artifact 1876/40 checker 313 (`6bd11dd`)
  -> docs reconcile to 40/1876 + checker 313 (`522bc86`; `docs-1876`) -> cert-checker 335 round
  2 (`7dedf3f`), eval refresh (`E7-SUITE` 335, `tests_sha256=1ea045d8b83c`, results
  `d0cf4677...`, manifest `16b3cef0...`, manifest.yaml `53a99a24...`), artifact 40/1876 +
  checker 335 (212 checksums before docs-1885) -> `f529373` misc2 40/1885 (artifact
  `M1-toy-partial-1885`, 213 checksums after `docs-1885`) -> docs reconcile to 40/1885 +
  checker 335 (this pass; `docs-1885`).
- **Cert-checker:** 335/335 tests (`prototype/cert-checker`); 313 existing + 22 new in
  `tests/test_forms_round2.py` (`TestWindowLoopWithCall` 10, `TestFencesAndClflush` 9,
  `TestLzcntTzcnt` 3); `tests/test_certcheck.py` unchanged, sha256
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; P2 window transient call
  dip, `0F AE` fences/clflush, expanded ELF fixture (11 certified functions mir 0..10 + probes
  mir 11..16, text span 0x800, elf sha256 `e6f85991...`, plan `6ec9d87a...`); remaining limits
  from the report (per-function P2 window, clflush 1-byte read, bare fences only, synthetic
  fixture, straight-line-segment escape/provenance).
- **Artifact/prototype status:** `artifact/` refreshed to 1885/40 (`M1-toy-partial-1885`, 1885
  declarations / 40 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14,
  `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 2, `L2SimBridge` 5,
  `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 335 cert tests, 213 checksum
  entries after this report (212 before), `RESULT: PASS`, never invokes `antt`; static scan
  only; `verify.py` EXPECTED_MODULES `Term` 75, `L3Closure` 52, `H1Link` 34,
  EXPECTED_DECL_TOTAL 1885, EXPECTED_CERT_TESTS 335; generator `modules_declared: 39` + `Lib` =
  40). `prototype/eval/` remains a dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked;
  refreshed hashes `d0cf4677...` / `16b3cef0...`; `E7-SUITE` 335; not paper results);
  `prototype/budget/` 27/27 tests; `prototype/cert-checker/` 335/335 tests (reference model
  only, synthesized + deterministic byte-built fixtures); `prototype/manifest/` sample only.
- **Still open:** arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption
  (`KZeroOK K` sufficient and `theorem1_leaf_K_closed` closes the leaf theorem under `KZeroOK K`
  and `K.total ≡ some A`; unrestricted arbitrary-`K` `HasResR` refuted at the leaf);
  arbitrary-program `L3ModelL3R`/`HypToyL3R`; old `codeP0`–`codeP3` concrete `InToyR`
  inhabitants; legacy `Replay`/`KeepBE`/`Theorem1*` on legacy `InToy`; `L2SimBridge` guards and
  compiled flat/tree simulation; `NotStackExhaustStep`; executable/MIR correspondence;
  `valid_sound` -> `Keep_B`; H1 cell-level iff/countermodel and concrete-state `AllowSound`
  threading; general `MeetsClaim_φ`/`L3Model`; `RootFuel` complete P0–P3 but separate from
  `ResProof` and vacuous over legacy `InToy`; runtime copies unbuilt, **do not merge yet**; no
  real ELF, proved analyzer, real x86 checker, handshake preamble or executable evaluation;
  E11' tabletop rows stay blocked; M1 is not green.

---

## 2026-12-27 batch 4 (L2SimBudget 41/1887, cert-checker 348 hardening)

New reports and artifact state for the 2026-12-27 thirteenth pass: library commit `ca72f75`
(on `518c805` docs-1885 on `f529373`) adds the new module `L2SimBudget.antt` (2 declarations) and
`pub mod L2SimBudget` in `Lib.antt`, reaching **41 modules / 1887 declarations** (reconciling
the `l2sim3` work-tree snapshot of 41/1878: misc2's +9 landed in between); cert-checker commit
`aa661f6` (on `ca72f75`) advances 335 -> **348 tests** (round 3 hardening, 13 new tests in
`tests/test_hardening_round3.py`); artifact refreshed to `M1-toy-partial-1887` (348 cert tests,
217 checksum entries before this docs pass, 218 after):

| File | Scope |
|---|---|
| [`l2sim3-2026-12-27.md`](l2sim3-2026-12-27.md) | L2Sim pass 3 proof-engineering report (work tree `D:\rq1-work\work-l2sim3`; only `check-stack.ps1` wrapper used; no trusted edits; no new axioms): green at **41 modules / 1,878 declarations** in that work tree (baseline 40/1876), peak **18431.3 MB** at the 18.0 GB cap; new module `L2SimBudget.antt` 2 declarations: `L2SimBudget.callFitsState_brMirCallsStep` (`{p : Program} {w : FunctionId → ℕ} {B : ℕ} → (st : StackThread) (world : World) (callee : Callee) (args : List Value) (result : Concrete) → (next : Caller) (callers : List Caller) (awake : is_asleep world zero ≡ false) → st.used + w callee.id ≤ B → CallFitsState w B (live st world) (brMirCallsStep p world callee args result next callers awake) × NotStackExhaustStep (...)`; proof `(le, tt)`) and `L2SimBudget.runB_step_match` (inside `mod _ ⦃R : Resources⦄ (T : Table ℕ) where`, section args `⦃R⦄ (T)`: `{p : Program} {w : FunctionId → ℕ} {code : CodeTable} {B : ℕ} {inv : Invocation} → (henter : (callee : Callee) (args : List Value) (result : Concrete) → enter p (call callee args result) ≡ code callee.id args) → (r : RunB p w B inv) → (t : ℕ) → (ms : MatchState T w code B (r.state t)) → MatchPossible T w code B (r.state t) ms → MatchPossible T w code B (r.state (suc t)) (stepB_match_enter T {p = p} henter (r.step t) ms)`; proof `StepBMatchPossible T {p = p} {w = w} henter (r.step t) ms hp`); `Lib.antt` adds `pub mod L2SimBudget` between `pub mod L2SimBridge` and `pub mod L2SimHalting` (40 `pub mod` exports + `Lib` = 41 modules); `L2SimBridge.antt` visibility-only `pub` on existing `brMirCallsStep` (`abbrev` → `abbrev pub`, 5 declarations unchanged); no other file edited; blocked/reverted routes at the cap: 15-clause `cdStepLeLive` (`memory allocation of 1408 bytes failed`, peak 18432.0 MB); 14-clause `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset (`memory allocation of 45056 bytes failed`, 18431.5 MB); concrete `flatCallBudget_callRun` (`memory allocation of 22528 bytes failed`, 18431.6 MB); `flatCallBudget_of_succ` with `Check` pub marks (`memory allocation of 22528 bytes failed`, 18431.5 MB); general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark remain open; snapshot-vs-merged reconciliation: this report says 41 modules / 1878 declarations (40/1876 + 2); the merged library total is 41 modules / **1887** declarations (40/1885 misc2 + 2 L2SimBudget), see `docs-1887-2026-12-27.md` |
| [`checker-hardening-round3-2026-12-27.md`](checker-hardening-round3-2026-12-27.md) | cert-checker 335 -> 348 tests (13 new tests in `tests/test_hardening_round3.py`; `certcheck/` untouched; `tests/test_certcheck.py` unchanged, sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; no soundness bug found): fixed-seed deterministic differential (`TestRandomizedDifferential`: structured 160 seed `0x51C0FFEE` + unstructured 100 seed `0xBADF00D5` + 20 single-bit mutants seed `0x4D07A7E5`: no uncaught exceptions, analyzer/cert/check determinism, `policy_report` agreement with `check`, accepted certs re-verify, independent conservative `required_bound` <= `frame_bound`, tampered `frame_bound = req - 1` rejected with `frame_bound`/`interval_domain`, explicit probe policy witness on probe-drop program); `TestOutOfFrameBounds` (8 targeted out-of-frame programs with exact `req` and `req - 1` reject, above-entry store `access_above_entry`, red-zone-with-call `red_zone_call`, 30 random large negative-disp samples with exact `frame_bound == |disp| + 8`); `TestRejectCodeAudit` (CODES 52 unique lowercase; AST audit: 52/52 frozen codes have literal raise sites, 0 dead/reserved/`RESERVED_CODES` empty; `decode`/`unsupported_operand` DecodeError-only and runtime-asserted to reach analyzer failure/checker verdicts; analyzer-only classes pinned: `elf`, `interval`, `probe`, `root`, `unsupported_dynamic`, `unsupported_indirect`); `TestCliRoundTripHardening` (both policies: two CLI emits byte-identical cert and manifest bytes, manifest strict-parsed with ids 0..10 and sha bindings, verify/verify-manifest pass; single-byte raw tamper of cert, manifest, ELF detected via verify/verify-manifest); limits: fixed-seed straight-line <= 10-body-instruction programs, two `mir_id`s (main + leaf `ret`), frozen decoder subset only; `required_bound` is a simple independent walker that returns `None` on branches/non-stack bases/indexed/NonConstRsp/rbp-Top-gap shapes; CODES audit static (not runtime reachability for all 52); synthetic 11-function fixture only; suite time ~6.75 s |
| [`docs-1887-2026-12-27.md`](docs-1887-2026-12-27.md) | Status-doc reconciliation to 41/1887 and cert-checker 348 (2026-12-27 thirteenth pass): verified state, L2SimBudget and round-3 checker summaries, snapshot-vs-merged library count reconciliation (l2sim3 41/1878 vs merged 41/1887), eval hashes (`d64c875b...`/`620117f5...`/`bb4c3c83...`), artifact 41/1887 checker 348 218 checksums, tests/hashes, limits, commit chain, files changed, verification |

2026-12-27 batch-4 status (1887 / 41 modules, cert-checker 348):

- **Library:** 1887 declarations in 41 modules (`L2SimBudget` 2 new; all other per-module counts
  unchanged from 40/1885: `Allow` 6, `Check` 111, `ConcreteT1` 87, `H1Link` 34,
  `H1StepMatch` 9, `H1StepSound` 2, `HasRes` 90, `InToyFix` 62, `KeepBE` 89, `L2Sim` 54,
  `L2SimBridge` 5, `L2SimHalting` 17, `L2SimInhabit` 47, `L2SimValidR` 1, `L2SimValidRLeaf` 1,
  `L3` 50, `L3Closure` 52, `LeafClose` 80, `LeafK` 25, `Lib` 0, `P03Concrete` 83, `PortR` 171,
  `PortR2` 124, `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14,
  `ResKReplay` 5, `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18, `Term` 75,
  `Theorem1` 16, `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92,
  `Witness` 57), 0 rejected, 0 holes, 229 dependency modules; `Lib.antt` adds `pub mod
  L2SimBudget` between `pub mod L2SimBridge` and `pub mod L2SimHalting` (40 `pub mod` exports +
  `Lib` = 41 modules; 45 lines / 829 bytes); visibility-only `pub` on `L2SimBridge.brMirCallsStep`
  (5 declarations unchanged); canonical check on `rattle-src` exit 0, peak process/job 18431.3 MB
  at the 18.0 GB cap. New: `callFitsState_brMirCallsStep` (canonical `brMirCallsStep` satisfies
  `CallFitsState w B (live st world)` × `NotStackExhaustStep` under `st.used + w callee.id ≤ B`)
  and `runB_step_match` (single-step `RunB` `MatchPossible` → `StepBMatchPossible` at `r.step t`,
  section args `⦃R⦄ (T)`). Blocked/reverted at the cap: `cdStepLeLive` (1408 B at 18432.0 MB),
  `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset (45056 B at 18431.5 MB),
  `flatCallBudget_callRun` (22528 B at 18431.6 MB), `flatCallBudget_of_succ` with `Check` pub
  marks (22528 B at 18431.5 MB); general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation,
  `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark open.
- **History:** ... -> cert-checker 335 round 2 (`7dedf3f`), eval refresh (`E7-SUITE` 335, results
  `d0cf4677...`, manifest `16b3cef0...`, manifest.yaml `53a99a24...`), artifact 40/1885 checker
  335 (`f529373`; 213 checksums after `docs-1885`) -> docs reconcile to 40/1885 + checker 335
  (`518c805`; `docs-1885`) -> `ca72f75` adds `L2SimBudget` 2 (41 modules / 1887 declarations;
  `L2SimBridge.brMirCallsStep` `pub`; `Lib` 40 exports + `Lib` = 41 modules; `l2sim3-2026-12-27.md`)
  -> `aa661f6` advances cert-checker 335 → 348 (round 3 hardening; 13 tests in
  `tests/test_hardening_round3.py`; `checker-hardening-round3-2026-12-27.md`), eval refresh
  (`E7-SUITE` 348, `tests_sha256=1ea045d8b83c`, results `d64c875b...`, manifest `620117f5...`,
  manifest.yaml `bb4c3c83...`), artifact 41/1887 checker 348 (217 checksums) -> docs reconcile to
  41/1887 + checker 348 (this pass; `docs-1887`; 218 checksums).
- **Cert-checker:** 348/348 tests (`prototype/cert-checker`); 335 existing + 13 new in
  `tests/test_hardening_round3.py` (`TestRandomizedDifferential` 4, `TestOutOfFrameBounds` 4,
  `TestRejectCodeAudit` 3, `TestCliRoundTripHardening` 2); `tests/test_certcheck.py` unchanged,
  sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; `certcheck/`
  untouched; fixed-seed deterministic differential (structured 160 + unstructured 100 + 20
  single-bit mutants), CODES audit 52/52 frozen codes with literal raise sites (0 dead/reserved;
  `decode`/`unsupported_operand` DecodeError-only; analyzer-only classes `elf`, `interval`,
  `probe`, `root`, `unsupported_dynamic`, `unsupported_indirect` pinned), CLI/manifest byte
  determinism across two emits for both policies and single-byte raw tamper detection for
  cert/manifest/ELF; no bugs found; remaining limits from the report (fixed-seed straight-line
  <= 10 body instructions, two mir_ids, frozen decoder subset, `required_bound` walker skips
  branches/indexed/NonConstRsp shapes, static CODES audit, synthetic 11-function fixture only).
- **Artifact/prototype status:** `artifact/` refreshed to 1887/41 (`M1-toy-partial-1887`, 1887
  declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14,
  `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 2, `L2SimBudget` 2,
  `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 348 cert tests,
  218 checksum entries after this report (217 before), `RESULT: PASS`, never invokes `antt`;
  static scan only; `verify.py` EXPECTED_MODULES includes `L2SimBudget` 2, EXPECTED_MODULE_COUNT
  41, EXPECTED_DECL_TOTAL 1887, EXPECTED_CERT_TESTS 348, docstring 41/1887 and 348/348;
  `reproduce.ps1` expected line 41 modules / 1887 declarations, peak 18431.3 MB, 348/348
  cert-checker; generator `modules_declared: 40` + `Lib` = 41). `prototype/eval/` remains a
  dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; refreshed hashes `d64c875b...` /
  `620117f5...`; `E7-SUITE` 348; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 348/348 tests (reference model only, synthesized + deterministic
  byte-built fixtures); `prototype/manifest/` sample only.
- **Still open:** arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption
  (`KZeroOK K` sufficient and `theorem1_leaf_K_closed` closes the leaf theorem under `KZeroOK K`
  and `K.total ≡ some A`; unrestricted arbitrary-`K` `HasResR` refuted at the leaf);
  arbitrary-program `L3ModelL3R`/`HypToyL3R`; old `codeP0`–`codeP3` concrete `InToyR`
  inhabitants; legacy `Replay`/`KeepBE`/`Theorem1*` on legacy `InToy`; general
  `FlatCallBudget`/`FlatCallBudgetIndirect` derivation (blocked at the 18 GiB cap),
  `CallFitsRun` at `RunB` level, `StackMachine.project_step` pub mark, and compiled flat/tree
  simulation; `NotStackExhaustStep`; executable/MIR correspondence; `valid_sound` -> `Keep_B`;
  H1 cell-level iff/countermodel and concrete-state `AllowSound` threading; general
  `MeetsClaim_φ`/`L3Model`; `RootFuel` complete P0–P3 but separate from `ResProof` and vacuous
  over legacy `InToy`; runtime copies unbuilt, **do not merge yet**; no real ELF, proved
  analyzer, real x86 checker, handshake preamble or executable evaluation; E11' tabletop rows
  stay blocked; M1 is not green.

---

## 2026-12-27 batch 5 (trim imports, cert-checker 384 constant-index folding)

New reports and artifact state for the 2026-12-27 fourteenth pass: library commit `2f972ab`
(on `a1679d9` docs-1887 on `aa661f6` on `ca72f75`) trims **890 wrapper-reported unused import
names across 29 `logic/stack/src/*.antt` files** (header `use` lines only; 0 declaration
changes; `Lib.antt` untouched; per-module counts unchanged; 41 modules / 1887 declarations),
with canonical wrapper check **0 warnings** and peak **18431.8 MB** at the 18.0 GB cap (no
memory headroom recovered: trim work-tree peak 18431.9 MB vs baseline 18431.5 MB, so the
cap-blocked L2Sim call-budget route stays blocked); cert-checker commit `01c2527` (on
`2f972ab`) advances 348 -> **384 tests** (round 4 constant-index folding, 36 new tests in
`tests/test_index_constfold.py`); eval refreshed (125 rows = 69/0/56, `E7-SUITE` 384);
artifact refreshed to `M1-toy-partial-1887` (384 cert tests, 221 checksum entries before this
docs pass, **222 after**):

| File | Scope |
|---|---|
| [`trim-imports-2026-12-27.md`](trim-imports-2026-12-27.md) | RQ1 trim-1 unused-import trimming and headroom measurement (work tree `D:\rq1-work\work-trim1`; only `check-stack.ps1` wrapper used; only header `use` lines changed): green at **41 modules / 1,887 declarations** admitted, 0 rejected, 0 holes, 229 dependency modules, exit 0, **0 warnings remaining**; **29 files trimmed, 890 unused names removed** (exact `antt report --no-cache -j 1 logic\stack\src` `unused_use` leaf spans only; per-file table: `ConcreteT1` 34, `H1StepMatch` 14, `HasRes` 56, `InToyFix` 17, `KeepBE` 91, `L2SimBridge` 5, `L2SimInhabit` 10, `L2SimValidR` 2, `L2SimValidRLeaf` 20, `L3` 10, `L3Closure` 58, `LeafClose` 68, `P03Concrete` 6, `PortR` 32, `PortR2` 89, `Replay` 17, `ResJudge` 13, `ResK` 32, `ResKModel` 13, `StackMachine` 15, `TableWitness` 59, `Term` 45, `Theorem1` 10, `Theorem1Closed` 26, `Theorem1L3` 27, `Toy` 4, `ToyProgram` 25, `Vacuity` 78, `Witness` 14; sum 890); 0 new declarations, 0 visibility marks, 0 new modules; no `axiom`/`postulate`/`opaque`/`sorry`/`admit`; **no meaningful headroom recovered** (baseline peak 18431.5 MB, final trimmed peak 18431.9 MB, intermediate 18431.8 MB; cap 18432 MB), so no L2Sim declaration route was attempted and nothing reverted; blocked routes kept: `flatCallBudget_callRun` (22528 B at 18431.6 MB), `flatCallBudget_of_succ` with `Check` pub marks (22528 B at 18431.5 MB), 15-clause `cdStepLeLive` (1408 B at 18432.0 MB), 14-clause `cdStepLe`/`cdMoveLe` and 8-declaration helper subset (45056 B at 18431.5 MB), general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `RunB`-level `CallFitsRun`, `StackMachine.project_step` pub mark; canonical wrapper check on `rattle-src` exit 0, 41 modules / 1887 declarations, **0 warnings**, peak 18431.8 MB |
| [`checker-index-constfold-2026-12-27.md`](checker-index-constfold-2026-12-27.md) | cert-checker 348 -> 384 tests (36 new tests in `tests/test_index_constfold.py`; all 348 existing tests green; no frozen expectation changed; `tests/test_certcheck.py` unchanged sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; `certcheck/errors.py` unchanged): round 4 constant-index folding — `certcheck/decode.py` adds `Instr.const_imm` for full-width `B8+rd`/`C7 /0` reg-immediate moves (REX.W `C7` imm32 sign-extended, `B8` imm64; 32-bit zero-extended, 16/8-bit and rsp/rbp destinations excluded); `certcheck/checker.py` adds `_s64` and intra-block `consts` state in `_resolve_lea_accesses` (cleared at incoming branch targets, calls/jumps/rets/leave; any write incl. partial-width kills the canonical GPR), folds constant `c * scale` into exact stack displacement with `sib_base_reg` provenance (via `_check_access(depth_shift=...)` and folded Push/Pop bounds; pop uses post-pop rsp `disp - 8`, depth `-8`, gap `-8`); `certcheck/analyzer.py` adds folded Push/Pop phase-3 validation with pop post-pop rsp semantics; non-constant index still rejects `indexed_stack_access`; 36 tests across `TestConstDecode` 4, `TestResolverConstFold` 5, `TestConstFoldBounds` 9, `TestConstKilledRejected` 7, `TestFoldedForms` 7, `TestFoldEndToEnd` 4; limits: only full-width immediate movs tracked per straight-line segment (no copy/arith/xor-zero propagation), constants cleared at all incoming targets and all calls, no-base SIB `[index*scale+disp]` not folded, folded spilled-slot restores not recognized by restore matcher (`unsupported_dynamic`), far offsets >= 2^63 behave like directly encoded far offsets |
| [`docs-384-2026-12-27.md`](docs-384-2026-12-27.md) | Status-doc reconciliation to 41/1887 (zero warnings, peak 18431.8 MB) and cert-checker 384 (2026-12-27 fourteenth pass): verified state, trim and round-4 checker summaries, eval hashes (`27f1b943...`/`bcba6f55...`/`8ef1c034...`), artifact 41/1887 checker 384 222 checksums, tests/hashes, limits, commit chain, files changed, verification |

2026-12-27 batch-5 status (1887 / 41 modules, zero warnings, cert-checker 384):

- **Library:** 1887 declarations in 41 modules (unchanged counts; `Allow` 6, `Check` 111,
  `ConcreteT1` 87, `H1Link` 34, `H1StepMatch` 9, `H1StepSound` 2, `HasRes` 90, `InToyFix` 62,
  `KeepBE` 89, `L2Sim` 54, `L2SimBridge` 5, `L2SimBudget` 2, `L2SimHalting` 17,
  `L2SimInhabit` 47, `L2SimValidR` 1, `L2SimValidRLeaf` 1, `L3` 50, `L3Closure` 52,
  `LeafClose` 80, `LeafK` 25, `Lib` 0, `P03Concrete` 83, `PortR` 171, `PortR2` 124,
  `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5,
  `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18, `Term` 75, `Theorem1` 16,
  `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92, `Witness` 57),
  0 rejected, 0 holes, 229 dependency modules; `2f972ab` trims 890 unused import names across 29
  files (header `use` lines only, 0 declaration changes, `Lib.antt` untouched); canonical
  wrapper check on `rattle-src` exit 0, **0 warnings**, peak process/job **18431.8 MB** at the
  18.0 GB cap. Blocked/reverted routes stay blocked (no memory headroom recovered):
  `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe`,
  8-declaration helper subset; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation,
  `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark open.
- **History:** ... -> docs reconcile to 41/1887 + checker 348 (`a1679d9` docs-1887; 218
  checksums) -> `2f972ab` trims 890 unused import names across 29 files (41/1887 unchanged,
  0 warnings, peak 18431.8 MB; `trim-imports-2026-12-27.md`) -> `01c2527` advances
  cert-checker 348 -> 384 (round 4 constant-index folding; 36 tests in
  `tests/test_index_constfold.py`; `checker-index-constfold-2026-12-27.md`), eval refresh
  (`E7-SUITE` 384, `n == 384`, `tests_sha256=1ea045d8b83c`, results `27f1b943...`, manifest
  `bcba6f55...`, manifest.yaml `8ef1c034...`), artifact 41/1887 checker 384 (221 checksums) ->
  docs reconcile to trim + checker 384 (this pass; `docs-384`; 222 checksums).
- **Cert-checker:** 384/384 tests (`prototype/cert-checker`); 348 existing + 36 new in
  `tests/test_index_constfold.py` (`TestConstDecode` 4, `TestResolverConstFold` 5,
  `TestConstFoldBounds` 9, `TestConstKilledRejected` 7, `TestFoldedForms` 7,
  `TestFoldEndToEnd` 4); `certcheck/decode.py`, `certcheck/checker.py`, `certcheck/analyzer.py`
  modified; `certcheck/errors.py` unchanged; `tests/test_certcheck.py` unchanged, sha256
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; constant-index folding
  (`Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts`,
  `_s64`, folded Push/Pop bounds, pop post-pop rsp, analyzer phase-3 validation), non-constant
  index still rejects `indexed_stack_access`; remaining limits from the report (only
  full-width immediate movs per straight-line segment, no copy/arith/xor-zero propagation,
  no-base SIB not folded, folded spilled-slot restores `unsupported_dynamic`, far offsets
  >= 2^63 behave like directly encoded far offsets).
- **Artifact/prototype status:** `artifact/` refreshed to 1887/41 (`M1-toy-partial-1887`, 1887
  declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14,
  `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 2, `L2SimBudget` 2,
  `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 384 cert tests,
  **222 checksum entries** after this report (221 before), `RESULT: PASS`, never invokes
  `antt`; static scan only; `verify.py` EXPECTED_MODULES includes `L2SimBudget` 2,
  EXPECTED_MODULE_COUNT 41, EXPECTED_DECL_TOTAL 1887, EXPECTED_CERT_TESTS 384, docstring
  41/1887 and 384/384; `reproduce.ps1` expected line 41 modules / 1887 declarations, zero
  warnings, peak 18431.8 MB, 384/384 cert-checker; generator `modules_declared: 40` + `Lib` = 41).
  `prototype/eval/` remains a dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; refreshed
  hashes `27f1b943...` / `bcba6f55...` / `8ef1c034...`; `E7-SUITE` expects `Ran 384 tests, OK
  (exit 0)` and `n == 384`; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 384/384 tests (reference model only, synthesized + deterministic
  byte-built fixtures); `prototype/manifest/` sample only.
- **Still open:** arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption
  (`KZeroOK K` sufficient and `theorem1_leaf_K_closed` closes the leaf theorem under `KZeroOK K`
  and `K.total ≡ some A`; unrestricted arbitrary-`K` `HasResR` refuted at the leaf);
  arbitrary-program `L3ModelL3R`/`HypToyL3R`; old `codeP0`–`codeP3` concrete `InToyR`
  inhabitants; legacy `Replay`/`KeepBE`/`Theorem1*` on legacy `InToy`; general
  `FlatCallBudget`/`FlatCallBudgetIndirect` derivation (blocked at the 18 GiB cap; trim
  recovered no headroom), `CallFitsRun` at `RunB` level, `StackMachine.project_step` pub mark,
  and compiled flat/tree simulation; `NotStackExhaustStep`; executable/MIR correspondence;
  `valid_sound` -> `Keep_B`; H1 cell-level iff/countermodel and concrete-state `AllowSound`
  threading; general `MeetsClaim_φ`/`L3Model`; `RootFuel` complete P0–P3 but separate from
  `ResProof` and vacuous over legacy `InToy`; runtime copies unbuilt, **do not merge yet**; no
  real ELF, proved analyzer, real x86 checker, handshake preamble or executable evaluation;
  E11' tabletop rows stay blocked; M1 is not green.

---

## 2026-12-27 batch 6 (cert-checker 392, round 5 fixture + 32-bit consts)

New reports and artifact state for the 2026-12-27 fifteenth pass: library unchanged at
`2f972ab` (41 modules / 1887 declarations, 0 warnings, peak 18431.8 MB; no memory headroom
recovered, L2Sim call-budget route stays blocked); cert-checker commit `4b4db4f` (on
`01c2527` on `2f972ab` on `a1679d9` docs-1887) advances 384 -> **392 tests** (+8 new: 7 in
`tests/test_index_constfold.py`, 1 in `tests/test_tooling.py`; `tests/test_hardening_round3.py`
manifest ids `range(11)` -> `range(12)`; `tests/test_certcheck.py` unchanged); deterministic
ELF fixture expanded to 12 certified functions mir 0..11 (new mir 11 `const_index_fold`
@0x1640, phi 80) + probes mir 12..18 (new probe 18 `killed_const_index_probe` @0x1740);
eval refreshed (125 rows = 69/0/56, `E7-SUITE` 392); artifact refreshed to
`M1-toy-partial-1887` (392 cert tests, 223 checksum entries before this docs pass,
**224 after**):

| File | Scope |
|---|---|
| [`checker-const-index-2026-12-27.md`](checker-const-index-2026-12-27.md) | cert-checker 384 -> 392 tests (8 new: 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py` `test_fixture_const_index_fold_function`; all 384 existing green; one manifest id assertion in `tests/test_hardening_round3.py` updated `range(11)` -> `range(12)`; `tests/test_certcheck.py` unchanged sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): round 5 — `certcheck/decode.py` already tracked 32-bit `B8+rd`/`C7 /0` zero-extended and REX.W `C7 /0` sign-extended `Instr.const_imm`; new tests pin 32-bit `mov edx,2` folds, high-bit zero-extension (folded store rejects `access_above_entry`), REX.W `C7` `-1` sign-extension (disp -24, access depth 56, frame bound 64, `frame_bound` 63 rejects), partial/copy writes still kill and reject `indexed_stack_access`; no-base SIB `[index*scale+disp]` with constant/no-provenance index stays ordinary non-stack (escape-store/read tracking preserved), provenance index still rejects `indexed_stack_access`, `certcheck/checker.py` docstring only; fixture: 12 certified functions mir 0..11 (new 11 `const_index_fold` @0x1640, frame_bound 80, folded disp -0x10, access depth 72, read bound 80), extras renumbered mir 12..17, new probe mir 18 `killed_const_index_probe` @0x1740 rejecting `indexed_stack_access` at 0x1750, TEXT_SPAN stays 0x800, elf sha256 `48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`, plan sha256 `bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`; limits: constants only from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets |
| [`docs-392-2026-12-27.md`](docs-392-2026-12-27.md) | Status-doc reconciliation to 41/1887 (zero warnings, peak 18431.8 MB) and cert-checker 392 (2026-12-27 fifteenth pass): verified state, round-5 checker/fixture summary, eval hashes (`df41e828...`/`17361a33...`/`3736da83...`), artifact 41/1887 checker 392 224 checksums, tests/hashes, limits, commit chain, files changed, verification |

2026-12-27 batch-6 status (1887 / 41 modules, zero warnings, cert-checker 392):

- **Library:** 1887 declarations in 41 modules (unchanged counts; `Allow` 6, `Check` 111,
  `ConcreteT1` 87, `H1Link` 34, `H1StepMatch` 9, `H1StepSound` 2, `HasRes` 90, `InToyFix` 62,
  `KeepBE` 89, `L2Sim` 54, `L2SimBridge` 5, `L2SimBudget` 2, `L2SimHalting` 17,
  `L2SimInhabit` 47, `L2SimValidR` 1, `L2SimValidRLeaf` 1, `L3` 50, `L3Closure` 52,
  `LeafClose` 80, `LeafK` 25, `Lib` 0, `P03Concrete` 83, `PortR` 171, `PortR2` 124,
  `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5,
  `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18, `Term` 75, `Theorem1` 16,
  `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92, `Witness` 57),
  0 rejected, 0 holes, 229 dependency modules; `2f972ab` trims 890 unused import names across 29
  files (header `use` lines only, 0 declaration changes, `Lib.antt` untouched); canonical
  wrapper check on `rattle-src` exit 0, **0 warnings**, peak process/job **18431.8 MB** at the
  18.0 GB cap. Blocked/reverted routes stay blocked (no memory headroom recovered):
  `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe`,
  8-declaration helper subset; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation,
  `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark open.
- **History:** ... -> `2f972ab` trims 890 unused import names across 29 files (41/1887
  unchanged, 0 warnings, peak 18431.8 MB; `trim-imports-2026-12-27.md`) -> `01c2527`
  advances cert-checker 348 -> 384 (round 4 constant-index folding; 36 tests in
  `tests/test_index_constfold.py`; `checker-index-constfold-2026-12-27.md`) -> docs reconcile
  to trim + checker 384 (`7a89308` docs-384; 222 checksums) -> `4b4db4f` advances
  cert-checker 384 -> 392 (round 5 32-bit/sign-extended const tests + no-base SIB doc +
  12-function fixture + probe 18; 8 tests; `checker-const-index-2026-12-27.md`), eval refresh
  (`E7-SUITE` 392, `n == 392`, `tests_sha256=1ea045d8b83c`, results `df41e828...`, manifest
  `17361a33...`, manifest.yaml `3736da83...`), artifact 41/1887 checker 392 (223 checksums) ->
  docs reconcile to checker 392 (this pass; `docs-392`; 224 checksums).
- **Cert-checker:** 392/392 tests (`prototype/cert-checker`); 384 existing + 8 new (7 in
  `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in
  `tests/test_tooling.py` `test_fixture_const_index_fold_function`);
  `certcheck/checker.py` docstring-only; `certcheck/decode.py`, `certcheck/analyzer.py`
  unchanged; `certcheck/errors.py` unchanged; `tests/test_certcheck.py` unchanged sha256
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; 32-bit `B8`/`C7`
  zero-extended and REX.W `C7` sign-extended const-index folds pinned, partial-width writes
  still kill, no-base SIB constant/no-provenance index stays ordinary non-stack with
  escape tracking preserved (provenance index still `indexed_stack_access`); fixture
  12 certified functions mir 0..11 (new 11 `const_index_fold` @0x1640 phi 80) + probes
  mir 12..18 (new 18 `killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750),
  elf sha256 `48819adf...` (16384 B), plan sha256 `bc978e60...` (1681 B), TEXT_SPAN stays
  0x800; limits from the report (constants only from full-width immediate movs in
  straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never
  folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, far offsets
  >= 2^63 behave like directly encoded far offsets).
- **Artifact/prototype status:** `artifact/` refreshed to 1887/41 (`M1-toy-partial-1887`, 1887
  declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14,
  `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 2, `L2SimBudget` 2,
  `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 392 cert tests,
  **224 checksum entries** after this report (223 before), `RESULT: PASS`, never invokes
  `antt`; static scan only; `verify.py` EXPECTED_MODULES includes `L2SimBudget` 2,
  EXPECTED_MODULE_COUNT 41, EXPECTED_DECL_TOTAL 1887, EXPECTED_CERT_TESTS 392, docstring
  41/1887 and 392/392; `reproduce.ps1` expected line 41 modules / 1887 declarations, zero
  warnings, peak 18431.8 MB, 392/392 cert-checker; generator `modules_declared: 40` + `Lib` = 41).
  `prototype/eval/` remains a dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; refreshed
  hashes `df41e828...` / `17361a33...` / `3736da83...`; `E7-SUITE` expects `Ran 392 tests, OK
  (exit 0)` and `n == 392`; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 392/392 tests (reference model only, synthesized + deterministic
  byte-built fixtures); `prototype/manifest/` sample only.
- **Still open:** arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption
  (`KZeroOK K` sufficient and `theorem1_leaf_K_closed` closes the leaf theorem under `KZeroOK K`
  and `K.total ≡ some A`; unrestricted arbitrary-`K` `HasResR` refuted at the leaf);
  arbitrary-program `L3ModelL3R`/`HypToyL3R`; old `codeP0`–`codeP3` concrete `InToyR`
  inhabitants; legacy `Replay`/`KeepBE`/`Theorem1*` on legacy `InToy`; general
  `FlatCallBudget`/`FlatCallBudgetIndirect` derivation (blocked at the 18 GiB cap; trim
  recovered no headroom), `CallFitsRun` at `RunB` level, `StackMachine.project_step` pub mark,
  and compiled flat/tree simulation; `NotStackExhaustStep`; executable/MIR correspondence;
  `valid_sound` -> `Keep_B`; H1 cell-level iff/countermodel and concrete-state `AllowSound`
  threading; general `MeetsClaim_φ`/`L3Model`; `RootFuel` complete P0–P3 but separate from
  `ResProof` and vacuous over legacy `InToy`; runtime copies unbuilt, **do not merge yet**; no
  real ELF, proved analyzer, real x86 checker, handshake preamble or executable evaluation;
  E11' tabletop rows stay blocked; M1 is not green.

---

## 2026-12-27 batch 7 (cert-checker 424, round 6 constant propagation)

New reports and artifact state for the 2026-12-27 sixteenth pass: library unchanged at
`2f972ab` (41 modules / 1887 declarations, 0 warnings, peak 18431.8 MB; no memory headroom
recovered, L2Sim call-budget route stays blocked); cert-checker commit `64e5b2a` (on `4b4db4f`
on `01c2527` on `2f972ab` on `a1679d9` docs-1887) advances 392 -> **424 tests** (+32 new tests
in `tests/test_index_constprop.py`; 3 stale no-propagation expectations updated in
`tests/test_index_constfold.py`; `tests/test_certcheck.py` unchanged sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`); decode additive
`const_op` metadata, `_const_result` shared helper, no fixture changes (12 certified functions
mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); eval refreshed
(125 rows = 69/0/56, `E7-SUITE` 424, results `50f1b276...` / manifest `8e819e1d...` /
manifest.yaml `6e66b924...`); artifact refreshed to `M1-toy-partial-1887` (424 cert tests,
226 checksum entries before this docs pass, **227 after**):

| File | Scope |
|---|---|
| [`checker-const-prop-2026-12-27.md`](checker-const-prop-2026-12-27.md) | cert-checker 392 -> 424 tests (32 new in `tests/test_index_constprop.py`: decode metadata 3, copy propagation 5, zero idiom 3, arithmetic propagation 7, shift propagation 4, kills/partial writes 4, loop/control flow 3, propagation end-to-end 3; 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers `4883e201`/`4883ca01`/`48f7da`, 43 cases unchanged; `tests/test_certcheck.py` unchanged sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): round 6 sound intra-block constant propagation — `certcheck/decode.py` additive defaulted `Instr` fields `const_op`/`const_src`/`const_width`/`const_arg` on pure register `Neutral` forms (non-rsp/rbp dest, 32/64-bit, no extra reads/writes): reg-reg mov `89`/`8B` w=4/8 `"mov"` copy (64-bit `src_reg` provenance unchanged, 32-bit copies `const_width=4`); `xor`/`sub` same-reg zero idiom `28`/`29`/`30`/`31` mod=3 dest==src `"zero"`; add/sub imm `81`/`83` reg,imm and accumulator `05`/`2D` w=4/8 `"add"`/`"sub"` with signed imm8/imm32 (64-bit keeps `arith_op`/`arith_imm`, 32-bit gets `const_op` only); `FF /0 /1` inc/dec reg; `C1 /4 /5` shl/shr imm8 and `D1 /4 /5` by-1 w=4/8 only (byte/word/by-CL/sal/sar/rotate kill only); existing `const_imm` handling unchanged; `certcheck/checker.py` single shared `_const_result(ins, consts)` helper computed before the `_written_gprs(ins)` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit result: mov copy mask; zero 0; add/sub/inc/dec accepted only if 0 <= result <= mask; shl only if count < 8*width and no shifted-out bits; shr exact; counts >= width unknown; overflow/underflow/wrap drop to unknown), then `const_imm` or `new_const` sets dest, branch-target/call/jump/ret/leave clears and partial/unknown write kills unchanged; `certcheck/analyzer.py` docstring-only (shared resolver); no ELF fixture changes (12 certified functions mir 0..11 + probes mir 12..18, TEXT_SPAN 0x800, elf sha256 `48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`, plan sha256 `bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`); limits: straight-line only (cleared at incoming branch targets, calls/jumps/rets, leave), no memory/lea/multi-register (except same-reg zero idiom) propagation, wrap-exact add/sub and hardware shift-count masking conservatively unknown, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets |
| [`docs-424-2026-12-27.md`](docs-424-2026-12-27.md) | Status-doc reconciliation to 41/1887 (zero warnings, peak 18431.8 MB) and cert-checker 424 (2026-12-27 sixteenth pass): verified state, what landed in `64e5b2a`, round-6 checker summary, eval hashes (`50f1b276...`/`8e819e1d...`/`6e66b924...`), artifact 41/1887 checker 424 227 checksums, tests/hashes, limits, commit chain, files changed, verification |

2026-12-27 batch-7 status (1887 / 41 modules, zero warnings, cert-checker 424):

- **Library:** 1887 declarations in 41 modules (unchanged counts; `Allow` 6, `Check` 111,
  `ConcreteT1` 87, `H1Link` 34, `H1StepMatch` 9, `H1StepSound` 2, `HasRes` 90, `InToyFix` 62,
  `KeepBE` 89, `L2Sim` 54, `L2SimBridge` 5, `L2SimBudget` 2, `L2SimHalting` 17,
  `L2SimInhabit` 47, `L2SimValidR` 1, `L2SimValidRLeaf` 1, `L3` 50, `L3Closure` 52,
  `LeafClose` 80, `LeafK` 25, `Lib` 0, `P03Concrete` 83, `PortR` 171, `PortR2` 124,
  `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5,
  `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18, `Term` 75, `Theorem1` 16,
  `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92, `Witness` 57),
  0 rejected, 0 holes, 229 dependency modules; `2f972ab` trims 890 unused import names across 29
  files (header `use` lines only, 0 declaration changes, `Lib.antt` untouched); canonical
  wrapper check on `rattle-src` exit 0, **0 warnings**, peak process/job **18431.8 MB** at the
  18.0 GB cap. Blocked/reverted routes stay blocked (no memory headroom recovered):
  `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe`,
  8-declaration helper subset; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation,
  `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark open.
- **History:** ... -> `4b4db4f` advances cert-checker 384 -> 392 (round 5 32-bit/sign-extended
  const tests + no-base SIB doc + 12-function fixture + probe 18; 8 tests;
  `checker-const-index-2026-12-27.md`), eval refresh (`E7-SUITE` 392, `n == 392`,
  `tests_sha256=1ea045d8b83c`, results `df41e828...`, manifest `17361a33...`, manifest.yaml
  `3736da83...`), artifact 41/1887 checker 392 (223 checksums) -> docs reconcile to checker 392
  (`docs-392`; 224 checksums) -> `64e5b2a` advances cert-checker 392 -> 424 (round 6 constant
  propagation: `checker-const-prop`; 32 tests in `tests/test_index_constprop.py`), eval refresh
  (`E7-SUITE` 424, `n == 424`, `tests_sha256=1ea045d8b83c`, results `50f1b276...`, manifest
  `8e819e1d...`, manifest.yaml `6e66b924...`), artifact 41/1887 checker 424 (226 checksums) ->
  docs reconcile to checker 424 (this pass; `docs-424`; 227 checksums).
- **Cert-checker:** 424/424 tests (`prototype/cert-checker`); 392 existing + 32 new in
  `tests/test_index_constprop.py` (decode const_op metadata 3, copy propagation 5, zero idiom
  3, arithmetic propagation 7, shift propagation 4, kills/partial writes 4, loop/control flow
  3, propagation end-to-end 3); 3 stale no-propagation expectations in
  `tests/test_index_constfold.py` updated to non-propagated killers `4883e201`/`4883ca01`/
  `48f7da` (43 cases unchanged); `certcheck/decode.py` additive `const_op`/`const_src`/
  `const_width`/`const_arg` fields; `certcheck/checker.py` `_const_result` shared helper before
  the `_written_gprs` kill loop in `_resolve_lea_accesses`; `certcheck/analyzer.py`
  docstring-only; `certcheck/errors.py` unchanged; `tests/test_certcheck.py` unchanged sha256
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; no ELF fixture changes
  (12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...` (16384 B),
  plan sha256 `bc978e60...` (1681 B), TEXT_SPAN stays 0x800); limits (straight-line only, no
  memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and
  hardware shift-count masking conservatively unknown, no-base SIB never folded stack-relative,
  folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 behave like directly
  encoded far offsets).
- **Artifact/prototype status:** `artifact/` refreshed to 1887/41 (`M1-toy-partial-1887`, 1887
  declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14,
  `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 2, `L2SimBudget` 2,
  `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 424 cert tests,
  **227 checksum entries** after this report (226 before), `RESULT: PASS`, never invokes
  `antt`; static scan only; `verify.py` EXPECTED_MODULES includes `L2SimBudget` 2,
  EXPECTED_MODULE_COUNT 41, EXPECTED_DECL_TOTAL 1887, EXPECTED_CERT_TESTS 424, docstring
  41/1887 and 424/424; `reproduce.ps1` expected line 41 modules / 1887 declarations, zero
  warnings, peak 18431.8 MB, 424/424 cert-checker; generator `modules_declared: 40` + `Lib` = 41).
  `prototype/eval/` remains a dry-run harness (125 rows: 69 pass, 0 fail, 56 blocked; refreshed
  hashes `50f1b276...` / `8e819e1d...` / `6e66b924...`; `E7-SUITE` expects `Ran 424 tests, OK
  (exit 0)` and `n == 424`; not paper results); `prototype/budget/` 27/27 tests;
  `prototype/cert-checker/` 424/424 tests (reference model only, synthesized + deterministic
  byte-built fixtures); `prototype/manifest/` sample only.

## 2026-12-29 batch 9 (1906 declarations, cert-checker 634, artifact 253 checksums)

Status at HEAD `4226ca9` (workdir copy `D:\rq1-work\work-docs10`):

- **Library:** **41 modules / 1906 declarations admitted**, 0 rejected, 0 holes, 229 dependency
  modules elaborated, **0 warnings**, canonical wrapper check on `rattle-src` exit 0, peak
  process/job **18431.5 MB** at the 18.0 GB cap; `Lib.antt` still 40 `pub mod` exports + `Lib`
  = 41 modules. Per-module: `Allow` 6, `Check` 111, `ConcreteT1` 87, `H1Link` 36,
  `H1StepMatch` 9, `H1StepSound` 2, `HasRes` 90, `InToyFix` 62, `KeepBE` 89, `L2Sim` 54,
  `L2SimBridge` 6, `L2SimBudget` 2, `L2SimHalting` 17, `L2SimInhabit` 47, `L2SimValidR` 1,
  `L2SimValidRLeaf` 1, `L3` 50, `L3Closure` 54, `LeafClose` 80, `LeafK` 26, `Lib` 0,
  `P03Concrete` 96, `PortR` 171, `PortR2` 124, `Replay` 85, `ResJudge` 4, `ResK` 43,
  `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5, `ResourcesInst` 25, `StackMachine` 72,
  `TableWitness` 18, `Term` 75, `Theorem1` 16, `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124,
  `ToyProgram` 35, `Vacuity` 92, `Witness` 57 (sum 1906).
- **Library reports added 2026-12-29:** `leafk2-2026-12-29.md` (`L3Closure` +2 → 54
  `l3cMeetsClaim_gen_K`/`l3cMeetsClaim_always`, `LeafK` +1 → 26 `theorem1_leaf_K_erun_ok`),
  `h1link2-2026-12-29.md` (`H1Link` +1 → 35 `AllowSoundSt_of_credit`, cheaper direct tuple
  proof `(n, credit, hp)`), `proof6-2026-12-29.md` (`H1Link` 35 → 36 `AllowSoundSt_calls_used`,
  transfer across call credit using `AllowSoundSt_calls` + `AllowSoundSt_used`; visibility-only
  pub on `P03Concrete.p0_not_intoy_nil`, 0 new declarations), `aux-p2-2026-12-29.md` (`Term`
  visibility-only `pub` marks `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`), 
  `p03-realizability-2026-12-29.md` (`P03Concrete` +13 → 96 formal blocker package for old
  `codeP1`–`codeP3`: `toyA_call_const`, `codeP1_zero_shape`, `codeP2_zero_shape`,
  `codeP2_base_shape`, `codeP2_rec_shape`, `codeP3_zero_shape`, `codeP1_enter_required`,
  `codeP2_enter_required`, `codeP3_enter_required`, private `res_root_not_fault`/
  `res_at_call_next`, public `res_no_fault`/`res_no_handled_call`, pub `pc_no_toyA_at_call`;
  old `codeP1`–`codeP3` structurally impossible with concrete MIR `Program`; P0 still blocked
  by `p0_not_intoy_nil`; `puInToy` remains), `l2sim4-2026-12-29.md` (`L2SimBridge` +1 → 6
  `flatCallBudget_of_succ` using public `Check.valid_used`; visibility-only `pub` marks
  `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/
  `Check.toy_pc`/`toy_used`/`valid_used`; failed/reverted `L2SimBudget.project_calls_callFits`
  — `memory allocation of 4718592 bytes failed`, peak 18429.4 MB; still open: general
  `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `RunB`-level `CallFitsRun`,
  `cdStepLeLive`/`cdStepLe`/`cdMoveLe`/`flatCallBudget_callRun` cap-blocked).
- **Cert-checker:** `checker-round7-2026-12-29.md` integrates constprop round 7 (`lea`
  `const_index`/`const_scale`, `movzx`/`movsx`, REX.W `movsxd`, `sal`/`sar`; +32 tests),
  real-ELF shapes (`.data.rel.ro`/`.data.rel.ro.local` pointer slots, dynamic-tag policy,
  `.symtab`/`.dynsym` STT_FUNC discovery + `symbols` job form, PT_LOAD alignment,
  `ElfImage.pointer_slot`; +38 tests), hardening (folded const-index spilled-slot restore
  matching, component-wise rbp widening snapping, manifest canonical key-order + cross-checks +
  verdict consistency, reject-code AST audit; +30 tests) and `checker-e7-prep-2026-12-29.md`
  (`scripts/e7_real_elf_prepare.sh`, backend fixture `backend_forms_pie.elf` sha256
  `78adf329...` + plan `997f1ff1...`, +9 tests; host probe no WSL distro/gcc/clang/nm, bash is
  WSL stub, real-ELF script static-tested only). Red-team reviews
  `redteam-constprop-2026-12-29.md` (+19 `tests/test_redteam_constprop.py`) and
  `redteam-elf-2026-12-29.md` (+29 `tests/test_redteam_elf_shapes.py`) fix 32-bit stack-base
  `lea eax/esp/ebp,[rsp/rbp+...]` modeled as 64-bit stack address/provenance (now
  Neutral/NonConstRsp/OtherRbpWrite), high-byte `ah`/`ch`/`dh`/`bh` canonicalization for 8A
  loads, 88/8A stores and byte ALU memory-source, and ELF `PT_GNU_RELRO` page-granular
  multi-RELRO coverage (glibc `ALIGN_DOWN` end, last-RELRO semantics) with page-overlapping
  `PT_LOAD` rejection. `checker-round8-2026-12-29.md` integrates round 8: constprop bitwise
  and/or/xor (81/83 /1 /4 /6, accumulators 0D/25/35, reg-reg 09/21/23/31/33), not/neg F7 /2 /3
  exact width, imul3 69/6B and imul2 0F AF signed with overflow/min-int drops; decoder
  cmovcc/setcc write-kill, bsf/bsr 0F BC/BD, bt* 0F BA /4-/7, prefetch read-class width-1,
  accumulator-immediate ALU forms, F3 0F 7E / 66 0F D6 movq, imul-imm rbp StackOp; deterministic
  fuzz suite; +22 `tests/test_constprop_round8.py`, +21 `tests/test_round8_decoder.py`, +10
  `tests/test_fuzz_round8.py`. Combined fixture `tests/fixtures_elf/rattle_shapes_pie.elf`
  sha256 `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8` (16384 B, text span
  0xA00, 15 certified functions mir 0..14 incl. 13 `bitwise_const_chain` @0x16C0 phi 72 and 14
  `backend_ops_round8` @0x1780 phi 72 + 9 probes mir 15..23 incl. 23 `imul_overflow_probe`
  @0x1800→0x1811), plan `rattle_shapes_pie.plan.json` sha256
  `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d` (1681 B). Total
  **634/634 tests, OK, no skips**; `tests/test_certcheck.py` unchanged sha256
  `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`.
- **Eval/artifact/docs:** eval 125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expects
  `Ran 634 tests, OK (exit 0)`, `n == 634`, `tests_sha256=1ea045d8b83c`; results sha256
  `1371b10c...`, manifest sha256 `d7790db3...`, manifest.yaml sha256 `58bc93c0...`; artifact
  `M1-toy-partial-1906` (41/1906, 634 cert tests, 252 checksum entries before
  `docs-1906-2026-12-29.md`, **253 after**, `RESULT: PASS`); `docs-1906-2026-12-29.md` is the
  reconciliation report (live docs updated to 1906/41, 634, 253 entries, HEAD `4226ca9`; stale
  `64e5b2a`/`4b4db4f` refs fixed; `prototype/eval/eval/README.md` `97 tests` → 634; known
  generator drift `make_manifest.py` hardcoded 195 → out manifest test_count 79 and
  `gen_manifest.py` stale `M1-toy-L3` label/heuristic 1863 vs 1906 documented; historical
  `real-elf-2026-12-26.md` stays snapshot, current decoder accepts `lea rax,[rsp+0x20]` as
  `LeaStackAddr` and only `ud2`/`syscall` rejected in that probe).
- **Still open:** arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption
  (`KZeroOK K` sufficient and `theorem1_leaf_K_closed` closes the leaf theorem under `KZeroOK K`
  and `K.total ≡ some A`; unrestricted arbitrary-`K` `HasResR` refuted at the leaf);
  arbitrary-program `L3ModelL3R`/`HypToyL3R`; old `codeP0`–`codeP3` concrete `InToyR`
  inhabitants (formally blocked for P1–P3; P0 by `p0_not_intoy_nil`; threshold realizations
  unachieved); legacy `Replay`/`KeepBE`/`Theorem1*` on legacy `InToy`; general
  `FlatCallBudget`/`FlatCallBudgetIndirect` derivation (blocked at the 18 GiB cap),
  `CallFitsRun` at `RunB` level, `StackMachine.project_step` pub mark now done, and compiled
  flat/tree simulation; `NotStackExhaustStep`; executable/MIR correspondence;
  `valid_sound` -> `Keep_B`; H1 cell-level iff/countermodel and concrete-state `AllowSound`
  threading; general `MeetsClaim_φ`/`L3Model`; `RootFuel` complete P0–P3 but separate from
  `ResProof` and vacuous over legacy `InToy`; runtime copies unbuilt, **do not merge yet**; no
  real ELF, proved analyzer, real x86 checker, handshake preamble or executable evaluation;
  E11' tabletop rows stay blocked; M1 is not green.


## 2026-12-29 batch 9 final (round 9; 1906 declarations, cert-checker 708, artifact 263 checksums)

Status at HEAD `393189d` (workdir copy `D:\rq1-work\work-docs12`; library unchanged 41 modules /
1906 declarations, 0 warnings, peak 18431.5 MB at the 18.0 GB cap; `Lib.antt` 40 `pub mod` exports +
`Lib` = 41):

- **`redteam-round8-2026-12-29.md`** — red-team round 8 (+25 `tests/test_redteam_round8.py`,
  634 → 659): register-bit-offset memory BT/BTS/BTC (`0F A3/AB/BB` mod!=3) now rejected
  `unsupported_operand` (effective address is base+disp+(offset/width)*width); imm8 `0F BA`
  CPU-verified sound; OtherRbpWrite memory metadata preserved and checked in
  decoder/checker/analyzer for rbp-destination loads/rmw/VEX/round-8 forms (`mov rbp,[mem]`,
  cmovcc/imul/bsf/bsr/movzx/movsx/movsxd/mov bpl/xchg/xadd/VEX); VEX `mulx` rbp/rsp destination
  preserves `extra_writes`.
- **`checker-elf-exec-2026-12-29.md`** — static non-PIE ET_EXEC + E7 script (+12
  `tests/test_elf_exec_static.py`, 646 tests in source workdir): `certcheck/elf.py` accepts strict
  static non-PIE `ET_EXEC` only when no `PT_INTERP`, no `PT_DYNAMIC`, and `e_entry` lies inside
  executable `PT_LOAD` file bytes; ET_DYN policy and structural rejects unchanged;
  `scripts/e7_real_elf_prepare.sh` static-only compile policy (first `-fPIE -pie -static-pie`,
  fallback `-fno-pie -no-pie -static`, else exit 2 with static-ELF failure; deterministic
  job/emit/verify/verify-manifest/cmp unchanged; host still has no WSL distro/gcc/nm, script
  static-tested only).
- **`checker-round9-decoder-2026-12-29.md`** — round 9 legacy non-VEX SSE decoder coverage (+19
  `tests/test_round9_decoder.py`, 653 tests in source workdir): packed float arithmetic
  `0F 58/59/5C/5E/51` bare(ps)/66(pd) width 16; converts `0F 5A` bare cvtps2pd width 8 / `66`
  cvtpd2ps width 16 (F2/F3 scalar unchanged 8/4); packed logical `0F 54/55/56/57` bare/66 and
  `66 0F DB/DF/EB/EF` pand/pandn/por/pxor (bare MMX rejected); `0F 2F`/`66 0F 2F`
  comiss/comisd width 4/8 with existing `0F 2E`; F2/F3 `0F 2D` rounded float->GPR merged with
  existing `0F 2C` path (GPR dest kill, rsp NonConstRsp, rbp OtherRbpWrite, read width 8/4);
  limits: no XMM state tracking, no packed-int arithmetic/shuffles/movlps/movhps/streaming
  stores, MMX/x87/etc rejected.
- **`checker-round9-2026-12-29.md`** — integration report 3: checker25 static ET_EXEC/E7 script
  + checker26 SSE decoder integrated onto the 659-test tree, 690 tests green, no skips, fixtures
  unchanged (rattle ELF `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`, plan
  `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`; backend ELF
  `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`, plan
  `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`).
- **`redteam-round9-2026-12-29.md`** — red-team round 9 (+18 `tests/test_redteam_round9.py`,
  final 708): two analyzer/provenance soundness bugs fixed: `Instr.raw_load` restricts
  RIP-relative pointer provenance to plain 64-bit mov loads (transformed RIP loads F2/F3
  0F 2C/2D, popcnt family, crc32, movbe, narrower loads kill provenance and no longer certify
  false indirect targets); analyzer `prov` popped via shared `_written_gprs` every instruction
  (e.g. `cvtsd2si rax,xmm0`, `xor eax,eax` invalidate stale provenance); ET_EXEC and SSE
  adversarial audit found no unsound accepts after fixes; open notes: checker-side
  register-indirect targets remain an L2 obligation (hand-written cert can claim target
  lists; baseline contract), section-header SHT_RELA/IRELATIVE on ET_EXEC unparsed/documented
  residual, ET_EXEC entry unaligned/last-byte policy allowed but analysis requires decodable
  regions, script untested on Linux.
- **`docs-1906-round9-2026-12-29.md`** — this docs reconciliation pass (nineteenth pass):
  live docs updated to 1906/708/263 at HEAD `393189d`; eval outputs/hashes unchanged from the
  708 refresh (results sha256 `33f7acf2acf86fa249cf8284943a7d4c88f534e2091478201017f91774afa55a`,
  manifest sha256 `660751a5db0174f60142061745fc34c66a31ac978224d3b22b50d2ce621c168b`,
  manifest.yaml sha256 `b8121e3f17172a445eb3a31c60324b0da816b3ff7602e08c2dc7740168fa927c`); artifact
  `M1-toy-partial-1906` 41/1906, 708 cert tests, 262 checksum entries before this report,
  **263 after**, `RESULT: PASS`; known generator drift unchanged (`make_manifest.py` hardcoded
  195 → out manifest `certcheck_prototype.test_count: 79`; `gen_manifest.py` stale `M1-toy-L3`
  label + heuristic undercount 1866 vs 1909; eval captured log 753/15), documented only.
- **Still open:** unchanged from the previous batch 9 status (arbitrary-`K` `HasRes`/`Keep_BR`
  without K-side ensures; arbitrary-program `L3ModelL3R`/`HypToyL3R`; old `codeP0`–`codeP3`
  concrete `InToyR` inhabitants; legacy-InToy copies; cap-blocked `FlatCallBudget` derivation /
  `CallFitsRun`; compiled flat/tree simulation; executable/MIR correspondence; `valid_sound` ->
  `Keep_B`; H1 cell-level iff/countermodel and concrete-state `AllowSound`; runtime unbuilt,
  **do not merge yet**; no real Rattle ELF/Linux E7 run; E11' blocked; M1 is not green).
- **`sw-lemmas-2026-12-30.md`** — public lemma pass: 3 new declarations (`L2SimBridge` 6 -> 8: `callFitsState_calls`, `callFitsState_calls_of_le`; `H1Link` 36 -> 37: `AllowSoundSt_credit`), library 41/1909, peak 18431.7 MB at 18.0 GB cap, exit 0; no trusted edits, no axioms, LF/no BOM/zero CR.
- **`docs-1909-2026-12-30.md`** — this docs reconciliation pass (twentieth pass): live docs updated to 41 modules / 1909 declarations at HEAD `942249a` (`H1Link` 37, `L2SimBridge` 8; 0 rejected, 0 holes, 229 dependency modules, 0 warnings, peak process/job 18431.7 MB at the 18.0 GB cap); cert-checker 708/708, eval 125 rows = 69 pass / 0 fail / 56 blocked (results sha256 `33f7acf2acf86fa249cf8284943a7d4c88f534e2091478201017f91774afa55a`, manifest `660751a5db0174f60142061745fc34c66a31ac978224d3b22b50d2ce621c168b`, manifest.yaml `b8121e3f17172a445eb3a31c60324b0da816b3ff7602e08c2dc7740168fa927c`), budget 27/27 unchanged; artifact `M1-toy-partial-1909`, 41/1909, 708 cert tests, 264 checksum entries before this report, **265 after**, `RESULT: PASS`; Linux host unavailable (runtime/real-ELF stay blocked; `E11-TABLETOP` stays blocked); historical snapshots `docs-1906-2026-12-29.md` and `docs-1906-round9-2026-12-29.md` unchanged; no code semantics changed, no trusted edits.
- **`checker-round10-2026-12-30.md`** — cert-checker round 10: 708 -> 751 tests (+43 in `tests/test_round10_decoder.py`); rol/ror constprop (imm8/by-1/by-CL masked counts), F7 /4-/7 32/64-bit one-operand mul/imul/div/idiv exact rax/rdx folding with overflow/divide-zero drops, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode and `66 0F 71-73` imm8 shift groups; self red-team fixes (D3 by-CL branch, F7 TEST over-rejection, spl/bpl source rejection, 16-bit rotate rsp class); fixtures and `tests/test_certcheck.py` unchanged; eval refreshed to 751 (125 rows, 69/0/56).
- **`redteam-round10-2026-12-30.md` / `integrate4-round10-2026-12-30.md`** — adversarial soundness audit + integration onto round 10: 9 bug classes fixed (REX.B r13 mod=0 rm=5 memory; push/pop lea-derived bases; lea provenance propagation + dynamic-index reject; OtherRbpWrite extra_writes in restore/spill matchers; direct/RMW stack_ptr_escape stores; stack spill/reload + push/pop pointer taint; DynEntry rodata witness only plain mov rsp/esp RIP loads; P2 rbp window interval fallback; P3 probe drop on rbp restore); +22 tests in `tests/test_redteam_round10.py`; final 773/773 OK; eval refreshed to 773.
- **`docs-773-2026-12-30.md`** — docs reconciliation pass (twenty-first pass, HEAD `4fec834`): live docs updated to cert-checker 773/773 (round 10 751 + red-team round 10 22), eval 125 rows = 69 pass / 0 fail / 56 blocked (E7-SUITE 773, tests_sha256=d204f969f79f, results.json sha256 `ab7f4f299cfca08e999124e17a30af2a6e3b088afc9946b714a806a889c68379`, manifest.json `811d708cbb9be749b82e4364b6ec089c870e542f7300ed7f901aa822eb720ca3`, manifest.yaml `b901cc201a2fcb789a0ca2e45eeaa04b8423e645aa2a808f4373bf1920aa6760`), artifact `M1-toy-partial-1909` 41/1909 773 cert tests at pass time, 270 checksum entries before this report, **272 after**, `RESULT: PASS`; library at pass time 41 modules / 1909 declarations (`H1Link` 37, `L2SimBridge` 8, 0 rejected, 0 holes, 229 dependency modules, 0 warnings, peak 18431.7 MB at the 18.0 GB cap), already 1915 after `sw-lemmas2`; budget 27/27; Linux host unavailable, runtime/real-ELF stay blocked, `E11-TABLETOP` stays blocked; historical snapshots unchanged; no code semantics changed, no trusted edits.
- **`docs-773-2026-12-30.md`** — twenty-first docs pass: cert-checker 773, eval refresh (E7-SUITE 773), artifact 272 checksums; library at pass time 1909/41, advanced to 1915/41 by `sw-lemmas2-2026-12-30.md` (H1Link 39, H1StepSound 6, L2SimBridge 8).
- **`sw-lemmas2-2026-12-30.md`** — public lemma pass 2: 3 new declarations (`H1Link` 37 -> 38: `AllowSoundSt_used_credit`; `H1StepSound` 2 -> 4: `stepMatch_AllowSoundSt_credit`, `stepBMatch_AllowSoundSt_credit`); library 41/1915, peak 18431.7 MB at 18.0 GB cap, exit 0; `L2SimBridge.callFitsState_calls_not_over` draft reverted after implicit-inference + Term ResourceLimit; no trusted edits, no axioms, LF/no BOM/zero CR.
- **`docs-1912-2026-12-30.md`** — final reconciliation snapshot (twenty-second pass, HEAD `4d9d880`, library `942249a` `sw-lemmas` + `sw-lemmas2`): 41 modules / 1915 declarations admitted (`H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8; 0 rejected, 0 holes, 229 dependency modules, 0 warnings, peak 18431.7 MB at the 18.0 GB cap), cert-checker 773/773 (round 10 + red-team round 10), eval 125 rows = 69 pass / 0 fail / 56 blocked (E7-SUITE 773, tests_sha256=d204f969f79f, results/manifest/manifest.yaml hashes `ab7f4f29...`/`811d708c...`/`b901cc20...`), budget 27/27; artifact `M1-toy-partial-1915`, 272 checksum entries now including `docs-773`, **273 after this report**, `RESULT: PASS`; Linux host unavailable, runtime/real-ELF/E11-TABLETOP stay blocked; remaining open/blocked routes listed (red-team round 10 `CallInd`/`JmpInd` `mem_other` L2 baseline, RT10-9 legacy `-disp` drop at >= 4096, deferred Pop error precedence, cap-blocked L2Sim routes, H1 trusted `Model` API blocker). Historical snapshots unchanged; no code semantics changed, no trusted edits.
- **`redteam-round10b-2026-12-30.md`** — second adversarial audit on the integrated 773 tree: 4 bug classes fixed (xchg r64 provenance swap; transformed slot loads/stores not raw pointer spills via `raw_mov`; P3 probe drop on `lea rsp,[rbp+disp]`; rbp spill/push-pop/XMM/cmov laundering taint); +15 tests in `tests/test_redteam_round10b.py` (one stale unsound expectation updated in `tests/test_rbp_fallback_ops.py`); final 788/788 OK; eval refreshed to 788.
- **`docs-788-2026-12-30.md`** — twenty-third docs pass (HEAD `35842f9`, library `942249a` `sw-lemmas` + `sw-lemmas2`): live docs reconciled to cert-checker **788/788** (round 10 + red-team round 10 + red-team round 10b), eval 125 rows = 69 pass / 0 fail / 56 blocked (E7-SUITE 788, tests_sha256=4ad79a218f88, results.json sha256 `c45f64ac47fb8de61c7425d0410f663d331a539fc5e8e539d4492f5e9d640e36`, manifest.json `1591373608248b96521eb30df60433ab249aa1fb57d7f3b8f74fa0d1631a5c47`, manifest.yaml `29770f3f18de120cd377fb2d03459ac57ff42f6297384aca826b20219f2d91ca`), artifact `M1-toy-partial-1915` 41/1915 788 cert tests, 275 checksum entries now including `docs-1912` and `redteam-round10b`, **276 after this report**, `RESULT: PASS`; library 41 modules / 1915 declarations (`H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8; 0 rejected, 0 holes, 229 dependency modules, 0 warnings, peak 18431.7 MB at the 18.0 GB cap), budget 27/27; Linux host unavailable, runtime/real-ELF stay blocked, `E11-TABLETOP` stays blocked; remaining limits: red-team round 10 `CallInd`/`JmpInd` `mem_other` L2 baseline, RT10-9 legacy `-disp` probe drop at >= 4096, 32-bit `lea dest,[active+index]` active+index policy, cross-branch taint reset conservatism, cap-blocked L2Sim routes, H1 trusted `Model` API blocker; historical snapshots unchanged; no code semantics changed, no trusted edits.
- **`redteam-round10c-2026-12-30.md`** — third adversarial audit (788 tree): 4 bug classes fixed (xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation); +18 tests in `tests/test_redteam_round10c.py`; final 806/806 OK; eval refreshed to 806.
- **`docs-806-2026-12-30.md`** - twenty-fourth docs pass (HEAD `5838c3c`, library `942249a` `sw-lemmas` + `sw-lemmas2`): live docs reconciled to cert-checker **806/806** (round 10 + red-team round 10 + round 10b + round 10c), eval 125 rows = 69 pass / 0 fail / 56 blocked (E7-SUITE 806, tests_sha256=275c940bac31, results.json sha256 `246b7a8e7b1da720878c9689b299a26cf38e734561340fea4b9e6fd5a349051c`, manifest.json `a8d4dc13e2bd94eedf2977df68fc52d03957276456d636ed912ce809ea3c1d1f`, manifest.yaml `d9911abbda1fcf66c1ed9dfb4d70abcdfdc4d400b4e5f54149e8e52c0af4a3b7`), artifact `M1-toy-partial-1915` 41/1915 806 cert tests, 280 checksum entries now including `docs-788` and `redteam-round10c`, **280 after this report**, `RESULT: PASS`; library 41 modules / 1915 declarations (`H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8; 0 rejected, 0 holes, 229 dependency modules, 0 warnings, peak 18431.7 MB at the 18.0 GB cap), budget 27/27; Linux host unavailable, runtime/real-ELF/E11-TABLETOP stay blocked; remaining limits: taint conservatism false-rejects, movzx/movsx/movsxd/32-bit overwrites drop taint, slot_ranges monotonic, rbp_depth reset points, RT10 mem_other L2 baseline, RT10-9 legacy -disp >= 4096, 32-bit lea dest active+index policy, cap-blocked L2Sim, H1 trusted Model API blocker; historical snapshots unchanged; no code semantics changed, no trusted edits.
- **`sw-lemmas3-2026-12-30.md`** — public lemma pass 3: 3 new declarations (`H1Link` 38 -> 39: `AllowSoundSt_calls_credit`; `H1StepSound` 4 -> 6: `stepMatch_used_le`, `stepBMatch_used_le`); library 41/1915, peak 18431.2 MB at 18.0 GB cap, exit 0; all three first-attempt green; no trusted edits, no axioms, LF/no BOM/zero CR.
- **`redteam-round10d-2026-12-30.md`** — fourth adversarial audit (806 tree): 8 finding groups fixed (ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR<->XMM/float laundering; matched mov rsp,reg restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance); +32 tests in `tests/test_redteam_round10d.py` (3 stale expectations updated); final 838/838 OK; eval refreshed to 838.
- **`docs-838-2026-12-30.md`** — twenty-fifth docs pass (HEAD `e54370b`, library `942249a` `sw-lemmas` + `sw-lemmas2` + `sw-lemmas3`): live docs reconciled to cert-checker **838/838** (round 10 + red-team round 10 + round 10b + round 10c + round 10d), eval 125 rows = 69 pass / 0 fail / 56 blocked (E7-SUITE 838, tests_sha256=309f881f86bc, results.json sha256 `d95fe4ed16faeb1fc413c5bcd16074358d53936b16b6517d74812d8a4b1cf12c`, manifest.json `8bbe22e86bce45bbbb1486a6eb186d5e73a656b631b007ef600b70bd08f573f8`, manifest.yaml `3930022ecb907be27738c7a0cf0bf954aab64d6c034264aa25312fdd56651456`), artifact `M1-toy-partial-1915` 41/1915 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, **283 after this report**, `RESULT: PASS`; library 41 modules / 1915 declarations (`H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8; 0 rejected, 0 holes, 229 dependency modules, 0 warnings, peak 18431.2 MB at the 18.0 GB cap), budget 27/27; Linux host unavailable, runtime/real-ELF/E11-TABLETOP stay blocked; remaining limits: baseline non-identity arithmetic on active provenance ends provenance, calls/branches clear state, matched restore via spilled slot depth None protected by stack_tainted, xchg/xadd/cmpxchg active-dest baseline policy, taint conservatism false-rejects, movzx/movsx/movsxd/32-bit overwrites drop taint, RT10 mem_other L2 baseline, RT10-9 legacy -disp >= 4096, cap-blocked L2Sim, H1 trusted Model API blocker; historical snapshots unchanged; no code semantics changed, no trusted edits.
