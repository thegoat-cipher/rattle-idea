# M1 kill-gate status — toy stack-bounded totality (partial)

Status date: 2026-12-30 (2026-12-30 cert-checker round 10 + red-team round 10 + red-team round 10b + red-team round 10c + red-team round 10d batch, twenty-fifth pass at HEAD `e54370b`; library commit `942249a` `sw-lemmas` + `sw-lemmas2` + `sw-lemmas3`): library **41 modules / 1915 declarations admitted**, 0 rejected, 0 holes, 229 dependency modules elaborated, **0 warnings**, canonical wrapper check on `rattle-src` exit 0, peak process/job **18431.2 MB** at the 18.0 GB Job Object cap (`Lib.antt` still 40 `pub mod` exports + `Lib` = 41 modules; per-module: Allow 6, Check 111, ConcreteT1 87, H1Link 39, H1StepMatch 9, H1StepSound 6, HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54, L2SimBridge 8, L2SimBudget 2, L2SimHalting 17, L2SimInhabit 47, L2SimValidR 1, L2SimValidRLeaf 1, L3 50, L3Closure 54, LeafClose 80, LeafK 26, Lib 0, P03Concrete 96, PortR 171, PortR2 124, Replay 85, ResJudge 4, ResK 43, ResKLeaf 1, ResKModel 14, ResKReplay 5, ResourcesInst 25, StackMachine 72, TableWitness 18, Term 75, Theorem1 16, Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92, Witness 57; sum 1915). 2026-12-30 library additions (`sw-lemmas`, report `research/sw-lemmas-2026-12-30.md`): `L2SimBridge` +2 (6 → 8: `callFitsState_calls` elimination and `callFitsState_calls_of_le` introduction for `CallFitsState` at a canonical direct call step, the fit being definitionally the stack-credit guard `st.used + w callee.id ≤ B`), `H1Link` +1 (36 → 37: `AllowSoundSt_credit` projecting `(n : ℕ) × (st.used + n ≡ B)` from `AllowSoundSt`) → 1909; then 2026-12-30 `sw-lemmas2` (`research/sw-lemmas2-2026-12-30.md`): `H1Link` +1 (37 → 38: `AllowSoundSt_used_credit` transporting the credit equation along `st.used ≡ st'.used`), `H1StepSound` +2 (2 → 4: `stepMatch_AllowSoundSt_credit` and `stepBMatch_AllowSoundSt_credit` projecting `(n : ℕ) × (st'.used + n ≡ B)` from the post-step match-soundness results) → 1912; then 2026-12-30 `sw-lemmas3` (`research/sw-lemmas3-2026-12-30.md`): `H1Link` +1 (38 → 39: `AllowSoundSt_calls_credit` projecting `(n : ℕ) × ((st.used + w) + n ≡ B)` after a guarded spend), `H1StepSound` +2 (4 → 6: `stepMatch_used_le` and `stepBMatch_used_le`, post-step `st'.used ≤ B` bounds) → 1915; no `Lib.antt` change, no new module, no trusted edit, no axioms. Earlier 2026-12-29 library additions: `L3Closure` +2 (52 → 54: `l3cMeetsClaim_gen_K` arbitrary-claim constructor `(p)(main)(K)(B)(exec) → Handshake_code exec B → NoResidualAbort K p → KZeroOK K → ((tr) → MayHaveTrace p (main_call main) tr → K.always (calls_in tr)) → ((o)(tr) → MayEnd p (main_call main) o tr → (o ≡ returned ret0v) ⊎ (tr ≡ [])) → MeetsClaim_I+ p main K B exec`, plus `l3cMeetsClaim_always` projection; `l3cMeetsClaim_gen` unchanged); `LeafK` +1 (25 → 26: `theorem1_leaf_K_erun_ok` — arbitrary `K`, `KZeroOK K`, `K.total ≡ some A` → `¬(leafErun.outcome ≡ aborted stack_overflow) ⊎ ⟨MayEndAs K leafErun.outcome leafErun.trace⟩`); `H1Link` +1 (34 → 35: `AllowSoundSt_of_credit`, successful retry as cheaper direct tuple proof `(n, credit, hp)`), then proof6 `AllowSoundSt_calls_used` (35 → 36, transfer across call credit via `AllowSoundSt_calls` + `AllowSoundSt_used`; report `research/proof6-2026-12-29.md`); `Term` visibility-only `pub` marks on `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` (0 new declarations, P2 termination exportable); `P03Concrete` +13 (83 → 96: formal blocker package for old `codeP1`–`codeP3` — top-level `toyA_call_const`, `codeP1_zero_shape`, `codeP2_zero_shape`, `codeP2_base_shape`, `codeP2_rec_shape`, `codeP3_zero_shape`, `codeP1_enter_required`, `codeP2_enter_required`, `codeP3_enter_required`; section-private `res_root_not_fault`, `res_at_call_next`; public `res_no_fault`, `res_no_handled_call`; visibility-only `pub` on `pc_no_toyA_at_call` and proof6 visibility-only pub `p0_not_intoy_nil`; verdict: old `codeP1`–`codeP3` structurally impossible to realize with concrete MIR `Program` (extra `frame` wrapper + handled-call continuation + `Res` cannot derive fault); P0 still blocked by `p0_not_intoy_nil`; `puInToy` non-empty `OneU8` `InToyR`/`pu_keep_R` all `B`/`puHasRes` remains); `L2SimBridge` +1 (5 → 6: `flatCallBudget_of_succ` successor-state flat call-budget extraction using public `Check.valid_used`, earlier blocked route now lands; visibility-only `pub` marks `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used`; failed/reverted `L2SimBudget.project_calls_callFits` — `memory allocation of 4718592 bytes failed`, peak 18429.4 MB, reverted byte-for-byte; still open: general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `RunB`-level `CallFitsRun`, `cdStepLeLive`/`cdStepLe`/`cdMoveLe`/`flatCallBudget_callRun` (cap blocked); `project_step` pub mark now done). Cert-checker **838/838 tests, OK, no skips** (round 10: `research/checker-round10-2026-12-30.md`, 43 tests in `tests/test_round10_decoder.py`: rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; red-team round 10: `research/redteam-round10-2026-12-30.md` + `research/integrate4-round10-2026-12-30.md`, 9 soundness bug classes fixed RT10-1..RT10-9, 22 tests in `tests/test_redteam_round10.py`; red-team round 10b: `research/redteam-round10b-2026-12-30.md`, 4 soundness bug classes fixed (xchg r64 provenance swap; transformed slot loads/stores not raw pointer spills via `raw_mov`; P3 probe drop on `lea rsp,[rbp+disp]`; rbp spill/push-pop/XMM/cmov laundering taint), 15 tests in `tests/test_redteam_round10b.py` (one stale unsound expectation updated in `tests/test_rbp_fallback_ops.py`); red-team round 10c: `research/redteam-round10c-2026-12-30.md`, 4 soundness bug classes fixed (xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation), 18 tests in `tests/test_redteam_round10c.py` → 806; red-team round 10d: `research/redteam-round10d-2026-12-30.md`, 8 finding groups fixed (ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched `mov rsp,reg` restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance), 32 tests in `tests/test_redteam_round10d.py` (3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`) → **838/838**; pure Python reference model; `tests/test_certcheck.py` unchanged sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; report `research/checker-round7-2026-12-29.md`): 424 baseline + 9 E7 (`tests/test_e7_backend_forms.py`, 433) + 32 constprop round 7 (`tests/test_constprop_round7.py`: decoder `const_op` metadata for `lea` (`const_index`/`const_scale`), `movzx`/`movsx` 0F B6/B7/BE/BF, REX.W `movsxd` 63, `sal`/`sar` C1/D1 /6 /7; checker `_const_result` exact `lea` folding/overflow rules, movx mask/sign-extend, `sar` non-negative only, `shl`/`sal` no shifted-out bits, count < width; 16-bit `66` forms left untracked/kill; 2 stale sar kill expectations updated; 15 certified functions mir 0..14 (incl. `const_prop_chain` @0x1680 phi 72, `bitwise_const_chain` @0x16C0 phi 72, `backend_ops_round8` @0x1780 phi 72) + 9 probes mir 15..23 (incl. `imul_overflow_probe` @0x1800→0x1811), TEXT_SPAN 0xA00; elf sha256 `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`, plan sha256 `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`) + 38 real-ELF shapes (`tests/test_round7_elf_shapes.py`: optional section parser, validated `.data.rel.ro`/`.data.rel.ro.local` pointer slots (PROGBITS, ALLOC|WRITE, nonexec, full `PT_GNU_RELRO` coverage, matching PF_W `PT_LOAD` bytes), explicit dynamic tag policy (inert whitelist; reject DT_NEEDED, nonzero DT_INIT/FINI/INIT_ARRAY/FINI_ARRAY/PREINIT, TEXTREL, REL/RELR, unknown/duplicate/malformed; overlapping RELATIVE rejected), `.symtab`/`.dynsym` STT_FUNC `function_symbols` discovery + job `"symbols": {"source": "auto"|"symtab"|"dynsym"}` mutually exclusive with explicit functions (tooling `Job.symbol_source`, `discover_functions`), PT_LOAD `p_align` power-of-two + `p_offset ≡ p_vaddr (mod max(4096,p_align))`, checker `_ro_pointer` delegates to shared `ElfImage.pointer_slot`) + 30 hardening round 7 (22 in `tests/test_hardening_round7.py` + 8 in `tests/test_tooling.py`: folded const-index spilled-slot restore matching `_folded_slot_access`/`_neutral_skippable`/`lea_accesses` plumbing, component-wise rbp widening snapping, manifest canonical key-order + functions/analyzer cross-check + verdict consistency + ascending unique functions, reject-code AST audit) = 708; + 43 round 10 (`tests/test_round10_decoder.py`) = 751; + 22 red-team round 10 (`tests/test_redteam_round10.py`) = 773; + 15 red-team round 10b (`tests/test_redteam_round10b.py`) = 788; + 18 red-team round 10c (`tests/test_redteam_round10c.py`) = 806; + 32 red-team round 10d (`tests/test_redteam_round10d.py`) = 838. E7 prep report `research/checker-e7-prep-2026-12-29.md`: `scripts/e7_real_elf_prepare.sh` (Linux x86_64-only; rejects non-Linux; compiles tiny C to static-pie/prefers then pie/no-pie; builds deterministic `rq1-stack-cert-job/1` from `nm`; runs emit/verify/verify-manifest + two-emit byte parity), backend fixture `tests/fixtures_elf/backend_forms_pie.elf` sha256 `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558` (16384 B, 7 certified mir 0..6) + plan sha256 `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`, 9 tests in `tests/test_e7_backend_forms.py`; host probe: no WSL distro, no gcc/clang/nm, bash is the WSL stub; real-ELF script static-tested only; limits: straight-line const scope only (no memory/multi-reg, no 16-bit `66`, sar sign-bit unknown, folded restore needs in-block const index + width 8 + same register), `.data.rel.ro` not a `ro_bytes` dynamic-witness source, DT_NEEDED/PT_INTERP/writable+exec PT_LOAD/DT_TEXTREL/nonzero init-fini still rejected, symbol discovery needs valid section headers, `p_align` < 4096 uses 4096 congruence, no proved x86 checker, E7 real-ELF needs Linux x86_64 host; Red-team fixes (reports `research/redteam-constprop-2026-12-29.md`, `research/redteam-elf-2026-12-29.md`): 32-bit stack-base `lea` no longer modeled as 64-bit stack address/provenance, high-byte `ah`/`ch`/`dh`/`bh` canonicalized for 8A loads, 88/8A stores and byte ALU memory-source, ELF `PT_GNU_RELRO` page-granular multi-RELRO coverage and page-overlapping `PT_LOAD` rejection; round 8 (report `research/checker-round8-2026-12-29.md`): constprop bitwise and/or/xor, not/neg, imul2/imul3 signed with overflow/min-int drops, decoder cmovcc/setcc/bsf/bsr/bt*/prefetch/movq/accumulator-immediate forms, deterministic fuzz suite; 22+21+10 new tests; combined fixture 15 certified mir 0..14 + 9 probes mir 15..23 (`rattle_shapes_pie.elf` sha256 `ba79a5bf...`, plan `23e5cce3...` 1681 B, TEXT_SPAN 0xA00). New since `docs-1906` (HEAD `393189d`, library unchanged 41/1906): red-team round 8 (`research/redteam-round8-2026-12-29.md`, +25 tests: register-offset memory BT/BTS/BTC rejected `unsupported_operand`, imm8 `0F BA` CPU-verified sound, OtherRbpWrite memory metadata preserved in decoder/checker/analyzer, VEX `mulx` rbp/rsp `extra_writes`); static non-PIE ET_EXEC + static-only E7 prepare script (`research/checker-elf-exec-2026-12-29.md`, +12 tests; no PT_INTERP/PT_DYNAMIC, `e_entry` in executable PT_LOAD file bytes; static-pie preferred, `-fno-pie -no-pie -static` fallback, script static-tested only); round 9 legacy SSE decoder forms (`research/checker-round9-2026-12-29.md`, `research/checker-round9-decoder-2026-12-29.md`, +19 tests: packed float arithmetic/converts/logical, comiss/comisd, F2/F3 0F 2D merged with 0F 2C; no XMM state tracking, MMX/x87 rejected); red-team round 9 (`research/redteam-round9-2026-12-29.md`, +18 tests, final 708: `Instr.raw_load` restricts RIP provenance to plain 64-bit mov loads, `prov` popped via `_written_gprs` per instruction; checker-side register-indirect targets remain L2 obligation, section-header SHT_RELA/IRELATIVE on ET_EXEC unparsed/documented residual, ET_EXEC entry unaligned/last-byte allowed but analysis requires decodable regions, script untested on Linux); fixtures unchanged (rattle ELF `ba79a5bf...`/plan `23e5cce3...`, backend ELF `78adf329...`/plan `997f1ff1...`). Eval: 125 rows = 69 pass / 0 fail / 56 blocked; `run_eval.py` E7-SUITE expects `Ran 838 tests, OK (exit 0)` and `n == 838`, inputs `tests_sha256=309f881f86bc`; results sha256 `d95fe4ed16faeb1fc413c5bcd16074358d53936b16b6517d74812d8a4b1cf12c`, manifest sha256 `8bbe22e86bce45bbbb1486a6eb186d5e73a656b631b007ef600b70bd08f573f8`, manifest.yaml sha256 `3930022ecb907be27738c7a0cf0bf954aab64d6c034264aa25312fdd56651456`; budget 27/27. Artifact stage `M1-toy-partial-1915`, 41/1915, 838 cert tests, **282 checksum entries now, including `research/docs-806-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md` and `research/redteam-round10d-2026-12-30.md`; 283 after `research/docs-838-2026-12-30.md`**, `RESULT: PASS`. Linux host: unavailable (runtime/real-ELF stay blocked; E11-TABLETOP stays blocked). Reports: `research/leafk2-2026-12-29.md`, `research/h1link2-2026-12-29.md`, `research/aux-p2-2026-12-29.md`, `research/p03-realizability-2026-12-29.md`, `research/l2sim4-2026-12-29.md`, `research/checker-round7-2026-12-29.md`, `research/redteam-constprop-2026-12-29.md`, `research/redteam-elf-2026-12-29.md`, `research/checker-round8-2026-12-29.md`, `research/checker-e7-prep-2026-12-29.md`, `research/proof6-2026-12-29.md`, `research/docs-1906-2026-12-29.md`, `research/redteam-round8-2026-12-29.md`, `research/checker-elf-exec-2026-12-29.md`, `research/checker-round9-2026-12-29.md`, `research/checker-round9-decoder-2026-12-29.md`, `research/redteam-round9-2026-12-29.md`, `research/docs-1906-round9-2026-12-29.md`, `research/sw-lemmas-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md`, `research/docs-1909-2026-12-30.md`, `research/checker-round10-2026-12-30.md`, `research/redteam-round10-2026-12-30.md`, `research/integrate4-round10-2026-12-30.md`, `research/docs-773-2026-12-30.md`, `research/redteam-round10b-2026-12-30.md`, `research/docs-788-2026-12-30.md`, `research/redteam-round10c-2026-12-30.md`, `research/docs-806-2026-12-30.md`, `research/redteam-round10d-2026-12-30.md`, `research/docs-838-2026-12-30.md`.

Previous status (2026-12-27). Status date: 2026-12-27 (2026-12-27 batch, sixteenth pass: library at **1887 declarations in 41 modules** at `2f972ab` - unchanged counts after the unused-import trim (890 wrapper-reported unused import names removed across 29 `logic/stack/src/*.antt` files, header `use` lines only, 0 declaration changes, `Lib.antt` untouched; canonical wrapper check exit 0, **0 warnings**, peak process/job **18431.8 MB** at the 18.0 GB cap; no memory headroom recovered so the cap-blocked L2Sim call-budget routes `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset stay blocked; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark remain open; report `research/trim-imports-2026-12-27.md`); cert-checker advanced 392 → **424 tests** at `64e5b2a` — round 6 sound intra-block constant propagation: 32 new tests in `tests/test_index_constprop.py` (decode const_op metadata 3, copy propagation 5, zero idiom 3, arithmetic propagation 7, shift propagation 4, kills/partial writes 4, loop/control flow 3, propagation end-to-end 3; `certcheck/decode.py` adds additive defaulted `Instr` fields `const_op`/`const_src`/`const_width`/`const_arg` on pure register Neutral forms: reg-reg mov `89`/`8B` w=4/8 `"mov"` copy (64-bit `src_reg` provenance unchanged, 32-bit copies `const_width=4`), `xor`/`sub` same-reg zero idiom `28`/`29`/`30`/`31` mod=3 dest==src `"zero"`, add/sub imm `81`/`83` and accumulator `05`/`2D` w=4/8 with signed imm8/imm32 (64-bit keeps `arith_op`/`arith_imm`, 32-bit gets `const_op` only), `FF /0 /1` inc/dec reg, `C1 /4 /5` shl/shr imm8 and `D1 /4 /5` by-1 w=4/8 only (byte/word/by-CL/sal/sar/rotate kill only); `certcheck/checker.py` adds the single shared helper `_const_result(ins, consts)` computed before the `_written_gprs(ins)` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit result: mov copy mask; zero 0; add/sub/inc/dec accepted only if 0 <= result <= mask; shl only if count < 8*width and no shifted-out bits; shr exact; counts >= width unknown; overflow/underflow/wrap drop to unknown), then `const_imm` or `new_const` sets dest, branch-target/call/jump/ret/leave clears and partial/unknown write kills unchanged; `certcheck/analyzer.py` docstring-only; `tests/test_index_constfold.py` updates 3 stale no-propagation expectations to non-propagated killers `4883e201`/`4883ca01`/`48f7da` (43 cases unchanged); no ELF fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`, plan sha256 `bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`); `tests/test_certcheck.py` unchanged `1ea045d8b83c`; limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`; report `research/checker-const-prop-2026-12-27.md`); eval refresh `E7-SUITE` expects `Ran 424 tests, OK (exit 0)`, `n == 424`, `tests_sha256=1ea045d8b83c`, results sha256 `50f1b276739f54403a5611e27e263441d9c2eb5534a675099b54d76929762f54`, manifest sha256 `8e819e1d1618c9b7fde77e40a2c700c944ddae589ecfc07de7e3d3a7aa13cf20`, manifest.yaml sha256 `6e66b924b46c521b9a7f2cd4f661e0dc9926f99090ba3158b131261c060be6b7`; library at commit `2f972ab` on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605`, docs/artifact at `64e5b2a`; artifact refreshed to 1887/41 (`M1-toy-partial-1887`, 424 cert tests, 226 checksum entries before `docs-424`, 227 after, `RESULT: PASS`). Earlier in the same 2026-12-27 batch (fifteenth pass): library at **1887 declarations in 41 modules** at `2f972ab` — unchanged counts after the unused-import trim (890 wrapper-reported unused import names removed across 29 `logic/stack/src/*.antt` files, header `use` lines only, 0 declaration changes, `Lib.antt` untouched; canonical wrapper check exit 0, **0 warnings**, peak process/job **18431.8 MB** at the 18.0 GB cap; trim work-tree peak 18431.9 MB vs baseline 18431.5 MB, so no memory headroom recovered and the cap-blocked L2Sim call-budget routes `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset stay blocked; nothing reverted; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark remain open; report `research/trim-imports-2026-12-27.md`); cert-checker advanced 384 → **392 tests** at `4b4db4f` — round 5: 8 new tests (7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py` `test_fixture_const_index_fold_function`; 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended `Instr.const_imm` already tracked in `certcheck/decode.py`, new tests pin 32-bit `mov edx,2` folding, high-bit zero-extension store rejecting `access_above_entry`, REX.W `C7 -1` sign-extension to disp -24/access depth 56/frame bound 64 with `frame_bound` 63 rejected, partial/copy writes still killing and rejecting `indexed_stack_access`; no-base SIB `[index*scale+disp]` with constant/no-provenance index stays ordinary non-stack with escape-store/read tracking preserved, provenance index still rejects `indexed_stack_access`, `certcheck/checker.py` docstring-only; deterministic ELF fixture expanded to 12 certified functions mir 0..11 (new 11 `const_index_fold` @0x1640 phi 80) + probes mir 12..18 (new 18 `killed_const_index_probe` @0x1740 rejecting `indexed_stack_access` at 0x1750), elf sha256 `48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`, plan sha256 `bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`, `tests/test_hardening_round3.py` manifest ids `range(11)` -> `range(12)`; `tests/test_certcheck.py` unchanged `1ea045d8b83c`; limits: constants only from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, TEXT_SPAN 0x800; report `research/checker-const-index-2026-12-27.md`); eval refresh `E7-SUITE` expects `Ran 392 tests, OK (exit 0)`, `n == 392`, `tests_sha256=1ea045d8b83c`, results sha256 `df41e8282e94fb013e81a6b0fcb6a9b45e19c7a48818913c91852e3f80af4b17`, manifest sha256 `17361a333f74a34f709a2d631262f6af14fd572cf96dc85bfc5e81dcd33766f5`, manifest.yaml sha256 `3736da83e047ebeacb18a36d4ae7880969e404fbeb94ec7cafa5a6cedc7159d9`; library at commit `2f972ab` on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605`, docs/artifact at `4b4db4f`; artifact refreshed to 1887/41 (`M1-toy-partial-1887`, 392 cert tests, 223 checksum entries before `docs-392`, 224 after, `RESULT: PASS`). Earlier in the same 2026-12-27 batch (fourteenth pass): library at **1887 declarations in 41 modules** at `2f972ab` — unchanged counts after the unused-import trim (890 wrapper-reported unused import names removed across 29 `logic/stack/src/*.antt` files, header `use` lines only, 0 declaration changes, `Lib.antt` untouched; canonical wrapper check exit 0, **0 warnings**, peak process/job **18431.8 MB** at the 18.0 GB cap; trim work-tree peak 18431.9 MB vs baseline 18431.5 MB, so no memory headroom recovered and the cap-blocked L2Sim call-budget routes `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset stay blocked; nothing reverted; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark remain open; report `research/trim-imports-2026-12-27.md`); cert-checker advanced 348 → **384 tests** at `01c2527` — round 4 constant-index folding: 36 new tests in `tests/test_index_constfold.py` (`certcheck/decode.py` adds `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves; `certcheck/checker.py` adds `_s64` and intra-block `consts` state in `_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/calls/jumps/rets/leave, folding constant `c*scale` into exact stack displacement via `_check_access(depth_shift=...)` and folded Push/Pop bounds with pop post-pop rsp; `certcheck/analyzer.py` adds folded Push/Pop phase-3 validation; non-constant index still rejects `indexed_stack_access`; existing 348 tests stay green; limits: only full-width immediate movs tracked per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB `[index*scale+disp]` not folded, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets), `tests/test_certcheck.py` unchanged `1ea045d8b83c`; eval refresh `E7-SUITE` expects `Ran 384 tests, OK (exit 0)`, `n == 384`, `tests_sha256=1ea045d8b83c`, results sha256 `27f1b9430674c8319618b09e227ffe91c6565c98295c02e324d72f55e611b752`, manifest sha256 `bcba6f556504c7ed7c6b17da8c5ee2620f1b99745a9aabfbbefe1bd7dbc0f997`, manifest.yaml sha256 `8ef1c03470f9790d56bf74a47f01408610c71fed310ea53b5bbb6fe1cdcf7332`; library at commit `2f972ab` on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605`, docs/artifact at `01c2527`; artifact refreshed to 1887/41 (`M1-toy-partial-1887`, 384 cert tests, 221 checksum entries before `docs-384`, 222 after, `RESULT: PASS`). Earlier in the same 2026-12-27 batch (thirteenth pass): library at **1887 declarations in 41 modules** at `ca72f75` — `L2SimBudget.antt` new module 2: `callFitsState_brMirCallsStep`, `runB_step_match`; `Lib.antt` adds `pub mod L2SimBudget`, 40 `pub mod` exports + `Lib` = 41 modules; `L2SimBridge.brMirCallsStep` visibility-only `pub`; blocked/reverted routes at 18431.6–18432.0 MB recorded in `research/l2sim3-2026-12-27.md`; cert-checker advanced 335 → 348 tests at `aa661f6` — round 3 hardening: 13 new tests in `tests/test_hardening_round3.py` (fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects), CODES audit 52/52 frozen codes with literal raise sites (0 dead/reserved; `decode`/`unsupported_operand` DecodeError-only), CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF, `certcheck/` untouched, no bugs found, `tests/test_certcheck.py` unchanged `1ea045d8b83c`; eval refresh `E7-SUITE` 348, `n == 348`, `tests_sha256=1ea045d8b83c`, results sha256 `d64c875b...`, manifest sha256 `620117f5...`, manifest.yaml sha256 `bb4c3c83...`; library at commit `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605`, docs/artifact at `aa661f6`; artifact refreshed to 1887/41 (`M1-toy-partial-1887`, 348 cert tests, 217 checksum entries before `docs-1887`, 218 after, `RESULT: PASS`). Earlier in the same 2026-12-27 batch (eleventh/twelfth pass): cert-checker advanced 313 → 335 tests at `7dedf3f` — round 2: P2 window pass treats `CallRel`/`CallInd` as a transient return-slot dip (peak `s+8` checked against the reserve and included in `W_max`, `s` propagated unchanged; stable-depth loops with call accept, straight-line consecutive calls no longer accumulate, growing loops still reject), decoder adds exact bare `0F AE E8/F0/F8` lfence/mfence/sfence (`Neutral`, no GPR/memory, no prefixes/REX) and `0F AE /7` clflush m8 (read-class; provenance/indexed/red-zone/rbp rules apply; other `0F AE` forms reject), ELF fixture expanded to 11 certified functions mir 0..10 (8 `shld_shrd_forms` phi 40, 9 `movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 `call_loop` phi 32) + probes mir 11..16 (15 `indexed_stack_access_probe`, 16 `stack_ptr_escape_probe`, text span 0x800), elf sha256 `e6f85991...`, plan `6ec9d87a...`; 22 new tests in `tests/test_forms_round2.py`, `tests/test_certcheck.py` unchanged `1ea045d8b83c`; eval refresh `E7-SUITE` 335, `tests_sha256=1ea045d8b83c`, results sha256 `d0cf4677...`, manifest sha256 `16b3cef0...`, manifest.yaml sha256 `53a99a24...`; library advanced to 1885 declarations in 40 modules at `f529373` — misc2: `Term` 70 → 75 (`p2_fuel`, `p2_rec_fd`, `rootfuel_P2`, `run_terminates_P2`, `ends_exists_P2`; P2 root fuel at 8256 via `P2_universal`, completing the P0–P3 `RootFuel` family), `L3Closure` 49 → 52 (`l3cMeetsClaim_gen` general `MeetsClaim_φ` constructor + `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends` projections), `H1Link` 33 → 34 (`AllowSoundSt_used`); `Lib.antt` unchanged; `AllowSoundSt_of_credit` reverted at `memory allocation of 22528 bytes failed` (18431.5 MB; two-declaration batch `memory allocation of 41664 bytes failed` at 18431.9 MB); artifact refreshed then to 1885/40 (`M1-toy-partial-1885`, 1885 declarations / 40 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 335 cert tests, 213 checksum entries, `RESULT: PASS`)).
**M1 is not green.** The toy library in
[`m1/rattle/logic/stack/`](m1/rattle/logic/stack/) typechecks under AnTT with no new `axiom`
or trusted primitive at **1915 declarations in 41 modules** at HEAD `e54370b` (library commit `942249a` `sw-lemmas` + `sw-lemmas2` + `sw-lemmas3`; round 0: 180; round 1: 220;
partial round-2 baseline: 239; round 2: 279; round 3: 457; then L3 507, L2Sim 561, Replay 640,
HasRes 729, Theorem1 16 + Theorem1Closed 14 + Theorem1L3 7 → 753; then ToyProgram 35 +
L2SimInhabit 47 → 835; InToyFix 60 → 895; KeepBE 89 + Replay +6 + HasRes +1 +
Theorem1Closed −2 → 989; then ConcreteT1 87 → 1076; InToyFix 60 → 62 + PortR 171 → 1249;
Vacuity 92 → 1341; then PortR2 124 → 1465; then LeafClose 80 → 1545; then ResourcesInst 17 →
1562; then L3Closure 49 → 1611; then P03Concrete 83 → 1694; then ResourcesInst +7 (17 → 24:
`P1_model`/`P2_model`/`P3_model`/`rowP0_model`–`rowP3_model`) → 1701; then H1Link.antt 33
(new module, `Lib` adds `pub mod H1Link`) → 1734; then ResourcesInst.antt +1 (24 → 25:
`P2_universal_model`) → 1735; then ResK.antt 43 (new module, `Lib` adds `pub mod ResK`) →
1778; then H1StepMatch.antt 8 + L2SimHalting.antt 17 (two new modules, `Lib` adds both) →
1803 at 31 modules; then H1StepMatch.antt 9 (+`StepBMatchPossible`) and H1StepSound.antt 2
(new module, `Lib` adds `pub mod H1StepSound`) → 1806 at 32 modules; then ResKModel.antt 14,
ResKReplay.antt 5, ResKLeaf.antt 1, L2SimBridge.antt 5, L2SimValidR.antt 1 and
L2SimValidRLeaf.antt 1 (six new modules, +27 declarations, `Lib` adds six `pub mod` lines)
→ 1833 at 38 modules; then TableWitness.antt 18 (new module, `Lib` adds `pub mod
TableWitness`) → **1851 at 39 modules**; then LeafK.antt 25 (new module, `Lib` adds
`pub mod LeafK`; visibility-only `pub` marks in `ResK` 2 and `TableWitness` 5) → **1876 at 40
modules**; then misc2 +9 (Term 70 → 75, L3Closure 49 → 52, H1Link 33 → 34; no new module,
`Lib.antt` unchanged) → **1885 at 40 modules**; then L2SimBudget.antt 2 (new module,
`Lib` adds `pub mod L2SimBudget` → 40 `pub mod` exports + `Lib` = 41 modules; visibility-only
`pub` mark on `L2SimBridge.brMirCallsStep`) → **1887 at 41 modules**; unused imports trimmed at
`2f972ab` (890 unused names in 29 files, `use` lines only, 0 declaration changes, 0 warnings);
verified at library
commit `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 on `0773c1c` docs on `393189d` on `2f972ab` on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on
`07276ef` on `1737bfa` on `0034605` on `66ca182` on `7a793f8` on `25465b6` on `d5b4e30` on
`ed3fd28` on `7826f32` on `a908441` on `71713cc` on `d29e743`, docs/artifact at `e54370b`,
2026-12-30; **0 warnings**, peak process/job 18431.2 MB at
the 18.0 GB cap; no memory headroom recovered; 2026-12-30 `sw-lemmas` additions: `H1Link` 36 → 37 `AllowSoundSt_credit`, `L2SimBridge` 6 → 8 `callFitsState_calls`/`callFitsState_calls_of_le` → 1909; `sw-lemmas2` additions: `H1Link` 37 → 38 `AllowSoundSt_used_credit`, `H1StepSound` 2 → 4 `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit` → 1912; `sw-lemmas3` additions: `H1Link` 38 → 39 `AllowSoundSt_calls_credit`, `H1StepSound` 4 → 6 `stepMatch_used_le`/`stepBMatch_used_le` → **1915 at 41 modules**; earlier 2026-12-29 additions: `L3Closure` +2 → 54
`l3cMeetsClaim_gen_K`/`l3cMeetsClaim_always`, `LeafK` +1 → 26 `theorem1_leaf_K_erun_ok`,
`H1Link` +1 → 35 `AllowSoundSt_of_credit`, `Term` visibility-only `pub` marks
`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`, `P03Concrete` +13 → 96 formal blocker
package for old `codeP1`–`codeP3`, `L2SimBridge` +1 → 6 `flatCallBudget_of_succ` +
visibility-only `pub` marks `StackMachine.project_step`/`stepB_erased`/`project_run`/
`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used`,
`L2SimBudget.project_calls_callFits` reverted at `memory allocation of 4718592 bytes
failed`/peak 18429.4 MB). Round 3 (commit `5d4a10b`)
merged `Term.antt` (70), `Witness.antt` (57) + `Theorem1.antt` (13), the `Allow` ghost-cell
pile with split/rejoin (`Allow.antt` 6), and the L2 additions (`Check.antt` 81 → 111,
`Toy.antt` +4 → 124). Four further modules landed on 2026-12-24: `L3.antt` (50, commit
`7dc9e27`), `L2Sim.antt` (54, `98f051d`), `Replay.antt` (79, `0409a1e`) and `HasRes.antt`
(89, `97877a3`). The late batch (commit `ba8b7c2`) adds `Theorem1Closed.antt` (14) and
`Theorem1L3.antt` (7) and grows `Theorem1.antt` 13 → 16 (`T1Hyp_toy`, `T1Hyp_close`,
`theorem1_restricted_closed`; `has_res` derived from `HasRes.has_res_HasRes` for `K_toy`).
The 989 batch (commits `9e0d50b`/`503de89`) adds `ToyProgram.antt` (35), `L2SimInhabit.antt`
(47), `InToyFix.antt` (60) and `KeepBE.antt` (89), with `Replay` 79 → 85, `HasRes` 89 → 90 and
`Theorem1Closed` 14 → 12. The 1341 batch adds `ConcreteT1.antt` (87, commit `ff8908f`),
`PortR.antt` (171, `a116825`) with `InToyFix` 60 → 62 (`ToyCodeA`/`CodeAdm`/`InToyR.code_adm`),
and `Vacuity.antt` (92, `d75d952`). The 1465 batch (commit `1f3068e`) adds `PortR2.antt`
(124: `InToyR` toy invariant, old-only replay/`Keep_BR`/fairness bridge, Theorem 1 over
`InToyR`, the concrete leaf theorem `theorem1_leaf_toy_R_core` with only
`NoResidualAbort K_toy leafProgram` remaining, and the sharp `B = 64` `Keep_BR` threshold at
the leaf) plus visibility-only `pub` marks in `PortR`/`ConcreteT1`/`Theorem1L3`/`Witness`
and `pub mod PortR2` in `Lib`; legacy `KeepBE`/`Replay`/`Theorem1`/`Theorem1Closed`/
`Theorem1L3` are intact and still legacy-`InToy` shaped. The 1545 batch (commit `8f8487a`)
adds `LeafClose.antt` (80: finite-reachability `lcLeafNoResidual : NoResidualAbort K_toy
leafProgram`; refutation of the universal `is_built`/`handshake_code` fields with exact
obstruction `lcEmptyPreambleNoHandshake` and strongest variant `lcIsBuiltToHandshake`;
concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`;
`lcLeafReplay`; and the fully closed leaf theorems `theorem1_leaf_toy_R_closed`/
`theorem1_leaf_toy_R_closed_keep`) plus `pub mod LeafClose` in `Lib`; no other file changed.
The 1562 batch (commit `30e077f`) adds `ResourcesInst.antt` (17: `modelW = a_table ℕ zero`;
`model = build_model modelW` from trusted `RattleSep.Proofs.Model`; closed `modelR : Resources`,
`modelResources` instance, `modelT : Table ⦃R = modelR⦄ ℕ`; `allowModel`/`allowModel_zero`;
`allow_spend_model`/`allow_split_model`/`allow_rejoin_model` and ground 96/32 moves;
`res_ret_model`, `P0_model`, `leaf_keep_R_model : Keep_BR PortNilArgs leafProgram port_zero_w
K_toy 64`, `has_res_model : HasRes ⦃R = modelR⦄ modelT ...`) plus `pub mod ResourcesInst` in
`Lib`. It closes H1's specific audit residual "no semantic `Resources`/`Table` model instance
is constructed"; still open: the semantic link from `Allow modelT n` to `StackThread.used`/`B`/`w`
(the model is the trusted generic model, not a bespoke interpretation of the toy's allowance
cells; the 1734 `H1Link.antt` below adds the concrete carrier semantics, `AllowPossible`/
`allow_possible`, the `AllowSoundSt`/`model_live_sound` stack-credit link and the `Saved`/
`CtxPossible` split/rejoin invariant, leaving only the cell-level iff/countermodel and
concrete-state `AllowSound` (specific carrier state `g`) threading open (`StepMatchPossible`
and `StepBMatchPossible` are proved in `H1StepMatch.antt` 9, and model-level `AllowSoundSt`
is threaded through both by `H1StepSound.antt` 2; see
[`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)); legacy `InToy` remains
vacuous. (The 1701 batch, commit `1270a29`, adds
`P1_model`/`P2_model`/`P3_model`/`rowP0_model`–`rowP3_model`; universal P2 at 8256 is added
in the later 1735 batch as `P2_universal_model` (`Toy.P2_universal` is now `pub`).) The 1611 batch
(commit `aaabd75`) adds `L3Closure.antt` (49: at the leaf, `HypToyL3R`/`HypL3R` are refuted by
the empty-preamble `lcBadExec` via `l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`;
strongest inhabitable pointed variant `LeafHypPointed`/`l3cLeafHypPointed` and `T1CoreR`/
`l3cLeafCore`; `L3ModelL3R` at the leaf refuted by the aborting run `l3cErunAbort`
(`l3cNotL3ModelL3R`), restricted returned-run witnesses `l3cModelR_returned`/
`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`; `SequentialSubset leafProgram`
(`l3cSequential`) with the universal refuted (`l3cNotUniversalSequential`); `MeetsClaim_φ
leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`); `l3cLeafConcl` re-exports
`theorem1_leaf_toy_R_closed`; `l3cTheorem1_leaf_from_L3m_only`, `l3cTheorem1_l3_toy_R_leaf`,
`l3cLeafFromL3_empty`) plus `pub mod L3Closure` in `Lib`, and visibility-only `pub` marks in
`ConcreteT1` (`leafHandshakeCode`, `leafBuilt`, `leafEndsShape`), `LeafClose` (`lcS0`,
`lcStepReach`, `lcStepsReach`, `lcStartEq`, `lcLeafNoResidual`, `lcNotUniversalHandshake`,
`lcNotUniversalBuilt`) and `PortR2` (`HypL3R`); no trusted file edited. Still open at the leaf:
unrestricted legacy `L3ModelL3` is not refuted (the missing piece is `Runs_B`-uninhabited for
singleton `ToyArgs`, where the fault-after-frame run fails `FairB`); arbitrary-program
`L3ModelL3R`, arbitrary-`K` `Keep_B`/`HasRes`, and the `L2Sim` bridge remain open. The 1694
batch (commit `4c6d887`) adds `P03Concrete.antt` (83: concrete P0 MIR `Program` `p0Program`
with exact denotation `pc_denotation`/`p0_enter_eq`; handled-continuation values
`pc_Cfinal_bool : pc_Cfinal (bool true) ≡ node fault` and `pc_Cfinal_ret0 : pc_Cfinal ret0v ≡
ret0`; formal blockers `p0_no_codeP0` and `p0_not_intoy_nil : (code) (Admitted) → Admitted []
→ InToyR p0Program code Admitted → ⊥`; new concrete non-vacuous `InToyR` inhabitant with
non-empty arguments `puInToy : InToyR puProgram puBody OneU8` (`OneU8 args = args ≡ (ret0v ∷
[])`), `puRequires : RequiresToyR OneU8 puInv`, `puResProof`, `pu_keep_R : (B : ℕ) → Keep_BR
OneU8 puProgram pu_zero_w K_toy B` via `PortR.has_res`, `puHasRes` via
`PortR.has_res_HasRes`) plus visibility-only `pub wrap` in `InToyFix` (62 declarations
unchanged) and `pub mod P03Concrete` in `Lib`. Finding: old `codeP0`–`codeP3` cannot get
concrete `InToyR` inhabitants — a concrete MIR `Statement.call` denotation continues with
`finish_with` (returns `ret0` for `u8`, `node fault` for ill-typed values), while
`ToyCodeW.tw_call`/`ToyCodeA.ta_call` only allow constant continuations `call_tree g args
(λ _. t)`; P0 is formally blocked (`p0_no_codeP0`/`p0_not_intoy_nil`), and P1–P3 blockers are
documented (handled-call obstruction; P2 recursion calls; P1 state-dependent `loop3`; P3
`choose (fin 1)` not producible by the MIR denotation). P0–P3 threshold realizations for
concrete programs remain unachieved; `pu_keep_R`/`puHasRes` are non-vacuous but their code is
trivial `ret0` and no concrete `Runs_B`/fair run for `puProgram` is supplied. No trusted file
edited.
The 1701 batch (commit `1270a29`) grows `ResourcesInst.antt` 17 → 24 with `P1_model` (all
`B ≥ 112`), `P2_model` (per-`x`, `x < 256`, `B ≥ 64 + (x + 1) * 32`), `P3_model` (all
`B ≥ 104`), and the four root rows `rowP0_model`–`rowP3_model` over `modelR`/`modelT`
(report [`research/modelp-2026-12-25.md`](research/modelp-2026-12-25.md)); all four P-code
tables now have concrete `ResProof`/`ResRow` instances over `modelR`/`modelT`. The 1734 batch (commit
`76e1a9f`) adds the new module `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`) and `pub mod H1Link` in `Lib` (27
re-exported modules; `Lib` is module 28): concrete carrier semantics `AllowHolds n g` on
`modelR.Carrier`, `AllowPossible n := Possible (Allow modelT n)`, `allow_possible : (n : ℕ) →
AllowPossible n` (from `model.1.2` via `fresh_supply_zero`/`split_supply`/`split_fresh`),
carrier-level moves `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/
`AllowHolds_spend_upd`, credit link `AllowCredit`/`AllowCredit_calls`/`AllowSound`/
`AllowSound_zero`/`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`,
missing-cell weakening `AllowPossible_drop`/`AllowPossible_drop_model`, and the `Saved`/
`CtxPossible` split/rejoin context invariant (`CtxPossible_allow`/`CtxPossible_nil`/
`CtxPossible_call`/`CtxPossible_return`/`model_ctx_nil`); still open: the cell-level iff
("`Allow modelT n` iff cells `0..n-1`") and semantic countermodel for the old restore
(blocked because `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/
`table_at` are private — exact needed trusted lemma in
[`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)), and concrete-state
`AllowSound` (specific carrier state `g`) threading (`StepMatchPossible`/`StepBMatchPossible`
are proved in `H1StepMatch.antt` 9; model-level `AllowSoundSt` is threaded through both by
`H1StepSound.antt` 2; the single-term route hit `ResourceLimit` at 18 and 20 GiB, the split
route is green; call/return semantics are checked as `CtxPossible_call`/`CtxPossible_return`).
No trusted file edited.
The 1735 batch (commit `b3d0f13`) makes `Toy.P2_universal` `pub` (one word in `Toy.antt`) and
grows `ResourcesInst.antt` 24 → 25 with
`P2_universal_model : (B : ℕ) → 8256 ≤ B → ResProof ⦃R = modelR⦄ modelT toy_w codeP2 K_toy
ToyArgs B` (`= P2_universal ⦃R = modelR⦄ modelT`), so universal P2 at 8256 is added as
`P2_universal_model` (`Toy.P2_universal` is now `pub`); no new module, no `Lib.antt` change,
no trusted file edited.
An [`artifact/`](artifact/) package skeleton (commit `9cc291f`: `verify.py`, `reproduce.ps1`,
`manifest.json`, `checksums.sha256`, README; never invokes `antt`; refreshed to 1545 in commit
`a43e8fd`, 129 checksum entries, and to the 1694/27 state in commit `9d71b1f`, 139 checksum
entries, `RESULT: PASS`, stage `M1-toy-partial-1694`; refreshed to 1701/27 in commit
`5e22a45` (`M1-toy-partial-1701`, 141 checksum entries, `RESULT: PASS`); refreshed to 1734/28
in commit `e212334` (`M1-toy-partial-1734`, 144 checksum entries, `RESULT: PASS`); refreshed
to 1803/31 in the 2026-12-26 first pass (`M1-toy-partial-1803`, 157 checksum entries,
`RESULT: PASS`), refreshed to 1806/32 in the 2026-12-26 second pass
(`M1-toy-partial-1806`, 160 checksum entries, `RESULT: PASS`), refreshed to 1833/38 in
the 2026-12-26 third pass (`M1-toy-partial-1833`, 175 checksum entries, `RESULT: PASS`), to
178 checksum entries with cert-checker 145 in the fourth pass (`061c136`), to 1851/39 in
the fifth pass (`M1-toy-partial-1851`, 1851 declarations / 39 modules including `TableWitness`
18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound`
2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 168 cert
tests, 183 checksum entries, `RESULT: PASS`), to 187 checksum entries with cert-checker
195 in the sixth pass (`M1-toy-partial-1851`, 195 cert tests, `RESULT: PASS`), to 190 checksum
entries with cert-checker 218 in the seventh pass (`M1-toy-partial-1851`, 218 cert tests,
`RESULT: PASS`), and to 193 checksum entries with cert-checker 248 in the eighth pass
(`M1-toy-partial-1851`, 248 cert tests, `RESULT: PASS`)), to 204 checksum entries with
cert-checker 268 in the ninth pass (`M1-toy-partial-1851`, 268 cert tests, `RESULT: PASS`), and
to 209 checksum entries with cert-checker 313 in the tenth pass (`M1-toy-partial-1876`, 1876
declarations / 40 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14,
`ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBridge` 5, `L2SimValidR` 1,
`L2SimValidRLeaf` 1 and `L2SimHalting` 17; 313 cert tests, `RESULT: PASS`), and to 213 checksum
entries with cert-checker 335 in the eleventh/twelfth pass (`M1-toy-partial-1885`, 1885
declarations / 40 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14,
`ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBridge` 5, `L2SimValidR` 1,
`L2SimValidRLeaf` 1 and `L2SimHalting` 17; 335 cert tests, `RESULT: PASS`; 212 before
`research/docs-1885-2026-12-27.md`), and to 218 checksum entries with cert-checker 348 in the
thirteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25,
`TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9,
`H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and
`L2SimHalting` 17; 348 cert tests, `RESULT: PASS`; 217 before
`research/docs-1887-2026-12-27.md`), and to 222 checksum entries with cert-checker 384 in the
fourteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25,
`TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9,
`H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and
`L2SimHalting` 17; zero warnings, peak 18431.8 MB; 384 cert tests, `RESULT: PASS`; 221 before
`research/docs-384-2026-12-27.md`), and to 224 checksum entries with cert-checker 392 in the
fifteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25,
`TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9,
`H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and
`L2SimHalting` 17; zero warnings, peak 18431.8 MB; 392 cert tests, `RESULT: PASS`; 223 before
`research/docs-392-2026-12-27.md`), and to 227 checksum entries with cert-checker 424 in the
sixteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25,
`TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9,
`H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and
`L2SimHalting` 17; zero warnings, peak 18431.8 MB; 424 cert tests, `RESULT: PASS`; 226 before
`research/docs-424-2026-12-27.md`)) landed alongside. Reports:
[`research/docs-1734-2026-12-25.md`](research/docs-1734-2026-12-25.md),
[`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md),
[`research/merge-round3-2026-12-24.md`](research/merge-round3-2026-12-24.md),
[`research/l3-2026-12-24.md`](research/l3-2026-12-24.md),
[`research/l2sim-2026-12-24.md`](research/l2sim-2026-12-24.md),
[`research/replay-2026-12-24.md`](research/replay-2026-12-24.md),
[`research/hasres-2026-12-24.md`](research/hasres-2026-12-24.md),
[`research/thm1-wire-2026-12-24.md`](research/thm1-wire-2026-12-24.md),
[`research/runtime-fixes-2026-12-24.md`](research/runtime-fixes-2026-12-24.md),
[`research/cert-checker-2026-12-24.md`](research/cert-checker-2026-12-24.md),
[`research/l2sim-inhabit-2026-12-24.md`](research/l2sim-inhabit-2026-12-24.md),
[`research/intoy-fix-2026-12-24.md`](research/intoy-fix-2026-12-24.md),
[`research/keepbe-2026-12-24.md`](research/keepbe-2026-12-24.md),
[`research/eval-harness-2026-12-24.md`](research/eval-harness-2026-12-24.md),
[`research/concrete-t1-2026-12-24.md`](research/concrete-t1-2026-12-24.md),
[`research/port-intoyr-2026-12-24.md`](research/port-intoyr-2026-12-24.md),
[`research/vacuity-audit-2026-12-24.md`](research/vacuity-audit-2026-12-24.md),
[`research/portr2-2026-12-24.md`](research/portr2-2026-12-24.md),
[`research/artifact-2026-12-24.md`](research/artifact-2026-12-24.md),
[`research/docs-1465-2026-12-24.md`](research/docs-1465-2026-12-24.md),
[`research/leaf-close-2026-12-24.md`](research/leaf-close-2026-12-24.md),
[`research/docs-1545-2026-12-25.md`](research/docs-1545-2026-12-25.md),
[`research/resources-instance-2026-12-25.md`](research/resources-instance-2026-12-25.md),
[`research/l3model-2026-12-25.md`](research/l3model-2026-12-25.md),
[`research/docs-cleanup-2026-12-25.md`](research/docs-cleanup-2026-12-25.md),
[`research/docs-1611-2026-12-25.md`](research/docs-1611-2026-12-25.md),
[`research/p03-intoyr-2026-12-25.md`](research/p03-intoyr-2026-12-25.md),
[`research/artifact-refresh-1611-2026-12-25.md`](research/artifact-refresh-1611-2026-12-25.md),
[`research/docs-1694-2026-12-25.md`](research/docs-1694-2026-12-25.md),
[`research/modelp-2026-12-25.md`](research/modelp-2026-12-25.md),
[`research/docs-1701-2026-12-25.md`](research/docs-1701-2026-12-25.md),
[`research/docs-1734-2026-12-25.md`](research/docs-1734-2026-12-25.md),
[`research/docs-1735-2026-12-25.md`](research/docs-1735-2026-12-25.md),
[`research/checker-hardening-2026-12-26.md`](research/checker-hardening-2026-12-26.md),
[`research/arbk-2026-12-26.md`](research/arbk-2026-12-26.md),
[`research/runtime-integration-2026-12-26.md`](research/runtime-integration-2026-12-26.md),
[`research/real-elf-2026-12-26.md`](research/real-elf-2026-12-26.md),
[`research/proof-closures-2026-12-26.md`](research/proof-closures-2026-12-26.md),
[`research/h1-step-sound-2026-12-26.md`](research/h1-step-sound-2026-12-26.md),
[`research/docs-1803-2026-12-26.md`](research/docs-1803-2026-12-26.md),
[`research/docs-1806-2026-12-26.md`](research/docs-1806-2026-12-26.md),
[`research/reskmodel-2026-12-26.md`](research/reskmodel-2026-12-26.md),
[`research/reskreplay-2026-12-26.md`](research/reskreplay-2026-12-26.md),
[`research/reskleaf-2026-12-26.md`](research/reskleaf-2026-12-26.md),
[`research/l2sim-generic-2026-12-26.md`](research/l2sim-generic-2026-12-26.md),
[`research/checker-rattleframe-2026-12-26.md`](research/checker-rattleframe-2026-12-26.md),
[`research/checker-analyzer-2026-12-26.md`](research/checker-analyzer-2026-12-26.md),
[`research/docs-1833-2026-12-26.md`](research/docs-1833-2026-12-26.md),
[`research/checker-restoreprov-2026-12-26.md`](research/checker-restoreprov-2026-12-26.md),
[`research/docs-145-2026-12-26.md`](research/docs-145-2026-12-26.md),
[`research/table-witness-2026-12-26.md`](research/table-witness-2026-12-26.md),
[`research/checker-crossbase-lea-2026-12-26.md`](research/checker-crossbase-lea-2026-12-26.md),
[`research/checker-pointerarith-2026-12-26.md`](research/checker-pointerarith-2026-12-26.md),
[`research/e11-tabletop-2026-12-26.md`](research/e11-tabletop-2026-12-26.md),
[`research/docs-195-2026-12-26.md`](research/docs-195-2026-12-26.md),
[`research/checker-rbpfallback-ops-2026-12-26.md`](research/checker-rbpfallback-ops-2026-12-26.md),
[`research/docs-218-2026-12-26.md`](research/docs-218-2026-12-26.md),
[`research/checker-leave-ripmem-2026-12-26.md`](research/checker-leave-ripmem-2026-12-26.md),
[`research/docs-248-2026-12-26.md`](research/docs-248-2026-12-26.md),
[`research/checker-tooling-elf-2026-12-27.md`](research/checker-tooling-elf-2026-12-27.md),
[`research/docs-268-2026-12-27.md`](research/docs-268-2026-12-27.md),
[`research/leafk-2026-12-27.md`](research/leafk-2026-12-27.md),
[`research/checker-widen-forms-2026-12-27.md`](research/checker-widen-forms-2026-12-27.md),
[`research/docs-1876-2026-12-27.md`](research/docs-1876-2026-12-27.md),
[`research/checker-forms-round2-2026-12-27.md`](research/checker-forms-round2-2026-12-27.md),
[`research/misc2-2026-12-27.md`](research/misc2-2026-12-27.md),
[`research/docs-1885-2026-12-27.md`](research/docs-1885-2026-12-27.md),
[`research/l2sim3-2026-12-27.md`](research/l2sim3-2026-12-27.md),
[`research/checker-hardening-round3-2026-12-27.md`](research/checker-hardening-round3-2026-12-27.md),
[`research/docs-1887-2026-12-27.md`](research/docs-1887-2026-12-27.md),
[`research/trim-imports-2026-12-27.md`](research/trim-imports-2026-12-27.md),
[`research/checker-index-constfold-2026-12-27.md`](research/checker-index-constfold-2026-12-27.md),
[`research/docs-384-2026-12-27.md`](research/docs-384-2026-12-27.md),
[`research/checker-const-index-2026-12-27.md`](research/checker-const-index-2026-12-27.md),
[`research/docs-392-2026-12-27.md`](research/docs-392-2026-12-27.md),
[`research/checker-const-prop-2026-12-27.md`](research/checker-const-prop-2026-12-27.md),
[`research/docs-424-2026-12-27.md`](research/docs-424-2026-12-27.md).

The 2026-12-26 fifth batch (commit `71713cc` on `d29e743` on `d60dad8`) advances the library
to **1851 declarations in 39 modules** by adding `TableWitness.antt` (18 declarations;
`pub mod TableWitness` in `Lib.antt`, 795 bytes / 43 lines / 38 exports): the concrete
`for_tables` reserve thread `twTablesSt`, actual `table_exhausts` step `twStep2 : StackStep
leafProgramT port_zero_w 64 (live twTablesSt worldEmpty) (StackState.halted (aborted
table_overflow) [])`, concrete `twRun : RunB leafProgramT port_zero_w 64 inv0`, `twRuns`,
`twEnds : Ends twRun (aborted table_overflow) []` and `twEndClause` for any `K` — a concrete
non-vacuous witness that `table_exhausts` is inhabited/reachable (generic table-overflow
inevitability/refutation not claimed; local tag lemmas because `ResK`'s
`ending_clause_tableK`/`may_end_as_tableK` remain private; no `Keep_BR`/Theorem1 statement
changed). It advances `prototype/cert-checker` 145 → **168 tests**
(`tests/test_lea_access_and_crossbase.py`, 23 cases; no existing test files changed): decoder
`base_reg`/`extra_writes` and access metadata for non-stack GPR memory forms, GPR-write
provenance invalidation, cross-base spilled restore slots canonicalized via the tracked
in-block rbp-rsp gap and exact static rsp drift, and `LeaStackAddr`-derived stack access
resolution. It refreshes the dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked;
`E7-SUITE` expected `Ran 168 tests, OK (exit 0)` and `n == 168`; results sha256
`824f6fc624b155f6199dd6918b767f3e414382987eae9e90363888b0ae6f3871`, manifest sha256
`52edc9ab9f93e7615cc74d261702dfc7905a8befef2603f0c14e0fcd09c65c13`). The artifact package is
refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39 modules, 168 cert tests,
183 checksum entries, `RESULT: PASS`; reports
[`research/table-witness-2026-12-26.md`](research/table-witness-2026-12-26.md),
[`research/checker-crossbase-lea-2026-12-26.md`](research/checker-crossbase-lea-2026-12-26.md),
[`research/docs-1851-2026-12-26.md`](research/docs-1851-2026-12-26.md)).

The 2026-12-26 sixth batch (commit `7826f32` on `a908441` on `71713cc`) leaves the library
unchanged at **1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances
`prototype/cert-checker` 168 → **195 tests** (`tests/test_pointer_arith.py`, 27 cases;
minimal frozen assertions updated in `tests/test_hardening.py` and
`tests/test_frame_restore_provenance.py`, method counts unchanged; `tests/test_certcheck.py`
unchanged): 64-bit `mov GPR,rbp` decodes as a `LeaStackAddr(base="rbp", imm=0)` copy origin
(32-bit/16-bit forms still `unsupported_operand`); `Instr` gains
`src_reg`/`arith_op`/`arith_imm`; provenance-preserving pointer arithmetic for provenance
registers (exact 64-bit `add/sub reg,imm` including accumulator `05`/`2D`, `lea reg,[reg+k]`,
`inc/dec reg`, pure 64-bit `mov reg2,reg` copies) feeds `LeaStackAddr`-derived accesses,
matched frame restores and spilled-slot origins; other writes/unknown arithmetic still
invalidate; rbp Top still rejects `fp_unknown`. It refreshes the dry-run eval outputs (125
rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expected `Ran 195 tests, OK (exit 0)` and
`n == 195`; results sha256
`818d170019e46e694030222a3915363ead2d2b9f895479963890c74d2174d12f`, manifest sha256
`7c99a8565d0ec9ac4e05d3974a22ed751dbc184291dbd20e767efe84ab16f332`). It adds
`research/checker-pointerarith-2026-12-26.md` and the documentary-only
`research/e11-tabletop-2026-12-26.md` (manual mapping of blocked `E11-TABLETOP` and
`E11-H-1`..`E11-H-10` to toy/prototype/doc evidence; not execution evidence, not a pass row;
`E11-TABLETOP` stays blocked; eval rows unchanged). The artifact package is refreshed to
1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39 modules, 195 cert tests, 187 checksum
entries, `RESULT: PASS`).

The 2026-12-26 seventh batch (commit `d5b4e30` on `ed3fd28` on `7826f32`) leaves the library
unchanged at **1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances
`prototype/cert-checker` 195 → **218 tests** (`tests/test_rbp_fallback_ops.py`, 23 cases; one
frozen assertion updated in `tests/test_pointer_arith.py` for the in-block `mov rbp,rsp` gap
fallback; `tests/test_certcheck.py` unchanged, sha256 `b7f8013c143d`): rbp-Top gap fallback in
checker+analyzer (`_rbp_gap_map` tracks the in-block gap `rbp - rsp`; when rbp is Top but the
gap is known, rbp-based `LeaStackAddr` accesses, direct rbp `StackOp`s, `call`/`jmp [rbp+disp]`,
probe-witness rbp touches, matched restores and rbp-slot spilled origins resolve via rsp depth
`eff = gap + disp`, with P2 window delta `-(gap + disp)`; unmatched rbp Top still rejects
`fp_unknown`), and decoder neutral codegen forms (`xchg` accumulator 90–97 with REX.B/66/REX.W
and `dest_reg`/`extra_writes` metadata, `98`/`99` cbw/cwde/cdqe and cwd/cdq/cqo GPR-write
metadata, `9F` lahf, `9B` wait; `66` allowed on 90–99; bare `F3 90` pause only, REX-prefixed
`F3 90` rejected; endbr64 and multi-byte nop covered by tests; `leave` and privileged/runtime
forms still rejected). It refreshes the dry-run eval outputs (125 rows = 69 pass / 0 fail / 56
blocked; `E7-SUITE` expected `Ran 218 tests, OK (exit 0)` and `n == 218`; results sha256
`d0ab4336d8e341740bb66d895350d925727d7a655b19688bdf601b7072ce799b`, manifest sha256
`bac868b68c80702fe12ea75a8de319dd14681c3a7b9dd1a3d700136830772d94`). Reports:
`research/checker-rbpfallback-ops-2026-12-26.md`, `research/docs-218-2026-12-26.md`. The
artifact package is refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39
modules, 218 cert tests, 190 checksum entries, `RESULT: PASS`).

The 2026-12-26 eighth batch (commit `7a793f8` on `25465b6` on `d5b4e30`) leaves the library
unchanged at **1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances
`prototype/cert-checker` 218 → **248 tests** (`tests/test_leave_ripmem.py`, 30 cases; two
frozen `leave` assertions replaced in `tests/test_certcheck.py` by `c8 00 00 00` enter and
`c2 08 00` ret imm16, hash now `1ea045d8b83cd208f405ee6c63d8cb1e26f129481fccb3108fd19e7beb486035`
vs old `b7f8013c143d38e963203f95a13c8db2feec0ca150d3228a8d949187a2e5e8d0`; one frozen `c9`
rejection entry in `tests/test_rbp_fallback_ops.py` replaced by `c8`, hash now
`f91d3265ab04385393ed135ca71b07237d592acc42dbeb274d90fdef4bd48e67`; new
`tests/test_leave_ripmem.py` hash
`d30005fb7bc0a36bf0b7fab85d880ffb1b31a2de31ad5ab551a2d06c52f7c1e5`). New rules: explicit
`Leave` class for `C9` with checker/analyzer transfer (`rsp := rbp; pop rbp`; under the
checker depth convention the new depth is `rbp_depth - 8`, rbp resets to Top; saved-rbp read
bound `rbp_hi + 8`; rbp-Top in-block gap fallback; non-singleton interval bounds; P2 window
drop accounting; P3 explicit probe requirement/synthesis via `_leave_drop_amount`);
RIP-relative/absolute non-branch memory metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`,
Neutral with width/read/write/dest/store; branch RIP handling unchanged); push r/m64 memory
(`FF /6`) and pop r/m64 register/memory (`8F /0`) forms with stack source/destination bounds,
red-zone, `fp_unknown` gap fallback, and spilled-restore matcher abort on memory pop.
Remaining gaps: `enter` (`C8`) and `ret imm16` rejected, privileged/runtime forms rejected,
indexed forms, non-exact/unknown pointer arithmetic, drift through unknown writes, crude
widening, no proved x86 checker. It refreshes the dry-run eval outputs (125 rows = 69 pass /
0 fail / 56 blocked; `E7-SUITE` expected `Ran 248 tests, OK (exit 0)` and `n == 248`;
`E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`f9a5cc9c0f4320290cd3331859fdc88d49f473d132ea48c2ec4b6d5675ee4c67`, manifest sha256
`39b1f977a5fb01361f6ab500d8a295fb4017e44177747054106e915d7250d3e3`). Reports:
`research/checker-leave-ripmem-2026-12-26.md`, `research/docs-248-2026-12-26.md`. The
artifact package is refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39
modules, 248 cert tests, 193 checksum entries, `RESULT: PASS`).

The 2026-12-27 ninth batch (commit `0034605` on `66ca182`) leaves the library unchanged at
**1851 declarations in 39 modules** (`TableWitness` 18 stays) and advances
`prototype/cert-checker` 248 → **268 tests** (all files new; no existing `certcheck/`
analyzer/decoder/checker file or `tests/test_certcheck.py` changed, sha256 stays
`1ea045d8b83c`): `certcheck/tooling.py` (strict `rq1-stack-cert-job/1` job parser, P2/P3
policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical
`rq1-stack-cert-manifest/1` sidecar with `parse_manifest_bytes`/`verify_manifest_bytes`),
`certcheck/emit_cli.py` (`python -m certcheck.emit_cli emit|verify|verify-manifest`), 20 new
tests in `tests/test_tooling.py`, and deterministic byte-built x86-64 ELF64 static PIE fixture
`tests/fixtures_elf/` (`rattle_shapes_pie.elf`, 16384 B, sha256
`76b8090cd7df3e821ed14ca4e013cd4a9ba7f8b944c5c0f5a7825729793e9471`; `rattle_pie.py`,
`build_fixtures.py`, `rattle_shapes_pie.plan.json`, `README.md` with 12 remaining
real-Rattle-ELF rejection points). It refreshes the dry-run eval outputs (125 rows = 69 pass /
0 fail / 56 blocked; `E7-SUITE` expected `Ran 268 tests, OK (exit 0)` and `n == 268`;
`E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`d60c1fe370518a2a7bb36cea41c84f5db07ececb36de8801abb1b228823c0134`, manifest sha256
`529ee2708d33badde9abcafd9fe9df745514d7478af7821354adaab8bfb39ff1`). Reports:
`research/checker-tooling-elf-2026-12-27.md`, `research/docs-268-2026-12-27.md`. The artifact
package is refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39 modules, 268
cert tests, 204 checksum entries, `RESULT: PASS`).

The 2026-12-27 tenth batch lands in two commits. `07276ef` (on `1737bfa` on `0034605`) advances
the library from 1851/39 to **1876 declarations in 40 modules** by adding `LeafK.antt` (25
declarations; `pub mod LeafK` in `Lib.antt`, 39 `pub mod` exports + `Lib` = 40 modules) with
visibility-only `pub` marks in `ResK` (`may_end_as_tableK`, `ending_clause_tableK`, 2) and
`TableWitness` (`twStarts`, `twRun`, `twFair`, `twRuns`, `twEnds`, 5; per-module counts
unchanged otherwise): `leafCoreK`, `leafWitnessRK`, `theorem1_leaf_K_core`,
`theorem1_leaf_unit_R_core`, `theorem1_leaf_toy_K_core`, `leafNoResidualK`,
`theorem1_leaf_K_closed` (closed leaf theorem for arbitrary `K` under `KZeroOK K` and
`K.total ≡ some A`); private `twToStepBE`/`twOldOf`/`twIsMoveBE`/`twFairBE`/`twOldStepBE`,
public `twRunBE`/`twRunsBE`/`twEndsBE` (embedding `TableWitness.twRun` into the extended
decorated machine); `twEndClauses_K` (`NoStackFaultBE × NoStackAbortBE × EndsAsK_E K twRunBE ×
EndsTotalE K twRunBE` for arbitrary `K` under `KZeroOK`), `tw_table_ends_K`, `tw_table_total_K`,
`tw_ends_table_K`, `tw_table_overflow_clause` (generic table-overflow ending clause for all
`K`), `tw_table_overflow_unit`/`tw_table_overflow_toy`, `twRun_keep_K`, and
`tw_table_total_unit`/`tw_table_total_toy`. Canonical wrapper check on `rattle-src`: exit 0,
40 modules / 1876 declarations admitted, 0 rejected, 0 holes, peak process/job **18431.3 MB**
at the 18.0 GB cap (report `research/leafk-2026-12-27.md`; docs pass `1737bfa`,
`research/docs-268-2026-12-27.md`).

`6bd11dd` (on `07276ef`) advances `prototype/cert-checker` 268 -> **313 tests** (+45 new tests
in `tests/test_widen_and_forms.py`; `tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): bounded threshold widening
in the analyzer (`WIDEN_AFTER = 64`, ladder `(64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24,
1<<32, MAX_PHI)`, per-component snapping, phase-2 post-fixpoint still sound; stable-depth loops
accepted, growing loops rejected); decoder forms `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe`
(`0F 38 F0/F1`), `crc32` (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`); indexed operand metadata
(`index_reg`/`scale`/`sib_base_reg`; `base_reg`/`mem_kind` shape preserved); shared-resolver
conservative rejections `indexed_stack_access` and `stack_ptr_escape` (new reject codes in
`errors.py`, 52 total); `enter`/`ret imm16` still `unsupported_instr` with exact reasons;
Rattle end-to-end fixtures (leave prologue/lea, spilled restore + push/pop r/m, jump table +
leave, matched `mov rsp,reg` restore). It refreshes the dry-run eval outputs (125 rows = 69 pass /
0 fail / 56 blocked; `E7-SUITE` expects `Ran 313 tests, OK (exit 0)` and `n == 313`; `E7-SUITE`
inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`579a57b4a344384909f2fdd3bda833bd6e1c7f0246bdc31fb4a367f50734ac9e`, manifest sha256
`b247fb14af1b7887ab4b77d43c07fc5d7c104f9c7e2876b8e49a6543f3f61bb5`, eval manifest.yaml sha256
`713c2c18d58ebe5c52704a4475912b0339af43265be98ef02181b428a85551ce`) and refreshes the artifact to
40 modules / 1876 declarations (`M1-toy-partial-1876`, 313 cert tests, 208 checksum entries before
this docs pass, `RESULT: PASS`; 209 after `research/docs-1876-2026-12-27.md`). Reports:
`research/checker-widen-forms-2026-12-27.md`, `research/docs-1876-2026-12-27.md`. No trusted file
edited.

The 2026-12-27 eleventh batch (`7dedf3f` on `522bc86` on `6bd11dd`) advances
`prototype/cert-checker` 313 -> **335 tests** (22 new tests in `tests/test_forms_round2.py`;
`tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; existing methods in
`tests/test_tooling.py` extended in place for the expanded fixture): the P2 window pass treats
`CallRel`/`CallInd` as a transient return-slot dip (at a call pc with incoming lowering `s`,
`call_peak = s + 8`, `delta = 0`, `out_s = s` propagated; `peak = max(out_s, call_peak)` checked
against `RESERVE` (`window_exceeded` above 4112) and `w_max` records `max(s, call_peak, out_s)`;
stable-depth loops with call now accept, straight-line consecutive calls no longer accumulate,
growing loops still reject as before); the decoder adds exact bare `0F AE E8/F0/F8`
lfence/mfence/sfence (`Neutral`, no GPR write, no memory operand, no legacy/REX prefix) and
`0F AE /7` clflush m8 (read-class `StackOp(base=rsp|rbp, disp, width=1, is_read=True)` for
stack bases, otherwise `_other_mem(..., width=1, is_read=True, is_write=False)` with
base/mem_rip/abs/index metadata so provenance, `indexed_stack_access`, `stack_ptr_escape`,
`fp_unknown` and `red_zone_call` rules apply; all other `0F AE` forms and `66 0F AE /7`
clflushopt/`66 0F AE /6` clwb reject `unsupported_instr`); the deterministic ELF fixture is
expanded to 11 certified functions mir 0..10 (8 `shld_shrd_forms` phi 40, 9
`movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 `call_loop` phi 32)
+ probes mir 11..16 (15 `indexed_stack_access_probe` at (15, 0x1709), 16
`stack_ptr_escape_probe` at (16, 0x1730), text span 0x800), fixture hashes elf sha256
`e6f8599166b12948337ab6d5c7865e01d5397bb9c7a0b9d119edfefc77a78e18` (16384 B), plan
`6ec9d87ad884f294b5a96b51b2b72b56ce444cac34943eebb5b2d92d1f6334d1`. Eval refresh: 125 rows =
69 pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 335 tests, OK (exit 0)` and `n == 335`;
`tests_sha256=1ea045d8b83c`; results sha256
`d0cf4677eff5a8c9c0e6edacbd59ff98ddf545ca53fb36cf37201ebefc8a7e74`, manifest sha256
`16b3cef06d95adc1b46094447025a94d0d7a1eb3e6455f7faa1c9dceddd51ba1`, manifest.yaml sha256
`53a99a24d4eb1681a63be3c8bb50622afdd71b8efd7f26e91ee99fa3d1e63e2c`. Reports:
`research/checker-forms-round2-2026-12-27.md`, `research/docs-1885-2026-12-27.md`.

The 2026-12-27 twelfth batch (`f529373` on `7dedf3f`) advances the library from 1876/40 to
**1885 declarations in 40 modules** with misc2 (+9 declarations in three existing modules; no
new module; `Lib.antt` unchanged; no visibility-only `pub` edits on existing definitions):
`Term.antt` 70 -> 75 (private `p2_fuel`, `p2_rec_fd`, `rootfuel_P2`, `run_terminates_P2`,
`ends_exists_P2`; `rootfuel_P2 : (B : ℕ) (hB : 8256 ≤ B) → RootFuel (toy_w) (codeP2) (K_toy) B
ToyArgs (P2_universal T B hB)`, completing the P0–P3 `RootFuel` family; `Term.antt` adds `◌*◌`
to the `Prim.Native.Nat` use line and `P2_universal` to the `RattleStack.Toy` use line);
`L3Closure.antt` 49 -> 52 (all `abbrev pub` top-level: `l3cMeetsClaim_gen : (p : Program)
(main : FunctionId) (B : ℕ) (exec : Exec) → Handshake_code exec B → NoResidualAbort K_toy p →
((o : Outcome) (tr : List Event) → MayEnd p (main_call main) o tr → (o ≡ returned ret0v) × (tr ≡
[])) → MeetsClaim_φ p main K_toy B exec`; `l3cMeetsClaim_no_residual : MeetsClaim_φ p main K B
exec → NoResidualAbort K p`; `l3cMeetsClaim_ends : MeetsClaim_φ p main K B exec → (o : Outcome)
(tr : List Event) → MayEnd p (main_call main) o tr → MayEndAs K o tr`); `H1Link.antt` 33 -> 34
(`abbrev pub AllowSoundSt_used : {B : ℕ} → {st st' : StackThread} → st.used ≡ st'.used →
AllowSoundSt B st → AllowSoundSt B st'`). Failed/reverted routes: the two-declaration H1Link
batch (`AllowSoundSt_used` + `AllowSoundSt_of_credit`) hit `memory allocation of 41664 bytes
failed` at 18431.9 MB; single `AllowSoundSt_of_credit` hit `memory allocation of 22528 bytes
failed` at 18431.5 MB and was reverted (exact blocked type: `abbrev pub AllowSoundSt_of_credit :
{B used n : ℕ} → {st : StackThread} → st.used ≡ used → used + n ≡ B → AllowPossible n →
AllowSoundSt B st`); kept `AllowSoundSt_used` alone. Canonical wrapper check on `rattle-src`:
exit 0, 40 modules / 1885 declarations admitted, 0 rejected, 0 holes, peak process/job **18431.3
MB** at the 18.0 GB cap (misc2 work-tree log 18431.5 MB). Report `research/misc2-2026-12-27.md`;
docs pass `research/docs-1885-2026-12-27.md`. The artifact package is refreshed to 40 modules /
1885 declarations (`M1-toy-partial-1885`, 335 cert tests, 212 checksum entries before this docs
pass, 213 after `research/docs-1885-2026-12-27.md`, `RESULT: PASS`). No trusted file edited.

The 2026-12-27 thirteenth batch lands in two commits: `ca72f75` (on `518c805` docs-1885 on
`f529373`) adds the new module `L2SimBudget.antt` (2 declarations: `callFitsState_brMirCallsStep`
— the canonical scheduled call step `brMirCallsStep` satisfies `CallFitsState w B (live st world)`
× `NotStackExhaustStep` under `st.used + w callee.id ≤ B` — and `runB_step_match` — single-step
`RunB` correspondence `MatchPossible T w code B (r.state t) ms → MatchPossible T w code B
(r.state (suc t)) (stepB_match_enter T {p = p} henter (r.step t) ms)` inside `mod _ ⦃R :
Resources⦄ (T : Table ℕ) where`, section args `⦃R⦄ (T)`), adds `pub mod L2SimBudget` to
`Lib.antt` (between `pub mod L2SimBridge` and `pub mod L2SimHalting`; now 40 `pub mod` exports +
`Lib` = 41 modules) and marks existing `L2SimBridge.brMirCallsStep` visibility-only `pub`
(`abbrev` → `abbrev pub`; 5 declarations unchanged), reaching **1887 declarations in 41
modules**. Canonical wrapper check on `rattle-src`: exit 0, 41 modules / 1887 declarations
admitted, 0 rejected, 0 holes, 229 dependency modules, peak process/job **18431.3 MB** at the
18.0 GB cap. Blocked/reverted routes at the cap (recorded in `research/l2sim3-2026-12-27.md`):
15-clause concrete-source `cdStepLeLive` (`memory allocation of 1408 bytes failed`, peak
18432.0 MB); 14-clause `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset (`memory
allocation of 45056 bytes failed`, 18431.5 MB); concrete `flatCallBudget_callRun` (`memory
allocation of 22528 bytes failed`, 18431.6 MB); `flatCallBudget_of_succ` with `Check` pub
marks (`memory allocation of 22528 bytes failed`, 18431.5 MB); general `FlatCallBudget`/
`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and `StackMachine.project_step`
pub mark remain open. Report `research/l2sim3-2026-12-27.md` (its work-tree snapshot was 40/1876
+ 2 = 41/1878 declarations; the merged library is 41 modules / **1887** declarations because
misc2's +9 landed in between). `aa661f6` (on `ca72f75`) advances `prototype/cert-checker` 335 ->
**348 tests** (+13 new tests in `tests/test_hardening_round3.py`; `certcheck/` untouched;
`tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): fixed-seed deterministic
differential tests (structured 160 + unstructured 100 + 20 single-bit mutants: no crashes,
analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs
re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted
out-of-frame cases, 30 random large negative-disp samples, above-entry store and
red-zone-with-call rejects); CODES audit 52/52 frozen codes have literal raise sites, 0
dead/reserved (`decode`/`unsupported_operand` DecodeError-only, runtime-asserted to reach
analyzer failure/checker verdicts; analyzer-only classes pinned: `elf`, `interval`, `probe`,
`root`, `unsupported_dynamic`, `unsupported_indirect`); CLI/manifest round trip (manifest+cert
byte determinism across two CLI emits for both policies on the 11-function fixture, manifest ids
0..10, sha bindings, single-byte raw tamper of cert, manifest, ELF detected via
verify/verify-manifest). No bugs found. It refreshes the dry-run eval outputs (125 rows = 69
pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 348 tests, OK (exit 0)` and `n == 348`;
`E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`d64c875bac9e7c2411216b51b581f784a5fe8f5b7a908c13e080edcd8f8a8708`, manifest sha256
`620117f5e096c24bfd1ad0dbec418ac7db02d712045dce9d1d3f12ec7eca20ae`, eval manifest.yaml sha256
`bb4c3c83086b0224f24f6221174e885504aa94adf4f27697a8eb28a982583049`) and refreshes the artifact
to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 348 cert tests, 217 checksum entries
before this docs pass, 218 after `research/docs-1887-2026-12-27.md`, `RESULT: PASS`). Reports:
`research/l2sim3-2026-12-27.md`, `research/checker-hardening-round3-2026-12-27.md`,
`research/docs-1887-2026-12-27.md`. No trusted file edited.

The 2026-12-27 fourteenth batch adds two commits on top of `a1679d9` (docs-1887):
`2f972ab` trims **890 wrapper-reported unused import names across 29 `logic/stack/src/*.antt`
files** (header `use` lines only; 0 declaration changes; `Lib.antt` untouched; per-module
counts unchanged, still 41 modules / 1887 declarations) and the canonical wrapper check on
`rattle-src` is exit 0, 41 modules / 1887 declarations admitted, 0 rejected, 0 holes, 229
dependency modules, **0 warnings** (previously unused-import only), peak process/job
**18431.8 MB** at the 18.0 GB cap. No memory headroom was recovered (trim1 work-tree peak
18431.9 MB vs baseline 18431.5 MB; canonical 18431.8 MB), so the cap-blocked L2Sim
call-budget route was not attempted and stays blocked: `flatCallBudget_callRun` (22528 B at
18431.6 MB), `flatCallBudget_of_succ` with `Check` pub marks (22528 B at 18431.5 MB),
`cdStepLeLive` (1408 B at 18432.0 MB), `cdStepLe`/`cdMoveLe` and the 8-declaration helper
subset (45056 B at 18431.5 MB); general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation,
`CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark remain open; misc2
reverted `AllowSoundSt_of_credit` at 18431.5–18431.9 MB and l2sim3 reverted routes at
18431.6–18432.0 MB (report `research/trim-imports-2026-12-27.md`). `01c2527` (on `2f972ab`)
advances `prototype/cert-checker` 348 → **384 tests** (+36 new tests in
`tests/test_index_constfold.py`; `tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): round 4 constant-index
folding — `certcheck/decode.py` adds `Instr.const_imm` for full-width `B8`/`C7` reg-immediate
moves; `certcheck/checker.py` adds `_s64` and intra-block `consts` state in
`_resolve_lea_accesses` (kill on any write to the GPR/partial write, clear at branch
targets/calls/jumps/rets/leave), folding constant `c * scale` into exact stack displacement
via `_check_access(depth_shift=...)` and folded Push/Pop bounds (pop uses post-pop rsp);
`certcheck/analyzer.py` adds folded Push/Pop phase-3 validation with pop post-pop rsp
semantics; non-constant index still rejects `indexed_stack_access`; existing 348 tests stay
green; limits: only full-width immediate movs tracked per straight-line segment (no
copy/arith/xor-zero propagation), no-base SIB `[index*scale+disp]` not folded, folded
spilled-slot restores not recognized (`unsupported_dynamic`), far offsets >= 2^63 behave like
directly encoded far offsets. It refreshes the dry-run eval outputs (125 rows = 69 pass / 0
fail / 56 blocked; `E7-SUITE` expects `Ran 384 tests, OK (exit 0)` and `n == 384`;
`E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`27f1b9430674c8319618b09e227ffe91c6565c98295c02e324d72f55e611b752`, manifest sha256
`bcba6f556504c7ed7c6b17da8c5ee2620f1b99745a9aabfbbefe1bd7dbc0f997`, eval manifest.yaml sha256
`8ef1c03470f9790d56bf74a47f01408610c71fed310ea53b5bbb6fe1cdcf7332`) and refreshes the artifact
to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 384 cert tests, 221 checksum entries
before this docs pass, 222 after `research/docs-384-2026-12-27.md`, `RESULT: PASS`). Reports:
`research/trim-imports-2026-12-27.md`, `research/checker-index-constfold-2026-12-27.md`,
`research/docs-384-2026-12-27.md`. No trusted file edited.

The 2026-12-27 fifteenth batch adds `4b4db4f` on top of `7a89308` (docs-384) on `01c2527`:
library unchanged at **1887 declarations in 41 modules** at `2f972ab` (0 warnings, peak
18431.8 MB; no memory headroom recovered, so the cap-blocked L2Sim call-budget route stays
blocked: `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`,
`cdStepLe`/`cdMoveLe` and the 8-declaration helper subset; general `FlatCallBudget`/
`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and
`StackMachine.project_step` pub mark remain open); `4b4db4f` advances `prototype/cert-checker`
384 → **392 tests** (+8 new tests: 7 in `tests/test_index_constfold.py`
`TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`
`test_fixture_const_index_fold_function`; `tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): 32-bit `B8`/`C7`
zero-extended and REX.W `C7` sign-extended `Instr.const_imm` were already tracked in
`certcheck/decode.py`; new tests pin folds, high-bit zero-extension store rejecting
`access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64 (`frame_bound` 63 rejects),
partial/copy writes still killing and rejecting `indexed_stack_access`; no-base SIB
`[index*scale+disp]` constant/no-provenance index stays ordinary non-stack with
escape-store/read tracking preserved, provenance index still rejects `indexed_stack_access`,
storing a stack pointer through a constant-index no-base SIB still arms `stack_ptr_escape`,
`certcheck/checker.py` docstring-only; deterministic ELF fixture expanded to **12 certified
functions mir 0..11** (new 11 `const_index_fold` @0x1640 phi 80: `mov edx,2` + folded
`mov rcx,[rax+rdx*8]`, disp -0x10, access depth 72, read bound 80) + probes mir 12..18 (new
18 `killed_const_index_probe` @0x1740 rejecting `indexed_stack_access` at 0x1750; extras
renumbered 12..17), `TEXT_SPAN` stays 0x800, elf sha256
`48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c` (16384 B), plan sha256
`bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0` (1681 B, 12 functions);
`tests/test_tooling.py` and `tests/test_hardening_round3.py` expectations updated (manifest
ids `range(11)` -> `range(12)`); remaining limits: constants only from full-width immediate
movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB
never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, far offsets
>= 2^63 like directly encoded far offsets. It refreshes the dry-run eval outputs (125 rows =
69 pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 392 tests, OK (exit 0)` and
`n == 392`; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`df41e8282e94fb013e81a6b0fcb6a9b45e19c7a48818913c91852e3f80af4b17`, manifest sha256
`17361a333f74a34f709a2d631262f6af14fd572cf96dc85bfc5e81dcd33766f5`, eval manifest.yaml sha256
`3736da83e047ebeacb18a36d4ae7880969e404fbeb94ec7cafa5a6cedc7159d9`) and refreshes the
artifact to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 392 cert tests, 223
checksum entries before this docs pass, 224 after `research/docs-392-2026-12-27.md`,
`RESULT: PASS`). Reports: `research/checker-const-index-2026-12-27.md`,
`research/docs-392-2026-12-27.md`. No trusted file edited.

The 2026-12-27 sixteenth batch adds `64e5b2a` on top of `4b4db4f`: library unchanged at **1887
declarations in 41 modules** at `2f972ab` (zero warnings, peak 18431.8 MB at the 18.0 GB cap;
trim removed 890 unused import names across 29 files, `use` lines only, 0 declaration changes;
no memory headroom recovered, so the cap-blocked L2Sim call-budget route stays blocked:
`flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe` and
the 8-declaration helper subset; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation,
`CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark remain open). `64e5b2a`
advances `prototype/cert-checker` 392 -> **424 tests** (+32 new tests in
`tests/test_index_constprop.py`: decode const_op metadata 3, copy propagation 5, zero idiom 3,
arithmetic propagation 7, shift propagation 4, kills/partial writes 4, loop/control flow 3,
propagation end-to-end 3; `tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): round 6 sound
intra-block constant propagation — `certcheck/decode.py` gains additive defaulted `Instr`
fields `const_op`/`const_src`/`const_width`/`const_arg` on pure register `Neutral` forms
(non-rsp/rbp dest, 32/64-bit, no extra reads/writes): reg-reg mov `89`/`8B` w=4/8 (`"mov"`
copy; 64-bit `src_reg` provenance unchanged, 32-bit copies carry `const_width=4`); `xor`/`sub`
same-reg zero idiom `28`/`29`/`30`/`31` mod=3 dest==src (`"zero"`); add/sub imm `81`/`83`
reg,imm and accumulator `05`/`2D` w=4/8 (`"add"`/`"sub"` with signed imm8/imm32; 64-bit keeps
`arith_op`/`arith_imm`, 32-bit gets `const_op` only); `FF /0 /1` inc/dec reg; `C1 /4 /5` shl/shr
imm8 and `D1 /4 /5` by-1 w=4/8 only (byte/word/by-CL/sal/sar/rotate kill only); existing
`const_imm` handling unchanged. `certcheck/checker.py` adds the single shared helper
`_const_result(ins, consts)` computing the exact unsigned 64-bit result (mov copy mask; zero
0; add/sub/inc/dec accepted only if `0 <= result <= mask`; shl only if `count < 8*width` and no
shifted-out bits; shr exact; counts `>= width` unknown; overflow/underflow/wrap drop to
unknown), computed before the `_written_gprs(ins)` kill loop in `_resolve_lea_accesses` (then
`const_imm` or `new_const` sets the dest); branch-target/call/jump/ret/leave clears and
partial/unknown write kills unchanged; `certcheck/analyzer.py` docstring-only (shared
resolver). `tests/test_index_constfold.py` updates 3 stale no-propagation expectations to
non-propagated killers (`4883e201` and, `48f7da` neg, `4883ca01` or; case count unchanged at
43); no ELF fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256
`48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`, plan sha256
`bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`); remaining limits:
straight-line only; no memory/lea/multi-register (except same-reg zero idiom) propagation;
wrap-exact add/sub and hardware shift-count masking conservatively unknown; no-base SIB never
stack-folded; folded spilled-slot restores still `unsupported_dynamic`. It refreshes the
dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 424
tests, OK (exit 0)` and `n == 424`; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`;
results sha256 `50f1b276739f54403a5611e27e263441d9c2eb5534a675099b54d76929762f54`, manifest
sha256 `8e819e1d1618c9b7fde77e40a2c700c944ddae589ecfc07de7e3d3a7aa13cf20`, eval manifest.yaml
sha256 `6e66b924b46c521b9a7f2cd4f661e0dc9926f99090ba3158b131261c060be6b7`) and refreshes the
artifact to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 424 cert tests, 226 checksum
entries before this docs pass, 227 after `research/docs-424-2026-12-27.md`, `RESULT: PASS`).
Reports: `research/checker-const-prop-2026-12-27.md`,
`research/docs-424-2026-12-27.md`. No trusted file edited.

The 2026-12-26 fourth batch (commit `061c136` on `9b2bfae` on `ff924d5`) leaves the library
unchanged at **1833 declarations in 38 modules** and advances `prototype/cert-checker`
125 → **145 tests** (`tests/test_frame_restore_provenance.py` 20 cases plus two updated
frozen assertions in `tests/test_certcheck.py`/`tests/test_hardening.py`): decoder 64-bit
`mov GPR,rsp` decodes as `LeaStackAddr(base="rsp", imm=0, dest_reg=GPR)` (32-bit
`mov GPR,esp` still `unsupported_operand`; pure stack loads record `StackOp.dest_reg`),
checker spilled stack-pointer restore provenance (`mov [slot],reg ... mov reg,[same slot]
... mov rsp,reg` on a straight-line segment within the 64-instruction lookback with exact
static rsp drift and strict rejects), and targeted rbp fallbacks (`mov rsp,rbp` from
`mov rbp,rsp`; `lea rsp,[rbp+disp]` from in-block `lea rbp,[rsp+d]`/`mov rbp,rsp` when rbp
Top, shared by checker and analyzer). It refreshes the dry-run eval outputs (125 rows =
69 pass / 0 fail / 56 blocked; `E7-SUITE` expected `Ran 145 tests, OK (exit 0)` and
`n == 145`; results sha256
`e2057567c5880874c4267aebbb61788aeb5613589b97e2604018e97851d49ba4`, manifest sha256
`1fb8c356a2f616d398f396138a17d25238bfc3af8d18c4b33c48ee26bbcddc47`). The artifact package is
refreshed to 1833/38 (`M1-toy-partial-1833`, 145 cert tests, 178 checksum entries,
`RESULT: PASS`; reports
[`research/checker-restoreprov-2026-12-26.md`](research/checker-restoreprov-2026-12-26.md),
[`research/docs-145-2026-12-26.md`](research/docs-145-2026-12-26.md)).

The 2026-12-26 third batch (library commit `ff924d5`) adds six new modules:
`ResKModel.antt` (14: `K_unit`/`k_unit_KZeroOK`, `has_res_K_model`, `HasResR_unit_model`,
`leaf_keep_unit_model`, `leaf_keep_tables_unit_model`, `has_resR_toy_model`,
`leaf_keep_tables_R_model`, `pu_keep_R_model`, `puHasRes_model`, four `modelT` threshold
negatives), `ResKReplay.antt` (5: old-step arbitrary-`K` `Keep_BE_R_old`,
`has_res_old_BE_K`, `has_res_K_old_BE`, `replay_has_res_K_R`, `replay_has_res_fair_K_R`;
old-step `RunBE` only, arbitrary `Keep_BE_R` stays false), `ResKLeaf.antt` (1:
`lcLeafReplay_unit` for `K_unit`), `L2SimBridge.antt` (5: `FlatCallBudget`/
`FlatCallBudgetIndirect`, `brMirCallsStep`, `flat_run_call_fits`/`flat_run_indirect_call_fits`
under explicit flat call-budget guards; guard derivation from a run reverted at the 18 GiB
cap), `L2SimBudget.antt` (2 at `ca72f75`: `callFitsState_brMirCallsStep` and `runB_step_match`;
`L2SimBridge.brMirCallsStep` `pub`; new module `pub mod L2SimBudget` in `Lib.antt`, 40 `pub mod`
exports + `Lib` = 41 modules), `L2SimValidR.antt` (1: `valid_sound_to_no_stack_fault_R`, `InToyR` B4 port) and
`L2SimValidRLeaf.antt` (1: `leaf_valid_sound_to_no_stack_fault_R`), with visibility-only `pub`
marks in `ResK`/`P03Concrete`/`Toy`/`PortR2`/`LeafClose` and six `pub mod` lines in `Lib.antt`
(774 bytes / 42 lines / 37 `pub mod` exports; 37 + `Lib` = 38 modules), reaching **1833
declarations in 38 modules**. The same commit hardens `prototype/cert-checker` 97 → **125
tests** (`tests/test_rattle_frame.py` 16 cases, `tests/test_analyzer_jumptable_probes.py` 12
cases, updated frozen assertions: Rattle frame shape `LeaStackAddr`/non-VEX `movaps`/
above-entry callee-saved frame saves/protected return slot `[0,8)`/matched `mov rsp,reg`
restores/analyzer rbp intervals, analyzer intra-function jump-table CFG edges for resolved
`jmp [rip+slot]` read-only slots, explicit probe witnesses for matched restore drops
>= 4096; `ud2`/`syscall` explicit runtime-only rejections) and refreshes the dry-run eval
outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` 125; results sha256
`febaa63b133f37ca1f568fd1188230c163978ddf38c17d4095133900785f3f0f`, manifest sha256
`ac09c46cea1294e7b660a78c53f903c6a760f1cd4d307d70f3f970461cd1158a`). The artifact package is
refreshed to 1833/38 (`M1-toy-partial-1833`, 175 checksum entries, `RESULT: PASS`; report
[`research/docs-1833-2026-12-26.md`](research/docs-1833-2026-12-26.md)).

The 2026-12-26 first two batches add `ResK.antt` (43: `KZeroOK`, `resproof_ignore_K`, generic
`has_res_K`/`HasResR_K`/`has_res_HasRes_K`, concrete zero-weight leaf run `zRun`/`zRuns`/
`zEnds`, and `hasresR_leaf_K_bad_false` refuting unrestricted arbitrary-K `HasResR` at the
leaf), `H1StepMatch.antt` (8 → 9: seven per-constructor lemmas + `StepMatchPossible` wrapper
preserving `MatchPossible` under `step_match_enter`, then `StepBMatchPossible` at `fa9c8f9`
for actual and stutter), `H1StepSound.antt` (2, new module at `fa9c8f9`:
`stepMatch_AllowSoundSt`/`stepBMatch_AllowSoundSt` threading model-level `AllowSoundSt`
through live-to-live `StepMatchPossible`/`StepBMatchPossible` steps), and `L2SimHalting.antt`
(17: non-degenerate `l2simHalting` over halting `leafRun`/`callRun`, `l2simHaltingNoStackFault`,
root-call `valid_phi_leaf_call_fits`, `haltingClosure`), with visibility-only `pub` marks in
`Check`/`ConcreteT1`/`L2SimInhabit` and `pub mod` lines in `Lib`, reaching **1806
declarations in 32 modules** (commits `90bc832`/`394d91a`/`fa9c8f9`; reports
[`research/arbk-2026-12-26.md`](research/arbk-2026-12-26.md),
[`research/proof-closures-2026-12-26.md`](research/proof-closures-2026-12-26.md),
[`research/h1-step-sound-2026-12-26.md`](research/h1-step-sound-2026-12-26.md)).
`e36a3c4` hardens `prototype/cert-checker` to **97/97 tests** (decoder forms, P2 window in
claim/explicit, dynamic-edge tests, synthesized realistic PIE/backend-shaped ELF fixtures)
and refreshes the dry-run eval outputs (125 rows: 69 pass, 0 fail, 56 blocked; new results
sha256 `3b70664a...`, manifest `1b4d8bd7...`; report
[`research/checker-hardening-2026-12-26.md`](research/checker-hardening-2026-12-26.md)).
`research/runtime-integration-2026-12-26.md` records the full 33-file runtime patch on fresh
`work-runtime2` (plus 5 comment-only markers; unbuilt/unproved; new blockers: missing
exit-125 `Prepares` case in `compiler/backend/refinement/threads/src/Start.antt` and missing
`TheConstants` listing copy in `bootstrap/mounts/generate.sh`; **do not merge yet**).
`research/real-elf-2026-12-26.md` records that no genuine x86-64 ELF was produced (no
prebuilt Rattle/stage0 artifact; host lacks Linux toolchain; debug `antt.exe` exceeds the
12 GiB cap even for `RattleReference.Prelude`/`std.Path`; x86-model extracted and mounts
ported to Python in `work-elf`); eval unchanged (125 = 69/0/56), zero blocked rows are
blocked solely on an ELF, and P3.5 remains blocked. The artifact package was refreshed to
1806/32 (`M1-toy-partial-1806`, 160 checksum entries, `RESULT: PASS`; report
[`research/docs-1806-2026-12-26.md`](research/docs-1806-2026-12-26.md); first pass
[`research/docs-1803-2026-12-26.md`](research/docs-1803-2026-12-26.md)) and then to 1833/38
in the third pass (`M1-toy-partial-1833`, 175 checksum entries, `RESULT: PASS`;
[`research/docs-1833-2026-12-26.md`](research/docs-1833-2026-12-26.md)).

Criteria **1 and 4 are green** in the admitted library: `project_step`, `project_run` (local
`ErasedRun` shape), the Valid-level branch-jump rejection and positive probed-`sub` `Valid`
fixture are proved; the `InToy` / `ResMatch` / `step_match` / `run_match` / no-fault layer,
the L2 additions (frame-relative page coverage, `valid_sound_strong`, faulted-run
counterexample, bridge interface lemmas) and `L2Sim` (absolute-page `PageGapsOK`/
`pages_covered_abs`, `PhiAgree`, `L2Sim`, `ValidNoCallFault`, `valid_sound_to_no_stack_fault`
conditional on `L2Sim`, path-level `probe_sequence_run`) are checked. `Replay.antt` adds the
extended decorated repertoire (`StackStepE` with `performs`/`violates`/`calls_platform`/
`misuses_platform`/`cleans_up`/`wakes_up`/`exhausts_any`) and the MIR→decorated
`replay_step`/`replay_run` (conditional on `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/
`FairMIR`). Criterion 2 is largely green: `ResProof` is indexed by an argument predicate
`Admitted` and stores a row for every admitted argument list; P0/P1/P3 positives are
universal over `ToyArgs`; P2 has the per-`x` form and a universal positive at `B ≥ 8256`,
with `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B`; stored negatives `no_P0_at_64`,
`no_P2_at_96`, `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96` are checked;
`GapsOK` requires strict increase (`no_gaps_desc`). The `Allow`/H1 guard is the merged
ghost-cell pile: `allow_spend` weakens a pile of whole cells without `Ghost.change`, and
`d_call.spend` (split form) is consumed by `step_match_enter`/`ResCtx`; `ResourcesInst.antt`
(24, commit `1270a29` on top of `30e077f`) closes the audit residual "no semantic
`Resources`/`Table` model instance is constructed" by building concrete closed `modelR :
Resources` and `modelT : Table
ℕ` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`, instantiating
`Allow`/`allow_spend`/`allow_split`/`allow_rejoin`, `res_ret_model`,
`P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`,
`leaf_keep_R_model : Keep_BR PortNilArgs leafProgram port_zero_w K_toy 64` and `has_res_model`
(`HasRes ⦃R = modelR⦄ modelT ...`); `H1Link.antt` (34 at `f529373`; 33 at commit `76e1a9f`; adds `AllowSoundSt_used`) adds the concrete
carrier semantics `AllowHolds n g` (`modelR.Carrier`), `AllowPossible n := Possible (Allow
modelT n)`, `allow_possible : (n : ℕ) → AllowPossible n`, the carrier moves
`AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`, the
credit link `AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/
`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound` (from a `LiveMatch` carrying
`LivePossible` to `AllowSoundSt B st = (n : ℕ) × (st.used + n ≡ B) × AllowPossible n`), and the
`Saved`/`CtxPossible` split/rejoin invariant (`CtxPossible_nil`/`CtxPossible_call`/
`CtxPossible_return`/`CtxPossible_allow`/`model_ctx_nil`); the remaining H1 caveats are the
cell-level iff/countermodel (no theorem says `Allow modelT n` iff cells `0..n-1` or refutes
the old restore at the carrier level, because `RattleSep.Proofs.Model` exports only
`build_model`; carrier cells/`holds`/`table_at` are private — exact needed trusted lemma in
[`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)) and the
all-constructor `step_match_enter` wrapper theorem (`StepMatchPossible` and
`StepBMatchPossible` are now proved in `H1StepMatch.antt` 9, and model-level `AllowSoundSt`
is threaded through both by `H1StepSound.antt` 2; the single-term route hit the kernel
`ResourceLimit` unfolding `each_below` at 18 and 20 GiB; the call/return semantics are checked
as `CtxPossible_call`/`CtxPossible_return`); universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`). Kill-gate item 3 is proved **for `K_toy` under
the repaired `InToyR`**: `PortR.antt` (171) proves
`has_res : InToyR p code Admitted → ResProof T w code K_toy Admitted B → Keep_BR Admitted p w
K_toy B` and `has_res_HasRes`, with wrapper-aware `ToyResR`/`ResMatchR`/`ResCtxR`/`LiveMatchR`/
`MatchStateR`, `step_match`/`stepB_match`/`run_match`, `root_lm`/`init_match`/`starts_match`,
`no_calls_fault`/`no_stack_fault`/`no_stack_abort`/`keep_no_faults`/`has_res_no_faults`,
`theightR`/`step_toy_enter`/`run_terminates_toy2` (no `RootFuel`), `ending_toy`, and concrete
non-vacuous leaf instances `leaf_keep_R : (B) → Keep_BR PortNilArgs leafProgram port_zero_w
K_toy B` and `leaf_keep_tables_R` for `leafProgramT` (`leafInvR`/`leafRequiresR`). `PortR2.antt`
(124, commit `1f3068e`) ports the old-only replay / `Keep_BE` / fairness / Theorem 1 wiring to
`InToyR`: `ToyCallersR`/`ToyThreadR`/`ToyStateInvR`, `toy_step_inv_R`/`toy_inv_start_R`/
`toy_run_inv_R`/`toy_run_old_R`/`toy_no_spawn_R`; `ToyOldStep` with `replay_step_R` replaying a
`for_tables` exhaust as the old decorated `table_exhausts` step (so every replayed step is
`OldStepBE`), and the literal `OldMIRStep` corollary `toy_step_old_MIR_R`/`toy_run_old_MIR_R`
under `¬ TableExhaustStep`; `replay_run_res_R`/`replay_has_res_R` (no old-only premise, no
`CallFitsRun`, no `NoSpawnStep`), `has_res_old_keep_BE_R`, `replay_has_res_fair_R`, the fairness
bridge `runOfR`/`fair_to_fairMIR_R`/`fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/
`fair_to_fairBE_may_block_R`, and `keep_BE_R_false`; `T1HypR`/`T1HypR_toy`/`T1CoreR`/
`T1HypR_close`/`T1GuaranteeR`/`T1ConclusionR`, `theorem1_restricted_R`/
`theorem1_restricted_closed_R`/`theorem1_at_witness_R`/`theorem1_at_witness_core_R`/
`theorem1_at_witness_toy_R`/`theorem1_with_mir_keep_R`; `HypL3R`/`HypToyL3R`/`L3ModelL3R`/
`ConclL3R` with `theorem1_l3_R`/`theorem1_l3_toy_R`. At the leaf, `PortR2` proves
`leaf_keep_toyw_R : (B) → 64 ≤ B → Keep_BR PortNilArgs leafProgram toy_w K_toy B`,
`leafWitnessR`, `leafHypR_toy_from`, `leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (all fields
concrete except `NoResidualAbort K_toy leafProgram`), `theorem1_leaf_toy_R` (also exposing
universal `is_built`/`handshake_code` over `Exec`), `leaf_concl_inv_R`/`leaf_concl_run_R`
(`refl` checks that the conclusion's invocation/run are `leafInvR`/`leafRun`),
`theorem1_leaf_toy_R_from_L3`, and the witness layer `witness_fails_keep_BR`/
`witness_fails_keep_BR_leaf` (`Keep_BR` empty for `B < 64` at the leaf; sharp threshold 64 with
`leaf_keep_toyw_R`). `LeafClose.antt` (80, commit `8f8487a`) closes the remaining leaf
hypotheses: `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` by finite reachability
(`LcReach` with `lr0`–`lr5`, `lcStepReach`, `lcStepsReach`, `lcStartEq`, `lcNoAbortKind`,
`lcNoAbortAt`; the only allowed halt beyond `returned ret0v` is `aborted stack_overflow`, and
heap/table/type/user aborts are unreachable); the universal `is_built`/`handshake_code` fields
are refuted (`lcNotUniversalBuilt`, `lcNotUniversalHandshake`, exact obstruction
`lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake : IsBuiltFrom_φ … →
Handshake_code …`); concrete leaf `lcMirRun : MIRRun leafProgram worldEmpty inv0`,
`lcFairMIR : FairMIR lcMirRun`, `lcFairRun : (it) → IsFair (may_block it) (runOfR T lcMirRun)`,
`lcStartsB`, `lcMirNoStackExhaust`; `lcLeafReplay : (it : Assumptions) → …` instantiates
`replay_has_res_fair_R` at the leaf; and the fully closed theorems
`theorem1_leaf_toy_R_closed : ConclL3R T … leafExec leafErun` and
`theorem1_leaf_toy_R_closed_keep` (conclusion + replay package, no remaining hypotheses beyond
`R`, `T`, `it`). The legacy `HasRes.antt` (90) `has_res` under legacy `InToy` remains
checked but is vacuous: `ToyProgram.antt` (35) proves
`intoy_uninhabited : (p : Program) (code : CodeTable) → InToy p code → ⊥` (legacy `InToy` is
uninhabitable because `enter_all` forces `code` to match `enter p` for arbitrary
`generic_args`, and the prologue wraps in `frame (tablesTree inner)` or `frame (node fault)`,
neither `ToyCode`). `ConcreteT1.antt` (87) supplies a concrete 4-step leaf run (`leafStarts`/
`leafRun`/`leafFair`/`leafRuns`), the non-vacuous `leafKeepConcrete` (no-fault, no-abort, full
ending and total-ending clauses), concrete leaf `ResProof`s (`leafResProofNil`/
`leafResProofToyArgs`/`leafResProof64`), concrete L3 fields (`leafExec`/`leafHandshakeCode`/
`leafBuilt`/`leafInput`/`leafErun`/`leafFairNonKilled`/`leafHandshakeOk`/`leafEnvLedger`/
`leafRunOf`/`leafWitness`/`leafExplains`), `T1HypR_toy`/`leafHypR_from`,
`leafHypToyL3_uninhabited` and `theorem1_leaf_toy`. `Vacuity.antt` (92) proves `T1Hyp`/
`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Keep_BE` for `leafProgram` empty for all `K`/`B`
(`keepBE_leaf_false`), `Keep_B` at `B = 0` empty (`keepB_leaf_zero_false`), leaf `henter`
empty (`enter_leaf_never_abortTree`), and `HasRes`/`HasResNoFaults` inhabited only vacuously;
it also supplies inhabited witnesses for `Starts_B`/`RunB`/`FairB`/`Runs_B`/`Ends`/
`NoStackFault`/`NoStackAbort`/`RequiresToy`/`ToyArgs`/`ResProof`/`Res`/`ResRow`/`ResMatch`/
`ResCtx`/`LiveMatch`/`MatchState`, the L3 records and the `Term` fuel records. `L2SimInhabit.antt`
(47) inhabits `L2Sim` degenerately (`l2simCall`: constant `callR`, pure-stutter `stutterRun`,
no `Starts_B`/`Runs_B`/`FairB`; no genuine halting flat/tree simulation). `KeepBE.antt` (89)
proves `replay_run_res`/`replay_has_res` (no old-only premise, no `CallFitsRun`, no
`NoSpawnStep`), `fair_to_fairMIR` (trusted `IsFair` → `FairMIR`), `fairMIR_to_fairBE`/
`replay_has_res_fair`, and discharges `CallFits` from `ResProof` credit; `keep_BE_false` shows
`Keep_BE` over arbitrary `RunBE` is false as stated (a toy frame node is a `stack_overflow`
exhaust site), and `Vacuity` strengthens this to `leafProgram` without `InToy`; the
`NotStackExhaustStep` run hypothesis remains exact (not derivable from `InToy`/`ToyCode`).
Remaining on item 3: `theorem1_leaf_toy_R` and `theorem1_with_mir_keep_R` stay unclosed
because their `T1HypR_toy` universal `is_built`/`handshake_code` fields are false over
arbitrary `Exec` (the closed route uses `theorem1_leaf_toy_R_core`/`lcLeafReplay`);
`theorem1_l3_toy_R` still takes `hseq : SequentialSubset p`, `L3ModelL3R` and `HypToyL3R` in
general, though at the leaf `L3Closure.antt` (52 at `f529373`; 49 at commit `aaabd75`; adds `l3cMeetsClaim_gen` + projections) refutes both
`HypToyL3R`/`HypL3R` (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`) and
`L3ModelL3R` (`l3cNotL3ModelL3R` via the aborting run `l3cErunAbort`), inhabits
`LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram`
(`l3cSequential`; universal refuted, `l3cNotUniversalSequential`), `MeetsClaim_φ leafProgram
zero K_toy 64 leafExec` (`l3cMeetsClaim`), and returned-run-restricted witnesses
(`l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`), while unrestricted
legacy `L3ModelL3` at the leaf is not refuted and arbitrary-program `L3ModelL3R` stays open;
`HasRes` and `Keep_BR` for arbitrary `K` are proved for every claim with `KZeroOK K`
(`ResK.has_res_K`/`HasResR_K`; `K_toy` closed via `k_toy_KZeroOK`), while unrestricted
arbitrary-K `HasResR` is refuted at the leaf (`hasresR_leaf_K_bad_false`); `ResKModel` (14)
adds `K_unit`/`K_toy` model instances and four `modelT` threshold negatives, `ResKReplay` (5)
adds old-step `Keep_BE_R_old` and `replay_has_res_K_R`/`replay_has_res_fair_K_R` (arbitrary
`Keep_BE_R` over `RunBE` remains false), and `ResKLeaf` (1) adds `lcLeafReplay_unit`;
`Theorem1.antt`
and `T1HypR` still take `HasRes`/`HasResR` as a hypothesis; legacy `InToy` is uninhabited and
`Replay`/`KeepBE`/`Theorem1*` still take it (the `InToyR` versions live in `PortR2.antt`, with
legacy modules intact); old `codeP0`–`codeP3` have no concrete `InToyR` inhabitants
(`P03Concrete.antt` 83, commit `4c6d887`, proves P0 blocked by `p0_no_codeP0`/
`p0_not_intoy_nil` and documents P1–P3 blockers — handled-call continuation, P2 recursion
calls, P1 state-dependent `loop3`, P3 `choose (fin 1)` not MIR-producible — and supplies a new
non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R`
for all `B`/`puHasRes`; P0–P3 threshold realizations for concrete programs remain
unachieved);
`ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs concrete
`modelR : Resources` and `modelT : Table ℕ` from `build_model (a_table ℕ zero)` and
instantiates the `Allow` moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`) and
`rowP0_model`–`rowP3_model`, `leaf_keep_R_model` and `has_res_model` at them, closing the
specific H1 "no semantic model instance" residual; `H1Link.antt` (34 at `f529373`; 33 at commit `76e1a9f`; adds `AllowSoundSt_used`)
adds concrete carrier semantics `AllowHolds n g`, `AllowPossible`/`allow_possible`,
carrier moves, the credit link `AllowSoundSt`/`model_live_sound` (from `LivePossible` to
`AllowSoundSt B st = (n) × (st.used + n ≡ B) × AllowPossible n`), and the `Saved`/
`CtxPossible` split/rejoin context invariant (`CtxPossible_call`/`CtxPossible_return`), so
the possibility-level stack-credit link from `Allow modelT n`/`AllowPossible n` to
`StackThread.used`/`B` now holds; still open are the cell-level iff/countermodel (blocked:
`RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/`table_at` are
private; exact needed trusted lemma in `research/h1-link-2026-12-25.md`), the reverted
all-constructor `step_match_enter` wrapper theorem (`StepMatchPossible` hit the kernel
`ResourceLimit` at 18 and 20 GiB; call/return semantics are `CtxPossible_call`/
`CtxPossible_return`), and universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); `Term.antt`'s old
`RootFuel` is unused; `table_exhausts` is classified as `aborted table_overflow` and now has
a concrete `leafProgramT` witness (`TableWitness` 18: `twStep2`, `twRun`/`twRuns`/`twEnds`,
`twEndClause`), with generic table-overflow obligations open; `L2SimInhabit.l2simCall` is degenerate while `L2SimHalting` (17) proves
the non-degenerate halting `l2simHalting`, `L2SimBridge` (5) gives the generic all-step bridge
under explicit `FlatCallBudget`/`FlatCallBudgetIndirect` guards (guard derivation from a run
reverted at the 18 GiB cap; canonical `brMirCallsStep` only), `L2SimBudget` (2, `ca72f75`) adds
`callFitsState_brMirCallsStep` and `runB_step_match` (single-step `RunB` → `StepBMatchPossible`;
`L2SimBridge.brMirCallsStep` `pub`), and `L2SimValidR`/`L2SimValidRLeaf`
give the `InToyR` B4 port and leaf instance; `NotStackExhaustStep`
is not discharged; and executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`) is
open. Item 5 (restricted Theorem 1) is checked in the main library (`Theorem1.antt` 16 with
`Witness.antt` 57, `Theorem1Closed.antt` 12, `Theorem1L3.antt` 7, `ConcreteT1.antt` 87,
`PortR2.antt` 124, `LeafClose.antt` 80, `L3Closure.antt` 49) with `IsBuiltFrom_φ`,
`TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`, `L2Model`/`L3Model`
(and `L2ModelR`/`L3ModelR`) as named parameters and `HasRes`/`HasResR` as a hypothesis;
`L3.antt` (50) defines concrete
record-based versions of those executable-side predicates plus the handshake arithmetic;
`ConcreteT1`, `PortR2`, `LeafClose` and `L3Closure` prove concrete leaf instances (`leafExec`,
`leafHandshakeCode`, `leafBuilt`, `leafInput`, `leafErun`, `leafRunOf`, `leafWitness`,
`leafExplains`, `leafWitnessR`, `lcMirRun`, `lcFairMIR`, `lcFairRun`, `lcStartsB`, the
pointed `LeafHypPointed`/`T1CoreR`, `SequentialSubset leafProgram`, `MeetsClaim_φ` at the leaf,
returned-run-restricted `L3ModelL3R`/legacy witnesses) and leaf theorems
(`theorem1_leaf_toy`, `theorem1_leaf_toy_R_core`, `theorem1_leaf_toy_R`,
`theorem1_leaf_toy_R_closed`, `theorem1_leaf_toy_R_closed_keep`, re-exported as `l3cLeafConcl`;
`l3cTheorem1_leaf_from_L3m_only`, `l3cTheorem1_l3_toy_R_leaf`, `l3cLeafFromL3_empty`), with
`theorem1_leaf_toy_R_closed`/`_closed_keep` fully closed (no remaining hypotheses beyond `R`,
`T`, `it`) and `theorem1_leaf_toy` still conditional on `L3m : L3ModelL3` and `H : HypToyL3`
(the latter uninhabited: `leafHypToyL3_uninhabited`); at the leaf both premises of
`theorem1_l3_toy_R` are refuted (`l3cLeafFromL3_empty`; `l3cNotL3ModelL3R` and
`l3cNotHypToyL3R`), while the conclusion is closed directly by `l3cLeafConcl`. `Vacuity` proves
`T1Hyp`/`T1Hyp_toy` empty and `Theorem1Statement` inhabited only vacuously.
`Theorem1Closed.antt` (12: `replay_keep_BE`, the old-only bridge `OldStepE`/`OldStepBE`/
`old_to_stepB`/`old_is_move`/`old_runB`/`old_runs_B`/`old_keep_BE`, `has_res_old_keep_BE`,
`replay_has_res_old`) and `Theorem1L3.antt` (7: `l2model_l3`, `theorem1_l3`, `theorem1_l3_toy`)
are checked; `Keep_BE`/`HasRes` over the extended `StepBE` repertoire remains open for legacy
modules (the old-only premise is still required there). See the kill-gate table below and
[`research/README.md`](research/README.md).

**Per the kill-gate stop rule (`m1-killgate.md` §6): do not build the analyzer, real x86
checker, runtime preamble or E1–E10 harness until the remaining item-3 gaps (arbitrary-`K`
`HasRes`/`Keep_BR` without a K-side `ensures` assumption — with `KZeroOK K` proved in `ResK`,
without it refuted at the leaf — the `L3ModelL3R`/`HypToyL3R` premises for arbitrary programs — refuted at
the leaf by `L3Closure`, with unrestricted legacy `L3ModelL3` at the leaf not refuted,
arbitrary-program `L3ModelL3R` open — concrete `codeP0`–`codeP3` `InToyR` inhabitants (P0
blocked by `P03Concrete`; P1–P3 blockers documented; new non-empty-argument `puInToy`
supplied; P0–P3 threshold realizations unachieved),
the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled flat/tree
simulation (`L2SimHalting` proves the non-degenerate halting `l2simHalting`), discharging
`NotStackExhaustStep` and the replay obligations, the legacy copies, and the remaining H1
residuals (cell-level iff/countermodel and concrete-state `AllowSound` (specific carrier state
`g`) threading; `H1StepMatch` 9 proves the all-constructor `StepMatchPossible` wrapper and
`StepBMatchPossible`, and `H1StepSound` 6 threads model-level `AllowSoundSt` through both) and criteria 1–4 are
all green.** The runtime fixes (`D:\rq1-work\work-runtime`, `work-runtime2` with the full
33-file patch; unbuilt; **do not merge yet**), the Python cert-checker prototype
(`prototype/cert-checker/`, **838/838 tests, no skips**, round 10 + red-team round 10 + red-team round 10b + red-team round 10c + red-team round 10d integrated (2026-12-30: +43 `tests/test_round10_decoder.py`, +22 `tests/test_redteam_round10.py`, 9 soundness bug classes fixed RT10-1..RT10-9; round 10b +15 `tests/test_redteam_round10b.py`, 4 soundness bug classes fixed; round 10c +18 `tests/test_redteam_round10c.py`, 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation); round 10d +32 `tests/test_redteam_round10d.py`, 8 finding groups fixed (ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched `mov rsp,reg` restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance), 3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`), hardened 2026-12-26; 2026-12-29 round 7: constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32 in `tests/test_constprop_round7.py`, real-ELF RELRO/dynamic/symbol shapes +38 in `tests/test_round7_elf_shapes.py`, hardening folded const-index restore + component-wise rbp widening + manifest/CODES audit +30 in `tests/test_hardening_round7.py`/`tests/test_tooling.py`, red-team fixes +19+29, round 8 bitwise/not/neg/imul constprop + decoder forms + deterministic fuzz +22+21+10, E7 prep `scripts/e7_real_elf_prepare.sh` + `backend_forms_pie` fixture +9 in `tests/test_e7_backend_forms.py`; reports `research/checker-round7-2026-12-29.md`, `research/redteam-constprop-2026-12-29.md`, `research/redteam-elf-2026-12-29.md`, `research/checker-round8-2026-12-29.md`, `research/checker-e7-prep-2026-12-29.md`, `research/proof6-2026-12-29.md`; limits: straight-line const scope, `.data.rel.ro` not a `ro_bytes` dynamic-witness source, DT_NEEDED/PT_INTERP/TEXTREL/writable+exec PT_LOAD/nonzero init-fini still rejected, symbol discovery needs section headers, `p_align` < 4096 uses 4096 congruence, no proved x86 checker, E7 real-ELF needs Linux x86_64 host; 2026-12-27 round 6: sound intra-block constant propagation, 32 new tests in `tests/test_index_constprop.py` — decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only; 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no fixture changes (12 certified mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`; 2026-12-27 round 5: 8 new tests — 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`: 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit zero-extension store rejects `access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes kill and reject `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack with escape tracking preserved while provenance index still rejects `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11 (`const_index_fold` @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740), elf sha256 `48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids 0..11; limits: constants only from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, TEXT_SPAN 0x800; 2026-12-27 round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py` — `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/calls/jumps/rets/leave, `_s64`-reduced folding of `c*scale` into exact stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`, folded spilled-slot restores `unsupported_dynamic`; limits: full-width immediate movs only per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB not folded, far offsets >= 2^63 like directly encoded far offsets; 2026-12-27 round 3 hardening: 13 tests in `tests/test_hardening_round3.py` — fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found; 2026-12-27 round 2: P2 window transient call dip, `0F AE E8/F0/F8` fences + `0F AE /7` clflush, 12-function ELF fixture + probes mir 12..18, 22 tests in `tests/test_forms_round2.py`; 2026-12-27 widening/forms round: bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`, indexed operand metadata with `indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py`; 2026-12-27 tooling round: strict job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` driver, canonical manifest sidecar, `emit_cli`, 20 tests in `tests/test_tooling.py`, deterministic byte-built ELF64 static PIE fixture `tests/fixtures_elf/`), the manifest generator (`prototype/manifest/`), the
**dry-run** evaluation harness (`prototype/eval/`, 125 rows: 69 pass, 0 fail, 56 blocked; not
paper results; no `antt` run) and the [`artifact/`](artifact/) package (skeleton verifier
`verify.py`/`reproduce.ps1`, manifest/checksums; refreshed to 1545 in commit `a43e8fd`, 129
checksum entries, and to the 1694/27 state in commit `9d71b1f`, 139 checksum entries,
`RESULT: PASS`, stage `M1-toy-partial-1694`; refreshed to 1701/27 in commit `5e22a45` (`M1-toy-partial-1701`, 141 checksum entries, `RESULT: PASS`), refreshed to 1734/28 in commit `e212334` (`M1-toy-partial-1734`, 144 checksum entries, `RESULT: PASS`), refreshed to 1803/31 in the 2026-12-26 first pass (`M1-toy-partial-1803`, 157 checksum entries, `RESULT: PASS`), refreshed to 1806/32 in the 2026-12-26 second pass (`M1-toy-partial-1806`, 160 checksum entries, `RESULT: PASS`), refreshed to 1833/38 in the 2026-12-26 third pass (`M1-toy-partial-1833`, 175 checksum entries, `RESULT: PASS`), to 178 checksum entries with cert-checker 145 in the fourth pass (`061c136`), and to 1851/39 in the fifth pass (`M1-toy-partial-1851`, 1851 declarations / 39 modules including `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 168 cert tests, 183 checksum entries, `RESULT: PASS`), to 187 checksum entries with cert-checker 195 in the sixth pass (`M1-toy-partial-1851`, 195 cert tests, `RESULT: PASS`), to 190 checksum entries with cert-checker 218 in the seventh pass (`M1-toy-partial-1851`, 218 cert tests, `RESULT: PASS`), to 193 checksum entries with cert-checker 248 in the eighth pass (`M1-toy-partial-1851`, 248 cert tests, `RESULT: PASS`), to 204 checksum entries with cert-checker 268 in the ninth pass (`M1-toy-partial-1851`, 268 cert tests, `RESULT: PASS`), to 209 checksum entries with cert-checker 313 in the tenth pass (`M1-toy-partial-1876`, 1876 declarations / 40 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 313 cert tests, `RESULT: PASS`), and to 213 checksum entries with cert-checker 335 in the eleventh/twelfth pass (`M1-toy-partial-1885`, 1885 declarations / 40 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 335 cert tests, `RESULT: PASS`; 212 before `docs-1885`), to 218 checksum entries with cert-checker 348 in the thirteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 348 cert tests, `RESULT: PASS`; 217 before `docs-1887`), and to 222 checksum entries with cert-checker 384 in the fourteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; zero warnings, peak 18431.8 MB, 384 cert tests, `RESULT: PASS`; 221 before `docs-384`), and to 224 checksum entries with cert-checker 392 in the fifteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; zero warnings, peak 18431.8 MB, 392 cert tests, `RESULT: PASS`; 223 before `docs-392`), and to 227 checksum entries with cert-checker 424 in the sixteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; zero warnings, peak 18431.8 MB, 424 cert tests, `RESULT: PASS`; 226 before `docs-424`), and to 263 checksum entries with cert-checker 708 in the 2026-12-29 nineteenth pass (`M1-toy-partial-1906`, 1906 declarations / 41 modules including `H1Link` 36, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96 and `L2SimBridge` 6, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; zero warnings, peak 18431.5 MB, 708 cert tests, `RESULT: PASS`; 262 before `docs-1906-round9`), and to 265 checksum entries with cert-checker 708 in the 2026-12-30 twentieth pass (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96 and `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; zero warnings, peak 18431.7 MB, 708 cert tests, `RESULT: PASS`; 264 before `docs-1909`), and to **275 checksum entries with cert-checker 788** in the 2026-12-30 twenty-third pass (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96 and `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; zero warnings, peak 18431.7 MB, 806 cert tests, `RESULT: PASS`; 280 checksum entries now including `docs-788` and `redteam-round10c` at that pass; then **282 checksum entries with cert-checker 838** in the 2026-12-30 twenty-fifth pass (`M1-toy-partial-1915`, 41 modules / 1915 declarations, 0 warnings, peak 18431.2 MB, 838 cert tests, `RESULT: PASS`; 282 now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`); does not invoke `antt`) are research artifacts,
not M1 proof steps. This session stops at the M1 toy library and its status artifacts.

---

## Verified check

Fresh no-cache check on the build machine (exit 0; recorded for the 1915 state at HEAD
`e54370b` — library commit `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 (`H1Link` 39 `AllowSoundSt_credit` + `AllowSoundSt_used_credit` + `AllowSoundSt_calls_credit`, `H1StepSound` 6 `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit` + `stepMatch_used_le`/`stepBMatch_used_le`, `L2SimBridge` 8 `callFitsState_calls`/`callFitsState_calls_of_le`) on `0773c1c` docs on `393189d` on `2f972ab` (trim imports, 0 warnings) on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on
`07276ef` on `1737bfa` on `0034605` on `66ca182` on `7a793f8` on `25465b6` on `d5b4e30` on
`ed3fd28` on `7826f32` on `a908441` on `71713cc` on `d29e743`, docs/artifact at `e54370b`,
on 2026-12-30; 2026-12-29 additions `L3Closure` +2 → 54, `LeafK` +1 → 26, `H1Link` +1 → 35,
`Term` visibility-only `pub` marks, `P03Concrete` +13 → 96, `L2SimBridge` +1 → 6, visibility-only
`pub` marks in `StackMachine`/`Replay`/`Check`):

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src
```

Result (2026-12-30, 1915 declarations, exit 0; the safe wrapper
`D:\rq1-work\check-stack.ps1` defaults to an 18 GiB Job Object cap because a 16 GiB cap OOMs
at this size; peak process/job **18431.2 MB** at the 18.0 GB cap; **0 warnings**; 229 dependency modules elaborated — the 29 unused-import warnings were removed by the `2f972ab` trim of 890 unused import names across 29 files, `use` lines only; no memory headroom recovered):

```text
logic\stack\src\Allow.antt: 6 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Check.antt: 111 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ConcreteT1.antt: 87 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\H1Link.antt: 37 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\H1StepMatch.antt: 9 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\H1StepSound.antt: 2 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\HasRes.antt: 90 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\InToyFix.antt: 62 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\KeepBE.antt: 89 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2Sim.antt: 54 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimBridge.antt: 8 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimBudget.antt: 2 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimHalting.antt: 17 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimInhabit.antt: 47 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimValidR.antt: 1 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimValidRLeaf.antt: 1 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L3.antt: 50 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L3Closure.antt: 54 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\LeafClose.antt: 80 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\LeafK.antt: 26 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\P03Concrete.antt: 96 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\PortR.antt: 171 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\PortR2.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Replay.antt: 85 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResK.antt: 43 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResKLeaf.antt: 1 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResKModel.antt: 14 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResKReplay.antt: 5 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResourcesInst.antt: 25 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\StackMachine.antt: 72 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\TableWitness.antt: 18 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt: 75 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1.antt: 16 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1Closed.antt: 12 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1L3.antt: 7 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ToyProgram.antt: 35 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Vacuity.antt: 92 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Witness.antt: 57 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 41 module(s), 1915 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated)
logic\stack\antt-project.json: 1 library checked together: 41 module(s), 1915 declaration(s) admitted, 0 not
```

Per-module admitted declarations: `Allow` 6, `Check` 111, `ConcreteT1` 87, `H1Link` 39,
`H1StepMatch` 9, `H1StepSound` 6, `HasRes` 90, `InToyFix` 62, `KeepBE` 89, `L2Sim` 54, `L2SimBridge` 8, `L2SimBudget` 2, `L2SimHalting` 17,
`L2SimInhabit` 47, `L2SimValidR` 1, `L2SimValidRLeaf` 1, `L3` 50, `L3Closure` 54, `LeafClose` 80, `LeafK` 26, `Lib` 0, `P03Concrete` 96,
`PortR` 171, `PortR2` 124, `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5, `ResourcesInst` 25,
`StackMachine` 72, `TableWitness` 18, `Term` 75, `Theorem1` 16, `Theorem1Closed` 12,
`Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92, `Witness` 57 (sum 1915), 41 modules. History:
round 0 was 180 (2/80/0/4/33/61); round 1 was 220 (2/81/0/4/56/77); partial round-2 baseline
was 239 (2/81/0/4/72/80); round 2 was 279 (2/81/0/4/72/120); round 3 was 457 (9 modules); L3
added 50 → 507; L2Sim added 54 → 561; Replay added 79 → 640; HasRes added 89 → 729; the late
batch added Theorem1 +3, Theorem1Closed +14, Theorem1L3 +7 → 753; ToyProgram added 35 and
L2SimInhabit 47 → 835; InToyFix added 60 → 895; KeepBE added 89, Replay +6, HasRes +1,
Theorem1Closed −2 → 989; ConcreteT1 added 87 → 1076; InToyFix +2 (60 → 62) and PortR added
171 → 1249; Vacuity added 92 → 1341; PortR2 added 124 → 1465; LeafClose added 80 → 1545;
ResourcesInst added 17 → 1562; L3Closure added 49 → 1611; P03Concrete added 83 → 1694;
ResourcesInst +7 (17 → 24) → 1701; H1Link added 33 (new module) → 1734 (28 modules);
ResourcesInst +1 (24 → 25: `P2_universal_model`) → 1735; ResK added 43 (new module) → 1778
(29 modules); H1StepMatch added 8 and L2SimHalting added 17 (two new modules) → 1803
(31 modules); H1StepMatch +1 (8 → 9: `StepBMatchPossible`) and new H1StepSound +2 → 1806
(32 modules); ResKModel +14, ResKReplay +5, ResKLeaf +1, L2SimBridge +5, L2SimValidR +1 and
L2SimValidRLeaf +1 (six new modules) → 1833 (38 modules); TableWitness +18 (new module) →
1851 (39 modules); LeafK +25 (new module; visibility-only `pub` marks in `ResK` 2 and
`TableWitness` 5) → 1876 (40 modules); misc2 +9 (Term 70 → 75 with `p2_fuel`/`p2_rec_fd`/`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` completing the P0–P3 `RootFuel` family, L3Closure 49 → 52 with `l3cMeetsClaim_gen`/`l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`, H1Link 33 → 34 with `AllowSoundSt_used`; no new module; `Lib.antt` unchanged) → 1885 (40 modules); L2SimBudget +2 (`callFitsState_brMirCallsStep`, `runB_step_match`; new module, `Lib.antt` adds `pub mod L2SimBudget`, 40 exports + `Lib` = 41 modules; visibility-only `pub` on `L2SimBridge.brMirCallsStep`) → 1887 (41 modules); 2026-12-29: L3Closure +2 → 54 (`l3cMeetsClaim_gen_K`, `l3cMeetsClaim_always`), LeafK +1 → 26 (`theorem1_leaf_K_erun_ok`), H1Link +1 → 35 (`AllowSoundSt_of_credit`), Term visibility-only pub marks `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`, P03Concrete +13 → 96 (formal blocker package for old codeP1-codeP3), L2SimBridge +1 → 6 (`flatCallBudget_of_succ`) plus visibility-only pub marks `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used`, `L2SimBudget.project_calls_callFits` reverted at 4718592 bytes/18429.4 MB → 1906 (41 modules); cert-checker 168 tests at `71713cc` (cross-base spilled restore slots,
`LeaStackAddr`-derived stack accesses); cert-checker 195 tests at `7826f32` (64-bit
`mov GPR,rbp` copy origins, provenance-preserving pointer arithmetic), then cert-checker 218
tests at `d5b4e30` (rbp-Top gap fallback for rbp-based accesses/restores/spilled slots, neutral
integer codegen forms: xchg accumulator 90–97, cbw/cwde/cdqe, cwd/cdq/cqo, lahf, wait; leave
and privileged/runtime forms still rejected), then cert-checker 248 tests at `7a793f8`
(explicit `Leave` (C9) semantics, RIP-relative/absolute non-branch memory metadata, push/pop
r/m64 memory forms; `enter`/`ret imm16` and privileged/runtime forms still rejected), then
cert-checker 268 tests at `0034605` (2026-12-27 tooling round: strict `rq1-stack-cert-job/1`
job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical
`rq1-stack-cert-manifest/1` sidecar, `emit_cli emit|verify|verify-manifest`, 20 tests in
`tests/test_tooling.py`, deterministic byte-built x86-64 ELF64 static PIE fixture
`tests/fixtures_elf/rattle_shapes_pie.elf`, 12 remaining real-Rattle-ELF rejection points),
then cert-checker 313 tests at `6bd11dd` (2026-12-27 widening/forms round: bounded threshold
widening `WIDEN_AFTER = 64` ladder `(64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24, 1<<32,
MAX_PHI)`, per-component snapping, phase-2 post-fixpoint still sound, stable-depth loops
accepted and growing loops rejected; decoder forms `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe`
(`0F 38 F0/F1`), `crc32` (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`); indexed operand metadata
`index_reg`/`scale`/`sib_base_reg` with `base_reg`/`mem_kind` shape preserved; shared-resolver
reject codes `indexed_stack_access`/`stack_ptr_escape` in `errors.py` (52 codes);
`enter`/`ret imm16` still `unsupported_instr` with exact reasons; Rattle end-to-end fixtures;
45 tests in `tests/test_widen_and_forms.py`; `tests/test_certcheck.py` unchanged), then
cert-checker 335 tests at `7dedf3f` (2026-12-27 round 2: P2 window transient call dip
(`CallRel`/`CallInd` peak `s+8` checked against the reserve and included in `W_max`, `s`
propagated unchanged; stable-depth loops with call accept, straight-line consecutive calls no
longer accumulate, growing loops still reject); decoder `0F AE E8/F0/F8` lfence/mfence/sfence
exact bare `Neutral` and `0F AE /7` clflush m8 read-class, other `0F AE` forms reject; ELF
fixture expanded to 11 certified functions mir 0..10 + probes mir 11..16, text span 0x800, elf
sha256 `e6f85991...`, plan `6ec9d87a...`; 22 tests in `tests/test_forms_round2.py`), then
cert-checker 348 tests at `aa661f6` (2026-12-27 round 3 hardening: 13 tests in
`tests/test_hardening_round3.py` — fixed-seed deterministic differential on 160 structured + 100
unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit
`policy_report` agreement, accepted certs re-verify, independent conservative frame bound and
`frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp
samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with
literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across two emits for both
policies and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no
bugs found), then the unused-import trim `2f972ab` (890 unused import names removed across 29
`logic/stack/src/*.antt` files, header `use` lines only, 0 declaration changes, `Lib.antt`
untouched; canonical wrapper check exit 0, 0 warnings, peak 18431.8 MB; no headroom recovered
so the cap-blocked L2Sim call-budget route stays blocked), then cert-checker 384 tests at
`01c2527` (2026-12-27 round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py`
— `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in
`_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/calls/
jumps/rets/leave, `_s64`-reduced folding of `c*scale` into exact stack displacement via
`_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with
pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`; existing
348 tests stay green; limits: full-width immediate movs only per straight-line segment, no
copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot restores
`unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets), then
cert-checker 392 tests at `4b4db4f` (2026-12-27 round 5: 8 new tests — 7 in
`tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`;
32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit
zero-extension store rejects `access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64,
partial/copy writes still kill and reject `indexed_stack_access`, no-base SIB constant/
no-provenance index stays ordinary non-stack with escape tracking preserved while provenance
index still rejects `indexed_stack_access`, checker.py docstring-only; fixture 12 certified
functions mir 0..11 (`const_index_fold` @0x1640 phi 80) + probes mir 12..18
(`killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), TEXT_SPAN 0x800,
elf sha256 `48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids
`range(11)` -> `range(12)`; limits: constants only from full-width immediate movs in
straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never
folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63
like directly encoded far offsets), then cert-checker 424 tests at `64e5b2a` (2026-12-27
round 6 sound intra-block constant propagation: 32 new tests in `tests/test_index_constprop.py`
— decode const_op metadata 3, copy propagation 5, zero idiom 3, arithmetic propagation 7,
shift propagation 4, kills/partial writes 4, loop/control flow 3, propagation end-to-end 3;
`certcheck/decode.py` additive defaulted `Instr` fields `const_op`/`const_src`/`const_width`/
`const_arg` on pure register Neutral forms: reg-reg mov `89`/`8B` w=4/8 `"mov"` copy (64-bit
`src_reg` provenance unchanged, 32-bit copies `const_width=4`), `xor`/`sub` same-reg zero idiom
`28`/`29`/`30`/`31` mod=3 dest==src `"zero"`, add/sub imm `81`/`83` and accumulator `05`/`2D`
w=4/8 signed imm8/imm32 (64-bit keeps `arith_op`/`arith_imm`, 32-bit gets `const_op` only),
`FF /0 /1` inc/dec reg, `C1 /4 /5` shl/shr imm8 and `D1 /4 /5` by-1 w=4/8 only (byte/word/
by-CL/sal/sar/rotate kill only); `certcheck/checker.py` single shared helper `_const_result(ins,
consts)` computed before the `_written_gprs(ins)` kill loop in `_resolve_lea_accesses` (exact
unsigned 64-bit result: mov copy mask; zero 0; add/sub/inc/dec accepted only if 0 <= result <=
mask; shl only if count < 8*width and no shifted-out bits; shr exact; counts >= width unknown;
overflow/underflow/wrap drop to unknown), then `const_imm` or `new_const` sets dest;
branch-target/call/jump/ret/leave clears and partial/unknown write kills unchanged;
`certcheck/analyzer.py` docstring-only; `tests/test_index_constfold.py` 3 stale no-propagation
expectations updated to non-propagated killers `4883e201`/`4883ca01`/`48f7da` (43 cases
unchanged); no ELF fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf
sha256 `48819adf...`, plan `bc978e60...`); `tests/test_certcheck.py` unchanged
`1ea045d8b83c`; limits: straight-line only, no memory/lea/multi-register except same-reg zero
idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB
never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`), then
cert-checker 708 tests at HEAD `393189d` (2026-12-29 round 7 + red-team + round 8 + E7 prep: 424 baseline + 9 E7
`tests/test_e7_backend_forms.py` + 32 constprop `tests/test_constprop_round7.py` + 38 real-ELF
shapes `tests/test_round7_elf_shapes.py` + 30 hardening round 7 `tests/test_hardening_round7.py`
(22) / `tests/test_tooling.py` (8); no skips; `tests/test_certcheck.py` unchanged sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; fixture 15 certified mir 0..14 + probes 15..23, elf sha256 `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`,
plan sha256 `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`, backend fixture
`backend_forms_pie.elf` sha256 `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`,
plan sha256 `997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`; reports
`research/checker-round7-2026-12-29.md`, `research/checker-e7-prep-2026-12-29.md`).
There are now 0 warnings (previously unused-import only; removed by the `2f972ab` trim). The per-module wording is `0 rejected, 0 with
holes`; the library-level line says `0 not`. All forty-one `.antt` files are LF-only with
zero CR bytes, no BOM, and repo and checker-tree copies are byte-identical. No
`axiom`/`postulate`/`opaque`/`sorry`/`admit` declaration exists in the library. No trusted
`logic/semantics`, `logic/triples`, `logic/guarantees` or `logic/sep` file was edited. The
verified bytes are in [`m1/rattle/logic/stack/`](m1/rattle/logic/stack/);
[`m1/README.md`](m1/README.md) has drop-in instructions, the exact 8GiB check command and the
environment note (Windows-built AnTT from Rattle @ `3237c14`'s `antt/` dir, LF requirement,
`--arena-nodes 33554432`, `--memory-limit 8GiB` for fresh no-cache checks; the old larger
memory-limit value caused host commit spikes and is not used; the safe wrapper defaults to an
18 GiB Job Object cap).

---

## Kill-gate items 1–6 (against `m1-killgate.md` §6)

| # | Criterion | State |
|---|---|---|
| 1 | `StackMachine` (`ActiveFrame`, `StackThread`, `StackState`, `StackStep`, `Runs_B`, `NoStackFault`, `NoStackAbort`, `erase`, `project_step`, `project_run`) typechecks; `Machine.antt`/`Thread.antt` unchanged; no new `axiom`/trusted primitive | **GREEN, plus round-2 match layer, round-3 fuel layer, `Replay.antt` (85), `KeepBE.antt` (89), `PortR.antt` (171) and `PortR2.antt` (124): `project_step`, `project_run`/`project_run_of_runs` proved; `InToy`/`ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`, `step_match` for all seven `StackStep` constructors, `stepB_match`, `run_match`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `HasResNoFaults`, `has_res_no_faults`; `Term.antt` (75) proves the fuel/termination/first-actual-move/ending layer (`FDeriv`/`FCtx`/`LiveFuel`/`FuelState`, `run_terminates`, `ends_exists`, `first_actual`/`first_actual_root`, `rootfuel_P0/P1/P3` and at `f529373` `rootfuel_P2` with `p2_fuel`/`p2_rec_fd`/`run_terminates_P2`/`ends_exists_P2` at the universal threshold 8256 via `P2_universal`, completing the P0–P3 `RootFuel` family); `Replay.antt` adds `StackStepE`/`StepBE`/`RunBE` (old 7 + `performs`, `violates`, `calls_platform`, `misuses_platform`, `cleans_up`, `wakes_up`, `exhausts_any`), `project_stepE`, `NotStackExhaustStep`, `NoSpawnStep`, `CallFits`, `FramesMirror`, `MIRRun`, `FairMIR`, `ReplayResult`, `replay_step`/`replay_run`, `for_frame_exhaust_rejected`, `call_over_budget_rejected`, `p0_replay_of_run`, `small_replay_example`, `OldBy`/`OldMIRStep`/`OldStepE`/`OldStepBE`/`replay_by_old`/`replay_step_old`; `KeepBE.antt` proves per-run `replay_run_res`/`replay_has_res`/`replay_has_res_fair` (four `Keep_BE` clauses, no old-only premise/`CallFitsRun`/`NoSpawnStep`, conditional on `NotStackExhaustStep`), `fair_to_fairMIR`/`fairMIR_to_fairBE`/`fair_to_fairBE`/`fair_to_fairBE_may_block`, credit `CallFits`, and `keep_BE_false`; `Theorem1Closed.antt` (12) proves `replay_keep_BE` and the old-only bridge; `PortR.antt` ports the match/HasRes/fuel/ending layer to `InToyR` with concrete `leaf_keep_R`/`leaf_keep_tables_R`; `PortR2.antt` (124) proves `ToyCallersR`/`ToyThreadR`/`ToyStateInvR`, `toy_step_inv_R`/`toy_run_inv_R`/`toy_run_old_R`/`toy_no_spawn_R`, `ToyOldStep`/`replay_step_R` (table-overflow exhaust replayed as old `table_exhausts`), the literal `OldMIRStep` corollary `toy_step_old_MIR_R`/`toy_run_old_MIR_R` under `¬ TableExhaustStep`, `replay_run_res_R`/`replay_has_res_R`/`has_res_old_keep_BE_R`/`replay_has_res_fair_R`, the `InToyR` fairness bridge (`runOfR`/`fair_to_fairMIR_R`/`fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`fair_to_fairBE_may_block_R`), `Keep_BE_R` and `keep_BE_R_false`; `ConcreteT1.antt` (87) gives a concrete 4-step leaf run (`leafStarts`/`leafRun`/`leafFair`/`leafRuns`) and `leafKeepConcrete`; `Vacuity.antt` (92) proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Keep_BE` for `leafProgram` empty for all `K`/`B` (`keepBE_leaf_false`), `Keep_B` at `B = 0` empty (`keepB_leaf_zero_false`), leaf `henter` empty, and inhabits `Starts_B`/`RunB`/`FairB`/`Runs_B`/`Ends`/`NoStackFault`/`NoStackAbort`; no trusted edits/axioms. Limits: `project_run` yields a local `ErasedRun`; `NotStackExhaustStep` remains the exact run hypothesis; unrestricted `Keep_BE` is false (`keep_BE_false`); legacy `InToy` is uninhabited and `Replay`/`KeepBE`/`Theorem1*` still take it (the `InToyR` versions live in `PortR2`); `L2Sim` has the non-degenerate halting instance in `L2SimHalting.antt` (17); the generic all-step bridge and executable/MIR correspondence remain open. `LeafClose.antt` (80) adds the concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`, `lcLeafReplay`, `lcLeafNoResidual`, the refutation of the universal `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`/`lcIsBuiltToHandshake`), and the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`** |
| 2 | `Allow` + `⊢_res`: `ResProof`/rules typecheck; P0–P3 derivations at 96 / 112 / `64+(x+1)·32` / 104; below-threshold negatives fail; no free restore; no `m - w` without `w ≤ m` | **Largely green: `ResProof` is a family indexed by `Admitted : List Value → Type 0` with `row : (args) → Admitted args → ResRow`, replacing the arbitrary single `args`/`row0`. P0/P1/P3 are universal over `ToyArgs`; P2 is preserved per `x` and has the universal positive `P2_universal` at `B ≥ 8256`; `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B` is unconditional. Stored negatives: `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`. Round 3 merged the ghost-cell pile `Allow.antt` (`Allow`, `drop_cells`, `allow_spend`, `Top`, `allow_split`, `allow_rejoin` = 6): `allow_spend` no longer uses `Ghost.change` and weakens the pile structurally; `d_call.spend` has the split form `Allow T n ⊢ upd (Allow T (n - w callee.id) ∗ Top T (n - w callee.id) (w callee.id))`, `ResCtx` carries `split`/`rejoin`, and `step_match_enter` consumes `spend` and `allow_rejoin`. No free restore in the main library; subtraction guards remain separate explicit `≤` premises. H1: `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs concrete `modelR`/`modelT` via trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates `allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model` (plus ground 96/32 moves), `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model` and `has_res_model`, closing the "no semantic `Resources`/`Table` model instance" residual; `H1Link.antt` (34 at `f529373`; 33 at commit `76e1a9f`; adds `AllowSoundSt_used`) adds concrete carrier semantics `AllowHolds n g` on `modelR.Carrier`, `AllowPossible n := Possible (Allow modelT n)`, `allow_possible : (n) → AllowPossible n`, carrier moves `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`, credit `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`, and the `Saved`/`CtxPossible` split/rejoin invariant (`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`CtxPossible_allow`/`model_ctx_nil`), giving the possibility-level stack-credit link to `StackThread.used`/`B` (`H1Link.antt` 34 at `f529373` adds `AllowSoundSt_used`; the two-declaration `AllowSoundSt_used` + `AllowSoundSt_of_credit` batch was reverted after `memory allocation of 41664 bytes failed` at 18431.9 MB and single `AllowSoundSt_of_credit` after `memory allocation of 22528 bytes failed` at 18431.5 MB); still open is the cell-level iff/countermodel (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/`table_at` are private; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible` and `StepBMatchPossible` are proved in `H1StepMatch.antt` 9; model-level `AllowSoundSt` is threaded through both by `H1StepSound.antt` 2; the single-term attempt hit kernel `ResourceLimit` unfolding `each_below` at 18 and 20 GiB; call/return semantics checked as `CtxPossible_call`/`CtxPossible_return`); universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); legacy `InToy` remains vacuous. Generic `Rule.Logic`/`Leads`/`Measure` rules are not built** |
| 3 | `Keep_B` defined and `has_res : ResProof w p K_toy B → Keep_B p w K_toy B` proved for `InToy p`; `first-actions §2` witness has no `ResProof` and reaches `stack_fault`; explicit `aborted stack_overflow` excluded by `NoStackAbort` | **Proved for `K_toy` under the repaired `InToyR` (`PortR.antt` 171; replay/`Keep_BR`/fairness in `PortR2.antt` 124) and, vacuously, under legacy `InToy` (`HasRes.antt` 90).** Legacy `InToy` is proved uninhabitable (`ToyProgram.antt` 35: `intoy_uninhabited : (p) (code) → InToy p code → ⊥`), so legacy-premise theorems are vacuous; `InToyFix.antt` (62) defines inhabited `InToyR` (`leafInToy`, `leafInToyTables`, `leafResProof`, `code_adm`/`ToyCodeA`/`CodeAdm`). `PortR.antt` ports the match/HasRes layer to `InToyR`: wrapper-aware `ToyResR`/`ResMatchR`/`ResCtxR`/`LiveMatchR`/`MatchStateR`, `resmatchR_of_res_codeA`/`toy_res_of_codeA`, `step_match`/`stepB_match`/`run_match`, `root_lm`/`init_match`/`starts_match`, `no_calls_fault`/`no_stack_fault`/`no_stack_abort`/`keep_no_faults`/`has_res_no_faults`, `theightR`/`step_toy_enter`/`run_terminates_toy2` (no `RootFuel`), `ending_toy`, `has_res`, `has_res_HasRes`, and concrete non-vacuous `leaf_keep_R`/`leaf_keep_tables_R`. `PortR2.antt` (124) adds `ToyCallersR`/`ToyThreadR`/`ToyStateInvR`, `toy_step_inv_R`/`toy_inv_start_R`/`toy_run_inv_R`/`toy_run_old_R`/`toy_no_spawn_R`, `ToyOldStep`/`replay_step_R` (table-overflow exhaust replayed as old `table_exhausts`), `toy_step_old_MIR_R`/`toy_run_old_MIR_R` (`¬ TableExhaustStep`), `replay_run_res_R`/`replay_has_res_R`/`has_res_old_keep_BE_R`/`replay_has_res_fair_R`, `fair_to_fairMIR_R`/`fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`fair_to_fairBE_may_block_R`, `Keep_BE_R`/`keep_BE_R_false`, `leaf_keep_toyw_R : (B) → 64 ≤ B → Keep_BR PortNilArgs leafProgram toy_w K_toy B`, `witness_fails_keep_BR_leaf : B < 64 → Keep_BR ... → ⊥` (sharp threshold 64). `ConcreteT1.antt` gives a concrete 4-step leaf run (`leafStarts`/`leafRun`/`leafFair`/`leafRuns`), `leafKeepConcrete`, concrete leaf `ResProof`s and L3 fields, `T1HypR_toy`/`leafHypR_from`, `leafHypToyL3_uninhabited`; `PortR2` gives `leafWitnessR`, `leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (all concrete except `NoResidualAbort K_toy leafProgram`), `theorem1_leaf_toy_R` (also exposing `is_built`/`handshake_code` over `Exec`), `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`), `theorem1_leaf_toy_R_from_L3`. `Vacuity.antt` (92) proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Keep_BE` for `leafProgram` empty for all `K`/`B` (`keepBE_leaf_false`), `Keep_B` at `B = 0` empty (`keepB_leaf_zero_false`), leaf `henter` empty (`enter_leaf_never_abortTree`), `HasRes`/`HasResNoFaults` inhabited only vacuously, and supplies inhabited witnesses for `Starts_B`/`RunB`/`FairB`/`Runs_B`/`Ends`/`NoStackFault`/`NoStackAbort`/`RequiresToy`/`ToyArgs`/`ResProof`/`Res`/`ResRow`/`ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`. `L2SimInhabit.antt` (47) gives a degenerate `L2Sim` (`l2simCall`); `L2SimHalting.antt` (17) adds the non-degenerate halting `l2simHalting`; `KeepBE.antt` (89) proves per-run `replay_run_res`/`replay_has_res`/`replay_has_res_fair`, bridges `IsFair` → `FairMIR` → `FairBE`, discharges `CallFits`, and shows unrestricted `Keep_BE` false. At the leaf, `LeafClose.antt` (80, commit `8f8487a`) closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual` via `LcReach`/`lcStepReach`/`lcStepsReach`/`lcStartEq`/`lcNoAbortKind`/`lcNoAbortAt`), refutes the universal `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake`), supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining hypotheses beyond `R`, `T`, `it`); `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed because their universal fields are false; `L3Closure.antt` (52 at `f529373`, 49 at `aaabd75`; adds general `MeetsClaim_φ` constructor `l3cMeetsClaim_gen` plus projections `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`) refutes `HypToyL3R`/`HypL3R` at the leaf (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`) and `L3ModelL3R` at the leaf (`l3cNotL3ModelL3R` via `l3cErunAbort`), inhabits `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`) and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), supplies returned-run-restricted witnesses (`l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`), and closes the leaf conclusion (`l3cLeafConcl`, `l3cTheorem1_leaf_from_L3m_only`, `l3cTheorem1_l3_toy_R_leaf`, `l3cLeafFromL3_empty`). `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs concrete `modelR`/`modelT` from `build_model (a_table ℕ zero)` and instantiates `allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`, closing the "no semantic `Resources`/`Table` model instance" residual, the 1734 `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`) proves the possibility-level stack-credit link from `Allow modelT n` to `StackThread.used`/`B`, and the 1735 batch adds universal P2 at 8256 as `P2_universal_model` (`Toy.P2_universal` is now `pub`). Still open: unrestricted legacy `L3ModelL3` at the leaf (not refuted; needs `Runs_B`-uninhabited for singleton `ToyArgs`), arbitrary-program `L3ModelL3R`, arbitrary-`K` `HasRes`/`Keep_BR`, legacy copies, old `codeP0`-`codeP3` `InToyR` inhabitants (`P03Concrete.antt` 83, commit `4c6d887`, proves P0 blocked by `p0_no_codeP0`/`p0_not_intoy_nil`, documents P1-P3 blockers, and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0-P3 threshold realizations unachieved), `NotStackExhaustStep`, executable/MIR correspondence, the H1 residuals (cell-level iff/countermodel and concrete-state `AllowSound` (specific carrier state `g`) threading; `StepMatchPossible`/`StepBMatchPossible` and model-level `AllowSoundSt` threading are proved in `H1StepMatch.antt` 9 / `H1StepSound.antt` 2; possibility-level credit link proved in `H1Link.antt` 33), and the `L2Sim` bridge** |
| 4 | Toy L2: `Instr`, `Cert`, `δ`, `Valid` (fixed `static_table`, flow-sensitive probe predecessor check), `valid_sound` typecheck; N1 fixtures false; P3 target closure; P3 negative-target cert rejected; branch into probe sequence rejected | **GREEN, with round-3 L2 additions and `L2Sim.antt` (54), `L2SimHalting` (17), `L2SimBridge` (5), `L2SimValidR` (1), `L2SimValidRLeaf` (1): `Valid`, `N1_rejected`, `target_closure`, `drop_rejected`, `jump_probe_rejected` (at `ProbeWitness` level), Valid-level branch-jump rejection (`jump_valid_rejected`, `jump_valid_rejected_all`), positive probed-`sub` `Valid` fixture (`fixtValid`), `ToyState`/`ToyRun`/`NoCallFault`, `valid_sound`, strict `GapsOK` and `no_gaps_desc` proved. Round-3 additions (`Check.antt` +30 → 111, `Toy.antt` +4 → 124): frame-relative `pages_covered`/`probe_pages_covered`, `Gaps_boundary_at_8193`, `valid_sound_strong`, `valid_sound_faulted_run`, bridge interface lemmas. `L2Sim.antt`: absolute-page `PageGapsOK`/`pages_covered_abs` proved; `PhiAgree`, `L2Sim` record, `ValidNoCallFault` defined; `l2sim_no_call_fault_to_no_stack_fault` and `valid_sound_to_no_stack_fault` proved (conditional on `L2Sim`; `Valid`/`PhiAgree` carried but unused in the B4 proof); `probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run` path-level touch history proved. `L2SimInhabit.antt` (47) inhabits `L2Sim` with `l2simCall` (all eight fields; concrete `flatCert`, `callCode`, `callRun`, `validCall`, `phiAgreeCall`, `validNoCallFaultCall`, `stutterRun`, `callR`), proves `l2simCallNoStackFault` and `l2simCallBundle`; `phiCallBudget`/`flatCallFitsMir`/`concreteFlatCallFits` prove a step-level `CallFitsState`/`NotStackExhaustStep` pair (`Valid` carried but unused). Open: the `L2SimInhabit` inhabitation is degenerate (`callR` is constant across `t`; `stutterRun` is pure stutter with no `Starts_B`/`Runs_B`/`FairB`; no genuine halting flat/tree simulation in that inhabitant; `L2SimHalting.antt` 17 adds the non-degenerate halting `l2simHalting` over `leafRun`/`callRun`; `L2SimBridge.antt` 5 gives the generic all-step `flat_run_call_fits`/`flat_run_indirect_call_fits` under explicit `FlatCallBudget`/`FlatCallBudgetIndirect` guards (guard derivation from a run reverted at the 18 GiB cap; canonical `brMirCallsStep` only); `L2SimValidR`/`L2SimValidRLeaf` give `valid_sound_to_no_stack_fault_R` and its concrete leaf instance; actual-`RunB` step correspondence and compiled flat/tree correspondence remain open); `Valid + ToyRun → NoCallFault` remains false (`valid_sound_faulted_run`); `valid_sound`/`valid_sound_strong` still do not connect to `Keep_B`; bridge lemmas carry an unused `Valid` premise; replay hypotheses not discharged from `L2Sim`. `Vacuity.antt` (92) records inhabited witnesses for `Valid` (`validCall`), `ToyRun` (`callRun`), `NoCallFault` (`validNoCallFaultCall`), `ProbeWitness` (`probeWitness_witness`), `L2Sim` (`l2simCall`), `PhiAgree` (`phiAgreeCall`), `ValidNoCallFault` (`validNoCallFaultCall`); `ConcreteT1.antt` (87) adds `leafSequential : SequentialSubset leafProgram` and `leafRunOf : RunOf leafExec leafInput leafErun`; `PageGapsOK`/`GapsOK`/`ProbeOK` are private in `Check`/`L2Sim`** |
| 5 | Restricted Theorem 1 statement typechecks with `IsBuiltFrom_φ`, handshake and ledger as named parameters; a proof or an explicit list of model lemmas L2/L3 still needed | **Checked statement plus wiring: `Theorem1.antt` (16) with `Witness.antt` (57), `Theorem1Closed.antt` (12), `Theorem1L3.antt` (7), `ConcreteT1.antt` (87), `PortR2.antt` (124), `LeafClose.antt` (80) and `L3Closure.antt` (52; 49 at `aaabd75`, +3 at `f529373`: `l3cMeetsClaim_gen`/`l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`), plus `LeafK.antt` (25) and `H1Link.antt` (34).** `Theorem1.antt` defines `ExecRun`, `Explains`, `L3Witness`, `L2Model`/`L3Model`, `T1Hyp`, `T1Hyp_toy`, `T1Hyp_close`, `T1Guarantee`, `T1Conclusion`, `Theorem1Statement`, `theorem1_restricted`, `theorem1_restricted_closed`, `theorem1_no_faults`, `T1Hyp_no_faults`, `T1Hyp_no_res_below`. `Theorem1Closed.antt` proves `replay_keep_BE` and the old-only bridge (`OldStepE`/`OldStepBE` moved to `Replay`/`old_to_stepB`/`old_is_move`/`old_runB`/`old_runs_B`/`old_keep_BE`, `has_res_old_keep_BE`, `replay_has_res_old`); `Theorem1L3.antt` instantiates the section predicates at `L3` and proves `l2model_l3`, `theorem1_l3`, `theorem1_l3_toy`. `L3.antt` (50) defines the record-based executable-side predicates and handshake arithmetic; `ConcreteT1.antt` gives concrete leaf instances and `theorem1_leaf_toy`; `Vacuity.antt` proves `T1Hyp`/`T1Hyp_toy` empty and `Theorem1Statement` inhabited vacuously. `PortR2.antt` shifts to `InToyR`: `T1HypR`, `T1HypR_toy`, `T1CoreR`, `T1HypR_close`, `T1GuaranteeR`, `T1ConclusionR`, `theorem1_restricted_R`, `theorem1_restricted_closed_R`, `theorem1_at_witness_R`/`_core_R`/`_toy_R`, `theorem1_with_mir_keep_R`, `HypL3R`/`HypToyL3R`/`L3ModelL3R`/`ConclL3R`, `theorem1_l3_R`, `theorem1_l3_toy_R`, `leafWitnessR`, `leafHypR_toy_from`, `leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (only `NoResidualAbort K_toy leafProgram` left), `theorem1_leaf_toy_R` (also `is_built`/`handshake_code` universal over `Exec`), `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`), `theorem1_leaf_toy_R_from_L3`. Open: `NoResidualAbort K_toy leafProgram`; universal `is_built`/`handshake_code`; `hseq : SequentialSubset p`, `L3ModelL3R`, `HypToyL3R` in `theorem1_l3_toy_R`; `replay_has_res_fair_R` hypotheses (`InToyR`, `ResProof ... K_toy`, `MIRRun`, `Starts_B`, `NotStackExhaustStep`, `IsFair`, `RequiresToyR`) — now instantiated at the leaf by `LeafClose.lcLeafReplay` with concrete `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`; `HasRes`/`Keep_BR` for arbitrary `K`; legacy `Replay`/`KeepBE`/`Theorem1*` still legacy-`InToy`; `NoResidualAbort`/`MeetsClaim_φ`/`L3Model` unknown; no completed-run elimination beyond `Keep_B`. `LeafClose.antt` (80) proves `lcLeafNoResidual : NoResidualAbort K_toy leafProgram`, refutes the universal `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`/`lcIsBuiltToHandshake`), and closes the leaf theorem: `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` have no remaining hypotheses beyond `R`, `T`, `it`; `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed (universal fields false); `L3ModelL3R`/`HypToyL3R` are refuted at the leaf by `L3Closure` (`l3cNotL3ModelL3R` via `l3cErunAbort`; `l3cNotHypToyL3R`/`l3cNotHypL3R`) and general `SequentialSubset` is refuted (`l3cNotUniversalSequential`), while `L3Closure` inhabits `LeafHypPointed`/`T1CoreR` (`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`), `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`) and returned-run-restricted `L3ModelL3R`/legacy witnesses (`l3cModelR_returned`/`l3cLegacyModel_returned`); arbitrary-program `L3ModelL3R`, unrestricted legacy `L3ModelL3` at the leaf, arbitrary-`K` `HasRes`/`Keep_BR`, the remaining H1 residuals (cell-level iff/countermodel and concrete-state `AllowSound` (specific carrier state `g`) threading; `StepMatchPossible`/`StepBMatchPossible` and model-level `AllowSoundSt` threading are proved in `H1StepMatch.antt` 9 / `H1StepSound.antt` 2) and the `L2Sim` generic bridge remain open** |
| 6 | `STACK-BOUNDED.md` checked-versus-assumed manifest: residual `table_overflow`/`type_overflow`/heap aborts, no kills/signals/RLIMIT/vDSO, no `IsBuiltFrom` theorem | **Delivered as a design-stage partial manifest** ([`STACK-BOUNDED.md`](STACK-BOUNDED.md)), refreshed 2026-12-30 twenty-fifth pass with the 1915-declaration check (zero warnings, peak 18431.2 MB), the 41 modules and checker 838 (round 10 + red-team round 10 + round 10b + round 10c + round 10d); a Python stdlib manifest-generator prototype exists at [`prototype/manifest/`](prototype/manifest/) (`gen_manifest.py`, sample log/manifest; not the P3.5 generated build output); a Python stdlib `rq1-stack-cert/1` checker prototype exists at [`prototype/cert-checker/`](prototype/cert-checker/) (838/838 tests; reference model only, not the proved checker; round 10 + red-team round 10 + round 10b + round 10c + round 10d integrated; 2026-12-27 round 6: sound intra-block constant propagation, 32 new tests in `tests/test_index_constprop.py` — decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only; 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no fixture changes (12 certified mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`; 2026-12-27 round 5: 8 new tests — 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`: 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit zero-extension store rejects, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes kill and reject `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack with escape tracking preserved while provenance index still rejects `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11 (`const_index_fold` @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), TEXT_SPAN 0x800, `tests/test_hardening_round3.py` manifest ids 0..11; round-5 limits: constants only from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`; 2026-12-27 round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py` — `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/calls/jumps/rets/leave, `_s64`-reduced folding of `c*scale` into exact stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`, folded spilled-slot restores `unsupported_dynamic`; limits: full-width immediate movs only per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB not folded, far offsets >= 2^63 like directly encoded far offsets; 2026-12-27 round 3 hardening: 13 tests in `tests/test_hardening_round3.py` — fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found; 2026-12-27 round 2: P2 window transient call dip, `0F AE E8/F0/F8` fences + `0F AE /7` clflush, 12-function ELF fixture + probes mir 12..18, 22 tests in `tests/test_forms_round2.py`; 2026-12-27 widening/forms round: bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`, indexed operand metadata with `indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py`; 2026-12-27 tooling round: `certcheck/tooling.py`, `certcheck/emit_cli.py`, 20 tests in `tests/test_tooling.py`, deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`; earlier Leave C9 semantics, RIP-relative/absolute non-branch memory metadata, push/pop r/m64 memory forms); a dry-run evaluation harness exists at [`prototype/eval/`](prototype/eval/) (125 rows: 69 pass, 0 fail, 56 blocked; harness shape only, not paper results); an [`artifact/`](artifact/) package skeleton exists (`verify.py`, `reproduce.ps1`, `manifest.json`, `checksums.sha256`, README; refreshed to 1887/41 (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-27 pass, zero warnings, peak 18431.8 MB, 424 cert tests, 227 checksum entries, `RESULT: PASS`)) |

### Item 1 — `StackMachine`

**Green: `project_step` and `project_run` are proved; round 2 adds the match/no-fault layer and
round 3 merges the fuel/termination/first-move layer; no trusted edits/axioms.**

- Declared: `ActiveFrame = (id : FunctionId) × ℕ`; `frame_sum`; `StackThread {thread, frames,
  used}`; `used_eq st = st.used ≡ frame_sum st.frames`; `stack_new inv`.
- `StackState` constructors: `live`, `halted`, `stack_fault` (terminal, not a MIR outcome).
- `StackStep p w B` constructors, one for each reachable `StepBy` case, all carrying an
  `awake : is_asleep world 0 ≡ false` premise:
  - `chooses`: any arity/choice, frames/used unchanged;
  - `reserves`: any `Room`, frames/used unchanged, no capacity/fault alternative;
  - `calls`: `st.used + w callee.id ≤ B`, pushes `(callee.id, w callee.id)` and increases
    `used` by `w callee.id`;
  - `calls_fault`: `B < st.used + w callee.id`, terminal `stack_fault` with the callee
    frame already pushed (the only `StackFault` constructor);
  - `returns`: explicit guard `le : fr.1 ≤ st.used`, pops `fr ∷ rest`, subtracts `fr.1`;
  - `halts`: from `ending 0 st.thread ≡ some outcome` to `halted outcome world.trace`;
  - `table_exhausts`: from `runs_out st.thread ≡ some table_overflow` to
    `halted (aborted table_overflow) world.trace`.
  There is no `spawn`/`spawn_fails`, no stack-exhaust option at `for_scope`, `allocate_stack`
  or thread-local sites, and `for_tables` is represented only by `table_exhausts` in the
  constructor list (the audit notes `reserves` also accepts `for_tables`; M1 modeling note).
- `erase : StackState → Option State` is total (`stack_fault` → `none`), with helper lemmas
  `some_inj`, `no_none_some` (also `some_is`, `none_is`) and `transport`.
- **Proved:** `project_step : StackStep p w B s s' → erase s ≡ some a → erase s' ≡ some b →
  Step p a b`, by cases over all seven constructors (`Step.schedules` + `StepBy.moves`/
  `StepBy.halts`/`StepBy.exhausts`; `calls_fault` is vacuous via `no_none_some`).
  Proved helper lemmas: `some_inj`, `no_none_some`.
- Run layer defined: `StepB` (`actual`/`stutter`), `IsMove`, `RunB {state, step}`, `Live`,
  `FairB` (single-thread: for every `now` a `later ≥ now` whose state, when live, is an
  actual move), `Starts_B`, `Runs_B = Starts_B × FairB`, `NoStackFault`, `NoStackAbort`,
  `Ends`, `RequiresToy`, `Keep_B`.
- **Proved run-level projection:** `erased_some : (s : StackState) → ((st) → s ≡ stack_fault
  st → ⊥) → (a : State) × (erase s ≡ some a)` (total: `stack_fault` is vacuous via the
  fault-free premise); `erased_same` (two fault-free proofs give the same erased state);
  `ErasedAt r nf t = (erased_some (r.state t) (nf t)).0`; `stepB_erased : StepB p w B s s' →
  (nf_s) → (nf_s') → Step p (erased s).0 (erased s').0` (actual clause via `project_step`;
  stutter clause uses `Step.pauses` transported across `erased_same`); `ErasedRun p` record
  `{state : ℕ → State; step : (t : ℕ) → Step p (state t) (state (suc t))}`; `project_run :
  (r : RunB p w B inv) → NoStackFault r → ErasedRun p`; `project_run_of_runs : (r) → Runs_B p
  w B inv r → NoStackFault r → ErasedRun p`. **Honest limit:** this is a local `ErasedRun`
  with the matching state/step shape only — no fairness transfer and no goal/outcome transfer
  into `Keep_B` or `RattleMachine.Fairness.Run`/`Terminates` yet.
- **Round-2 match layer (all in `Toy.antt`):** `ToyId`, `ToyCode`, `InToy` (`main_fn`,
  `functions`, `enter_agree`, `enter_all`, `code_toy`, `no_foreign`, `no_system_calls`,
  `no_statics`); `ResMatch` (`rm_ret`, `rm_reserve`, `rm_choose`, `rm_call`), `resmatch_of_res`,
  `ResCtx` (`rc_nil`/`rc_cons`), `LiveMatch` (`lm`), `MatchState` (live → `LiveMatch`;
  halted → `Unit`; `stack_fault` → `Lift ⊥`); `step_match_enter`, `root_lm`, `start_thread_eq`,
  `init_match`, `starts_match`, `stepB_match_enter`, `run_match_enter`; `toy_enter`,
  `step_match` (all seven `StackStep` constructors), `stepB_match`, `run_match`; `no_calls_fault`,
  `no_stack_fault`, `no_stack_abort`, `no_stack_abort_enter`, `no_calls_fault_enter`,
  `no_stack_fault_enter`, `keep_no_faults`, `HasResNoFaults`, `has_res_no_faults`.
  The root-credit lemmas (`root_step_kind`, `root_step_calls`, `root_step_head`,
  `root_fault_guard`, `entry_le_is_root_guard`) and the `used_eq` invariant
  (`used_eq_start/push/restore/_at`, `stack_used_eq`, `used_eq_step`) from round 1 remain.
- **Round-3 fuel/termination layer (`Term.antt`, merged):** `FDeriv` (`fd_ret`, `fd_reserve`,
  `fd_choose`, `fd_call`), `FCtx` (`fc_nil`/`fc_cons`), `LiveFuel` (`lf_ret`/`lf_reserve`/
  `lf_choose`/`lf_call`), `FuelState`/`fuel_state`, `lf_of_fderiv`, `step_fuel_enter`,
  `stepB_fuel`, `run_fuel`, `run_fuel_from`, `live_fuel_pos`, `IsStutter`,
  `move_not_stutter`, `fair_move_later`, `fair_no_infinite_stutter`, `terminates_from_fuel`,
  `run_terminates`, `stackstate_halts`, `ends_exists`; root-fuel layer `RootFuel`,
  `starts_fuel_case`/`starts_fuel`, `run_terminates_toy`, `ends_exists_toy`, `rootfuel_P0/P1/P3`,
  and at `f529373` `rootfuel_P2` with `p2_fuel`/`p2_rec_fd`/`run_terminates_P2`/`ends_exists_P2`
  (P2 at the universal threshold 8256 via `P2_universal`),
  `p3_call4_fd`/`p3_call5_fd`/`p3_branch_fd`, `run_terminates_P0/P1/P3`; first-actual-move
  wrappers `scan_offset`, `scan_first`, `first_move_to_dead`, `first_actual`, `starts_data`,
  `stepB_actual_step`, `root_first_step`, `first_actual_root`; ending witnesses
  `abort_tag`/`outcome_abort_tag`/`ne_table_stack`/`may_end_as_ret0`/`may_end_as_table`,
  `halts_live_returned`, `ending_clause_ret0`/`ending_clause_table`. **Limits recorded in
  `Term.antt`:** `RootFuel` is a separate certificate not tied to `ResProof`; `ToyRes` was not
  mechanized; `RootFuel` is complete for P0–P3 (`rootfuel_P2` at 8256 via `P2_universal` at
  `f529373`, vacuous over legacy `InToy`); a full ending classification and `Keep_B`/`HasRes` assembly
  remain open.
- **Replay layer (`Replay.antt`, 79 → 85 declarations, 2026-12-24):** `StackStepE` embeds the
  seven old `StackStep` constructors as `old` and adds `performs`, `violates`,
  `calls_platform` (one `cond` target covering exit and await-reply), `misuses_platform`,
  `cleans_up`, `wakes_up`, `exhausts_any`; `StepBE`/`RunBE`/`FairBE`/`Runs_BE`/`EndsE`/
  `Keep_BE` are the extended run shapes; `project_stepE` projects all extended constructors.
  `NotStackExhaustStep` is `⊥` exactly at `StepBy.exhausts {kind = stack_overflow}`;
  `NoSpawnStep` excludes `spawns`/`spawn_fails`; `CallFits`/`CallFitsState` require
  `st.used + w callee.id ≤ B` at call moves; `FramesMirror` is `used ≡ frame_sum frames` ×
  `FrameWeights` × `length frames ≡ length (thread_callers thread)`; `MIRRun`/`FairMIR`/
  `ReplayResult` are defined. Proved: `replay_step`, `replay_run`, `for_frame_exhaust_rejected`,
  `call_over_budget_rejected`, `p0_replay_of_run`, `small_replay_example`. The 989 batch adds
  `OldBy`/`OldMIRStep`/`OldStepE`/`OldStepBE` (`OldBy` excludes `performs`...`spawn_fails`,
  `OldMIRStep` excludes `wakes_up`/non-old), `replay_by_old`/`replay_step_old`, and moves
  `OldStepE`/`OldStepBE` here from `Theorem1Closed`. Toy `StackStep` is untouched. Limits: no
  concrete P0 `Program`/`InToy` run; `NotStackExhaustStep` not derivable from `InToy`/`ToyCode`
  alone (toy frame nodes are stack-exhaust sites).
- **`KeepBE.antt` (89 declarations, 2026-12-24, commit `503de89`; report
  [`research/keepbe-2026-12-24.md`](research/keepbe-2026-12-24.md)):** toy invariant
  `ToyCallers`/`ToyThread`/`ToyStateInv`; `toy_step_inv`, `toy_inv_start`, `toy_run_inv`,
  `toy_run_old`, `toy_no_spawn`; `old_to_nse` + `toy_nse_to_old` (for toy states
  `NotStackExhaustStep ↔ OldMIRStep`); `live_match_call_fits`/`match_call_fits` discharge
  `CallFits` from the `ResProof` credit invariant; `replay_node_credit`/
  `replay_transition_credit`; `replay_run_res`/`replay_has_res` return the four `Keep_BE`
  clauses with **no old-only premise, no `CallFitsRun`, no `NoSpawnStep`** (only
  `NotStackExhaustStep` on the MIR run); fairness bridge `runOf`, `toy_in_calls_false`,
  `toy_is_runnable`, `mover_some_schedules`, `fair_to_fairMIR` (trusted `IsFair` → `FairMIR`),
  `fairMIR_to_fairBE`, `fair_to_fairBE`, `may_block_toy`, `fair_to_fairBE_may_block`, and
  `replay_has_res_fair` (trusted `IsFair (may_block it) (runOf r)` → `Keep_BE` clauses);
  `keep_BE_false` (with `badStateOf`/`badStepOf`/`badRunOf`/`badFairOf`) shows `Keep_BE`
  quantified over arbitrary `RunBE` is **false as stated**: a toy frame node is
  `reserve for_frame`, `runs_out` is `some stack_overflow`, so `exhausts_any` violates
  `NoStackAbortBE`. **Open:** `NotStackExhaustStep` remains the exact run hypothesis (not
  derivable from `InToy`/`ToyCode` alone; the other three stack sites are excluded by
  `ToyCode`); executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`); concrete
  `Program`/`InToy`/`ResProof`/`T1Hyp_toy` inhabitants; `L2Sim`/`Valid` bridge;
  `L3`/`NoResidualAbort`/`MayEndAs` inhabitants.
- **Late-batch bridge (`Theorem1Closed.antt`, now 12 declarations after `OldStepE`/
  `OldStepBE` moved to `Replay.antt`, 2026-12-24; report
  [`research/thm1-wire-2026-12-24.md`](research/thm1-wire-2026-12-24.md)):** `NoStackFaultBE`,
  `NoStackAbortBE`, `EndsAsK_E`, `EndsTotalE`; `replay_keep_BE : MIRRun → Starts_B →
  NotStackExhaustStep → NoSpawnStep → CallFitsRun → FairMIR → RequiresToy → Keep_BE →
  (rB : RunBE) × Runs_BE rB × NoStackFaultBE rB × NoStackAbortBE rB × EndsAsK_E K rB ×
  EndsTotalE K rB`; old-only bridge `old_to_stepB`, `old_is_move`, `old_runB`, `old_runs_B`,
  `old_keep_BE`; inside the `Resources`/`Table` section, `has_res_old_keep_BE` (uses
  `has_res_HasRes`, `Keep_B`, `old_keep_BE`) and `replay_has_res_old` (composes `replay_run`
  with `has_res_old_keep_BE`). **Open:** the `old` premise (every replayed step is
  `OldStepBE`) is not derivable from `replay_run`; `Keep_BE`/`HasRes` over the extended
  `StepBE` repertoire without run hypotheses is open (`keep_BE_false` shows the unrestricted
  form false); `Keep_BE` for `K_toy` is not proved directly. `KeepBE.replay_has_res` is the
  per-run replacement (needs `NotStackExhaustStep`).
- **`HasRes.antt` (89 → 90 declarations):** adds `toycode_root_call_eq` (callee id/generic
  args/result/next/tree fields); visibility-only `pub` on `choose_eq`/`toycode_root*`.
- **`ToyProgram.antt` (35 declarations, commit `9e0d50b`; report
  [`research/l2sim-inhabit-2026-12-24.md`](research/l2sim-inhabit-2026-12-24.md)):** concrete
  `leafDecls`, `leafFunction`, `leafCode`, `leafProgram` (and `leafProgram_functions_zero`);
  `intoy_uninhabited : (p : Program) (code : CodeTable) → InToy p code → ⊥`; supporting tree
  discriminators `nodeTag`, `toyRoot`, `toyKind`, `toyRootTag`, `toyIndexTag`, `frameChild`,
  `frameChildTree`, `frame_child_eq`, `tablesTree`, `toyNotTablesAt`, `toyNotFaultAt`,
  `toyNotTablesFrameAt`, `toyNotFaultFrameAt`, `toyNoTablesFrame`, `toyNoFaultFrame`,
  `toyNoFault`, `toyNoTables`, `fault_bind`, `boolCases`, `only_if_false`, `builds_zero_param`,
  `context_of_none_param0`, `denotationBody`, `denotation_false_fault`,
  `denotation_true_tables`. **Legacy `InToy` is uninhabited**, so legacy-premise theorems are
  vacuous; the implication statements themselves are not refuted.
- **`InToyFix.antt` (60 → 62 declarations, commit `503de89`; 62 at `a116825`; reports
  [`research/intoy-fix-2026-12-24.md`](research/intoy-fix-2026-12-24.md),
  [`research/port-intoyr-2026-12-24.md`](research/port-intoyr-2026-12-24.md)):** repaired
  wrapper-aware relation `InToyR` parameterised by `Admitted`; `tablesLayer`/`wrap`/
  `leafBody`/`wrap_res`/`wrap_code_toy`/`enter_agreement`/`enter_code_toy`; widened grammar
  `ToyCodeW` (`tw_ret`, `tw_frame`, `tw_tables`, `tw_choose0`, `tw_choose1`, `tw_call`) with
  `toycode_to_W`; `NilArgs`; concrete `leafInToy` (`builds_tables = false`) and
  `leafInToyTables` (`builds_tables = true`), leaf denotations `frame ret0` /
  `frame (tablesLayer ret0)`, `leaf_wrap_false_code`/`leaf_wrap_true_code`; concrete
  `leafResProof : (B) → ResProof T zero_w leafBody K_toy NilArgs B`, `leaf_wrapped_res`,
  `leaf_wrapped_res_tables`. Legacy `Toy.InToy` untouched/deprecated. **`a116825` adds the
  admitted-call invariant to the relation:** `ToyCodeA` (`ta_ret`, `ta_frame`, `ta_tables`,
  `ta_choose0`, `ta_choose1`, `ta_call`), `CodeAdm`, `InToyR.code_adm`; `leafInToy`/
  `leafInToyTables` set `code_adm = λ g args toyid. ta_ret`; `leafProgramT` made `pub`
  (60 → 62 declarations). **Open:** legacy `Toy.InToy` and legacy theorems remain untouched and
  vacuous; `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`; old `codeP0`–`codeP3` have
  no concrete `InToyR` inhabitants (`P03Concrete` proves P0 blocked and documents P1–P3
  blockers; new non-empty-argument `puInToy` supplied; P0–P3 threshold realizations
  unachieved); no concrete `Runs_B`/`FairB`/`Starts_B` leaf run in `PortR`;
  concrete `Theorem1` witness open.
- **`PortR.antt` (171 declarations, commit `a116825`; report
  [`research/port-intoyr-2026-12-24.md`](research/port-intoyr-2026-12-24.md)):** wrapper-aware
  match/HasRes layer over `InToyR`: `ToyResR` (both `for_frame` and `for_tables` reserves),
  `ResMatchR` (`rmr_ret`/`rmr_reserve`/`rmr_choose`/`rmr_call` with `ToyCodeA` licenses),
  `ResCtxR` (`rcr_nil`/`rcr_cons`), `LiveMatchR` (`lmr`), `MatchStateR`; `wrap_res_toyres`,
  `resmatchR_of_res_codeA`, `toy_res_of_codeA`; `step_match_R_enter`/`step_match`/`stepB_match`/
  `run_match`, `root_lm`/`init_match`/`starts_match`, `no_calls_fault`/`no_stack_fault`/
  `no_stack_abort`/`keep_no_faults`/`has_res_no_faults`; `theightR` (three-unit credit on
  `d_call`, `theight_wrap_le`), `ctx_fuelR`/`toy_fuelR`/`step_toy_enter`/`stepB_toy`/`run_toy`/
  `terminates_from_toy`/`run_terminates_toy2`/`ends_exists_toy2` (no `RootFuel`);
  `ending_toy`/`ending_toy_at_R`; `has_res_toy`/`has_res`/`HasResR`/`has_res_HasRes`;
  `RequiresToyR`/`Keep_BR` parameterised by `Admitted`; concrete `leafInvR`/`leafRequiresR`,
  `leaf_keep_R : (B : ℕ) → Keep_BR PortNilArgs leafProgram port_zero_w K_toy B` and
  `leaf_keep_tables_R : (B : ℕ) → Keep_BR PortNilArgs leafProgramT port_zero_w K_toy B`.
  **Open:** legacy `Toy.InToy` and legacy theorems untouched/vacuous; legacy
  `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy` (the `InToyR` ports are in
  `PortR2.antt`); old `codeP0`–`codeP3` have no concrete `InToyR` inhabitants (`P03Concrete`
  proves P0 blocked and documents P1–P3 blockers; new non-empty-argument `puInToy` supplied;
  P0–P3 threshold realizations unachieved); no concrete
  `Runs_B`/`FairB`/`Starts_B` leaf run in `PortR`/`PortR2`; `HasRes`/`Keep_BR` for
  arbitrary `K` open; `InToyR` record shape changed (`code_adm`).
- **`PortR2.antt` (124 declarations, commit `1f3068e`; report
  [`research/portr2-2026-12-24.md`](research/portr2-2026-12-24.md)):** `InToyR` port of the
  old-only replay / `Keep_BE` / fairness / Theorem 1 wiring. `ToyCallersR`/`ToyThreadR`/
  `ToyStateInvR`, `toy_step_inv_R`/`toy_inv_start_R`/`toy_run_inv_R`/`toy_run_old_R`/
  `toy_no_spawn_R`; `TableExhaustStep`, `ToyOldStep` (`tos_old`/`tos_table`), `replay_step_R`
  (a `for_tables` exhaust is replayed as the old decorated `table_exhausts` step, so every
  replayed step is `OldStepBE`), `toy_step_old_MIR_R`/`toy_run_old_MIR_R` (literal
  `OldMIRStep` corollary under `¬ TableExhaustStep`); `live_match_call_fitsR`/
  `match_call_fitsR`; `replay_run_res_R`/`replay_has_res_R`, `has_res_old_keep_BE_R`,
  `old_keep_BE_R`, `Keep_BE_R`; fairness bridge `runOfR`/`fair_to_fairMIR_R`/
  `fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`may_block_toy_R`/`fair_to_fairBE_may_block_R`/
  `replay_has_res_fair_R`; negative `keep_BE_R_false` (`Keep_BE_R` over arbitrary `RunBE` has
  no inhabitant at a frame node). Theorem 1R: `ExplainsR`, `L2ModelR`, `L3WitnessR`,
  `L3ModelR`, `T1HypR`, `T1HypR_toy`, `T1CoreR`, `T1HypR_close`, `T1GuaranteeR`,
  `T1ConclusionR`, `theorem1_restricted_R`, `theorem1_restricted_closed_R`,
  `theorem1_at_witness_R`, `theorem1_at_witness_core_R`, `theorem1_at_witness_toy_R`,
  `theorem1_with_mir_keep_R`; L3 aliases `HypL3R`/`HypToyL3R`/`L3ModelL3R`/`ConclL3R` and
  `theorem1_l3_R`/`theorem1_l3_toy_R`. Concrete leaf: `leafRowToyw`/`leafResProofToyw`,
  `leaf_keep_toyw_R : (B) → 64 ≤ B → Keep_BR PortNilArgs leafProgram toy_w K_toy B`,
  `leafWitnessR`, `leafHypR_toy_from`, `leafT1CoreR_from`, `theorem1_leaf_toy_R`,
  `theorem1_leaf_toy_R_core` (all fields concrete except `NoResidualAbort K_toy leafProgram`),
  `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl` that the conclusion's invocation/run are
  `leafInvR`/`leafRun`), `theorem1_leaf_toy_R_from_L3`; witness layer
  `not_keep_BR_of_fault_run`, `witness_fails_keep_BR`, `witness_fails_keep_BR_leaf`
  (`Keep_BR` empty for `B < 64` at the leaf; threshold 64 sharp with `leaf_keep_toyw_R`).
  **Open (before `LeafClose`):** `NoResidualAbort K_toy leafProgram` (sole hypothesis of
  `theorem1_leaf_toy_R_core`; closed by `LeafClose.lcLeafNoResidual`); `is_built`/
  `handshake_code` universal over `Exec` in `theorem1_leaf_toy_R` (refuted by `LeafClose`);
  `theorem1_l3_toy_R` takes `hseq : SequentialSubset p`, `L3ModelL3R`, `HypToyL3R`;
  `replay_has_res_fair_R` takes `InToyR`, `ResProof ... K_toy`, `MIRRun`, `Starts_B`,
  `NotStackExhaustStep`, `IsFair (may_block it) (runOfR T r)`, `RequiresToyR` (instantiated
  at the leaf by `LeafClose.lcLeafReplay` with concrete `lcMirRun`/`lcFairMIR`/`lcFairRun`/
  `lcStartsB`); `Keep_BR`/`HasRes` for arbitrary `K` open; legacy
  `KeepBE`/`Replay`/`Theorem1`/`Theorem1Closed`/`Theorem1L3` intact
  and legacy-`InToy` shaped; visibility-only `pub` changes in `PortR`/`ConcreteT1`/
  `Theorem1L3`/`Witness`; `InToyR` record shape unchanged.
- **`ConcreteT1.antt` (87 declarations, commit `ff8908f`; report
  [`research/concrete-t1-2026-12-24.md`](research/concrete-t1-2026-12-24.md)):** concrete leaf
  pieces `leafBodyC`/`NilArgsC`/`flatCertC`/`callCodeC`/`leafPlacement`; concrete 4-step leaf
  run `leafRun : RunB leafProgram toy_w 64 inv0` (`leafStep0`–`leafStep3`, `leafRootEnter`,
  `leafRetRoot`, `leafPureRoot`, `leafStarts`, `leafFair`, `leafRuns`); non-vacuous
  `leafKeepConcrete` (no-fault, no-abort, full ending and total-ending clauses) with
  `leafNoStackFault`/`leafNoStackAbort`/`leafEnding`/`leafTotalEnding`/`leafEndsShape`;
  concrete `leafInToyC`, `leafResProofNil`/`leafResProofToyArgs`/`leafResProof64`,
  `leafTableAgree`/`leafSequential`/`leafTotal`/`leafSide`/`leafRequires`; concrete L3 fields
  `leafPreamble`/`leafExec`/`leafHandshakeCode`/`leafBuilt`/`leafInput`/`leafErun`/
  `leafFairNonKilled`/`leafHandshakeOk`/`leafEnvLedger`/`leafRunOf`/`leafMayEnd`/`leafWitness`/
  `leafExplains`; `LeafT1Concrete`/`leafT1Concrete` (six of nine `T1Hyp_toy`-shaped fields
  concrete with `in_toy` repaired to `InToyR`), `T1HypR_toy`/`leafHypR_from`,
  `leafHypToyL3_uninhabited`, `theorem1_leaf_toy` (all run/process premises concrete;
  conditional on `L3m : L3ModelL3` and `H : HypToyL3`). **Open (before `LeafClose`):**
  `T1HypR_toy.is_built` and `.handshake_code` are universal over arbitrary `Exec` (only
  `leafExec` instances proved; refuted by `LeafClose`); `.no_residual : NoResidualAbort K_toy
  leafProgram` not mechanised here (closed in `LeafClose.lcLeafNoResidual`); `Keep_B`/`has_res`/
  `replay_has_res`/`replay_has_res_fair` not instantiated at the leaf (legacy `InToy` premise;
  `RequiresToy` admits singleton args unsupported by `leafFunction.parameters = []`).
- **`Vacuity.antt` (92 declarations, commit `d75d952`; report
  [`research/vacuity-audit-2026-12-24.md`](research/vacuity-audit-2026-12-24.md)):** emptiness:
  `t1hyp_empty : T1Hyp → ⊥`, `t1hyp_toy_empty : T1Hyp_toy → ⊥` (hence `HypL3`/`HypToyL3` empty),
  `keepBE_leaf_false : (K) (B) → Keep_BE leafProgram toy_w K B → ⊥` (unconditional, no `InToy`),
  `keepB_leaf_zero_false : (K) → Keep_B leafProgram toy_w K 0 → ⊥`,
  `enter_leaf_never_abortTree` (leaf `henter` empty), `hasRes_witness`/`hasResNoFaults_witness`
  (inhabited vacuously), `theorem1Statement_witness` (inhabited vacuously). Inhabited:
  `startsB_leaf`, `badRunLeaf`/`stutterRun`, `badFairLeaf`, `badRunsLeaf`, `ends_witness`,
  `noStackAbort_stutter`, `requiresToy_witness`, `toyArgs_nil`/`toyArgs_single`, `res_witness`,
  `resRow_witness`, `resMatch_witness`, `resCtx_witness`, `liveMatch_witness`,
  `matchState_witness`, `leafCodeResProof` (`64 ≤ B`), `rootfuel_leaf` (`64 ≤ B`),
  `fderiv_witness`, `fuelState_witness`, `liveFuel_witness`, `probeWitness_witness`,
  `handshakeCode_witness`, `handshakeOk_witness`, `tableAgree_witness`, `isBuilt_witness`,
  `requires_witness`, `side_witness`, `envLedger_witness`, `fairNonKilled_witness`,
  `residualLedger_witness`, `manifestNoResidual_witness`. Unknown/blocked: `SequentialSubset`
  (inhabited at leaf by `ConcreteT1.leafSequential`), `RunOf` (inhabited at leaf by
  `ConcreteT1.leafRunOf`), `NoResidualAbort`, `MeetsClaim_φ`, `L3Model`, general `henter`,
  `Keep_B` at high `B` (legacy shape; `PortR.leaf_keep_R` gives `Keep_BR` for all `B`).
  Later batches settle the leaf side of these: `LeafClose.lcLeafNoResidual : NoResidualAbort
  K_toy leafProgram`, `L3Closure.l3cSequential`/`l3cMeetsClaim` (with `LeafHypPointed`/`T1CoreR`
  inhabited and returned-run-restricted `L3Model` witnesses); general `henter`/`Keep_B` at high
  `B` (legacy shape) remain as listed; `L3ModelL3R` at the leaf is refuted
  (`l3cNotL3ModelL3R`).
- **`L2SimInhabit.antt` (47 declarations, commit `9e0d50b`):** concrete `flatCert`, `callCode`,
  `callRun : ToyRun callCode [] flatCert 64`, `validCall : Valid callCode [] flatCert`,
  `phiAgreeCall`, `validNoCallFaultCall`; `stutterRun : RunB leafProgram toy_w 64 inv0`;
  `callR`; `l2simCall : L2Sim ...` with all eight fields proved; `l2simCallNoStackFault`,
  `l2simCallBundle`; `phiCallBudget`, `mirCallsStep`, `flatCallFitsMir`,
  `concreteFlatCallFits`. **Open/limits:** `callR` is constant across `t` (degenerate
  equality); `stutterRun` lacks `Starts_B`/`Runs_B`/`FairB` (pure stutter, no fair run);
  no genuine halting flat/tree simulation; full `replay_run` hypotheses not discharged.
- **`LeafClose.antt` (80 declarations, commit `8f8487a`; report
  [`research/leaf-close-2026-12-24.md`](research/leaf-close-2026-12-24.md)):** closes the
  remaining leaf hypotheses. `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` via the
  finite reachability invariant `LcReach` (`lr0`–`lr5`), `lcStepReach`, `lcStepsReach`,
  `lcStartEq`, `lcNoAbortKind`, `lcNoAbortAt` (only allowed halt beyond `returned ret0v` is
  `aborted stack_overflow`; heap/table/type/user aborts unreachable). Universal
  `is_built`/`handshake_code` refuted: `lcNotUniversalBuilt`, `lcNotUniversalHandshake`, exact
  obstruction `lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake :
  IsBuiltFrom_φ … → Handshake_code …`. Concrete leaf `lcMirRun : MIRRun leafProgram worldEmpty
  inv0`, `lcFairMIR : FairMIR lcMirRun`, `lcFairRun : (it) → IsFair (may_block it) (runOfR T
  lcMirRun)`, `lcStartsB`, `lcMirNoStackExhaust`; `lcLeafReplay : (it : Assumptions) → …`
  instantiates `replay_has_res_fair_R` at the leaf. Fully closed theorems
  `theorem1_leaf_toy_R_closed : ConclL3R T … leafExec leafErun` and
  `theorem1_leaf_toy_R_closed_keep` (conclusion + replay package, no remaining hypotheses
  beyond `R`, `T`, `it`). `theorem1_leaf_toy_R` and `theorem1_with_mir_keep_R` stay unclosed
  because their `T1HypR_toy` universal fields are false over arbitrary `Exec`; the closed route
  uses `theorem1_leaf_toy_R_core`/`lcLeafReplay`.
- **Remaining for item 3:** `theorem1_leaf_toy_R` and `theorem1_with_mir_keep_R` stay unclosed
  (their `T1HypR_toy` universal `is_built`/`handshake_code` fields are false over arbitrary
  `Exec`; the closed route is `theorem1_leaf_toy_R_core`/`lcLeafReplay`); `hseq :
  SequentialSubset p`, `L3ModelL3R` and `HypToyL3R` in `theorem1_l3_toy_R` in general — at the
  leaf `L3Closure.antt` (52 at `f529373`; 49 at `aaabd75`) refutes `HypToyL3R`/`HypL3R` (`l3cNotHypToyL3R`/
  `l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`) and `L3ModelL3R` (`l3cNotL3ModelL3R` via
  `l3cErunAbort`), inhabits `SequentialSubset leafProgram` (`l3cSequential`; universal refuted
  `l3cNotUniversalSequential`), `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`)
  and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), gives
  returned-run-restricted witnesses (`l3cModelR_returned`/`l3cLegacyModel_returned`/
  `l3cLeafWitnessLegacy`), and closes the leaf conclusion (`l3cLeafConcl`,
  `l3cTheorem1_leaf_from_L3m_only`, `l3cTheorem1_l3_toy_R_leaf`, `l3cLeafFromL3_empty`) while
  unrestricted legacy `L3ModelL3` at the leaf is not refuted and arbitrary-program `L3ModelL3R`
  remains open; legacy `InToy` is
  uninhabited and legacy `Replay`/`KeepBE`/`Theorem1*` still take it (the `InToyR` versions are
  in `PortR2.antt`); old `codeP0`–`codeP3` have no concrete `InToyR` inhabitants (`P03Concrete`
  proves P0 blocked and documents P1–P3 blockers; new non-empty-argument `puInToy` supplied;
  P0–P3 threshold realizations unachieved); `HasRes`/
  `Keep_BR` for arbitrary `K` not proved; `step_match` does not consume `ToyCode`/`code_toy`;
  `MatchState` at `halted` is `Unit`; `FairB`/`FairMIR` are custom toy fairness records,
  bridged to trusted `IsFair` via `fair_to_fairMIR`/`fair_to_fairMIR_R` under the toy
  invariant/`may_block`; exact `Run`/`Starts_B`/`Terminates` packaging remains `[check]`.

### Item 2 — `Allow` and `⊢_res`

**`ResProof` is a family over all admitted arguments; P0–P3 are universal over `ToyArgs`;
P2 has a universal positive and threshold at `B ≥ 8256`; stored negatives exist; `GapsOK` is
strict. The `Allow` ghost-cell pile, split and load-bearing `spend` are merged in the main
library; `ResourcesInst.antt` (25) constructs a concrete `modelR`/`modelT` from
`RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates the `Allow` moves,
`res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`,
`leaf_keep_R_model` and `has_res_model`, closing the "no concrete `Resources`/`Table` model
instance" residual; `H1Link.antt` (34 at `f529373`; 33 at commit `76e1a9f`; adds `AllowSoundSt_used`) adds concrete carrier semantics
`AllowHolds n g` (`modelR.Carrier`), `AllowPossible n := Possible (Allow modelT n)`,
`allow_possible : (n : ℕ) → AllowPossible n`, carrier moves `AllowHolds_drop`/
`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`, the credit link
`AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/`AllowSoundSt_zero`/
`AllowSoundSt_calls`/`model_live_sound`, and the `Saved`/`CtxPossible` split/rejoin invariant
(`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`CtxPossible_allow`/
`model_ctx_nil`), so the possibility-level stack-credit link from `Allow modelT n` to
`StackThread.used`/`B` is proved; remaining H1 caveats are the cell-level iff/countermodel
(blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/
`table_at` private; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and
concrete-state `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible` and
`StepBMatchPossible` are proved in `H1StepMatch.antt` 9; model-level `AllowSoundSt` is
threaded through both by `H1StepSound.antt` 2; the single-term attempt hit kernel
`ResourceLimit` at 18 and 20 GiB; call/return semantics are `CtxPossible_call`/
`CtxPossible_return`), and universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`).**

- `Allow.antt` (round 3, 6 declarations): section over `{R : Resources}` and `(T : Table ℕ)`;
  `Allow T n = each_below n (λ i. variable T i whole zero)` (a pile of `n` whole cells);
  private `drop_cells` consumes `w ≤ m` structurally; `allow_spend : w ≤ m → Allow T m ⊢ upd
  (Allow T (m - w))` weakens the pile by dropping the top `w` cells and uses only `along`,
  `second`, `unchanged` (no `Ghost.change`); `Top T k w = each_below w (λ j. variable T (k + j)
  whole zero)` is the caller's saved slice; `allow_split : w ≤ m → Allow T m ⊢ upd (Allow T
  (m - w) ∗ Top T (m - w) w)` (via `each_cut`); `allow_rejoin : Allow T k ∗ Top T k w ⊢
  Allow T (k + w)` (via `each_append`). There is no strengthening law: a restore term cannot
  be derived. `Allow.antt` keeps `Allow`/`Res` section-parameterized over a `Table ℕ`; the
  concrete semantic `Resources`/`Table` instance is constructed in `ResourcesInst.antt` (25
  declarations, commit `1270a29` on top of `30e077f`; reports
  [`research/resources-instance-2026-12-25.md`](research/resources-instance-2026-12-25.md),
  [`research/modelp-2026-12-25.md`](research/modelp-2026-12-25.md),
  [`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)):
  `modelW = a_table ℕ zero`, `model = build_model modelW` from trusted
  `RattleSep.Proofs.Model`, closed `modelR : Resources`, public instance `modelResources`,
  `modelT : Table ⦃R = modelR⦄ ℕ`; `allowModel n = Allow ⦃R = modelR⦄ modelT n` with
  `allowModel_zero ≡ emp`; `allow_spend_model`, `allow_split_model`, `allow_rejoin_model` and
  ground `allow_spend_96_32`, `allow_split_96_32`, `allow_rejoin_64_32`; `res_ret_model :
  Res ⦃R = modelR⦄ modelT toy_w codeP0 0 0 ret0`; `P0_model : ResProof ⦃R = modelR⦄ modelT
  toy_w codeP0 K_toy ToyArgs 96`; `leaf_keep_R_model : Keep_BR PortNilArgs leafProgram
  port_zero_w K_toy 64`; `has_res_model : HasRes ⦃R = modelR⦄ modelT p w code K_toy B`; the
  1701 batch adds `P1_model` (all `B ≥ 112`), `P2_model` (per-`x`, `x < 256`,
  `B ≥ 64 + (x + 1) * 32`), `P3_model` (all `B ≥ 104`) and `rowP0_model`–`rowP3_model`. The
  specific H1 audit residual "no semantic `Resources`/`Table` model instance is constructed"
  is closed (stop trigger (b) not fired; the model is the trusted generic model from
  `RattleSep.Proofs.Model.build_model`, not a bespoke interpretation of the toy's allowance
  cells). `H1Link.antt` (34 at `f529373`; 33 at commit `76e1a9f`; adds `AllowSoundSt_used`) supplies the concrete carrier semantics and the
  stack-credit link: `AllowHolds n g` (the semantic truth of `allowModel n` at `no_accesses`
  on `g : modelR.Carrier`), `AllowPossible n`, `allow_possible : (n : ℕ) → AllowPossible n`,
  `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`,
  `AllowCredit`/`AllowCredit_calls`, `AllowSound`/`AllowSound_zero`, `AllowSoundSt`/
  `AllowSoundSt_zero`/`AllowSoundSt_calls`, `model_live_sound` (from a `LiveMatch` carrying
  `LivePossible` to `AllowSoundSt B st`), `AllowPossible_drop`/`AllowPossible_drop_model`, and
  the `Saved`/`CtxPossible` invariant (`CtxPossible_nil`/`CtxPossible_call`/
  `CtxPossible_return`/`CtxPossible_allow`/`model_ctx_nil`); no trusted file edited. Still
  open: the cell-level iff ("`Allow modelT n` iff cells `0..n-1`") and semantic countermodel
  for the old restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier
  cells/`holds`/`table_at` are private — exact needed trusted lemma: public `holds_table_cells`
  or public carrier access/constructor or public `not_restore`, in
  [`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)) and concrete-state
  `AllowSound` (specific carrier state `g`) threading; the all-constructor
  `step_match_enter` wrapper theorem is proved (`StepMatchPossible` and `StepBMatchPossible`
  in `H1StepMatch.antt` 9; the single-term route hit kernel `ResourceLimit` unfolding
  `each_below` at 18 and 20 GiB; call/return semantics are `CtxPossible_call`/
  `CtxPossible_return`), and model-level `AllowSoundSt` is threaded through every live-to-live
  `StepMatchPossible`/`StepBMatchPossible` step by `H1StepSound.antt` 2; all four P-code tables have
  concrete `ResProof`/`ResRow` instances (`P0_model`–`P3_model`, `rowP0_model`–`rowP3_model`),
  but universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`);
  `has_res_model` is the
  model-only `HasRes` result, while legacy `InToy` is uninhabited
  (`ToyProgram.intoy_uninhabited`), so `has_res` cannot be applied to a concrete
  legacy-`InToy` inhabitant. The separate `research/drafts/Allow.antt` file is
  the historical 221-declaration isolated-check draft; the merged module is its pile plus
  `Top`/`allow_split`/`allow_rejoin`.
- `ResJudge.antt` (4 declarations): `CodeTable = (g : FunctionId) → List Value → Tree (Op ⊕
  Call) Value`; section `{R} (T : Table ℕ)`. `Res w code g n t` indexed data with:
  - `d_ret`: `Res w code g n (pure v)`;
  - `d_reserve`: accepts any `Room`, allowance unchanged;
  - `d_choose`: all choices at the same allowance `n`;
  - `d_call`: carries `le : w callee.id ≤ n`, an explicit
    `spend : Allow T n ⊢ upd (Allow T (n - w callee.id) ∗ Top T (n - w callee.id) (w callee.id))`
    (built with `allow_split`/`allow_spend`), `callee_ok : Res w code callee.id (n - w
    callee.id) (code callee.id args)`, and `then_ok : (v) → Res w code g n (next v)`.
  `ResRow w code g args` has `need : ℕ` and `body : (n) → need ≤ n → Res w code g n
  (code g args)`. `ResProof w code K (Admitted : List Value → Type 0) B` has `entry_le : w 0 ≤ B`,
  `row : (args) → Admitted args → ResRow w code 0 args`, and pointwise `entry_need : (args) →
  (h : Admitted args) → (row args h).need ≤ B - w 0`. The old arbitrary `args`/`row0` fields
  are gone.
- `Toy.antt` (124 declarations): weight table `toy_w` with 0 main = 64, 1 f = 32, 2 loop = 48,
  3 rec = 32, 4 g1 = 40, 5 g2 = 24, others 0; `K_toy : Claim {0, 0}` (always `Unit {0}`,
  `ensures = status ≡ zero`, `may_panic = false`, `total = some usual_assumptions`,
  `detaches = false`, `limit = none`). Four code tables (`codeP0`–`codeP3`), trees built
  explicitly (`frame` = reserve `for_frame` then `t`; `call_tree`; P1 three-trip loop via three
  `loop_step`/`d_choose (fin 0)` steps; P2 recursion on `int u8 (pos x)`; P3 `choose (fin 1)`
  with `p3_at` branching to calls of 4 and 5). `ToyArgs [] = Unit`, `ToyArgs [int u8 (pos x)] =
  x < 256`, otherwise `⊥`; `RequiresToy` constrains callee id, generic args, `inv.arguments`,
  and the `u8` result.
- Proved thresholds (all total, no holes; `Admitted := ToyArgs`):

  | Case | Theorem type | Threshold |
  |---|---|---|
  | P0 | `(B : ℕ) → 96 ≤ B → ResProof T toy_w codeP0 K_toy ToyArgs B` | `96 = 64 + 32` |
  | P1 | `(B : ℕ) → 112 ≤ B → ResProof T toy_w codeP1 K_toy ToyArgs B` | `112 = 64 + 48` |
  | P2 | `P2 : (x : ℕ) → x < 256 → (B : ℕ) → 64 + (x + 1) * 32 ≤ B → ResProof T toy_w codeP2 K_toy (P2Args x) B`; `P2_universal : 8256 ≤ B → ResProof ... ToyArgs B` | per-`x` `64 + (x+1)·32`; universal `8256` |
  | P3 | `(B : ℕ) → 104 ≤ B → ResProof T toy_w codeP3 K_toy ToyArgs B` | `104 = 64 + 40` |

  Supporting declarations: `ret0_res`, `frame_res`, `leaf_res`, `rowP0`, `rowP1`,
  `loop1_res`–`loop3_res`, `rec_need`, `rec_need_eq : rec_need x ≡ 32 * x`, `rec_body`,
  `rec_row`, `rowP2`, `rowP2_nil`/`rowP2_single`/`rowP2_any`/`rowP2_any_need`, `P2_root_need`,
  `p3_call4`, `p3_call5`, `p3_branch_res`, `rowP3`. P2's `entry_need` uses
  `subst (λ k. 32 + k ≤ B - 64) (sym (rec_need_eq x)) omega`; all other side conditions
  close with `omega` (ℕ arithmetic including multiplication). Call derivations in `Toy.antt`
  are written with the split `spend` form (`allow_split` + `allow_rejoin` are consumed in the
  match layer).
- **Threshold necessity (all unconditional):**
  - `P0_need : ... → 32 ≤ n`; `P0_threshold : (B : ℕ) → ResProof T toy_w codeP0 K_toy ToyArgs
    B → 96 ≤ B`.
  - `P1_need : ... → 48 ≤ n`; `P1_threshold : ... → 112 ≤ B`.
  - `P3_need : ... → 40 ≤ n`; `P3_threshold : ... → 104 ≤ B`.
  - `P2_need : (x : ℕ) (n : ℕ) → Res T toy_w codeP2 3 n (codeP2 3 [ Value.int u8 (pos x) ])
    → 32 * x ≤ n`; `P2_threshold : (B : ℕ) → ResProof T toy_w codeP2 K_toy ToyArgs B →
    8256 ≤ B`; `P2_threshold_args` remains as the per-`x` form.
  - `P*_threshold` extracts the root row via `(p.row args h).body (B - 64)
    (p.entry_need args h)`; `omega` closes the arithmetic.
- **Negatives (stored and checked in `Toy.antt`):** `no_P0_at_64` (N2a), `no_P2_at_96`
  (N2b and the old counterexample), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`,
  `no_P2_x1_at_96`. The ad hoc `Neg.antt` arithmetic probe is superseded by these.
- **Deviations from the design rules:** no generic `res_ret`/`res_reserve`/`res_choose`/
  `res_call`/`res_step` rules over arbitrary `Program`; no `Rule.Logic` instance; no
  `Leading.Leads`/`ResLeads`; no `Measure` or `α : ℕ → Measure`; `Res` is parameterized by
  an explicit `CodeTable`, not tied to Rattle `Program`/`Function`/denotation; `ResProof`
  carries root rows only (callee derivations are embedded inline through `d_call`); P1 is a
  finite unrolling and P2 is structural recursion on `x` (`rec_body`), not a
  least-fold/measure derivation. Every subtraction (`n - w callee.id`, `m - w`, `B - w 0`,
  `st.used - fr.1`) is paired with an explicit `≤` premise (`le : w callee.id ≤ n`, `w ≤ m`
  in `allow_spend`, `entry_le : w 0 ≤ B`, `le : fr.1 ≤ st.used`), so no rule produces
  `m - w` without a guard. `[check]`: the guard is a separate premise rather than a
  syntactic side condition embedded in the `-` term; the H1 residual "missing concrete
  `Resources`/`Table` model instance" is closed at the instance level by `ResourcesInst.antt`
  (concrete `modelR`/`modelT` from `build_model (a_table ℕ zero)`, `allowModel`/
  `allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, `res_ret_model`,
  `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`,
  `has_res_model`), while the semantic link from `Allow modelT n` to `StackThread.used`/`B`/`w`
  is now proved at the possibility/credit level by `H1Link.antt` (33, commit `76e1a9f`:
  `AllowHolds` on `modelR.Carrier`, `AllowPossible`/`allow_possible`, `AllowHolds_*` moves,
  `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/
  `model_live_sound`, `Saved`/`CtxPossible` split/rejoin invariant); the cell-level iff and
  semantic countermodel for the old restore remain open (blocked: `RattleSep.Proofs.Model`
  exports only `build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted
  lemma in [`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)), as does
  concrete-state `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible`/
  `StepBMatchPossible` are proved in `H1StepMatch.antt` 9; model-level `AllowSoundSt` is
  threaded through both by `H1StepSound.antt` 2; the single-term route hit kernel
  `ResourceLimit` unfolding `each_below` at 18 and 20 GiB; call/return semantics are
  `CtxPossible_call`/`CtxPossible_return`); universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`).

### Item 3 — `Keep_B` and `has_res`

**`has_res` is proved for `K_toy` under the repaired `InToyR` (`PortR.antt`, 171 declarations):
`has_res : InToyR p code Admitted → ResProof T w code K_toy Admitted B → Keep_BR Admitted p w
K_toy B`, with `has_res_toy`, `HasResR`, `has_res_HasRes`, and concrete non-vacuous
`leaf_keep_R : (B : ℕ) → Keep_BR PortNilArgs leafProgram port_zero_w K_toy B` and
`leaf_keep_tables_R` for `leafProgramT` (`leafInvR`/`leafRequiresR`). `PortR2.antt` (124)
ports the old-only replay/`Keep_BE`/fairness/Theorem 1 wiring to `InToyR`
(`replay_run_res_R`/`replay_has_res_R`/`replay_has_res_fair_R`, `T1HypR`/`T1CoreR`/
`theorem1_restricted_R`, `leaf_keep_toyw_R` for `64 ≤ B`, `theorem1_leaf_toy_R_core` with only
`NoResidualAbort K_toy leafProgram` remaining, `witness_fails_keep_BR_leaf` for `B < 64`).
`LeafClose.antt` (80) closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`), refutes
the universal `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/
`lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake`), supplies concrete leaf
`lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and
proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no
remaining hypotheses beyond `R`, `T`, `it`). `L3Closure.antt` (52 at `f529373`; 49 at `aaabd75`) refutes `HypToyL3R`/`HypL3R`
and `L3ModelL3R` at the leaf (`l3cNotHypToyL3R`/`l3cNotHypL3R`/`l3cNotL3ModelL3R`), inhabits
`LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram`
(`l3cSequential`, universal refuted) and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec`
(`l3cMeetsClaim`), and supplies returned-run-restricted witnesses
(`l3cModelR_returned`/`l3cLegacyModel_returned`); `ResourcesInst.antt` (25) instantiates
`has_res_model` at the concrete `modelT` (model-only; legacy `InToy` remains vacuous).
`P03Concrete.antt` (83, commit `4c6d887`) proves old `codeP0`–`codeP3` cannot get concrete
`InToyR` inhabitants (P0 formally blocked by `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3
blockers documented: handled-call continuation, P2 recursion calls, P1 state-dependent
`loop3`, P3 `choose (fin 1)` not MIR-producible) and supplies a new concrete non-vacuous
`InToyR` inhabitant with non-empty arguments, `puInToy : InToyR puProgram puBody OneU8`
(`OneU8 args = args ≡ (ret0v ∷ [])`), with `puRequires : RequiresToyR OneU8 puInv`,
`puResProof`, `pu_keep_R : (B : ℕ) → Keep_BR OneU8 puProgram pu_zero_w K_toy B` (via
`PortR.has_res`) and `puHasRes` (via `PortR.has_res_HasRes`); its code is trivial `ret0`, and
P0–P3 threshold realizations for concrete programs remain unachieved.
The legacy `HasRes.antt` (90) `has_res : InToy p code → ResProof T w code K_toy ToyArgs B →
Keep_B p w K_toy B` remains checked but is vacuous: `ToyProgram.antt` (35) proves
`intoy_uninhabited : (p : Program) (code : CodeTable) → InToy p code → ⊥`. `InToyFix.antt`
(62) defines the inhabited, wrapper-aware `InToyR` (`leafInToy`, `leafInToyTables`,
`leafResProof`, `code_adm`/`ToyCodeA`/`CodeAdm`). `ConcreteT1.antt` (87) supplies a concrete
4-step leaf run (`leafStarts`/`leafRun`/`leafFair`/`leafRuns`), `leafKeepConcrete` (no-fault,
no-abort, full ending and total-ending clauses), concrete leaf `ResProof`s, concrete L3
fields, `T1HypR_toy`/`leafHypR_from`, `leafHypToyL3_uninhabited` and `theorem1_leaf_toy`.
`Vacuity.antt` (92) proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Keep_BE` for
`leafProgram` empty for all `K`/`B` (`keepBE_leaf_false`), `Keep_B` at `B = 0` empty
(`keepB_leaf_zero_false`), leaf `henter` empty, and `HasRes`/`HasResNoFaults` inhabited only
vacuously. O2/O5/O6/O7 are closed for `K_toy` (legacy `HasRes.antt` and ported `PortR.antt`);
`HasRes` and `Keep_BR` for arbitrary `K` are not proved. `KeepBE.antt` (89) proves per-run
`replay_has_res`/`replay_has_res_fair` (needs `NotStackExhaustStep`), bridges `IsFair` to
`FairMIR`/`FairBE`, and discharges `CallFits`; `keep_BE_false` shows `Keep_BE` over arbitrary
`RunBE` is false as stated. Earlier layers (`ResMatch`/`step_match`/`run_match`/no-fault,
`Term.antt`, `Witness.antt`) remain checked.**

- `StackMachine.Keep_B p w K B` (shape):
  ```text
  (inv : Invocation) → RequiresToy inv
    → (r : RunB p w B inv) → Runs_B p w B inv r
    → NoStackFault r
    × NoStackAbort r
    × ((o : Outcome) (tr : List Event) → Ends r o tr
        → ¬ (o ≡ aborted stack_overflow) × ∥ MayEndAs K o tr ∥₁)
    × ((it : Assumptions) → K.total ≡ some it
        → (o : Outcome) × (tr : List Event) × Ends r o tr
          × ¬ (o ≡ aborted stack_overflow) × ∥ MayEndAs K o tr ∥₁)
  ```
- `NoStackFault r = (time : ℕ) (st : StackThread) → ¬ (r.state time ≡ stack_fault st)`;
  `NoStackAbort r = (time : ℕ) (trace : List Event) → ¬ (r.state time ≡ halted (aborted
  stack_overflow) trace)`. `table_overflow`/`type_overflow` outcomes are not excluded (they
  are residual channels); because `MayEndAs _ (aborted _) _ = Unit`, on
  `aborted table_overflow`/`aborted type_overflow` endings `Keep_B`'s `MayEndAs` conjunct is
  trivial; only the explicit `¬ (o ≡ aborted stack_overflow)` guard closes the stack channel.
  `RequiresToy` constrains the whole invocation: `callee.id ≡ 0`, `generic_args ≡ []`,
  `ToyArgs arguments` (`[]` or `[int u8 (pos x)]` with `x < 256`), and `result ≡ scalar
  (Ty.int u8)`; `requiresToy_args` projects the argument component.
- **Checked in round 1:** root-step inversion and guard reconciliation (`root_step_kind`,
  `root_step_head`, `root_step_calls`, `root_fault_guard`, `root_calls_guard`,
  `entry_le_is_root_guard`) and the `used_eq` credit invariant (`used_eq_start`,
  `used_eq_push`, `used_eq_restore`, `used_eq_push_at`, `used_eq_restore_at`,
  `stack_used_eq`, `used_eq_step`).
- **Checked in round 2 (`Toy.antt`, 40 declarations):**
  - `InToy p code` record: `main_fn`, `functions : (g) → ToyId g → (f) × (p.functions g ≡
    some f)`, `enter_agree`, `enter_all : (callee) (args) (result) → enter p (call callee
    args result) ≡ code callee.id args`, `code_toy : (g) (args) → ToyId g → ToyCode (code g
    args)`, `no_foreign`, `no_system_calls`, `no_statics`. No concrete `Program` satisfying
    `InToy` is constructed.
  - `ResMatch w code node r` with `rm_ret`, `rm_reserve`, `rm_choose`, `rm_call`;
    `resmatch_of_res : (r : Res T w code g n t) → ResMatch w code (root t) r`.
  - `ResCtx w code n callers frames` (`rc_nil`, `rc_cons` with `then_ok`, `hn : n' + w
    callee.id ≡ n`, `split`/`rejoin` (round 3), `rest`); `LiveMatch w code B thread frames
    used` (`lm` with derivation, match, context, `credit : used + n ≡ B`); `MatchState` is
    the type-level function: `live st world ↦ LiveMatch ...`; `halted o trace ↦ Unit`;
    `stack_fault st ↦ Lift ⊥`.
  - `step_match_enter`, `root_lm`, `first_thread`, `state_tag`, `some_is`, `some_inj`,
    `start_thread_eq`, `init_match`, `starts_match`, `stepB_match_enter`, `run_match_enter`,
    `outcome_tag`, `ending_ret_cases`, `ending_reserve_none`, `ending_choose_none`,
    `ending_call_none`, `halts_ne_stack`, `state_tag2`, `halt_outcome`, `abort_of_outcome`,
    `abort_tag`, `stepB_abort_imp`, `no_stack_abort_enter`, `no_calls_fault_enter`,
    `no_stack_fault_enter`, `toy_enter`.
  - `step_match : InToy p code → StackStep p w B s s' → MatchState w code B s → MatchState w
    code B s'` (one clause per constructor: `chooses` via `rm_choose`/`branches`, `reserves`
    via `rm_reserve`/`ok`, `calls` via `rm_call`/`enter_all`/`rc_cons` with `split`/`rejoin`
    and consumed `spend`/`allow_rejoin`, `calls_fault` via the credit contradiction,
    `returns` pops `rc_cons` and applies `then_ok value` after rejoin, `halts`/
    `table_exhausts` return `tt`); `stepB_match`; `run_match : InToy p code → ResProof ... →
    RequiresToy inv → RunB → Starts_B → (t) → MatchState w code B (r.state t)`.
  - `no_calls_fault` (no `stack_fault` state at any time), `no_stack_fault`
    (`NoStackFault r`), `no_stack_abort : (t) (trace) → ¬ (r.state t ≡ halted (aborted
    stack_overflow) trace)`; `keep_no_faults : ... → Runs_B ... → NoStackFault r ×
    NoStackAbort r`; `HasResNoFaults` abbreviation and `has_res_no_faults : {p w code K B} →
    (hin : InToy p code) → (rp : ResProof T w code K ToyArgs B) → (inv) → RequiresToy inv →
    (r : RunB p w B inv) → Runs_B p w B inv r → NoStackFault r × NoStackAbort r`.
- **Round-3 merged layers (`Term.antt`, `Witness.antt`):**
  - `Term.antt` (75 at `f529373`; 70 at round 3) proves a fuel-indexed mirror (`FDeriv`/`FCtx`/`LiveFuel`/`FuelState`) of
    `Res`/`ResCtx`/`LiveMatch`, `step_fuel_enter`/`stepB_fuel`/`run_fuel` (each actual move
    strictly decreases live fuel; stutter does not increase), `fair_move_later`,
    `fair_no_infinite_stutter`, `terminates_from_fuel`, `run_terminates` (from a
    `henter` + `FairB` + root `FuelState`), `stackstate_halts`, `ends_exists`; root fuel
    certificates `rootfuel_P0/P1/P3` (and at `f529373` `rootfuel_P2` with `p2_fuel`/`p2_rec_fd`
    at the universal threshold 8256 via `P2_universal`, completing P0–P3), `starts_fuel`, `run_terminates_toy`,
    `ends_exists_toy`, `run_terminates_P0/P1/P3`/`run_terminates_P2`/`ends_exists_P2`; the `RunB` first-actual-move wrapper
    `first_actual` and `first_actual_root`; ending lemmas `halts_live_returned`,
    `may_end_as_ret0`, `may_end_as_table`, `ending_clause_ret0`, `ending_clause_table`,
    `ne_table_stack`. Limits recorded in `Term.antt`: `RootFuel` is a separate certificate
    not tied to `ResProof` (and is unused by `HasRes.antt`); `ToyRes` was not mechanized in
    `Term.antt` (it is in `HasRes.antt`); `RootFuel` is now complete for P0–P3 but is vacuous
    over legacy `InToy` (`intoy_uninhabited`); full ending classification and
    `Keep_B`/`HasRes` assembly are supplied for `K_toy` by `HasRes.antt`.
  - `Witness.antt` (57): the `first-actions §2` witness (`main` is `reserve for_frame; ret 0`,
    F = 64) — `witness_step`, `witness_run`, `witness_run_runs`, `witness_reaches_fault`,
    `witness_fails_keep_B`, `witness_no_resproof`, `codeW_resproof_iff` (threshold exactness
    for `codeW`: `ResProof` iff `64 ≤ B`), and the explicit abort analogue
    (`witness_abort_run`, `witness_abort_runs`, `witness_abort_reaches`,
    `witness_abort_fails_no_stack_abort`, `witness_abort_fails_keep_B`, `no_resproof_abort`);
    conditional on `Starts_B`/`enter p mainInv ≡ code ...` (`henter`).
- **`HasRes.antt` (89 declarations, 2026-12-24; report
  [`research/hasres-2026-12-24.md`](research/hasres-2026-12-24.md)):**
  - **O2 — CLOSED.** `ToyRes` is a recursive predicate on `Res` derivations (not indexed data
    over `Res`): `ToyRes (d_ret n v) = (v ≡ ret0v)`; reserves must be `for_frame`; choices
    `fin 0`/`fin 1`; calls toy callees with `generic_args ≡ []` and `result ≡ u8c`, closed
    under `callee_ok` and `then_ok ret0v`. `toy_res_of_toycode : InToy p code → ToyCode t →
    Res T w code g n t → ToyRes r`; supporting `toycode_root`/`toycode_root_eq`/
    `toycode_root_{ret,reserve,choose,call}` and projection/injectivity helpers.
  - **O5 — CLOSED.** `theight` is a finite height on `Res` derivations (`bound`/`max_fin` for
    `fin 0`/`fin 1` choices, `then_ok ret0v` for calls); `ToyCtx`/`LiveToy`/`ToyState` carry
    `ToyRes` and the height; `step_toy_enter` proves strict decrease on every actual
    `StackStep`; `stepB_toy`/`run_toy` carry it along `RunB`; `terminates_from_toy` and
    `run_terminates_toy2` prove termination for every `Runs_B` from `InToy` + `ResProof` with
    **no extra `RootFuel` hypothesis**; `root_lt`, `starts_toy`, `stackstate_halts`,
    `ends_exists_toy2`.
  - **O6 — CLOSED.** `ending_toy` proves for every ending `(o, tr)`: `¬ (o ≡ aborted
    stack_overflow) × ∥ MayEndAs K_toy o tr ∥₁`. The `halts` case at a matched live state is
    only `ret v` with empty callers, and `ToyRes` gives `v ≡ ret0v`; `table_exhausts` is
    handled as `aborted table_overflow` (`MayEndAs` is `Unit`); `faulted`/`stopped`/
    `user_abort` cannot occur at a matched live state. Supporting `ending_step`/`ending_stepB`/
    `ending_toy_at`, `ending_ret_toy`, `halts_toy`, `may_end_as_ret0`/`may_end_as_table`.
  - **O7 — CLOSED for `K_toy`.** `has_res_toy` assembles the four conjuncts of
    `Keep_B p w K_toy B` (`NoStackFault`, `NoStackAbort`, all-ending `MayEndAs`, total-ending
    existence); `has_res : InToy p code → ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B`;
    `has_res_HasRes : HasRes T p w code K_toy B`.
- **`PortR.antt` (171 declarations, commit `a116825`; report
  [`research/port-intoyr-2026-12-24.md`](research/port-intoyr-2026-12-24.md)):** the toy
  match/HasRes layer is ported to `InToyR` with the admitted-call invariant supplied by
  `InToyR.code_adm` (`ToyCodeA`/`CodeAdm` in `InToyFix`). Wrapper-aware `ToyResR` (both
  `for_frame` and `for_tables` reserves), `ResMatchR` (`rmr_ret`/`rmr_reserve`/`rmr_choose`/
  `rmr_call` with `ToyCodeA` licenses), `ResCtxR` (`rcr_nil`/`rcr_cons`), `LiveMatchR` (`lmr`),
  `MatchStateR`; `wrap_res_toyres`, `resmatchR_of_res_codeA`, `toy_res_of_codeA`;
  `step_match_R_enter`/`step_match`/`stepB_match`/`run_match`; `root_lm`/`init_match`/
  `starts_match`; `no_calls_fault`/`no_stack_fault`/`no_stack_abort`/`keep_no_faults`/
  `has_res_no_faults`; `theightR` (three-unit credit on `d_call`, `theight_wrap_le`),
  `ctx_fuelR`/`toy_fuelR`/`step_toy_enter`/`stepB_toy`/`run_toy`/`terminates_from_toy`/
  `run_terminates_toy2`/`ends_exists_toy2` (no `RootFuel`); `ending_toy`/`ending_toy_at_R`;
  `has_res_toy`/`has_res`/`HasResR`/`has_res_HasRes`; `RequiresToyR`/`Keep_BR` parameterised
  by `Admitted`; concrete `leafInvR`/`leafRequiresR`, `leaf_keep_R` and `leaf_keep_tables_R`.
  **Open:** legacy `Toy.InToy` and legacy theorems untouched/vacuous; `Replay`/`KeepBE`/
  `Theorem1*` still take legacy `InToy`; old `codeP0`–`codeP3` have no concrete `InToyR`
  inhabitants (`P03Concrete` proves P0 blocked and documents P1–P3 blockers; new
  non-empty-argument `puInToy` supplied; P0–P3 threshold realizations unachieved); no
  concrete `Runs_B`/`FairB`/`Starts_B` leaf run in `PortR`; `HasRes` for
  arbitrary `K` open; `InToyR` record shape changed (`code_adm`).
- **`ConcreteT1.antt` (87 declarations, commit `ff8908f`; report
  [`research/concrete-t1-2026-12-24.md`](research/concrete-t1-2026-12-24.md)):** concrete leaf
  run `leafRun : RunB leafProgram toy_w 64 inv0` (four real steps: root `calls`, `reserves
  for_frame`, `returns ret0v`, `halts` to `returned ret0v []`; then stutter), with
  `leafStep0`–`leafStep3`, `leafRootEnter`, `leafRetRoot`, `leafPureRoot`, `leafStarts`,
  `leafFair`, `leafRuns`; non-vacuous `leafKeepConcrete` (no-fault, no-abort, full ending and
  total-ending clauses) via `leafNoStackFault`/`leafNoStackAbort`/`leafEnding`/`leafTotalEnding`/
  `leafEndsShape`; concrete `leafInToyC`, `leafResProofNil`/`leafResProofToyArgs`/
  `leafResProof64`, `leafTableAgree`/`leafSequential`/`leafTotal`/`leafSide`/`leafRequires`;
  concrete L3 fields `leafPreamble`/`leafExec`/`leafHandshakeCode`/`leafBuilt`/`leafInput`/
  `leafErun`/`leafFairNonKilled`/`leafHandshakeOk`/`leafEnvLedger`/`leafRunOf`/`leafMayEnd`/
  `leafWitness`/`leafExplains`; `LeafT1Concrete`/`leafT1Concrete` (six of nine `T1Hyp_toy`-
  shaped fields concrete with `in_toy` repaired to `InToyR`), `T1HypR_toy`/`leafHypR_from`,
  `leafHypToyL3_uninhabited`, `theorem1_leaf_toy` (all run/process premises concrete;
  conditional on `L3m : L3ModelL3` and `H : HypToyL3`). **Open (before `LeafClose`):**
  `T1HypR_toy.is_built` and `.handshake_code` are universal over arbitrary `Exec` (only
  `leafExec` instances proved; refuted by `LeafClose`); `.no_residual : NoResidualAbort K_toy
  leafProgram` not mechanised here (closed in `LeafClose.lcLeafNoResidual`); `Keep_B`/`has_res`/
  `replay_has_res`/`replay_has_res_fair` not instantiated at the leaf (legacy `InToy` premise;
  `RequiresToy` admits singleton args unsupported by `leafFunction.parameters = []`).
- **`Vacuity.antt` (92 declarations, commit `d75d952`; report
  [`research/vacuity-audit-2026-12-24.md`](research/vacuity-audit-2026-12-24.md)):** emptiness:
  `t1hyp_empty : T1Hyp → ⊥`, `t1hyp_toy_empty : T1Hyp_toy → ⊥` (hence `HypL3`/`HypToyL3`
  empty), `keepBE_leaf_false : (K) (B) → Keep_BE leafProgram toy_w K B → ⊥` (unconditional, no
  `InToy`), `keepB_leaf_zero_false : (K) → Keep_B leafProgram toy_w K 0 → ⊥`,
  `enter_leaf_never_abortTree` (leaf `henter` empty), `hasRes_witness`/`hasResNoFaults_witness`
  (inhabited vacuously), `theorem1Statement_witness` (inhabited vacuously). Inhabited:
  `startsB_leaf`, `badRunLeaf`/`stutterRun`, `badFairLeaf`, `badRunsLeaf`, `ends_witness`,
  `noStackAbort_stutter`, `requiresToy_witness`, `toyArgs_nil`/`toyArgs_single`, `res_witness`,
  `resRow_witness`, `resMatch_witness`, `resCtx_witness`, `liveMatch_witness`,
  `matchState_witness`, `leafCodeResProof` (`64 ≤ B`), `rootfuel_leaf` (`64 ≤ B`),
  `fderiv_witness`, `fuelState_witness`, `liveFuel_witness`, `probeWitness_witness`,
  `handshakeCode_witness`, `handshakeOk_witness`, `tableAgree_witness`, `isBuilt_witness`,
  `requires_witness`, `side_witness`, `envLedger_witness`, `fairNonKilled_witness`,
  `residualLedger_witness`, `manifestNoResidual_witness`. Unknown/blocked: `SequentialSubset`
  (inhabited at leaf by `ConcreteT1.leafSequential`), `RunOf` (inhabited at leaf by
  `ConcreteT1.leafRunOf`), `NoResidualAbort`, `MeetsClaim_φ`, `L3Model`, general `henter`,
  `Keep_B` at high `B` (legacy shape; `PortR.leaf_keep_R` gives `Keep_BR` for all `B`).
  Later batches settle the leaf side of these: `LeafClose.lcLeafNoResidual : NoResidualAbort
  K_toy leafProgram`, `L3Closure.l3cSequential`/`l3cMeetsClaim` (with `LeafHypPointed`/`T1CoreR`
  inhabited and returned-run-restricted `L3Model` witnesses); general `henter`/`Keep_B` at high
  `B` (legacy shape) remain as listed; `L3ModelL3R` at the leaf is refuted
  (`l3cNotL3ModelL3R`).
- **Still open on item 3:**
  - **`HasRes` / `Keep_BR` for arbitrary `K` is not proved** (and is not provable as stated:
    `HasRes p w code K B` quantifies over an arbitrary `Claim`; e.g. `ensures = λ _ _. ⊥`
    has no `MayEndAs` for `returned`). `Theorem1.antt` and `T1HypR` still take `HasRes`/
    `HasResR` as a hypothesis for their arbitrary `K`.
  - **Legacy `InToy` is uninhabitable** (`ToyProgram.intoy_uninhabited`), so the legacy
    `has_res`, `has_res_toy`, `has_res_HasRes`, `step_match`/`run_match`/`keep_no_faults` and
    `Witness` are vacuous as stated. `InToyFix` provides inhabited `InToyR` (both wrapper
    branches); `PortR` ports the match/HasRes layer to it (`has_res` for `K_toy` over
    `InToyR`, concrete `leaf_keep_R`/`leaf_keep_tables_R`); `PortR2` ports the old-only
    replay/`Keep_BE`/fairness/Theorem 1 wiring and proves `theorem1_leaf_toy_R_core` with
    only `NoResidualAbort K_toy leafProgram` remaining, plus the sharp `B = 64` threshold at
    the leaf. `LeafClose` (80) closes that last hypothesis (`lcLeafNoResidual`), refutes the
    universal `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/
    `lcEmptyPreambleNoHandshake`/`lcIsBuiltToHandshake`), supplies concrete leaf
    `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`,
    and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`
    (no remaining hypotheses beyond `R`, `T`, `it`); `theorem1_leaf_toy_R` and
    `theorem1_with_mir_keep_R` stay unclosed because their universal fields are false over
    arbitrary `Exec`. Legacy `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`;
    old `codeP0`–`codeP3` have no concrete `InToyR` inhabitants (`P03Concrete` proves P0
    blocked and documents P1–P3 blockers; new non-empty-argument `puInToy` supplied; P0–P3
    threshold realizations unachieved); `L3Closure.antt` (49, commit
    `aaabd75`) refutes `HypToyL3R`/`HypL3R` at the leaf (`l3cNotHypToyL3R`/
    `l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`) and `L3ModelL3R` at the leaf
    (`l3cNotL3ModelL3R` via the aborting run `l3cErunAbort`), inhabits `LeafHypPointed`/
    `T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram`
    (`l3cSequential`; the universal is refuted, `l3cNotUniversalSequential`) and
    `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), supplies
    returned-run-restricted witnesses (`l3cModelR_returned`/`l3cLegacyModel_returned`/
    `l3cLeafWitnessLegacy`), and re-exports the closed leaf conclusion (`l3cLeafConcl`,
    `l3cTheorem1_leaf_from_L3m_only`, `l3cTheorem1_l3_toy_R_leaf`, `l3cLeafFromL3_empty`).
    Open: arbitrary-program `L3ModelL3R`; unrestricted legacy `L3ModelL3` at the leaf is not
    refuted (missing: `Runs_B`-uninhabited for singleton `ToyArgs`); `ResourcesInst.antt` (25,
    commit `1270a29` on top of `30e077f`) constructs concrete `modelR`/`modelT` from
    `build_model (a_table ℕ zero)` and instantiates `allowModel`/`allow_spend_model`/
    `allow_split_model`/`allow_rejoin_model`, `res_ret_model`, `P0_model`–`P3_model` (P2
    per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`, so the "no
    semantic model instance" residual is closed; `H1Link.antt` (34 at `f529373`; 33 at commit `76e1a9f`; adds `AllowSoundSt_used`) adds the
    concrete carrier semantics `AllowHolds n g`, `AllowPossible`/`allow_possible`, the carrier
    moves `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`,
    the credit link `AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/
    `AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`, and the `Saved`/`CtxPossible`
    split/rejoin invariant (`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/
    `CtxPossible_allow`/`model_ctx_nil`), so the possibility-level stack-credit link from
    `Allow modelT n`/`AllowPossible n` to `StackThread.used`/`B` is proved; still open are the
    cell-level iff and semantic countermodel for the old restore (blocked: `RattleSep.Proofs.Model`
    exports only `build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted
    lemma in [`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)) and
    concrete-state `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible`/
    `StepBMatchPossible` are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` is
    threaded through both by `H1StepSound.antt` 2; the single-term route hit kernel
    `ResourceLimit` unfolding `each_below` at 18 and 20 GiB; call/return semantics are
    `CtxPossible_call`/`CtxPossible_return`), and universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`).
  - **`Term.antt`'s old `RootFuel` is unused** (not used or removed); `run_terminates_toy2`
    derives termination from `ResProof` via `ToyState`/`theight`. `Term.antt` was not edited.
  - **`table_exhausts` is handled, not proved impossible.** `ToyRes` forces reserves to
    `for_frame`, so `runs_out` would be `some stack_overflow` and `table_exhausts` is in fact
    impossible at a matched live state; the proof instead classifies it as `aborted
    table_overflow` and uses `may_end_as_table` (sound but not minimal).
  - **`has_res_toy`'s total clause ignores `it`/`K_toy.total ≡ some it`**; the `MayEndAs K_toy`
    witness does not depend on the assumptions record.
  - **`L2Sim` was inhabited only degenerately in `L2SimInhabit`** (`L2SimInhabit.l2simCall`: constant `callR`,
    pure-stutter `stutterRun`, no `Starts_B`/`Runs_B`/`FairB`); `L2SimHalting.antt` (17,
    `394d91a`) adds the non-degenerate halting `l2simHalting` over `ConcreteT1.leafRun`/
    `L2SimInhabit.callRun` (phase-changing `simEqR`, `Runs_B`, all 8 fields),
    `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits` and `haltingClosure`;
    `L2SimBridge.antt` (5) adds the generic all-step `flat_run_call_fits`/
    `flat_run_indirect_call_fits` under explicit `FlatCallBudget`/`FlatCallBudgetIndirect`
    guards (guard derivation from a run reverted at the 18 GiB cap; canonical `brMirCallsStep`
    only); `L2SimBudget.antt` (2, `ca72f75`) adds `callFitsState_brMirCallsStep` (canonical
    `brMirCallsStep` satisfies `CallFitsState w B (live st world)` × `NotStackExhaustStep`
    under `st.used + w callee.id ≤ B`) and `runB_step_match` (single-step `RunB` `MatchPossible`
    → `StepBMatchPossible` at `r.step t`, section args `⦃R⦄ (T)`), with `L2SimBridge.brMirCallsStep`
    visibility-only `pub` and `pub mod L2SimBudget` in `Lib.antt` (40 exports + `Lib` = 41
    modules); a `CallFitsState`-level `RunB`/`StepB` correspondence and `CallFitsRun` at `RunB`
    level remain open (`StackMachine.project_step` is still private); `L2SimValidR.antt` (1)
    ports B4 to `InToyR` (`valid_sound_to_no_stack_fault_R`)
    and `L2SimValidRLeaf.antt` (1) gives its concrete leaf instance; the flat call-budget
    guard derivation, actual-`RunB` step correspondence, all-time `CallFitsRun` and compiled
    flat/tree simulation remain open; no concrete
    `Program` satisfying legacy `InToy` exists.
  - **`Replay`/`KeepBE` obligations:** `CallFits` is discharged from `ResProof` credit
    (`live_match_call_fits`/`match_call_fits`); `IsFair → FairMIR → FairBE` is proved
    (`fair_to_fairMIR`/`fairMIR_to_fairBE`/`fair_to_fairBE`/`fair_to_fairBE_may_block`);
    `replay_run_res`/`replay_has_res`/`replay_has_res_fair` prove the four `Keep_BE` clauses
    for a run under `NotStackExhaustStep` with no old-only premise/`CallFitsRun`/
    `NoSpawnStep`. Open: `NotStackExhaustStep` is not derivable from `InToy`/`ToyCode` alone
    (toy frame nodes are `runs_out = some stack_overflow` sites; `old_to_nse`/`toy_nse_to_old`
    characterize it as `OldMIRStep` for toy states); `Keep_BE` over arbitrary `RunBE` is false
    (`keep_BE_false`); `Theorem1Closed.replay_keep_BE`/`has_res_old_keep_BE`/
    `replay_has_res_old` still require the old-only premise; executable/MIR correspondence
    (`RunOf`/`Explanation` → `MIRRun`) is open; no concrete P0 `Program`/`InToy` run.
  - **Step repertoire / projection direction:** `Replay.antt` (85) provides the extended
    repertoire (`StackStepE` with `performs`/`violates`/`calls_platform`/`misuses_platform`/
    `cleans_up`/`wakes_up`/`exhausts_any`) and the MIR→decorated `replay_step`/`replay_run`
    for the extended relation, conditional on `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/
    `FairMIR`, plus `OldBy`/`OldMIRStep`/`replay_by_old`/`replay_step_old`; the old
    `Keep_B`/`StackStep` (7 constructors) and `project_step` (decorated→MIR) are unchanged;
    `Keep_BE` for `K_toy` over arbitrary runs is not proved (and false as stated).

### Item 4 — Toy L2

**Green in the main library: `Valid`, the rejections/closure helpers (including Valid-level
branch-jump rejection), the positive probed-`sub` `Valid` fixture, the toy L2 machine
(`ToyState`/`ToyRun`/`NoCallFault`), and `valid_sound` are proved. Round 3 merged the L2
additions (`Check.antt` +30 → 111, `Toy.antt` +4 bridge lemmas → 124), and `L2Sim.antt` (54)
adds absolute-page coverage, the `L2Sim` bridge record and the path-level probe history;
`L2SimInhabit.antt` (47) adds `flatCert`/`callRun`/`validCall`/`phiAgreeCall`/
`validNoCallFaultCall` and inhabits `L2Sim` with `l2simCall` (all eight fields; constant
`callR`, pure-stutter `stutterRun`), `l2simCallNoStackFault`, `l2simCallBundle`, and the
step-level `phiCallBudget`/`flatCallFitsMir`/`concreteFlatCallFits`; `L2SimHalting.antt` (17)
adds the non-degenerate halting `l2simHalting` over `leafRun`/`callRun`,
`l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits` and `haltingClosure`. Honest notes:
`valid_sound`/`valid_sound_strong` still do not connect to `Keep_B`; the bridge lemmas carry
an unused `Valid` premise; the `L2SimInhabit` inhabitant is degenerate (`stutterRun` has no
`Starts_B`/`Runs_B`/`FairB`; no genuine halting flat/tree simulation in that inhabitant;
`L2SimHalting` supplies the non-degenerate halting instance, with the generic all-step bridge
and compiled flat/tree correspondence open), so the transfer remains
conditional on a `L2Sim` that was first inhabited only by a constant-relation instance. `Vacuity.antt`
(92) records inhabited witnesses for `Valid` (`validCall`), `ToyRun` (`callRun`), `NoCallFault`
(`validNoCallFaultCall`), `ProbeWitness` (`probeWitness_witness`), `L2Sim` (`l2simCall`),
`PhiAgree` (`phiAgreeCall`) and `ValidNoCallFault` (`validNoCallFaultCall`); `ConcreteT1.antt`
(87) adds `leafSequential : SequentialSubset leafProgram` and `leafRunOf : RunOf leafExec
leafInput leafErun`; `PageGapsOK`/`GapsOK`/`ProbeOK` are private in `Check`/`L2Sim`.**

- Declared in `Check.antt`: `Instr` (`nop`, `push`, `pop`, `sub imm`, `add imm`, `touch k`,
  `call_direct g`, `call_indirect site`, `jmp pc`, `jcc pc`, `ret`); `Cert {φ, δ, probes,
  targets}`; `In` (membership with proof of the matched element) and `not_in_nil`; `TouchSeq`
  (consecutive `touch k` instructions at `cert.δ f start ≡ some d`, same depth `d`);
  `GapsOK imm prev ks` (round 1: strict `prev < k`, gap `≤ 4096`, final `imm ≤ prev + 4096`);
  `AvoidsOne`/`Avoids` (`Avoids code q pc` scans the whole `code` list and requires that
  no `jmp`/`jcc` in it has a target in `[q, pc]`); `ProbeWitness` (`ks`, `cert.probes f pc
  ≡ some ks`, nonempty,
  `fits : length ks ≤ pc`, `touches : TouchSeq cert f d code (pc - length ks) ks`, `gaps :
  GapsOK imm zero ks`, `avoids : Avoids code (pc - length ks) pc`); `ProbeOK` (if the
  instruction is `sub imm` and `4096 ≤ imm`, require a `ProbeWitness`); `StepOK` (local
  consistency per instruction, including `pop`/`add` lower-bound guards and `ret` depth
  `zero`); `FrameOK` (`touch k` ⇒ `d + k + 8 ≤ φ f`); `Valid` record with fields `first`
  (`δ f 0 ≡ some 0` for every `f`), `offsets` (every listed PC has `δ` with `d ≤ φ f`),
  `local`, `frame`, `probe`, `targets` (`In g table → In g (cert.targets f pc)` at every
  `call_indirect`).
- **Toy L2 machine (all declared in `Check.antt`):**
  - `ToyCaller` record `{fn, pc, depth, used}`; `caller_of f p d u`.
  - `ToyState` with constructors `toy_live fn pc depth used callers` and `toy_fault fn pc
    depth used callers`; `ToyLive`/`ToyFaulted` predicates; projections `toy_fn`, `toy_pc`,
    `toy_depth`, `toy_used`.
  - `ToyStep code table cert B : Option FunctionId → ToyState → ToyState → Type 0` with 14
    constructors:
    `t_nop`, `t_push`, `t_pop` (`8 ≤ d`), `t_sub`, `t_add` (`imm ≤ d`), `t_touch`,
    `t_call_direct_ok` (`used + φ g ≤ B`), `t_call_direct_fault` (`B < used + φ g`),
    `t_call_indirect_ok` and `t_call_indirect_fault` (both carry `ig : In g table`; the
    resolution argument is `some g` and is passed through `toy_move`),
    `t_jmp`, `t_jcc_fall`, `t_jcc_take`, `t_ret` (requires a nonempty caller list; restores
    `caller.fn/pc/depth/used`). **Toy deviation note:** unlike `StepOK` at `ret` (`d ≡ zero`),
    the operational `t_ret` carries no `d ≡ zero` premise, so it can return at nonzero depth;
    this does not break `valid_sound` (its live-state invariant tracks the caller's saved
    `δ`/depth through `CallerGood`) but is a toy deviation/refinement obligation. Calls push
    `caller_of f (suc pc) d used` onto `callers`,
    enter `g` at `pc = 0`, `depth = 0` with `used + φ g`; overspend transitions to `toy_fault`
    (with the caller still pushed and `used + φ g`), not to a live state.
  - `ToyMove` (`toy_move` from a `ToyStep`, terminal `toy_stop` from `ToyFaulted s` with
    `s' = s`); `ToyRun {state, resolved, step, starts : state 0 ≡ toy_start}`;
    `toy_start = toy_live zero zero zero zero []`; `resolves_at r t g = (r.resolved t ≡
    some g)`; `NoCallFault r = (t : ℕ) → ToyFaulted (r.state t) → ⊥`.
  - Hidden invariant: `CallerGood cert B c = (cert.δ c.fn c.pc ≡ some c.depth) × (c.used ≤
    B)`; `CallersGood` over lists; `StateGood cert B` on live states is
    `(δ f pc ≡ some d) × (u ≤ B) × CallersGood cert B cs`, and on `toy_fault` states is
    `Unit {0}`.
- **Proved:**
  - `N1_rejected : ¬ Valid codeN1 [] certN1` — function 6 is `[sub 8192, add 8192, ret]`,
    `certN1.probes = none`; applying `v.probe` to `sub 8192` yields a `ProbeWitness` whose
    `same : none ≡ some ks`, contradicted by `no_none_some`.
  - `target_closure`: projection of `Valid.targets` for function 0.
  - `not_in_5_4 : ¬ In 5 [4]`; `drop_rejected : ¬ Valid codeInd [4, 5] certDrop`, where
    `codeInd 0 = [call_indirect 0, ret]` and `certDrop.targets 0 0 = [4]`; the fixed table
    `[4, 5]` requires target 5 too.
  - `jump_probe_rejected : (cert) → ProbeWitness cert 6 2 8192 zero (codeJump 6) → ⊥` where
    `codeJump 6 = [jmp 1, touch 4096, sub 8192]`; `w.avoids.0` applied at the bounds gives
    `⊥`; generalised by `jump_probe_rejected_d : (d : ℕ) (cert : Cert) → ProbeWitness cert 6 2
    8192 d (codeJump 6) → ⊥`.
  - **Valid-level branch-jump rejection:** `jump_valid_rejected : (cert : Cert)
    (d : ℕ) → Valid codeJump [] cert → cert.δ 6 2 ≡ some d → ⊥` (obtains the
    `ProbeWitness` via `v.probe` at `sub 8192` and applies `jump_probe_rejected_d`);
    `jump_valid_rejected_all : (cert : Cert) → Valid codeJump [] cert → ⊥` (gets the offset
    from `v.offsets` and applies `jump_valid_rejected`). So the branch-into-probe rejection
    is packaged at `Valid` level.
  - **Positive probed-`sub` `Valid` fixture:** `fixtDelta` (offsets 0, 0, 8192, 0 for
    PCs 0–3), `fixtProbes _ _ = some [ 4096 ]`, `fixtCert` (`φ = 8192`, `targets = []`),
    `codePosFixt _ = [ touch 4096, sub 8192, add 8192, ret ]`, `FixtCheck` (δ/offset bound ×
    `StepOK` × `FrameOK` × `ProbeOK`), `fixt_probe_witness : ProbeWitness fixtCert f 1 8192
    zero (codePosFixt f)`, `fixtCheck4`/`3`/`2`/`1` (per-PC case analysis over the instruction
    list), `fixtCheck`, and **`fixtValid : Valid codePosFixt [] fixtCert`** — a positive
    `Valid` certificate whose `sub 8192` carries a full `TouchSeq` + `ProbeWitness`.
  - Soundness chain: `good_init` (uses `v.first zero` and `0 ≤ B`), `step_good` (case over
    all 14 `ToyStep` constructors; call steps establish `CallerGood` for the pushed caller
    and `v.first g` for the new callee; `t_ret` pops and returns the saved `CallerGood`;
    fault transitions satisfy the trivial faulted-state `StateGood`), `good_step` (adds
    `toy_stop` cases via `live_not_fault`/`absurd`), `good_at` (induction over time with
    `r.starts`), `step_at` (exhibits the instruction at the source `pc` of every `ToyStep`),
    `offset_le` (from `v.offsets` and `some_inj`), `live_not_fault`, `state_delta`,
    `state_used`, `move_depth`, `valid_depth`, `valid_used`, `step_targets` (only indirect
    call constructors resolve; uses `v.targets`), `move_targets` (via `subst` on the
    `resolved` argument; `toy_stop` ruled out by `no_none_some`), `valid_targets`.
  - **`valid_sound`** (all total, no holes):
    `{code table cert B} → Valid code table cert → (r : ToyRun code table cert B) →
    ((t) → ToyLive (r.state t) → (cert.δ fn pc ≡ some depth) × (depth ≤ cert.φ fn))
    × ((t) → ToyLive (r.state t) → toy_used (r.state t) ≤ B)
    × ((t) (g) → resolves_at r t g → In g table → In g (cert.targets fn pc))`
    where `fn = toy_fn (r.state t)`, `pc = toy_pc (r.state t)`, `depth = toy_depth (r.state t)`.
  - **Honest note on `NoCallFault`:** `valid_sound` does **not** take a separate
    `NoCallFault` premise, nor does it prove fault-freedom. It only constrains *live* states
    (the used bound and δ/depth properties are required only under `ToyLive`), while
    `StateGood` at `toy_fault` states is `Unit {0}` and `toy_stop` is terminal. So a run that
    faults still satisfies `valid_sound` (all post-fault states are faulted, so the live-state
    clauses are vacuous there); the merged `valid_sound_faulted_run` is the checked
    counterexample. `NoCallFault` is defined separately; connecting `Valid`/`valid_sound` to
    `Keep_B` remains open.
- **Round-3 merged L2 additions (`Check.antt` +30 → 111, `Toy.antt` +4 → 124):**
  - **Page coverage (frame-relative).** `OffsetCovered`, `gaps_cover_from`, `pages_covered`,
    `probe_pages_covered`: every offset in `[4096, imm)` lies in a 4096-byte frame-relative
    block `[k, k + 4096)` of some touch `k` in `ks` for any `GapsOK imm zero ks`.
    `Gaps_boundary_at_8193` shows the current `GapsOK` is not an absolute-page rule: absolute
    page `PageGapsOK`/`pages_covered_abs` are now proved in `L2Sim.antt` (below);
    `d = 100, imm = 8192, ks = [4096]` is admitted while absolute page 2 is untouched.
  - **`valid_sound` consumption (state-level).** `move_live_step`, `step_of_live`,
    `valid_frame_at`, `valid_touch_frame`, `valid_probe_at`, `valid_probe_pages_at`, and
    `valid_sound_strong` bundle the original `valid_sound` conjuncts with frame and
    probe/coverage clauses for every live time. State-level only in `Check.antt`; the
    path-history predecessor theorem for the touch sequence is now proved in `L2Sim.antt`
    (`probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run`).
  - **Fault counterexample.** `codeFault`, `certFault`, `validFault`, `faultRun`,
    `valid_sound_faulted_run : Valid codeFault [] certFault × (r : ToyRun codeFault []
    certFault 32) × ¬ NoCallFault r`: a faulting run satisfies `valid_sound`, so `Valid`
    alone does not imply `NoCallFault`/`NoStackFault`.
  - **Bridge interface lemmas (`Toy.antt` +4):** `keep_B_no_stack_fault`,
    `keep_B_no_stack_abort`, `keep_no_faults_with_valid`, `keep_faults_of_res_and_valid`
    (the `Valid` premise is carried and unused; faults already follow from `keep_no_faults`).
  - **Open:** `PhiAgree`, `L2Sim`, `ValidNoCallFault`, `valid_sound_to_no_stack_fault`,
    `ProbeSequenceRun` were stated in the round-3 report and are now mechanized in `L2Sim.antt`
    (below); `valid_sound` still does not connect to `Keep_B`; `Valid.probe`/`ProbeOK` policy
    split is recommended only.
- **`L2Sim.antt` (54 declarations, 2026-12-24; report
  [`research/l2sim-2026-12-24.md`](research/l2sim-2026-12-24.md)):**
  - **Absolute-page coverage.** `PageOf x = x / 4096`; `PageStepsOK`/`PageGapsOK` (page-anchored
    replacement for frame-relative `GapsOK`); `pages_covered_abs` proved (every offset in
    `(d, d + imm]` in a later page lies in a page of some touch `k` in `ks`), with
    `page_mono_lt`/`page_mono_le`/`last`/`last_from`/`page_hit_from`.
  - **Bridge definitions.** `PhiAgree w cert = (g) → cert.φ g ≡ w g`; `L2Sim` record (`R`,
    `start`, `at`, `live`, `fault`, `fault_back`, `abort`, `depth`; `Type 1`); `ValidNoCallFault`
    (definitionally `NoCallFault`); local restatements of private `Check` names (`ToyLive`,
    `ToyFaulted`, `toy_depth`, `toy_fn`, `NoCallFault`, `AvoidsL`, `TouchSeqL`, Option lemmas).
  - **Transfer theorems.** `l2sim_no_call_fault_to_no_stack_fault : L2Sim ... → NoCallFault rT
    → NoStackFault rB`; `valid_sound_to_no_stack_fault` (B4 pair: `(NoCallFault rT →
    NoStackFault rB) × (NoStackFault rB × NoStackAbort rB)`, the second via `keep_no_faults`),
    conditional on `L2Sim`; `Valid`, `PhiAgree` and `Runs_B` are carried premises and
    `Valid`/`PhiAgree` are unused in the current proof.
  - **Path-level probe history.** `probe_prev_touch` (previous state of a touch is the previous
    touch state, using a caller-provenance invariant `CallersFrom`), `probe_history_from_seq`,
    `ProbeSequenceRun`, and `probe_sequence_run` proved unconditionally for every `ToyRun`.
  - **Open:** `L2Sim` is inhabited only by `L2SimInhabit.l2simCall` (below), a degenerate
    instance (constant `callR`, pure-stutter `stutterRun`; no `Starts_B`/`Runs_B`/`FairB`, no
    genuine halting flat/tree simulation);
    `Valid + ToyRun → NoCallFault` remains false (`valid_sound_faulted_run`); `L2Sim.abort`/
    `fault_back`/`depth`/`start` are not consumed by the transfer; `valid_sound` still does not
    connect to `Keep_B`; `Valid.probe`/`ProbeOK` policy split open.
- **`L2SimInhabit.antt` (47 declarations, 2026-12-24, commit `9e0d50b`; report
  [`research/l2sim-inhabit-2026-12-24.md`](research/l2sim-inhabit-2026-12-24.md)):**
  conforms concrete `flatCert`, `callCode` (fn 0 calls fn 1 then jumps to 0; fn 1 jumps to 0),
  `callRun : ToyRun callCode [] flatCert 64` (one real call fn 0 → fn 1, used 0 → 32, then
  `jmp 0` loop), `validCall : Valid callCode [] flatCert` (via local `FlatCheck`), and
  `phiAgreeCall : PhiAgree toy_w flatCert`; `validNoCallFaultCall : ValidNoCallFault callCode
  [] flatCert 64 callRun`; MIR side `inv0`, `worldEmpty`, `st0`, `stutterRun : RunB
  leafProgram toy_w 64 inv0` (all steps `stutter`), `callR t s st = (s ≡ live st0 worldEmpty)
  × (st ≡ callToyAt t)`; `l2simCall : L2Sim leafProgram toy_w 64 inv0 callCode [] flatCert
  stutterRun callRun` proves all eight fields (`start`, `at`, `live`, `fault`, `fault_back`,
  `abort`, `depth`); `l2simCallNoStackFault : NoStackFault stutterRun`; `l2simCallBundle`
  bundles `L2Sim × Valid × PhiAgree × ValidNoCallFault`; `phiCallBudget : PhiAgree w cert →
  used + cert.φ g ≤ B → used + w g ≤ B`, `mirCallsStep`, `flatCallFitsMir` (step-level
  `CallFitsState × NotStackExhaustStep`, `Valid` carried but unused), `awakeEmpty`,
  `concreteFlatCallFits`. **Limits:** `callR` is a constant equality across `t`;
  `stutterRun` has no `Starts_B`/`Runs_B`/`FairB` proof (fairness fails for pure stutter);
  no terminal halt/root return in this flat fragment; `L2Sim` as stated is weak (a repaired
  pc/fn/used-correspondence relation needs a compiled-code correspondence); full
  `replay_run` hypotheses are not discharged from `Valid`/`PhiAgree` (only a single step
  pair).
- **Probe predecessor coverage:** `Avoids code (pc - length ks) pc` scans the whole `code`
  list, so any `jmp`/`jcc` anywhere in the function whose target falls in `[pc - length ks,
  pc]` is excluded; fall-through into the sequence is from the preceding list entry, and
  `TouchSeq` places the touches at consecutive PCs ending at `pc - 1`. This covers the
  designed flow-sensitive predecessor condition at the toy level; `jump_probe_rejected_d` /
  `jump_probe_rejected` and the Valid-level `jump_valid_rejected`/`jump_valid_rejected_all`
  package it, and `fixtValid` supplies the positive counterpart (a probed `sub 8192` is
  accepted). The base `valid_sound` still does not use the probe witness; the merged
  `valid_sound_strong` exposes the state-level consumption.

### Item 5 — Restricted Theorem 1 statement

**Checked statement in the main library (round 3, extended in the late batch, the 1341 batch,
the 1465 batch, the 1545 batch, the 1562 batch, the 1611 batch and the 1694 batch):
`Theorem1.antt` (16
declarations) with `Witness.antt` (57), `Theorem1Closed.antt` (12), `Theorem1L3.antt` (7),
`ConcreteT1.antt` (87), `PortR2.antt` (124), `LeafClose.antt` (80) and `L3Closure.antt` (52 at `f529373`; 49 at `aaabd75`).**
Reported in
[`research/merge-round3-2026-12-24.md`](research/merge-round3-2026-12-24.md) and
[`research/thm1-wire-2026-12-24.md`](research/thm1-wire-2026-12-24.md); the original draft
report is [`research/theorem1-witness-draft-2026-12-23.md`](research/theorem1-witness-draft-2026-12-23.md).
`Theorem1.antt` defines `ExecRun`, `Explains`, `L3Witness`, `L2Model`, `L3Model`, `T1Hyp`,
`T1Hyp_toy`, `T1Hyp_close`, `T1Guarantee`, `T1Conclusion`, `Theorem1Statement`, and proves
`theorem1_restricted : (L2 : L2Model) (L3 : L3Model) → Theorem1Statement`,
`theorem1_restricted_closed : (L2 : L2Model) (L3 : L3Model) → (H : T1Hyp_toy) → K ≡ K_toy →
... → T1Conclusion exec erun`, `theorem1_no_faults`, `T1Hyp_no_faults` (via
`has_res_no_faults`) and `T1Hyp_no_res_below : T1Hyp → B < w zero → ⊥` (via `entry_le`).
`T1Hyp_close` derives `has_res : HasRes T p w code K B` from `HasRes.has_res_HasRes` for
`K_toy` by transporting along `K ≡ K_toy`; `theorem1_restricted` itself is unchanged (type and
body intact, visibility-only `pub` additions). `IsBuiltFrom_φ`, `TableAgree`,
`Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`, `SequentialSubset`, `Requires`,
`EnvLedger`, `FairNonKilled`, `RunOf` are named parameters; `T1Hyp.has_res : HasRes ...`
remains a hypothesis for arbitrary `K` (`has_res` is proved for `K_toy` only);
`T1Hyp.in_toy` is assumed (legacy `InToy` has no inhabitant: `intoy_uninhabited`). The witness module proves
`witness_fails_keep_B`, `witness_reaches_fault`, `witness_no_resproof`, `codeW_resproof_iff`,
`witness_abort_*`, `no_resproof_abort`, conditional on `Starts_B`/`enter p mainInv ≡ code ...`.
The theorem composes `Keep_B` from `H.has_res` and derives the matching decorated run's
guarantee and the `Keep_B` ending witness from `H.total`; it does not eliminate `HasRes` or
`L2Model`/`L3Model`, and `Effects`/`Allowed(K)` are absent from `Keep_B`.

**Late-batch wiring (`Theorem1Closed.antt` 14 → 12, `Theorem1L3.antt` 7, 2026-12-24; report
[`research/thm1-wire-2026-12-24.md`](research/thm1-wire-2026-12-24.md)):**
- `Theorem1Closed.antt`: `replay_keep_BE` (MIR replay + `Keep_BE` premise → `RunBE`,
  `Runs_BE`, `NoStackFaultBE`, `NoStackAbortBE`, `EndsAsK_E`, `EndsTotalE`); the old-only
  bridge `OldStepE`/`OldStepBE` (now imported from `Replay.antt`)/`old_to_stepB`/`old_is_move`/
  `old_runB`/`old_runs_B`/`old_keep_BE`; `has_res_old_keep_BE` and `replay_has_res_old` (uses
  `has_res_HasRes`, needs the old-only premise). `Keep_BE`/`HasRes` over the extended `StepBE`
  repertoire is open; `KeepBE.antt` (89) adds per-run `replay_has_res` (needs
  `NotStackExhaustStep`), the `IsFair → FairMIR → FairBE` bridge, credit-based `CallFits` and
  `keep_BE_false` (unrestricted `Keep_BE` is false).
- `Theorem1L3.antt`: instantiates the section predicates at `L3.Input`/`Exec`/`IsBuiltFrom_φ`/
  `TableAgree`/`Handshake_code`/`Handshake_ok`/`Side`/`NoResidualAbort`/`SequentialSubset`/
  `Requires`/`EnvLedger`/`FairNonKilled`/`RunOf`; proves `l2model_l3` (L2 model lemma from
  `SequentialSubset`/`TableAgree`), `theorem1_l3` and `theorem1_l3_toy` (the latter invokes
  `theorem1_restricted_closed` with `K := K_toy`). Conditional on `L3ModelL3`/`HypToyL3` and
  the run premises (`Requires`, `RunOf`, `FairNonKilled`, `Handshake_ok`, `EnvLedger`); no
  concrete inhabitants for `Exec`/`Handshake_code`/`IsBuiltFrom_φ`/`SequentialSubset`/`RunOf`/
  `NoResidualAbort`/`InToy`/`ResProof` in `Theorem1L3` itself (`ConcreteT1` supplies leaf
  instances of `Exec`/`Handshake_code`/`IsBuiltFrom_φ`/`SequentialSubset`/`RunOf`,
  `P03Concrete` supplies the concrete non-empty-argument `InToyR` inhabitant `puInToy` with
  `puResProof`/`pu_keep_R`/`puHasRes`, and
  `Vacuity` supplies `Exec`/`Handshake_code`/`Handshake_ok`/`TableAgree`/`IsBuiltFrom_φ`/
  `Requires`/`Side`/`EnvLedger`/`FairNonKilled`/`ResidualLedger`/`ManifestNoResidual`).
- **`ConcreteT1.antt` (87 declarations, commit `ff8908f`; report
  [`research/concrete-t1-2026-12-24.md`](research/concrete-t1-2026-12-24.md)):** concrete leaf
  `leafExec` (preamble `[p_claim_stack, p_check_room 80 125, p_exit_group 125,
  p_record_settings, p_run_main]`, `reserve = 4112`, `entry_bytes = 16`, `budget = 64`,
  `fail_status = 125`), `leafHandshakeCode`, `leafBuilt : IsBuiltFrom_φ leafProgram leafExec
  toy_w toy_w 64`, `leafInput`, `leafErun`, `leafFairNonKilled`, `leafHandshakeOk`,
  `leafEnvLedger`, `leafRunOf`, `leafMayEnd`, `leafWitness : L3Witness T leafErun`,
  `leafExplains`; `LeafT1Concrete`/`leafT1Concrete` (six of nine `T1Hyp_toy`-shaped fields
  concrete with `in_toy` repaired to `InToyR`), `T1HypR_toy`/`leafHypR_from`,
  `leafHypToyL3_uninhabited`, and `theorem1_leaf_toy` (all run/process premises concrete;
  conditional on `L3m : L3ModelL3` and `H : HypToyL3`). **Open:** `T1HypR_toy.is_built` and
  `.handshake_code` are universal over arbitrary `Exec` (refuted in `LeafClose`:
  `lcNotUniversalBuilt`/`lcNotUniversalHandshake`); `.no_residual : NoResidualAbort K_toy
  leafProgram` (closed in `LeafClose.lcLeafNoResidual`); no concrete `Theorem1` witness
  beyond the leaf.
- **`Vacuity.antt` (92 declarations, commit `d75d952`; report
  [`research/vacuity-audit-2026-12-24.md`](research/vacuity-audit-2026-12-24.md)):** `T1Hyp`/
  `T1Hyp_toy`/`HypL3`/`HypToyL3` are empty (`t1hyp_empty`/`t1hyp_toy_empty`), so
  `theorem1_restricted_closed`/`theorem1_l3{_toy}` are conditional on empty records;
  `Theorem1Statement` is inhabited vacuously (`theorem1Statement_witness`); `HasRes`/
  `HasResNoFaults` are inhabited vacuously; `Keep_BE` for `leafProgram` is empty for all
  `K`/`B` (`keepBE_leaf_false`); `Keep_B` at `B = 0` is empty (`keepB_leaf_zero_false`); leaf
  `henter` is empty (`enter_leaf_never_abortTree`); L3 records `Exec`/`Handshake_code`/
  `Handshake_ok`/`TableAgree`/`IsBuiltFrom_φ`/`Requires`/`Side`/`EnvLedger`/`FairNonKilled`/
  `ResidualLedger`/`ManifestNoResidual` are inhabited; `NoResidualAbort` is closed at the leaf
  by `LeafClose.lcLeafNoResidual`, `MeetsClaim_φ` is inhabited at the leaf by
  `L3Closure.l3cMeetsClaim`, and returned-run `L3Model` witnesses are supplied by
  `L3Closure.l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`; general `L3Model` remains
  unknown (`L3ModelL3R` is refuted at the leaf, `l3cNotL3ModelL3R`; unrestricted legacy
  `L3ModelL3` at the leaf is not refuted).

**`PortR2.antt` (124 declarations, commit `1f3068e`; report
[`research/portr2-2026-12-24.md`](research/portr2-2026-12-24.md)):** Theorem 1 over `InToyR`:
`ExplainsR`, `L2ModelR`, `L3WitnessR`, `L3ModelR`; `T1HypR`, `T1HypR_toy`, `T1CoreR`,
`T1HypR_close` (derives `has_res` from `PortR.has_res_HasRes_R` for `K_toy`), `T1GuaranteeR`,
`T1ConclusionR`; `theorem1_restricted_R`, `theorem1_restricted_closed_R`,
`theorem1_at_witness_R`/`theorem1_at_witness_core_R`/`theorem1_at_witness_toy_R`,
`theorem1_with_mir_keep_R` (connects `replay_has_res_fair_R` with the T1 conclusion); L3
instantiation `HypL3R`/`HypToyL3R`/`L3ModelL3R`/`ConclL3R`, `theorem1_l3_R`/`theorem1_l3_toy_R`.
Concrete leaf: `leafRowToyw`/`leafResProofToyw`, `leaf_keep_toyw_R` (`64 ≤ B`), `leafWitnessR`,
`leafHypR_toy_from`, `leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (all fields concrete except
`NoResidualAbort K_toy leafProgram`; conclusion's inv/run definitionally `leafInvR`/`leafRun` via
`leaf_concl_inv_R`/`leaf_concl_run_R`), `theorem1_leaf_toy_R` (also exposes universal
`is_built`/`handshake_code`), `theorem1_leaf_toy_R_from_L3`; `witness_fails_keep_BR`/
`witness_fails_keep_BR_leaf` (`Keep_BR` empty for `B < 64` at the leaf; threshold 64 sharp).
**Open:** `NoResidualAbort K_toy leafProgram` (closed in `LeafClose.lcLeafNoResidual`);
universal `is_built`/`handshake_code` (refuted in `LeafClose`); `hseq : SequentialSubset p`/
`L3ModelL3R`/`HypToyL3R` in general — at the leaf these are settled by `L3Closure.antt` (52 at `f529373`; 49 at `aaabd75`; adds `l3cMeetsClaim_gen` + projections,
commit `aaabd75`): `SequentialSubset leafProgram` inhabited (`l3cSequential`), universal
refuted (`l3cNotUniversalSequential`), `HypToyL3R`/`HypL3R` refuted (`l3cNotHypToyL3R`/
`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`) and `L3ModelL3R` at the leaf refuted
(`l3cNotL3ModelL3R` via `l3cErunAbort`), with `LeafHypPointed`/`T1CoreR` inhabited
(`l3cLeafHypPointed`/`l3cLeafCore`) and returned-run-restricted `L3ModelL3R`/legacy witnesses
supplied (`l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`);
arbitrary-program `L3ModelL3R` and unrestricted legacy `L3ModelL3` at the leaf remain open;
`replay_has_res_fair_R` hypotheses (`InToyR`, `ResProof ... K_toy`,
`MIRRun`, `Starts_B`, `NotStackExhaustStep`, `IsFair`, `RequiresToyR`) — instantiated at the
leaf by `LeafClose.lcLeafReplay` with concrete `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/
`lcMirNoStackExhaust`; arbitrary-`K` `Keep_BR`/`HasRes`; legacy `KeepBE`/`Theorem1`/
`Theorem1Closed`/`Theorem1L3` intact and legacy-`InToy` shaped.
**`LeafClose.antt` (80 declarations, commit `8f8487a`; report
[`research/leaf-close-2026-12-24.md`](research/leaf-close-2026-12-24.md)):** closes the leaf
theorem. `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` via finite reachability
(`LcReach` `lr0`–`lr5`, `lcStepReach`, `lcStepsReach`, `lcStartEq`, `lcNoAbortKind`,
`lcNoAbortAt`; only allowed halt beyond `returned ret0v` is `aborted stack_overflow`; heap/
table/type/user aborts unreachable). Universal `is_built`/`handshake_code` refuted
(`lcNotUniversalBuilt`, `lcNotUniversalHandshake`, exact obstruction
`lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake : IsBuiltFrom_φ … →
Handshake_code …`). Concrete leaf `lcMirRun : MIRRun leafProgram worldEmpty inv0`,
`lcFairMIR : FairMIR lcMirRun`, `lcFairRun : (it) → IsFair (may_block it) (runOfR T lcMirRun)`,
`lcStartsB`, `lcMirNoStackExhaust`; `lcLeafReplay : (it : Assumptions) → …` instantiates
`replay_has_res_fair_R` at the leaf. Fully closed `theorem1_leaf_toy_R_closed : ConclL3R T …
leafExec leafErun` and `theorem1_leaf_toy_R_closed_keep` (conclusion + replay package, no
remaining hypotheses beyond `R`, `T`, `it`). `theorem1_leaf_toy_R` and
`theorem1_with_mir_keep_R` stay unclosed because their `T1HypR_toy` universal fields are false
over arbitrary `Exec`; the closed route uses `theorem1_leaf_toy_R_core`/`lcLeafReplay`.
**`L3Closure.antt` (52 declarations at `f529373`, 49 at commit `aaabd75`; adds `l3cMeetsClaim_gen`/`l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`; report
[`research/l3model-2026-12-25.md`](research/l3model-2026-12-25.md)):** closes/refutes the
remaining leaf L3 hypotheses. `HypToyL3R`/`HypL3R` are refuted at the leaf by the
empty-preamble `lcBadExec`: `l3cNotHypToyL3R`, `l3cNotHypToyL3R_handshake`, `l3cNotHypL3R`.
Strongest inhabitable pointed variant `LeafHypPointed` (`l3cLeafHypPointed`, keeping every
`T1HypR_toy` field with `is_built`/`handshake_code` specialized to `leafExec`) and `T1CoreR`
(`l3cLeafCore = leafT1CoreR_from T lcLeafNoResidual`, no hypotheses). `L3ModelL3R` at the
leaf is refuted (`l3cNotL3ModelL3R`) via the aborting MIR run `l3cErunAbort` (`outcome =
aborted stack_overflow`, `trace = []`; `l3cAbortRunOf`/`l3cAbortFair`/`l3cAbortHandshake`/
`l3cAbortLedger`); any `L3WitnessR` would contradict `leaf_keep_toyw_R T 64 omega`'s ending
exclusion (`l3cNoWitnessAbort`). Returned-run-restricted witnesses `l3cModelR_returned` (R)
and `l3cLegacyModel_returned` (legacy) with `l3cLeafWitnessLegacy = leafWitness T`. Concrete
`SequentialSubset leafProgram` (`l3cSequential = leafSequential`) and `MeetsClaim_φ leafProgram
zero K_toy 64 leafExec` (`l3cMeetsClaim`, `no_residual = lcLeafNoResidual`, `ends_well =
l3cMayEndAs` via finite `LcReach`) are inhabited; general `(p : Program) → SequentialSubset p`
is refuted (`l3cNotUniversalSequential` via `l3cNoMainProgram`). `theorem1_leaf_toy_R_closed`
remains closed (`l3cLeafConcl = theorem1_leaf_toy_R_core T lcLeafNoResidual`);
`l3cTheorem1_leaf_from_L3m_only`, `l3cTheorem1_l3_toy_R_leaf` and `l3cLeafFromL3_empty`
reduce/instantiate `theorem1_l3_toy_R` at the leaf, where both premises are empty.
Visibility-only `pub` marks were added in `ConcreteT1` (`leafHandshakeCode`, `leafBuilt`,
`leafEndsShape`), `LeafClose` (`lcS0`, `lcStepReach`, `lcStepsReach`, `lcStartEq`,
`lcLeafNoResidual`, `lcNotUniversalHandshake`, `lcNotUniversalBuilt`) and `PortR2` (`HypL3R`);
no trusted file was edited. Open: unrestricted legacy `L3ModelL3` at the leaf is not refuted
(missing: `Runs_B`-uninhabited for singleton `ToyArgs` — the fault-after-frame run fails
`FairB`); arbitrary-program `L3ModelL3R`, arbitrary-`K` `Keep_B`/`HasRes`, and the `L2Sim`
bridge remain open.
**`L3.antt` (50 declarations, 2026-12-24; report
[`research/l3-2026-12-24.md`](research/l3-2026-12-24.md)):** `Theorem1.antt` is untouched;
`L3.antt` defines concrete record-based versions of the executable-side predicates it takes as
parameters: `Input` (toy input bundle with `handshake_rsp` `S0`, `claimed_bottom` `C`,
`reserve`, `x_rt` `X_rt`, `signal_envelope` `E_sig`, `fair`/`killed`), handshake arithmetic
(`r15 x = C + reserve`, `main_entry_rsp x = S0 − 8`, `entry_bytes = 16`, `E_rt_A x = 16 + X_rt`,
`E_rt_B x = reserve + E_rt_A x`, `RoomA`/`RoomB`), `PreambleInstr`, `Exec`, `Handshake_code`,
`Handshake_ok`, `TableAgree`, `IsBuiltFrom_φ`, `Requires`, `Side`, spawn-free scanners
(`SpawnFreeRvalue`/`Vector`/`Body`/`Stmt`/`Arms`) + `SequentialSubset`, `RunOf`, `EnvLedger`,
`FairNonKilled`, `NoResidualAbort`, `ResidualStatus`/`ResidualLedger`/`ChannelClosed`/
`ResidualLedgerOK`/`ManifestNoResidual`, `MeetsClaim_φ`. Proved: `room_A_to_B`, `room_B_to_A`,
`room_equiv`, `main_entry_plus_8`, `main_entry_slack`, `handshake_form_b`, `side_requires`,
`side_budget`, `no_residual_{heap,table,type,user}`, `manifest_no_residual_ok`. Limits: the
records are checked types with no concrete `Program`/ELF/run inhabitants; `Handshake_code` has
no inhabitant; `Handshake_ok` is an input premise; `FairNonKilled` reads flags from `Input`;
`RunOf.main_run` is a `MayEnd` field; `SequentialSubset` is a syntactic scanner. (Leaf
instances of these records are supplied by `ConcreteT1`/`LeafClose`, and `L3Closure` supplies
`l3cSequential`, `l3cMeetsClaim`, `l3cLeafHypPointed`, `l3cLeafCore`,
`l3cModelR_returned`/`l3cLegacyModel_returned`.) The manifest
generator prototype is at [`prototype/manifest/`](prototype/manifest/) (`gen_manifest.py`,
README, sample log/manifest; Python stdlib; not the P3.5 build output). Runtime-handshake
review (read-only): source handshake arithmetic/placement are sound under the form-B reading
(`S0 − C ≥ B + reserve + 16 + E_sig`, equivalent to form A `S0 − r15 ≥ B + 16 + E_sig` with
`X_rt = 0`); fixes needed before merge: `CountsMainReserve`/lower bound in
`Object.IsRuntime`/`is_for`, bootstrap hardcoded `0 0` vs `usual_config`, tie constants,
document/prove startup `X_rt` vs `reserve`, refresh stale runtime theory/proofs; the runtime
copy is not built/re-proved.

### Item 6 — `STACK-BOUNDED.md`

**Delivered as a design-stage partial manifest** at [`STACK-BOUNDED.md`](STACK-BOUNDED.md).
It adapts the [`evaluation-plan.md`](evaluation-plan.md) §11 schema fields with honest
status fields: exact toy declarations checked (refreshed to the 1906-declaration, 41-module
check at HEAD `393189d`; zero warnings, peak 18431.5 MB at the 18.0 GB cap; 2026-12-29
additions `L3Closure` 54/`LeafK` 26/`H1Link` 36/`P03Concrete` 96/`L2SimBridge` 6/`Term` pub
marks and visibility-only marks), merged layers, residual channels, assumptions/obligations, and proposed handshake
fields. It
It is not generated build output and claims no real RQ1 theorem, handshake, runtime, or
`IsBuiltFrom` link. An [`artifact/`](artifact/) package skeleton (commit `9cc291f`:
`verify.py`, `reproduce.ps1`, `manifest.json`, `checksums.sha256`, README; stage
`M1-toy-partial-1545`, 129 checksum entries, static 24-module/1545 scan; never invokes
`antt`; refreshed to 1545 in commit `a43e8fd`, 129 checksum entries, `RESULT: PASS`; refreshed to 1701/27 (`M1-toy-partial-1701`, 1701 declarations / 27 modules including `P03Concrete` 83 and `ResourcesInst` 24; commit `5e22a45`, 141 checksum entries, `RESULT: PASS`), refreshed to 1734/28 in commit `e212334` (`M1-toy-partial-1734`, 144 checksum entries, `RESULT: PASS`), refreshed to 1803/31 in the 2026-12-26 first pass (`M1-toy-partial-1803`, 157 checksum entries, `RESULT: PASS`), refreshed to 1806/32 in the second 2026-12-26 pass (`M1-toy-partial-1806`, 160 checksum entries, `RESULT: PASS`), refreshed to 1833/38 in the 2026-12-26 third pass (`M1-toy-partial-1833`, 175 checksum entries, `RESULT: PASS`), to 178 entries with cert-checker 145 in the fourth pass (`061c136`), and to 1851/39 in the fifth pass (`M1-toy-partial-1851`, 1851 declarations / 39 modules including `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 168 cert tests, 183 checksum entries, `RESULT: PASS`), to 187 checksum entries with cert-checker 195 in the sixth pass (`M1-toy-partial-1851`, 195 cert tests, `RESULT: PASS`), to 190 checksum entries with cert-checker 218 in the seventh pass (`M1-toy-partial-1851`, 218 cert tests, `RESULT: PASS`), to 193 checksum entries with cert-checker 248 in the eighth pass (`M1-toy-partial-1851`, 248 cert tests, `RESULT: PASS`), to 204 checksum entries with cert-checker 268 in the ninth pass (`M1-toy-partial-1851`, 268 cert tests, `RESULT: PASS`), to 209 checksum entries with cert-checker 313 in the tenth pass (`M1-toy-partial-1876`, 1876 declarations / 40 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 313 cert tests, `RESULT: PASS`), and to 213 checksum entries with cert-checker 335 in the eleventh/twelfth pass (`M1-toy-partial-1885`, 1885 declarations / 40 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 335 cert tests, `RESULT: PASS`; 212 before `docs-1885`), and to 218 checksum entries with cert-checker 348 in the thirteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 348 cert tests, `RESULT: PASS`; 217 before `docs-1887`), and to 222 checksum entries with cert-checker 384 in the fourteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; zero warnings, peak 18431.8 MB, 384 cert tests, `RESULT: PASS`; 221 before `docs-384`), and to 224 checksum entries with cert-checker 392 in the fifteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; zero warnings, peak 18431.8 MB, 392 cert tests, `RESULT: PASS`; 223 before `docs-392`), and to 227 checksum entries with cert-checker 424 in the sixteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; zero warnings, peak 18431.8 MB, 424 cert tests, `RESULT: PASS`; 226 before `docs-424`), and to 263 checksum entries with cert-checker 708 in the 2026-12-29 nineteenth pass (`M1-toy-partial-1906`, 1906 declarations / 41 modules including `H1Link` 36, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96 and `L2SimBridge` 6; zero warnings, peak 18431.5 MB, 708 cert tests, `RESULT: PASS`; 262 before `docs-1906-round9`)) for the 1906/41 library; report
[`research/artifact-2026-12-24.md`](research/artifact-2026-12-24.md))
packages the non-AnTT checks and a §11-shaped manifest skeleton. A Python stdlib
manifest-generator prototype exists at
[`prototype/manifest/`](prototype/manifest/) (sample output only). A Python 3 stdlib
`rq1-stack-cert/1` checker prototype exists at [`prototype/cert-checker/`](prototype/cert-checker/)
(canonical JSON, ELF64 reader, x86-64 decoder subset, `V(E,C)` with corrected budget
arithmetic `reserve == 4112`/`E_rt >= 16`/`threshold = B_root + E_rt + E_sig`, interval
post-fixpoint, probe policies, 52 codes, reference analyzer for small fixtures;
**838/838 tests pass, no skips** via `python -m unittest discover -s tests` from `prototype/cert-checker`;
2026-12-30 round 10 + red-team round 10 adds rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups (+43 in `tests/test_round10_decoder.py`), 9 soundness bug classes fixed RT10-1..RT10-9 (+22 in `tests/test_redteam_round10.py`), red-team round 10b (+15 in `tests/test_redteam_round10b.py`, 4 soundness bug classes fixed), red-team round 10c (+18 in `tests/test_redteam_round10c.py`, 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation); round 10d (+32 in `tests/test_redteam_round10d.py`, 8 finding groups fixed, 3 stale expectations updated);
2026-12-29 round 7 + red-team + round 8 adds constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32, real-ELF
RELRO/dynamic/symbol shapes +38, hardening folded const-index restore + component-wise rbp
widening + manifest/CODES audit +30, red-team fixes +19+29, round 8 bitwise/not/neg/imul
constprop + decoder forms + deterministic fuzz +22+21+10, E7 prep `scripts/e7_real_elf_prepare.sh` +
`backend_forms_pie` fixture +9 (reports `research/checker-round7-2026-12-29.md`,
`research/checker-e7-prep-2026-12-29.md`);
2026-12-27 round 6 adds 32 tests in `tests/test_index_constprop.py` (decode const_op metadata 3,
copy propagation 5, zero idiom 3, arithmetic propagation 7, shift propagation 4,
kills/partial writes 4, loop/control flow 3, propagation end-to-end 3) — decode additive
defaulted `Instr` fields `const_op`/`const_src`/`const_width`/`const_arg` on pure register
Neutral forms (reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr
imm8/1); `checker.py` single `_const_result` shared helper before the `_written_gprs` kill
loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend,
overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only;
`tests/test_index_constfold.py` 3 stale no-propagation expectations updated to non-propagated
killers (43 cases unchanged); no fixture changes (12 certified functions mir 0..11 + probes
mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no
memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and
hardware shift-count masking unknown, no-base SIB never folded stack-relative, folded
spilled-slot restores `unsupported_dynamic`; 2026-12-27 round 5 adds 8 tests (7 in `tests/test_index_constfold.py`
`TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`
`test_fixture_const_index_fold_function`) — 32-bit `B8`/`C7` zero-extended and REX.W `C7`
sign-extended const-index folds pinned, high-bit zero-extension store rejects
`access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes still kill
and reject `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary
non-stack with escape tracking preserved while provenance index still rejects
`indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11
(`const_index_fold` @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740 ->
`indexed_stack_access` at 0x1750), TEXT_SPAN 0x800, elf sha256 `48819adf...`, plan
`bc978e60...`, `tests/test_hardening_round3.py` manifest ids 0..11; limits: constants only
from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero
propagation, no-base SIB never folded stack-relative, folded spilled-slot restores
`unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets;
2026-12-27 round 4 constant-index folding adds 36 tests in `tests/test_index_constfold.py`
(`Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in
`_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/calls/
jumps/rets/leave, `_s64`-reduced folding of `c*scale` into exact stack displacement via
`_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with
pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`; limits:
full-width immediate movs only per straight-line segment, no copy/arith/xor-zero propagation,
no-base SIB not folded, folded spilled-slot restores `unsupported_dynamic`, far offsets
>= 2^63 like directly encoded far offsets);
2026-12-27 round 3 hardening adds 13 tests in `tests/test_hardening_round3.py` (fixed-seed
deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit
mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted
certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected,
8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and
red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0
dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte
raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found);
2026-12-27 round 2 adds the P2 window transient call dip (`CallRel`/`CallInd` peak `s+8`
checked against the reserve and included in `W_max`, `s` propagated unchanged; stable-depth
loops with call accept, straight-line consecutive calls no longer accumulate, growing loops
still reject), decoder `0F AE E8/F0/F8` lfence/mfence/sfence exact bare `Neutral` and
`0F AE /7` clflush m8 read-class (other `0F AE` forms reject), expanded deterministic ELF
fixture 12 certified functions mir 0..11 + probes mir 12..18, text span 0x800, elf sha256
`48819adf...`, plan `bc978e60...`, 22 tests in `tests/test_forms_round2.py`;
2026-12-27 widening/forms round adds bounded threshold widening (`WIDEN_AFTER = 64`, ladder
`(64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24, 1<<32, MAX_PHI)`, per-component snapping,
phase-2 post-fixpoint unchanged; stable-depth loops accepted, growing loops rejected),
`shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe` (`0F 38 F0/F1`), `crc32` (`F2 0F 38 F0/F1` incl.
`66 F2 0F 38 F1`), indexed operand metadata (`index_reg`/`scale`/`sib_base_reg`;
`base_reg`/`mem_kind` shape preserved), shared-resolver reject codes `indexed_stack_access`
and `stack_ptr_escape`, `enter`/`ret imm16` still `unsupported_instr` with exact reasons,
Rattle end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py` (`tests/test_certcheck.py`
unchanged); 2026-12-27 tooling round adds `certcheck/tooling.py` strict `rq1-stack-cert-job/1` job parser,
P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical
`rq1-stack-cert-manifest/1` sidecar with `parse_manifest_bytes`/`verify_manifest_bytes`,
`certcheck/emit_cli.py` `emit|verify|verify-manifest`, 20 new tests in
`tests/test_tooling.py`, and deterministic byte-built x86-64 ELF64 static PIE fixture
`tests/fixtures_elf/rattle_shapes_pie.elf` (16384 B, sha256 `76b8090c...`; 8 certified + 4
uncertified probe functions; 12 remaining real-Rattle-ELF rejection points in
`tests/fixtures_elf/README.md`)).
Hardened 2026-12-26 with Rattle frame shape (`LeaStackAddr`, non-VEX `movaps`/`movapd`,
above-entry callee-saved frame saves protecting return slot `[0,8)`, matched `mov rsp,reg`
restores, analyzer rbp intervals), analyzer intra-function jump-table CFG edges for resolved
`jmp [rip+slot]` read-only slots, explicit probe witnesses for matched restore drops
>= 4096, 64-bit `mov GPR,rsp` copy origins, spilled stack-pointer restore provenance with
exact static rsp drift, targeted rbp fallbacks, cross-base spilled restore slots
canonicalized via the tracked in-block rbp-rsp gap and exact static rsp drift, and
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
pop; known gaps: `enter` (C8) and `ret imm16` rejected, privileged/runtime forms rejected,
indexed stack-derived accesses rejected `indexed_stack_access`, post-escape non-stack reads
rejected `stack_ptr_escape` (straight-line-segment scoped; non-indexed `push qword [reg]`
through provenance still Neutral; storing rsp/rbp itself is not escape), non-exact/unknown
pointer arithmetic, drift through unknown writes, no proved x86 checker, A14 tested at 65,537
targets, no real Rattle ELF (the
`tests/fixtures_elf/` PIE is a deterministic synthetic byte-built fixture, not a real Rattle
binary; 12 remaining real-Rattle-ELF rejection points are documented in its README). It is a behavioral
reference model for the future AnTT `V_sound` proof, not the proved checker. A **dry-run**
evaluation harness skeleton exists at [`prototype/eval/`](prototype/eval/) (E1'–E12' rows:
125 rows, 69 pass, 0 fail, 56 blocked; manifest generator; deterministic; parses a captured
753/15 check log, never invokes `antt`; row labels are dry-run, **not paper evaluation
results**).

---

## Deliberate toy deviations and `[check]`s

| Area | Design (`m1-killgate.md`) | Implemented toy | Status |
|---|---|---|---|
| Program/code source | abstract `p : Program` with `InToy p` | `CodeTable` function table plus explicit code tables `codeP0`–`codeP3` in `Toy.antt`; `Toy.antt` adds `InToy` (`main_fn`, `functions`, `enter_agree`, `enter_all`, `code_toy`, `no_foreign`, `no_system_calls`, `no_statics`) and `ToyId`/`ToyCode`; `ToyProgram.antt` (35) constructs concrete `leafDecls`/`leafFunction`/`leafCode`/`leafProgram` and proves `intoy_uninhabited : (p) (code) → InToy p code → ⊥`; `InToyFix.antt` (62) defines repaired `InToyR` inhabited by `leafInToy` / `leafInToyTables`, with `leafResProof` for `NilArgs` and `code_adm`/`ToyCodeA`/`CodeAdm`; `PortR.antt` (171) ports the match/HasRes layer to `InToyR` (`has_res` for `K_toy`, concrete `leaf_keep_R`/`leaf_keep_tables_R`); `ConcreteT1.antt` (87) gives concrete leaf runs/fields and `T1HypR_toy`; `Vacuity.antt` (92) proves `T1Hyp`/`T1Hyp_toy` empty and `Keep_BE` for `leafProgram` empty; `PortR2.antt` (124) ports the old-only replay/`Keep_BE`/fairness/Theorem 1 wiring to `InToyR` (`theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy leafProgram` remaining; sharp `B = 64` leaf threshold); `LeafClose.antt` (80) closes `lcLeafNoResidual`, refutes the universal `is_built`/`handshake_code` fields, supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`; `P03Concrete.antt` (83) proves P0 blocked (`p0_no_codeP0`/`p0_not_intoy_nil`), documents P1–P3 blockers, and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; legacy `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy` | deliberate; legacy `InToy` vacuous; `InToyR` ports done in `PortR`/`PortR2`; leaf closed in `LeafClose`; legacy copies and old `codeP0`–`codeP3` `InToyR` inhabitants open (P0 blocked, P1–P3 blockers documented, new non-empty-argument `puInToy` supplied; P0–P3 threshold realizations unachieved) `[check]` |
| Row shape | `ResRow.need : List Value → ℕ`; rows for all reachable `g` in `ResProof` | `ResRow` indexed by `args`, field `need : ℕ`; `ResProof` takes `Admitted : List Value → Type 0` and stores `row : (args) → Admitted args → ResRow ...` plus pointwise `entry_need`; callee derivations inline in `d_call` | deliberate (toy code tables match argument constructors); round-1 redesign removes the old arbitrary-`args` gap and makes the universal P2 threshold provable at `B ≥ 8256`; `[check]` remains for the real `ResRow.need : List Value → ℕ` shape |
| Call rule | composite `res_call` over `Rule.Logic`/`CanCall` | round 3 merged `Allow` pile + split: `d_call` carries `le` and split `spend : Allow T n ⊢ upd (Allow T (n - w callee.id) ∗ Top T (n - w callee.id) (w callee.id))`; `ResCtx.rc_cons` carries `split`/`rejoin`; `step_match_enter`'s `calls` clause consumes `spend` from `rm_call` and builds `allow_rejoin`; no `Rule.Logic` instance | deliberate; generic rules M2; H1 model-instance residual closed by `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`: concrete `modelR`/`modelT` from `build_model (a_table ℕ zero)`, `allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`), while the semantic link `Allow modelT n` ↔ `StackThread.used`/`B`/`w` is proved at the possibility/credit level by `H1Link.antt` (33, `76e1a9f`: `AllowHolds` on `modelR.Carrier`, `AllowPossible`/`allow_possible`, `AllowHolds_*` moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`, `Saved`/`CtxPossible` split/rejoin invariant); the cell-level iff/countermodel (blocked by private `RattleSep.Proofs.Model` carrier cells; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible`/`StepBMatchPossible` are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; the single-term attempt hit kernel `ResourceLimit` at 18 and 20 GiB) remain open; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`) |
| Loop/recursion | `Leading.Leads` (finite chain or `ResLeads`) + `α : ℕ → Measure` | P1 three syntactic `d_choose (fin 0)` unrollings; P2 structural recursion `rec_body` on `x` with `omega`; no `Leads`/`Measure`; merged `Term.antt` has the finite fuel mirror `FDeriv`/`FCtx`/`LiveFuel`/`FuelState` and `run_terminates` | deliberate; not exercised; M2 |
| `Resources`/`Table` | toy `Resources` carrying `T_allow` | `Allow`/`Res` section over `{R : Resources}` and `(T : Table ℕ)`; concrete closed `modelR : Resources`, `modelResources` and `modelT : Table ⦃R = modelR⦄ ℕ` constructed in `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`, with `allowModel`/`allowModel_zero`, `allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground `allow_spend_96_32`/`allow_split_96_32`/`allow_rejoin_64_32`, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`), plus the `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`) concrete carrier semantics, `AllowPossible`/`allow_possible`, `AllowHolds_*` moves, credit link `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and `Saved`/`CtxPossible` split/rejoin invariant (possibility-level link to `StackThread.used`/`B` proved; cell-level iff/countermodel and concrete-state `AllowSound` threading open; `StepMatchPossible`/`StepBMatchPossible` are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2); universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`) | H1 "no concrete semantic model instance" closed (`ResourcesInst`, no trusted edits); possibility-level semantic link proved (`H1Link`); cell-level model soundness `[check]` (needs a public cell API or `not_restore` in trusted `RattleSep.Proofs.Model`); the model is the trusted generic model, not a bespoke interpretation of the toy's allowance cells |
| Runs/fairness | `Fairness.Run` specialized to one thread | `RunB` + custom `FairB` (single-thread, no `to_writes`); `Runs_B = Starts_B × FairB`; `project_run`/`project_run_of_runs` produce a local `ErasedRun {state, step}`; `run_match` matches along `RunB`; `Term.antt` proves `run_terminates`, `ends_exists`, `fair_no_infinite_stutter`, `first_actual`/`first_actual_root` from a separate `RootFuel`; `HasRes.antt` (90) proves `run_terminates_toy2` from `InToy` + `ResProof` with no `RootFuel`; `Replay.antt` (85) defines `MIRRun`/`FairMIR`/`FairBE` and proves `FairMIR → FairBE`; `KeepBE.antt` (89) adds `runOf`, `fair_to_fairMIR` (trusted `IsFair` → `FairMIR` under the toy invariant/`toy_in_calls_false`/`toy_is_runnable`), `fairMIR_to_fairBE`, `fair_to_fairBE`, `may_block_toy`, `fair_to_fairBE_may_block`, `replay_has_res_fair`, and `keep_BE_false` (unrestricted `Keep_BE` false); `PortR.antt` (171) proves `run_terminates_toy2`/`ending_toy` over `InToyR` with no `RootFuel`; `ConcreteT1.antt` (87) gives a concrete 4-step leaf `RunB`/`Starts_B`/`FairB`/`Runs_B` (`leafRun`/`leafStarts`/`leafFair`/`leafRuns`) and `leafKeepConcrete`; `Vacuity.antt` (92) inhabits `Starts_B`/`RunB`/`FairB`/`Runs_B`/`Ends`/`NoStackFault`/`NoStackAbort` and proves `Keep_BE` for `leafProgram` empty for all `K`/`B` (`keepBE_leaf_false`); `PortR2.antt` (124) proves the `InToyR` fairness bridge (`fair_to_fairMIR_R`/`fair_to_fairBE_R`/`replay_has_res_fair_R`) and the leaf threshold `Keep_BR` iff `64 ≤ B` (`leaf_keep_toyw_R`, `witness_fails_keep_BR_leaf`); `LeafClose.antt` (80) supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay` | toy-level; `IsFair → FairBE` and per-run `replay_has_res_fair(_R)` (needs `NotStackExhaustStep`) proved; exact `Run`/`Terminates` packaging and fairness/goal transfer into `Keep_B`/`RattleMachine.Fairness.Run` `[check]`; legacy `InToy` vacuous; `Keep_B` at high `B` (legacy shape) unknown, `Keep_BR` at leaf proved for `64 ≤ B` (`PortR2.leaf_keep_toyw_R`); leaf replay instantiated (`LeafClose.lcLeafReplay`) |
| Start/root frame | initial `calls` step pushes `(main, w main)` | `Starts_B` requires `frames ≡ []`, `used ≡ 0`; round 1 proves `root_step_kind`/`root_step_calls`/`root_step_head`/`root_fault_guard`/`entry_le_is_root_guard`; round 2 `root_lm`/`init_match`/`starts_match` build the root `LiveMatch` from a `ResProof` row; `Term.antt` `first_actual_root` + `rootfuel_P0/P1/P3` (and `rootfuel_P2` at 8256 via `P2_universal` at `f529373`); `HasRes.antt` `root_lt`/`starts_toy` build the root `ToyState` from `ResProof` | root credit, first-actual wrapper and `has_res` assembly for `K_toy` checked; `RootFuel` now complete for P0–P3 but unused by `HasRes` and vacuous over legacy `InToy`; arbitrary-`K` `HasRes`/`Keep_BR` proved under `KZeroOK` in `ResK` and refuted without it at the leaf |
| L2 machine | `ToyState` with return stack, `used : ℕ`, `call_fault`; real L2 uses bytes | `ToyState`/`ToyRun`/`ToyStep` (14 constructors, `toy_live`/`toy_fault`) and `valid_sound` proved; `Cert.δ : Option ℕ`; no return-slot bytes; faults are terminal `toy_stop` and `valid_sound` only constrains live states; L2 additions `valid_sound_strong`, `valid_sound_faulted_run`, `pages_covered` (`Check` +30, `Toy` +4); `L2Sim.antt` adds absolute-page `PageGapsOK`/`pages_covered_abs`, `PhiAgree`/`L2Sim`/`ValidNoCallFault`, `valid_sound_to_no_stack_fault` (conditional on `L2Sim`), `probe_sequence_run`; `L2SimInhabit.antt` (47) adds concrete `flatCert`/`callCode`/`callRun`/`validCall`/`phiAgreeCall`/`validNoCallFaultCall`/`stutterRun` and `l2simCall` (all eight fields), `l2simCallNoStackFault`, `l2simCallBundle`, `flatCallFitsMir`/`concreteFlatCallFits`; `L2SimHalting.antt` (17) adds the non-degenerate halting `l2simHalting` over `leafRun`/`callRun`, `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits` and `haltingClosure`; `Vacuity.antt` (92) inhabits `Valid`/`ToyRun`/`NoCallFault`/`ProbeWitness`/`L2Sim`/`PhiAgree`/`ValidNoCallFault`; `ConcreteT1.antt` (87) adds `leafSequential : SequentialSubset leafProgram` and `leafRunOf : RunOf leafExec leafInput leafErun` | `valid_sound`/`valid_sound_strong`/`pages_covered_abs` proved; `L2Sim` non-degenerate halting instance `l2simHalting` proved (`L2SimHalting`) while `L2SimInhabit.l2simCall` remains degenerate (constant `callR`, pure-stutter `stutterRun`, no `Starts_B`/`Runs_B`/`FairB`); generic all-step bridge and flat/tree correspondence open; M2 refinement |
| Probe rule | every predecessor edge into probe sequence excluded | `Avoids code q pc` scans the whole code list and excludes `jmp`/`jcc` targets in `[q, pc]`; `ProbeWitness` requires nonempty, `fits`, `TouchSeq`, `GapsOK`, `Avoids`; `jump_probe_rejected_d`/`jump_probe_rejected` (ProbeWitness level) and Valid-level `jump_valid_rejected`/`jump_valid_rejected_all` reject the branch fixture; positive probed-`sub` fixture `fixtValid : Valid codePosFixt [] fixtCert`; base `valid_sound` does not consume the probe witness, `valid_sound_strong` adds state-level consumption; `L2Sim.antt` adds path-level `probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run` | `Valid`-level branch rejection, positive fixture and path-level history proved; base `valid_sound` does not take the witness; `Valid.probe`/`ProbeOK` policy split open |
| `Keep_B` argument | `Runs_B` quantifies fair runs | `(r : RunB) → Runs_B ... → ...`; `(it : Assumptions) → K.total ≡ some it → ...` | matches shape; `has_res` proved for `K_toy` over `InToyR` (`PortR.antt`, concrete `leaf_keep_R`/`leaf_keep_tables_R` for `Keep_BR`) and, vacuously, under legacy `InToy` (`HasRes.antt`; `intoy_uninhabited`); `Keep_B` at `B = 0` empty for `leafProgram` (`Vacuity.keepB_leaf_zero_false`), high `B` (legacy shape) unknown; arbitrary-`K` `HasRes`/`Keep_BR` proved under `KZeroOK` in `ResK` and refuted without it at the leaf; `Keep_BE` per-run via `KeepBE.replay_has_res` and `PortR2.replay_has_res_R` (needs `NotStackExhaustStep`), unrestricted `Keep_BE` false (`keep_BE_false`; `Vacuity.keepBE_leaf_false` for `leafProgram` without `InToy`), `Keep_BE_R` false (`keep_BE_R_false`), leaf `Keep_BR` iff `64 ≤ B`; `LeafClose` closes the leaf theorem (`theorem1_leaf_toy_R_closed`/`_closed_keep`, no remaining hypotheses beyond `R`, `T`, `it`) |
| Symbolic `w` | `⊢_res^w` symbolic in `w` | `w` is a function parameter in `StackMachine`/`Res`/`ResRow`/`ResProof`/`Keep_B`, instantiated to `toy_w` with literal thresholds | partial; generic `Side(w,B,params)` not built (`p0-budget-interface.md`); `L3.Side` is a record with `admitted`/`main_fits` |
| Step repertoire | MIR `StepBy` cases | `StackStep` has 7 constructors; `Replay.antt` (85) adds `StackStepE` with `performs`/`violates`/`calls_platform`/`misuses_platform`/`cleans_up`/`wakes_up`/`exhausts_any`, proves `project_stepE`/`replay_step`/`replay_run` (MIR→decorated, conditional on `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FairMIR`), and `OldBy`/`OldMIRStep`/`replay_by_old`/`replay_step_old`; `Theorem1Closed.antt` (12) proves `replay_keep_BE` and the old-only bridge (`old_keep_BE`/`has_res_old_keep_BE`/`replay_has_res_old`); `KeepBE.antt` (89) proves `replay_run_res`/`replay_has_res`/`replay_has_res_fair` (needs `NotStackExhaustStep`, no old-only premise/`CallFitsRun`/`NoSpawnStep`), credit-based `CallFits`, the `IsFair` bridge, `old_to_nse`/`toy_nse_to_old`, and `keep_BE_false`; `Vacuity.antt` (92) proves `Keep_BE` for `leafProgram` empty for all `K`/`B` (`keepBE_leaf_false`) and leaf `henter` empty (`enter_leaf_never_abortTree`); `LeafClose.antt` (80) supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`; `allocate_stack`/`find_thread_local` are not per-call charges; old `Keep_B`/`project_step` unchanged | extended repertoire, replay, fairness bridge, credit `CallFits` and per-run `Keep_BE` clauses proved; `NotStackExhaustStep` not discharged, unrestricted `Keep_BE` false, old-only bridge still conditional, executable/MIR correspondence open |

Other points remain `[check]`: exact `Run`/`Terminates` packaging and fairness/goal
transfer from `ErasedRun` into `Keep_B`/`RattleMachine.Fairness.Run`; `ResJudge.CodeTable`
correspondence to Rattle `Program`/`Function`/denotation (no concrete legacy `InToy`
inhabitant; `intoy_uninhabited`; the toy match/HasRes layer is ported to `InToyR` in
`PortR.antt`, while `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`); `valid_sound` formulation via
`Goes` and its link to `Keep_B`; `d_call.spend` consumed by `step_match_enter`/`ResCtx` and
the concrete `Resources`/`Table` model instance is constructed in `ResourcesInst.antt`
(`modelR`/`modelT` from `build_model (a_table ℕ zero)`, `allowModel`/`allow_spend_model`/
`allow_split_model`/`allow_rejoin_model`, `res_ret_model`, `P0_model`–`P3_model` (P2
per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`, and
`H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`) adds the concrete carrier `AllowHolds`/`AllowPossible`/
`allow_possible`, carrier moves, the `AllowSoundSt`/`model_live_sound` credit link and the
`Saved`/`CtxPossible` split/rejoin invariant (possibility-level link to
`StackThread.used`/`B` proved; cell-level iff/countermodel blocked by private carrier cells in
`RattleSep.Proofs.Model`, exact needed trusted lemma in `research/h1-link-2026-12-25.md`;
concrete-state `AllowSound` (specific carrier state `g`) threading; `StepMatchPossible`/
`StepBMatchPossible` are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` is
threaded through both by `H1StepSound.antt` 2; the single-term attempt hit kernel
`ResourceLimit` at 18 and 20 GiB); universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); subtraction guards are separate `≤`
premises; L2 refinement (bytes, interval `[lo, hi]` rsp, return slots); generic all-step
`L2Sim` bridge (the non-degenerate halting `l2simHalting` is proved in `L2SimHalting.antt`) and compiled flat/tree simulation; `NotStackExhaustStep` and executable/MIR correspondence (trusted
`IsFair → FairMIR → FairBE` is proved by `KeepBE.fair_to_fairMIR`/`fair_to_fairBE`);
`NoResidualAbort` formalization (now a record in `L3.antt`; the leaf instance is proved by
`LeafClose.lcLeafNoResidual`, general instances open); leaf L3 hypotheses settled by
`L3Closure.antt` (52 at `f529373`; 49 at `aaabd75`; adds `l3cMeetsClaim_gen` + projections): `HypToyL3R`/`HypL3R` and `L3ModelL3R` refuted at the leaf,
`LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ` at the leaf inhabited,
returned-run-restricted witnesses supplied; unrestricted legacy `L3ModelL3` at the leaf and
arbitrary-program `L3ModelL3R` remain open.

---

## Stop-trigger assessment (`m1-killgate.md` §6, triggers a–f)

| Trigger | Assessment |
|---|---|
| (a) `Allow`/`⊢_res` needs edits to trusted `semantics`/`Machine`/`Thread`/`Fold` or a new `axiom` | **Not fired.** All files are new under `logic/stack`; `Machine.antt`/`Thread.antt`/`Fold.antt` untouched; no new `axiom`/trusted primitive in the main library. |
| (b) `Table ℕ` for `Allow` cannot live in a local `Resources` instance and needs trusted `triples`/`Machine` record edits | **Not fired.** `Allow`/`Res` are section-parameterized over `{R : Resources}` `(T : Table ℕ)` and typecheck as-is; `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs the concrete instance from the trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` without editing trusted `triples`/`Machine` records (closed `modelR`, `modelResources`, `modelT`, `allowModel`, `allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`). `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`) closes the possibility-level semantic link (`AllowHolds`/`AllowPossible`/`allow_possible`, `AllowHolds_*` moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`, `Saved`/`CtxPossible` call/return invariant); remaining: the cell-level iff/countermodel for old restore (blocked by private carrier cells/`holds`/`table_at` in `RattleSep.Proofs.Model`; needs a public cell characterization `holds_table_cells` or public `not_restore`) and concrete-state `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible`/`StepBMatchPossible` are proved in `H1StepMatch.antt` 9; model-level `AllowSoundSt` is threaded through both by `H1StepSound.antt` 2; the single-term attempt hit kernel `ResourceLimit` at 18 and 20 GiB). |
| (c) `Leading.Leads` cannot be instantiated and a copied `ResLeads` cannot be finished in budget | **Not fired; not exercised.** The toy avoids `Leads` (P1 finite unrolling, P2 structural recursion); generic loop/least-fold integration is deferred to M2. |
| (d) `α : ℕ → Measure` or P2 arithmetic on `ℕ` with multiplication does not close | **Not fired.** `α` is not used; P2 arithmetic (`rec_need_eq`, `32 ≤ n`, `rec_need k ≤ n - 32`, entry side condition) closes with `omega`; structural recursion on `x` is used instead; `Term.antt` closes the fuel arithmetic for P0/P1/P3. `[check]` for the real `Measure` encoding and P2 root fuel. |
| (e) N1 or N2 is accepted | **Not fired.** `N1_rejected` is proved; `jump_valid_rejected_all` rejects branch-into-probe at `Valid` level; `P0_threshold`/`P1_threshold`/`P3_threshold` and the universal `P2_threshold` prove threshold necessity; stored negatives `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96` are checked; `no_gaps_desc` rejects the descending probe sequence. |
| (f) P0 alone consumes more than a month on universe/level plumbing | **Not fired.** P0–P3 positives, the helper lemmas, threshold necessity (including universal P2 at 8256), stored negatives, root credit and `used_eq` are proved; rounds 2–3 add the `InToy`/`ResMatch`/`step_match`/`run_match`/no-fault layer, `Term` fuel/first-move layer, `Witness` and Theorem 1 statement, `Allow` pile plus split/rejoin, and the L2 additions; the 2026-12-24 additions add `L3` (50), `L2Sim` (54), `Replay` (85), `HasRes` (90, `has_res` for `K_toy`), the late batch `Theorem1` (16), `Theorem1Closed` (12), `Theorem1L3` (7), plus `ToyProgram` (35, `intoy_uninhabited`), `L2SimInhabit` (47, degenerate `l2simCall`), `InToyFix` (60, inhabited `InToyR` + `leafResProof`) and `KeepBE` (89, per-run `Keep_BE`, fairness bridge, `CallFits`, `keep_BE_false`); the 1341 batch adds `ConcreteT1` (87, concrete leaf run/`leafKeepConcrete`/L3 fields/`T1HypR_toy`/`theorem1_leaf_toy`), `PortR` (171, `InToyR` port of `step_match`/`run_match`/`HasRes`/`has_res` with `leaf_keep_R`/`leaf_keep_tables_R`) with `InToyFix` 60 → 62 (`code_adm`/`ToyCodeA`/`CodeAdm`), and `Vacuity` (92, emptiness/inhabitation audit); the 1465 batch adds `PortR2` (124, `InToyR` replay/`Keep_BR`/fairness/Theorem 1R, `theorem1_leaf_toy_R_core`, sharp `B = 64` leaf threshold) with visibility-only `pub` marks in `PortR`/`ConcreteT1`/`Theorem1L3`/`Witness` and `pub mod PortR2`; the 1545 batch adds `LeafClose` (80, `lcLeafNoResidual`, refutation of the universal `is_built`/`handshake_code` fields, concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`, `lcLeafReplay`, fully closed `theorem1_leaf_toy_R_closed`/`_closed_keep`) with `pub mod LeafClose`; the 1562 batch adds `ResourcesInst` (17, concrete `modelR`/`modelT` from `build_model (a_table ℕ zero)`, `allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, `res_ret_model`, `P0_model`, `leaf_keep_R_model`, `has_res_model`) with `pub mod ResourcesInst`; the 1611 batch adds `L3Closure` (49, leaf refutations of `HypToyL3R`/`HypL3R` and `L3ModelL3R`, inhabitation of `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ` at the leaf, returned-run-restricted witnesses, `l3cLeafConcl`) with `pub mod L3Closure` and visibility-only `pub` marks in `ConcreteT1`/`LeafClose`/`PortR2`; the 1694 batch adds `P03Concrete` (83, concrete P0 MIR `Program` `p0Program` with exact denotation, `pc_Cfinal_bool`/`pc_Cfinal_ret0`, formal blockers `p0_no_codeP0`/`p0_not_intoy_nil`, new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold realizations unachieved) with `pub mod P03Concrete` and visibility-only `pub wrap` in `InToyFix`; the 1701 batch adds `ResourcesInst` +7 (17 → 24: `P1_model`/`P2_model`/`P3_model`/`rowP0_model`–`rowP3_model` over `modelR`/`modelT`); the 1734 batch adds `H1Link` (33, new module: `drop_cells`/`allow_drop`/`fresh_supply_zero`/`split_supply`/`split_fresh`, `Saved`/`CtxPossible` with `CtxPossible_allow`/`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`model_ctx_nil`, `AllowHolds` on `modelR.Carrier`, `AllowPossible`/`allow_possible`, `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`, `AllowCredit`/`AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`, `AllowPossible_drop`/`AllowPossible_drop_model`; cell-level iff/countermodel and concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; single-term attempt hit `ResourceLimit`) with `pub mod H1Link` in `Lib`; the 1735 batch adds `ResourcesInst` +1 (24 → 25: `P2_universal_model`, with `Toy.P2_universal` `pub`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)); the 2026-12-26 second batch adds `H1StepMatch.antt` 9 (`394d91a` + `fa9c8f9`: `StepBMatchPossible`) and new `H1StepSound.antt` 2 (`fa9c8f9`: `stepMatch_AllowSoundSt`/`stepBMatch_AllowSoundSt`) with `pub mod H1StepSound` in `Lib`; the 2026-12-26 third batch adds `ResKModel.antt` 14, `ResKReplay.antt` 5, `ResKLeaf.antt` 1, `L2SimBridge.antt` 5, `L2SimValidR.antt` 1 and `L2SimValidRLeaf.antt` 1 with six `pub mod` lines in `Lib` (37 exports); 1833 declarations in 38 modules; the 2026-12-26 fifth batch adds `TableWitness.antt` 18 (`pub mod TableWitness` in `Lib`, 38 exports) and cert-checker 168 tests (cross-base spilled restore slots, `LeaStackAddr`-derived stack accesses); the sixth batch adds cert-checker 195 tests (64-bit `mov GPR,rbp` copy origins, provenance-preserving pointer arithmetic), refreshes eval (`E7-SUITE` 195), and adds the E11-tabletop documentary report (manual only, `E11-TABLETOP` stays blocked); the seventh batch adds cert-checker 218 tests (rbp-Top gap fallback for rbp-based accesses/restores/spilled slots, neutral integer codegen forms), eval refresh (`E7-SUITE` 218), and artifact 1851/39 checker 218 (190 checksums); the eighth batch adds cert-checker 248 tests (explicit Leave C9 semantics, RIP-relative/absolute non-branch memory metadata, push/pop r/m64 memory forms), eval refresh (`E7-SUITE` 248), and artifact 1851/39 checker 248 (193 checksums); the 2026-12-27 ninth batch adds cert-checker 268 tests (tooling: strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` driver, canonical `rq1-stack-cert-manifest/1` sidecar, `emit_cli`, 20 tests in `tests/test_tooling.py`, deterministic byte-built ELF64 static PIE fixture `tests/fixtures_elf/`), eval refresh (`E7-SUITE` 268, `tests_sha256=1ea045d8b83c`, results `d60c1fe3`, manifest `529ee270`), and artifact 1851/39 checker 268 (204 checksums); 1851 declarations in 39 modules. |

No immediate red trigger fired. The gate itself is nevertheless **not complete**: item 1 and
item 4 are green in the admitted library; item 2 is largely green: `Allow.antt` (6) has the
ghost-cell pile and split/rejoin, `d_call.spend` is consumed by `step_match_enter`/`ResCtx`,
and `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs the concrete
`modelR`/`modelT` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and
instantiates `Allow`/`allow_spend`/`allow_split`/`allow_rejoin` (plus ground 96/32 moves),
`res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`,
`leaf_keep_R_model` and `has_res_model`, closing the "no concrete semantic
`Resources`/`Table` model instance" residual; `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`) supplies the
concrete carrier semantics (`AllowHolds` on `modelR.Carrier`, `AllowPossible`/`allow_possible`),
carrier moves, the credit link (`AllowCredit`/`AllowSound`/`AllowSoundSt`/`model_live_sound`)
and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level credit
link from `Allow modelT n` to `StackThread.used`/`B` (cell-level iff/countermodel for the old
restore remains open — `RattleSep.Proofs.Model` exports only `build_model`; exact needed
trusted lemma in `research/h1-link-2026-12-25.md` — as does concrete-state `AllowSound`
(specific carrier state `g`) threading; `StepMatchPossible`/`StepBMatchPossible` are proved in
`H1StepMatch.antt` 9 and model-level `AllowSoundSt` is threaded through both by
`H1StepSound.antt` 2; the single-term attempt hit kernel `ResourceLimit` unfolding `each_below`
at 18 and 20 GiB; call/return semantics are `CtxPossible_call`/`CtxPossible_return`), and universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); `ResK.antt` (43) adds the `KZeroOK` arbitrary-K layer and the leaf refutation `hasresR_leaf_K_bad_false`; item 3 is proved for `K_toy` (`has_res`) over
`InToyR` (`PortR.antt`, concrete `leaf_keep_R`/`leaf_keep_tables_R`) and, vacuously, under the
legacy `InToy` premise, which `ToyProgram.intoy_uninhabited` proves has no inhabitant;
legacy `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy` while `PortR2` supplies
`InToyR` versions (`theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy leafProgram`
remaining) and `LeafClose` closes that hypothesis (`lcLeafNoResidual`), refutes the universal
`is_built`/`handshake_code` fields, supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/
`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed
`theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining hypotheses beyond
`R`, `T`, `it`); `L3Closure.antt` (52 at `f529373`; 49 at commit `aaabd75`; adds `l3cMeetsClaim_gen` + projections) refutes `HypToyL3R`/`HypL3R` at the
leaf (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`) and `L3ModelL3R` at the
leaf (`l3cNotL3ModelL3R` via `l3cErunAbort`), inhabits `LeafHypPointed`/`T1CoreR`
(`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`; the
universal is refuted, `l3cNotUniversalSequential`) and `MeetsClaim_φ leafProgram zero K_toy 64
leafExec` (`l3cMeetsClaim`), and supplies returned-run-restricted witnesses
(`l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`); unrestricted legacy
`L3ModelL3` at the leaf is not refuted, and arbitrary-program `L3ModelL3R` remains open;
`L2Sim` has the non-degenerate halting instance `l2simHalting` in `L2SimHalting.antt` (17, with `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits` and `haltingClosure`; generic all-step bridge and flat/tree correspondence remain open);
per-run `Keep_BE` clauses and the `IsFair` fairness bridge and credit-based
`CallFits` are proved under `NotStackExhaustStep`, but unrestricted `Keep_BE` is false
(`keep_BE_false`; `Vacuity.keepBE_leaf_false` for `leafProgram` without `InToy`) and
`NotStackExhaustStep`/executable-MIR correspondence remain open; item 5's Theorem 1 is a
checked statement with `HasRes` (arbitrary `K`) and model lemmas as hypotheses, with `L3.antt`
defining the executable-side records, `ConcreteT1.antt`/`PortR2.antt`/`LeafClose.antt`/
`L3Closure.antt` giving
concrete leaf instances and leaf theorems (`theorem1_leaf_toy`, `theorem1_leaf_toy_R_core`,
`theorem1_leaf_toy_R_closed`/`l3cLeafConcl`, `l3cMeetsClaim`, `l3cSequential`,
`l3cLeafHypPointed`), and `Vacuity.antt` proving `T1Hyp`/`T1Hyp_toy` empty; item 6 is a
design-stage partial manifest plus manifest-generator, cert-checker, dry-run eval-harness and
`artifact/` package-skeleton prototypes (the artifact snapshot has moved beyond 1545/24 to 1915/41 at HEAD `e54370b` (library commit `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3) with `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17 (stage `M1-toy-partial-1915`, zero warnings, peak 18431.2 MB at the 18.0 GB cap, 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`, 2026-12-30 twenty-fifth pass; earlier nineteenth pass 1906/41, 263 entries; sixteenth pass 1887/41 424 cert tests 227 entries; fourteenth pass 384 cert tests 222 entries; thirteenth pass 348 cert tests 218 entries; earlier 1885/40 twelfth pass, 335 cert tests, 213 entries; 1876/40 tenth pass, 313 cert tests, 209 entries; 1851/39 ninth pass, 268 cert tests, 204 entries; 1833/38 third/fourth passes, 175/178 entries, 1806/32 second pass, 160 entries, and 1803/31 first pass, 157 entries).

---

## Stored N2 rejection evidence

The ad hoc `Neg.antt` probe (`bad : 32 ≤ zero; bad = omega`, rejected with `TacticRefused`)
was superseded by checked theorems in `Toy.antt` (present at 1906 declarations in the current library):

| Fixture | Statement | Role |
|---|---|---|
| `no_P0_at_64` | `B ≡ 64 → ResProof ... codeP0 ToyArgs B → ⊥` | N2a |
| `no_P2_at_96` | `B ≡ 96 → ResProof ... codeP2 ToyArgs B → ⊥` | N2b / the round-0 counterexample |
| `no_P0_at_95` | `B ≡ 95 → ResProof ... codeP0 ToyArgs B → ⊥` | P0 below threshold |
| `no_P1_at_111` | `B ≡ 111 → ResProof ... codeP1 ToyArgs B → ⊥` | P1 below threshold |
| `no_P3_at_103` | `B ≡ 103 → ResProof ... codeP3 ToyArgs B → ⊥` | P3 below threshold |
| `no_P2_x1_at_96` | `B ≡ 96 → ResProof ... (P2Args 1) B → ⊥` | per-`x` P2 below threshold |

`no_gaps_desc : ¬ GapsOK 8191 zero [4096, 4095]` is the probe negative. These replace the
former ad hoc evidence; item 2's negative clause is stored and checked.

---

## Round-3 merges (previously drafts; now in the main library)

Round 3 (commit `5d4a10b`) merged every previously-draft layer; no checked draft remains
unmerged. The source files under `research/drafts/` are the historical isolated-check
snapshots (not the checked library) and are kept for provenance only. Counts:

| Layer | Former draft check | Merged module(s) | Declarations in main library |
|---|---|---|---|
| `Term.antt` | 70; isolated 349 (279 + 70; 7 modules) | `Term.antt` (70) + visibility-only `pub` additions in `Toy.antt` | 70 |
| `Witness.antt` + `Theorem1.antt` | 57 + 13; isolated 349 (279 + 57 + 13; 8 modules) | `Witness.antt` (57), `Theorem1.antt` (13) + remaining `pub` additions in `Toy.antt` | 70 |
| `Allow.antt` (pile) + split/rejoin | 221 on round-1 tree (isolated) | `Allow.antt` 2 → 6 (`Allow`, `drop_cells`, `allow_spend`, `Top`, `allow_split`, `allow_rejoin`); `ResJudge.antt` `d_call.spend` split form; `Toy.antt` `ResCtx` split/rejoin and `step_match_enter` consumption | +4 in Allow; 0 in ResJudge (4 unchanged); `Toy` changes within 124 |
| L2 additions | 313 isolated (Check +30, Toy +4) | `Check.antt` 81 → 111 (+30); `Toy.antt` +4 bridge declarations (`keep_B_no_stack_fault`, `keep_B_no_stack_abort`, `keep_no_faults_with_valid`, `keep_faults_of_res_and_valid`) | 34 |

Reports: [`research/termination-endings-draft-2026-12-23.md`](research/termination-endings-draft-2026-12-23.md),
[`research/theorem1-witness-draft-2026-12-23.md`](research/theorem1-witness-draft-2026-12-23.md),
[`research/allow-h1-design-2026-12-23.md`](research/allow-h1-design-2026-12-23.md),
[`research/l2-probe-valid-sound-2026-12-23.md`](research/l2-probe-valid-sound-2026-12-23.md),
[`research/merge-round3-2026-12-24.md`](research/merge-round3-2026-12-24.md).

### Post-round-3 additions (2026-12-24, commits `7dc9e27`, `98f051d`, `0409a1e`, `97877a3`)

| Module | Commit | Declarations | Total | Content |
|---|---|---:|---:|---|
| `L3.antt` | `7dc9e27` | 50 | 507 | executable-side records, handshake arithmetic, spawn-free scanners, residual ledger, `MeetsClaim_φ`; manifest generator prototype |
| `L2Sim.antt` | `98f051d` | 54 | 561 | absolute-page `PageGapsOK`/`pages_covered_abs`, `PhiAgree`/`L2Sim`/`ValidNoCallFault`, `valid_sound_to_no_stack_fault` (conditional on `L2Sim`), path-level `probe_sequence_run` |
| `Replay.antt` | `0409a1e` | 79 | 640 | `StackStepE`/`StepBE`/`RunBE` extended repertoire, `project_stepE`, `replay_step`/`replay_run` (MIR→decorated, conditional on `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FairMIR`), rejection tests and small example |
| `HasRes.antt` | `97877a3` | 89 | 729 | O2 `ToyRes`/`toy_res_of_toycode`, O5 `theight`/`run_terminates_toy2` (no `RootFuel`), O6 `ending_toy`, O7 `has_res`/`has_res_toy`/`has_res_HasRes` for `K_toy` |
| `Theorem1.antt` | `ba8b7c2` | 16 (was 13) | 732 | `T1Hyp_toy`, `T1Hyp_close` (`has_res` from `has_res_HasRes` for `K_toy`), `theorem1_restricted_closed`; visibility-only `pub` additions; `theorem1_restricted` unchanged |
| `Theorem1Closed.antt` | `ba8b7c2` | 14 | 746 | `replay_keep_BE`, `OldStepE`/`OldStepBE`/`old_to_stepB`/`old_is_move`/`old_runB`/`old_runs_B`/`old_keep_BE`, `has_res_old_keep_BE`, `replay_has_res_old` (old-only premise) |
| `Theorem1L3.antt` | `ba8b7c2` | 7 | 753 | `l2model_l3`, `theorem1_l3`, `theorem1_l3_toy` (conditional on `L3ModelL3`/`HypToyL3`/run premises) |
| `ToyProgram.antt` | `9e0d50b` | 35 | 788 | concrete `leafDecls`/`leafFunction`/`leafCode`/`leafProgram`; `intoy_uninhabited : (p) (code) → InToy p code → ⊥` (legacy `InToy` uninhabitable) |
| `L2SimInhabit.antt` | `9e0d50b` | 47 | 835 | concrete `flatCert`/`callCode`/`callRun`/`validCall`/`phiAgreeCall`/`validNoCallFaultCall`, `stutterRun`, `callR`, `l2simCall` (all 8 `L2Sim` fields), `l2simCallNoStackFault`, `l2simCallBundle`, `flatCallFitsMir`/`concreteFlatCallFits`; degenerate (`callR` constant, pure stutter) |
| `InToyFix.antt` | `503de89` | 60 | 895 | repaired wrapper-aware `InToyR`; `ToyCodeW`/`toycode_to_W`; `leafInToy` (`builds_tables=false`) and `leafInToyTables` (`builds_tables=true`); `wrap_res`; `leafResProof` on `NilArgs`; `leaf_wrapped_res(_tables)`; legacy `InToy` untouched |
| `KeepBE.antt` | `503de89` | 89 | 984 | `ToyStateInv`, `toy_step_inv`/`toy_inv_start`/`toy_run_inv`/`toy_run_old`, `old_to_nse`/`toy_nse_to_old`, `live_match_call_fits`/`match_call_fits`, `replay_run_res`/`replay_has_res`, `fair_to_fairMIR`/`fairMIR_to_fairBE`/`replay_has_res_fair`, `keep_BE_false` |
| `Replay.antt` | `503de89` | +6 (79 → 85) | 990 | `OldBy`/`OldMIRStep`/`OldStepE`/`OldStepBE`, `replay_by_old`/`replay_step_old`, visibility `pub` |
| `HasRes.antt` | `503de89` | +1 (89 → 90) | 991 | `toycode_root_call_eq`, visibility `pub` |
| `Theorem1Closed.antt` | `503de89` | −2 (14 → 12) | 989 | `OldStepE`/`OldStepBE` moved to `Replay.antt` |
| `ConcreteT1.antt` | `ff8908f` | 87 | 1076 | concrete leaf run `leafRun`/`leafStarts`/`leafFair`/`leafRuns`, `leafKeepConcrete`, `leafResProofNil`/`leafResProofToyArgs`/`leafResProof64`, concrete L3 fields (`leafExec`/`leafHandshakeCode`/`leafBuilt`/`leafInput`/`leafErun`/`leafRunOf`/`leafWitness`/`leafExplains`), `LeafT1Concrete`/`leafT1Concrete`, `T1HypR_toy`/`leafHypR_from`, `leafHypToyL3_uninhabited`, `theorem1_leaf_toy`; `L3`/`Theorem1L3` visibility-only `pub` |
| `InToyFix.antt` | `a116825` | +2 (60 → 62) | 1078 | `ToyCodeA` (`ta_ret`/`ta_frame`/`ta_tables`/`ta_choose0`/`ta_choose1`/`ta_call`), `CodeAdm`, `InToyR.code_adm`, `ta_ret` witnesses in `leafInToy`/`leafInToyTables`, `leafProgramT` made `pub` |
| `PortR.antt` | `a116825` | 171 | 1249 | wrapper-aware `ToyResR`/`ResMatchR`/`ResCtxR`/`LiveMatchR`/`MatchStateR`; `resmatchR_of_res_codeA`/`toy_res_of_codeA`; `step_match`/`stepB_match`/`run_match`/`root_lm`/`init_match`/`starts_match`; `no_calls_fault`/`no_stack_fault`/`no_stack_abort`/`keep_no_faults`/`has_res_no_faults`; `theightR`/`step_toy_enter`/`run_terminates_toy2`/`ending_toy`; `has_res`/`has_res_HasRes` for `InToyR`; concrete `leaf_keep_R`/`leaf_keep_tables_R` (`Keep_BR PortNilArgs`), `leafInvR`/`leafRequiresR` |
| `Vacuity.antt` | `d75d952` | 92 | 1341 | emptiness `t1hyp_empty`/`t1hyp_toy_empty`/`keepBE_leaf_false`/`keepB_leaf_zero_false`/`enter_leaf_never_abortTree`; vacuous `theorem1Statement_witness`/`hasRes_witness`/`hasResNoFaults_witness`; inhabited witnesses for `Starts_B`/`RunB`/`FairB`/`Runs_B`/`Ends`/`NoStackFault`/`NoStackAbort`/`RequiresToy`/`ToyArgs`/`ResProof`/`Res`/`ResRow`/`ResMatch`/`ResCtx`/`LiveMatch`/`MatchState`/L3 records/`Term` fuel records |
| `PortR2.antt` | `1f3068e` | 124 | 1465 | `InToyR` reply/Keep_BR/fairness/Theorem 1R, `theorem1_leaf_toy_R_core`, sharp `B = 64` leaf threshold; visibility-only `pub` in `PortR`/`ConcreteT1`/`Theorem1L3`/`Witness`, `pub mod PortR2` in `Lib`; report `research/portr2-2026-12-24.md` |
| `LeafClose.antt` | `8f8487a` | 80 | 1545 | `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` (finite `LcReach`), refutation of universal `is_built`/`handshake_code` (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`/`lcIsBuiltToHandshake`), concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`, `lcLeafReplay`, fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`; `pub mod LeafClose` in `Lib`; report `research/leaf-close-2026-12-24.md` |
| `ResourcesInst.antt` | `30e077f` | 17 | 1562 | concrete `modelW`/`model`/`modelR`/`modelResources`/`modelT` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`; `allowModel`/`allowModel_zero`; `allow_spend_model`/`allow_split_model`/`allow_rejoin_model` and ground 96/32 moves; `res_ret_model`, `P0_model`, `leaf_keep_R_model`, `has_res_model`; `pub mod ResourcesInst` in `Lib` (dependency modules 180 → 229); report `research/resources-instance-2026-12-25.md` |
| `L3Closure.antt` | `aaabd75` | 49 | 1611 | leaf `HypToyL3R`/`HypL3R` and `L3ModelL3R` refuted (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`/`l3cNotL3ModelL3R` via `l3cErunAbort`), `LeafHypPointed`/`T1CoreR` inhabited (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`), `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), returned-run-restricted `L3ModelL3R`/legacy witnesses (`l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`), `l3cLeafConcl`/`l3cTheorem1_leaf_from_L3m_only`/`l3cTheorem1_l3_toy_R_leaf`/`l3cLeafFromL3_empty`; `pub mod L3Closure` in `Lib`; visibility-only `pub` in `ConcreteT1`/`LeafClose`/`PortR2`; report `research/l3model-2026-12-25.md` |
| `P03Concrete.antt` | `4c6d887` | 83 | 1694 | concrete P0 MIR `Program` `p0Program` with exact denotation `pc_denotation`/`p0_enter_eq`; handled-continuation values `pc_Cfinal_bool`/`pc_Cfinal_ret0`; formal blockers `p0_no_codeP0`/`p0_not_intoy_nil`; new non-empty-argument `InToyR` inhabitant `puInToy` (`OneU8`), `puRequires`, `puResProof`, `pu_keep_R` (all `B`), `puHasRes`; `InToyFix` visibility-only `pub wrap` (62 unchanged); `pub mod P03Concrete` in `Lib`; report `research/p03-intoyr-2026-12-25.md` |
| `ResourcesInst.antt` | `1270a29` | +7 (17 → 24) | 1701 | `P1_model` (all `B ≥ 112`), `P2_model` (per-`x`, `x < 256`, `B ≥ 64 + (x + 1) * 32`), `P3_model` (all `B ≥ 104`), `rowP0_model`–`rowP3_model` over `modelR`/`modelT`; report `research/modelp-2026-12-25.md` |
| `H1Link.antt` | `76e1a9f` | 33 (new module) | 1734 | concrete carrier `AllowHolds n g` on `modelR.Carrier`, `AllowPossible n`/`allow_possible`, `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`, `AllowCredit`/`AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`, `AllowPossible_drop`/`AllowPossible_drop_model`, `Saved`/`CtxPossible` (`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`CtxPossible_allow`/`model_ctx_nil`), `LivePossible`/`LivePossible_sound`/`MatchPossible`, `drop_cells`/`allow_drop`/`fresh_supply_zero`/`split_supply`/`split_fresh`; `pub mod H1Link` in `Lib` (27 re-exported modules; `Lib` is module 28); report `research/h1-link-2026-12-25.md` |
| `ResourcesInst.antt` | `b3d0f13` | +1 (24 → 25) | 1735 | `P2_universal_model : (B : ℕ) → 8256 ≤ B → ResProof ⦃R = modelR⦄ modelT toy_w codeP2 K_toy ToyArgs B` (`= P2_universal ⦃R = modelR⦄ modelT`), with `Toy.P2_universal` made `pub`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); no new module, no `Lib.antt` change, no trusted file edited; report `research/docs-1735-2026-12-25.md` |
| **Final library** | `b3d0f13` (on `76e1a9f`) | — | **1735** | **28 modules**, 0 rejected, 0 holes, 229 dependency modules |

Reports: [`research/concrete-t1-2026-12-24.md`](research/concrete-t1-2026-12-24.md),
[`research/port-intoyr-2026-12-24.md`](research/port-intoyr-2026-12-24.md),
[`research/vacuity-audit-2026-12-24.md`](research/vacuity-audit-2026-12-24.md),
[`research/l3-2026-12-24.md`](research/l3-2026-12-24.md),
[`research/l2sim-2026-12-24.md`](research/l2sim-2026-12-24.md),
[`research/replay-2026-12-24.md`](research/replay-2026-12-24.md),
[`research/hasres-2026-12-24.md`](research/hasres-2026-12-24.md),
[`research/thm1-wire-2026-12-24.md`](research/thm1-wire-2026-12-24.md),
[`research/runtime-fixes-2026-12-24.md`](research/runtime-fixes-2026-12-24.md),
[`research/cert-checker-2026-12-24.md`](research/cert-checker-2026-12-24.md),
[`research/l2sim-inhabit-2026-12-24.md`](research/l2sim-inhabit-2026-12-24.md),
[`research/intoy-fix-2026-12-24.md`](research/intoy-fix-2026-12-24.md),
[`research/keepbe-2026-12-24.md`](research/keepbe-2026-12-24.md),
[`research/eval-harness-2026-12-24.md`](research/eval-harness-2026-12-24.md),
[`research/docs-729-2026-12-24.md`](research/docs-729-2026-12-24.md),
[`research/docs-753-2026-12-24.md`](research/docs-753-2026-12-24.md),
[`research/docs-989-2026-12-24.md`](research/docs-989-2026-12-24.md),
[`research/docs-1341-2026-12-24.md`](research/docs-1341-2026-12-24.md),
[`research/portr2-2026-12-24.md`](research/portr2-2026-12-24.md),
[`research/artifact-2026-12-24.md`](research/artifact-2026-12-24.md),
[`research/docs-1465-2026-12-24.md`](research/docs-1465-2026-12-24.md),
[`research/leaf-close-2026-12-24.md`](research/leaf-close-2026-12-24.md),
[`research/docs-1545-2026-12-25.md`](research/docs-1545-2026-12-25.md),
[`research/resources-instance-2026-12-25.md`](research/resources-instance-2026-12-25.md),
[`research/l3model-2026-12-25.md`](research/l3model-2026-12-25.md),
[`research/docs-cleanup-2026-12-25.md`](research/docs-cleanup-2026-12-25.md),
[`research/docs-1611-2026-12-25.md`](research/docs-1611-2026-12-25.md),
[`research/p03-intoyr-2026-12-25.md`](research/p03-intoyr-2026-12-25.md),
[`research/artifact-refresh-1611-2026-12-25.md`](research/artifact-refresh-1611-2026-12-25.md),
[`research/docs-1694-2026-12-25.md`](research/docs-1694-2026-12-25.md),
[`research/modelp-2026-12-25.md`](research/modelp-2026-12-25.md),
[`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md),
[`research/docs-1734-2026-12-25.md`](research/docs-1734-2026-12-25.md),
[`research/docs-1735-2026-12-25.md`](research/docs-1735-2026-12-25.md).

Related non-library artifacts: [`artifact/`](artifact/) (commit `9cc291f`: `verify.py`,
`reproduce.ps1`, `manifest.json`, `checksums.sha256`, `verify-output.txt`, README; refreshed
to the 1694/27 state (`M1-toy-partial-1694`, 1694 declarations / 27 modules including
`P03Concrete` 83; commit `9d71b1f`, 139 checksum entries, `RESULT: PASS`; history: 1545/24 in
commit `a43e8fd`, 129 checksum entries; refreshed to 1701/27 in commit `5e22a45` (`M1-toy-partial-1701`, 141 checksum entries, `RESULT: PASS`), refreshed to 1734/28 in commit `e212334` (`M1-toy-partial-1734`, 144 checksum entries, `RESULT: PASS`), refreshed to 1803/31 in the 2026-12-26 first pass (`M1-toy-partial-1803`, 157 checksum entries, `RESULT: PASS`), refreshed to 1806/32 in the 2026-12-26 second pass (`M1-toy-partial-1806`, 160 checksum entries, `RESULT: PASS`), refreshed to 1833/38 in the 2026-12-26 third pass (`M1-toy-partial-1833`, 175 checksum entries, `RESULT: PASS`), to 178 checksum entries with cert-checker 145 in the fourth pass (`061c136`), and to 1851/39 in the fifth pass (`M1-toy-partial-1851`, 1851 declarations / 39 modules including `TableWitness` 18; 168 cert tests, 183 checksum entries, `RESULT: PASS`), to 187 checksum entries with cert-checker 195 in the sixth pass (`M1-toy-partial-1851`, 195 cert tests, `RESULT: PASS`), to 190 checksum entries with cert-checker 218 in the seventh pass (`M1-toy-partial-1851`, 218 cert tests, `RESULT: PASS`), to 193 checksum entries with cert-checker 248 in the eighth pass (`M1-toy-partial-1851`, 248 cert tests, `RESULT: PASS`), to 204 checksum entries with cert-checker 268 in the ninth pass (`M1-toy-partial-1851`, 268 cert tests, `RESULT: PASS`), to 209 checksum entries with cert-checker 313 in the tenth pass (`M1-toy-partial-1876`, 1876 declarations / 40 modules including `LeafK` 25, `TableWitness` 18; 313 cert tests, `RESULT: PASS`), and to 213 checksum entries with cert-checker 335 in the eleventh/twelfth pass (`M1-toy-partial-1885`, 1885 declarations / 40 modules including `LeafK` 25, `TableWitness` 18; 335 cert tests, `RESULT: PASS`; 212 before `docs-1885`) and to 222 checksum entries with cert-checker 384 in the fourteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18; zero warnings, peak 18431.8 MB; 384 cert tests, `RESULT: PASS`; 221 before `docs-384`) and to 224 checksum entries with cert-checker 392 in the fifteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18; zero warnings, peak 18431.8 MB; 392 cert tests, `RESULT: PASS`; 223 before `docs-392`) and to 227 checksum entries with cert-checker 424 in the sixteenth pass (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18; zero warnings, peak 18431.8 MB; 424 cert tests, `RESULT: PASS`; 226 before `docs-424`) for the 1887/41 library);
never invokes `antt`; report
[`research/artifact-2026-12-24.md`](research/artifact-2026-12-24.md)), `prototype/budget/` (Python stdlib prototype, 27/27 `unittest`
tests pass; not an AnTT/P0 implementation), `prototype/manifest/` (Python stdlib manifest
generator prototype, sample log/manifest; not the P3.5 build output), `prototype/eval/`
(dry-run E1'–E12' harness: 125 rows, 69 pass, 0 fail, 56 blocked; manifest generator;
deterministic; parses captured 753/15 check log, no `antt` run; harness shape only, **not
paper results**), `prototype/cert-checker/`
(Python 3 stdlib `rq1-stack-cert/1` checker prototype: canonical JSON, ELF64 reader, x86-64
decoder subset, `V(E,C)` with corrected budget arithmetic, interval post-fixpoint, probe
policies, 52 codes, reference analyzer for small fixtures; **838/838 tests pass, no skips** (round 10 + red-team round 10 + round 10b + round 10c + round 10d: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9; +15 `tests/test_redteam_round10b.py` 4 soundness bug classes fixed; +18 `tests/test_redteam_round10c.py` 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation; round 10d (+32 `tests/test_redteam_round10d.py`, 8 finding groups fixed, 3 stale expectations updated)
(2026-12-29 round 7: constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32, real-ELF
RELRO/dynamic/symbol shapes +38, hardening folded const-index restore + component-wise rbp
widening + manifest/CODES audit +30, E7 prep Linux script + `backend_forms_pie` fixture +9;
2026-12-27 round 6: sound intra-block constant propagation, 32 new tests in
`tests/test_index_constprop.py` — decode additive `const_op`/`const_src`/`const_width`/
`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec,
shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs`
kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend,
overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only; 3 stale
no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated
killers (43 cases unchanged); no fixture changes (12 certified mir 0..11 + probes mir 12..18,
elf sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/
multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware
shift-count masking unknown, no-base SIB never folded stack-relative, folded spilled-slot
restores `unsupported_dynamic`; 2026-12-27 round 5: 8 new tests — 7 in `tests/test_index_constfold.py`
`TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`: 32-bit `B8`/`C7`
zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit zero-extension
store rejects, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes kill and reject
`indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack
with escape tracking preserved while provenance index still rejects `indexed_stack_access`,
checker.py docstring-only; fixture 12 certified functions mir 0..11 (`const_index_fold` phi 80)
+ probes mir 12..18 (`killed_const_index_probe` @0x1740), TEXT_SPAN 0x800, elf sha256
`48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids 0..11; limits:
constants only from full-width immediate movs in straight-line blocks, any write kills, no
copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative, folded spilled-slot
restores `unsupported_dynamic`; 2026-12-27 round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py` —
`Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in
`_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/calls/
jumps/rets/leave, `_s64`-reduced folding of `c*scale` into exact stack displacement via
`_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with
pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`; limits:
full-width immediate movs only per straight-line segment, no copy/arith/xor-zero propagation,
no-base SIB not folded, folded spilled-slot restores `unsupported_dynamic`, far offsets
>= 2^63 like directly encoded far offsets);
2026-12-27 round 3 hardening: 13 tests in `tests/test_hardening_round3.py` — fixed-seed
deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit
mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted
certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected,
8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and
red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0
dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte
raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found; 2026-12-27
round 2: P2 window transient call dip, `0F AE E8/F0/F8` fences + `0F AE /7` clflush,
12-function ELF fixture + probes mir 12..18, 22 tests in `tests/test_forms_round2.py`);
2026-12-27 widening/forms round adds bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`,
indexed operand metadata with `indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle
end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py`; 2026-12-27 tooling round adds strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring,
`emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar,
`emit_cli emit|verify|verify-manifest`, 20 tests in `tests/test_tooling.py`, deterministic
byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/` (16384 B, sha256
`76b8090c...`, 12 remaining real-Rattle-ELF rejection points); hardened 2026-12-26 with
Rattle frame shape (`LeaStackAddr`, non-VEX `movaps`/`movapd`,
above-entry callee-saved frame saves protecting return slot `[0,8)`, matched `mov rsp,reg`
restores, analyzer rbp intervals), analyzer intra-function jump-table CFG edges for resolved
`jmp [rip+slot]` read-only slots, explicit probe witnesses for matched restore drops
>= 4096, 64-bit `mov GPR,rsp` copy origins, spilled stack-pointer restore provenance with
exact static rsp drift, targeted rbp fallbacks, cross-base spilled restore slots via the
tracked in-block rbp-rsp gap and exact static rsp drift, and `LeaStackAddr`-derived stack
access resolution, 64-bit `mov GPR,rbp` copy origins, and provenance-preserving pointer
arithmetic (exact 64-bit add/sub reg,imm incl. accumulator 05/2D, lea reg,[reg+k], inc/dec,
pure 64-bit mov reg,reg copies) feeding accesses, matched restores and spilled-slot origins;
rbp-Top gap fallback for rbp-based accesses/restores/spilled slots with P2 window delta
`-(gap + disp)` (unmatched rbp Top still `fp_unknown`), decoder neutral integer codegen
forms (xchg accumulator 90–97, cbw/cwde/cdqe, cwd/cdq/cqo, lahf, wait, endbr64, multi-byte nop),
explicit `Leave` for C9 (transfer `rsp := rbp; pop rbp`, depth `rbp_depth - 8`, rbp Top,
saved-rbp read bound `rbp_hi + 8`, rbp-Top gap fallback, non-singleton interval bounds, P2
window drop accounting, P3 explicit probe requirement/synthesis via `_leave_drop_amount`),
RIP-relative/absolute non-branch memory metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`,
Neutral with width/read/write/dest/store; branch RIP handling unchanged), and push r/m64
memory / pop r/m64 register-memory forms with stack bounds, red-zone, `fp_unknown` gap
fallback and spilled-restore matcher abort on memory pop;
gaps: `enter` (C8) and `ret imm16` rejected, privileged/runtime forms rejected,
indexed stack-derived accesses rejected `indexed_stack_access`, post-escape non-stack reads
rejected `stack_ptr_escape` (straight-line-segment scoped; non-indexed `push qword [reg]`
through provenance still Neutral; storing rsp/rbp itself is not escape), non-exact/unknown
pointer arithmetic, drift through unknown writes, A14 tested at 65,537 targets, no real
Rattle ELF; not the proved checker), `witnesses/` (four candidate
witness sources + README, surface-syntax verified only, never compiled/proved/run; no
`rattle` binary), `research/runtime-handshake-impl-2026-12-23.md`,
`research/l3-2026-12-24.md` and `research/runtime-fixes-2026-12-24.md` (source-level edits in
`D:\rq1-work\runtime-handshake` and the fixed copy `D:\rq1-work\work-runtime`: `MainReserveAtLeast`/
`counts_main_reserve`, `is_for`/`with_main_runtime_reserve` checks, bootstrap `0 (reserve + 16)`,
tied constants, startup `X_rt` lemma stub, mechanical arity propagation across 22 files; still
unbuilt and unproved, needs re-proof/regeneration before merging; main entry `rsp = S0 − 8`,
`E_rt` no reserve double-count, `E_rt^A = 16 + X_rt`), and `research/references-2026-12-23.bib`
(81 entries).

---

## What remains before M1 can be re-reviewed

(Items 1 and 4 are green; round 1's `ResProof`/`GapsOK`/root-credit/`used_eq` layer, round 2's
`InToy`/`ResMatch`/`step_match`/`run_match`/no-faults layer, round 3's Term/Witness/
Theorem1/Allow-pile/L2 merges, the 2026-12-24 `L3`/`L2Sim`/`Replay`/`HasRes` and late-batch
`Theorem1`/`Theorem1Closed`/`Theorem1L3` wiring, the 989 batch `ToyProgram`/`L2SimInhabit`/
`InToyFix`/`KeepBE`, the 1341 batch `ConcreteT1`/`PortR`/`Vacuity`, the 1465 batch `PortR2`,
the 1545 batch `LeafClose`, the 1562 batch `ResourcesInst`, the 1611 batch `L3Closure`,
the 1694 batch `P03Concrete`, the 1701 batch `ResourcesInst` +7 (`P1_model`–`P3_model`,
`rowP0_model`–`rowP3_model`) and the 1734 batch `H1Link` (`AllowHolds`/`AllowPossible`/
`allow_possible`, carrier moves, `AllowCredit`/`AllowSound`/`AllowSoundSt`/`model_live_sound`,
`Saved`/`CtxPossible` call/return invariant) are in the main
library. `has_res` is proved for `K_toy` over `InToyR` (`PortR.antt`, concrete `leaf_keep_R`/
`leaf_keep_tables_R`) and, vacuously, under legacy `InToy`; `PortR2` ports the old-only
replay/`Keep_BE`/fairness/Theorem 1 wiring to `InToyR` and leaves only
`NoResidualAbort K_toy leafProgram` in `theorem1_leaf_toy_R_core`; `LeafClose` closes that
hypothesis (`lcLeafNoResidual`), refutes the universal `is_built`/`handshake_code` fields,
supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`
and `lcLeafReplay`, and proves the fully closed `theorem1_leaf_toy_R_closed`/
`theorem1_leaf_toy_R_closed_keep`; `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`)
constructs concrete `modelR`/`modelT` and instantiates `allowModel`/`allow_spend_model`/
`allow_split_model`/`allow_rejoin_model`, `res_ret_model`, `P0_model`–`P3_model` (P2
per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`;
`L3Closure.antt` (52 at `f529373`; 49 at `aaabd75`; adds `l3cMeetsClaim_gen` + projections) refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf,
inhabits `LeafHypPointed`/`T1CoreR`, `SequentialSubset leafProgram` and `MeetsClaim_φ` at the
leaf, and supplies returned-run-restricted witnesses; `P03Concrete.antt` (83, `4c6d887`)
proves P0 blocked (`p0_no_codeP0`/`p0_not_intoy_nil`), documents P1–P3 blockers, and supplies
a new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/
`pu_keep_R` for all `B`/`puHasRes` (P0–P3 threshold realizations unachieved); `HasRes`/
`Keep_BR` for arbitrary `K` is
not proved; the H1 possibility-level semantic link from `Allow modelT n` to `StackThread.used`/
`B` is proved in `H1Link.antt` (33, `76e1a9f`: `AllowHolds` on `modelR.Carrier`, `AllowPossible`/
`allow_possible`, `AllowHolds_*` moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_zero`/
`AllowSoundSt_calls`/`model_live_sound`, `Saved`/`CtxPossible` split/rejoin invariant), while
the cell-level iff/countermodel for the old restore remains open because `RattleSep.Proofs.Model`
exports only `build_model` — the exact needed trusted lemma is in
[`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md) — and the reverted
all-constructor `step_match_enter` wrapper theorem (`StepMatchPossible` hit kernel
`ResourceLimit` unfolding `each_below` at 18 and 20 GiB; call/return semantics are checked as
`CtxPossible_call`/`CtxPossible_return`) remains open.)

1. **Item 3 remaining (first in dependency order).** Legacy `InToy` is uninhabited
   (`ToyProgram.intoy_uninhabited`), so the legacy-`InToy` theorems are vacuous as stated;
   `InToyR` is inhabited (`InToyFix.leafInToy`/`leafInToyTables`/`leafResProof`, `code_adm`);
   `PortR.antt` (171) ports the match/HasRes layer to it (`has_res` for `K_toy`, concrete
   `leaf_keep_R`/`leaf_keep_tables_R`); `PortR2.antt` (124) ports the old-only
   replay/`Keep_BE`/fairness/Theorem 1 wiring (`replay_has_res_R`/`replay_has_res_fair_R`,
   `theorem1_restricted_R`/`theorem1_l3_toy_R`, `leaf_keep_toyw_R` for `64 ≤ B`,
   `theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy leafProgram` remaining,
   `witness_fails_keep_BR_leaf` for `B < 64`); `LeafClose.antt` (80) closes that hypothesis
   (`lcLeafNoResidual`), refutes the universal `is_built`/`handshake_code` fields
   (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`/
   `lcIsBuiltToHandshake`), supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/
   `lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed
   `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining hypotheses
   beyond `R`, `T`, `it`); `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed
   because their universal fields are false over arbitrary `Exec`. Legacy
   `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`; old `codeP0`–`codeP3` have no
   concrete `InToyR` inhabitants (`P03Concrete.antt` 83, commit `4c6d887`, proves P0 blocked
   by `p0_no_codeP0`/`p0_not_intoy_nil`, documents P1–P3 blockers, and supplies a new
   non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/
   `pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold realizations unachieved).
   `L3Closure.antt` (52 at `f529373`; 49 at commit `aaabd75`; adds `l3cMeetsClaim_gen` + projections) settles the leaf L3 premises:
   `HypToyL3R`/`HypL3R` and `L3ModelL3R` refuted (`l3cNotHypToyL3R`/`l3cNotHypL3R`/
   `l3cNotL3ModelL3R`), `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`),
   `SequentialSubset leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`)
   and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`) inhabited,
   returned-run-restricted `L3ModelL3R`/legacy witnesses supplied, `l3cLeafConcl` re-exporting
   `theorem1_leaf_toy_R_closed`; unrestricted legacy `L3ModelL3` at the leaf is not refuted and
   arbitrary-program `L3ModelL3R` stays open. `ResourcesInst.antt` (25, commit `1270a29`
   on top of `30e077f`) constructs concrete `modelR`/`modelT` from `build_model (a_table ℕ
   zero)` and instantiates `allowModel`/`allow_spend_model`/`allow_split_model`/
   `allow_rejoin_model`, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`),
   `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`, closing the "no concrete
   semantic `Resources`/`Table` model instance" residual; `H1Link.antt` (34 at `f529373`; 33 at commit `76e1a9f`; adds `AllowSoundSt_used`)
   adds concrete carrier semantics `AllowHolds n g` on `modelR.Carrier`, `AllowPossible n :=
   Possible (Allow modelT n)`, `allow_possible : (n : ℕ) → AllowPossible n`, carrier moves
   `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`,
   credit `AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/`AllowSoundSt_zero`/
   `AllowSoundSt_calls`/`model_live_sound`, missing-cell weakening `AllowPossible_drop`/
   `AllowPossible_drop_model`, and the `Saved`/`CtxPossible` split/rejoin invariant
   (`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`CtxPossible_allow`/
   `model_ctx_nil`), so the possibility-level stack-credit link from `Allow modelT n` to
   `StackThread.used`/`B` is proved; the cell-level iff/countermodel for the old restore
   remains open (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier
   cells/`holds`/`table_at` private; exact needed trusted lemma in
   `research/h1-link-2026-12-25.md`), as does concrete-state `AllowSound` (specific carrier
   state `g`) threading; `StepMatchPossible`/`StepBMatchPossible` are proved in
   `H1StepMatch.antt` 9 and model-level `AllowSoundSt` is threaded through both by
   `H1StepSound.antt` 2 (the single-term route hit kernel `ResourceLimit` unfolding
   `each_below` at 18 and 20 GiB;
   `CtxPossible_call`/`CtxPossible_return` are the checked call/return semantics), and universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`). Also
   remaining: `HasRes`/`Keep_BR` for arbitrary `K` without a K-side `ensures` assumption
   (`ResK` proves it under `KZeroOK` and refutes the unrestricted form at the leaf; or restrict `Theorem1` to `K_toy`);
   the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled flat/tree
   simulation (the original `l2simCall` has constant `callR` and pure-stutter `stutterRun`
   with no `Starts_B`/`Runs_B`/`FairB`; `L2SimHalting.antt` 17 adds the non-degenerate halting
   `l2simHalting`, `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits` and
   `haltingClosure`);
   `NotStackExhaustStep` (exact run hypothesis, not derivable from `InToy`/`ToyCode` alone);
   executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`); `Term.antt`'s old
   `RootFuel` is unused; `table_exhausts` is classified rather than proved impossible and now
   has a concrete `leafProgramT` witness (`TableWitness` 18: `twStep2`, `twRun`/`twRuns`/
   `twEnds`, `twEndClause`), with generic table-overflow obligations open.
2. **`Keep_B` step repertoire and projection direction.** `Replay.antt` (85) supplies the
   extended repertoire (`StackStepE` with `performs`/`violates`/`calls_platform`/
   `misuses_platform`/`cleans_up`/`wakes_up`/`exhausts_any`), the MIR→decorated
   `replay_step`/`replay_run` with `FramesMirror`, and `OldBy`/`OldMIRStep`/`replay_by_old`/
   `replay_step_old`; `KeepBE.antt` (89) adds per-run `replay_run_res`/`replay_has_res`/
   `replay_has_res_fair` (four `Keep_BE` clauses with no old-only premise/`CallFitsRun`/
   `NoSpawnStep`, conditional on `NotStackExhaustStep`), the trusted-fairness bridge
   `fair_to_fairMIR`/`fairMIR_to_fairBE`/`fair_to_fairBE`, credit-based `CallFits`
   (`live_match_call_fits`/`match_call_fits`) and `old_to_nse`/`toy_nse_to_old`;
   `keep_BE_false` shows `Keep_BE` over arbitrary `RunBE` is **false as stated**, and
   `Vacuity.keepBE_leaf_false` shows `Keep_BE` for `leafProgram` is empty for all `K`/`B`
   without `InToy`. `Theorem1Closed.antt` (12) keeps `replay_keep_BE` and the old-only bridge; `PortR2.antt`
   (124) ports these to `InToyR` (`replay_run_res_R`/`replay_has_res_R`/
   `replay_has_res_fair_R`, `Keep_BE_R`, `keep_BE_R_false`, `fair_to_fairMIR_R`).
   Remaining:
   port/close the run hypothesis (a syntactic restriction on the MIR run showing
   `NotStackExhaustStep`/old-only steps, or re-prove over `StepBE` with the restriction),
   discharge the replay hypotheses, and handle `allocate_stack`/`find_thread_local` (or
   restrict the fragment syntactically).
3. **`Allow` / H1.** The pile + split/rejoin is merged, `d_call.spend` is consumed by
   `step_match_enter`/`ResCtx`, and `ResourcesInst.antt` (25, commit `1270a29` on top of
   `30e077f`) constructs the concrete semantic `Resources`/`Table` model instance
   (`modelR`/`modelT` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`) and
   instantiates `allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`,
   `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`,
   `leaf_keep_R_model` and `has_res_model`. `H1Link.antt` (34 at `f529373`; 33 at commit `76e1a9f`; adds `AllowSoundSt_used`) adds the
   concrete carrier semantics `AllowHolds n g`, `AllowPossible`/`allow_possible`, carrier
   moves, the `AllowCredit`/`AllowSound`/`AllowSoundSt`/`model_live_sound` credit link, and
   the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level link from
   `Allow modelT n` to `StackThread.used`/`B`. Remaining: the cell-level iff/countermodel for
   the old restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier
   cells/`holds`/`table_at` private; exact needed trusted lemma in
   `research/h1-link-2026-12-25.md`), and concrete-state `AllowSound` (specific carrier state
   `g`) threading (`StepMatchPossible`/`StepBMatchPossible` are proved in `H1StepMatch.antt`
   9; model-level `AllowSoundSt` is threaded through both by `H1StepSound.antt` 2; the earlier
   single-term attempt hit kernel `ResourceLimit` unfolding `each_below` at 18 and 20 GiB;
   call/return semantics are `CtxPossible_call`/`CtxPossible_return`), universal P2 at 8256 (added as `P2_universal_model`: `Toy.P2_universal` is now `pub`), and keeping no free restore; `ResK` 43 adds the `KZeroOK` arbitrary-K layer and leaf refutation, `L2SimHalting` 17 the non-degenerate halting `l2simHalting`.
4. **L2 bridge.** `L2Sim.antt` supplies absolute-page `PageGapsOK`/`pages_covered_abs`,
   `PhiAgree`/`L2Sim`/`ValidNoCallFault`, `valid_sound_to_no_stack_fault` (conditional on
   `L2Sim`) and path-level `probe_sequence_run`; `L2SimInhabit.antt` (47) inhabits `L2Sim`
   with `l2simCall` and provides `l2simCallNoStackFault`/`concreteFlatCallFits`. Remaining:
   replace the degenerate inhabitation (constant `callR`, pure-stutter `stutterRun` lacking
   `Starts_B`/`Runs_B`/`FairB`) with a genuine halting flat/tree simulation for a concrete
   `Program`/`code`/`codeL`/`cert`; decide the `Valid.probe`/`ProbeOK` policy split; keep
   `valid_sound → Keep_B` explicit (`Valid`/`PhiAgree` are unused in the B4 proof and in
   `flatCallFitsMir`). `Vacuity.antt` (92) records inhabited witnesses for `Valid`/`ToyRun`/
   `NoCallFault`/`ProbeWitness`/`L2Sim`/`PhiAgree`/`ValidNoCallFault`; `ConcreteT1.antt` (87)
   adds `leafSequential`/`leafRunOf`.
5. **Restricted Theorem 1.** `Theorem1.antt` (16) is merged with `Witness.antt` and takes
   `HasRes` (arbitrary `K`) + `L2Model`/`L3Model` as hypotheses/named parameters;
   `T1Hyp_close`/`theorem1_restricted_closed` derive `has_res` from `has_res_HasRes` for
   `K_toy`; `Theorem1L3.antt` instantiates at `L3` definitions (`l2model_l3`, `theorem1_l3`,
   `theorem1_l3_toy`), conditional on `L3ModelL3`/`HypToyL3` and the run premises. `L3.antt`
   defines the executable-side records (`Input`, handshake arithmetic, `PreambleInstr`,
   `Exec`, `Handshake_code`, `Handshake_ok`, `TableAgree`, `IsBuiltFrom_φ`, `Requires`,
   `Side`, `SequentialSubset`, `RunOf`, `EnvLedger`, `FairNonKilled`, `NoResidualAbort`,
   `ResidualLedger`, `MeetsClaim_φ`). `ConcreteT1.antt` (87) supplies concrete leaf instances
   (`leafExec`, `leafHandshakeCode`, `leafBuilt`, `leafInput`, `leafErun`, `leafFairNonKilled`,
   `leafHandshakeOk`, `leafEnvLedger`, `leafRunOf`, `leafWitness`, `leafExplains`),
   `T1HypR_toy`/`leafHypR_from` and `theorem1_leaf_toy` (conditional on `L3m : L3ModelL3` and
   `H : HypToyL3`); `PortR2.antt` (124) adds the `InToyR` Theorem 1 (`T1HypR`/`T1HypR_toy`/
   `T1CoreR`/`T1HypR_close`, `theorem1_restricted_R`/`theorem1_restricted_closed_R`,
   `theorem1_at_witness_R`/`_core_R`/`_toy_R`, `theorem1_with_mir_keep_R`, `theorem1_l3_R`/
   `theorem1_l3_toy_R`), `theorem1_leaf_toy_R_core` (only `NoResidualAbort K_toy leafProgram`
   left), `theorem1_leaf_toy_R` (also exposing universal `is_built`/`handshake_code`),
   `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`), `theorem1_leaf_toy_R_from_L3`; `LeafClose.antt`
   (80) adds `lcLeafNoResidual`, refutes the universal `is_built`/`handshake_code` fields
   (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`/
   `lcIsBuiltToHandshake`), supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/
   `lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed
   `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining hypotheses
   beyond `R`, `T`, `it`); `L3Closure.antt` (52 at `f529373`; 49 at commit `aaabd75`; adds `l3cMeetsClaim_gen` + projections) refutes `HypToyL3R`/`HypL3R`
   and `L3ModelL3R` at the leaf (`l3cNotHypToyL3R`/`l3cNotHypL3R`/`l3cNotL3ModelL3R`),
   inhabits `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset
   leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`) and
   `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), supplies
   returned-run-restricted `L3ModelL3R`/legacy witnesses (`l3cModelR_returned`/
   `l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`) and re-exports the closed conclusion
   (`l3cLeafConcl`, `l3cTheorem1_leaf_from_L3m_only`, `l3cTheorem1_l3_toy_R_leaf`,
   `l3cLeafFromL3_empty`); `Vacuity.antt`
   (92) proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty and `Theorem1Statement` inhabited
   only vacuously. Remaining: `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed
   (universal fields false over arbitrary `Exec`); unrestricted legacy `L3ModelL3` at the leaf
   is not refuted (needs `Runs_B`-uninhabited for singleton `ToyArgs`); arbitrary-program
   `L3ModelL3R`; general `MeetsClaim_φ`/`L3Model` unknown at the leaf-only level supplied by
   `L3Closure`; discharge them or keep them named; keep the witness limitation explicit.
6. **Runtime and artifacts.** The runtime handshake edits
   (`D:\rq1-work\runtime-handshake`, source-level, unbuilt, proof scripts stale) have a fixed
   copy in `D:\rq1-work\work-runtime` (report `research/runtime-fixes-2026-12-24.md`:
   `MainReserveAtLeast`/`counts_main_reserve`, `is_for`/`with_main_runtime_reserve` checks,
   bootstrap `0 (reserve + 16)`, tied constants, startup `X_rt` lemma s                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        