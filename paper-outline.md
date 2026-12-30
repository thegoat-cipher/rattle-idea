# RQ1 paper outline and claim wording

Working outline for *Closing the Escape Hatch: Specifying and Mechanizing Stack-Bounded
Totality* (alternates: *Totality That Can't Be Cheated* / *No Free Abort*). The earlier
subtitle "from contracts to machine code" is not supported yet: there is no checkable
certificate over an ELF image, no executable checker, and no runtime preamble (reviewer
audit D.4, §(e); `README.md:18–35`; only Python reference prototypes exist at
`prototype/cert-checker/` and `prototype/eval/`). This revision fixes claim wording so that the
target statement, abstract, artifact status, and manifest schema agree. Sections are the
planned paper sections; unverified points are marked `[check]`.

**Status date:** 2026-12-30. **M1 is not green** at the **1915-declaration, 41-module** state
at HEAD `e54370b` (library commit `942249a` `sw-lemmas` + `sw-lemmas2` + `sw-lemmas3`; 0 rejected, 0 holes, 229 dependency modules elaborated, 0 warnings, peak
process/job **18431.2 MB** at the 18.0 GB cap; the `2f972ab` unused-import trim removed 890
unused import names across 29 `logic/stack/src/*.antt` files, `use` lines only, 0 declaration
changes, no memory headroom recovered; 2026-12-30 `sw-lemmas` additions → 1909: `L2SimBridge` 6 → 8
`callFitsState_calls`/`callFitsState_calls_of_le` (canonical direct call-step `CallFitsState`
iff the stack-credit guard `st.used + w callee.id ≤ B`), `H1Link` 36 → 37 `AllowSoundSt_credit`
(projects `(n : ℕ) × (st.used + n ≡ B)` from `AllowSoundSt`; report
`research/sw-lemmas-2026-12-30.md`); then `sw-lemmas2` additions → 1912: `H1Link` 37 → 38
`AllowSoundSt_used_credit` (transports the credit equation along `st.used ≡ st'.used`),
`H1StepSound` 2 → 4 `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit` (project
`(n : ℕ) × (st'.used + n ≡ B)` from the post-step match-soundness results; report
`research/sw-lemmas2-2026-12-30.md`); then `sw-lemmas3` additions → 1915: `H1Link` 38 → 39 `AllowSoundSt_calls_credit` (projects `(n : ℕ) × ((st.used + w) + n ≡ B)` after a guarded spend), `H1StepSound` 4 → 6 `stepMatch_used_le`/`stepBMatch_used_le` (post-step `st'.used ≤ B` bounds; report `research/sw-lemmas3-2026-12-30.md`), per-module `H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8; earlier 2026-12-29 library additions: `L3Closure` 52 → 54
(`l3cMeetsClaim_gen_K` + `l3cMeetsClaim_always`), `LeafK` 25 → 26 (`theorem1_leaf_K_erun_ok`),
`H1Link` 34 → 35 (`AllowSoundSt_of_credit`), then proof6 `AllowSoundSt_calls_used` (35 → 36), `Term` visibility-only `pub` marks
`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`, `P03Concrete` 83 → 96 (formal blocker
package for old `codeP1`–`codeP3`, pub `p0_not_intoy_nil`), `L2SimBridge` 5 → 6 (`flatCallBudget_of_succ`) plus
visibility-only `pub` marks `StackMachine.project_step`/`stepB_erased`/`project_run`/
`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used`, `L2SimBudget.
project_calls_callFits` reverted at 4718592 bytes/18429.4 MB; cert-checker **838/838 tests, no
skips** at HEAD `e54370b` (2026-12-30 round 10 + red-team round 10 + red-team round 10b + red-team round 10c + red-team round 10d: rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups (+43 `tests/test_round10_decoder.py`), 9 soundness bug classes fixed RT10-1..RT10-9 (+22 `tests/test_redteam_round10.py`), red-team round 10b (+15 `tests/test_redteam_round10b.py`, xchg r64 provenance swap; transformed slot loads/stores not raw pointer spills via `raw_mov`; P3 probe drop on `lea rsp,[rbp+disp]`; rbp spill/push-pop/XMM/cmov laundering taint; one stale unsound expectation updated in `tests/test_rbp_fallback_ops.py`); red-team round 10c (+18 `tests/test_redteam_round10c.py`, 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation; red-team round 10d (+32 `tests/test_redteam_round10d.py`, 8 finding groups fixed: ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched `mov rsp,reg` restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance; 3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`)); 2026-12-29 round 7 + red-team + round 8: 424 baseline + 9 E7 + 32 constprop
`lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` in `tests/test_constprop_round7.py` + 38 real-ELF
RELRO/dynamic/symbol shapes in `tests/test_round7_elf_shapes.py` + 30 hardening
`tests/test_hardening_round7.py`/`tests/test_tooling.py`, red-team fixes +19+29, round 8 bitwise/not/neg/imul constprop + decoder forms + fuzz +22+21+10; E7 prep `scripts/e7_real_elf_prepare.sh`
+ `backend_forms_pie` fixture +9 in `tests/test_e7_backend_forms.py`; fixture 15 certified
functions mir 0..14 + probes 15..23, elf sha256
`ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`, plan sha256
`23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`; backend fixture sha256
`78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`; `tests/test_certcheck.py`
unchanged sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; limits:
straight-line only, 8/16-bit bitwise/not/neg/imul and 66 forms untracked, by-CL/rotate/xchg/one-operand mul/div untracked, memory/spill constants never tracked, imul signed-overflow and neg min-int drop, opcode 0B not in decoder, no XMM state/provenance/const tracking, prefetch approximated 1-byte read, cmov/bsf/bsr/setcc only kill destinations, fixture synthetic, fuzz deterministic sampling, `.data.rel.ro` not a `ro_bytes` dynamic-witness source,
DT_NEEDED/PT_INTERP/TEXTREL/writable+exec PT_LOAD/nonzero init-fini still rejected, symbol
discovery needs section headers, `p_align` < 4096 uses 4096 congruence, no proved x86 checker,
E7 real-ELF needs Linux x86_64 host; New since `docs-1906` (HEAD `393189d`, library unchanged 41/1906): red-team round 8 (`research/redteam-round8-2026-12-29.md`, +25 tests: register-offset memory BT/BTS/BTC rejected `unsupported_operand`, imm8 `0F BA` CPU-verified sound, OtherRbpWrite memory metadata preserved in decoder/checker/analyzer, VEX `mulx` rbp/rsp `extra_writes`); static non-PIE ET_EXEC + static-only E7 prepare script (`research/checker-elf-exec-2026-12-29.md`, +12 tests; no PT_INTERP/PT_DYNAMIC, `e_entry` in executable PT_LOAD file bytes; static-pie preferred, `-fno-pie -no-pie -static` fallback, script static-tested only); round 9 legacy SSE decoder forms (`research/checker-round9-2026-12-29.md`, `research/checker-round9-decoder-2026-12-29.md`, +19 tests: packed float arithmetic/converts/logical, comiss/comisd, F2/F3 0F 2D merged with 0F 2C; no XMM state tracking, MMX/x87 rejected); red-team round 9 (`research/redteam-round9-2026-12-29.md`, +18 tests, final 708: `Instr.raw_load` restricts RIP provenance to plain 64-bit mov loads, `prov` popped via `_written_gprs` per instruction; checker-side register-indirect targets remain L2 obligation, section-header SHT_RELA/IRELATIVE on ET_EXEC unparsed/documented residual, ET_EXEC entry unaligned/last-byte allowed but analysis requires decodable regions, script untested on Linux); fixtures unchanged (rattle ELF `ba79a5bf...`/plan `23e5cce3...`, backend ELF `78adf329...`/plan `997f1ff1...`). Red-team fixes (reports `research/redteam-constprop-2026-12-29.md`, `research/redteam-elf-2026-12-29.md`): 32-bit stack-base `lea` no longer modeled as 64-bit stack address/provenance, high-byte `ah`/`ch`/`dh`/`bh` canonicalized for 8A loads, 88/8A stores and byte ALU memory-source, ELF `PT_GNU_RELRO` page-granular multi-RELRO coverage and page-overlapping `PT_LOAD` rejection; round 8 (report `research/checker-round8-2026-12-29.md`): constprop bitwise and/or/xor, not/neg, imul2/imul3 signed with overflow/min-int drops, decoder cmovcc/setcc/bsf/bsr/bt*/prefetch/movq/accumulator-immediate forms, deterministic fuzz suite; 22+21+10 new tests; combined fixture 15 certified mir 0..14 + 9 probes mir 15..23 (`rattle_shapes_pie.elf` sha256 `ba79a5bf...`, plan `23e5cce3...` 1681 B, TEXT_SPAN 0xA00).
Earlier 2026-12-27 round 6 at `64e5b2a` on `4b4db4f` on
`01c2527`: 424 tests sound intra-block constant propagation);
`has_res` is proved for `K_toy` over the inhabited wrapper-aware
`InToyR` in `PortR` and, vacuously, under legacy `InToy`, which `ToyProgram.intoy_uninhabited`
proves uninhabited; `LeafClose` closes `NoResidualAbort K_toy leafProgram`, constructs
concrete leaf `MIRRun`/`FairMIR`/`IsFair`/`Starts_B` and replay, refutes the universal
`is_built`/`handshake_code` fields over `Exec`, and proves the fully closed
`theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`; `ResourcesInst` constructs
concrete closed `modelR : Resources` and `modelT : Table ℕ` from trusted
`RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates `Allow`/`Res`/
`ResProof`/`Keep_BR`/`HasRes` at the model, with `P1_model`/`P2_model` (per-`x`)/`P3_model`
and `rowP0_model`–`rowP3_model` added in the 1701 batch (`ResourcesInst` 17 → 24); the 1735
batch adds `P2_universal_model` (commit `b3d0f13`, `ResourcesInst` 24 → 25, `Toy.P2_universal`
now `pub`), so universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now
`pub`); the 2026-12-26 batch adds `ResK` (43: `KZeroOK`, `resproof_ignore_K`, generic
`has_res_K`/`HasResR_K`, `hasresR_leaf_K_bad_false`), `H1StepMatch` (8 → 9: the all-constructor
`StepMatchPossible` wrapper, plus `StepBMatchPossible` at `fa9c8f9` for actual and stutter),
`H1StepSound` (2, new module at `fa9c8f9`: `stepMatch_AllowSoundSt`/`stepBMatch_AllowSoundSt`
threading model-level `AllowSoundSt` through live-to-live `StepMatchPossible`/`StepBMatchPossible`
steps) and `L2SimHalting` (17: non-degenerate halting `l2simHalting`
over `leafRun`/`callRun`, `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits`,
`haltingClosure`), reaching 1806 declarations in 32 modules (`90bc832`/`394d91a`/`fa9c8f9`);
the third 2026-12-26 batch (library commit `ff924d5`) adds `ResKModel` (14: `K_unit`/
`k_unit_KZeroOK`, `has_res_K_model`, `HasResR_unit_model`, `leaf_keep_unit_model`,
`leaf_keep_tables_unit_model`, `has_resR_toy_model`, `leaf_keep_tables_R_model`,
`pu_keep_R_model`, `puHasRes_model`, four `modelT` threshold negatives), `ResKReplay` (5:
old-step arbitrary-`K` `Keep_BE_R_old`, `has_res_old_BE_K`, `has_res_K_old_BE`,
`replay_has_res_K_R`, `replay_has_res_fair_K_R`; old-step `RunBE` only), `ResKLeaf` (1:
`lcLeafReplay_unit` for `K_unit`), `L2SimBridge` (5: `FlatCallBudget`/
`FlatCallBudgetIndirect`, `brMirCallsStep`, `flat_run_call_fits`/`flat_run_indirect_call_fits`
under explicit flat call-budget guards; guard derivation from a run reverted at the 18 GiB
cap), `L2SimValidR` (1: `valid_sound_to_no_stack_fault_R`, `InToyR` B4 port) and
`L2SimValidRLeaf` (1: `leaf_valid_sound_to_no_stack_fault_R`), with visibility-only `pub`
marks in `ResK`/`P03Concrete`/`Toy`/`PortR2`/`LeafClose` and six `pub mod` lines in
`Lib.antt` (37 exports; `Lib` module 38), reaching 1833 declarations in 38 modules; the
fourth 2026-12-26 batch (commit `061c136` on `9b2bfae` on `ff924d5`) leaves the library
unchanged and advances `prototype/cert-checker` 125 → **145 tests**
(`tests/test_frame_restore_provenance.py` 20 cases plus two updated frozen assertions:
decoder 64-bit `mov GPR,rsp` copy origins and stack-load `dest_reg`, checker spilled
stack-pointer restore provenance with exact static rsp drift and strict rejects, targeted
rbp fallbacks `mov rsp,rbp` from `mov rbp,rsp` and `lea rsp,[rbp+disp]` from in-block
`lea rbp`/`mov rbp,rsp` when rbp Top, shared by checker and analyzer), refreshing the
dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` 145; results
sha256 `e2057567...`, manifest `1fb8c356...`); the fifth 2026-12-26 batch (commit `71713cc`
on `d29e743` on `d60dad8`) adds `TableWitness.antt` 18 (`pub mod TableWitness`; `Lib.antt`
38 exports / 43 lines / 795 bytes): concrete
`for_tables` reserve thread `twTablesSt`, actual `table_exhausts` step `twStep2`, concrete
`twRun`/`twRuns`/`twEnds` at `leafProgramT` and `twEndClause` for any `K`, reaching **1851
declarations in 39 modules** (generic table-overflow inevitability/refutation not claimed);
it advances `prototype/cert-checker` 145 → **168 tests** (cross-base spilled restore slots
canonicalized via the tracked in-block rbp-rsp gap and exact static rsp drift,
`LeaStackAddr`-derived stack accesses) and refreshes the dry-run eval outputs (125 rows =
69 pass / 0 fail / 56 blocked; `E7-SUITE` 168; results sha256 `824f6fc6...`, manifest
`52edc9ab...`); the 2026-12-26 sixth batch (commit `7826f32` on `a908441` on `71713cc`) leaves the library unchanged at 1851 declarations in 39 modules (`TableWitness` 18 stays) and advances `prototype/cert-checker` 168 → **195 tests** (`tests/test_pointer_arith.py`, 27 cases; minimal frozen assertions updated in `tests/test_hardening.py` and `tests/test_frame_restore_provenance.py`, method counts unchanged; `tests/test_certcheck.py` unchanged): 64-bit `mov GPR,rbp` copy origins (32-bit/16-bit forms still `unsupported_operand`), `Instr` `src_reg`/`arith_op`/`arith_imm`, and provenance-preserving pointer arithmetic (exact 64-bit `add/sub reg,imm` incl. accumulator `05`/`2D`, `lea reg,[reg+k]`, `inc/dec reg`, pure 64-bit `mov reg2,reg` copies) feeding `LeaStackAddr`-derived accesses, matched frame restores and spilled-slot origins; it refreshes the dry-run eval outputs (125 rows = 69/0/56; `E7-SUITE` 195; results sha256 `818d1700...`, manifest `7c99a856...`), adds `research/checker-pointerarith-2026-12-26.md` and the documentary-only `research/e11-tabletop-2026-12-26.md` (manual mapping of blocked `E11-TABLETOP`/`E11-H-1`..`E11-H-10`; not execution evidence, not a pass row, `E11-TABLETOP` stays blocked, eval rows unchanged), and refreshes the artifact to 1851/39 (195 cert tests, 187 checksum entries, `RESULT: PASS`);
the 2026-12-26 seventh batch (commit `d5b4e30` on `ed3fd28` on `7826f32`) leaves the library unchanged at 1851 declarations in 39 modules (`TableWitness` 18 stays) and advances `prototype/cert-checker` 195 → **218 tests** (`tests/test_rbp_fallback_ops.py`, 23 cases; one frozen assertion updated in `tests/test_pointer_arith.py` for the in-block `mov rbp,rsp` gap fallback; `tests/test_certcheck.py` unchanged, sha256 `b7f8013c143d`): rbp-Top gap fallback in checker+analyzer (`_rbp_gap_map` tracks the in-block gap `rbp - rsp`; when rbp is Top but the gap is known, rbp-based `LeaStackAddr` accesses, direct rbp `StackOp`s, `call`/`jmp [rbp+disp]`, probe-witness rbp touches, matched restores and rbp-slot spilled origins resolve via rsp depth `eff = gap + disp`, with P2 window delta `-(gap + disp)`; unmatched rbp Top still rejects `fp_unknown`), and decoder neutral codegen forms (`xchg` accumulator 90–97 with REX.B/66/REX.W and `dest_reg`/`extra_writes`, `98`/`99` cbw/cwde/cdqe and cwd/cdq/cqo GPR-write metadata, `9F` lahf, `9B` wait; `66` allowed on 90–99; bare `F3 90` pause only, REX-prefixed `F3 90` rejected; endbr64/multi-byte nop covered; `leave` and privileged/runtime forms still rejected); it refreshes the dry-run eval outputs (125 rows = 69/0/56; `E7-SUITE` 218; results sha256 `d0ab4336...`, manifest `bac868b6...`), and refreshes the artifact to 1851/39 (218 cert tests, 190 checksum entries, `RESULT: PASS`);
the 2026-12-26 eighth batch (commit `7a793f8` on `25465b6` on `d5b4e30`) leaves the library unchanged at 1851 declarations in 39 modules (`TableWitness` 18 stays) and advances `prototype/cert-checker` 218 → **248 tests** (`tests/test_leave_ripmem.py`, 30 cases; two frozen `leave` assertions replaced in `tests/test_certcheck.py` by `c8 00 00 00` enter and `c2 08 00` ret imm16, sha256 now `1ea045d8b83cd208f405ee6c63d8cb1e26f129481fccb3108fd19e7beb486035` vs old `b7f8013c143d...`; one frozen `c9` rejection entry in `tests/test_rbp_fallback_ops.py` replaced by `c8`): explicit `Leave` class for `C9` with checker/analyzer transfer (`rsp := rbp; pop rbp`; under the checker depth convention the new depth is `rbp_depth - 8`, rbp resets to Top; saved-rbp read bound `rbp_hi + 8`; rbp-Top in-block gap fallback; non-singleton interval bounds; P2 window drop accounting; P3 explicit probe requirement/synthesis via `_leave_drop_amount`), RIP-relative/absolute non-branch memory metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`, Neutral with width/read/write/dest/store; branch RIP handling unchanged), and push r/m64 memory (`FF /6`) / pop r/m64 register-memory (`8F /0`) forms with stack bounds, red-zone, `fp_unknown` gap fallback and spilled-restore matcher abort on memory pop; it refreshes the dry-run eval outputs (125 rows = 69/0/56; `E7-SUITE` 248; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256 `f9a5cc9c...`, manifest `39b1f977...`), and refreshes the artifact to 1851/39 (248 cert tests, 193 checksum entries, `RESULT: PASS`);
the 2026-12-27 ninth batch (commit `0034605` on `66ca182`) leaves the library unchanged at 1851 declarations in 39 modules (`TableWitness` 18 stays) and advances `prototype/cert-checker` 248 → **268 tests** (all new files; `tests/test_certcheck.py` unchanged, sha256 `1ea045d8b83c`): `certcheck/tooling.py` (strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar with `parse_manifest_bytes`/`verify_manifest_bytes`), `certcheck/emit_cli.py` (`emit|verify|verify-manifest`), 20 new tests in `tests/test_tooling.py`, and deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/` (`rattle_shapes_pie.elf`, 16384 B, sha256 `76b8090c...`; `rattle_pie.py`, `build_fixtures.py`, `rattle_shapes_pie.plan.json`, `README.md` with 12 remaining real-Rattle-ELF rejection points); it refreshes the dry-run eval outputs (125 rows = 69/0/56; `E7-SUITE` 268; `tests_sha256=1ea045d8b83c`; results sha256 `d60c1fe3...`, manifest `529ee270...`), and refreshes the artifact to 1851/39 (268 cert tests, 204 checksum entries, `RESULT: PASS`);
the 2026-12-27 tenth batch: `07276ef` (on `1737bfa` on `0034605`) advances the library to **1876 declarations in 40 modules** by adding `LeafK.antt` 25 (`pub mod LeafK` in `Lib.antt`, 39 exports + `Lib` = 40 modules; visibility-only `pub` marks in `ResK` 2 and `TableWitness` 5): `leafCoreK`, `leafWitnessRK`, `theorem1_leaf_K_core`, `theorem1_leaf_unit_R_core`, `theorem1_leaf_toy_K_core`, `leafNoResidualK`, `theorem1_leaf_K_closed` (closed leaf theorem for arbitrary `K` under `KZeroOK K` and `K.total ≡ some A`), private `twToStepBE`/`twOldOf`/`twIsMoveBE`/`twFairBE`/`twOldStepBE`, public `twRunBE`/`twRunsBE`/`twEndsBE` (embedding `TableWitness.twRun` into the extended machine), `twEndClauses_K`, `tw_table_ends_K`, `tw_table_total_K`, `tw_ends_table_K`, generic `tw_table_overflow_clause`, `tw_table_overflow_unit`/`tw_table_overflow_toy`, `twRun_keep_K`, `tw_table_total_unit`/`tw_table_total_toy`; canonical wrapper check on `rattle-src` exit 0, 40 modules / 1876 declarations admitted, 0 rejected, 0 holes, peak process/job 18431.3 MB at the 18.0 GB cap (`research/leafk-2026-12-27.md`); `6bd11dd` (on `07276ef`) advances `prototype/cert-checker` 268 → **313 tests** (+45 new tests in `tests/test_widen_and_forms.py`; `tests/test_certcheck.py` unchanged, sha256 `1ea045d8b83c`): bounded threshold widening in the analyzer (`WIDEN_AFTER = 64`, ladder `(64, 256, 1024, 4096, 16384, 65536, 1<<20, 1<<24, 1<<32, MAX_PHI)`, per-component snapping, phase-2 post-fixpoint still sound; stable-depth loops accepted, growing loops rejected), decoder forms `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe` (`0F 38 F0/F1`), `crc32` (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`), indexed operand metadata (`index_reg`/`scale`/`sib_base_reg`; `base_reg`/`mem_kind` shape preserved), shared-resolver conservative rejections `indexed_stack_access`/`stack_ptr_escape` (new reject codes, 52 total), `enter`/`ret imm16` still `unsupported_instr` with exact reasons, Rattle end-to-end fixtures; refreshes the dry-run eval outputs (125 rows = 69/0/56; `E7-SUITE` 313; `tests_sha256=1ea045d8b83c`; results sha256 `579a57b4...`, manifest `b247fb14...`, eval manifest.yaml sha256 `713c2c18...`) and the artifact to 1876/40 (313 cert tests, 208 checksum entries before this docs pass, 209 after; `RESULT: PASS`; `research/checker-widen-forms-2026-12-27.md`, `research/docs-1876-2026-12-27.md`);
the 2026-12-27 eleventh batch (`7dedf3f` on `522bc86` on `6bd11dd`) advances `prototype/cert-checker` 313 → **335 tests** (22 new tests in `tests/test_forms_round2.py`; `tests/test_certcheck.py` unchanged, sha256 `1ea045d8b83c`): P2 window pass treats `CallRel`/`CallInd` as a transient return-slot dip (peak `s+8` checked against the reserve and included in `W_max`, `s` propagated unchanged; stable-depth loops with call accept, straight-line consecutive calls no longer accumulate, growing loops still reject), decoder adds exact bare `0F AE E8/F0/F8` lfence/mfence/sfence (GPR-free `Neutral`, no prefixes/REX) and `0F AE /7` clflush m8 (read-class: `StackOp` rsp/rbp read or metadata `Neutral`; provenance/indexed/red-zone/rbp rules apply; other `0F AE` forms reject), ELF fixture expanded to 11 certified functions mir 0..10 (8 `shld_shrd_forms` phi 40, 9 `movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 `call_loop` phi 32) + probes mir 11..16 (15 `indexed_stack_access_probe`, 16 `stack_ptr_escape_probe`, text span 0x800; elf sha256 `e6f85991...`, plan `6ec9d87a...`); refreshes the dry-run eval outputs (125 rows = 69/0/56; `E7-SUITE` 335; `tests_sha256=1ea045d8b83c`; results sha256 `d0cf4677...`, manifest `16b3cef0...`, eval manifest.yaml sha256 `53a99a24...`; `research/checker-forms-round2-2026-12-27.md`, `research/docs-1885-2026-12-27.md`);
the 2026-12-27 twelfth batch (`f529373` on `7dedf3f`) advances the library from 1876/40 to **1885 declarations in 40 modules** with misc2 (+9 declarations in three existing modules; no new module; `Lib.antt` unchanged): `Term.antt` 70 → 75 (private `p2_fuel`, `p2_rec_fd`, `rootfuel_P2`, `run_terminates_P2`, `ends_exists_P2`; P2 root fuel at 8256 via `P2_universal`, completing the P0–P3 `RootFuel` family; adds `◌*◌` to the `Prim.Native.Nat` use line and `P2_universal` to the `RattleStack.Toy` use line), `L3Closure.antt` 49 → 52 (`abbrev pub l3cMeetsClaim_gen` general `MeetsClaim_φ` constructor + `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends` projections), `H1Link.antt` 33 → 34 (`abbrev pub AllowSoundSt_used`); two-declaration H1Link batch (`AllowSoundSt_used` + `AllowSoundSt_of_credit`) reverted after `memory allocation of 41664 bytes failed` at 18431.9 MB, single `AllowSoundSt_of_credit` after `memory allocation of 22528 bytes failed` at 18431.5 MB; canonical wrapper check on `rattle-src` exit 0, 40 modules / 1885 declarations admitted, 0 rejected, 0 holes, peak process/job 18431.3 MB at the 18.0 GB cap (`research/misc2-2026-12-27.md`, `research/docs-1885-2026-12-27.md`; artifact `M1-toy-partial-1885`, 335 cert tests, 213 checksum entries);
the 2026-12-27 thirteenth batch lands in two commits: `ca72f75` (on `518c805` docs-1885 on `f529373`) adds the new module `L2SimBudget.antt` (2 declarations: `callFitsState_brMirCallsStep` — the canonical scheduled call step `brMirCallsStep` satisfies `CallFitsState w B (live st world)` × `NotStackExhaustStep` under `st.used + w callee.id ≤ B` — and `runB_step_match` — single-step `RunB` correspondence `MatchPossible T w code B (r.state t) ms → MatchPossible T w code B (r.state (suc t)) (stepB_match_enter T {p = p} henter (r.step t) ms)`, section args `⦃R⦄ (T)`), adds `pub mod L2SimBudget` to `Lib.antt` (between `pub mod L2SimBridge` and `pub mod L2SimHalting`; 40 `pub mod` exports + `Lib` = 41 modules) and marks existing `L2SimBridge.brMirCallsStep` visibility-only `pub` (`abbrev` → `abbrev pub`; 5 declarations unchanged), reaching **1887 declarations in 41 modules** (canonical wrapper check on `rattle-src` exit 0, peak process/job 18431.3 MB at the 18.0 GB cap; blocked/reverted routes at the cap: `cdStepLeLive` 1408 B at 18432.0 MB, `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset 45056 B at 18431.5 MB, `flatCallBudget_callRun` 22528 B at 18431.6 MB, `flatCallBudget_of_succ` with `Check` pub marks 22528 B at 18431.5 MB; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark open; `research/l2sim3-2026-12-27.md`, whose work-tree snapshot was 41/1878, reconciled here to the merged 41/1887); `aa661f6` (on `ca72f75`) advances `prototype/cert-checker` 335 → **348 tests** (+13 new tests in `tests/test_hardening_round3.py`; `certcheck/` untouched; `tests/test_certcheck.py` unchanged, sha256 `1ea045d8b83c`): fixed-seed deterministic differential tests (structured 160 + unstructured 100 + 20 single-bit mutants: no crashes, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects); CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved (`decode`/`unsupported_operand` DecodeError-only, runtime-asserted; analyzer-only classes `elf`/`interval`/`probe`/`root`/`unsupported_dynamic`/`unsupported_indirect` pinned); CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; no bugs found; refreshes the dry-run eval outputs (125 rows = 69/0/56; `E7-SUITE` 348; `tests_sha256=1ea045d8b83c`; results sha256 `d64c875b...`, manifest `620117f5...`, eval manifest.yaml sha256 `bb4c3c83...`) and the artifact to 1887/41 (`M1-toy-partial-1887`, 348 cert tests, 217 checksum entries before this docs pass, 218 after; `RESULT: PASS`; `research/l2sim3-2026-12-27.md`, `research/checker-hardening-round3-2026-12-27.md`, `research/docs-1887-2026-12-27.md`);
the 2026-12-27 fourteenth batch keeps **1887 declarations in 41 modules** with the
unused-import trim `2f972ab` (890 wrapper-reported unused import names removed across 29
`logic/stack/src/*.antt` files, header `use` lines only, 0 declaration changes, `Lib.antt`
untouched; canonical wrapper check on `rattle-src` exit 0, **0 warnings**, peak process/job
**18431.8 MB** at the 18.0 GB cap; trim work-tree peak 18431.9 MB vs baseline 18431.5 MB, so no
memory headroom recovered and the cap-blocked L2Sim call-budget route stays blocked:
`flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`, `cdStepLe`/`cdMoveLe`,
8-declaration helper subset; general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation,
`CallFitsRun` at `RunB` level and `StackMachine.project_step` pub mark open; report
`research/trim-imports-2026-12-27.md`), and `01c2527` advances `prototype/cert-checker`
348 → **384 tests** (+36 new tests in `tests/test_index_constfold.py`; `tests/test_certcheck.py`
unchanged, sha256 `1ea045d8b83c`): round 4 constant-index folding — `Instr.const_imm` for
full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses`
(kill on any write/partial write, clear at branch targets/calls/jumps/rets/leave), `_s64`-reduced
folding of constant `c*scale` into exact stack displacement via `_check_access(depth_shift=...)`,
folded Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics;
non-constant index still rejects `indexed_stack_access`; limits: only full-width immediate movs
tracked per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB
`[index*scale+disp]` not folded, folded spilled-slot restores `unsupported_dynamic`, far
offsets >= 2^63 like directly encoded far offsets; refreshes the dry-run eval outputs
(125 rows = 69/0/56; `E7-SUITE` expects `Ran 384 tests, OK (exit 0)`, `n == 384`;
`tests_sha256=1ea045d8b83c`; results sha256 `27f1b943...`, manifest `bcba6f55...`, eval
manifest.yaml sha256 `8ef1c034...`) and the artifact to 1887/41 (`M1-toy-partial-1887`, 384
cert tests, 221 checksum entries before this docs pass, 222 after; `RESULT: PASS`;
`research/trim-imports-2026-12-27.md`, `research/checker-index-constfold-2026-12-27.md`,
`research/docs-384-2026-12-27.md`);
the 2026-12-27 fifteenth batch keeps **1887 declarations in 41 modules** at `2f972ab`
(0 warnings, peak 18431.8 MB; no headroom recovered so the L2Sim call-budget route stays
blocked) and `4b4db4f` advances `prototype/cert-checker` 384 → **392 tests** (+8 new tests: 7 in
`tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`
`test_fixture_const_index_fold_function`; `tests/test_certcheck.py` unchanged, sha256
`1ea045d8b83c`): 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds
pinned (`decode.py` already tracked them), high-bit zero-extension store rejects
`access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes still kill
and reject `indexed_stack_access`; no-base SIB `[index*scale+disp]` constant/no-provenance
index stays ordinary non-stack with escape tracking preserved, provenance index still rejects
`indexed_stack_access`, checker.py docstring-only; deterministic ELF fixture 12 certified
functions mir 0..11 (new 11 `const_index_fold` @0x1640 phi 80) + probes mir 12..18 (new 18
`killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), TEXT_SPAN stays 0x800,
elf sha256 `48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids
`range(11)` -> `range(12)`; limits: constants only from full-width immediate movs in
straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never
folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63
like directly encoded far offsets; refreshes the dry-run eval outputs (125 rows = 69/0/56;
`E7-SUITE` expects `Ran 392 tests, OK (exit 0)`, `n == 392`; `tests_sha256=1ea045d8b83c`;
results sha256 `df41e828...`, manifest `17361a33...`, manifest.yaml `3736da83...`) and the
artifact to 1887/41 (`M1-toy-partial-1887`, 392 cert tests, 223 checksum entries before this docs
pass, 224 after; `RESULT: PASS`; `research/checker-const-index-2026-12-27.md`,
`research/docs-392-2026-12-27.md`);
the 2026-12-29 nineteenth batch reconciles the live docs to HEAD `393189d` (`research/docs-1906-round9-2026-12-29.md`): library **41 modules / 1906 declarations admitted**, 0 rejected, 0 holes, 229 dependency modules elaborated, 0 warnings, peak process/job **18431.5 MB** at the 18.0 GB cap (`Lib.antt` still 40 `pub mod` exports + `Lib` = 41); additions `L3Closure` +2 (52 → 54: `l3cMeetsClaim_gen_K`, `l3cMeetsClaim_always`), `LeafK` +1 (25 → 26: `theorem1_leaf_K_erun_ok`), `H1Link` +1 (34 → 35: `AllowSoundSt_of_credit`), proof6 `AllowSoundSt_calls_used` (35 → 36), `Term` visibility-only `pub` `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`, `P03Concrete` +13 (83 → 96: formal blocker package for old `codeP1`–`codeP3` — `toyA_call_const`, `codeP1_zero_shape`, `codeP2_zero_shape`, `codeP2_base_shape`, `codeP2_rec_shape`, `codeP3_zero_shape`, `codeP1_enter_required`, `codeP2_enter_required`, `codeP3_enter_required`, private `res_root_not_fault`/`res_at_call_next`, public `res_no_fault`/`res_no_handled_call`, pub `pc_no_toyA_at_call`; old `codeP1`–`codeP3` structurally impossible with concrete MIR `Program`, P0 still blocked by `p0_not_intoy_nil`, `puInToy` remains), `L2SimBridge` +1 (5 → 6: `flatCallBudget_of_succ`) plus visibility-only `pub` `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used` (`L2SimBudget.project_calls_callFits` reverted at 4718592 bytes/18429.4 MB); cert-checker **708/708 tests, no skips** (round 7: 424 baseline + 9 E7 + 32 constprop `tests/test_constprop_round7.py` + 38 real-ELF shapes `tests/test_round7_elf_shapes.py` + 30 hardening `tests/test_hardening_round7.py`/`tests/test_tooling.py`, red-team fixes +19+29, round 8 bitwise/not/neg/imul constprop + decoder forms + fuzz +22+21+10; E7 prep `scripts/e7_real_elf_prepare.sh` + `backend_forms_pie.elf` sha256 `78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558` +9; combined fixture 15 certified functions mir 0..14 (incl. `const_prop_chain` @0x1680 phi 72, `bitwise_const_chain` @0x16C0 phi 72, `backend_ops_round8` @0x1780 phi 72) + 9 probes mir 15..23 (incl. `imul_overflow_probe` @0x1800→0x1811), TEXT_SPAN 0xA00, elf sha256 `ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`, plan sha256 `23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`; `tests/test_certcheck.py` sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`); eval refresh (125 rows = 69/0/56; E7-SUITE expects `Ran 708 tests, OK (exit 0)`, `n == 708`, `tests_sha256=1ea045d8b83c`; results sha256 `33f7acf2...`, manifest `660751a5...`, manifest.yaml `b8121e3f...`); artifact `M1-toy-partial-1906` (41/1906, 708 cert tests, 263 checksum entries after `research/docs-1906-2026-12-29.md`, `RESULT: PASS`); the 2026-12-30 twentieth batch reconciles the live docs to HEAD `942249a` (`research/docs-1909-2026-12-30.md`): library **41 modules / 1915 declarations admitted**, 0 rejected, 0 holes, 229 dependency modules elaborated, 0 warnings, peak process/job **18431.7 MB** at the 18.0 GB cap (`Lib.antt` still 40 `pub mod` exports + `Lib` = 41); additions `L2SimBridge` +2 (6 → 8: `callFitsState_calls`, `callFitsState_calls_of_le`) and `H1Link` +1 (36 → 37: `AllowSoundSt_credit`) from `research/sw-lemmas-2026-12-30.md`; cert-checker 708/708, eval 125 rows (69/0/56), budget 27/27 unchanged; artifact `M1-toy-partial-1915` (41/1915, 708 cert tests, 264 checksum entries before `research/docs-1909-2026-12-30.md`, 265 after, `RESULT: PASS`); Linux host unavailable (runtime/real-ELF stay blocked, E11-TABLETOP stays blocked); reports `research/sw-lemmas-2026-12-30.md`, `research/docs-1909-2026-12-30.md`; the 2026-12-30 twenty-first batch reconciles the live docs to HEAD `4fec834` (`research/docs-773-2026-12-30.md`): library **41 modules / 1915 declarations admitted** (unchanged; `H1Link` 39, `L2SimBridge` 8), 0 rejected, 0 holes, 229 dependency modules elaborated, 0 warnings, peak process/job 18431.7 MB at the 18.0 GB cap; cert-checker **773/773 tests, no skips** (round 10 + red-team round 10: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9); eval refresh 125 rows = 69/0/56, E7-SUITE 773, tests_sha256=d204f969f79f, results sha256 `ab7f4f29...`, manifest `811d708c...`, manifest.yaml `b901cc20...`; artifact `M1-toy-partial-1915` (41/1915, 773 cert tests, 272 checksum entries now including `research/docs-773-2026-12-30.md`, 273 after `research/docs-1912-2026-12-30.md`, `RESULT: PASS`); Linux host unavailable (runtime/real-ELF stay blocked, E11-TABLETOP stays blocked); the 2026-12-30 twenty-second batch reconciles the live docs to HEAD `4d9d880` (`research/docs-1912-2026-12-30.md`): library **41 modules / 1915 declarations admitted** (`H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8; `sw-lemmas` → 1909 then `sw-lemmas2` → 1915), 0 rejected, 0 holes, 229 dependency modules elaborated, 0 warnings, peak process/job 18431.7 MB at the 18.0 GB cap; cert-checker **773/773 tests, no skips**; eval refresh 125 rows = 69/0/56, E7-SUITE 773, tests_sha256=d204f969f79f, results sha256 `ab7f4f299cfca08e999124e17a30af2a6e3b088afc9946b714a806a889c68379`, manifest `811d708cbb9be749b82e4364b6ec089c870e542f7300ed7f901aa822eb720ca3`, manifest.yaml `b901cc201a2fcb789a0ca2e45eeaa04b8423e645aa2a808f4373bf1920aa6760`; artifact `M1-toy-partial-1915` (41/1915, 773 cert tests, 272 checksum entries now; 273 after `research/docs-1912-2026-12-30.md`, `RESULT: PASS`); reports `research/checker-round10-2026-12-30.md`, `research/redteam-round10-2026-12-30.md`, `research/integrate4-round10-2026-12-30.md`, `research/docs-773-2026-12-30.md`, `research/docs-1912-2026-12-30.md`, `research/sw-lemmas2-2026-12-30.md`; earlier reports `research/leafk2-2026-12-29.md`, `research/h1link2-2026-12-29.md`, `research/aux-p2-2026-12-29.md`, `research/p03-realizability-2026-12-29.md`, `research/l2sim4-2026-12-29.md`, `research/checker-round7-2026-12-29.md`, `research/checker-e7-prep-2026-12-29.md`, `research/docs-1906-2026-12-29.md`; the 2026-12-30 twenty-third batch reconciles the live docs to HEAD 35842f9 (research/docs-788-2026-12-30.md): library **41 modules / 1915 declarations admitted** (H1Link 39, H1StepSound 6, L2SimBridge 8; sw-lemmas -> 1909 then sw-lemmas2 -> 1915), 0 rejected, 0 holes, 229 dependency modules elaborated, 0 warnings, peak process/job 18431.7 MB at the 18.0 GB cap; cert-checker **788/788 tests, no skips** (round 10 + red-team round 10 + red-team round 10b, +15 tests/test_redteam_round10b.py); eval refresh 125 rows = 69/0/56, E7-SUITE 788, tests_sha256=4ad79a218f88, results sha256 c45f64ac47fb8de61c7425d0410f663d331a539fc5e8e539d4492f5e9d640e36, manifest 1591373608248b96521eb30df60433ab249aa1fb57d7f3b8f74fa0d1631a5c47, manifest.yaml 29770f3f18de120cd377fb2d03459ac57ff42f6297384aca826b20219f2d91ca; artifact M1-toy-partial-1915 (41/1915, 788 cert tests, 275 checksum entries now including docs-1912 and redteam-round10b; 276 after research/docs-788-2026-12-30.md, RESULT: PASS); reports research/redteam-round10b-2026-12-30.md, research/docs-788-2026-12-30.md, research/checker-round10-2026-12-30.md, research/redteam-round10-2026-12-30.md, research/integrate4-round10-2026-12-30.md, research/docs-773-2026-12-30.md, research/docs-1912-2026-12-30.md; Linux host unavailable (runtime/real-ELF stay blocked, E11-TABLETOP stays blocked); the 2026-12-30 twenty-fourth batch reconciles the live docs to HEAD 5838c3c (research/docs-806-2026-12-30.md): library 41 modules / 1915 declarations admitted (H1Link 39, H1StepSound 6, L2SimBridge 8; sw-lemmas -> 1909, sw-lemmas2 -> 1912, sw-lemmas3 -> 1915 at peak 18431.2 MB), cert-checker 806/806 tests (round 10 + red-team round 10 + round 10b + round 10c), eval E7-SUITE 806, artifact M1-toy-partial-1915 280 checksums; the 2026-12-30 twenty-fifth batch reconciles the live docs to HEAD e54370b (research/docs-838-2026-12-30.md): library 41 modules / 1915 declarations admitted (H1Link 39, H1StepSound 6, L2SimBridge 8), 0 warnings, peak process/job 18431.2 MB at the 18.0 GB cap; cert-checker 838/838 tests, no skips (round 10 + red-team round 10 + round 10b + round 10c + round 10d, 8 finding groups fixed, +32 tests/test_redteam_round10d.py, 3 stale expectations updated); eval refresh 125 rows = 69/0/56, E7-SUITE 838, tests_sha256=309f881f86bc, results sha256 d95fe4ed16faeb1fc413c5bcd16074358d53936b16b6517d74812d8a4b1cf12c, manifest 8bbe22e86bce45bbbb1486a6eb186d5e73a656b631b007ef600b70bd08f573f8, manifest.yaml 3930022ecb907be27738c7a0cf0bf954aab64d6c034264aa25312fdd56651456; artifact M1-toy-partial-1915 41/1915 838 cert tests, 282 checksum entries now including docs-806, sw-lemmas3 and redteam-round10d, 283 after research/docs-838-2026-12-30.md, RESULT: PASS; reports research/sw-lemmas3-2026-12-30.md, research/redteam-round10d-2026-12-30.md, research/docs-838-2026-12-30.md; Linux host unavailable (runtime/real-ELF stay blocked, E11-TABLETOP stays blocked);
the 2026-12-27 sixteenth batch keeps **1887 declarations in 41 modules** at `2f972ab`
(0 warnings, peak 18431.8 MB; no headroom recovered so the L2Sim call-budget route stays
blocked) and `64e5b2a` advances `prototype/cert-checker` 392 -> **424 tests** (+32 new tests in
`tests/test_index_constprop.py`: decode `const_op` metadata 3, copy propagation 5, zero idiom 3,
arithmetic propagation 7, shift propagation 4, kills/partial writes 4, loop/control flow 3,
propagation end-to-end 3; `tests/test_certcheck.py` unchanged, sha256 `1ea045d8b83c`): round 6
sound intra-block constant propagation — `certcheck/decode.py` additive defaulted `Instr`
fields `const_op`/`const_src`/`const_width`/`const_arg` on pure register `Neutral` forms
(reg-reg mov `89`/`8B` w=4/8 `"mov"` copy, 64-bit `src_reg` provenance unchanged, 32-bit copies
`const_width=4`; `xor`/`sub` same-reg zero idiom `28`/`29`/`30`/`31` mod=3 dest==src `"zero"`;
add/sub imm `81`/`83` and accumulator `05`/`2D` w=4/8 signed imm8/imm32, 64-bit keeps
`arith_op`/`arith_imm`, 32-bit gets `const_op` only; `FF /0 /1` inc/dec reg; `C1 /4 /5` shl/shr
imm8 and `D1 /4 /5` by-1 w=4/8 only; byte/word/by-CL/sal/sar/rotate kill only); `checker.py`
single shared helper `_const_result(ins, consts)` computed before the `_written_gprs(ins)` kill
loop in `_resolve_lea_accesses` (exact unsigned 64-bit result: mov copy mask; zero 0;
add/sub/inc/dec accepted only if 0 <= result <= mask; shl only if count < 8*width and no
shifted-out bits; shr exact; counts >= width unknown; overflow/underflow/wrap drop to
unknown), then `const_imm` or `new_const` sets dest; branch-target/call/jump/ret/leave clears
and partial/unknown write kills unchanged; `certcheck/analyzer.py` docstring-only;
`tests/test_index_constfold.py` updates 3 stale no-propagation expectations to non-propagated
killers `4883e201`/`4883ca01`/`48f7da` (43 cases unchanged); no ELF fixture changes (12
certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan
`bc978e60...`); limits: straight-line only, no memory/lea/multi-register except same-reg zero
idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB
never stack-folded, folded spilled-slot restores `unsupported_dynamic`; refreshes the dry-run
eval outputs (125 rows = 69/0/56; `E7-SUITE` expects `Ran 424 tests, OK (exit 0)`, `n == 424`;
`tests_sha256=1ea045d8b83c`; results sha256 `50f1b276...`, manifest `8e819e1d...`,
manifest.yaml `6e66b924...`) and the artifact to 1887/41 (`M1-toy-partial-1887`, 424 cert tests,
226 checksum entries before this docs pass, 227 after; `RESULT: PASS`;
`research/checker-const-prop-2026-12-27.md`, `research/docs-424-2026-12-27.md`);
`H1Link` (34 at `f529373`, 33 at commit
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
inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`;
arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption (with `KZeroOK K`,
`ResK.has_res_K`/`HasResR_K` prove it; unrestricted arbitrary-K `HasResR` is refuted at the
leaf by `hasresR_leaf_K_bad_false`), arbitrary-program `L3ModelL3R`/`HypToyL3R` (unrestricted
legacy `L3ModelL3` at the leaf not refuted), the remaining H1 residuals (cell-level
iff/countermodel for the old restore — blocked: `RattleSep.Proofs.Model` exports only
`build_model`; exact needed trusted lemma in `research/h1-link-2026-12-25.md` — and
concrete-state `AllowSound` (specific carrier state `g`) threading; `H1StepMatch` 9 proves
the all-constructor `StepMatchPossible` wrapper and `StepBMatchPossible`, `H1StepSound` 6
threads model-level `AllowSoundSt` through both; call/return semantics are
`CtxPossible_call`/`CtxPossible_return`),
old `codeP0`–`codeP3` `InToyR` inhabitants (P0–P3 threshold
realizations unachieved), the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge
and compiled flat/tree simulation (`L2SimHalting` proves the non-degenerate halting
`l2simHalting`), `NotStackExhaustStep`
and executable/MIR correspondence remain open (`L2SimBridge` adds the generic all-step
bridge only under explicit `FlatCallBudget`/`FlatCallBudgetIndirect` guards, canonical
`brMirCallsStep` only; `L2SimBudget` adds `callFitsState_brMirCallsStep` and `runB_step_match`
(single-step `RunB` → `StepBMatchPossible`); `L2SimValidR`/`L2SimValidRLeaf` give the `InToyR` B4 port and leaf
instance); artifact/ is refreshed to 1915/41 (2026-12-30 twenty-fifth pass, `M1-toy-partial-1915`, zero warnings, peak 18431.2 MB at the 18.0 GB cap, 1915
declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay`
5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1,
`L2SimValidRLeaf` 1 and `L2SimHalting` 17; 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`; earlier twenty-fourth pass 1915/41 806 cert tests 280 entries; earlier twentieth pass 1915/41 708 cert tests 265 entries; earlier nineteenth pass 1906/41 263 entries; earlier sixteenth pass 1887/41 424 cert tests, 227 checksum entries; earlier fifteenth pass 392 cert tests, 224 entries; earlier fourteenth pass 384 cert tests, 222 entries; earlier thirteenth pass 348 cert tests, 218 entries; earlier twelfth pass `M1-toy-partial-1885` (335 cert tests, 213 entries), earlier tenth pass `M1-toy-partial-1876` (313 cert tests, 209 entries), earlier ninth pass `M1-toy-partial-1851` (268 cert tests, 204 entries), earlier eighth pass `M1-toy-partial-1851` (248 cert tests, 193 entries), seventh pass `M1-toy-partial-1851` (218 cert tests, 190 entries), sixth pass `M1-toy-partial-1851` (195 cert tests, 187 entries), `M1-toy-partial-1806`
(160 entries) and `M1-toy-partial-1803` (157 entries) in the first two 2026-12-26 passes;
`M1-toy-partial-1735` in `a7efc79`, 145 entries; `M1-toy-partial-1701` in `5e22a45`, 141
entries — see [`m1-status.md`](m1-status.md)). Reports for the 2026-12-26 batch:
`research/checker-hardening-2026-12-26.md` (cert-checker 97 tests),
`research/checker-rattleframe-2026-12-26.md` and
`research/checker-analyzer-2026-12-26.md` (cert-checker 97 → 125 tests),
`research/checker-restoreprov-2026-12-26.md` (cert-checker 125 → 145 tests),
`research/table-witness-2026-12-26.md` (TableWitness 18; 39 modules / 1851 declarations),
`research/checker-crossbase-lea-2026-12-26.md` (cert-checker 145 → 168 tests),
`research/checker-pointerarith-2026-12-26.md` (cert-checker 168 → 195 tests),
`research/checker-rbpfallback-ops-2026-12-26.md` (cert-checker 195 → 218 tests; rbp-Top gap
fallback + neutral integer codegen forms),
`research/checker-leave-ripmem-2026-12-26.md` (cert-checker 218 → 248 tests; explicit Leave C9
semantics, RIP-relative/absolute non-branch memory metadata, push/pop r/m64 memory forms),
`research/checker-tooling-elf-2026-12-27.md` (cert-checker 248 → 268 tests; tooling
`certcheck/tooling.py`, `certcheck/emit_cli.py`, 20 tests in `tests/test_tooling.py`,
deterministic byte-built ELF64 static PIE fixture `tests/fixtures_elf/`, 12 remaining
real-Rattle-ELF rejection points),
`research/leafk-2026-12-27.md` (`LeafK` 25; 40 modules / 1876 declarations; arbitrary-`K`
closed leaf theorem under `KZeroOK K`, `TableWitness` embedding, table-ending corollaries),
`research/checker-widen-forms-2026-12-27.md` (cert-checker 268 → 313 tests; bounded
threshold widening, `shld`/`shrd`/`movbe`/`crc32`, indexed operand metadata with
`indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle end-to-end fixtures),
`research/docs-1876-2026-12-27.md` (docs reconciliation to 1876/40 + checker 313),
`research/checker-forms-round2-2026-12-27.md` (cert-checker 313 → 335 tests; P2 window
transient call dip, `0F AE` fences/clflush, 11-function ELF fixture + probes mir 11..16),
`research/misc2-2026-12-27.md` (`Term` 70 → 75 P2 root fuel completing P0–P3 `RootFuel`,
`L3Closure` 49 → 52 `l3cMeetsClaim_gen` + projections, `H1Link` 33 → 34 `AllowSoundSt_used`;
40 modules / 1885 declarations; reverted `AllowSoundSt_of_credit` at 18431.5–18431.9 MB),
`research/docs-1885-2026-12-27.md` (docs reconciliation to 1885/40 + checker 335),
`research/l2sim3-2026-12-27.md` (`L2SimBudget` 2 new module: `callFitsState_brMirCallsStep`,
`runB_step_match`; `L2SimBridge.brMirCallsStep` `pub`; `Lib` 40 exports + `Lib` = 41 modules,
1887 declarations; blocked routes at the 18 GiB cap recorded),
`research/checker-hardening-round3-2026-12-27.md` (cert-checker 335 → 348 tests; 13 tests in
`tests/test_hardening_round3.py`: fixed-seed deterministic differential, CODES audit 52/52,
CLI/manifest determinism and tamper detection; `certcheck/` untouched, no bugs found),
`research/docs-1887-2026-12-27.md` (docs reconciliation to 1887/41 + checker 348),
`research/trim-imports-2026-12-27.md` (trim 890 unused import names across 29 files, `use` lines
only, 0 declaration changes, 0 warnings, peak 18431.8 MB; no headroom recovered so the L2Sim
call-budget route stays blocked),
`research/checker-index-constfold-2026-12-27.md` (cert-checker 348 → 384 tests; round 4
constant-index folding: `Instr.const_imm`, intra-block `consts`, `_s64`-reduced folded accesses
and Push/Pop bounds, pop post-pop rsp semantics; 36 tests in `tests/test_index_constfold.py`),
`research/docs-384-2026-12-27.md` (docs reconciliation to 1887/41 zero warnings, peak 18431.8 MB
+ checker 384),
`research/checker-const-index-2026-12-27.md` (cert-checker 384 → 392 tests; round 5: 32-bit
`B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, no-base SIB
constant index stays non-stack with escape tracking preserved, checker.py docstring-only,
fixture 12 certified functions mir 0..11 `const_index_fold` phi 80 + probes mir 12..18 incl. 18
`killed_const_index_probe`),
`research/docs-392-2026-12-27.md` (docs reconciliation to 1887/41 zero warnings, peak 18431.8 MB
+ checker 392),
`research/checker-const-prop-2026-12-27.md` (cert-checker 392 -> 424 tests; round 6 sound
intra-block constant propagation: decode additive `const_op`/`const_src`/`const_width`/
`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec,
shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs`
kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend,
overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only; 32
tests in `tests/test_index_constprop.py`; 3 stale no-propagation expectations in
`tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no
fixture changes),
`research/docs-424-2026-12-27.md` (docs reconciliation to 1887/41 zero warnings, peak 18431.8 MB
+ checker 424),
`research/e11-tabletop-2026-12-26.md` (manual documentary mapping of blocked E11' rows;
not execution evidence, not a pass row),
`research/arbk-2026-12-26.md`, `research/reskmodel-2026-12-26.md`,
`research/reskreplay-2026-12-26.md`, `research/reskleaf-2026-12-26.md`,
`research/l2sim-generic-2026-12-26.md`, `research/proof-closures-2026-12-26.md`,
`research/runtime-integration-2026-12-26.md` (33-file patch in `work-runtime2`, unbuilt,
**do not merge yet**), `research/real-elf-2026-12-26.md` (no genuine ELF; zero blocked eval
rows are ELF-only; P3.5 blocked), `research/h1-step-sound-2026-12-26.md`,
`research/docs-1803-2026-12-26.md`, `research/docs-1806-2026-12-26.md`,
`research/docs-1833-2026-12-26.md`, `research/docs-145-2026-12-26.md`,
`research/docs-1851-2026-12-26.md`, `research/docs-195-2026-12-26.md`,
`research/docs-218-2026-12-26.md`, `research/docs-248-2026-12-26.md`,
`research/docs-268-2026-12-27.md`.

---

## Abstract (draft, ~260 words)

> A verified systems language can promise that a `#[total]` program terminates and meets its
> contract, and still be satisfied by a program that runs out of stack at its first call:
> Rattle's end-to-end theorem admits a stack overflow at any function entry (`runs_out` at
> `for_frame`, `Machine.antt:59`) and treats every non-panic abort as satisfying `ensures`
> (`MayEndAs _ (aborted _) _ = Unit`, `Guarantee.antt:71`), so a `#[total]` `main` whose
> compiled frame exceeds the stack can be "correct" without making progress. We make this
> escape hatch precise at the MIR/executable boundary and specify a closure for sequential
> programs: a stack-allowance-indexed judgment whose machine semantics forbids
> stack-exhaustion outcomes; a per-function weight table tied to a certificate relation over
> the final image; and a launch-time stack-claim check that turns an infeasible environment
> into an explicit refusal. We give the full target statement, a 25-item precondition ledger,
> and a mechanized core in AnTT: an instrumented MIR machine with a one-directional
> projection, an allowance-indexed toy calculus with threshold necessity, and a
> certificate-soundness theorem for a toy ISA. The core checks at 1915 declarations in 41
> modules with 0 rejected, 0 holes, and no new axioms (2026-12-30), but M1 is not green:
> `has_res` is proved for `K_toy` over the inhabited wrapper-aware `InToyR` and only
> vacuously under legacy `InToy` (proved uninhabited); `LeafClose` closes the leaf residual
> abort hypothesis, gives concrete leaf `MIRRun`/`FairMIR`/`IsFair`/`Starts_B` and replay,
> refutes the universal `is_built`/`handshake_code` fields, and proves the fully closed leaf
> theorem `theorem1_leaf_toy_R_closed`; `ResourcesInst` builds a concrete `Resources`/`Table ℕ`
> model from the trusted construction and instantiates `Allow`/`Res`/`ResProof` at it (plus
> `P1_model`–`P3_model` (P2 per-`x`) and `rowP0_model`–`rowP3_model`; universal P2 at 8256
> is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`));
> `H1Link` adds concrete carrier semantics `AllowHolds`/`AllowPossible`/`allow_possible`,
> carrier moves, the `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`
> stack-credit link, and the `Saved`/`CtxPossible` split/rejoin invariant, proving the
> possibility-level link from `Allow modelT n` to `StackThread.used`/`B`;
> `L3Closure` refutes the universal leaf L3 records (`HypToyL3R`/`HypL3R` and `L3ModelL3R`),
> inhabits the pointed/core variants, `SequentialSubset leafProgram` and the leaf
> `MeetsClaim_φ`, and restricts `L3ModelL3R` to returned runs; `P03Concrete` proves old
> `codeP0`–`codeP3` blocked (P0 by `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3 blockers
> documented) and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with
> `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; `ResK` proves arbitrary-`K`
> `HasRes`/`Keep_BR` for every claim with `KZeroOK K` and refutes it without that side
> condition at the leaf; `H1StepMatch` proves the all-constructor `step_match_enter` wrapper
> `StepMatchPossible` and (at `fa9c8f9`) `StepBMatchPossible` for actual and stutter;
> `H1StepSound` (6 declarations, new module at `fa9c8f9` with 2, then `sw-lemmas2` 2026-12-30 adds
> `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit`, then `sw-lemmas3` adds
> `stepMatch_used_le`/`stepBMatch_used_le`) threads model-level `AllowSoundSt`
> through every live-to-live `StepMatchPossible`/`StepBMatchPossible` step (`stepMatch_AllowSoundSt`/
> `stepBMatch_AllowSoundSt`) and projects the post-step credit equation (`(n : ℕ) × (st'.used + n ≡ B)`); `L2SimHalting` gives a non-degenerate halting `L2Sim` over the
> concrete leaf run; `ResKModel`/`ResKReplay`/`ResKLeaf` add concrete-model instances,
> old-step arbitrary-`K` replay and the `K_unit` leaf replay; `L2SimBridge` proves a generic
> all-step bridge under explicit flat call-budget guards (`brMirCallsStep` only), and
> `L2SimValidR`/`L2SimValidRLeaf` port B4 to `InToyR` with a concrete leaf instance.
> Arbitrary-program `L3ModelL3R`/`HypToyL3R`, the cell-level H1
> iff/countermodel and concrete-state `AllowSound` (specific carrier state `g`) threading, old `codeP0`–`codeP3`
> inhabitants (P0–P3 threshold realizations unachieved), the flat call-budget guard derivation,
> actual-`RunB` step correspondence and compiled flat/tree simulation,
> `NotStackExhaustStep` and executable/MIR correspondence remain open. We do not yet have an
> end-to-end real-system theorem: no proved analyzer, executable checker or runtime preamble
> exists (only Python reference prototypes and a dry-run harness), and the runtime handshake
> edits are source-level and unbuilt. Heap, table,
> type, permitted panic, thread, and FFI
> channels remain; progress requires a residual-abort-free fragment. The contribution is the
> conjunction, not any ingredient: Nola/RustHalt, verified ELF assemblers,
> PCC-for-resources, and Stack-Aware CompCert each anticipate one piece.

Hedges and wording rules:

- "for sequential programs"; "we specify a closure and mechanize a core", not "we close the
  escape hatch" in the end-to-end, proved, present-tense sense.
- Conjunction framing: "To our knowledge, no prior verified-compilation framework makes a
  total-correctness contract non-vacuous against stack exhaustion by connecting a
  resource-extended judgment that forbids stack-abort outcomes to a certificate over the
  final linked image (intended to be decidable; the executable checker is future work) and
  to a checked runtime capacity handshake whose refusal is outside every contract. We give,
  to our knowledge, the first statement of this conjunction and a mechanized core of its
  proof." Do not say "first to combine" as an established result.
- Do not say: "first stack analysis", "first verified compiler", "first verified stack
  bounds", "first OS stack sizing", "no vacuous verdicts", "removes all aborts", "all vacuity
  removed", "first total correctness for a Rust-like language" (Nola/RustHalt, PACMPL 2025),
  "first to reach ELF bytes" (APLAS 2023 verified ELF assemblers; CompCertELF OOPSLA 2020),
  "first certificate for a resource bound" (Crary–Weirich POPL 2000; PCC-for-resources LADC
  2009; ACC PPDP 2005), "first verified stack model" (nominal/multi-stack CompCert POPL 2022;
  CompCertOC PLDI 2025), "first runtime stack check" (GCC `-fstack-limit-*`; Biswas et al.
  CASES 2004; Go; stacker), "first object-code stack safety" (Regehr et al. TECS 2005; AbsInt
  StackAnalyzer SAFECOMP 2014), "first vacuity work for Rust contracts" (Clouthier 2026
  preprint, specification vacuity only), "decidable checker validates" (`V` is a relation;
  no executable checker), "verified/checked handshake" (preamble is trusted and proposed),
  "certificate on final ELF bytes" (toy ISA relation; ELF certificate future work), or
  "Theorem 1 is proved" (target statement only).
- Title: use *Closing the Escape Hatch: Specifying and Mechanizing Stack-Bounded Totality*
  (or *...: A Specification and Mechanized Core*). Keep the old title only if the paper
  becomes MVP-C (real x86/ELF checker, analyzer, runtime preamble, measured `E_rt`, corpus
  evaluation).

---

## Target venue and framing (reviewer audit §(a), §(e))

Reviewer estimates for the working set as it stands (1 = strong reject, 7 = strong accept);

| Venue | Current (spec + toy core) | MVP-A: spec + core (~4 weeks) | MVP-B: core + `has_res` + `Dec` checker (~4 months) | MVP-C: full x86/ELF + runtime + eval (~18 months) |
|---|---:|---:|---:|---:|
| POPL | 1 | 2 | 4 | 6 |
| PLDI | 2 | 3 | 4 | 7 |
| OOPSLA | 2 | 3 | 5 | 7 |
| CPP | 3 | 5 | 7 | 8 |
| ITP | 3 | 5 | 6 | 8 |
| CAV | 2 | 4 | 6 | 7 |
| HATRA / Rust-verification workshop | 5 | 7 | 8 | 8 |

Near-term target: **CPP/ITP "Specification + mechanized core" (MVP-A/B)** or a Rust-verification
workshop, with every claim restricted to the specification, the 25-premise ledger, the toy
core, and the planned evaluation. Full PLDI/OOPSLA (MVP-C) only after the machine/runtime
items 9–14 and evaluation items 15–20 of reviewer audit §(e) exist. Ordered next work:
(1) rewrite claims/title/status (this revision); (2) `ResProof`/`Admitted` fix and stored
negatives (done in round 1); (3) prove `has_res`/`Keep_BR` for arbitrary `K` — `has_res` is
proved for `K_toy` over `InToyR` (`PortR.antt`) and vacuously under legacy `InToy` (proved
uninhabited by `ToyProgram.intoy_uninhabited`); the leaf hypotheses are closed in
`LeafClose.antt` (`theorem1_leaf_toy_R_closed`) and `L3Closure.antt` (`l3cLeafConcl`, with
`HypToyL3R`/`HypL3R` and `L3ModelL3R` refuted at the leaf and `LeafHypPointed`/`T1CoreR`/
`SequentialSubset leafProgram`/`MeetsClaim_φ` inhabited), with old `codeP0`–`codeP3`
`InToyR` inhabitants blocked/documented in `P03Concrete.antt` (P0 by `p0_no_codeP0`/
`p0_not_intoy_nil`; P1–P3 blockers documented; new non-empty-argument `puInToy` supplied
with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold
realizations unachieved), the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge
and compiled flat/tree simulation (`L2SimHalting.antt` 17 proves the non-degenerate halting
`l2simHalting`), `NotStackExhaustStep` and executable/MIR
correspondence still open; `ResourcesInst.antt` supplies the concrete `Resources`/`Table`
model instance (now with `P1_model`–`P3_model` (P2 per-`x`) and `rowP0_model`–`rowP3_model`;
universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); `Term` 75 at `f529373` completes the P0–P3 `RootFuel` family with `rootfuel_P2`/`p2_fuel`/`p2_rec_fd`/`run_terminates_P2`/`ends_exists_P2` at 8256), and `H1Link.antt` (34 at `f529373`, 33 at `76e1a9f`; adds `AllowSoundSt_used`) supplies concrete carrier
semantics `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, the
`AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` stack-credit link,
and the `Saved`/`CtxPossible` split/rejoin invariant, leaving the cell-level iff/countermodel
(blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in
`research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier state `g`)
threading open (`StepMatchPossible` and `StepBMatchPossible` are proved in `H1StepMatch.antt`
9 and model-level `AllowSoundSt` is threaded through both by `H1StepSound.antt` 2); (4) `Keep_B`
missing conjuncts, a `P4` with a `system_call`, and the restricted
S1 statement; (5) decide CPP/ITP vs MVP-C.

---

## Artifact status (2026-12-29; honest evidence line)

- Toy AnTT library `m1/rattle/logic/stack/` (41 modules: `Allow`, `Check`, `ConcreteT1`,
  `H1Link`, `H1StepMatch`, `H1StepSound`, `HasRes`, `InToyFix`, `KeepBE`, `L2Sim`, `L2SimBridge`, `L2SimBudget`, `L2SimHalting`, `L2SimInhabit`,
  `L2SimValidR`, `L2SimValidRLeaf`, `L3`, `L3Closure`,
  `LeafClose`, `LeafK`, `Lib`, `P03Concrete`, `PortR`, `PortR2`, `Replay`, `ResJudge`, `ResK`, `ResKLeaf`, `ResKModel`, `ResKReplay`, `ResourcesInst`,
  `StackMachine`, `Term`, `Theorem1`, `Theorem1Closed`, `Theorem1L3`, `Toy`, `ToyProgram`,
  `TableWitness`, `Vacuity`, `Witness`): **1915
  declarations admitted, 0 rejected, 0 holes** at HEAD `e54370b` (library commit `942249a` `sw-lemmas` + `sw-lemmas2` + `sw-lemmas3`; `Allow` 6, `Check` 111, `ConcreteT1` 87,
  `H1Link` 39, `H1StepMatch` 9, `H1StepSound` 6, `HasRes` 90, `InToyFix` 62, `KeepBE` 89, `L2Sim` 54,
  `L2SimBridge` 8, `L2SimBudget` 2, `L2SimHalting` 17, `L2SimInhabit` 47, `L2SimValidR` 1, `L2SimValidRLeaf` 1,
  `L3` 50, `L3Closure` 54, `LeafClose` 80, `LeafK` 26, `Lib` 0, `P03Concrete` 96, `PortR` 171,
  `PortR2` 124, `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1, `ResKModel` 14, `ResKReplay` 5,
  `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18, `Term` 75,
  `Theorem1` 16, `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92,
  `Witness` 57; sum 1915; 229
  dependency modules; history: round 0 180, round 1 220, partial round-2
  239, round 2 279, round 3 457, L3 507, L2Sim 561, Replay 640, HasRes 729, late batch 753,
  989 batch 989, 1341 batch 1341, 1465 batch 1465, LeafClose 1545, ResourcesInst 1562,
  L3Closure 1611, P03Concrete 1694, ResourcesInst +7 (17 → 24) 1701, H1Link 33 1734,
  ResourcesInst +1 (24 → 25: `P2_universal_model`) 1735, ResK 43 1778, H1StepMatch 8 +
  L2SimHalting 17 1803, H1StepMatch 9 (+`StepBMatchPossible`) + H1StepSound 6 1806,
  ResKModel 14 + ResKReplay 5 + ResKLeaf 1 + L2SimBridge 5 + L2SimValidR 1 + L2SimValidRLeaf 1
  1833, TableWitness 18 1851, LeafK 25 1876, misc2 +9 (Term 70 → 75, L3Closure 49 → 52, H1Link 33 → 34) 1885, L2SimBudget 2 (`callFitsState_brMirCallsStep`, `runB_step_match`; new module, `Lib` 40 exports + `Lib` = 41 modules; `L2SimBridge.brMirCallsStep` `pub`) 1887, unused-import trim 890 names across 29 files (0 declaration changes; 0 warnings; peak 18431.8 MB; no headroom recovered) 1887; cert-checker 168 at `71713cc`, 195 at `7826f32`, 218 at `d5b4e30`, 248 at `7a793f8`, 268 at `0034605`, 313 at `6bd11dd`, 335 at `7dedf3f`, 348 at `aa661f6`, 384 at `01c2527`, 392 at `4b4db4f`, 424 at `64e5b2a`, 708 at `393189d`, 751 at `ec4b9d5`, 773 at `4fec834`, 773 at `4d9d880`, 788 at `35842f9`, 806 at `5838c3c`, 838 at `e54370b`). No new
  `axiom`/trusted primitive; no trusted `.antt` file edited. Exact check:
  `antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src`
  (exit 0; 0 warnings; verified at library commit `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 on `0773c1c` docs on `393189d` on `2f972ab` (trim) on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605` on `66ca182` on `7a793f8` on `25465b6` on `d5b4e30` on `ed3fd28` on `7826f32` on `a908441` on `71713cc` on `d29e743`,
  docs/artifact at `e54370b`; peak process/job **18431.2 MB** at the 18.0 GB Job
  Object cap because a 16 GiB cap OOMs at this size; 2026-12-29 additions `L3Closure` +2 → 54,
  `LeafK` +1 → 26, `H1Link` +1 → 35, `Term` visibility-only `pub` marks, `P03Concrete` +13 → 96,
  `L2SimBridge` +1 → 6, visibility-only `pub` marks in `StackMachine`/`Replay`/`Check`;
  2026-12-30 `sw-lemmas` additions `L2SimBridge` +2 → 8 (`callFitsState_calls`/`callFitsState_calls_of_le`),
  `H1Link` +1 → 37 (`AllowSoundSt_credit`) → 1909; `sw-lemmas2` additions `H1Link` +1 → 38
  (`AllowSoundSt_used_credit`), `H1StepSound` +2 → 4 (`stepMatch_AllowSoundSt_credit`/
  `stepBMatch_AllowSoundSt_credit`) → 1912; `sw-lemmas3` additions `H1Link` +1 → 39 (`AllowSoundSt_calls_credit`), `H1StepSound` +2 → 6 (`stepMatch_used_le`/`stepBMatch_used_le`) → 1915; cert-checker 838/838 tests (+32 red-team round 10d, 8 finding groups fixed, +18 red-team round 10c, 4 soundness bug classes fixed); artifact
  `M1-toy-partial-1915`, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`).
- Checked in the toy: `project_step`, `project_run`/`project_run_of_runs` to a local
  `ErasedRun` (`state`/`step` shape; no fairness/goal transfer into `Keep_B`); `ResProof`
  indexed by `Admitted` with a row per admitted argument list; P0/P1/P3 universal over
  `ToyArgs` at 96 / 112 / 104, P2 per `x` at `64+(x+1)·32` plus `P2_universal` at 8256,
  unconditional `P2_threshold` (8256) and per-`x` `P2_threshold_args`; stored negatives
  `no_P0_at_64`, `no_P2_at_96`, `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`,
  `no_P2_x1_at_96`; root-credit lemmas and `used_eq`; strict `GapsOK`/`no_gaps_desc`;
  `N1_rejected`, `drop_rejected`, `target_closure`, `jump_probe_rejected_d`/`jump_probe_rejected`,
  Valid-level `jump_valid_rejected`/`jump_valid_rejected_all`, positive probed-`sub`
  `fixtValid`, toy `ToyState`/`ToyRun`/`NoCallFault`, `valid_sound` (live states only;
  faulted runs satisfy it vacuously; no `Keep_B` link) and `valid_sound_strong`/
  `valid_sound_faulted_run`. Round 3 merged `Term` (70), `Witness` (57) + `Theorem1` (13),
  the `Allow` ghost-cell pile + `Top`/`allow_split`/`allow_rejoin` (6) with split
  `d_call.spend` consumed by `ResCtx`/`step_match_enter`, and the L2 additions (`Check` 111,
  `Toy` 124). 2026-12-24 modules: `L3` (50; record-based executable-side predicates,
  handshake arithmetic `RoomA`/`RoomB`/`E_rt_A`/`E_rt_B`, spawn-free scanners, `NoResidualAbort`,
  residual ledger, `MeetsClaim_φ`, lemmas `room_A_to_B`/`room_B_to_A`/`room_equiv`/
  `main_entry_plus_8`/`main_entry_slack`/`handshake_form_b`/`side_requires`/`side_budget`/
  `no_residual_*`/`manifest_no_residual_ok`); `L2Sim` (54; absolute-page `PageGapsOK`/
  `pages_covered_abs`, `PhiAgree`, `L2Sim`, `ValidNoCallFault`,
  `l2sim_no_call_fault_to_no_stack_fault`, `valid_sound_to_no_stack_fault` conditional on
  `L2Sim`, path-level `probe_sequence_run`); `Replay` (79 → 85; extended `StackStepE`,
  `project_stepE`, `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FramesMirror`/`MIRRun`/
  `FairMIR`, `replay_step`/`replay_run`, old-step lemmas); `HasRes` (89 → 90; O2 `ToyRes`,
  O5 `theight`/`run_terminates_toy2` with no `RootFuel`, O6 `ending_toy`, O7 `has_res_toy`/
  `has_res`/`has_res_HasRes`). 989 batch: `ToyProgram` (35; concrete leaf `Program` and
  **`intoy_uninhabited : (p) (code) → InToy p code → ⊥`**), `L2SimInhabit` (47; degenerate
  `l2simCall`), `InToyFix` (60 → 62; inhabited wrapper-aware `InToyR`, `leafInToy`/
  `leafInToyTables`, `leafResProof`, `code_adm`/`ToyCodeA`/`CodeAdm`), `KeepBE` (89; toy
  invariant, per-run `replay_run_res`/`replay_has_res`/`replay_has_res_fair`, credit
  `CallFits`, `IsFair → FairMIR → FairBE` bridge, `keep_BE_false`). 1341 batch: `ConcreteT1`
  (87; concrete 4-step leaf run `leafRun`/`leafStarts`/`leafFair`/`leafRuns`,
  `leafKeepConcrete`, concrete leaf `ResProof`s and L3 fields, `T1HypR_toy`/`leafHypR_from`,
  `theorem1_leaf_toy`), `PortR` (171; `InToyR` port of the match/HasRes/fuel/ending layer,
  `has_res` for `K_toy`, concrete `leaf_keep_R`/`leaf_keep_tables_R`), `Vacuity` (92;
  `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `keepBE_leaf_false` for all `K`/`B`,
  `keepB_leaf_zero_false`, leaf `henter` empty, `HasRes` inhabited only vacuously, inhabited
  `Starts_B`/`RunB`/`FairB`/`Runs_B` and L3-record witnesses). 1465 batch: `PortR2` (124;
  `InToyR` old-only replay/`Keep_BR`/fairness/Theorem 1R wiring, `leaf_keep_toyw_R` for
  `64 ≤ B`, `witness_fails_keep_BR_leaf` for `B < 64`, `theorem1_leaf_toy_R_core` leaving only
  `NoResidualAbort K_toy leafProgram`, `theorem1_leaf_toy_R` also exposing universal
  `is_built`/`handshake_code` over `Exec`). 1545 batch: `LeafClose` (80;
  `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` via finite reachability, refutation
  of the universal `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/
  `lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`, strongest variant
  `lcIsBuiltToHandshake`), concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/
  `lcMirNoStackExhaust`, `lcLeafReplay`, and fully closed `theorem1_leaf_toy_R_closed`/
  `theorem1_leaf_toy_R_closed_keep` with no remaining hypotheses beyond `R`, `T`, `it`).
  1562 batch: `ResourcesInst` (17; concrete closed `modelW`/`model`/`modelR`/`modelResources`/
  `modelT` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`; `allowModel`/
  `allowModel_zero`; `allow_spend_model`/`allow_split_model`/`allow_rejoin_model` and ground
  96/32 moves; `res_ret_model`, `P0_model`, `leaf_keep_R_model`, `has_res_model`). 1611
  batch: `L3Closure` (49, now 52 at `f529373` with general `l3cMeetsClaim_gen` + projections; at the leaf, `HypToyL3R`/`HypL3R` refuted by the empty-preamble
  `lcBadExec` (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`), `L3ModelL3R`
  refuted via the aborting run `l3cErunAbort` (`l3cNotL3ModelL3R`), `LeafHypPointed`/`T1CoreR`
  inhabited (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`;
  universal refuted `l3cNotUniversalSequential`), `MeetsClaim_φ leafProgram zero K_toy 64
  leafExec` (`l3cMeetsClaim`), returned-run-restricted `l3cModelR_returned`/
  `l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`, and `l3cLeafConcl`/
  `l3cTheorem1_leaf_from_L3m_only`/`l3cTheorem1_l3_toy_R_leaf`/`l3cLeafFromL3_empty`). 1694
  batch: `P03Concrete` (83; concrete P0 MIR `Program` `p0Program` with exact denotation
  `pc_denotation`/`p0_enter_eq`; handled-continuation values `pc_Cfinal_bool`/`pc_Cfinal_ret0`;
  formal blockers `p0_no_codeP0`/`p0_not_intoy_nil`; new non-empty-argument `InToyR` inhabitant
  `puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3
  threshold realizations unachieved). 1701 batch: `ResourcesInst` 17 → 24 (`P1_model` all
  `B ≥ 112`; `P2_model` per-`x`, `x < 256`, `B ≥ 64 + (x + 1) * 32`; `P3_model` all `B ≥ 104`;
  `rowP0_model`–`rowP3_model` over `modelR`/`modelT`; all four P-code tables now have concrete
  `ResProof`/`ResRow` instances; report [`research/modelp-2026-12-25.md`](research/modelp-2026-12-25.md)).
  1734 batch: `H1Link` (34 at `f529373`, 33 at commit `76e1a9f`; adds `AllowSoundSt_used`: concrete carrier semantics `AllowHolds n g` on
  `modelR.Carrier`, `AllowPossible n := Possible (Allow modelT n)`, `allow_possible : (n) →
  AllowPossible n`, carrier moves `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/
  `AllowHolds_spend_upd`, credit `AllowCredit`/`AllowCredit_calls`/`AllowSound`/
  `AllowSound_zero`/`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`,
  weakening `AllowPossible_drop`/`AllowPossible_drop_model`, `Saved`/`CtxPossible` split/rejoin
  invariant `CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`CtxPossible_allow`/
  `model_ctx_nil`, `LivePossible`/`LivePossible_sound`/`MatchPossible`; `pub mod H1Link` in
  `Lib`, 27 re-exported modules, `Lib` module 28; 1734 declarations / 28 modules; report
  [`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)). 1735 batch:
  `ResourcesInst` 24 → 25 adding `P2_universal_model : (B : ℕ) → 8256 ≤ B → ResProof
  ⦃R = modelR⦄ modelT toy_w codeP2 K_toy ToyArgs B` (`= P2_universal ⦃R = modelR⦄ modelT`,
  commit `b3d0f13`), with `Toy.antt` making `P2_universal` `pub`, so universal P2 at 8256 is
  added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); no new module, no `Lib.antt`
  change, no trusted file edited; 1735 declarations / 28 modules; report
  [`research/docs-1735-2026-12-25.md`](research/docs-1735-2026-12-25.md)).
- Open/blocking: `HasRes`/`Keep_BR` for arbitrary `K` without a K-side `ensures` assumption
  (`ResK.antt` 43 proves `has_res_K`/`HasResR_K` for every claim with `KZeroOK K` and
  refutes unrestricted arbitrary-K `HasResR` at the leaf via `hasresR_leaf_K_bad_false`;
  `ResKModel` 14 adds `K_unit`/`K_toy` model instances and four `modelT` threshold negatives;
  `ResKReplay` 5 adds old-step `Keep_BE_R_old` and `replay_has_res_K_R`/`replay_has_res_fair_K_R`
  (old-step `RunBE` only; arbitrary `Keep_BE_R` stays false); `ResKLeaf` 1 adds
  `lcLeafReplay_unit` for `K_unit`;
  `Theorem1.antt` still takes it as a hypothesis); `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay
  unclosed because their universal `is_built`/`handshake_code` fields are false over arbitrary
  `Exec`; `theorem1_l3_toy_R` takes `hseq`/`L3ModelL3R`/`HypToyL3R` in general (at the leaf
  `HypToyL3R`/`HypL3R` and `L3ModelL3R` are refuted by `L3Closure`; unrestricted legacy
  `L3ModelL3` at the leaf is not refuted); legacy
  `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy` (uninhabited); old `codeP0`–`codeP3`
  have no concrete `InToyR` inhabitants (`P03Concrete` proves P0 blocked, documents P1–P3
  blockers, and supplies a new non-empty-argument `puInToy`; P0–P3 threshold realizations
  unachieved); the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge (added by
  `L2SimBridge` 5 only under explicit `FlatCallBudget`/`FlatCallBudgetIndirect` guards, with
  canonical `brMirCallsStep` and explicit side premises; guard derivation from a run hit the
  18 GiB cap and was reverted; actual-`RunB` step correspondence and all-time `CallFitsRun`
  open) and
  compiled flat/tree simulation (`l2simCall` has constant `callR` and pure-stutter
  `stutterRun`, no `Starts_B`/`Runs_B`/`FairB`; `L2SimHalting.antt` 17 adds the non-degenerate
  halting `l2simHalting` over `leafRun`/`callRun`, `l2simHaltingNoStackFault`, root-call
  `valid_phi_leaf_call_fits` and `haltingClosure`; `L2SimValidR` 1 ports B4 to `InToyR` as
  `valid_sound_to_no_stack_fault_R` and `L2SimValidRLeaf` 1 gives its concrete leaf instance; the flat half of `l2simHalting` still loops by `jmp`);
  `NotStackExhaustStep` not derivable from `InToy`/`ToyCode` alone; executable/MIR
  correspondence (`RunOf`/`Explanation` → `MIRRun`) beyond the leaf instance; the
  `valid_sound` → `Keep_B` link; general `MeetsClaim_φ`/`L3Model` unknown beyond the leaf
  `l3cMeetsClaim` and returned-run witnesses; H1 residuals now that `H1Link` (34 at `f529373`, 33 at `76e1a9f`; adds `AllowSoundSt_used`, with `AllowSoundSt_of_credit` reverted at 18431.5–18431.9 MB allocation failure)
  proves the possibility-level stack-credit link (`AllowHolds`/`AllowPossible`/`allow_possible`,
  carrier moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`,
  `Saved`/`CtxPossible` split/rejoin invariant): cell-level iff/countermodel for the old restore
  (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/
  `table_at` private; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and
  concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor
  `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and
  model-level `AllowSoundSt` is threaded through both by `H1StepSound.antt` 2; call/return
  semantics are `CtxPossible_call`/`CtxPossible_return`); `ResK.antt` 43 adds the `KZeroOK` arbitrary-K
  layer and leaf refutation, `H1StepMatch.antt` 9 the wrappers, `H1StepSound.antt` 2 the
  model-level `AllowSoundSt` threading through live-to-live steps, `L2SimHalting.antt` 17 the
  non-degenerate halting `L2Sim`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`) (the concrete `Resources`/`Table` model instance is
  constructed by `ResourcesInst`, and all four P-code tables now have concrete `ResProof`/
  `ResRow` instances at `modelT`: `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`);
  `allocate_stack`/`find_thread_local`
  per-call charges; `Valid.probe`/`ProbeOK` policy split; `Term.antt`'s old `RootFuel` unused;
  `table_exhausts` classified as `aborted table_overflow` with a concrete `leafProgramT`
  witness (`TableWitness` 18: `twStep2`, `twRun`/`twRuns`/`twEnds`, `twEndClause`), generic
  table-overflow obligations open; generic
  `Rule.Logic`/`Leads`/`Measure` rules. Runtime edits in `D:\rq1-work\runtime-handshake`,
  `D:\rq1-work\work-runtime` and fresh `D:\rq1-work\work-runtime2` (the full 33-file patch
  on `rattle-src` plus 5 comment-only markers; missing exit-125 `Prepares` case and
  `TheConstants` listing copy noted) are source-level, unbuilt/unproved, and need
  re-proof/regeneration before merge (**do not merge yet**; report
  `research/runtime-integration-2026-12-26.md`). `research/real-elf-2026-12-26.md` records
  no genuine x86-64 ELF produced (debug `antt.exe` exceeds the 12 GiB cap; zero blocked eval
  rows are ELF-only; P3.5 blocked).
- `V` is a proof relation, not a decidable boolean checker (`Valid` is a record of obligations
  over `get_elem?`; no `Dec`/`decode`/`check`). A Python 3 stdlib `rq1-stack-cert/1` checker
  prototype exists at `prototype/cert-checker/` (canonical JSON, ELF64 reader, x86-64 decoder
  subset, `V(E,C)` with corrected budget arithmetic `reserve == 4112`/`E_rt >= 16`/
  `threshold = B_root + E_rt + E_sig`, interval post-fixpoint, probe policies, 52 codes,
  reference analyzer for small fixtures; **838/838 tests pass, no skips** (round 10 + red-team round 10 + round 10b + round 10c + round 10d: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9; +15 `tests/test_redteam_round10b.py` 4 soundness bug classes fixed; + 18 `tests/test_redteam_round10c.py` 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation; + 32 `tests/test_redteam_round10d.py` 8 finding groups fixed, 3 stale expectations updated after the 2026-12-29 round 7 + red-team + round 8
  (constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32 in `tests/test_constprop_round7.py`;
  real-ELF RELRO/dynamic/symbol shapes +38 in `tests/test_round7_elf_shapes.py`; hardening
  folded const-index restore + component-wise rbp widening + manifest/CODES audit +30 in
  `tests/test_hardening_round7.py`/`tests/test_tooling.py`, red-team fixes +19+29, round 8 bitwise/not/neg/imul constprop + decoder forms + fuzz +22+21+10; E7 prep `scripts/e7_real_elf_prepare.sh`
  + `backend_forms_pie` fixture sha256 `78adf329...` +9 in `tests/test_e7_backend_forms.py`;
  combined fixture 15 certified functions mir 0..14 (incl. `const_prop_chain` @0x1680 phi 72, `bitwise_const_chain` @0x16C0 phi 72, `backend_ops_round8` @0x1780 phi 72) + 9 probes mir 15..23 (incl. `imul_overflow_probe` @0x1800→0x1811), TEXT_SPAN 0xA00, elf sha256 `ba79a5bf...`, plan sha256
  `23e5cce3...`; limits: straight-line const scope only, `.data.rel.ro` not a `ro_bytes`
  dynamic-witness source, DT_NEEDED/PT_INTERP/TEXTREL/writable+exec PT_LOAD/nonzero init-fini
  still rejected, symbol discovery needs section headers, `p_align` < 4096 uses 4096 congruence,
  no proved x86 checker, E7 real-ELF needs Linux x86_64 host), after the 2026-12-27 round 6
  (sound intra-block constant propagation, 32 new tests in `tests/test_index_constprop.py`:
  decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov
  copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py`
  single `_const_result` shared helper before the `_written_gprs` kill loop in
  `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap
  and out-of-width shifts unknown); `analyzer.py` docstring-only; 3 stale no-propagation
  expectations in `tests/test_index_constfold.py` updated to non-propagated killers (43 cases
  unchanged); no fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf
  sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/
  multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware
  shift-count masking unknown, no-base SIB never stack-folded, folded spilled-slot restores
  `unsupported_dynamic`) after the 2026-12-27 round 5
  (8 new tests — 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in
  `tests/test_tooling.py`: 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended
  const-index folds pinned, high-bit zero-extension store rejects `access_above_entry`, REX.W
  `C7 -1` disp -24/depth 56/bound 64, partial/copy writes still kill and reject
  `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack
  with escape tracking preserved while provenance index still rejects `indexed_stack_access`,
  checker.py docstring-only; fixture 12 certified functions mir 0..11 (`const_index_fold`
  @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740), TEXT_SPAN 0x800,
  elf sha256 `48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids
  0..11; limits: constants only from full-width immediate movs in straight-line blocks, any
  write kills, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative,
  folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly
  encoded far offsets) and round 4 constant-index folding (36 tests in `tests/test_index_constfold.py`: `Instr.const_imm` for
  full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in
  `_resolve_lea_accesses` with kill/clear rules, `_s64`-reduced folding of `c*scale` into exact
  stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer
  phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects
  `indexed_stack_access`; limits: full-width immediate movs only per straight-line segment, no
  copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot restores
  `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets) and the
  2026-12-27 round 3 hardening (13 tests in `tests/test_hardening_round3.py`: fixed-seed deterministic differential
  on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check
  determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent
  conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases,
  30 random large negative-disp samples, above-entry store and red-zone-with-call rejects;
  CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte
  determinism across two emits for both policies and single-byte raw tamper detection for
  cert/manifest/ELF; `certcheck/` untouched, no bugs found), the 2026-12-27 round 2
  (P2 window transient call dip, `0F AE E8/F0/F8` fences + `0F AE /7` clflush, 12-function ELF
  fixture + probes mir 12..18, 22 tests in `tests/test_forms_round2.py`) and widening/forms
  round (bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`, indexed operand metadata
  with `indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle end-to-end fixtures, 45
  tests in `tests/test_widen_and_forms.py`) and tooling round
  (strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job`
  analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar, `emit_cli
  emit|verify|verify-manifest`, 20 tests in `tests/test_tooling.py`, deterministic byte-built
  x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`, 16384 B, sha256
  `48819adf...`, 12 certified functions mir 0..11 + probes mir 12..18, text span 0x800, plan
  `bc978e60...`, 12 remaining real-Rattle-ELF rejection points) and the 2026-12-26 hardening:
  decoder forms, P2 window in claim/explicit, dynamic-edge tests, synthesized realistic
  PIE/backend-shaped ELF fixtures, Rattle frame shape (`LeaStackAddr`, non-VEX
  `movaps`/`movapd`, above-entry callee-saved frame saves protecting return slot `[0,8)`,
  matched `mov rsp,reg` restores, analyzer rbp intervals), analyzer intra-function
  jump-table CFG edges for resolved `jmp [rip+slot]` read-only slots, explicit probe
  witnesses for matched restore drops >= 4096, 64-bit `mov GPR,rsp` copy origins, spilled
  stack-pointer restore provenance with exact static rsp drift, targeted rbp fallbacks,
  cross-base spilled restore slots canonicalized via the tracked in-block rbp-rsp gap and
  exact static rsp drift, `LeaStackAddr`-derived stack access resolution ([reg+k] accesses
  mapped to stack depth with rsp drift tracking; overwrite/branch/call/rbp-write ends
  provenance; rbp Top rejects fp_unknown), 64-bit `mov GPR,rbp` copy origins, and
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
  pop); 2026-12-27 widening/forms round: bounded threshold widening `WIDEN_AFTER = 64`
  ladder to `MAX_PHI`, per-component snapping, phase-2 post-fixpoint unchanged, stable-depth
  loops accepted and growing loops rejected; `shld`/`shrd` (`0F A4/A5/AC/AD`), `movbe`
  (`0F 38 F0/F1`), `crc32` (`F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`); indexed operand
  metadata (`index_reg`/`scale`/`sib_base_reg`; `base_reg`/`mem_kind` shape preserved),
  shared-resolver reject codes `indexed_stack_access`/`stack_ptr_escape` (52 codes); `enter`/`ret
  imm16` still `unsupported_instr` with exact reasons; Rattle end-to-end fixtures; 45 new
  tests in `tests/test_widen_and_forms.py`; `tests/test_certcheck.py` unchanged (424 tests after
  round 6) — a behavioral reference model with known
  gaps (`enter` (C8) and `ret imm16` rejected, privileged/runtime forms rejected, non-constant indexed stack-derived accesses rejected `indexed_stack_access` (constant-index folding for full-width immediate movs in round 4), post-escape non-stack reads rejected `stack_ptr_escape` (straight-line-segment scoped), non-exact/unknown pointer arithmetic, drift through unknown
  writes, no proved
  x86 checker), not the proved checker.
- Other prototypes/artifact: `prototype/budget/` 27/27 tests (Python stdlib P0 prototype, not
  P0); `prototype/manifest/` sample output only (toy manifest generator); `prototype/eval/`
  dry-run E1'–E12' harness (125 rows: 69 pass, 0 fail, 56 blocked; deterministic manifest;
  parses captured 753/15 log; never invokes `antt`; harness-shape checks only, not paper
  results); `artifact/` package skeleton (commit `9cc291f`; refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`): `verify.py`, `reproduce.ps1`, `manifest.json`, `checksums.sha256`,
  `verify-output.txt`, README; never invokes `antt`; not the P3.5 generated manifest and not paper results). No proved analyzer, real x86-64 ELF
  checker, codegen pipeline, executable evaluation or runtime preamble exists. No paper
  evaluation has been run; all numbers in the evaluation plan are planning envelopes.

---

## §1 Introduction

- The attractive claim: a verified executable with `total`/`never_panics`; read "no panics"
  without caveats. State the purity/`Assumptions` restriction here (R1-12): `K.total = some A`
  with `usual_assumptions` excludes I/O; the total fragment is pure-only, `never_panics`
  covers I/O programs.
- The hole, quoted: `THREAT_MODEL.md:15` and `THREAT_MODEL_DETAILS.md:21–27`;
  `Guarantee.antt:59–72` (`MayEndAs _ (aborted _) _ = Unit {μ}` at `:71`),
  `Machine.antt:57–64` (`runs_out` has four stack sites: `for_frame`, `for_scope`,
  `allocate_stack`, `find_thread_local`, plus `for_tables → table_overflow`),
  `Limit.antt:44–54` (cannot ban stack), `Fold.antt:68,83–87` (catch-all allows stack/table/
  type). Note `total` quantifies `Terminates` over fair `Meets` runs and has no existence
  claim (`Guarantee.antt:127–128`; `Fairness.antt:95–100`).
- The formal witness (preview): `main` returns `0` in MIR, its compiled frame exceeds the
  stack; at the MIR layer `MayEndAs _ (aborted _) _ = Unit` makes `ensures status = 0` hold;
  at the executable layer `KeepsClaim` sees only an overflow (`overflowed`; `trap_for` maps
  every non-user MIR abort to `Runtime::Overflow`, `statement.rt:654–662`), which is not
  `exited`, so `ensures` is not demanded (first-actions §2; do not mix the two layers).
- Why this is not fixed by safety: the guarantee concerns safety of returns; termination
  includes aborting halts; nothing forces one completed run. Formal distinction: partial
  correctness of returns, halting, and progress. A `StackFault` is terminal in the
  instrumented machine; an explicit `abort stack_overflow` is a halted outcome.
- Why other verifier statements do not already close it (short pointer to §8; do not
  overclaim). Closest prior work is already strong on individual pieces: Quantitative CompCert
  (PLDI 2014) proves source-inferred stack bounds through to x86 assembly with finite-stack
  semantics; Stack-Aware CompCert (POPL 2019), nominal/multi-stack CompCert (POPL 2022), and
  CompCertOC (PLDI 2025) give mature finite/multi-stack machine models; verified ELF
  assemblers (Wu et al., APLAS 2023) reach relocatable ELF objects for x86-32/64 and RISC-V,
  and CompCertELF (OOPSLA 2020) reaches a subset of ELF; CakeML's space-cost semantics
  (OOPSLA 2020; flat reachability measure IFL 2021) rules out OOM/stack exits from
  per-program bounds at machine code; CerCo predicts stack cost for 8051 object code;
  Atmosphere (KISV 2023/SOSP 2025) computes per-entry stack bounds and sizes CPU stacks at
  boot, with trusted analysis and boot. Total correctness for Rust exists as a semantic result:
  Nola/RustHalt (Matsushita and Tsukada, PACMPL 2025) is "the first semantic and mechanized
  foundation for total correctness verification of Rust programs" — with no resource bound.
  Certificates for resource bounds are prior art: Crary–Weirich (POPL 2000), Loidl et al.
  (LADC 2009, consumer-checked JVM heap certificate), Hermenegildo et al. (PPDP 2005);
  Regehr et al. (TECS 2005) and Kästner–Ferdinand/AbsInt StackAnalyzer (SAFECOMP 2014) give
  trusted absolute object-code stack bounds; GCC `-fstack-limit-*`, Biswas et al. (CASES
  2004), Go, and `stacker`/`psm` already check or grow stacks at runtime. The delta is the
  *conjunction*: a contract logic that forbids stack aborts as outcomes, a weight table bound
  to a certificate over the **final linked image** (binding, not ELF reach), and a checked
  runtime handshake whose refusal is outside `main`'s contract. `related-work-notes.md` and
  `research/related-work-expansion-2026-12-22.md` hold the capability tables and exact
  wording.
- Contribution bullets (reviewer audit D.4; no "we prove", no "prototype", no "end-to-end"):
  1. Diagnosis and formal witness of the escape hatch at the MIR/executable boundary
     (two-layer witness; current guarantee is a safety statement about returns).
  2. The specification: `Keep^B_K` and `⊢_res^w p : K@B`, the `Allow` index discipline, and
     the 25-item precondition ledger E1–E25, with every premise named.
  3. The certificate architecture: untrusted analyzer, small checker relation `V(φ, E, π, ρ)`,
     `IsBuiltFrom_φ`, `TableAgree(φ, w, p)`, `Cover(ρ, crates)` — definitions and proof plan;
     mountain of toy ISA only, executable checker future work.
  4. The runtime-handshake design: effective claimed room after `claim_stack` compared
     against `B_root + E_rt + E_sig` before `main`, refusal `exit_group(H_fail)` outside every
     contract; `E_rt` algebra and defaults are `[check]`/proposed.
  5. The mechanized core in AnTT (1915 declarations in 41 modules, 0 rejected, 0 holes, no
     new axioms; M1 not green: `has_res` proved for `K_toy` over `InToyR` and vacuously under
     legacy `InToy` (proved uninhabited), `LeafClose` closes the leaf `NoResidualAbort`,
     supplies concrete leaf `MIRRun`/`FairMIR`/`IsFair`/`Starts_B` and `lcLeafReplay`,
     refutes the universal `is_built`/`handshake_code` fields, and proves the fully closed
     `theorem1_leaf_toy_R_closed`/`_closed_keep`; `ResourcesInst` constructs concrete
     `modelR`/`modelT` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and
     instantiates `Allow`/`Res`/`ResProof`/`Keep_BR`/`HasRes` at it (plus `P1_model`–`P3_model`
     (P2 per-`x`) and `rowP0_model`–`rowP3_model`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); `Term` 75 at `f529373` completes the P0–P3 `RootFuel` family with `rootfuel_P2`/`p2_fuel`/`p2_rec_fd`/`run_terminates_P2`/`ends_exists_P2` at 8256); `H1Link` (34 at `f529373`, 33 at `76e1a9f`; adds `AllowSoundSt_used`, with `AllowSoundSt_of_credit` reverted at 18431.5–18431.9 MB allocation failure) adds concrete carrier
     semantics `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, the
     `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` stack-credit
     link and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level
     link from `Allow modelT n` to `StackThread.used`/`B`; `L3Closure` (52 at `f529373`; 49 at `aaabd75`; adds `l3cMeetsClaim_gen` + projections) refutes
     `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf and inhabits `LeafHypPointed`/`T1CoreR`/
     `SequentialSubset leafProgram`/`MeetsClaim_φ` at the leaf with returned-run-restricted
     witnesses; `P03Concrete` proves old `codeP0`–`codeP3` blocked (P0 by `p0_no_codeP0`/
     `p0_not_intoy_nil`; P1–P3 blockers documented) and supplies a new non-empty-argument
     `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/
     `puHasRes`; arbitrary-`K` `HasRes`/`Keep_BR`, arbitrary-program `L3ModelL3R`/`HypToyL3R`
     (unrestricted legacy `L3ModelL3` at the leaf not refuted), the cell-level H1
     iff/countermodel (blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact
     needed trusted lemma in `research/h1-link-2026-12-25.md`) and the reverted
     `step_match_enter` wrapper theorem (`StepMatchPossible` hit kernel `ResourceLimit` at 18
     and 20 GiB), old `codeP0`–`codeP3` inhabitants
     (P0–P3 threshold realizations unachieved),
     non-degenerate `L2Sim`, `NotStackExhaustStep` and executable/MIR correspondence remain
     open) and the planned evaluation E1'–E12' (no paper results; only a
     dry-run harness at `prototype/eval/`).
- Preview of the target answer (not a proved theorem): for sequential, statically laid-out
  programs in the declared fragment (no reachable `spawn`; see §6 for the step-repertoire
  restriction or added inert constructors) with `NoResidualAbort(K,p)`, `K.total = some A`,
  and a feasible environment (effective claimed room after `claim_stack` `≥ B + E_rt + E_sig`,
  memory premise E7, fair non-killed run, handshake ok), every fair non-killed run cannot
  stack-abort and ends `exited` with `ensures`; a completed run exists (E16). Without the
  residual-abort guard the target gives stack safety only. This is Specification S1, not a
  proved result.

---

## §2 Vacuity today

- Rattle architecture in one paragraph: contracts on MIR, `IsVerified`
  (`logic/guarantees/src/Verified.antt:50`) / `IsCorrect` (`Guarantee.antt:116–133`),
  `IsBuiltFrom` (`compiler/backend/codegen/specs/Program.antt:78–88`), `MeetsClaim`
  (`DETAILS.md §From a contract to the process`; exact ranges `Claim.antt:52–57` for
  `KeepsClaim`, `:59–97` `RunsWell`, `:102–116` `MeetsClaim`).
- Define `MayEndAs` outcomes; show `Unit` for `aborted _` (`Guarantee.antt:71`); show
  `total` quantifies `Terminates` (every fair run halts). `Limit.DoesOnly` (no stack),
  `Fold.MayAbort/Allows` (no stack ban), `Machine.runs_out` sites. Note `Find_thread_local`
  is a `Machine.runs_out` stack site, but this backend does not allocate on first use: `main`
  reads the static copy with `r14 = 0` (`thread.rt:155–156`), and a spawned thread's copy is
  in its region's `locals_size` at thread start (`thread.rt:349–369,405–418`) — charge TLS
  to `locals_size`/thread startup, not `φ(f)` (source verification D2).
- State Proposition (current guarantee is satisfiable by immediate overflow): formal object,
  assumptions, proof 5 lines. Include the MIR-level abstract version and the surface witness
  (large local array/recursive variant, source syntax `[check]` until compiled; exact syntax
  in `witness-notes.md`). Note 5 MB local from `THREAT_MODEL_DETAILS.md:23`, `variants.sh`
  heap witness `from_elem(0u8, !0)` and `out_of_memory` (`alloc.rt:51–57`), largest committed
  local literal is 8 KiB (`witness-notes.md`).
- Safety vs progress corollary: the old verdict is still a safety verdict (no UB before
  abort if MIR faults excluded); what is missing is progress. Example consequences: wrong
  algorithm, a solver that never outputs, a library whose proof is "vacuous on overflow".
- Table of all five abort kinds and which are admitted by `ensures`/limits: `user_abort`
  (panic allowed only if `may_panic`), `stack_overflow` (always), `heap_overflow` (limit can
  ban), `table_overflow` (always, generic code), `type_overflow` (always, layout). All
  non-user aborts compile to the same `Runtime::Overflow` trap (`statement.rt:654–662`), so
  the abort kind can only be read from the MIR `Explanation`/`has_cause`, never from wait
  status/`SIGTRAP`. This table is the residual map and explains D1.

---

## §3 Resource-bounded claims and logic

- Instrumented machine `Runs_B` (frames + weight `w(f)`), `StackFault`, relation to trusted
  `Machine`; the four stack-exhaust sites are treated as covered by weight; `for_tables`
  left as residual (decision D1). **Open step-repertoire gap (R1-03):** `StackStep` has seven
  constructors (`chooses`, `reserves`, `calls`, `calls_fault`, `returns`, `halts`,
  `table_exhausts`) and omits MIR `StepBy.performs`, `calls_platform`, `violates`,
  `cleans_up`, `allocate_stack`, `find_thread_local`; `reserves`/`d_reserve` accept any
  `Room` including `for_scope`/`for_tables`; a program with a `system_call` has no decorated
  step, making `Keep_B` vacuous, and clause 1 ("same system calls") is unstatable. Either add
  inert constructors plus a `lift_step` lemma and a P4 with a `system_call`, or restrict the
  paper's `p` grammar explicitly (no `on_world`/`system_call`/`allocate_stack`/
  `find_thread_local`/`cleans_up`) and remove clause 1.
- `Keep^B_K` definition (first-actions §3.2 / design-decisions): includes `NoStackFault`,
  `NoStackAbort`, `Effects(r) ⊆ Allowed(K)`, `MayEndAs`, `NonKilledFairHalts` for
  `K.total = some A`, and partial-claim `ensures`; handling of killed runs and fair-run
  existence. **Artifact gap (R2-04):** toy `Keep_B` omits `Effects`/`Allowed` and the
  partial-claim `ensures` clause, and `FairB` is a custom token, not `IsFair` (no
  `to_writes`/`Settles`); add the missing conjuncts and prove `FairB → IsFair` (R2-08).
- `⊢_res^w p : K@B` judgment: symbolic in weight table `w`, closed arithmetic side conditions
  `Side(w, B, params)`, instantiation at `φ` (decision D5) — the key to optimization
  independence. **Corrections:** `Side(w,B,params)` is a ∀-input formula and a constraint on
  `w`, not closed arithmetic until instantiated at concrete `φ` under `requires`; there is
  no `Side` record and no symbolic theorem yet (`P0_sym`/`P2_sym` missing; R1-07, R2-15).
  `ResProof` carries no old `Logic` derivation, no `Rule.Logic` instance; `L1.toLogic` is
  assumed; make `ResProof` carry the old `⊢` derivation (or a `Claim`/`Fold` component) and
  prove `L1.toLogic` (R1-14). The round-1 `ResProof` is indexed by
  `Admitted : List Value → Type 0` and stores `row : (args) → Admitted args → ResRow`, with
  pointwise `entry_need` (the old arbitrary-`args` defect is gone); `ResRow.need` is only an
  upper bound, callee derivations are inline in `d_call`, and the design's
  `ResRow.need : List Value → ℕ` shape is `[check]` (H5). `L3.antt` defines a toy `Side`
  record (`admitted : Requires x`, `main_fits : w zero ≤ B`) with `side_requires`/
  `side_budget`, but no symbolic theorem.
- Ghost allowance `Allow(n)` (decision D4): definition `Allow T n = each_below n (λ i.
  variable T i whole zero)` (a pile of `n` whole cells); call rule `n ≥ w(g)`, callee gets
  `n − w(g)`, return restores, recursion closed by `Measure` (future). **Honest status
  (R2-02 / H1):** round 3 merged the ghost-cell pile (`Allow` 6: `Allow`, `drop_cells`,
  `allow_spend`, `Top`, `allow_split`, `allow_rejoin`); `allow_spend` weakens the pile
  structurally without `Ghost.change`, the old restore term is not derivable, and
  `d_call.spend` (split form) is consumed by `step_match_enter`/`ResCtx`. `ResourcesInst.antt`
  (24) now constructs a concrete semantic `Resources`/`Table` model instance from trusted
  `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`: closed `modelR : Resources` and
  `modelT : Table ℕ`, `allowModel`/`allowModel_zero`, `allow_spend_model`/`allow_split_model`/
  `allow_rejoin_model`, ground 96/32 moves, `res_ret_model`, `P0_model`–`P3_model` (P2
  per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model` and `has_res_model`. `H1Link.antt`
  (33, `76e1a9f`) adds concrete carrier semantics `AllowHolds n g` on `modelR.Carrier`,
  `AllowPossible`/`allow_possible`, carrier moves `AllowHolds_drop`/`AllowHolds_rejoin`/
  `AllowHolds_split_upd`/`AllowHolds_spend_upd`, credit `AllowCredit_calls`/`AllowSound`/
  `AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`, and the `Saved`/`CtxPossible`
  split/rejoin invariant, proving the possibility-level stack-credit link from `Allow modelT n`
  to `StackThread.used`/`B`. Remaining H1 caveats: the cell-level iff/countermodel for the old
  restore is blocked because `RattleSep.Proofs.Model` exports only `build_model` (carrier
  cells/`holds`/`table_at` private; exact needed trusted lemma in
  `research/h1-link-2026-12-25.md`), and the all-constructor `step_match_enter` wrapper
  theorem was reverted (`StepMatchPossible` hit kernel `ResourceLimit` unfolding `each_below`
  at 18 and 20 GiB; call/return semantics are `CtxPossible_call`/`CtxPossible_return`); the
  model is the trusted generic model, not a bespoke interpretation of the toy's allowance
  cells, and universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`).
  Why not a constant
  numeral and why not linear credit/`Cost` (`Cost = Measure → Measure`, futex
  `credit : ℕ → Assertion`).
- Function contracts: closed parameter-dependent budget where expressible, otherwise
  allowance-indexed clause; generic/trait propagation (E10' preview).
- Canonical budget syntax (P0 dependency): closed arithmetic, named parameters, weight
  symbols; no tactics; checked `ℕ` arithmetic (AnTT 32-bit wrap history). P0 is an external
  dependency; the concrete format is `[check]` against `p0-budget-interface.md`.
- Loops (R2-03): `Res` is inductive over finite trees; P1 is three syntactic unrollings; P2
  is structural recursion on `x`; there is no `Leading.Leads`, `ResLeads`, or `α : ℕ →
  Measure`, and `d_choose` at arity `ω` would need a choice for every `ℕ`. Scope the paper to
  bounded loops/structural recursion unless `Leads` is added; do not claim loops are handled.
- Abort rules (R2-07): `Res` has no `d_abort`; `⊢_res` cannot type `may_panic = true`.
  `NoResidualAbort(K,p)` is defined in `L3.antt` (`AbortEnds`/`Admits`) with
  `no_residual_{heap,table,type,user}` proved, and closed at the leaf
  (`LeafClose.lcLeafNoResidual : NoResidualAbort K_toy leafProgram`); add `d_abort` guarded by
  `K.may_panic` for permitted panic.
- What `⊢_res` does and doesn't say: stack only; no heap, tables, types, threads; partial
  claims do not gain existence; `NoResidualAbort` is needed for progress.

---

## §4 Split accounting

- Certificate format (first-actions §4.1; proof-obligations §3): per-PC entry-relative
  stack-offset **interval** `[lo(pc), hi(pc)]` (bytes below entry `rsp`; interval hull at
  joins, singleton where exact `rsp` is required at return/call entry), dynamic adjustments
  only path-bounded, call-site target sets `ρ` (dyn/fn-ptr/generic-witness closure),
  probe obligations, optional fields for TLS/scope allocations. The toy `Cert` uses
  `φ : FunctionId → ℕ`, `δ : FunctionId → ℕ → Option ℕ` (single displacement), `probes`,
  `targets` and does not model `[rsp±disp]` accesses or interval joins.
- **`φ(f)` definition (fixes the contradiction; R1-10).** `φ(f)` is the local maximum
  excursion of `f`'s own frame including all accessed/touched offsets (from `lo` and the
  access bounds), including the 8-byte return-address slot at call sites — **not**
  `max hi(pc)` of an interval alone without access bounds (`proof-obligations.md:94`;
  `first-actions.md:394–396`). Formally, `φ(f) = max { hi(pc) over reachable pc,
  access_end(pc) over `[rsp±disp]`/red-zone accesses and `touch k` offsets, return-slot
  contribution }` under the canonical entry/alignment convention `[check]`. The toy
  `Valid.frame` checks `touch k ⇒ d + k + 8 ≤ φ(f)`; real `L2.abi` must add alignment to
  `δ`/`Valid` (R1-11) and model `[rsp+disp]` accesses. At an indirect site, `φ(g)` is
  `max_{g∈ρ(site)} φ(g)`.
- Analyzer untrusted; runs on final ELF; works across the repo's optimization levels (`Dev`,
  `-O3`, `--baseline`, `--whole-program`) by construction `[check]` once it exists.
- Small checker relation `V(φ, E, π, ρ)` (R1-04): **currently a proof relation/proof-obligation
  record over a toy ISA, not an executable checker.** `Cert` is function-valued (`φ`, `δ`,
  `probes`, `targets` as total functions), `Valid` is a record of propositions over
  `get_elem?`; there is no finite `Cert` list, no `decode : Bytes → Option Cert`, no
  `check : Cert → Bool`, no `Dec (Valid …)`. `N1_rejected` is `¬ Valid`, not a checker
  returning false; `fixtValid` is a proof fixture, not a checker run. Future work: define a
  finite certificate, decoder, boolean check, and prove `check c = true ↔ Valid c`. A Python 3
  stdlib `rq1-stack-cert/1` reference checker exists at `prototype/cert-checker/` (canonical
  JSON, ELF64 reader, x86-64 decoder subset, `V(E,C)` with corrected budget arithmetic,
  interval post-fixpoint, probe policies, 52 codes, analyzer for small fixtures; 838/838
  tests (round 10 + red-team round 10 + round 10b + round 10c + round 10d: 43 + 22 + 15 + 18 + 32 new tests, 9 + 4 + 4 soundness bug classes + 8 finding groups fixed); 2026-12-27 round 6: sound intra-block constant propagation, 32 new tests in
  `tests/test_index_constprop.py` — decode additive `const_op`/`const_src`/`const_width`/
  `const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm,
  inc/dec, shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the
  `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit
  zero-extend, overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py`
  docstring-only; 3 stale no-propagation expectations in `tests/test_index_constfold.py`
  updated to non-propagated killers (43 cases unchanged); no fixture changes (12 certified
  functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`);
  limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom
  propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never
  stack-folded, folded spilled-slot restores `unsupported_dynamic`; 2026-12-27 round 5: 8 new tests — 7 in `tests/test_index_constfold.py`
  `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`: 32-bit `B8`/`C7`
  zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit zero-extension
  store rejects `access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy
  writes kill and reject `indexed_stack_access`, no-base SIB constant/no-provenance index stays
  ordinary non-stack with escape tracking preserved while provenance index still rejects
  `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11
  (`const_index_fold` @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740),
  TEXT_SPAN 0x800, elf sha256 `48819adf...`, plan `bc978e60...`,
  `tests/test_hardening_round3.py` manifest ids 0..11; limits: constants only from full-width
  immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation,
  no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`,
  far offsets >= 2^63 like directly encoded far offsets; round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py`
  (`Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state
  in `_resolve_lea_accesses` with kill/clear rules, `_s64`-reduced folding of `c*scale` into
  exact stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and
  analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still
  rejects `indexed_stack_access`; limits: full-width immediate movs only per straight-line
  segment, no copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot
  restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets);
  round 2: P2 window transient call dip, `0F AE E8/F0/F8` fences + `0F AE /7`
  clflush, 12-function ELF fixture + probes mir 12..18, 22 tests in `tests/test_forms_round2.py`;
  2026-12-27 widening/forms round: bounded threshold widening, `shld`/`shrd`/`movbe`/`crc32`,
  indexed operand metadata with `indexed_stack_access`/`stack_ptr_escape` reject codes, Rattle
  end-to-end fixtures, 45 tests in `tests/test_widen_and_forms.py`; 2026-12-27 tooling round: strict `rq1-stack-cert-job/1` job parser, P2/P3 policy
  wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1`
  sidecar, `emit_cli emit|verify|verify-manifest`, 20 tests in `tests/test_tooling.py`,
  deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`
  (16384 B, sha256 `48819adf...`, 12 certified functions mir 0..11 + probes 12..18, text span 0x800, 12 remaining real-Rattle-ELF rejection points); hardened
  2026-12-26 with Rattle frame shape, analyzer jump-table CFG edges, explicit
  probes, spilled restore provenance, cross-base slots, `LeaStackAddr` accesses, `mov GPR,rbp`
  origins, provenance-preserving pointer arithmetic, rbp-Top gap fallback for rbp-based
  accesses/restores/spilled slots, neutral integer codegen forms, explicit `Leave` (C9)
  semantics, RIP-relative/absolute non-branch memory metadata, and push/pop r/m64 memory forms)
  — a reference model only,
  with known gaps (`enter`/`ret imm16` and privileged/runtime forms rejected, indexed stack-derived accesses rejected `indexed_stack_access`, post-escape non-stack reads rejected `stack_ptr_escape` (straight-line-segment scoped; non-indexed `push qword [reg]` through provenance still Neutral; storing rsp/rbp itself is not escape), non-exact/unknown pointer arithmetic,
  drift through unknown writes, no proved x86 checker),
  not the proved checker and does not discharge `L2.decode`/`V_sound`.
  Design inputs: image bytes, certificate, `φ` table; never analyzer logs or source; source
  proof in L2 (new `rattle/compiler/backend/refinement/stack/` `[proposed]`). Rejects
  malformed/absent/probe-less certificates (toy `N1`).
- `IsBuiltFrom_φ` definition; `TableAgree(φ, w, p)`; `Cover(ρ, crates)`; existing
  `IsBuiltFrom` record unchanged (`meets`/`is_compiled` trusted; no edit to `Program.antt`);
  new relation composes. **Artifact gap (R1-05):** `TableAgree`, `Cover`, and `IsBuiltFrom_φ`
  are toy records in `L3.antt`; `ConcreteT1`/`PortR2`/`LeafClose` give concrete leaf instances
  (`leafExec`, `leafHandshakeCode`, `leafBuilt`, `leafInput`, `leafErun`, `lcMirRun`,
  `lcFairMIR`, `lcFairRun`, `lcStartsB`) and `Vacuity` gives inhabited witness records, but
  no real `Program`/ELF/run inhabitant exists, premise (ii) of Theorem 1 is a placeholder for
  real code, and there is no `L2.agree`/`Cover(ρ,crates)`.
  Define all three, prove `L2.agree` and the reachability/domain cover; canonical
  serialization (P0) covers domains.
- ELF endpoint note (T2): verified ELF assemblers (APLAS 2023) reach relocatable ELF objects
  for x86-32/64 and RISC-V, though the pretty-printer connection to Stack-Aware CompCert is
  not fully verified; CompCertELF (OOPSLA 2020) covers a subset of x86-32 ELF. "Final ELF
  bytes" is not a differentiator; the delta is the certificate and the bound over the final
  linked image. Cite them in §4 and §8.
- Trust story (R3-07): checker source planned proved in Rattle/AnTT, but the checker binary
  used at build time is in the same trusted-bootstrap category as the compiler binary
  (`THREAT_MODEL.md` trusted base); the runtime preamble is trusted code; say so in §8. The
  certificate is over file bytes while the executed image includes kernel relocations/IFUNC;
  add a relocation classification, a base-invariance lemma, and `NoCodeRelocs(E)` to `V`
  `[check]`.
- Why per-PC invariants rather than `S(f) = F(f) + max S(g)` (tail calls, red zone, outgoing
  argument areas, dynamic adjustments, indirect targets; the formula is intuition only).

---

## §5 Machine-model deltas

- The target: x86-64-v3 + Linux 6.18 model `CLAIM.md`; what is already assumed vs new.
- Already-known relevant assumptions (with anchors): L11 vDSO (`Settings.usual.vdsoStack` is
  256 in the model; compiler assumes 4088 for the real vDSO, `DETAILS.md:46`; `CLAIM.md:258`),
  L12 handler stacks not strictly checked (`CLAIM.md:261`), L13 stack within limit at start
  (`CLAIM.md:264`; `:262` is the L13 header — source verification D6), L18 growth/pagingError
  (`CLAIM.md:280`), L20 program duties (`282–290`), U7 outside process can change stack limit
  (`CLAIM.md:200`), fairness (`299–314`), launch resources (`THREAT_MODEL.md:38`;
  `DETAILS.md:58–59`).
- **The runtime already implements a stack claim** (`runtime-notes.md`): `run_program` reads
  `getrlimit(RLIMIT_STACK)`, caps by memory/swap, probes the stack via `rt_sigprocmask(3,
  rbx, 0, 8)` in `claim_stack` (halving on refusal), sets `r15 = claimed_bottom + reserve`
  (`reserve = 4112`), and calls `main` through a thunk that checks `rsp` against `r15`;
  codegen prologues/routine calls also check `r15`. The paper's handshake therefore extends
  an existing protocol: add `main_stack_budget`/`main_runtime_reserve` to `RuntimeConfig`
  (proposed fields), compare the **effective claimed room after `claim_stack`** against
  `B + E_rt + E_sig` (`E_sig = 0` when no handlers are subscribed), and redirect the failure
  path from the current `Runtime::Overflow` breakpoint to `exit_group(H_fail)` before
  `main`. Both syscalls are already emitted/permitted (`IsAlwaysNeeded` includes `sysinfo`,
  `getrlimit`, `exit_group`, `rt_sigprocmask` arg0=3, `rt_sigaction`; `DETAILS.md:66`). No
  `mmap` switch for `main`.
- **`E_rt` algebra (fixes double count/entry bytes; source verification D1, R3-03).** Let
  `S0` = `rsp` at the handshake point (before `Call main`, unchanged through `claim_stack`);
  `C` = `rbx` after `claim_stack` (claimed bottom page + 4096); `r15 = C + reserve`;
  `S_main = S0 − 16` at verified `main` entry (`Call main` pushes 8; the thunk's
  `Sub rsp,8` subtracts 8). Probe: `C + reserve + 16 ≤ S0`; room above `r15`: `S0 − r15`;
  room at `main` entry: `S_main − r15 = S0 − C − reserve − 16`. Two equivalent correct forms:
  - **Option A** (`room := S0 − r15`, budget measured at verified `main` entry):
    `S0 − r15 ≥ B_root + ENTRY_BYTES (16) + E_sig`.
  - **Option B** (`room := S0 − C`, claimed span): `S0 − C ≥ B_root + reserve (4112) +
    ENTRY_BYTES (16) + E_sig`.
  These are equivalent because `S0 − r15 = S0 − C − reserve`. The current text uses
  `S0 − r15` **and** `E_rt = reserve + 16`, double-counting `reserve`; `ENTRY_BYTES = 16`
  already includes the thunk's 8 and the call return address (do not add 8 separately). The
  handshake must run before `run_main` (which overwrites `r13`/`r15` and consumes the entry
  bytes). `E_rt` is currently asserted from constants (thunk 8, `reserve` 4112,
  `ENTRY_BYTES` 16, `BYTES_ABOVE_PATH` 9216); `BYTES_ABOVE_PATH` is initial-stack slack
  **above** verified `main` entry and is a category error in a below-entry threshold — drop
  it from `E_rt` and measure `entry_main_rsp − r15` with `StartAll`/`make_tables`/clock on/off
  to define `E_rt` as measured max + margin `[check]`. `StartAll`/`make_tables`/
  `fill_in_pointers`/`rt_sigaction` frames are unknown; constructors/`init_array`/TLS init
  (`E_ctor`/`E_tls`) are not in `E_rt` (R3-14). Default budget must be
  `B_root = rlimit − E_rt − E_sig` (or 8 MiB − 64 KiB), not `B = 8 MiB` plus `E_rt`, which
  cannot fit a default 8 MiB `RLIMIT_STACK` (R3-03); `B_root` is not the rlimit. Record
  whether checks use saturating/checked arithmetic and the build-time well-formedness
  `B_root + E_rt + E_sig < 2^64` (R3-08).
- **Limit vs memory (R3-01).** The handshake checks the stack limit/claimed span (via
  `getrlimit` + `claim_stack` probe), not memory availability: `pick_most` uses total
  memory+swap (`r14 = total memory + total swap`), `claim_stack` probes one page at the
  lowest claimed page and halves on refusal. Under overcommit, cgroup memory limits, or
  pressure, later touches can be OOM-killed or fail; E7 (RLIMIT_AS/commit/RAM+swap allow
  memory covering `B` bytes) is an environment premise, not checked by the handshake. State
  this in the abstract/§5; either add a free-memory/cgroup check (breaks `new_syscalls: []`)
  or weaken the claim. `Handshake_ok` must not be presented as covering memory.
- **vDSO (R3-02).** `reserve = 4112` covers the pre-main `record_clock` path and runtime helper
  slots and the clock page below `r15` (vDSO path: 8+8+8+4088 = 4112). But user-code `try_clock` runs above
  `r15`: a `clock_gettime` at depth consumes up to 4088 uncharged bytes below the caller's
  `rsp`; charge a 4096-byte pseudo-frame at every user `clock_gettime` call site (a new
  `Builtin`/`Room` weight and rule) or route it through the reserve `[check]`. Do not say
  "covered by reserve" for the later path; acceptance test: `B = Σφ` at max depth must be
  rejected unless 4096 is charged.
- **Probe rule / move-first window (fixes L2.probe as stated; source verification D3,
  R3-13).** `claim_stack`'s probe touches the lowest claimed page and Linux expands the stack
  VMA to that page (`extendStack` gains the whole gap), so every page in `[r15, entry_rsp]`
  is mapped once the handshake succeeds. `L2.probe` therefore has two parts: (i) in-span:
  every compiled access lies in `[r15, entry_rsp]` (from `L2.rsp`/`L2.abi` and the frame
  bound); (ii) pre-check window: any `rsp` decrease executed before its `r15` check is at
  most `reserve`, or is test-first. The current backend has **no page-probe sequence**; the
  real residual is the move-first sites `MakeRoom` (`call.rt:202–204`, window
  `16*(count−3)` which can exceed a page/`reserve`) and thunk `OpenFrame`
  (`thunks.rt:250–252`, `fixed_size = 80 + 32*nparams` can be large); they need either
  test-first reordering or a bound/window argument in `L2.sig`/`E_sig`. The literal
  page-touch decomposition rule would reject the current safe prologue
  (`prologue.rt:87–90`) and dynamic allocations (`storage.rt:181–188`,
  `prologue.rt:288–291`, `pools.rt:287–289`); if kept as defence-in-depth, say so and
  require all frames > 4096 to emit probes (a backend change).
- **Signal envelope `E_sig` (R3-05).** `E_sig` is one frame today, not a nesting depth;
  `rt_sigaction` is allowed by a `none` limit; handler stack size is unchecked (`CLAIM.md`
  L12); `sigaltstack` is excluded but not forbidden; a child thread unmaps its stack and
  assumes no handlers (`thread.rt:314–338`). Define `E_sig = depth × frame` (including
  kernel `rt_sigframe`/XSAVE/AVX-512 size) or add a syntactic no-handler side condition;
  include handler-body frame depth; `E_sig = 0` only with no subscribed handlers.
- **Probe contract (R3-04).** `rt_sigprocmask(3, …)` relies on `copy_from_user` happening
  before `how` validation; this is not a documented ABI and `-EFAULT`/`-EINVAL` are
  conflated. Add a `ProbeContract` premise and runtime test (`mmap` a page at the probe
  address, check `-EINVAL`; `munmap`, check `-EFAULT`) or use `mincore`/`msync` `[check]`.
- **Pre-main failure contract (R3-09).** No exit status is reserved today (`main` returns any
  `u8`, `exit_group(rax)`), so `H_fail` is a new outcome convention, not a magic number; it
  is indistinguishable from a legal `u8` return; use a stderr marker/`always` clause rather
  than a status. The target statement is conditioned on handshake success (`Handshake_ok`;
  design D2). `Handshake_code(E,B)` (code relation) and `Handshake_ok launch host world B`
  (run/world premise) are distinct; `IsBuiltFrom_φ` carries `Handshake_code`.
- New/changed obligations: probe/move-first semantics; `E_sig` depth bound; preamble
  effective-room check after `claim_stack` + `exit_group(H_fail)`; root budget config fields
  `main_stack_budget`/`main_runtime_reserve` separate from `RuntimeConfig.stack_size`
  (source verification D13: `stack_size` is thread default and main path's requested/default
  size after `config_at`, `stack_size_at launch defaults.stack_size`, fallback when
  `getrlimit` fails and floor for memory cap `r14`, but still not root budget `B`;
  `MeetsClaim.locals_size` is per-thread locals room, not spawn-only, D14).
- No `mmap` switch for `main` (keeps Linux-stack growth premise, avoids ABI/trusted startup
  growth).
- Environment ledger table (summary; full table in proof-obligations notes): effective
  claimed room after `claim_stack` `≥ B + E_rt + E_sig` (corrected option A/B; not raw
  `RLIMIT_STACK`; point-in-time — `RLIMIT_STACK` can be lowered by another process after
  the check, so "throughout" is point-in-time; add `prlimit64` to excluded
  calls/seccomp, R3-10), RLIMIT_AS/commit/RAM+swap covering `B` bytes (not "B pages"), other
  process limit unchanged, no debugger/special files, no foreign code, signals regime, vDSO
  covered once through `reserve` for pre-main and charged for user-code calls, probe/move-first
  obligation, handshake ok, a fair non-killed run exists, external fatal kills handled per
  `MeetsClaim`, `MAP_GROWSDOWN`/`mprotect` on own stack/`sigaltstack` excluded and stated
  (R3-11), `claim_stack` pre-existing-mapping caveat relies on L13/`stack_guard_gap` or a
  `mincore`/maps check (R3-12), process-creating syscalls (`clone`/`fork`/`execve` via
  `system_call`) must be forbidden by `K.limit`/`NoSpawn(p,K)` (R3-06), dynamic
  `for_scope`/`allocate_stack` cumulative obligation `H_dynstack` covering
  `with_storage` (`storage.rt:169–192`), open-type locals (`prologue.rt:282–292`), witness
  pools (`pools.rt:271–291`; product guard uses the same `Runtime::Overflow` trap).
- Trusted bootstrap: preamble code is trusted, not proved; `L3.handshake` and the
  model-vs-runtime effective-room lemma are `[check]`/new.

---

## §6 Specification S1 (target theorem) and proof plan

**Naming (reviewer audit D.4):** the paper's "Theorem 1" is **Specification S1 (target
theorem)** until arbitrary-`K` `HasRes` and the remaining lemmas exist. The theorem is
stated, not proved. The following conditions are the target statement (first-actions §4.3 refined by
proof-obligations §1 and reviewer audit):

- `p` is a sequential MIR program with **no reachable `spawn`**; the fragment must either add
  inert constructors for `performs`/`calls_platform`/`violates`/`cleans_up`/
  `allocate_stack`/`find_thread_local` plus `lift_step`, or restrict `p`'s grammar to the
  no-world/TLS fragment and remove clause 1 ("same system calls") — R1-03. `NoSpawn(p,K)`
  must forbid process-creating calls via `K.limit`, not just syntactic `spawn` (R3-06).
- `K.total = some A` (with `usual_assumptions`, pure-only total fragment; `never_panics`
  covers I/O — R1-12); `NoResidualAbort(K,p)` for progress (no reachable `heap_overflow`,
  `table_overflow`, `type_overflow`; `K.may_panic = false`/no reachable `user_abort`;
  formalize as a judgment and add `d_abort` — R2-07).
- Symbolic `⊢_res^w p : K@B` with side conditions `Side(w,B,params)`; build condition
  `∀ x ⊨ requires(p). Side(φ,B,params(x))` (a ∀-input arithmetic obligation, not "closed
  arithmetic" until instantiated — R1-07); `TableAgree(φ,w,p)` and `IsBuiltFrom_φ(p,E,w,B)`
  (existing `IsBuiltFrom` + certificate relation `V(φ,E,π,ρ)` + `TableAgree` +
  `Handshake_code(E,B)` + `Cover(ρ,crates)`); environment ledger (corrected effective
  claimed room after `claim_stack`, memory premise E7, probe/move-first, signal regime,
  fair non-killed run exists E16); handshake ok; killed runs per `MeetsClaim`.
- Conclusion (target): for every `x ⊨ requires` and every fair run of `E` on `x` not killed
  by an external fatal signal: (1) its calls/replies match a fair `r ∈ Runs_B(p,x)` in the
  same order and end the same way (subject to the `Explanation`→instruction-stream gap
  R1-06); (2) `r` takes no `StackFault` and no `halted (aborted stack_overflow)`, and `E`
  never ends via a stack site; (3) if `K.total = some A`, the run ends `exited` with
  `K.ensures` or in a permitted residual abort; if partial, returning/exiting runs satisfy
  `K.ensures`. With `NoResidualAbort(K,p)` and a fair non-killed run, every such run ends
  `exited` with `ensures`, so at least one completed run exists. Without
  `NoResidualAbort`, the target gives stack safety only.
- Corollaries: stack escape removed (stack-scoped, including explicit `abort stack_overflow`);
  non-vacuity of progress given satisfiable `requires`, feasible environment, fair run,
  `K.total = some A`, `NoResidualAbort`; specification consistency out of scope;
  monotonicity (`⊢_res^w p : K@B` ⇒ larger `B`) is `[check]` (direction and rules; an
  explicit weakening rule is needed; no free `Allow(k) ⊩ Allow(l)` for `l > k`).
- Proof plan architecture (not a proof): L1 (`⊢_res ⇒ Keep^B`) + L2 (`V` + `TableAgree` ⇒
  any run of an invocation uses at most `φ(f)`; probes; indirect targets; vDSO/signal;
  checker source proof) + L3 (`IsBuiltFrom_φ`/`MeetsClaim_φ` composition) ⇒ Specification S1.
  Required obligations and known gaps:
  - **L1:** `has_res` is proved for `K_toy` over `InToyR` (`PortR.antt`, concrete
    `leaf_keep_R`/`leaf_keep_tables_R`) and vacuously under legacy `InToy` (which
    `ToyProgram.intoy_uninhabited` proves uninhabited; `ToyProgram.leafProgram` gives a
    concrete leaf `Program`); open: arbitrary-`K` `HasRes`/`Keep_BR`, `CodeTable`↔`Rattle
    Program` for arbitrary code, old `codeP0`–`codeP3` `InToyR` inhabitants (P0 blocked by
    `P03Concrete`; P1–P3 blockers documented; new non-empty-argument `puInToy` supplied;
    P0–P3 threshold realizations unachieved),
    non-degenerate `L2Sim`, discharging `NotStackExhaustStep`/`CallFits` from `ResProof`/L2
    and linking `Keep_BE` to `has_res`; `Keep_B` missing conjuncts (R2-04); `L1.toLogic`
    (R1-14); `L1.instantiate`; `L1.fair-exists` `[check]`; `L1.replay`: `Replay.antt` proves
    `replay_step`/`replay_run` (MIR→decorated, erasure, move/non-pause, `FramesMirror`,
    `FairMIR → FairBE`) conditional on `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/
    `FairMIR`; `KeepBE.fair_to_fairMIR` and `PortR2.fair_to_fairMIR_R` prove `IsFair → FairMIR`
    (and `FairMIR → FairBE`), while the inverse is not claimed; `LeafClose` supplies concrete
    leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB` and `lcLeafReplay`, closes
    `NoResidualAbort K_toy leafProgram`, refutes the universal `is_built`/`handshake_code`
    fields, and proves the fully closed leaf `theorem1_leaf_toy_R_closed`/`_closed_keep`;
    `project_step` still runs decorated→MIR and the old `Keep_B`/`StackStep` are unchanged;
    `project_run` is only a local `ErasedRun` with no `Starts`/`IsFair`/`Terminates`.
  - **L2:** `L2.decode` (checker-decoded instructions agree with model/decoding and loaded
    bytes); `L2.rsp` (per-PC interval, joins as hull, singleton at calls/returns);
    `L2.abi` (entry/exit convention, alignment in `δ`/`Valid`, return slot; R1-11);
    `L2.dyn` (every runtime indirect target in `ρ`; table bytes agree with MIR; region/
    instance ↔ `FunctionId` `[check]`); `L2.probe` corrected (in-span + pre-check window;
    D3); `L2.vdso` (pre-main 4088 through reserve; user-code charge R3-02); `L2.sig`/`E_sig`;
    `L2.agree` (`TableAgree` + `IsBuiltFrom` ⇒ `∀ reachable f, φ(f) = w(f)`; R1-05);
    `Cover(ρ, crates)`; `V` finite `Cert`/decode/check/`Dec` (R1-04); `NoCodeRelocs(E)`
    (R3-07); `valid_sound` consumption of `Valid.frame`/`Valid.probe`, page coverage, and
    link to `Keep_B` `[check]`.
  - **L3:** `L3.cert` composition; `Explanation` → instruction-stream gap (R1-06): either
    prove the model's case-1 correspondence via `is_defined`/`RunsAs`, or weaken clause 1
    to "the same `Explanation` trace" and state the gap; `L3.handshake` (effective room
    after `claim_stack`; `Handshake_code` vs `Handshake_ok`); `L3.strip` killed runs;
    `MeetsClaim_φ` record (new, not an edit to `MeetsClaim`/`IsBuiltFrom`); existing
    `IsBuiltFrom.meets`/`is_compiled` reused trusted/unchanged.
- Proof plan sketch: L1 invariant (frames/Allow, `used = Σw`, no free restore entailment —
  pending H1), induction; L2 per-cluster lemmas (interval `rsp` invariant, ABI, flow-sensitive
  probe/move-first, targets, vDSO/signal, table agreement); L3 composition and handshake
  outcome. (This is a plan, not a checked proof.)
- Trusted vs proved table: trusted definitions in `semantics`/`guarantees`/`behavior`
  (Machine/Thread/Fairness/Guarantee/Limit/Behavior/Claim/Executable/Settings); trusted
  theorems `IsBuiltFrom.meets`/`is_compiled`, `IsLinked`, `linked_is_executable`; new proved
  lemmas L1.*/L2.*/L3.*; new definitions/assumptions `IsBuiltFrom_φ`, `TableAgree`,
  `Cover`, `Handshake_ok`, `Handshake_code(E,B)`, `E_rt`, `E_sig`, `NoResidualAbort`,
  `MeetsClaim_φ`, `Side`; model/compiler assumptions; preamble/checker binaries trusted
  bootstrap; every premise typed as hypothesis/proved/checked (R1-09).
- Limit of non-vacuity: unsatisfiable `requires`, resource-infeasible environment (claimed
  room too small → handshake refuses; no claim), partial claims (need `K.total = some A`),
  and residual aborts (`heap_overflow`/`table_overflow`/`type_overflow`/permitted
  `user_abort`); `K.limit`/effects allowed by `Allowed(K)`; `NoResidualAbort` required for
  completed runs.

---

## §7 Evaluation (planned; no results)

Summarize E1'–E12' from [`evaluation-plan.md`](evaluation-plan.md). **No paper evaluation has
been run; no measured numbers exist.** A **dry-run** E1'–E12' harness exists at
[`prototype/eval/`](prototype/eval/) (125 rows: 69 pass, 0 fail, 56 blocked; deterministic
manifest; parses a captured 753/15 toy check log; never invokes `antt`; harness-shape checks
only, **not paper results**), alongside Python prototypes `prototype/budget/` (27/27 tests),
`prototype/cert-checker/` (**838/838 tests, no skips**; reference model only, not the proved checker; 2026-12-30 round 10 + red-team round 10 + round 10b + round 10c + round 10d: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9; +15 `tests/test_redteam_round10b.py` 4 soundness bug classes fixed; + 18 `tests/test_redteam_round10c.py` 4 soundness bug classes fixed (xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation); + 32 `tests/test_redteam_round10d.py` 8 finding groups fixed; 2026-12-29 round 7 + red-team + round 8 constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32, real-ELF RELRO/dynamic/symbol shapes +38, hardening folded const-index restore + component-wise rbp widening + manifest/CODES audit +30, E7 prep Linux script + `backend_forms_pie` fixture +9; 2026-12-27 round 6 sound intra-block constant propagation — 32 new tests in `tests/test_index_constprop.py`, decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1, `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses`, `analyzer.py` docstring-only, 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged), no fixture changes — round 5 32-bit/sign-extended const forms + no-base SIB note + 12-function fixture/probe 18, round 4 constant-index folding, round 3 hardening, round 2, widening/forms and tooling rounds),
`prototype/manifest/` (sample only), and the [`artifact/`](artifact/) package skeleton
(refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`); not the P3.5 build
output). Lead with E2' (teeth), E9'
(precision), E10' (interface), and
E11' (falsification-first), because they answer "does it work"; E12' is the artifact and
conjunction arm. Include E6' certificate robustness across the repo's levels (`Dev`, `-O3`,
`--baseline`, `-O3 --whole-program`) and the symbolic-weight design (symbolic proof
unchanged after `w` substitution / hash equality; `Side(φ,B,params)` rechecked per build;
failures are budget rejections, not bugs). Baselines are named in the evaluation plan
(same-binary AbsInt aiT/StackAnalyzer, CompCert family, cargo-call-stack, rustc
`-Z emit-stack-sizes`/LLVM `.stack_sizes`, GCC/Clang `-fstack-usage`, guard-page/ulimit,
30-function hand audit). `STACK-BOUNDED` manifest schema is shown as a figure (evaluation
plan §11; generated output is future work — the current `STACK-BOUNDED.md` is a
design-stage partial manifest). At M1, only **dry-run** toy experiments are allowed: toy E4'
(AnTT check time/declaration count), toy E3' mutation replay (6 functions, ~20 mutants), and
E11' tabletop (the documentary-only report `research/e11-tabletop-2026-12-26.md` maps the
blocked E11' rows to toy/prototype/doc evidence; it is not execution evidence and not a pass
row, and `E11-TABLETOP` stays blocked); do not run E1'/E2'/E8'/E9' on the toy as if they were results (the toy has no
ELF, no codegen, 6 functions), and do not present planning envelopes or dry-run harness rows
as measurements.

---

## §8 Limitations and related work

Limitations (own up front; every item is a reviewer/audit finding that must be stated):

- Stack only. `heap_overflow` (allocator-limited; P3.2), `table_overflow` (open residual;
  generic/`with_witness`/`dyn`), `type_overflow`, permitted `user_abort` (`may_panic`),
  threads/`spawn` (P3.4), foreign code/FFI (P3.3).
- `heap_overflow`/`table_overflow`/`type_overflow`/permitted panic mean `total` can still be
  vacuous for generic/allocating/panicking code; progress requires `NoResidualAbort(K,p)`.
  Do not hide.
- **No end-to-end real-system theorem yet:** `has_res` is proved for `K_toy` over `InToyR`
  (`PortR.antt`, vacuously under legacy `InToy`, which `ToyProgram.intoy_uninhabited` proves
  uninhabited); `LeafClose.antt` closes the leaf `NoResidualAbort K_toy leafProgram`, supplies
  concrete leaf `MIRRun`/`FairMIR`/`IsFair`/`Starts_B`/replay (`lcMirRun`/`lcFairMIR`/
  `lcFairRun`/`lcStartsB`/`lcLeafReplay`), refutes the universal `is_built`/`handshake_code`
  fields over arbitrary `Exec`, and proves the fully closed
  `theorem1_leaf_toy_R_closed`/`_closed_keep`; `L3Closure.antt` refutes `HypToyL3R`/`HypL3R`
  and `L3ModelL3R` at the leaf, inhabits `LeafHypPointed`/`T1CoreR`/`SequentialSubset
  leafProgram`/`MeetsClaim_φ` at the leaf and supplies returned-run-restricted witnesses;
  `ResourcesInst.antt` constructs a concrete `Resources`/`Table` model and instantiates
  `Allow`/`Res`/`ResProof`/`Keep_BR`/`HasRes` at it (plus `P1_model`–`P3_model` (P2 per-`x`)
  and `rowP0_model`–`rowP3_model`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)); `P03Concrete.antt` proves old
  `codeP0`–`codeP3` blocked (P0 by `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3 blockers
  documented) and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with
  `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes` (P0–P3 threshold realizations
  unachieved); but `HasRes`/`Keep_BR` for arbitrary `K` is
  unproved (`Theorem1.antt` still takes it as a hypothesis); old `codeP0`–`codeP3` have no
  concrete `InToyR` inhabitants; `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay
  unclosed because their universal fields are false; arbitrary-program
  `L3ModelL3R`/`HypToyL3R` and unrestricted legacy `L3ModelL3` at the leaf remain open;
  non-degenerate `L2Sim`/flat-MIR
  simulation is open (`L2SimInhabit.l2simCall` is degenerate: constant `callR`,
  pure-stutter `stutterRun`, no `Starts_B`/`Runs_B`/`FairB`); `NotStackExhaustStep` is not
  derivable from `InToy`/`ToyCode` alone; executable/MIR correspondence
  (`RunOf`/`Explanation` → `MIRRun`) beyond the leaf instance is open; `IsFair → FairMIR →
  FairBE` is proved (`KeepBE.fair_to_fairMIR`, `PortR2.fair_to_fairMIR_R`; leaf `lcFairRun`),
  but the inverse `FairMIR → IsFair` is not claimed; legacy `Replay`/`KeepBE`/`Theorem1*`
  still take legacy `InToy`; `Runs_B`/`Keep_B` step repertoire omits MIR steps and clause 1
  is unstatable; `Explanation`→instruction-stream gap; `ResProof` carries no claim/`Logic`
  content; `Keep_B` omits `Effects`/partial `ensures`; `FairB` is not `IsFair`.
- **`Allow`/H1:** the ghost-cell pile (`Allow` 6: `Allow`, `drop_cells`, `allow_spend`,
  `Top`, `allow_split`, `allow_rejoin`) blocks the old `Ghost.change` restore term and
  `d_call.spend` is consumed by `step_match_enter`/`ResCtx`; `ResourcesInst.antt` (25)
  constructs concrete closed `modelR : Resources` and `modelT : Table ℕ` from
  `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates `allowModel`/
  `allowModel_zero`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground
  96/32 moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–
  `rowP3_model`, `leaf_keep_R_model`, `has_res_model`, closing H1's
  "no concrete semantic model instance" residual; the remaining H1 caveat is the semantic
  link from `Allow modelT n` to `StackThread.used`/`B`/`w` (universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)). `d_reserve`
  accepts any `Room` in the toy; `InToy` must exclude all but `for_frame`.
- **Checker relation vs executable checker (R1-04):** `V` is a proof relation; `Cert` is
  function-valued; `Valid` is a record of propositions, no `Dec`/`decode`/`check`;
  `N1_rejected` is `¬ Valid`; `fixtValid` is a proof fixture. `L3.antt` defines toy records
  for `TableAgree`/`IsBuiltFrom_φ`/`MeetsClaim_φ`/`Handshake_code`/`Handshake_ok`/`Side`/
  `NoResidualAbort` and `ConcreteT1`/`PortR2`/`LeafClose`/`L3Closure` give concrete leaf
  instances of `Exec`/`Handshake_code`/`IsBuiltFrom_φ`/`Requires`/`Side`/`EnvLedger`/
  `FairNonKilled`/`RunOf`/`SequentialSubset`/`MIRRun`/`FairMIR`/`IsFair`/`Starts_B`/
  `LeafHypPointed`/`T1CoreR`/`MeetsClaim_φ`/`SequentialSubset leafProgram`, but no real
  `Program`/ELF/run inhabitants; `Cover(ρ,crates)` and `L2.agree` are not built. `valid_sound`
  constrains live states only; it does not connect to `Keep_B`, does not prove `NoCallFault`,
  and does not consume `Valid.frame`/`Valid.probe`; `L2Sim.antt` proves absolute-page
  `pages_covered_abs`, `PhiAgree`/`L2Sim`/`ValidNoCallFault`, `valid_sound_to_no_stack_fault`
  (conditional on `L2Sim`) and path-level `probe_sequence_run`, but `L2Sim` is inhabited only
  degenerately (`L2SimInhabit.l2simCall`). The toy `Valid`/`ProbeWitness` still
  encodes page-spaced touches for `sub ≥ 4096`; the real system's `L2.probe` is the corrected
  two-part obligation (in-span + pre-check window). A Python reference checker prototype
  exists at `prototype/cert-checker/` (**838/838 tests, no skips** (round 10 + red-team round 10 + round 10b + round 10c + round 10d: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9; +15 `tests/test_redteam_round10b.py` 4 soundness bug classes fixed; + 18 `tests/test_redteam_round10c.py` 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation; + 32 `tests/test_redteam_round10d.py` 8 finding groups fixed, 3 stale expectations updated) after the 2026-12-29 round 7 + red-team + round 8 constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32, real-ELF RELRO/dynamic/symbol shapes +38, hardening folded const-index restore + component-wise rbp widening + manifest/CODES audit +30, E7 prep Linux script + `backend_forms_pie` fixture +9; 2026-12-27 round 6 sound intra-block constant propagation — 32 new tests in `tests/test_index_constprop.py`, decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1, `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses`, `analyzer.py` docstring-only, 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged), no fixture changes — round 5 32-bit/sign-extended const forms + no-base SIB note + 12-function fixture/probe 18, round 4 constant-index folding, round 3 hardening, round 2, widening/forms and
  tooling rounds: bounded threshold widening `WIDEN_AFTER = 64` ladder to `MAX_PHI`,
  per-component snapping, phase-2 post-fixpoint unchanged; `shld`/`shrd` `0F A4/A5/AC/AD`,
  `movbe` `0F 38 F0/F1`, `crc32` `F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`; indexed operand
  metadata `index_reg`/`scale`/`sib_base_reg`; shared-resolver reject codes
  `indexed_stack_access`/`stack_ptr_escape`; `enter`/`ret imm16` still `unsupported_instr`
  with exact reasons; Rattle end-to-end fixtures; 45 tests in `tests/test_widen_and_forms.py`;
  `certcheck/tooling.py` strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring,
  `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar,
  `certcheck/emit_cli.py emit|verify|verify-manifest`, 20 tests in `tests/test_tooling.py`,
  deterministic byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`
  with 12 remaining real-Rattle-ELF rejection points; and the 2026-12-26 hardening: rbp-Top
  gap fallback for rbp-based accesses/restores/spilled slots, neutral integer codegen forms,
  provenance-preserving pointer arithmetic, cross-base restore slots, explicit `Leave` (C9)
  semantics, RIP-relative/absolute non-branch memory metadata, and push/pop r/m64 memory
  forms; indexed stack-derived accesses rejected `indexed_stack_access`, post-escape non-stack
  reads rejected `stack_ptr_escape` (straight-line-segment scoped), `enter`/`ret imm16` and
  privileged/runtime forms remain gaps; reference model only, not the proved checker).
- **Symbolic `w` untested:** every toy theorem is instantiated at `toy_w`; no
  `(w) → Side → ResProof w` symbolic theorem, no `Side` record; `P0_sym`/`P2_sym` missing.
  The `Side` obligation is ∀-input arithmetic, not "closed"; `ℕ` arithmetic and AnTT 32-bit
  wrap history require checked guards.
- **Loops:** finite unrollings and structural recursion only; no `Leading.Leads`/`ResLeads`/
  `Measure`/`α : ℕ → Measure`; scope to bounded loops/structural recursion (R2-03).
- **Purity/`Assumptions`:** `K.total = some A` with `usual_assumptions` excludes I/O; the
  total fragment is pure-only; `never_panics` covers I/O programs (R1-12).
- **Machine-model/runtime gaps:** vDSO 4088 from user-code `clock_gettime` is not covered by
  `reserve` (needs a 4096 pseudo-frame charge or routing through reserve, R3-02); `E_rt` is
  asserted from constants, not measured, and the current algebra double-counts `reserve` and
  treats `BYTES_ABOVE_PATH` as below-entry; default `B = 8 MiB` cannot fit a default 8 MiB
  rlimit (`B_root = rlimit − E_rt − E_sig`); the handshake checks a limit, not memory, and
  OOM/cgroup/overcommit can still kill (R3-01); `rt_sigprocmask(3)` probe relies on
  undocumented kernel ordering (R3-04); `E_sig` is one frame, not nesting depth; handler
  stacks are not strictly checked (`CLAIM.md` L12); `sigaltstack` is excluded but not
  forbidden; constructors/`init_array`/TLS init are not in `E_rt` (R3-14); `clone`/`fork`/
  `execve` via `system_call` bypass syntactic no-spawn unless `K.limit` forbids them (R3-06);
  certificate is over file bytes while the loaded image has relocations/IFUNC, no
  `NoCodeRelocs`/base-invariance yet (R3-07); `RLIMIT_STACK` can be lowered after the check
  (point-in-time, add `prlimit64` exclusion; R3-10); `MAP_GROWSDOWN`/`mprotect` on own
  stack/`sigaltstack` not forbidden (R3-11); `claim_stack` can be fooled by a pre-existing
  mapping below the stack (relies on L13/`stack_guard_gap` or needs `mincore`/maps check,
  R3-12); dynamic `for_scope`/`allocate_stack` may move `rsp` below `r15` without a check
  (certificate is the only defense; R3-13); `H_fail` is indistinguishable from a legal `u8`
  return (use a stderr marker/`always` clause; R3-09); `B + E_rt + E_sig` can wrap `u64`
  (R3-08); move-first signal window in `MakeRoom`/`OpenFrame` (source verification D3).
- **Trust:** frontend trusted: source-to-MIR lowering and contract reading remain trusted
  (Phase 2); canonical budget syntax depends on P0; weight symbols check against P0 (D6).
  Machine model reality gap inherited from `CLAIM.md`; vDSO code not proved; `CLAIM.md`
  assumes no debugger, no `/proc/self/mem`, etc.; external kills handled per `MeetsClaim`
  only. Checker binary/bootstrap trust same as compiler binary; runtime preamble trusted, not
  proved; "checked handshake" is a design claim, not a proved runtime theorem.
- **Untrusted analyzer:** correctness does not matter for soundness, but analyzer bugs show
  up as rejected builds or missing coverage (E1'/E9'). **Empirical evaluation corpus is
  limited:** three confirmed real programs (zlib, ray tracer, recursive crates), others must
  be authored and labelled; E8' observations are sampled inputs; no ground-truth `φ` audit
  yet; no paper evaluation has been run (only the labelled dry-run harness). Toy
  numbers/thresholds 96/112/`64+(x+1)·32`/8256/104 are toy-only and under-count return
  slots/alignment (R1-08).
- **Residual ledger wording:** `has_res` is proved for `K_toy` only, so `stack_overflow` is
  *defined* as forbidden by `Keep_B`/`Keep^B` and linked for `K_toy`, but not established for
  the real system: use `DEFINED_NOT_LINKED` / `OPEN_PENDING_HAS_RES`, not
  `CLOSED_FOR_TOY_SUBSET_ONLY` or `CLOSED_BY_THEOREM` (until arbitrary-`K` `HasRes`/
  L1.sound/L3 exist).

Related work (use `related-work-notes.md` and `research/related-work-expansion-2026-12-22.md`;
all entries below are sourced there, unverified items marked `[check]`):

- Frame novelty as the **conjunction and the binding**, not any ingredient: the same weight
  table appears in the source judgment, in the certificate checked against the final linked
  image, and in the runtime threshold. Defensible sentence (target/specification version):
  "To our knowledge, no prior verified-compilation framework makes a total-correctness
  contract non-vacuous against stack exhaustion by connecting a resource-extended judgment
  that forbids stack-abort outcomes to a certificate over the final linked image (intended
  to be decidable; executable checker future work) and to a checked runtime capacity
  handshake whose refusal is outside every contract." Cite the three pieces' nearest
  neighbors and non-claims:
  - **(i) resource/stack judgment:** Quantitative CompCert (PLDI 2014) quantitative Hoare
    logic/stack weights (safety assumed separately; no abort-outcome contract), Stack-Aware
    CompCert (POPL 2019) finite-stack semantics parameterized by `MAX_STACK`/oracle; nominal/
    multi-stack CompCert (POPL 2022) and CompCertOC (PLDI 2025) multi-stack/shared-stack
    models; Haslbeck–Lammich (ESOP 2021/TOPLAS 2022) verified amortized operation counts to
    LLVM IR; CakeML space cost (OOPSLA 2020; flat reachability measure IFL 2021, manual
    `CML_STACK_SIZE`), CerCo (8051 stack cost); AARA/Campbell/Vasconcelos source-level only;
    Iris credit lines (later credits ICFP 2022, ExpIris 2024, Tachis 2024, IrisFit TOPLAS
    2025, Parcas 2026, Lawyer 2026) are step/heap/work credits, not stack bytes; **Nola/
    RustHalt (PACMPL 2025)** is total correctness for Rust with no resource bound — never
    claim first totality; Verus (OOPSLA 2023/SOSP 2024) disclaims resource exhaustion and
    executable termination; quote its current wording ("panic free, modulo resource
    exhaustion"; "decreases clauses ... lightweight termination checking, not a guarantee of
    program termination"; "does not verify the absence of resource exhaustion ... memory or
    stack space").
  - **(ii) certificate over final bytes:** Crary–Weirich (POPL 2000) decidable resource-bound
    type system and certified executables; Loidl et al. (LADC 2009) PCC-for-resources
    consumer-checked JVM heap certificate; Hermenegildo et al. (PPDP 2005)
    abstraction-carrying code; Namjoshi–Xue (VMCAI 2021) self-certifying compilation for
    Wasm; CompCertELF (OOPSLA 2020) verified C→ELF object files (subset of x86-32; limited
    ELF subset; GNU `ld` for libraries); verified ELF assemblers (Wu et al., APLAS 2023)
    x86-32/64, RISC-V, unverified pretty-printer connection to Stack-Aware CompCert;
    Regehr et al. (TECS 2005) object-code stack safety; Kästner–Ferdinand/AbsInt
    StackAnalyzer (SAFECOMP 2014) whole-program binary stack bound (qualified tool,
    soundness argument, not machine-checked proof object; no certificate); verified binary
    lifting/pointer analysis (Verbeek et al. PLDI 2022/ICSE-Companion 2025); GCC
    `-fstack-usage`/`-fstack-check`/`-fstack-clash-protection` (probes, not a bound);
    translation validation/self-certifying compilation line. Borrow the analyzer/checker
    pattern rather than presenting it as new; delta is stack bytes, final linked image,
    `TableAgree` link to a contract logic quantifying over abort outcomes, plus the
    handshake.
  - **(iii) runtime handshake:** GCC `-fstack-limit-register`/`-fstack-limit-symbol`
    (raises signal if limit exceeded), Biswas et al. (CASES 2004) compiler-inserted runtime
    checks, Go contiguous stacks, `stacker`/`psm` manual segmented stacks, Ma–Zhong
    (HotMobile 2023), Linux `RLIMIT_STACK`/`sigaltstack` man page; Atmosphere (KISV
    2023/SOSP 2025) and CertiKOS (OSDI 2016) statically size stacks with trusted
    analysis/boot, no runtime check. Runtime stack checks are old; what is missing is a check
    whose threshold is a *proved* budget, compares effective room after `claim_stack`, runs
    before verified code, and has a specified pre-main refusal outside every contract.
  - **Vacuity:** Clouthier, *Passing Proofs That Prove Nothing* (2026 Zenodo preprint, not
    peer reviewed) decides specification-level vacuity/postcondition/precondition
    satisfiability/completeness for Rust/Kani in Lean 4; our notion is abort-path vacuity of
    a total contract (postcondition satisfied because the run never returns); cite and
    distinguish; do not claim first vacuity work for Rust contracts.
  - Missing directly relevant prior work (from related-work expansion): `CompCertELF`,
    APLAS 2023 assemblers, nominal/multi-stack CompCert, CompCertOC, Haslbeck–Lammich,
    Regehr, AbsInt, GCC check flags, Biswas, Go, stacker, Ma–Zhong, Crary–Weirich, Loidl,
    Hermenegildo, Namjoshi–Xue, Nola/RustHalt, Clouthier; include the three-piece matrix and
    the `[check]` flags from `related-work-expansion`; verify all citations before
    submission.
  - Negative search results safe to state (from related-work expansion §h): no
    machine-checked stack-clash/probe-rule proof found; no verified WCET analyzer; no
    verified ELF-level resource checker; no formal Rust stack-bound analysis; no CerCo
    successor with an end-to-end stack theorem; no verified semantics for `RLIMIT_STACK`
    growth/guard-page enforcement found `[check]`.

Future: P3.2 heap budget/reserved arena; P3.4 threads/per-thread budgets/spawn sizes,
thread-local destructors, signal–thread interaction; P3.3 FFI boundary certificates;
bounded tables; P3.5 artifact and residual ledger; `Leading.Leads`/`Measure` loops;
executable checker `Dec`; measured `E_rt`; vDSO user-code charge; `NoCodeRelocs`;
free-memory/cgroup handshake check.

---

## §9 Conclusion / artifact

One paragraph: the paper gives the diagnosis and formal witness, the specification
(`Keep^B_K`, `⊢_res^w`, the 25-premise ledger), the certificate/handshake architecture, and
a mechanized toy core (1915 declarations in 41 modules, 0 rejected, 0 holes, no new axioms;
M1 not green: `LeafClose` closes the leaf residual-abort hypothesis and proves the fully
closed leaf theorem, refutes the universal leaf `is_built`/`handshake_code` fields;
`ResourcesInst` constructs a concrete `Resources`/`Table ℕ` model instance from the trusted
`build_model` construction and instantiates `Allow`/`Res`/`ResProof`/`Keep_BR`/`HasRes` at it
(plus `P1_model`–`P3_model` (P2 per-`x`) and `rowP0_model`–`rowP3_model`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`));
`H1Link` adds concrete carrier semantics `AllowHolds`/`AllowPossible`/`allow_possible`, carrier
moves, the `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` credit
link, and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level link
from `Allow modelT n` to `StackThread.used`/`B`;
`L3Closure` refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf, inhabits
`LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ` at the leaf and
supplies returned-run-restricted witnesses; `P03Concrete` proves old `codeP0`–`codeP3`
blocked (P0 by `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3 blockers documented) and supplies a
new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/
`pu_keep_R` for all `B`/`puHasRes`; and arbitrary-`K` `HasRes`/`Keep_BR`,
arbitrary-program `L3ModelL3R`/`HypToyL3R`, the cell-level H1 iff/countermodel (blocked:
`RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in
`research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier state `g`)
threading (`StepMatchPossible` and `StepBMatchPossible` are proved in `H1StepMatch.antt` 9;
model-level `AllowSoundSt` is threaded through both by `H1StepSound.antt` 2; call/return
semantics are `CtxPossible_call`/`CtxPossible_return`), old `codeP0`–`codeP3` inhabitants (P0–P3 threshold realizations
unachieved), non-degenerate `L2Sim`,
`NotStackExhaustStep` and executable/MIR correspondence remain open; the E11' tabletop
report (`research/e11-tabletop-2026-12-26.md`) is a manual documentary mapping of blocked
rows only (no execution, no pass row, `E11-TABLETOP` stays blocked); `ResKModel`/`ResKReplay`/`ResKLeaf` add model instances, old-step arbitrary-`K` replay and leaf `K_unit` replay; `L2SimBridge` adds the generic all-step bridge under explicit flat call-budget guards (canonical `brMirCallsStep` only), `L2SimBudget` adds `callFitsState_brMirCallsStep` and `runB_step_match` (single-step `RunB` → `StepBMatchPossible`), and `L2SimValidR`/`L2SimValidRLeaf` give the `InToyR` B4 port and leaf instance; legacy `InToy` is
proved uninhabited); the artifact is the toy library plus
status, the `STACK-BOUNDED` manifest schema, a Python reference checker prototype
(`prototype/cert-checker/`, 838/838 tests), a budget prototype (`prototype/budget/`, 27/27),
a manifest-generator sample (`prototype/manifest/`), a dry-run eval harness
(`prototype/eval/`: 125 rows, 69 pass, 0 fail, 56 blocked; harness shape only, not paper
results), and an `artifact/` package skeleton (refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`); not the P3.5
output). Planned harnesses
E1'–E12' and the generated manifest are future work; runtime fixes in
`D:\rq1-work\work-runtime` (and fresh `work-runtime2` with the full 33-file patch) are source-level and unbuilt; **do not merge yet**. All claims trace to
Specification S1 (target) and the residual ledger. No end-to-end real-system theorem or
paper evaluation result is claimed.

---

## Claims checklist (must / must-not; accounts for T1–T8 and reviewer objections)

| # | Claim | Status | Use this wording / why |
|---|---|---|---|
| 1 | Escape hatch is real and precisely located. | Must claim | "Rattle's guarantee admits a stack overflow at any function entry, and `MayEndAs _ (aborted _) _ = Unit` lets any non-panic abort satisfy `ensures`." Evidence: `Guarantee.antt:71`; `Machine.antt:57–64`; `first-actions.md` §2. |
| 2 | Stack channel is the one closed; heap/table/type/panic remain. | Must claim (as specification) | "We specify a closure of the stack channel for the sequential fragment: `Keep^B_K` forbids `StackFault` and explicit `aborted stack_overflow`; heap, table, type, permitted panic, threads and FFI remain open and are listed." Do not say "we close the escape hatch" in present end-to-end tense. |
| 3 | Specification and mechanized core are contributions. | Must claim | "We give the specification, the 25-item ledger, and a mechanized core of its proof." |
| 4 | M1 core status. | Must claim (honest) | "AnTT core checks at 1915 declarations in 41 modules at HEAD `e54370b` (library commit `942249a`), 0 rejected, 0 holes, no new axioms; M1 is not green: `has_res` is proved for `K_toy` over `InToyR` and vacuously under legacy `InToy` (proved uninhabited), `LeafClose` closes `NoResidualAbort K_toy leafProgram`, supplies concrete leaf `MIRRun`/`FairMIR`/`IsFair`/`Starts_B`/replay, refutes the universal `is_built`/`handshake_code` fields over `Exec`, and proves the fully closed leaf `theorem1_leaf_toy_R_closed`/`_closed_keep`; `ResourcesInst` builds concrete closed `modelR : Resources` and `modelT : Table ℕ` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates `Allow`/`Res`/`ResProof`/`Keep_BR`/`HasRes` at it (`model-only`; legacy `InToy` remains vacuous), with `P1_model`–`P3_model` (P2 per-`x`) and `rowP0_model`–`rowP3_model` added in the 1701 batch, and `P2_universal_model` added in the 1735 batch (universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)); `H1Link` (39 at HEAD `e54370b`, 37 at `942249a`, 34 at `f529373`, 33 at `76e1a9f`; adds `AllowSoundSt_used`, then `AllowSoundSt_of_credit` on 2026-12-29, then `AllowSoundSt_credit` on 2026-12-30, then `AllowSoundSt_used_credit` from `sw-lemmas2` on 2026-12-30, then `AllowSoundSt_calls_credit` from `sw-lemmas3` on 2026-12-30; `H1StepSound` 6 adds `stepMatch_used_le`/`stepBMatch_used_le` from `sw-lemmas3`) adds concrete carrier semantics `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, the `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` stack-credit link and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level link from `Allow modelT n` to `StackThread.used`/`B`; `L3Closure` (54 at HEAD `942249a`; 52 at `f529373`; 49 at `aaabd75`; adds general `MeetsClaim_φ` constructor `l3cMeetsClaim_gen` + `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends` projections, then `l3cMeetsClaim_gen_K` + `l3cMeetsClaim_always`) refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf and inhabits `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ` at the leaf with returned-run-restricted witnesses; `P03Concrete` (96 at HEAD `942249a`; 83 at `4c6d887`) proves old `codeP0`–`codeP3` blocked (P0 by `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3 now formally blocked as structurally impossible to realize with a concrete MIR `Program` via `toyA_call_const`/`codeP1_zero_shape`/`codeP2_zero_shape`/`codeP2_base_shape`/`codeP2_rec_shape`/`codeP3_zero_shape`/`codeP1_enter_required`/`codeP2_enter_required`/`codeP3_enter_required`/`res_no_fault`/`res_no_handled_call`, added 2026-12-29) and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; arbitrary-`K` `HasRes`/`Keep_BR` without a K-side `ensures` assumption (`ResK` proves `has_res_K`/`HasResR_K` for every `K` with `KZeroOK K` and refutes unrestricted arbitrary-K `HasResR` at the leaf via `hasresR_leaf_K_bad_false`), arbitrary-program `L3ModelL3R`/`HypToyL3R` (unrestricted legacy `L3ModelL3` at the leaf not refuted), the cell-level H1 iff/countermodel (blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier state `g`) threading (`H1StepMatch` 9 proves the all-constructor `StepMatchPossible` wrapper and `StepBMatchPossible`; `H1StepSound` 6 threads model-level `AllowSoundSt` through both; call/return semantics are `CtxPossible_call`/`CtxPossible_return`) (all four P-code tables have concrete `ResProof`/`ResRow` instances at `modelT`), old `codeP0`–`codeP3` inhabitants (P0–P3 threshold realizations unachieved), `ResKModel`/`ResKReplay`/`ResKLeaf` add model instances, old-step replay and leaf `K_unit` replay, `L2SimBridge` 8 proves the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge under explicit `FlatCallBudget`/`FlatCallBudgetIndirect` guards plus `callFitsState_calls`/`callFitsState_calls_of_le` (canonical direct call-step `CallFitsState` iff the stack-credit guard) (canonical `brMirCallsStep` only; guard derivation from a run reverted at the 18 GiB cap), `L2SimBudget` 2 at `ca72f75` adds `callFitsState_brMirCallsStep` and `runB_step_match` (single-step `RunB` → `StepBMatchPossible`; `L2SimBridge.brMirCallsStep` `pub`), `L2SimValidR` 1 / `L2SimValidRLeaf` 1 give the `InToyR` B4 port and leaf instance, the flat call-budget guard derivation and compiled flat/tree simulation (`L2SimHalting` 17 proves the non-degenerate halting `l2simHalting`) remain open, and `NotStackExhaustStep` and executable/MIR correspondence remain open." No "M1 green". |
| 5 | `V` is a relation; executable checker future work. | Must claim | "A checker relation `V(φ,E,π,ρ)` over a toy ISA; the finite certificate, decoder, boolean check and `Dec` instance are future work." Must not say "decidable checker validates" or "N1 fixtures return false". |
| 6 | Analyzer untrusted; checker is trust boundary. | Must claim | "The analyzer is untrusted; the checker relation is the trust boundary (executable form future work)." Must not say "the analyzer is verified". |
| 7 | Runtime handshake design. | Must claim (hedged) | "A trusted preamble checks the effective claimed room after `claim_stack` against `B + E_rt + E_sig` and exits `exit_group(H_fail)` before `main`; refusal is outside every contract." Must not say "verified/checked handshake" or "confirms memory covers the budget". |
| 8 | `E_rt` algebra. | Must claim | Option A `S0 − r15 ≥ B_root + 16 + E_sig`; Option B `S0 − C ≥ B_root + 4112 + 16 + E_sig`; equivalent; `reserve` counted once; `ENTRY_BYTES = 16`; `BYTES_ABOVE_PATH` is above entry and not in below-entry `E_rt`; `E_rt` measured/`[check]`; default `B_root = rlimit − E_rt − E_sig`. Must not use `S0 − r15` with `E_rt = reserve + 16` (double count) or default `B = 8 MiB`. |
| 9 | vDSO. | Must claim | "Pre-main vDSO path is covered by `reserve = 4112`; user-code `clock_gettime` at depth needs a 4096-byte pseudo-frame charge or routing through reserve; open." Must not say "vDSO covered by reserve for all calls". |
| 10 | Probe/move-first rule. | Must claim | "`claim_stack`'s probe maps the claimed span; `L2.probe` must prove in-span access and bound the move-first window (`MakeRoom`/`OpenFrame`) ≤ `reserve` or test-first." Must not claim a page-touch rule is already proved or that it is needed for the claimed span. |
| 11 | "from contracts to machine code" / old title. | Must not (current) | Use *Specifying and Mechanizing Stack-Bounded Totality*; no machine-code pipeline yet. |
| 12 | "We prove Theorem 1." | Must not | "We state Specification S1 (target theorem) and mechanize a core." |
| 13 | "The logic proves the weighted sum along every active chain." | Must not | "The judgment tracks an allowance index; `has_res` is proved for `K_toy`, for arbitrary `K` with `KZeroOK K` in `ResK` (and refuted without a K-side `ensures` assumption at the leaf), and the real `L1.replay`/`L3` link is missing." |
| 14 | "Loops and recursion are handled." | Must not | "Finite unrolling and structural recursion are mechanized; `Leads`/`Measure` are future work; loops are bounded." |
| 15 | "The `Allow` cell enforces no free restore." | Must not (as real-system theorem) | "The toy ghost-cell pile (`Allow` 6) blocks the old `Ghost.change` restore term and `d_call.spend` is consumed by `step_match_enter`/`ResCtx`; `ResourcesInst.antt` (25) constructs concrete closed `modelR : Resources` and `modelT : Table ℕ` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates `allowModel`/`allowModel_zero`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32 moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`, closing the H1 'no concrete semantic model instance' residual; `H1Link.antt` (34 at `f529373`, 33 at `76e1a9f`; adds `AllowSoundSt_used`) adds concrete carrier semantics `AllowHolds n g` on `modelR.Carrier`, `AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSound`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level stack-credit link from `Allow modelT n` to `StackThread.used`/`B`; the cell-level iff/countermodel for the old restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch` 9 and model-level `AllowSoundSt` is threaded through both by `H1StepSound` 6; call/return semantics are `CtxPossible_call`/`CtxPossible_return`; `ResK` 43 proves arbitrary-K `HasRes` under `KZeroOK` and refutes it without a K-side `ensures` assumption at the leaf; `L2SimHalting` 17 proves the non-degenerate halting `l2simHalting`) remain open; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)." Vacuity findings: legacy `InToy` is proved uninhabited (`ToyProgram.intoy_uninhabited`), so legacy-`InToy` theorems (`has_res`, `step_match`/`run_match`, `Witness`, `Theorem1`'s `in_toy`) are vacuous; `Vacuity.antt` proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Keep_BE` for `leafProgram` empty for all `K`/`B` (`keepBE_leaf_false`), `Keep_B` at `B = 0` empty, leaf `henter` empty, and `HasRes`/`HasResNoFaults` inhabited only vacuously. |
| 16 | "The handshake confirms memory covers the budget." | Must not | "The handshake checks the limit/claimed span; memory availability (E7) is an environment premise; overcommit/cgroup can still OOM." (R3-01) |
| 17 | "The handshake is proved on real Linux." | Must not | "The preamble is trusted; the model/runtime effective-room lemma is `[check]`." |
| 18 | "Simulation/step repertoire is complete." | Must not | "`project_step` runs decorated→MIR; `Replay.antt` adds `StackStepE` (`performs`/`violates`/`calls_platform`/`misuses_platform`/`cleans_up`/`wakes_up`/`exhausts_any`) and proves `replay_step`/`replay_run` conditional on `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FairMIR`; `allocate_stack`/`find_thread_local` are not per-call charges and `Keep_BE` is not linked to `has_res`." (R1-02, R1-03) |
| 19 | "`⊢_res` extends the existing Logic triples / `L1.toLogic` holds." | Must not (yet) | "`ResProof` carries no old `⊢` derivation; make it carry one (or a `Claim`/`Fold` component) and prove `L1.toLogic`." (R1-14) |
| 20 | "`Side` is closed arithmetic." | Must not | "`Side(w,B,params)` is a ∀-input arithmetic obligation; at `φ` it is checked under `requires`; no `Side` record or symbolic theorem yet." (R1-07) |
| 21 | "`TableAgree`/`Cover`/`IsBuiltFrom_φ`/`L2.agree` hold." | Must not | "`L3.antt` defines toy records for `TableAgree`/`IsBuiltFrom_φ`/`MeetsClaim_φ`/`Handshake_code`/`Handshake_ok`/`Side`/`NoResidualAbort`; `ConcreteT1`/`PortR2`/`LeafClose`/`L3Closure` give concrete leaf instances (`leafExec`/`leafHandshakeCode`/`leafBuilt`/`leafInput`/`leafErun`/`lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`l3cSequential`/`l3cMeetsClaim`), `P03Concrete` gives concrete MIR `Program`s `p0Program`/`puProgram` (not real ELF images), and `Vacuity` gives inhabited witness records; no real `Program`/ELF/run inhabitants exist, `Cover(ρ,crates)` and `L2.agree` are not built, and premise (ii) is a placeholder for real code." (R1-05) |
| 22 | "Final ELF certificate exists / first to reach ELF bytes." | Must not (present/exclusive) | "A certificate relation over a toy ISA; ELF certificate future work. APLAS 2023 verified ELF assemblers and CompCertELF already reach ELF; the delta is binding the stack-weight table to a certificate over the final linked image." (T2) |
| 23 | "First total correctness for a Rust-like language." | Must not (T1) | "Nola/RustHalt (PACMPL 2025) is the first semantic and mechanized foundation for total correctness of Rust; our claim is the resource/abort extension and machine-code binding." |
| 24 | "First certificate/decidable resource bound." | Must not (T3) | "Crary–Weirich (POPL 2000), PCC-for-resources (LADC 2009), ACC (PPDP 2005), translation validation/self-certifying compilation already do resource certificates; we borrow the analyzer/checker pattern; novelty is stack bytes, final image, `TableAgree`, handshake." |
| 25 | "First verified stack model / Stack-Aware stops at single-stack asm." | Must not (T4) | "Nominal/multi-stack CompCert (POPL 2022) and CompCertOC (PLDI 2025) give mature multi-stack/shared-stack models; gap is absolute budgets, contracts, certificates, runtime checks." |
| 26 | "First runtime stack check." | Must not (T5) | "GCC `-fstack-limit-*`, Biswas et al. (CASES 2004), Go, stacker/psm already check/grow at runtime; delta is a check against a proved budget with a specified pre-main refusal outside every contract." |
| 27 | "First object-code/binary stack safety/analysis." | Must not (T6) | "Regehr et al. (TECS 2005) and AbsInt StackAnalyzer (SAFECOMP 2014) give absolute object-code stack bounds with trusted analyses; no certificate, contract logic, or handshake." |
| 28 | "First vacuity work for Rust contracts." | Must not (T7) | "Clouthier (2026 preprint) decides specification-level vacuity/satisfiability/completeness for Rust/Kani; our notion is abort-path vacuity of a total contract; cite as preprint, distinct." |
| 29 | "Verus has no termination/resource awareness." | Must not (T8) | Quote current Verus: "panic free, modulo resource exhaustion"; "decreases clauses ... lightweight termination checking, not a guarantee of program termination"; "does not verify the absence of resource exhaustion ... memory or stack space." |
| 30 | "First stack analysis / first verified resource analysis / first translation validator / first verified stack bounds." | Must not | Every ingredient individually is prior art (see §8). |
| 31 | "All vacuity removed / `total` now guarantees progress for every program." | Must not | "Progress requires satisfiable `requires`, `K.total = some A`, `NoResidualAbort(K,p)`, a feasible environment and a fair non-killed run; heap/table/type/panic/threads/FFI remain." |
| 32 | "Every fair run including SIGKILL satisfies `ensures`." | Must not | "Externally killed runs get `always`/`limit`/`has_not_crashed` and an `Explanation` only, per `MeetsClaim`." |
| 33 | "Preamble failure satisfies the contract / `H_fail` is a reserved status." | Must not | "Pre-main launch-failure outcome outside the claim; `H_fail` is not a reserved numeric status (any `u8` return is legal); use a stderr marker/`always` clause." (R3-09) |
| 34 | "`find_thread_local` is a per-call frame charge in `φ(f)`." | Must not | "In this backend `main` reads the static copy with `r14 = 0`; a spawned thread's copy is `locals_size` at thread start; charge TLS to `locals_size`/thread startup, not `φ(f)`." (D2) |
| 35 | "`stack_overflow` is `CLOSED_BY_THEOREM` / `CLOSED_FOR_TOY_SUBSET_ONLY`." | Must not | `ResKModel`/`ResKReplay`/`ResKLeaf` add `K_unit`/model instances, old-step arbitrary-`K` replay and the leaf `K_unit` replay only (arbitrary `Keep_BE_R` stays false); `L2SimBridge` assumes explicit `FlatCallBudget`/`FlatCallBudgetIndirect` guards and concludes only canonical `brMirCallsStep`; `L2SimValidR`/`L2SimValidRLeaf` give the `InToyR` B4 port and leaf instance. "`has_res` is proved for `K_toy` over `InToyR` and vacuously under legacy `InToy`; `LeafClose` closes the leaf `NoResidualAbort K_toy leafProgram` and proves the fully closed leaf theorem `theorem1_leaf_toy_R_closed`/`_closed_keep`; `L3Closure` (52 at `f529373`; 49 at `aaabd75`; adds `l3cMeetsClaim_gen` + projections) refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf and inhabits `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ` there; `ResourcesInst` supplies a concrete `Resources`/`Table` model instance (model-only) with `P1_model`–`P3_model` (P2 per-`x`) and `rowP0_model`–`rowP3_model`; `P03Concrete` proves old `codeP0`–`codeP3` blocked and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` (P0–P3 threshold realizations unachieved); arbitrary-`K` `HasRes` without a K-side `ensures` assumption (proved under `KZeroOK` by `ResK` 43, refuted without it at the leaf), the remaining H1 residuals (cell-level iff/countermodel and concrete-state `AllowSound` (specific carrier state `g`) threading; the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch` 9 and model-level `AllowSoundSt` is threaded through both by `H1StepSound` 6; possibility-level link proved in `H1Link.antt` 34; the non-degenerate halting `l2simHalting` is in `L2SimHalting` 17) and the real-system link remain open, so use `DEFINED_NOT_LINKED` / `OPEN_PENDING_HAS_RES`." |
| 36 | "`valid_sound` proves fault-freedom / connects to `Keep_B` / `fixtValid` is a checker run." | Must not | "`valid_sound` constrains live states only; faulted runs satisfy it vacuously; no `NoCallFault` premise, no `Keep_B` link; `Valid.frame`/`Valid.probe` unused in base `valid_sound`; `fixtValid` is a `Valid` proof fixture, not a checker acceptance. `L2Sim.antt` proves `valid_sound_to_no_stack_fault` conditional on `L2Sim` (the original `l2simCall` inhabitant is degenerate; `L2SimHalting` 17 adds the non-degenerate halting `l2simHalting`)." |
| 39 | "The leaf `NoResidualAbort` is open / no concrete leaf `MIRRun`/`IsFair`/`Starts_B` / universal `is_built`/`handshake_code` is the remaining gap." | Must not (stale after `LeafClose`) | "`LeafClose.antt` proves `lcLeafNoResidual : NoResidualAbort K_toy leafProgram`, supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, refutes the universal `is_built`/`handshake_code` fields over `Exec` (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake`), and proves the fully closed `theorem1_leaf_toy_R_closed`/`_closed_keep`; `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed because their universal fields are false." |
| 40 | "No concrete semantic `Resources`/`Table` model instance exists / `Allow`'s table is only a section parameter." | Must not (stale after `ResourcesInst`) | "`ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs closed `modelR : Resources` and `modelT : Table ⦃R = modelR⦄ ℕ` from the trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates `allowModel`/`allowModel_zero`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32 moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`; `H1Link.antt` (34 at `f529373`, 33 at `76e1a9f`; adds `AllowSoundSt_used`) adds concrete carrier `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSound`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level stack-credit link from `Allow modelT n` to `StackThread.used`/`B`; the residual caveats are the cell-level iff/countermodel for the old restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible`/`StepBMatchPossible` are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` is threaded through both by `H1StepSound.antt` 2; call/return semantics are `CtxPossible_call`/`CtxPossible_return`); universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`) by the 1735 batch; `ResK` 43 proves arbitrary-K `HasRes` under `KZeroOK` and refutes it without a K-side `ensures` assumption at the leaf; `L2SimHalting` 17 proves the non-degenerate halting `l2simHalting`." |
| 41 | "`HypToyL3R`/`HypL3R`/`L3ModelL3R` at the leaf are open / `L3Closure` proves them." | Must not | "`L3Closure.antt` (52 at `f529373`; 49 at `aaabd75`; adds `l3cMeetsClaim_gen` + projections) refutes `HypToyL3R`/`HypL3R` at the leaf via the empty-preamble `lcBadExec` (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`) and `L3ModelL3R` at the leaf via the aborting run `l3cErunAbort` (`l3cNotL3ModelL3R`); it inhabits `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`) and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), and supplies returned-run-restricted `L3ModelL3R`/legacy witnesses (`l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`) and `l3cLeafConcl`; unrestricted legacy `L3ModelL3` at the leaf is not refuted, and arbitrary-program `L3ModelL3R` remains open." |
| 42 | "Old `codeP0`–`codeP3` have concrete `InToyR` inhabitants / `P03Concrete` proves P0–P3 thresholds for concrete programs." | Must not (stale after `P03Concrete`) | "`P03Concrete.antt` (83, commit `4c6d887`) proves old `codeP0`–`codeP3` cannot get concrete `InToyR` inhabitants — a concrete MIR `Statement.call` denotation continues with `finish_with` (returns `ret0` for `u8`, `node fault` for ill-typed values), while `ToyCodeW.tw_call`/`ToyCodeA.ta_call` only allow constant continuations `call_tree g args (λ _. t)`; P0 is formally blocked (`p0_no_codeP0`/`p0_not_intoy_nil`), P1–P3 blockers are documented (handled-call obstruction; P2 recursion calls; P1 state-dependent `loop3`; P3 `choose (fin 1)` not MIR-producible), and a new non-empty-argument `InToyR` inhabitant `puInToy` is supplied with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold realizations for concrete programs remain unachieved, and `pu_keep_R`/`puHasRes` code is trivial `ret0` with no concrete `Runs_B`/fair run for `puProgram`." |
| 43 | "H1 semantic link is fully proved / `H1Link` settles the cell-level iff and the `step_match_enter` wrapper theorem." | Must not (overclaim after `H1Link`) | `ResKModel` 14 / `ResKReplay` 5 / `ResKLeaf` 1 add model instances, old-step arbitrary-`K` replay and leaf `K_unit` replay; `L2SimBridge` 5 adds the generic all-step bridge under explicit guards (canonical `brMirCallsStep` only), and `L2SimValidR` 1 / `L2SimValidRLeaf` 1 give the `InToyR` B4 port and leaf instance. "`H1Link.antt` (34 at `f529373`, 33 at commit `76e1a9f`; adds `AllowSoundSt_used`, with `AllowSoundSt_of_credit` reverted at 18431.5–18431.9 MB allocation failure) adds concrete carrier semantics `AllowHolds n g` on `modelR.Carrier`, `AllowPossible n := Possible (Allow modelT n)`, `allow_possible : (n) → AllowPossible n`, carrier moves `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`, credit `AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`, weakening `AllowPossible_drop`/`AllowPossible_drop_model`, and the `Saved`/`CtxPossible` split/rejoin invariant (`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`CtxPossible_allow`/`model_ctx_nil`), proving the possibility-level stack-credit link from `Allow modelT n` to `StackThread.used`/`B`. Still open: cell-level iff ('`Allow modelT n` iff cells `0..n-1`') and semantic countermodel for the old restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted lemma — public `holds_table_cells`, public carrier access/constructor, or public `not_restore` — in `research/h1-link-2026-12-25.md`), and concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` is threaded through both by `H1StepSound.antt` 2; call/return semantics are `CtxPossible_call`/`CtxPossible_return`); `ResK` 43 adds the `KZeroOK` arbitrary-K layer and leaf refutation; `L2SimHalting` 17 adds the non-degenerate halting `l2simHalting`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)." |
| 37 | "`Keep_B` is the paper's full `Keep^B_K`." | Must not | "Toy `Keep_B` omits `Effects`/`Allowed` and the partial-claim `ensures` clause; `FairB` is not `IsFair`." (R2-04, R2-08) |
| 38 | "Toy thresholds 96/112/`64+(x+1)·32`/8256/104 are real bounds." | Must not | "Toy-only numbers; they under-count return slots and alignment; label every occurrence toy (R1-08)." |
