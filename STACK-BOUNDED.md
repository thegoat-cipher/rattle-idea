# STACK-BOUNDED — M1 partial manifest (design stage)

This is a **design-stage M1 partial manifest, not a generated build output.** It adapts the
`STACK-BOUNDED` schema of [`evaluation-plan.md`](evaluation-plan.md) §11 to record what the
toy AnTT library in [`m1/rattle/logic/stack/`](m1/rattle/logic/stack/) checks and what it
assumes. It does **not** claim that the real RQ1 theorem, handshake, runtime preamble,
certificate checker, `IsBuiltFrom_φ`, or E1–E10 harness exist or are proved; those are listed
as obligations. M1 is not green — see [`m1-status.md`](m1-status.md). Refreshed 2026-12-30
(twenty-fifth pass) for the **1915-declaration, 41-module** check at HEAD `e54370b` (library
commit `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3; docs/artifact at `e54370b`: 3 public lemmas from `sw-lemmas` → 1909 (`H1Link` 36 → 37 `AllowSoundSt_credit`, `L2SimBridge` 6 → 8 `callFitsState_calls`/`callFitsState_calls_of_le`), then 3 public lemmas from `sw-lemmas2` → 1912 (`H1Link` 37 → 38 `AllowSoundSt_used_credit`, `H1StepSound` 2 → 4 `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit`), then 3 public lemmas from `sw-lemmas3` → 1915 (`H1Link` 38 → 39 `AllowSoundSt_calls_credit`, `H1StepSound` 4 → 6 `stepMatch_used_le`/`stepBMatch_used_le`); on `0773c1c` docs on
`393189d` on `2f972ab` trim imports: 890 unused names across 29 files, `use` lines only, 0
declaration changes, 0 warnings; canonical wrapper check exit 0, 41 modules / 1915
declarations admitted, 0 rejected, 0 holes, 229 dependency modules elaborated, 0 warnings,
peak process/job **18431.2 MB** at the 18.0 GB cap; 2026-12-29 additions: `L3Closure` +2
→ 54 `l3cMeetsClaim_gen_K`/`l3cMeetsClaim_always`, `LeafK` +1 → 26
`theorem1_leaf_K_erun_ok`, `H1Link` +1 → 35 `AllowSoundSt_of_credit`, proof6 `AllowSoundSt_calls_used` (→ 36), `Term`
visibility-only `pub` marks `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`, `P03Concrete`
+13 → 96 formal blocker package for old `codeP1`–`codeP3` (`toyA_call_const`,
`codeP1_zero_shape`, `codeP2_zero_shape`, `codeP2_base_shape`, `codeP2_rec_shape`,
`codeP3_zero_shape`, `codeP1_enter_required`, `codeP2_enter_required`,
`codeP3_enter_required`, private `res_root_not_fault`/`res_at_call_next`, public
`res_no_fault`/`res_no_handled_call`, pub `pc_no_toyA_at_call` and proof6 pub `p0_not_intoy_nil`), `L2SimBridge` +1 → 6
`flatCallBudget_of_succ` + visibility-only `pub` marks `StackMachine.project_step`/
`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/
`valid_used`, `L2SimBudget.project_calls_callFits` reverted at `memory allocation of 4718592
bytes failed`/peak 18429.4 MB; cert-checker 838/838 tests round 10 + red-team round 10 + red-team round 10b + red-team round 10c + red-team round 10d integrated (round 10: rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups, +43 `tests/test_round10_decoder.py`; red-team round 10: 9 soundness bug classes fixed RT10-1..RT10-9, +22 `tests/test_redteam_round10.py`; red-team round 10b: 4 soundness bug classes fixed, +15 `tests/test_redteam_round10b.py` (one stale unsound expectation updated in `tests/test_rbp_fallback_ops.py`); red-team round 10c: 4 soundness bug classes fixed (xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation), +18 `tests/test_redteam_round10c.py`; red-team round 10d: 8 finding groups fixed (ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched mov rsp,reg restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance), +32 `tests/test_redteam_round10d.py` (3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`); reports `research/checker-round10-2026-12-30.md`, `research/redteam-round10-2026-12-30.md`, `research/integrate4-round10-2026-12-30.md`, `research/redteam-round10b-2026-12-30.md`, `research/redteam-round10c-2026-12-30.md`, `research/redteam-round10d-2026-12-30.md`); eval 125 rows = 69 pass / 0 fail / 56 blocked (E7-SUITE 838, tests_sha256=309f881f86bc); artifact
`M1-toy-partial-1915`, **282 checksum entries now, including `research/docs-806-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md` and `research/redteam-round10d-2026-12-30.md`; 283 after `research/docs-838-2026-12-30.md`**; 2026-12-30 `sw-lemmas` adds `L2SimBridge` 8 `callFitsState_calls`/`callFitsState_calls_of_le` and `H1Link` 37 `AllowSoundSt_credit` (→ 1909), then `sw-lemmas2` adds `H1Link` 38 `AllowSoundSt_used_credit` and `H1StepSound` 4 `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit` (→ 1912), then `sw-lemmas3` adds `H1Link` 39 `AllowSoundSt_calls_credit` and `H1StepSound` 6 `stepMatch_used_le`/`stepBMatch_used_le` (→ 1915); reports `research/sw-lemmas-2026-12-30.md`, `research/sw-lemmas2-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md`, `research/docs-773-2026-12-30.md`, `research/docs-1912-2026-12-30.md`, `research/redteam-round10b-2026-12-30.md`, `research/docs-788-2026-12-30.md`, `research/redteam-round10c-2026-12-30.md`, `research/docs-806-2026-12-30.md`, `research/redteam-round10d-2026-12-30.md`, `research/docs-838-2026-12-30.md`, `research/docs-1909-2026-12-30.md`, `research/docs-1906-2026-12-29.md`, `research/docs-1906-round9-2026-12-29.md`,
`research/redteam-round8-2026-12-29.md`, `research/checker-elf-exec-2026-12-29.md`,
`research/checker-round9-2026-12-29.md`, `research/checker-round9-decoder-2026-12-29.md`,
`research/redteam-round9-2026-12-29.md`,
`research/checker-round7-2026-12-29.md`, `research/redteam-constprop-2026-12-29.md`,
`research/redteam-elf-2026-12-29.md`, `research/checker-round8-2026-12-29.md`,
`research/checker-e7-prep-2026-12-29.md`,
`research/leafk2-2026-12-29.md`, `research/h1link2-2026-12-29.md`, `research/proof6-2026-12-29.md`,
`research/aux-p2-2026-12-29.md`, `research/p03-realizability-2026-12-29.md`,
`research/l2sim4-2026-12-29.md` (nineteenth pass, `research/docs-1906-round9-2026-12-29.md`; library unchanged 41/1906 at HEAD `393189d`): red-team round 8 (`research/redteam-round8-2026-12-29.md`, +25 tests) rejects register-offset memory BT/BTS/BTC, keeps OtherRbpWrite memory metadata, preserves VEX `mulx` `extra_writes`; static non-PIE ET_EXEC + static-only E7 prepare script (`research/checker-elf-exec-2026-12-29.md`, +12 tests); round 9 legacy SSE decoder coverage (`research/checker-round9-2026-12-29.md`, `research/checker-round9-decoder-2026-12-29.md`, +19 tests); red-team round 9 analyzer/provenance fixes (`research/redteam-round9-2026-12-29.md`, +18 tests; `Instr.raw_load` plain-64-bit-mov RIP provenance, `prov` popped via `_written_gprs`); final cert-checker **708/708 tests**; artifact `M1-toy-partial-1906`, **263** checksum entries; reports `research/redteam-round8-2026-12-29.md`, `research/checker-elf-exec-2026-12-29.md`, `research/checker-round9-2026-12-29.md`, `research/checker-round9-decoder-2026-12-29.md`, `research/redteam-round9-2026-12-29.md`, `research/docs-1906-round9-2026-12-29.md`; on `a1679d9` on `aa661f6` on `ca72f75` on
`518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on
`0034605` on `66ca182` on `7a793f8` on `25465b6` on `d5b4e30` on `ed3fd28` on `7826f32` on
`a908441` on `71713cc` on `d29e743`, docs/artifact at `393189d`): round 3 (`5d4a10b`, 457) merged
`Term`, `Witness` + `Theorem1`, the `Allow` pile with split/rejoin and the L2 additions; the
post-round-3 modules are `L3.antt` (50, `7dc9e27`), `L2Sim.antt` (54, `98f051d`), `Replay.antt`
(79 → 85, `0409a1e`/`503de89`) and `HasRes.antt` (89 → 90, `97877a3`/`503de89`); the late batch
(`ba8b7c2`) adds `Theorem1Closed.antt` (14 → 12) and `Theorem1L3.antt` (7) and grows
`Theorem1.antt` 13 → 16 (`T1Hyp_toy`, `T1Hyp_close`, `theorem1_restricted_closed`). The 989
batch adds `ToyProgram.antt` (35, `9e0d50b`: concrete leaf `Program`, `intoy_uninhabited`),
`L2SimInhabit.antt` (47, `9e0d50b`: degenerate `l2simCall`), `InToyFix.antt` (60, `503de89`:
inhabited wrapper-aware `InToyR`, `leafResProof`) and `KeepBE.antt` (89, `503de89`: per-run
`replay_has_res`, fairness bridge, credit `CallFits`, `keep_BE_false`). The 1341 batch adds
`ConcreteT1.antt` (87, `ff8908f`: concrete leaf run `leafRun`/`leafStarts`/`leafFair`/
`leafRuns`, `leafKeepConcrete`, concrete leaf `ResProof`s and L3 fields, `T1HypR_toy`,
`theorem1_leaf_toy`), `PortR.antt` (171, `a116825`: `InToyR` port of `step_match`/`run_match`/
`root_lm`/`HasRes`/`has_res` with concrete `leaf_keep_R`/`leaf_keep_tables_R`) with `InToyFix`
60 → 62 (`ToyCodeA`/`CodeAdm`/`InToyR.code_adm`), and `Vacuity.antt` (92, `d75d952`:
emptiness/inhabitation audit). The 1465 batch (commit `1f3068e`) adds `PortR2.antt` (124:
`InToyR` toy invariant, old-only replay/`Keep_BR`/fairness bridge, Theorem 1 over `InToyR`,
concrete `theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy leafProgram` remaining,
sharp `B = 64` `Keep_BR` threshold at the leaf) with visibility-only `pub` marks in
`PortR`/`ConcreteT1`/`Theorem1L3`/`Witness` and `pub mod PortR2` in `Lib`; legacy
`KeepBE`/`Replay`/`Theorem1`/`Theorem1Closed`/`Theorem1L3` are intact and legacy-`InToy` shaped.
The 1545 batch (commit `8f8487a`) adds `LeafClose.antt` (80: finite-reachability
`lcLeafNoResidual : NoResidualAbort K_toy leafProgram`; refutation of the universal
`is_built`/`handshake_code` fields with exact obstruction `lcEmptyPreambleNoHandshake` and
strongest variant `lcIsBuiltToHandshake`; concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/
`lcStartsB`/`lcMirNoStackExhaust`; `lcLeafReplay`; fully closed `theorem1_leaf_toy_R_closed`/
`theorem1_leaf_toy_R_closed_keep`) plus `pub mod LeafClose` in `Lib`; no other file changed.
The 1562 batch (commit `30e077f`) adds `ResourcesInst.antt` (17: concrete `modelW = a_table ℕ
zero`, `model = build_model modelW` from trusted `RattleSep.Proofs.Model`, closed
`modelR : Resources`, `modelResources`, `modelT : Table ⦃R = modelR⦄ ℕ`; `allowModel`/
`allowModel_zero`; `allow_spend_model`/`allow_split_model`/`allow_rejoin_model` and ground
96/32 moves; `res_ret_model`, `P0_model`, `leaf_keep_R_model : Keep_BR PortNilArgs leafProgram
port_zero_w K_toy 64`, `has_res_model`) plus `pub mod ResourcesInst` in `Lib`; dependency
modules 180 → 229. This closes H1's specific audit residual "no semantic `Resources`/`Table`
model instance is constructed"; the semantic link from `Allow modelT n` to
`StackThread.used`/`B`/`w` remained open at that batch (the model is the trusted generic
model, not a bespoke interpretation of the toy's allowance cells; the 1734 batch below adds
`H1Link.antt` with the concrete carrier semantics, the `AllowSoundSt`/`model_live_sound`
stack-credit link and the `Saved`/`CtxPossible` split/rejoin invariant, leaving the
cell-level iff/countermodel and concrete-state `AllowSound` threading open; the all-constructor `StepMatchPossible` wrapper is proved in `H1StepMatch.antt` 8 → 9, `StepBMatchPossible` added in `fa9c8f9`, and model-level `AllowSoundSt` threading through live-to-live `StepMatchPossible`/`StepBMatchPossible` steps in `H1StepSound.antt` 2); the
1701 batch (commit `1270a29`) adds `P1_model`/`P2_model`/`P3_model`/`rowP0_model`–`rowP3_model`
(see below).
The 1611 batch (commit `aaabd75`) adds `L3Closure.antt` (49: at the leaf, `HypToyL3R`/`HypL3R`
refuted by the empty-preamble `lcBadExec` via `l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/
`l3cNotHypL3R`; `LeafHypPointed`/`l3cLeafHypPointed` and `T1CoreR`/`l3cLeafCore` inhabited;
`L3ModelL3R` at the leaf refuted via the aborting run `l3cErunAbort` (`l3cNotL3ModelL3R`);
returned-run-restricted witnesses `l3cModelR_returned`/`l3cLegacyModel_returned`/
`l3cLeafWitnessLegacy`; `SequentialSubset leafProgram` inhabited (`l3cSequential`) with the
universal refuted (`l3cNotUniversalSequential`); `MeetsClaim_φ leafProgram zero K_toy 64
leafExec` inhabited (`l3cMeetsClaim`); `l3cLeafConcl`, `l3cTheorem1_leaf_from_L3m_only`,
`l3cTheorem1_l3_toy_R_leaf`, `l3cLeafFromL3_empty`) plus `pub mod L3Closure` in `Lib` and
visibility-only `pub` marks in `ConcreteT1` (`leafHandshakeCode`, `leafBuilt`, `leafEndsShape`),
`LeafClose` (`lcS0`, `lcStepReach`, `lcStepsReach`, `lcStartEq`, `lcLeafNoResidual`,
`lcNotUniversalHandshake`, `lcNotUniversalBuilt`) and `PortR2` (`HypL3R`). Still open at the
leaf: unrestricted legacy `L3ModelL3` is not refuted (needs `Runs_B`-uninhabited for singleton
`ToyArgs`); arbitrary-program `L3ModelL3R`, arbitrary-`K` `Keep_B`/`HasRes`, and the `L2Sim`
bridge remain open. The 1694 batch (commit `4c6d887`) adds `P03Concrete.antt` (83: concrete P0
MIR `Program` `p0Program` with exact denotation `pc_denotation`/`p0_enter_eq`; handled-
continuation values `pc_Cfinal_bool : pc_Cfinal (bool true) ≡ node fault` and
`pc_Cfinal_ret0 : pc_Cfinal ret0v ≡ ret0`; formal blockers `p0_no_codeP0` and
`p0_not_intoy_nil : (code) (Admitted) → Admitted [] → InToyR p0Program code Admitted → ⊥`;
new concrete non-vacuous `InToyR` inhabitant with non-empty arguments `puInToy : InToyR
puProgram puBody OneU8` (`OneU8 args = args ≡ (ret0v ∷ [])`), `puRequires : RequiresToyR
OneU8 puInv`, `puResProof`, `pu_keep_R : (B : ℕ) → Keep_BR OneU8 puProgram pu_zero_w K_toy B`
via `PortR.has_res`, `puHasRes` via `PortR.has_res_HasRes`) plus visibility-only `pub wrap` in
`InToyFix` (62 declarations unchanged) and `pub mod P03Concrete` in `Lib`. Finding: old
`codeP0`–`codeP3` cannot get concrete `InToyR` inhabitants — a concrete MIR `Statement.call`
denotation continues with `finish_with` (returns `ret0` for `u8`, `node fault` for ill-typed
values), while `ToyCodeW.tw_call`/`ToyCodeA.ta_call` only allow constant continuations
`call_tree g args (λ _. t)`; P0 is formally blocked (`p0_no_codeP0`/`p0_not_intoy_nil`), and
P1–P3 blockers are documented (handled-call obstruction; P2 recursion calls; P1
state-dependent `loop3`; P3 `choose (fin 1)` not producible by the MIR denotation). P0–P3
threshold realizations for concrete programs remain unachieved; `pu_keep_R`/`puHasRes` are
non-vacuous but their code is trivial `ret0` and no concrete `Runs_B`/fair run for `puProgram`
is supplied. No trusted file edited.
The 1701 batch (commit `1270a29`) grows `ResourcesInst.antt` 17 → 24 with `P1_model` (all
`B ≥ 112`), `P2_model` (per-`x`, `x < 256`, `B ≥ 64 + (x + 1) * 32`), `P3_model` (all
`B ≥ 104`) and the four root rows `rowP0_model`–`rowP3_model` over `modelR`/`modelT`
(report [`research/modelp-2026-12-25.md`](research/modelp-2026-12-25.md)); all four P-code
tables now have concrete `ResProof`/`ResRow` instances over `modelR`/`modelT`. The 1734 batch (commit
`76e1a9f`) adds the new module `H1Link.antt` (33) and `pub mod H1Link` in `Lib` (27
re-exported modules; `Lib` is module 28): concrete carrier semantics `AllowHolds n g` on
`modelR.Carrier`, `AllowPossible n := Possible (Allow modelT n)`, `allow_possible : (n : ℕ) →
AllowPossible n` (from `model.1.2` via `fresh_supply_zero`/`split_supply`/`split_fresh`),
`drop_cells`/`allow_drop`, missing-cell weakening `AllowPossible_drop`/`AllowPossible_drop_model`,
carrier moves `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`,
credit link `AllowCredit`/`AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/
`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`, `LivePossible`/`LivePossible_sound`/
`MatchPossible`, and the `Saved`/`CtxPossible` split/rejoin context invariant
(`CtxPossible_allow`/`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/
`model_ctx_nil`); still open: cell-level iff ("`Allow modelT n` iff cells `0..n-1`") and
semantic countermodel for the old restore (blocked: `RattleSep.Proofs.Model` exports only
`build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted lemma in
[`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)) and concrete-state
`AllowSound` (specific carrier state `g`) threading; the all-constructor
`step_match_enter` wrapper theorem `StepMatchPossible` is proved in `H1StepMatch.antt` 8 → 9
(split constructor-lemma route; the single-term attempt hit `ResourceLimit` at 18 and 20 GiB;
`StepBMatchPossible` added at `fa9c8f9`), model-level `AllowSoundSt` threading through
live-to-live steps is proved in `H1StepSound.antt` 2, and call/return semantics are
`CtxPossible_call`/`CtxPossible_return`. No trusted file edited.
The 1735 batch (commit `b3d0f13`) makes `Toy.P2_universal` `pub` and grows
`ResourcesInst.antt` 24 → 25 with
`P2_universal_model : (B : ℕ) → 8256 ≤ B → ResProof ⦃R = modelR⦄ modelT toy_w codeP2 K_toy
ToyArgs B` (`= P2_universal ⦃R = modelR⦄ modelT`); universal P2 at 8256 is added as
`P2_universal_model` (`Toy.P2_universal` is now `pub`); no new module, no `Lib.antt` change,
no trusted file edited.
The 2026-12-26 batch adds `ResK.antt` (43: `KZeroOK`, `resproof_ignore_K`, generic
`has_res_K`/`HasResR_K`/`has_res_HasRes_K`, concrete zero-weight leaf run `zRun`/`zRuns`/
`zEnds`, and `hasresR_leaf_K_bad_false` refuting unrestricted arbitrary-K `HasResR` at the
leaf), `H1StepMatch.antt` (8 → 9: seven per-constructor lemmas + `StepMatchPossible` wrapper,
then `StepBMatchPossible` at `fa9c8f9` for actual and stutter), `H1StepSound.antt` (2, new
module at `fa9c8f9`: `stepMatch_AllowSoundSt`/`stepBMatch_AllowSoundSt` threading model-level
`AllowSoundSt` through every live-to-live `StepMatchPossible`/`StepBMatchPossible` step), and
`L2SimHalting.antt` (17:
non-degenerate `l2simHalting` over halting `leafRun`/`callRun`, `l2simHaltingNoStackFault`,
root-call `valid_phi_leaf_call_fits`, `haltingClosure`), with visibility-only `pub` marks in
`Check`/`ConcreteT1`/`L2SimInhabit` and `pub mod ResK`/`H1StepMatch`/`H1StepSound`/`L2SimHalting` in `Lib`,
reaching 1806 declarations in 32 modules (library commits `90bc832`/`394d91a`/`fa9c8f9`;
reports
[`research/proof-closures-2026-12-26.md`](research/proof-closures-2026-12-26.md),
[`research/arbk-2026-12-26.md`](research/arbk-2026-12-26.md),
[`research/h1-step-sound-2026-12-26.md`](research/h1-step-sound-2026-12-26.md)); `e36a3c4` hardened
`prototype/cert-checker` to 97 tests and refreshed the dry-run eval outputs (report
[`research/checker-hardening-2026-12-26.md`](research/checker-hardening-2026-12-26.md)).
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
cap), `L2SimValidR.antt` (1: `valid_sound_to_no_stack_fault_R`, `InToyR` B4 port) and
`L2SimValidRLeaf.antt` (1: `leaf_valid_sound_to_no_stack_fault_R`), with visibility-only `pub`
marks in `ResK`/`P03Concrete`/`Toy`/`PortR2`/`LeafClose` and six `pub mod` lines in `Lib.antt`
(774 bytes / 42 lines / 37 `pub mod` exports; 37 + `Lib` = 38 modules), reaching **1833
declarations in 38 modules** (reports
[`research/reskmodel-2026-12-26.md`](research/reskmodel-2026-12-26.md),
[`research/reskreplay-2026-12-26.md`](research/reskreplay-2026-12-26.md),
[`research/reskleaf-2026-12-26.md`](research/reskleaf-2026-12-26.md),
[`research/l2sim-generic-2026-12-26.md`](research/l2sim-generic-2026-12-26.md)). The same
commit hardens `prototype/cert-checker` 97 → 125 tests (Rattle frame shape, analyzer
jump-table CFG edges, explicit probes for matched restore drops; reports
[`research/checker-rattleframe-2026-12-26.md`](research/checker-rattleframe-2026-12-26.md),
[`research/checker-analyzer-2026-12-26.md`](research/checker-analyzer-2026-12-26.md)) and
refreshes the dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; results sha256
`febaa63b...`, manifest `ac09c46c...`). The 2026-12-26 fourth batch (commit `061c136` on
`9b2bfae` on `ff924d5`) leaves the library unchanged at 1833/38 and advances
`prototype/cert-checker` 125 → **145 tests** (`tests/test_frame_restore_provenance.py` 20
cases plus two updated frozen assertions): decoder 64-bit `mov GPR,rsp` decodes as
`LeaStackAddr(base="rsp", imm=0, dest_reg=GPR)` (32-bit `mov GPR,esp` still
`unsupported_operand`; pure stack loads record `StackOp.dest_reg`), checker spilled
stack-pointer restore provenance (`mov [slot],reg ... mov reg,[same slot] ... mov rsp,reg`
on a straight-line segment within the 64-instruction lookback with exact static rsp drift
and strict rejects), and targeted rbp fallbacks (`mov rsp,rbp` from `mov rbp,rsp`;
`lea rsp,[rbp+disp]` from in-block `lea rbp,[rsp+d]`/`mov rbp,rsp` when rbp Top, shared by
checker and analyzer); it refreshes the dry-run eval outputs (125 rows = 69 pass / 0 fail /
56 blocked; `E7-SUITE` expected `Ran 145 tests, OK (exit 0)` and `n == 145`; results sha256
`e2057567...`, manifest `1fb8c356...`; reports
[`research/checker-restoreprov-2026-12-26.md`](research/checker-restoreprov-2026-12-26.md),
[`research/docs-145-2026-12-26.md`](research/docs-145-2026-12-26.md)). The runtime report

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
resolution; it refreshes the dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked;
`E7-SUITE` expected `Ran 168 tests, OK (exit 0)` and `n == 168`; results sha256
`824f6fc6...`, manifest `52edc9ab...`; reports
[`research/table-witness-2026-12-26.md`](research/table-witness-2026-12-26.md),
[`research/checker-crossbase-lea-2026-12-26.md`](research/checker-crossbase-lea-2026-12-26.md),
[`research/docs-1851-2026-12-26.md`](research/docs-1851-2026-12-26.md)). The runtime report
[`research/runtime-integration-2026-12-26.md`](research/runtime-integration-2026-12-26.md)
records the 33-file patch in `work-runtime2` (unbuilt; **do not merge yet**); the real-ELF
report [`research/real-elf-2026-12-26.md`](research/real-elf-2026-12-26.md) records no ELF
and zero blocked rows solely on an ELF (P3.5 blocked). No trusted file edited.
The 2026-12-26 sixth batch (commit `7826f32` on `a908441` on `71713cc`) leaves the library
unchanged at 1851 declarations in 39 modules (`TableWitness` 18 stays) and advances
`prototype/cert-checker` 168 -> **195 tests** (`tests/test_pointer_arith.py`, 27 cases;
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
`7c99a8565d0ec9ac4e05d3974a22ed751dbc184291dbd20e767efe84ab16f332`). Reports:
`research/checker-pointerarith-2026-12-26.md`, the documentary-only
`research/e11-tabletop-2026-12-26.md` (manual mapping of `E11-TABLETOP` and
`E11-H-1`..`E11-H-10` to toy/prototype/doc evidence; not execution evidence, not a pass row;
`E11-TABLETOP` stays blocked; eval rows unchanged) and `research/docs-195-2026-12-26.md`.
The artifact package is refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39
modules, 195 cert tests, 187 checksum entries, `RESULT: PASS`).

The 2026-12-26 seventh batch (commit `d5b4e30` on `ed3fd28` on `7826f32`) leaves the library
unchanged at 1851 declarations in 39 modules (`TableWitness` 18 stays) and advances
`prototype/cert-checker` 195 -> **218 tests** (`tests/test_rbp_fallback_ops.py`, 23 cases; one
frozen assertion updated in `tests/test_pointer_arith.py` for the in-block `mov rbp,rsp` gap
fallback; `tests/test_certcheck.py` unchanged `b7f8013c143d`): rbp-Top gap fallback in
checker+analyzer (`_rbp_gap_map` tracks the in-block gap `rbp - rsp`; when rbp is Top but the
gap is known, rbp-based `LeaStackAddr` accesses, direct rbp `StackOp`s, call/jmp `[rbp+disp]`,
probe-witness rbp touches, matched restores and rbp-slot spilled origins resolve via rsp depth
`eff = gap + disp`; P2 window delta `-(gap + disp)`; unmatched rbp Top still `fp_unknown`),
and decoder neutral codegen forms (`xchg` accumulator 90–97 with REX.B/66/REX.W and
`dest_reg`/`extra_writes`, `98`/`99` cbw/cwde/cdqe and cwd/cdq/cqo GPR-write metadata, `9F`
lahf, `9B` wait; `66` allowed on 90–99; bare `F3 90` pause only, REX-prefixed `F3 90`
rejected; endbr64/multi-byte nop covered; `leave` and privileged/runtime forms still
rejected). It refreshes the dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked;
`E7-SUITE` expected `Ran 218 tests, OK (exit 0)` and `n == 218`; results sha256
`d0ab4336d8e341740bb66d895350d925727d7a655b19688bdf601b7072ce799b`, manifest sha256
`bac868b68c80702fe12ea75a8de319dd14681c3a7b9dd1a3d700136830772d94`). Reports:
`research/checker-rbpfallback-ops-2026-12-26.md`, `research/docs-218-2026-12-26.md`. The
artifact package is refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39
modules, 218 cert tests, 190 checksum entries, `RESULT: PASS`). No trusted file edited.

The 2026-12-26 eighth batch (commit `7a793f8` on `25465b6` on `d5b4e30`) leaves the library
unchanged at 1851 declarations in 39 modules (`TableWitness` 18 stays) and advances
`prototype/cert-checker` 218 -> **248 tests** (`tests/test_leave_ripmem.py`, 30 cases; two
frozen `leave` assertions replaced in `tests/test_certcheck.py` by `c8 00 00 00` enter and
`c2 08 00` ret imm16, hash now `1ea045d8b83c` vs old `b7f8013c...`; one frozen `c9`
rejection entry in `tests/test_rbp_fallback_ops.py` replaced by `c8`): explicit `Leave` class
for `C9` with checker/analyzer transfer (`rsp := rbp; pop rbp`; under the checker depth
convention the new depth is `rbp_depth - 8`, rbp resets to Top; saved-rbp read bound
`rbp_hi + 8`; rbp-Top in-block gap fallback; non-singleton interval bounds; P2 window drop
accounting; P3 explicit probe requirement/synthesis via `_leave_drop_amount`),
RIP-relative/absolute non-branch memory metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`,
Neutral with width/read/write/dest/store; branch RIP handling unchanged), and push r/m64
memory (`FF /6`) / pop r/m64 register-memory (`8F /0`) forms with stack source/destination
bounds, red-zone, `fp_unknown` gap fallback and spilled-restore matcher abort on memory pop.
It refreshes the dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE`
expected `Ran 248 tests, OK (exit 0)` and `n == 248`; results sha256
`f9a5cc9c0f4320290cd3331859fdc88d49f473d132ea48c2ec4b6d5675ee4c67`, manifest sha256
`39b1f977a5fb01361f6ab500d8a295fb4017e44177747054106e915d7250d3e3`). Remaining gaps: `enter`
(`C8`) and `ret imm16` rejected, privileged/runtime forms rejected, indexed forms,
non-exact/unknown pointer arithmetic, drift through unknown writes, crude widening, no proved
x86 checker. Reports: `research/checker-leave-ripmem-2026-12-26.md`,
`research/docs-248-2026-12-26.md`. The artifact package is refreshed to 1851/39
(`M1-toy-partial-1851`, 1851 declarations / 39 modules, 248 cert tests, 193 checksum entries,
`RESULT: PASS`). No trusted file edited.

The 2026-12-27 ninth batch (commit `0034605` on `66ca182`) leaves the library unchanged at
1851 declarations in 39 modules (`TableWitness` 18 stays) and advances `prototype/cert-checker`
248 -> **268 tests** (all new files; no existing `certcheck/` analyzer/decoder/checker file or
`tests/test_certcheck.py` changed, sha256 stays `1ea045d8b83c`): `certcheck/tooling.py`
(strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring,
`emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar
with `parse_manifest_bytes`/`verify_manifest_bytes`), `certcheck/emit_cli.py`
(`python -m certcheck.emit_cli emit|verify|verify-manifest`), 20 new tests in
`tests/test_tooling.py`, and a deterministic byte-built x86-64 ELF64 static PIE fixture
`tests/fixtures_elf/` (`rattle_shapes_pie.elf`, 16384 B, sha256 `76b8090c...`;
`rattle_pie.py`, `build_fixtures.py`, `rattle_shapes_pie.plan.json`, `README.md` with 12
remaining real-Rattle-ELF rejection points). It refreshes the dry-run eval outputs (125 rows =
69 pass / 0 fail / 56 blocked; `E7-SUITE` expected `Ran 268 tests, OK (exit 0)` and `n == 268`;
`E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`d60c1fe370518a2a7bb36cea41c84f5db07ececb36de8801abb1b228823c0134`, manifest sha256
`529ee2708d33badde9abcafd9fe9df745514d7478af7821354adaab8bfb39ff1`). Reports:
`research/checker-tooling-elf-2026-12-27.md`, `research/docs-268-2026-12-27.md`. The artifact
package is refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39 modules, 268
cert tests, 204 checksum entries, `RESULT: PASS`). No trusted file edited.

The 2026-12-27 tenth batch lands in two commits. `07276ef` (on `1737bfa` on `0034605`) advances
the library from 1851/39 to **1876 declarations in 40 modules** by adding `LeafK.antt` (25
declarations; `pub mod LeafK` in `Lib.antt`, 39 `pub mod` exports + `Lib` = 40 modules) with
visibility-only `pub` marks in `ResK` (`may_end_as_tableK`, `ending_clause_tableK`, 2) and
`TableWitness` (`twStarts`, `twRun`, `twFair`, `twRuns`, `twEnds`, 5; other per-module counts
unchanged): `leafCoreK`, `leafWitnessRK`, `theorem1_leaf_K_core`, `theorem1_leaf_unit_R_core`,
`theorem1_leaf_toy_K_core`, `leafNoResidualK`, `theorem1_leaf_K_closed` (closed leaf theorem for
arbitrary `K` under `KZeroOK K` and `K.total ≡ some A`); private
`twToStepBE`/`twOldOf`/`twIsMoveBE`/`twFairBE`/`twOldStepBE`, public
`twRunBE`/`twRunsBE`/`twEndsBE` (embedding `TableWitness.twRun` into the extended decorated
machine); `twEndClauses_K` (`NoStackFaultBE × NoStackAbortBE × EndsAsK_E K twRunBE ×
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
`CallRel`/`CallInd` as a transient return-slot dip (peak `s+8` checked against the reserve and
included in `W_max`, `s` propagated unchanged; stable-depth loops with a call accept,
straight-line consecutive calls no longer accumulate, growing loops still reject); the decoder
adds exact bare `0F AE E8/F0/F8` lfence/mfence/sfence (GPR-free `Neutral`, no prefixes/REX) and
`0F AE /7` clflush m8 (read-class: `StackOp` rsp/rbp read or metadata `Neutral`;
provenance/indexed/red-zone/rbp rules apply; all other `0F AE` forms reject); the deterministic
ELF fixture is expanded to 11 certified functions mir 0..10 (8 `shld_shrd_forms` phi 40, 9
`movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 `call_loop` phi
32) + probes mir 11..16 (15 `indexed_stack_access_probe`, 16 `stack_ptr_escape_probe`, text
span 0x800), fixture hashes elf sha256
`e6f8599166b12948337ab6d5c7865e01d5397bb9c7a0b9d119edfefc77a78e18` (16384 B), plan
`6ec9d87ad884f294b5a96b51b2b72b56ce444cac34943eebb5b2d92d1f6334d1`. It refreshes the dry-run
eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 335 tests, OK
(exit 0)` and `n == 335`; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`d0cf4677eff5a8c9c0e6edacbd59ff98ddf545ca53fb36cf37201ebefc8a7e74`, manifest sha256
`16b3cef06d95adc1b46094447025a94d0d7a1eb3e6455f7faa1c9dceddd51ba1`, eval manifest.yaml sha256
`53a99a24d4eb1681a63be3c8bb50622afdd71b8efd7f26e91ee99fa3d1e63e2c`). Reports:
`research/checker-forms-round2-2026-12-27.md`, `research/docs-1885-2026-12-27.md`.

The 2026-12-27 twelfth batch (`f529373` on `7dedf3f`) advances the library from 1876/40 to
**1885 declarations in 40 modules** with misc2 (+9 declarations in three existing modules; no
new module; `Lib.antt` unchanged; no visibility-only `pub` edits on existing definitions):
`Term.antt` 70 -> 75 (private `p2_fuel`, `p2_rec_fd`, `rootfuel_P2`, `run_terminates_P2`,
`ends_exists_P2`; P2 root fuel at the universal threshold 8256 via `P2_universal`, completing
the P0–P3 `RootFuel` family; `Term.antt` adds `◌*◌` to the `Prim.Native.Nat` use line and
`P2_universal` to the `RattleStack.Toy` use line); `L3Closure.antt` 49 -> 52 (`abbrev pub
l3cMeetsClaim_gen` general `MeetsClaim_φ` constructor: `Handshake_code exec B → NoResidualAbort
K_toy p → ((o)(tr) → MayEnd p (main_call main) o tr → (o ≡ returned ret0v) × (tr ≡ [])) →
MeetsClaim_φ p main K_toy B exec`, plus `abbrev pub l3cMeetsClaim_no_residual` and `abbrev pub
l3cMeetsClaim_ends` projections); `H1Link.antt` 33 -> 34 (`abbrev pub AllowSoundSt_used : {B :
ℕ} → {st st' : StackThread} → st.used ≡ st'.used → AllowSoundSt B st → AllowSoundSt B st'`).
Failed/reverted routes: the two-declaration H1Link batch (`AllowSoundSt_used` +
`AllowSoundSt_of_credit`) hit `memory allocation of 41664 bytes failed` at 18431.9 MB; single
`AllowSoundSt_of_credit` hit `memory allocation of 22528 bytes failed` at 18431.5 MB (reverted;
exact blocked type in the report); kept `AllowSoundSt_used` alone. Canonical wrapper check on
`rattle-src`: exit 0, 40 modules / 1885 declarations admitted, 0 rejected, 0 holes, peak
process/job **18431.3 MB** at the 18.0 GB cap (misc2 work-tree log 18431.5 MB). Report
`research/misc2-2026-12-27.md`; docs pass `research/docs-1885-2026-12-27.md`. The artifact
package is refreshed to 40 modules / 1885 declarations (`M1-toy-partial-1885`, 335 cert tests,
212 checksum entries before that docs pass, 213 after `research/docs-1885-2026-12-27.md`,
`RESULT: PASS`). No trusted file edited.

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
the library is unchanged at **1887 declarations in 41 modules** at `2f972ab` (0 warnings,
peak 18431.8 MB at the 18.0 GB cap; trim removed 890 unused import names across 29 files,
`use` lines only, 0 declaration changes; no memory headroom recovered, so the cap-blocked
L2Sim call-budget route stays blocked: `flatCallBudget_callRun`, `flatCallBudget_of_succ`,
`cdStepLeLive`, `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset; general
`FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and
`StackMachine.project_step` pub mark remain open). `4b4db4f` advances `prototype/cert-checker`
384 → **392 tests** (+8 new tests: 7 in `tests/test_index_constfold.py`
`TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`
`test_fixture_const_index_fold_function`; `tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): 32-bit `B8+rd` /
`C7 /0` zero-extended and REX.W `C7 /0` sign-extended `Instr.const_imm` were already tracked
in `certcheck/decode.py` at `01c2527` — new tests pin 32-bit `mov edx,2` folding (`lea
rax,[rsp-0x10]` + `rdx*8` -> disp 0, frame bound 40), high-bit 32-bit immediates
zero-extending (`0xFFFFFFFF`/`0x80000000`; folded store rejects `access_above_entry`), REX.W
`C7 /0 rdx,-1` sign-extending (`0xFFFFFFFFFFFFFFFF`, disp -24, access depth 56, frame bound
64; `frame_bound` 63 rejects), and partial-width writes (`mov dx,5`, `mov dl,5`) plus copies
still killing the constant and rejecting `indexed_stack_access`; no-base SIB
`[index*scale+disp]` with a constant/no-provenance index stays an ordinary non-stack access
(escape-store/read tracking preserved), provenance index still rejects
`indexed_stack_access`, storing a stack pointer through a constant-index no-base SIB still
arms `stack_ptr_escape`; the `certcheck/checker.py` resolver docstring documents this
(docstring-only edit; no transfer/folding semantic change); the deterministic ELF fixture
expands to **12 certified functions mir 0..11** (new mir 11 `const_index_fold` @0x1640,
frame bound 80) with extras renumbered mir 12..17 and a new probe mir 18
`killed_const_index_probe` @0x1740 rejecting `indexed_stack_access` at 0x1750 (`TEXT_SPAN`
stays 0x800); fixture hashes elf sha256
`48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c` (16384 B), plan sha256
`bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0` (1681 B, 12 functions);
`tests/test_tooling.py` and `tests/test_hardening_round3.py` expectations updated (manifest
ids `range(11)` -> `range(12)`); remaining limits: constants only from full-width immediate
movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB
never folded stack-relative, folded spilled-slot restore matching `unsupported_dynamic`, far
offsets >= 2^63 like directly encoded far offsets. It refreshes the dry-run eval outputs
(125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 392 tests, OK (exit 0)` and
`n == 392`; `tests_sha256=1ea045d8b83c`; results sha256
`df41e8282e94fb013e81a6b0fcb6a9b45e19c7a48818913c91852e3f80af4b17`, manifest sha256
`17361a333f74a34f709a2d631262f6af14fd572cf96dc85bfc5e81dcd33766f5`, eval manifest.yaml sha256
`3736da83e047ebeacb18a36d4ae7880969e404fbeb94ec7cafa5a6cedc7159d9`) and refreshes the
artifact to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 392 cert tests, 223 checksum
entries before this docs pass, 224 after `research/docs-392-2026-12-27.md`, `RESULT: PASS`).
Reports: `research/checker-const-index-2026-12-27.md`,
`research/docs-392-2026-12-27.md`. No trusted file edited.

The 2026-12-27 sixteenth batch adds `64e5b2a` on top of `4b4db4f`: the library is unchanged
at **1887 declarations in 41 modules** at `2f972ab` (zero warnings, peak 18431.8 MB at the
18.0 GB cap; trim removed 890 unused import names across 29 files, `use` lines only, 0
declaration changes; no memory headroom recovered, so the cap-blocked L2Sim call-budget route
stays blocked: `flatCallBudget_callRun`, `flatCallBudget_of_succ`, `cdStepLeLive`,
`cdStepLe`/`cdMoveLe` and the 8-declaration helper subset; general
`FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at `RunB` level and
`StackMachine.project_step` pub mark remain open). `64e5b2a` advances `prototype/cert-checker`
392 -> **424 tests** (+32 new tests in `tests/test_index_constprop.py`: decode `const_op`
metadata 3, copy propagation 5, zero idiom 3, arithmetic propagation 7, shift propagation 4,
kills/partial writes 4, loop/control flow 3, propagation end-to-end 3; `tests/test_certcheck.py`
unchanged, sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`):
round 6 sound intra-block constant propagation — `certcheck/decode.py` gains additive defaulted
`Instr` fields `const_op`/`const_src`/`const_width`/`const_arg`, attached only on pure register
`Neutral` forms (non-rsp/rbp dest, 32/64-bit, no extra reads/writes): reg-reg mov `89`/`8B`
w=4/8 (`"mov"` copy; 64-bit `src_reg` provenance unchanged, 32-bit copies carry
`const_width=4`); `xor`/`sub` same-reg zero idiom `28`/`29`/`30`/`31` mod=3 dest==src
(`"zero"`); add/sub imm `81`/`83` reg,imm and accumulator `05`/`2D` w=4/8 (`"add"`/`"sub"`
with signed imm8/imm32; 64-bit keeps `arith_op`/`arith_imm`, 32-bit gets `const_op` only);
`FF /0 /1` inc/dec reg; `C1 /4 /5` shl/shr imm8 and `D1 /4 /5` by-1 w=4/8 only (byte/word/
by-CL/sal/sar/rotate kill only); existing `const_imm` handling unchanged. `certcheck/checker.py`
adds the single shared helper `_const_result(ins, consts)` computing the exact unsigned
64-bit result (mov copy mask; zero 0; add/sub/inc/dec accepted only if `0 <= result <= mask`;
shl only if `count < 8*width` and no shifted-out bits; shr exact; counts `>= width` unknown;
overflow/underflow/wrap drop to unknown), computed before the `_written_gprs(ins)` kill loop in
`_resolve_lea_accesses` (then `const_imm` or `new_const` sets the dest); branch-target/call/
jump/ret/leave clears and partial/unknown write kills unchanged; `certcheck/analyzer.py`
docstring-only (shared resolver). `tests/test_index_constfold.py` updates 3 stale
no-propagation expectations to non-propagated killers (`4883e201` and, `48f7da` neg, `4883ca01`
or; case count unchanged at 43); no ELF fixture changes (12 certified functions mir 0..11 +
probes mir 12..18, elf sha256
`48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c`, plan sha256
`bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0`); remaining limits:
straight-line only; no memory/lea/multi-register (except same-reg zero idiom) propagation;
wrap-exact add/sub and hardware shift-count masking conservatively unknown; no-base SIB never
stack-folded; folded spilled-slot restores still `unsupported_dynamic`. It refreshes the
dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 424
tests, OK (exit 0)` and `n == 424`; `tests_sha256=1ea045d8b83c`; results sha256
`50f1b276739f54403a5611e27e263441d9c2eb5534a675099b54d76929762f54`, manifest sha256
`8e819e1d1618c9b7fde77e40a2c700c944ddae589ecfc07de7e3d3a7aa13cf20`, eval manifest.yaml sha256
`6e66b924b46c521b9a7f2cd4f661e0dc9926f99090ba3158b131261c060be6b7`) and refreshes the
artifact to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 424 cert tests, 226 checksum
entries before this docs pass, 227 after `research/docs-424-2026-12-27.md`, `RESULT: PASS`).
Reports: `research/checker-const-prop-2026-12-27.md`,
`research/docs-424-2026-12-27.md`. No trusted file edited.

The `research/drafts/` files remain as historical isolated-check snapshots only.
`prototype/eval/` holds a dry-run E1'–E12' harness (125 rows: 69 pass, 0 fail, 56 blocked; not
paper results). `artifact/` holds a package skeleton (`verify.py`, `reproduce.ps1`,
`manifest.json`, `checksums.sha256`, `verify-output.txt`, README; refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`)). Legacy `InToy` is proved uninhabitable, so
legacy-`InToy` theorems are vacuous; the toy match/HasRes layer and the old-only replay/
Theorem 1 wiring are ported to `InToyR` in `PortR`/`PortR2`, while legacy `Replay`/`KeepBE`/
`Theorem1*` still take legacy `InToy`.

The real `STACK-BOUNDED.json` (P3.5) is generated from a build, the checker verdict and the
symbolic proof manifest, with a `manifest_version: 1` schema and byte-identical rebuilds.
Nothing here is that artifact. Field names are kept close to §11 so the later generator can
reuse them; `null` means "not produced at M1".

---

## Manifest (M1 partial)

```yaml
manifest_version: 0                 # design-stage partial; not the §11 version-1 build output
stage: M1-toy-partial-1915
reconciled: "2026-12-30"
generated: false
rattle_commit: "3237c14"
antt_library: m1/rattle/logic/stack  # copied unchanged from rattle/logic/stack at 3237c14

build:
  target: "toy-MIR (no ELF, no x86_64-linux image)"
  antt_commit: null                 # no RQ1 AnTT build/commit artifact at M1
  opt_level: null                   # no codegen/optimization run
  features: null
  whole_program: null
  config_hash: null
  runtime_config: null              # proposed fields only; source-level unbuilt edits noted below
  antt_check:
    command: "antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\\stack\\src"
    result: "RattleStack: 41 modules, 1915 declarations admitted, 0 rejected, 0 holes; 229 dependency modules elaborated; exit 0, peak process/job 18431.2 MB at the 18.0 GB Job Object cap; 0 warnings (unused imports removed at 2f972ab: 890 names in 29 files, use lines only, 0 declaration changes; no memory headroom recovered); safe wrapper 18 GiB Job Object cap default (16 GiB OOMs at this size) (history: round 0 180, round 1 220, partial round-2 239, round 2 279, round 3 457, L3 507, L2Sim 561, Replay 640, HasRes 729, Theorem1 16 + Theorem1Closed 14 + Theorem1L3 7 -> 753, ToyProgram 35 + L2SimInhabit 47 -> 835, InToyFix 60 -> 895, KeepBE 89 + Replay 6 + HasRes 1 + Theorem1Closed -2 -> 989, ConcreteT1 87 -> 1076, InToyFix 60 -> 62 + PortR 171 -> 1249, Vacuity 92 -> 1341, PortR2 124 -> 1465, LeafClose 80 -> 1545, ResourcesInst 17 -> 1562, L3Closure 49 -> 1611, P03Concrete 83 -> 1694, ResourcesInst +7 (17 -> 24) -> 1701, H1Link 33 -> 1734 (28 modules), ResourcesInst +1 (24 -> 25: P2_universal_model) -> 1735, ResK 43 -> 1778 (29 modules), H1StepMatch 8 + L2SimHalting 17 -> 1803 (31 modules), H1StepMatch 9 (+StepBMatchPossible) + H1StepSound 6 -> 1806 (32 modules), ResKModel 14 + ResKReplay 5 + ResKLeaf 1 + L2SimBridge 5 + L2SimValidR 1 + L2SimValidRLeaf 1 -> 1833 (38 modules), TableWitness 18 -> 1851 (39 modules), LeafK 25 -> 1876 (40 modules), misc2 +9 (Term 70 -> 75 with rootfuel_P2 completing P0-P3 RootFuel, L3Closure 49 -> 52 with l3cMeetsClaim_gen/projections, H1Link 33 -> 34 with AllowSoundSt_used; Lib unchanged) -> 1885 (40 modules), L2SimBudget 2 new module (callFitsState_brMirCallsStep, runB_step_match) + Lib adds pub mod L2SimBudget (40 pub mod exports + Lib = 41 modules) + L2SimBridge.brMirCallsStep visibility-only pub -> 1887 (41 modules), 2026-12-29: L3Closure 52 -> 54 (l3cMeetsClaim_gen_K/l3cMeetsClaim_always), LeafK 25 -> 26 (theorem1_leaf_K_erun_ok), H1Link 34 -> 35 (AllowSoundSt_of_credit), proof6 H1Link 35 -> 36 (AllowSoundSt_calls_used) + P03Concrete visibility-only pub p0_not_intoy_nil, Term visibility-only pub marks rootfuel_P2/run_terminates_P2/ends_exists_P2, P03Concrete 83 -> 96 (formal blocker package toyA_call_const/codeP1_zero_shape/codeP2_zero_shape/codeP2_base_shape/codeP2_rec_shape/codeP3_zero_shape/codeP1_enter_required/codeP2_enter_required/codeP3_enter_required/res_root_not_fault/res_at_call_next/res_no_fault/res_no_handled_call/pc_no_toyA_at_call), L2SimBridge 5 -> 6 (flatCallBudget_of_succ) + visibility-only pub marks StackMachine.project_step/stepB_erased/project_run/Replay.call_over_budget_rejected/Check.toy_pc/toy_used/valid_used, L2SimBudget.project_calls_callFits reverted at memory allocation of 4718592 bytes failed peak 18429.4 MB -> 1906 (41 modules); 2026-12-30: sw-lemmas L2SimBridge 6 -> 8 (callFitsState_calls/callFitsState_calls_of_le) + H1Link 36 -> 37 (AllowSoundSt_credit) -> 1909, sw-lemmas2 H1Link 37 -> 38 (AllowSoundSt_used_credit) + H1StepSound 2 -> 4 (stepMatch_AllowSoundSt_credit/stepBMatch_AllowSoundSt_credit) -> 1912; sw-lemmas3 H1Link 38 -> 39 (AllowSoundSt_calls_credit) + H1StepSound 4 -> 6 (stepMatch_used_le/stepBMatch_used_le) -> 1915; cert-checker round 10 + red-team round 10 + round 10b + round 10c + red-team round 10d -> 838 (tests_sha256 309f881f86bc), eval E7-SUITE 838 (results d95fe4ed, manifest 8bbe22e8, manifest.yaml 3930022e), artifact M1-toy-partial-1915 282 checksums now including docs-806, sw-lemmas3 and redteam-round10d (283 after docs-838); verified at HEAD e54370b (library 942249a sw-lemmas + sw-lemmas2 + sw-lemmas3 on 0773c1c on 393189d on 2f972ab on a1679d9 on aa661f6 on ca72f75 on 518c805 on f529373 on 7dedf3f on 522bc86 on 6bd11dd on 07276ef on 1737bfa on 0034605), 2026-12-30)"
    exit_code: 0
    per_module_admitted: {Allow: 6, Check: 111, ConcreteT1: 87, H1Link: 39, H1StepMatch: 9, H1StepSound: 6, HasRes: 90, InToyFix: 62, KeepBE: 89, L2Sim: 54, L2SimBridge: 8, L2SimBudget: 2, L2SimHalting: 17, L2SimInhabit: 47, L2SimValidR: 1, L2SimValidRLeaf: 1, L3: 50, L3Closure: 54, LeafClose: 80, LeafK: 26, Lib: 0, P03Concrete: 96, PortR: 171, PortR2: 124, Replay: 85, ResJudge: 4, ResK: 43, ResKLeaf: 1, ResKModel: 14, ResKReplay: 5, ResourcesInst: 25, StackMachine: 72, TableWitness: 18, Term: 75, Theorem1: 16, Theorem1Closed: 12, Theorem1L3: 7, Toy: 124, ToyProgram: 35, Vacuity: 92, Witness: 57}
    merged_round3: "commit 5d4a10b: Term.antt (70), Witness.antt (57) + Theorem1.antt (13), Allow pile + Top/allow_split/allow_rejoin (2 -> 6), L2 additions (Check +30 -> 111, Toy +4 -> 124), split d_call.spend consumed by ResCtx/step_match_enter; dependency modules 137 -> 180"
    post_round3_2026_12_24: "L3.antt 50 (7dc9e27 -> 507), L2Sim.antt 54 (98f051d -> 561), Replay.antt 79 (0409a1e -> 640), HasRes.antt 89 (97877a3 -> 729); late batch (ba8b7c2): Theorem1.antt 13 -> 16, Theorem1Closed.antt 14, Theorem1L3.antt 7 -> 753; 989 batch: ToyProgram.antt 35 + L2SimInhabit.antt 47 (9e0d50b -> 835), InToyFix.antt 60 (503de89 -> 895), KeepBE.antt 89 + Replay.antt 79 -> 85 (+6) + HasRes.antt 89 -> 90 (+1) + Theorem1Closed.antt 14 -> 12 (-2) -> 989; 1341 batch: ConcreteT1.antt 87 (ff8908f -> 1076), InToyFix.antt 60 -> 62 + PortR.antt 171 (a116825 -> 1249), Vacuity.antt 92 (d75d952 -> 1341); 1465 batch: PortR2.antt 124 (1f3068e -> 1465) with visibility-only pub marks in PortR/ConcreteT1/Theorem1L3/Witness and pub mod PortR2; 1545 batch: LeafClose.antt 80 (8f8487a -> 1545) with pub mod LeafClose; 1562 batch: ResourcesInst.antt 17 (30e077f -> 1562) with pub mod ResourcesInst (dependency modules 180 -> 229); 1611 batch: L3Closure.antt 49 (aaabd75 -> 1611) with pub mod L3Closure and visibility-only pub marks in ConcreteT1/LeafClose/PortR2; 1694 batch: P03Concrete.antt 83 (4c6d887 -> 1694) with pub mod P03Concrete and visibility-only pub wrap in InToyFix; 1701 batch: ResourcesInst.antt 17 -> 24 (1270a29) adding P1_model/P2_model/P3_model/rowP0_model-rowP3_model over modelR/modelT; 1734 batch: H1Link.antt 33 (76e1a9f) adding AllowHolds on modelR.Carrier, AllowPossible/allow_possible, AllowHolds_drop/rejoin/split_upd/spend_upd, AllowCredit_calls/AllowSoundSt/AllowSoundSt_zero/AllowSoundSt_calls/model_live_sound, Saved/CtxPossible (CtxPossible_nil/call/return/allow, model_ctx_nil), AllowPossible_drop(_model), LivePossible/MatchPossible; Lib.antt adds pub mod H1Link (re-exports all 27 modules; Lib is module 28); 1735 batch: ResourcesInst.antt 24 -> 25 (b3d0f13) adding P2_universal_model with Toy.P2_universal made pub (universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)); 2026-12-26 batch: ResK.antt 43 (90bc832 -> 1778, 29 modules) with KZeroOK/resproof_ignore_K/has_res_K/HasResR_K/has_res_HasRes_K/zRun/hasresR_leaf_K_bad_false; H1StepMatch.antt 8 + L2SimHalting.antt 17 (394d91a -> 1803, 31 modules) with StepMatchPossible/simEqR/l2simHalting/l2simHaltingNoStackFault/valid_phi_leaf_call_fits/haltingClosure; visibility-only pub marks in Check/ConcreteT1/L2SimInhabit; Lib adds pub mod ResK/H1StepMatch/H1StepSound/L2SimHalting; 2026-12-26 second batch: H1StepMatch.antt 8 -> 9 (fa9c8f9) adding StepBMatchPossible; H1StepSound.antt 2 (new) adding stepMatch_AllowSoundSt/stepBMatch_AllowSoundSt; Lib adds pub mod H1StepSound (31 exports; Lib module 32); 2026-12-26 third batch: ResKModel.antt 14 (K_unit/k_unit_KZeroOK/has_res_K_model/HasResR_unit_model/leaf_keep_unit_model/leaf_keep_tables_unit_model/has_resR_toy_model/leaf_keep_tables_R_model/pu_keep_R_model/puHasRes_model/no_P0_at_64_model/no_P1_at_111_model/no_P2_at_96_model/no_P3_at_103_model), ResKReplay.antt 5 (Keep_BE_R_old/has_res_old_BE_K/has_res_K_old_BE/replay_has_res_K_R/replay_has_res_fair_K_R), ResKLeaf.antt 1 (lcLeafReplay_unit), L2SimBridge.antt 5 (FlatCallBudget/FlatCallBudgetIndirect/brMirCallsStep/flat_run_call_fits/flat_run_indirect_call_fits), L2SimValidR.antt 1 (valid_sound_to_no_stack_fault_R), L2SimValidRLeaf.antt 1 (leaf_valid_sound_to_no_stack_fault_R); visibility-only pub marks in ResK/P03Concrete/Toy/PortR2/LeafClose; Lib adds six pub mod lines (37 exports; Lib module 38); 38 modules, 1833 declarations; 2026-12-26 fourth batch: cert-checker 145 (spilled stack-pointer restore provenance, mov reg,rsp origins, rbp fallbacks), eval refresh, artifact 1833/38 checker 145; 2026-12-26 fifth batch: TableWitness.antt 18 new module (twPlacement/twStarts/twRootEnter/twCall/twTablesSt/twTablesRoot/twAbortTag/twOutcomeAbortTag/twEndClause/twStep0/twStep1/twStep2/twState/twRunStep/twRun/twFair/twRuns/twEnds), concrete table_exhausts step/run at leafProgramT; Lib adds pub mod TableWitness (38 exports; Lib module 39); cert-checker 168 (cross-base spilled restore slots via tracked rbp-rsp gap + static rsp drift, LeaStackAddr-derived stack accesses); eval refresh (E7-SUITE 168); artifact 1851/39 checker 168; 39 modules, 1851 declarations; 2026-12-26 sixth batch: cert-checker 195 (64-bit mov GPR,rbp copy origins, provenance-preserving pointer arithmetic), eval refresh (E7-SUITE 195), E11-TABLETOP documentary mapping report (manual only, E11-TABLETOP stays blocked), artifact 1851/39 checker 195 (187 checksums); 2026-12-26 seventh batch: cert-checker 218 (rbp-Top gap fallback in checker+analyzer for rbp-based LeaStackAddr accesses/direct rbp StackOps/call-jmp [rbp+disp]/probe touches/matched restores/rbp-slot spilled origins with P2 window delta -(gap+disp); neutral integer codegen forms xchg accumulator 90-97, cbw/cwde/cdqe 98, cwd/cdq/cqo 99, lahf 9F, wait 9B, bare F3 90 pause; leave and privileged/runtime forms still rejected), eval refresh (E7-SUITE 218), artifact 1851/39 checker 218 (190 checksums); 2026-12-26 eighth batch: cert-checker 248 (explicit Leave C9 transfer/interval/window/probe semantics; RIP-relative/absolute non-branch memory metadata mem_kind mem_rip/abs with base_reg=None Neutral metadata; push r/m64 memory FF /6 and pop r/m64 register-memory 8F /0 with stack bounds/red-zone/fp_unknown fallback and spilled-restore abort on memory pop; enter C8 and ret imm16 still rejected), eval refresh (E7-SUITE 248, results f9a5cc9c, manifest 39b1f977), artifact 1851/39 checker 248 (193 checksums); 2026-12-27 ninth batch: cert-checker 268 (tooling round: strict rq1-stack-cert-job/1 job parser, P2/P3 policy wiring, emit_certificate/emit_job analyzer driver, canonical rq1-stack-cert-manifest/1 sidecar + parse_manifest_bytes/verify_manifest_bytes, emit_cli emit|verify|verify-manifest, 20 tests in tests/test_tooling.py, deterministic byte-built x86-64 ELF64 static PIE fixture tests/fixtures_elf/ with 12 remaining real-Rattle-ELF rejection points; tests/test_certcheck.py unchanged), eval refresh (E7-SUITE 268, tests_sha256 1ea045d8b83c, results d60c1fe3, manifest 529ee270), artifact 1851/39 checker 268 (204 checksums); 2026-12-27 tenth batch: LeafK.antt 25 new module (leafCoreK/leafWitnessRK/theorem1_leaf_K_core/theorem1_leaf_unit_R_core/theorem1_leaf_toy_K_core/leafNoResidualK/theorem1_leaf_K_closed; private twToStepBE/twOldOf/twIsMoveBE/twFairBE/twOldStepBE; public twRunBE/twRunsBE/twEndsBE embedding TableWitness twRun into the extended machine; twEndClauses_K/tw_table_ends_K/tw_table_total_K/tw_ends_table_K/tw_table_overflow_clause/tw_table_overflow_unit/tw_table_overflow_toy/twRun_keep_K/tw_table_total_unit/tw_table_total_toy), visibility-only pub marks in ResK (may_end_as_tableK/ending_clause_tableK) and TableWitness (twStarts/twRun/twFair/twRuns/twEnds); Lib adds pub mod LeafK (39 exports; Lib module 40); 40 modules, 1876 declarations; cert-checker 313 (45 new tests in tests/test_widen_and_forms.py: bounded threshold widening WIDEN_AFTER=64 ladder (64,256,1024,4096,16384,65536,1<<20,1<<24,1<<32,MAX_PHI), per-component snapping, phase-2 post-fixpoint unchanged, stable-depth loops accepted and growing loops rejected; shld/shrd 0F A4/A5/AC/AD, movbe 0F 38 F0/F1, crc32 F2 0F 38 F0/F1 incl. 66 F2 0F 38 F1; indexed operand metadata index_reg/scale/sib_base_reg with base_reg/mem_kind shape preserved; shared-resolver reject codes indexed_stack_access and stack_ptr_escape in errors.py (52 codes); enter/ret imm16 still unsupported_instr with exact reasons; Rattle end-to-end fixtures leave/lea, spilled restore + push/pop r/m, jump table + leave, matched mov rsp,reg restore; tests/test_certcheck.py unchanged), eval refresh (E7-SUITE 313, tests_sha256 1ea045d8b83c, results 579a57b4, manifest b247fb14, manifest.yaml 713c2c18), artifact 1876/40 checker 313 (209 checksums); 2026-12-27 eleventh batch: cert-checker 335 round 2 (22 new tests in tests/test_forms_round2.py: P2 window transient call dip (CallRel/CallInd peak s+8 checked against reserve and included in W_max, s propagated unchanged; stable-depth loops with call accept, straight-line consecutive calls no longer accumulate, growing loops still reject); decoder 0F AE E8/F0/F8 lfence/mfence/sfence exact bare Neutral and 0F AE /7 clflush m8 read-class, other 0F AE forms reject; ELF fixture expanded to 11 certified functions mir 0..10 (8 shld_shrd_forms phi 40, 9 movbe_crc32_forms phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 call_loop phi 32) + probes mir 11..16 (15 indexed_stack_access_probe, 16 stack_ptr_escape_probe, text span 0x800), elf sha256 e6f85991..., plan 6ec9d87a...; tests/test_certcheck.py unchanged), eval refresh (E7-SUITE 335, tests_sha256 1ea045d8b83c, results d0cf4677, manifest 16b3cef0, manifest.yaml 53a99a24); 2026-12-27 twelfth batch: misc2 +9 declarations (Term 70 -> 75: private p2_fuel/p2_rec_fd/rootfuel_P2/run_terminates_P2/ends_exists_P2 completing P0-P3 RootFuel at 8256 via P2_universal, Term.antt adds ◌*◌ to Prim.Native.Nat use line and P2_universal to RattleStack.Toy use line; L3Closure 49 -> 52: abbrev pub l3cMeetsClaim_gen general MeetsClaim_φ constructor + abbrev pub l3cMeetsClaim_no_residual/l3cMeetsClaim_ends projections; H1Link 33 -> 34: abbrev pub AllowSoundSt_used; Lib.antt unchanged; AllowSoundSt_of_credit reverted after memory allocation of 22528 bytes failed at 18431.5 MB, two-declaration AllowSoundSt_used+AllowSoundSt_of_credit batch reverted after memory allocation of 41664 bytes failed at 18431.9 MB), 40 modules, 1885 declarations; eval refresh 335; artifact 1885/40 checker 335 (213 checksums; 212 before docs-1885); 2026-12-27 thirteenth batch: L2SimBudget.antt 2 new module (callFitsState_brMirCallsStep: canonical brMirCallsStep satisfies CallFitsState w B (live st world) x NotStackExhaustStep under st.used + w callee.id <= B; runB_step_match: single-step RunB MatchPossible -> StepBMatchPossible at r.step t, section args {R} (T)); Lib adds pub mod L2SimBudget between L2SimBridge and L2SimHalting (40 pub mod exports + Lib = 41 modules); L2SimBridge.brMirCallsStep visibility-only pub (5 declarations unchanged); failed/reverted routes: cdStepLeLive memory allocation of 1408 bytes failed at 18432.0 MB, cdStepLe/cdMoveLe and 8-decl helper subset memory allocation of 45056 bytes failed at 18431.5 MB, flatCallBudget_callRun memory allocation of 22528 bytes failed at 18431.6 MB, flatCallBudget_of_succ with Check pub marks memory allocation of 22528 bytes failed at 18431.5 MB; 41 modules, 1887 declarations, peak 18431.3 MB; cert-checker 348 round 3 hardening (13 new tests in tests/test_hardening_round3.py: fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit policy_report agreement, accepted certs re-verify, independent conservative frame bound and frame_bound = req-1 rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved, decode/unsupported_operand DecodeError-only, analyzer-only classes elf/interval/probe/root/unsupported_dynamic/unsupported_indirect; CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; certcheck/ untouched, no bugs found; tests/test_certcheck.py unchanged); eval refresh (E7-SUITE 348, tests_sha256 1ea045d8b83c, results d64c875b, manifest 620117f5, manifest.yaml bb4c3c83); artifact 1887/41 checker 348 (217 checksums before docs-1887, 218 after); 2026-12-27 fourteenth batch: trim 2f972ab removes 890 wrapper-reported unused import names across 29 files (header use lines only, 0 declaration changes, Lib.antt untouched, 41 modules / 1887 declarations unchanged), canonical wrapper check exit 0 with 0 warnings, peak 18431.8 MB, trim work-tree peak 18431.9 MB vs baseline 18431.5 MB so no headroom recovered and the cap-blocked L2Sim call-budget route stays blocked (flatCallBudget_callRun, flatCallBudget_of_succ, cdStepLeLive, cdStepLe/cdMoveLe, 8-decl helper subset); cert-checker 384 round 4 constant-index folding (36 new tests in tests/test_index_constfold.py: Instr.const_imm for full-width B8/C7 reg-immediate moves, intra-block consts state in _resolve_lea_accesses with kill/clear rules, _s64-reduced folding of c*scale into exact stack displacement via _check_access(depth_shift=...), folded Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects indexed_stack_access; tests/test_certcheck.py unchanged); eval refresh (E7-SUITE 384, n == 384, tests_sha256 1ea045d8b83c, results 27f1b943, manifest bcba6f55, manifest.yaml 8ef1c034); artifact 1887/41 checker 384 (221 checksums before docs-384, 222 after); 2026-12-27 fifteenth batch: library unchanged 41/1887 at 2f972ab (0 warnings, peak 18431.8 MB; trim 890 unused import names across 29 files, use lines only, 0 declaration changes; no headroom recovered, L2Sim call-budget route stays blocked); cert-checker 392 round 5 (8 new tests: 7 in tests/test_index_constfold.py TestRound5ImmIndexAndNoBaseSib, 1 in tests/test_tooling.py test_fixture_const_index_fold_function; 32-bit B8/C7 zero-extended and REX.W C7 sign-extended const-index folds pinned in decode.py, high-bit zero-extension store rejects, REX.W C7 -1 disp -24/depth 56/bound 64, partial/copy writes still kill and reject indexed_stack_access; no-base SIB constant/no-provenance index stays ordinary non-stack with escape tracking preserved, provenance index still indexed_stack_access, checker.py docstring-only; fixture 12 certified functions mir 0..11 (11 const_index_fold @0x1640 phi 80) + probes mir 12..18 (18 killed_const_index_probe @0x1740 -> indexed_stack_access at 0x1750), TEXT_SPAN 0x800, elf sha256 48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c, plan sha256 bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0; tests/test_hardening_round3.py manifest ids range(11) -> range(12); tests/test_certcheck.py unchanged); eval refresh (E7-SUITE 392, n == 392, tests_sha256 1ea045d8b83c, results df41e828, manifest 17361a33, manifest.yaml 3736da83); artifact 1887/41 checker 392 (223 checksums before docs-392, 224 after); 2026-12-27 sixteenth batch: library unchanged 41/1887 at 2f972ab (0 warnings, peak 18431.8 MB; trim 890 unused import names across 29 files, use lines only, 0 declaration changes; no headroom recovered, L2Sim call-budget route stays blocked); cert-checker 424 round 6 sound intra-block constant propagation (32 new tests in tests/test_index_constprop.py: decode additive const_op/const_src/const_width/const_arg metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; checker single _const_result shared helper before the _written_gprs kill loop in _resolve_lea_accesses (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts unknown); analyzer docstring-only; 3 stale no-propagation expectations in tests/test_index_constfold.py updated to non-propagated killers (43 cases unchanged); no fixture changes: 12 certified functions mir 0..11 + probes mir 12..18, elf sha256 48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c, plan sha256 bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0; limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never folded stack-relative, folded spilled-slot restores unsupported_dynamic; tests/test_certcheck.py unchanged); eval refresh (E7-SUITE 424, n == 424, tests_sha256 1ea045d8b83c, results 50f1b276, manifest 8e819e1d, manifest.yaml 6e66b924); artifact 1887/41 checker 424 (226 checksums before docs-424, 227 after); 2026-12-29 batch: library 41/1906 (L3Closure 54 l3cMeetsClaim_gen_K/l3cMeetsClaim_always, LeafK 26 theorem1_leaf_K_erun_ok, H1Link 36 AllowSoundSt_of_credit, Term pub rootfuel_P2/run_terminates_P2/ends_exists_P2, P03Concrete 96 blocker package toyA_call_const/codeP1_zero_shape/codeP2_zero_shape/codeP2_base_shape/codeP2_rec_shape/codeP3_zero_shape/codeP1_enter_required/codeP2_enter_required/codeP3_enter_required/res_no_fault/res_no_handled_call, L2SimBridge 6 flatCallBudget_of_succ, visibility-only pub StackMachine.project_step/stepB_erased/project_run/Replay.call_over_budget_rejected/Check.toy_pc/toy_used/valid_used; L2SimBudget.project_calls_callFits reverted at memory allocation of 4718592 bytes failed/18429.4 MB), canonical wrapper exit 0, 0 warnings, peak 18431.5 MB at 18.0 GB cap; cert-checker 708 tests (round 7 constprop +32, real-ELF shapes +38, hardening +30, E7 prep +9; tests_sha256 1ea045d8b83c); eval refresh E7-SUITE 708 (results 33f7acf2, manifest 660751a5, manifest.yaml b8121e3f); artifact M1-toy-partial-1906 262 checksums before docs-1906, 263 after; 2026-12-30 sw-lemmas: H1Link 36 -> 37 (AllowSoundSt_credit), L2SimBridge 6 -> 8 (callFitsState_calls, callFitsState_calls_of_le) -> 1909 (41 modules), peak 18431.7 MB; sw-lemmas2 (2026-12-30): H1Link 37 -> 38 (AllowSoundSt_used_credit), H1StepSound 2 -> 4 (stepMatch_AllowSoundSt_credit, stepBMatch_AllowSoundSt_credit) -> 1912 (41 modules), peak 18431.7 MB; sw-lemmas3 (2026-12-30): H1Link 38 -> 39 (AllowSoundSt_calls_credit), H1StepSound 4 -> 6 (stepMatch_used_le, stepBMatch_used_le) -> 1915 (41 modules), peak 18431.2 MB; artifact M1-toy-partial-1915 264 checksums before docs-1909, 265 after; cert-checker round 10 (2026-12-30): 708 -> 751 (+43 tests/test_round10_decoder.py: rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 66 0F 60-6D/74-76 read-only decode + 66 0F 71-73 imm8 shift groups); red-team round 10 integrated (research/redteam-round10-2026-12-30.md, research/integrate4-round10-2026-12-30.md): 9 soundness bug classes fixed RT10-1..RT10-9, +22 tests/test_redteam_round10.py -> 773; red-team round 10b (research/redteam-round10b-2026-12-30.md): 4 soundness bug classes fixed, +15 tests/test_redteam_round10b.py (one stale unsound expectation updated in tests/test_rbp_fallback_ops.py) -> 788; eval refresh E7-SUITE 788 (tests_sha256 4ad79a218f88, results c45f64ac, manifest 15913736, manifest.yaml 29770f3f); red-team round 10c (research/redteam-round10c-2026-12-30.md): 4 soundness bug classes fixed, +18 tests/test_redteam_round10c.py -> 806; red-team round 10d (research/redteam-round10d-2026-12-30.md): 8 finding groups fixed, +32 tests/test_redteam_round10d.py (3 stale expectations updated) -> 838; eval refresh E7-SUITE 838 (tests_sha256 309f881f86bc, results d95fe4ed, manifest 8bbe22e8, manifest.yaml 3930022e); artifact M1-toy-partial-1915 282 checksums now including docs-806, sw-lemmas3 and redteam-round10d, 283 after docs-838; verified at HEAD e54370b (library 942249a sw-lemmas + sw-lemmas2 + sw-lemmas3 on 0773c1c on 393189d on 2f972ab on a1679d9 on aa661f6 on ca72f75 on 518c805 on f529373 on 7dedf3f on 522bc86 on 6bd11dd on 07276ef on 1737bfa on 0034605), 2026-12-30"
  pre_merge_isolated_checks:
    Term.antt: "70 declarations; isolated copy at 349 declarations (279 + 70; 7 modules)"
    Witness_plus_Theorem1: "57 + 13 declarations; isolated copy at 349 declarations (279 + 57 + 13; 8 modules)"
    Allow_pile: "221 declarations on the round-1 tree (Allow.antt 3; historical isolated check)"
    L2_additions: "Check +30 (111), Toy +4 (124) -> 313 declarations in an isolated copy (merged at 457)"
    L3: "50 declarations; isolated work tree at 507 (457 + 50)"
    L2Sim: "54 declarations; isolated work tree at 511 (457 + 54)"
    Replay: "79 declarations; isolated work tree at 536 (457 + 79)"
    HasRes: "89 declarations; isolated work tree at 546 (457 + 89)"
    ResourcesInst: "17 declarations; isolated work tree at 1562 (1545 + 17; 25 modules)"
    L3Closure: "49 declarations; isolated work tree at 1594 (1545 + 49; 25 modules on the 1545/24 baseline); combined with ResourcesInst the library is 1611 declarations in 26 modules"
    P03Concrete: "83 declarations; isolated work tree at 1628 (1545 + 83; 25 modules on the 1545/24 baseline); combined with ResourcesInst and L3Closure the library is 1694 declarations in 27 modules"
    modelp: "7 declarations added to ResourcesInst.antt (17 -> 24) in work-modelp; library 1701 declarations in 27 modules (1270a29)"
    h1link: "33 declarations in new H1Link.antt (work-h1link, baseline 1694/27) -> isolated work tree at 1727 declarations in 28 modules; merged with the 1701 tree: library 1734 declarations in 28 modules (76e1a9f)"
    p2uni: "1 declaration added to ResourcesInst.antt (24 -> 25: P2_universal_model) in b3d0f13 on top of 76e1a9f; Toy.antt makes P2_universal pub; 1735 declarations in 28 modules at that batch (current library 1915 declarations in 41 modules)"
    resk: "43 declarations in new ResK.antt (work-arbk, baseline 1735/28) -> isolated work tree 1778 declarations in 29 modules; merged in 90bc832"
    h1stepmatch: "8 declarations in new H1StepMatch.antt (work-closures, baseline 1735/28; single-term route hit 18 GiB ResourceLimit) -> merged with L2SimHalting in 394d91a -> 9 declarations in fa9c8f9 adding StepBMatchPossible (actual + stutter; file 13,376 bytes / 242 lines, was 12,658 / 229)"
    h1stepsound: "2 declarations in new H1StepSound.antt (fa9c8f9; file 2,582 bytes / 52 lines; pub mod H1StepSound in Lib.antt, 30 -> 31 exports, 636 -> 656 bytes / 35 -> 36 lines) -> stepMatch_AllowSoundSt/stepBMatch_AllowSoundSt thread model-level AllowSoundSt through live-to-live StepMatchPossible/StepBMatchPossible steps; library 1806 declarations in 32 modules"
    l2simhalting: "17 declarations in new L2SimHalting.antt (work-closures, baseline 1735/28; single-record route hit 18 GiB cap; split into small lemmas) -> merged with H1StepMatch in 394d91a; library 1806 declarations in 32 modules"
    reskmodel: "14 declarations in new ResKModel.antt (work-3f on 1803/31 -> 33 modules, 1819 declarations; merged in work-merge1 with ResKReplay -> 34 modules, 1825 declarations); no ResourceLimit; merged in ff924d5; library 1833 declarations in 38 modules"
    tablewitness: "18 declarations in new TableWitness.antt (work-tabw on rattle-src; baseline 38/1833) -> 39 modules, 1851 declarations, peak process/job 18431.2 MB at the 18.0 GB cap; merged in d29e743; concrete for_tables reserve thread twTablesSt, actual table_exhausts step twStep2, concrete twRun/twRuns/twEnds at leafProgramT and twEndClause for any K"
    reskreplay: "5 declarations in new ResKReplay.antt (work-keepk on 1806/32 -> 33 modules, 1811 declarations, peak 18431.1 MB; merged in work-merge1; merged in ff924d5)"
    reskleaf: "1 declaration in new ResKLeaf.antt (work-merge1 -> 35 modules, 1826 declarations; merged in ff924d5)"
    l2sim_bridge: "5 declarations in new L2SimBridge.antt + 1 in new L2SimValidR.antt + 1 in new L2SimValidRLeaf.antt (work-l2g on 1806/32 -> 35 modules, 1813 declarations, peak 18431.0 MB; guard-derivation routes killed at 18 GiB cap and reverted; merged in ff924d5 -> 38 modules, 1833 declarations, peak 18431.1 MB)"
    misc2: "9 declarations added to three existing modules in work-misc2 on the 40-module / 1876-declaration baseline (Term 70 -> 75: private p2_fuel/p2_rec_fd/rootfuel_P2/run_terminates_P2/ends_exists_P2 completing P0-P3 RootFuel with P2 at 8256 via P2_universal; L3Closure 49 -> 52: l3cMeetsClaim_gen/l3cMeetsClaim_no_residual/l3cMeetsClaim_ends; H1Link 33 -> 34: AllowSoundSt_used; Lib.antt unchanged; no trusted edits) -> 40 modules, 1885 declarations, peak 18431.5 MB in the work tree (canonical rattle-src wrapper check 18431.3 MB at the 18.0 GB cap); two-declaration H1Link batch AllowSoundSt_used + AllowSoundSt_of_credit reverted after memory allocation of 41664 bytes failed at 18431.9 MB; single AllowSoundSt_of_credit reverted after memory allocation of 22528 bytes failed at 18431.5 MB; merged in f529373"
    cert_checker_round2: "cert-checker round 2 (7dedf3f on 522bc86 on 6bd11dd): 313 -> 335 tests (+22 in tests/test_forms_round2.py; tests/test_certcheck.py unchanged); P2 window transient call dip, 0F AE E8/F0/F8 fences + 0F AE /7 clflush, ELF fixture 11 certified functions mir 0..10 + probes mir 11..16 (elf sha256 e6f85991..., plan 6ec9d87a...); eval refresh E7-SUITE 335 (results d0cf4677, manifest 16b3cef0, manifest.yaml 53a99a24); artifact 1885/40 checker 335 (212 checksums before docs-1885, 213 after)"
    l2sim3: "2 declarations in new L2SimBudget.antt + Lib.antt adds pub mod L2SimBudget (between L2SimBridge and L2SimHalting; 40 exports; Lib module 41) + L2SimBridge.brMirCallsStep visibility-only pub, in work-l2sim3 on the 40/1876 baseline -> 41 modules, 1878 declarations in that work tree (merged with misc2: 41 modules, 1887 declarations), peak 18431.3 MB at the 18.0 GB cap; failed/reverted routes cdStepLeLive (1408 bytes at 18432.0 MB), cdStepLe/cdMoveLe and 8-decl helper subset (45056 bytes at 18431.5 MB), flatCallBudget_callRun (22528 bytes at 18431.6 MB), flatCallBudget_of_succ with Check pub marks (22528 bytes at 18431.5 MB); general FlatCallBudget/FlatCallBudgetIndirect derivation, CallFitsRun at RunB level and StackMachine.project_step pub mark open; merged in ca72f75"
    cert_checker_round3: "cert-checker round 3 hardening (aa661f6 on ca72f75): 335 -> 348 tests (+13 in new tests/test_hardening_round3.py; certcheck/ untouched; tests/test_certcheck.py unchanged sha256 1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035); fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit policy_report agreement, accepted certs re-verify, independent conservative frame bound and frame_bound = req-1 rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved (decode/unsupported_operand DecodeError-only; analyzer-only classes elf/interval/probe/root/unsupported_dynamic/unsupported_indirect pinned); CLI/manifest byte determinism across two emits for both policies on the 11-function fixture and single-byte raw tamper of cert/manifest/ELF detected; no bugs found; eval refresh E7-SUITE 348 (results d64c875b, manifest 620117f5, manifest.yaml bb4c3c83); artifact 1887/41 checker 348 (217 checksums before docs-1887, 218 after)"
    trim_imports: "unused-import trim (2f972ab on a1679d9 docs-1887): 890 wrapper-reported unused import names removed across 29 logic/stack/src/*.antt files (header use lines only; 0 declaration changes; Lib.antt untouched; per-module counts unchanged 41 modules / 1887 declarations; no visibility/pub marks; no trusted edits); canonical wrapper check on rattle-src exit 0, 41 modules / 1887 declarations admitted, 0 rejected, 0 holes, 229 dependency modules, 0 warnings (previously unused-import only), peak process/job 18431.8 MB at the 18.0 GB cap; trim work-tree peak 18431.9 MB vs baseline 18431.5 MB so no memory headroom recovered and the cap-blocked L2Sim call-budget route stays blocked (flatCallBudget_callRun 22528 B at 18431.6 MB; flatCallBudget_of_succ with Check pub marks 22528 B at 18431.5 MB; cdStepLeLive 1408 B at 18432.0 MB; cdStepLe/cdMoveLe and 8-decl helper subset 45056 B at 18431.5 MB; nothing attempted in this pass, nothing reverted); general FlatCallBudget/FlatCallBudgetIndirect derivation, CallFitsRun at RunB level and StackMachine.project_step pub mark open; report research/trim-imports-2026-12-27.md"
    cert_checker_round4: "cert-checker round 4 constant-index folding (01c2527 on 2f972ab): 348 -> 384 tests (+36 in new tests/test_index_constfold.py; certcheck/decode.py, checker.py, analyzer.py modified; errors.py unchanged; tests/test_certcheck.py unchanged sha256 1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035); Instr.const_imm for full-width B8/C7 reg-immediate moves; intra-block consts state in _resolve_lea_accesses (kill on any write/partial write to the canonical GPR, clear at incoming branch targets and calls/jumps/rets/leave; no propagation through copies/arith/xor); _s64-reduced folding of constant c*scale into exact stack displacement via _check_access(depth_shift=...); folded Push/Pop bounds (pop post-pop rsp disp-8/depth-8/gap-8); folded Push/Pop phase-3 analyzer validation; non-constant index still rejects indexed_stack_access; limits: only full-width immediate movs tracked per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot restores unsupported_dynamic, far offsets >= 2^63 like directly encoded far offsets; eval refresh E7-SUITE 384 (n == 384, tests_sha256 1ea045d8b83c, results 27f1b943, manifest bcba6f55, manifest.yaml 8ef1c034); artifact 1887/41 checker 384 (221 checksums before docs-384, 222 after)"
    cert_checker_round5: "cert-checker round 5 (4b4db4f on 01c2527 on 2f972ab): 384 -> 392 tests (+8: 7 in tests/test_index_constfold.py TestRound5ImmIndexAndNoBaseSib, 1 in tests/test_tooling.py test_fixture_const_index_fold_function; certcheck/checker.py docstring-only; decode.py and analyzer.py unchanged; errors.py unchanged; tests/test_certcheck.py unchanged sha256 1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035; tests/test_hardening_round3.py manifest ids range(11) -> range(12)); 32-bit B8+rd/C7 /0 zero-extended and REX.W C7 /0 sign-extended Instr.const_imm already tracked in decode.py, new tests pin folds, high-bit zero-extension store rejects access_above_entry, REX.W C7 -1 disp -24/depth 56/bound 64, frame_bound 63 rejects, partial/copy writes still kill and reject indexed_stack_access; no-base SIB [index*scale+disp] constant/no-provenance index stays ordinary non-stack with escape-store/read tracking preserved, provenance index still rejects indexed_stack_access, storing stack pointer via constant-index no-base SIB still arms stack_ptr_escape; fixture 12 certified functions mir 0..11 (new 11 const_index_fold @0x1640 phi 80, folded disp -0x10, access depth 72, read bound 80), extras renumbered 12..17, new probe 18 killed_const_index_probe @0x1740 rejecting indexed_stack_access at 0x1750, TEXT_SPAN stays 0x800, elf sha256 48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c (16384 B), plan sha256 bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0 (1681 B, 12 functions); limits: constants only from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative, folded spilled-slot restores unsupported_dynamic, far offsets >= 2^63 like directly encoded far offsets; eval refresh E7-SUITE 392 (n == 392, tests_sha256 1ea045d8b83c, results df41e828, manifest 17361a33, manifest.yaml 3736da83); artifact 1887/41 checker 392 (223 checksums before docs-392, 224 after)"
    cert_checker_round6: "cert-checker round 6 sound intra-block constant propagation (64e5b2a on 4b4db4f on 01c2527 on 2f972ab): 392 -> 424 tests (+32 in new tests/test_index_constprop.py: decode const_op metadata 3, copy propagation 5, zero idiom 3, arithmetic propagation 7, shift propagation 4, kills/partial writes 4, loop/control flow 3, propagation end-to-end 3; tests/test_index_constfold.py 3 stale no-propagation expectations updated to non-propagated killers 4883e201/4883ca01/48f7da, 43 cases unchanged; certcheck/decode.py additive defaulted Instr fields const_op/const_src/const_width/const_arg on pure register Neutral forms (non-rsp/rbp dest, 32/64-bit, no extra reads/writes: reg-reg mov 89/8B w=4/8 mov copy (64-bit src_reg provenance unchanged; 32-bit copies const_width=4); xor/sub same-reg zero idiom 28/29/30/31 mod=3 dest==src; add/sub imm 81/83 reg,imm and accumulator 05/2D w=4/8 with signed imm8/imm32 (64-bit keeps arith_op/arith_imm; 32-bit const_op only); inc/dec FF /0 /1; shl/shr imm8 C1 /4 /5 and by-1 D1 /4 /5 w=4/8 only; byte/word/by-CL/sal/sar/rotate kill only); certcheck/checker.py single shared _const_result(ins, consts) helper computed before the _written_gprs(ins) kill loop in _resolve_lea_accesses: exact unsigned 64-bit result (mov copy mask; zero 0; add/sub/inc/dec accepted only if 0 <= result <= mask; shl only if count < 8*width and no shifted-out bits; shr exact; counts >= width unknown; overflow/underflow/wrap drop to unknown), then const_imm or new_const sets dest; branch-target/call/jump/ret/leave clears and partial/unknown write kills unchanged; analyzer.py docstring-only (shared resolver); no ELF fixture changes (12 certified functions mir 0..11 + probes mir 12..18, TEXT_SPAN 0x800, elf sha256 48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c (16384 B), plan sha256 bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0 (1681 B, 12 functions)); tests/test_certcheck.py unchanged sha256 1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035; limits: straight-line only (cleared at incoming branch targets, calls/jumps/rets, leave), no memory/lea/multi-register (except same-reg zero idiom) propagation, wrap-exact add/sub and hardware shift-count masking conservatively unknown, no-base SIB never folded stack-relative, folded spilled-slot restores unsupported_dynamic, far offsets >= 2^63 like directly encoded; eval refresh E7-SUITE 424 (n == 424, tests_sha256 1ea045d8b83c, results 50f1b276, manifest 8e819e1d, manifest.yaml 6e66b924); artifact 1887/41 checker 424 (226 checksums before docs-424, 227 after); 2026-12-29 batch: library 41/1906 (L3Closure 54 l3cMeetsClaim_gen_K/l3cMeetsClaim_always, LeafK 26 theorem1_leaf_K_erun_ok, H1Link 36 AllowSoundSt_of_credit, Term pub rootfuel_P2/run_terminates_P2/ends_exists_P2, P03Concrete 96 blocker package toyA_call_const/codeP1_zero_shape/codeP2_zero_shape/codeP2_base_shape/codeP2_rec_shape/codeP3_zero_shape/codeP1_enter_required/codeP2_enter_required/codeP3_enter_required/res_no_fault/res_no_handled_call, L2SimBridge 6 flatCallBudget_of_succ, visibility-only pub StackMachine.project_step/stepB_erased/project_run/Replay.call_over_budget_rejected/Check.toy_pc/toy_used/valid_used; L2SimBudget.project_calls_callFits reverted at memory allocation of 4718592 bytes failed/18429.4 MB), canonical wrapper exit 0, 0 warnings, peak 18431.5 MB at 18.0 GB cap; cert-checker 708 tests (round 7 constprop +32, real-ELF shapes +38, hardening +30, E7 prep +9; tests_sha256 1ea045d8b83c); eval refresh E7-SUITE 708 (results 33f7acf2, manifest 660751a5, manifest.yaml b8121e3f); artifact M1-toy-partial-1906 262 checksums before docs-1906, 263 after"

binary: null                        # no executable, no ELF, no hashes

claim:
  name: K_toy
  always: "Unit {0}"
  ensures: "status ≡ 0"
  may_panic: false
  total: "some usual_assumptions"
  detaches: false
  limit_present: false
  canonical_claim_hash: null
  status: "toy Claim {0,0} definition only; no MeetsClaim/IsBuiltFrom link"

budget:
  B_root: null                      # proposed RuntimeConfig.main_stack_budget
  E_rt: null                        # proposed RuntimeConfig.main_runtime_reserve
  E_sig: null                       # new signal envelope; 0 when no handlers
  toy_B:
    P0: "B ≥ 96"
    P1: "B ≥ 112"
    P2: "x < 256 → B ≥ 64 + (x + 1) * 32 (per x); universal over ToyArgs: B ≥ 8256"
    P3: "B ≥ 104"
  toy_B_threshold_necessity:
    P0: "P0_need : Res ... n (codeP0 0 args) → 32 ≤ n; P0_threshold : ResProof ... ToyArgs B → 96 ≤ B"
    P1: "P1_need : ... → 48 ≤ n; P1_threshold : ResProof ... ToyArgs B → 112 ≤ B"
    P2: "P2_need : Res codeP2 3 n (codeP2 3 [ int u8 (pos x) ]) → 32 * x ≤ n; P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B (universal; round 1); P2_threshold_args remains the per-x form; no_P2_at_96 and no_P2_x1_at_96 are stored negatives"
    P3: "P3_need : ... → 40 ≤ n; P3_threshold : ResProof ... ToyArgs B → 104 ≤ B"

table:
  phi_hash: null                    # no φ decoded from bytes, no canonical serializer yet
  function_count: 6
  phi_values_sorted: [[0, 64], [1, 32], [2, 48], [3, 32], [4, 40], [5, 24]]
  symbolic_w: "toy_w : FunctionId → ℕ; 0→64, 1→32, 2→48, 3→32, 4→40, 5→24, other→0"
  table_agree: null                 # TableAgree(φ, w, p) is an obligation; only w := toy_w is instantiated
  status: "toy weight table only; no φ, no TableAgree theorem"

certificate:
  format_version: "M1 Check.antt toy relation (not the real V(φ,E,π,ρ))"
  sha256: null
  analyzer_sha256: null
  checker_sha256: null
  checker_verdict: null             # Valid is a proof-obligation record, not a decidable checker
  certificate_hash: null
  per_function_entries: null        # no real certificate entries at M1
  proved_rejections: ["N1_rejected", "drop_rejected", "jump_probe_rejected_d", "jump_probe_rejected", "jump_valid_rejected", "jump_valid_rejected_all", "no_gaps_desc", "no_P0_at_64", "no_P2_at_96", "no_P0_at_95", "no_P1_at_111", "no_P3_at_103", "no_P2_x1_at_96"]  # jump_probe_rejected(_d) at ProbeWitness level; jump_valid_rejected(_all) at Valid level; no_gaps_desc is the descending-probe negative; no_* are stored N2/below-threshold negatives
  proved_properties: ["target_closure", "not_in_5_4", "valid_sound", "fixtValid", "root_step_calls", "entry_le_is_root_guard", "used_eq_step", "step_match", "run_match", "no_calls_fault", "no_stack_fault", "no_stack_abort", "keep_no_faults", "has_res_no_faults", "pages_covered", "probe_pages_covered", "valid_sound_strong", "keep_no_faults_with_valid", "pages_covered_abs", "l2sim_no_call_fault_to_no_stack_fault", "valid_sound_to_no_stack_fault", "probe_prev_touch", "probe_history_from_seq", "probe_sequence_run", "project_stepE", "replay_step", "replay_run", "for_frame_exhaust_rejected", "call_over_budget_rejected", "p0_replay_of_run", "small_replay_example", "toy_res_of_toycode", "step_toy_enter", "run_terminates_toy2", "ending_toy", "has_res", "has_res_toy", "has_res_HasRes", "room_A_to_B", "room_B_to_A", "room_equiv", "main_entry_plus_8", "main_entry_slack", "handshake_form_b", "side_requires", "side_budget", "no_residual_heap", "no_residual_table", "no_residual_type", "no_residual_user", "manifest_no_residual_ok", "T1Hyp_close", "theorem1_restricted_closed", "replay_keep_BE", "old_to_stepB", "old_is_move", "old_runB", "old_runs_B", "old_keep_BE", "has_res_old_keep_BE", "replay_has_res_old", "l2model_l3", "theorem1_l3", "theorem1_l3_toy", "intoy_uninhabited", "leafInToy", "leafInToyTables", "leafResProof", "l2simCall", "l2simCallNoStackFault", "concreteFlatCallFits", "replay_by_old", "replay_step_old", "toy_step_inv", "toy_run_old", "old_to_nse", "toy_nse_to_old", "live_match_call_fits", "match_call_fits", "replay_run_res", "replay_has_res", "fair_to_fairMIR", "fairMIR_to_fairBE", "fair_to_fairBE", "may_block_toy", "fair_to_fairBE_may_block", "replay_has_res_fair", "keep_BE_false", "leafStarts", "leafRun", "leafFair", "leafRuns", "leafKeepConcrete", "leafInToyC", "leafResProofNil", "leafResProofToyArgs", "leafResProof64", "leafTableAgree", "leafSequential", "leafTotal", "leafSide", "leafRequires", "leafExec", "leafHandshakeCode", "leafBuilt", "leafInput", "leafErun", "leafFairNonKilled", "leafHandshakeOk", "leafEnvLedger", "leafRunOf", "leafWitness", "leafExplains", "leafT1Concrete", "leafHypR_from", "leafHypToyL3_uninhabited", "theorem1_leaf_toy", "ToyCodeA", "CodeAdm", "InToyR.code_adm", "ToyResR", "ResMatchR", "ResCtxR", "LiveMatchR", "MatchStateR", "resmatchR_of_res_codeA", "toy_res_of_codeA", "step_match_R_enter", "root_lm_R", "init_match_R", "starts_match_R", "run_match_R", "no_calls_fault_R", "no_stack_fault_R", "no_stack_abort_R", "keep_no_faults_R", "has_res_no_faults_R", "theightR", "theight_wrap_le", "step_toy_R_enter", "run_terminates_toy2_R", "ending_toy_R", "has_res_R", "has_res_HasRes_R", "leaf_keep_R", "leaf_keep_tables_R", "leafInvR", "leafRequiresR", "t1hyp_empty", "t1hyp_toy_empty", "keepBE_leaf_false", "keepB_leaf_zero_false", "enter_leaf_never_abortTree", "theorem1Statement_witness", "hasRes_witness", "hasResNoFaults_witness", "startsB_leaf", "badRunLeaf", "badFairLeaf", "badRunsLeaf", "ends_witness", "noStackAbort_stutter", "requiresToy_witness", "toyArgs_nil", "toyArgs_single", "res_witness", "resRow_witness", "resMatch_witness", "resCtx_witness", "liveMatch_witness", "matchState_witness", "leafCodeResProof", "rootfuel_leaf", "fderiv_witness", "fuelState_witness", "liveFuel_witness", "probeWitness_witness", "handshakeCode_witness", "handshakeOk_witness", "tableAgree_witness", "isBuilt_witness", "requires_witness", "side_witness", "envLedger_witness", "fairNonKilled_witness", "residualLedger_witness", "manifestNoResidual_witness", "ToyCallersR", "ToyThreadR", "ToyStateInvR", "toy_step_inv_R", "toy_inv_start_R", "toy_run_inv_R", "toy_run_old_R", "toy_no_spawn_R", "ToyOldStep", "replay_step_R", "toy_step_old_MIR_R", "toy_run_old_MIR_R", "live_match_call_fitsR", "match_call_fitsR", "replay_run_res_R", "replay_has_res_R", "has_res_old_keep_BE_R", "Keep_BE_R", "fair_to_fairMIR_R", "fairMIR_to_fairBE_R", "fair_to_fairBE_R", "fair_to_fairBE_may_block_R", "replay_has_res_fair_R", "keep_BE_R_false", "T1HypR", "T1HypR_toy", "T1CoreR", "T1HypR_close", "theorem1_restricted_R", "theorem1_restricted_closed_R", "theorem1_at_witness_R", "theorem1_at_witness_core_R", "theorem1_at_witness_toy_R", "theorem1_with_mir_keep_R", "theorem1_l3_R", "theorem1_l3_toy_R", "leaf_keep_toyw_R", "leafWitnessR", "leafHypR_toy_from", "leafT1CoreR_from", "theorem1_leaf_toy_R", "theorem1_leaf_toy_R_core", "leaf_concl_inv_R", "leaf_concl_run_R", "theorem1_leaf_toy_R_from_L3", "witness_fails_keep_BR", "witness_fails_keep_BR_leaf", "lcLeafNoResidual", "lcStepReach", "lcStepsReach", "lcStartEq", "lcNoAbortKind", "lcNoAbortAt", "lcNotUniversalBuilt", "lcNotUniversalHandshake", "lcEmptyPreambleNoHandshake", "lcIsBuiltToHandshake", "lcMirRun", "lcFairMIR", "lcFairRun", "lcStartsB", "lcMirNoStackExhaust", "lcLeafReplay", "theorem1_leaf_toy_R_closed", "theorem1_leaf_toy_R_closed_keep", "modelW", "model", "modelR", "modelResources", "modelT", "allowModel", "allowModel_zero", "allow_spend_model", "allow_split_model", "allow_rejoin_model", "res_ret_model", "P0_model", "allow_spend_96_32", "allow_split_96_32", "allow_rejoin_64_32", "leaf_keep_R_model", "has_res_model", "l3cSequential", "l3cNotUniversalSequential", "l3cMeetsClaim", "l3cLeafHypPointed", "l3cLeafCore", "l3cNotHypToyL3R", "l3cNotHypToyL3R_handshake", "l3cNotHypL3R", "l3cNotL3ModelL3R", "l3cModelR_returned", "l3cLegacyModel_returned", "l3cLeafWitnessLegacy", "l3cLeafConcl", "l3cTheorem1_leaf_from_L3m_only", "l3cTheorem1_l3_toy_R_leaf", "l3cLeafFromL3_empty", "l3cErunAbort", "l3cAbortRunOf", "l3cAbortFair", "l3cAbortHandshake", "l3cAbortLedger", "l3cMayEndAs", "fp0", "p0Program", "p0_enter_eq", "pc_denotation", "pc_Cfinal_bool", "pc_Cfinal_ret0", "p0_no_codeP0", "pc_no_toyA_at_call", "p0_not_intoy_nil", "puFunction", "puBody", "OneU8", "puProgram", "puInToy", "puInv", "puRequires", "puResProof", "pu_keep_R", "puHasRes", "P1_model", "P2_model", "P3_model", "rowP0_model", "rowP1_model", "rowP2_model", "rowP3_model", "drop_cells", "allow_drop", "fresh_supply_zero", "split_supply", "split_fresh", "Saved", "CtxPossible", "CtxPossible_allow", "AllowPossible_drop", "CtxPossible_nil", "LivePossible", "LivePossible_sound", "MatchPossible", "CtxPossible_call", "CtxPossible_return", "AllowHolds", "AllowPossible", "AllowCredit", "AllowSound", "model_fresh_possible", "allow_possible", "AllowHolds_drop", "AllowHolds_rejoin", "AllowHolds_split_upd", "AllowHolds_spend_upd", "AllowCredit_calls", "AllowSound_zero", "AllowSoundSt", "model_live_sound", "AllowPossible_drop_model", "model_ctx_nil", "AllowSoundSt_zero", "AllowSoundSt_calls", "KZeroOK", "K_bad", "k_toy_KZeroOK", "k_bad_not_OK", "resproof_ignore_K", "has_res_K", "HasResR_K", "has_res_HasRes_K", "hasresR_leaf_K_bad_false", "zRun", "zRuns", "zEnds", "stepMatch_halts", "stepMatch_table_exhausts", "stepMatch_chooses", "stepMatch_reserves", "stepMatch_calls", "stepMatch_calls_fault", "stepMatch_returns", "StepMatchPossible", "StepBMatchPossible", "stepMatch_AllowSoundSt", "stepBMatch_AllowSoundSt", "simEqR", "simEq_not_both", "simEq_live", "simEq_fault", "simEq_fault_back", "simEq_abort", "simEq_depth", "l2simSimEq", "l2simHalting", "l2simHaltingNoStackFault", "valid_phi_leaf_call_fits", "haltingClosure", "K_unit", "k_unit_KZeroOK", "leaf_keep_tables_R_model", "has_res_K_model", "HasResR_unit_model", "leaf_keep_unit_model", "leaf_keep_tables_unit_model", "has_resR_toy_model", "no_P0_at_64_model", "no_P1_at_111_model", "no_P2_at_96_model", "no_P3_at_103_model", "pu_keep_R_model", "puHasRes_model", "Keep_BE_R_old", "has_res_old_BE_K", "has_res_K_old_BE", "replay_has_res_K_R", "replay_has_res_fair_K_R", "lcLeafReplay_unit", "FlatCallBudget", "FlatCallBudgetIndirect", "brMirCallsStep", "flat_run_call_fits", "flat_run_indirect_call_fits", "valid_sound_to_no_stack_fault_R", "leaf_valid_sound_to_no_stack_fault_R"]  # fixtValid is the positive probed-sub Valid fixture; root/used_eq are the round-1 credit layer; round-2 match layer, round-3 L2 additions, the 2026-12-24 modules are in the main library; valid_sound_faulted_run is a counterexample theorem; has_res is proved for K_toy under legacy InToy (vacuous) and over InToyR (PortR.antt, with concrete leaf_keep_R/leaf_keep_tables_R), and intoy_uninhabited proves legacy InToy has no inhabitant (so legacy-InToy theorems are vacuous); InToyR is inhabited (leafInToy/leafInToyTables/leafResProof, code_adm/ToyCodeA/CodeAdm) and the toy match/HasRes layer is ported to it (PortR.antt), while Replay/KeepBE/Theorem1* still take legacy InToy; ConcreteT1.antt gives a concrete 4-step leaf run (leafStarts/leafRun/leafFair/leafRuns), leafKeepConcrete, concrete leaf ResProofs and L3 fields, T1HypR_toy/leafHypR_from, leafHypToyL3_uninhabited and theorem1_leaf_toy; Vacuity.antt proves T1Hyp/T1Hyp_toy/HypL3/HypToyL3 empty, Keep_BE for leafProgram empty for all K/B (keepBE_leaf_false), Keep_B at B=0 empty (keepB_leaf_zero_false), leaf henter empty, HasRes/HasResNoFaults inhabited only vacuously, and supplies inhabited witnesses for Starts_B/RunB/FairB/Runs_B/Ends/NoStackFault/NoStackAbort/RequiresToy/ToyArgs/ResProof/Res/ResRow/ResMatch/ResCtx/LiveMatch/MatchState/L3 records/Term fuel records; L2Sim is inhabited only degenerately (l2simCall: constant callR, pure-stutter stutterRun, no Starts_B/Runs_B/FairB); keep_BE_false shows Keep_BE over arbitrary RunBE is false as stated; replay_run_res/replay_has_res/replay_has_res_fair need NotStackExhaustStep; replay_keep_BE/has_res_old_keep_BE/replay_has_res_old need the old-only premise (OldStepBE at every step); theorem1_l3_toy/theorem1_leaf_toy are conditional on L3ModelL3/HypToyL3/run premises (HypToyL3 empty); T1HypR_toy is_built/handshake_code/no_residual open; NoResidualAbort/MeetsClaim_phi/L3Model unknown; PortR2.antt (124, commit 1f3068e) ports the old-only replay/Keep_BE/fairness/Theorem 1 wiring to InToyR: ToyCallersR/ToyThreadR/ToyStateInvR, toy_step_inv_R/toy_inv_start_R/toy_run_inv_R/toy_run_old_R/toy_no_spawn_R, ToyOldStep/replay_step_R (table-overflow exhaust replayed as old table_exhausts), toy_step_old_MIR_R/toy_run_old_MIR_R (literal OldMIRStep under not TableExhaustStep), replay_run_res_R/replay_has_res_R/has_res_old_keep_BE_R/replay_has_res_fair_R, fair_to_fairMIR_R/fairMIR_to_fairBE_R/fair_to_fairBE_R/fair_to_fairBE_may_block_R, Keep_BE_R/keep_BE_R_false, T1HypR/T1HypR_toy/T1CoreR/T1HypR_close, theorem1_restricted_R/theorem1_restricted_closed_R/theorem1_at_witness_R/theorem1_at_witness_core_R/theorem1_at_witness_toy_R/theorem1_with_mir_keep_R, theorem1_l3_R/theorem1_l3_toy_R, leaf_keep_toyw_R (64 <= B), leafWitnessR, leafHypR_toy_from, leafT1CoreR_from, theorem1_leaf_toy_R_core (only NoResidualAbort K_toy leafProgram left), theorem1_leaf_toy_R (also is_built/handshake_code over Exec), leaf_concl_inv_R/leaf_concl_run_R (refl), theorem1_leaf_toy_R_from_L3, witness_fails_keep_BR/witness_fails_keep_BR_leaf (Keep_BR empty for B < 64 at leaf); legacy modules intact; LeafClose.antt (80, commit 8f8487a) closes NoResidualAbort K_toy leafProgram (lcLeafNoResidual via LcReach/lcStepReach/lcStepsReach/lcStartEq/lcNoAbortKind/lcNoAbortAt), refutes the universal is_built/handshake_code fields (lcNotUniversalBuilt/lcNotUniversalHandshake/lcEmptyPreambleNoHandshake, strongest variant lcIsBuiltToHandshake), supplies concrete leaf lcMirRun/lcFairMIR/lcFairRun/lcStartsB/lcMirNoStackExhaust and lcLeafReplay, and proves the fully closed theorem1_leaf_toy_R_closed/theorem1_leaf_toy_R_closed_keep (no remaining hypotheses beyond R, T, it); theorem1_leaf_toy_R/theorem1_with_mir_keep_R stay unclosed (universal fields false over arbitrary Exec); open: L3ModelL3R/HypToyL3R in theorem1_l3_toy_R in general (L3Closure.antt 49, aaabd75 refutes HypToyL3R/HypL3R and L3ModelL3R at the leaf via l3cNotHypToyL3R/l3cNotHypL3R/l3cNotL3ModelL3R; inhabits LeafHypPointed/l3cLeafHypPointed, T1CoreR/l3cLeafCore, SequentialSubset leafProgram/l3cSequential with universal refuted l3cNotUniversalSequential, and MeetsClaim_phi leafProgram zero K_toy 64 leafExec/l3cMeetsClaim; supplies returned-run-restricted l3cModelR_returned/l3cLegacyModel_returned/l3cLeafWitnessLegacy and l3cLeafConcl; unrestricted legacy L3ModelL3 at the leaf is not refuted and arbitrary-program L3ModelL3R open), arbitrary-K HasRes/Keep_BR, legacy Replay/KeepBE/Theorem1* still on legacy InToy, codeP0-codeP3 no concrete InToyR inhabitants, NotStackExhaustStep, executable/MIR correspondence, L2Sim degenerate, valid_sound -> Keep_B; ResourcesInst.antt (25, 1270a29 on top of 30e077f) constructs concrete modelR/modelT from trusted RattleSep.Proofs.Model.build_model (a_table ℕ zero) and instantiates allowModel/allow_spend_model/allow_split_model/allow_rejoin_model, res_ret_model, P0_model-P3_model (P2 per-x), rowP0_model-rowP3_model, leaf_keep_R_model, has_res_model, closing the no-semantic-Resources/Table-instance residual (H1 model-instance residual closed); 1734 batch: H1Link.antt (33, 76e1a9f) adds concrete carrier AllowHolds on modelR.Carrier, AllowPossible/allow_possible, AllowHolds_drop/rejoin/split_upd/spend_upd, AllowCredit_calls/AllowSound/AllowSound_zero/AllowSoundSt/AllowSoundSt_zero/AllowSoundSt_calls/model_live_sound, AllowPossible_drop(_model), Saved/CtxPossible split/rejoin invariant (CtxPossible_nil/call/return/allow, model_ctx_nil), so the possibility-level stack-credit link from Allow modelT n to StackThread.used/B is proved; still open: cell-level iff/countermodel for old restore (blocked: RattleSep.Proofs.Model exports only build_model; carrier cells/holds/table_at private; exact needed trusted lemma in research/h1-link-2026-12-25.md), the concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; earlier attempt (StepMatchPossible hit kernel ResourceLimit unfolding each_below at 18 and 20 GiB; call/return semantics CtxPossible_call/CtxPossible_return); the 1735 batch adds ResourcesInst +1 (24 -> 25: P2_universal_model), so universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); artifact package refreshed to 1701/27 (M1-toy-partial-1701, 141 checksum entries, RESULT: PASS, 5e22a45), refreshed to 1734/28 in commit `e212334` (144 checksum entries), refreshed to 1735/28 in commit `a7efc79` (M1-toy-partial-1735, 145 checksum entries); P03Concrete.antt (83, 4c6d887) proves P0 blocked (p0_no_codeP0/p0_not_intoy_nil), documents P1-P3 blockers (handled-call continuation; P2 recursion calls; P1 state-dependent loop3; P3 choose (fin 1) not MIR-producible), and supplies a new non-empty-argument InToyR inhabitant puInToy with puRequires/puResProof/pu_keep_R for all B/puHasRes; P0-P3 threshold realizations for concrete programs remain unachieved
  indirect_sites: null
  probe_sites: null
  tls_sites: null
  dynamic_stack_sites: null
  status: "toy Instr/Cert/Valid, Valid-level branch-jump rejection (jump_valid_rejected_all), positive probed-sub Valid fixture (fixtValid), ToyState/ToyRun/NoCallFault, valid_sound, round-3 L2 additions (frame-relative pages_covered/probe_pages_covered, Gaps_boundary_at_8193, valid_sound_strong, valid_sound_faulted_run counterexample, bridge interface lemmas) and L2Sim (absolute-page PageGapsOK/pages_covered_abs, PhiAgree/L2Sim/ValidNoCallFault, valid_sound_to_no_stack_fault conditional on L2Sim, path-level probe_sequence_run) proved; L2SimInhabit.antt (47) adds flatCert/callCode/callRun/validCall/phiAgreeCall/validNoCallFaultCall/stutterRun and l2simCall (all eight L2Sim fields), l2simCallNoStackFault, l2simCallBundle, phiCallBudget/flatCallFitsMir/concreteFlatCallFits; L2SimHalting.antt (17) adds non-degenerate halting l2simHalting, l2simHaltingNoStackFault, root-call valid_phi_leaf_call_fits and haltingClosure; L2SimBridge.antt (5) adds FlatCallBudget/FlatCallBudgetIndirect, brMirCallsStep and generic all-step flat_run_call_fits/flat_run_indirect_call_fits under explicit flat call-budget guards (guard derivation from a run reverted at the 18 GiB cap; canonical brMirCallsStep only); L2SimValidR.antt (1) adds valid_sound_to_no_stack_fault_R (InToyR B4 port) and L2SimValidRLeaf.antt (1) its concrete leaf instance; stored N2/below-threshold negatives proved; valid_sound/valid_sound_strong still do not connect to Keep_B; the L2SimInhabit inhabitant is degenerate (constant callR, pure-stutter stutterRun; no Starts_B/Runs_B/FairB) while L2SimHalting supplies the non-degenerate halting instance (flat half loops by jmp); the bridge lemmas carry an unused Valid premise; Valid+PhiAgree are unused in the B4 proof and in flatCallFitsMir; Vacuity.antt (92) records inhabited witnesses for Valid/ToyRun/NoCallFault/ProbeWitness/L2Sim/PhiAgree/ValidNoCallFault and ConcreteT1.antt (87) adds leafSequential/leafRunOf; PageGapsOK/GapsOK/ProbeOK are private in Check/L2Sim"

proof:
  stack_judgment: toy_partial      # not symbolic_proved; no ⊢_res^w p : K@B theorem
  proof_manifest_sha256: null
  axioms: []
  new_trusted_primitives: []
  trusted_base_manifest_sha256: null
  side_condition_hash: null         # no serialized Side record or hash
  side_conditions_ok: null
  side_condition_scope: "toy: explicit ℕ ≤ premises on P0–P3, discharged by omega; threshold necessity proved for P0/P1/P3 and P2 per-call P2_need + per-x P2_threshold_args + universal P2_threshold at 8256 (round 1); no ∀ x ⊨ requires. Side(φ,B,params(x)) yet"
  status: "project_step, project_run (local ErasedRun shape, no fairness/goal transfer yet), P0–P3 positives (universal over ToyArgs), P0/P1/P3 threshold necessity, universal P2_threshold (8256), stored N2/below-threshold negatives, no_gaps_desc, root-credit lemmas, used_eq invariant, jump_valid_rejected(_all), fixtValid and valid_sound proved; round 2: InToy, ResMatch/ResCtx/LiveMatch/MatchState, step_match for all seven StackStep constructors, stepB_match, run_match, no_calls_fault, no_stack_fault, no_stack_abort, keep_no_faults, HasResNoFaults, has_res_no_faults; round 3: Term.antt, Witness.antt, Theorem1.antt, Allow pile + split/rejoin, split d_call.spend consumed by ResCtx/step_match_enter, L2 additions; 2026-12-24: L3.antt, L2Sim.antt, Replay.antt (79 -> 85: extended StackStepE, OldBy/OldMIRStep/OldStepE/OldStepBE, replay_by_old/replay_step_old), HasRes.antt (89 -> 90, has_res for K_toy under legacy InToy), Theorem1.antt 16, Theorem1Closed.antt 14 -> 12 (replay_keep_BE, old-only bridge, has_res_old_keep_BE, replay_has_res_old), Theorem1L3.antt 7; 989 batch: ToyProgram.antt 35 (leafDecls/leafFunction/leafCode/leafProgram; intoy_uninhabited — legacy InToy is uninhabited), L2SimInhabit.antt 47 (flatCert/callCode/callRun/validCall/phiAgreeCall/validNoCallFaultCall, stutterRun, l2simCall all eight fields, l2simCallNoStackFault, concreteFlatCallFits), InToyFix.antt 60 (wrapper-aware InToyR, ToyCodeW/toycode_to_W, leafInToy/leafInToyTables, wrap_res, leafResProof, leaf_wrapped_res(_tables)), KeepBE.antt 89 (ToyStateInv, toy_step_inv/toy_run_inv/toy_run_old, old_to_nse/toy_nse_to_old, live_match_call_fits/match_call_fits, replay_run_res/replay_has_res, fair_to_fairMIR/fairMIR_to_fairBE/fair_to_fairBE, may_block_toy/fair_to_fairBE_may_block, replay_has_res_fair, keep_BE_false); 1341 batch: ConcreteT1.antt 87 (concrete leaf run leafStarts/leafRun/leafFair/leafRuns, leafKeepConcrete, leafInToyC/leafResProofNil/leafResProofToyArgs/leafResProof64, leafTableAgree/leafSequential/leafTotal/leafSide/leafRequires, leafExec/leafHandshakeCode/leafBuilt/leafInput/leafErun/leafFairNonKilled/leafHandshakeOk/leafEnvLedger/leafRunOf/leafWitness/leafExplains, leafT1Concrete, T1HypR_toy/leafHypR_from, leafHypToyL3_uninhabited, theorem1_leaf_toy), InToyFix.antt 60 -> 62 (ToyCodeA/CodeAdm/InToyR.code_adm), PortR.antt 171 (ToyResR/ResMatchR/ResCtxR/LiveMatchR/MatchStateR, resmatchR_of_res_codeA/toy_res_of_codeA, step_match/stepB_match/run_match, root_lm/init_match/starts_match, no_calls_fault/no_stack_fault/no_stack_abort/keep_no_faults/has_res_no_faults, theightR/step_toy_enter/run_terminates_toy2/ending_toy, has_res/has_res_HasRes for InToyR, concrete leaf_keep_R/leaf_keep_tables_R, leafInvR/leafRequiresR), Vacuity.antt 92 (t1hyp_empty/t1hyp_toy_empty, keepBE_leaf_false, keepB_leaf_zero_false, enter_leaf_never_abortTree, theorem1Statement_witness, hasRes_witness/hasResNoFaults_witness, inhabited Starts_B/RunB/FairB/Runs_B/Ends/NoStackFault/NoStackAbort/RequiresToy/ToyArgs/ResProof/Res/ResRow/ResMatch/ResCtx/LiveMatch/MatchState/L3 records/Term fuel records); remaining: HasRes for arbitrary K without a K-side ensures assumption (ResK proves it under KZeroOK and refutes the unrestricted form at the leaf), Replay/KeepBE/Theorem1* still take legacy InToy (uninhabited; toy match/HasRes layer ported to InToyR in PortR), codeP0-P3 have no concrete InToyR inhabitants, no concrete Runs_B/FairB/Starts_B leaf run in PortR, T1HypR_toy is_built/handshake_code/no_residual open, concrete Theorem1 witness, non-degenerate L2Sim/flat-MIR simulation, NotStackExhaustStep (exact run hypothesis), executable/MIR correspondence (RunOf/Explanation -> MIRRun), unrestricted Keep_BE false as stated (keep_BE_false; Vacuity.keepBE_leaf_false for leafProgram), old-only bridge still conditional, full RQ1 Theorem 1, no concrete Resources/Table instance, NoResidualAbort/MeetsClaim_phi/L3Model unknown, no concrete Exec/Handshake_code/IsBuiltFrom_φ/SequentialSubset/RunOf/NoResidualAbort inhabitants in Theorem1L3 itself (ConcreteT1/Vacuity give leaf instances); 1465 batch: PortR2.antt 124 adds the InToyR toy invariant, old-only replay/Keep_BR/fairness bridge, Theorem1R (T1HypR/T1HypR_toy/T1CoreR/T1HypR_close, theorem1_restricted_R/theorem1_restricted_closed_R/theorem1_at_witness_R(_core_R/_toy_R)/theorem1_with_mir_keep_R, theorem1_l3_R/theorem1_l3_toy_R), concrete leaf theorem1_leaf_toy_R_core (only NoResidualAbort K_toy leafProgram left), theorem1_leaf_toy_R (also universal is_built/handshake_code), leaf_concl_inv_R/leaf_concl_run_R (refl), leaf_keep_toyw_R (64 <= B), witness_fails_keep_BR/witness_fails_keep_BR_leaf (sharp threshold 64); remaining: NoResidualAbort K_toy leafProgram, universal is_built/handshake_code, hseq/L3ModelL3R/HypToyL3R, replay_has_res_fair_R hypotheses (no concrete leaf MIRRun/IsFair/Starts_B), arbitrary-K HasRes/Keep_BR, legacy Replay/KeepBE/Theorem1* still legacy-InToy, codeP0-codeP3 no concrete InToyR inhabitants, NotStackExhaustStep, executable/MIR correspondence, L2Sim degenerate, valid_sound -> Keep_B, no concrete Resources/Table instance, artifact package was a 1545/24 snapshot at that stage; 1545 batch: LeafClose.antt 80 adds lcLeafNoResidual (NoResidualAbort K_toy leafProgram closed), lcNotUniversalBuilt/lcNotUniversalHandshake/lcEmptyPreambleNoHandshake/lcIsBuiltToHandshake (universal is_built/handshake_code refuted), concrete leaf lcMirRun/lcFairMIR/lcFairRun/lcStartsB/lcMirNoStackExhaust, lcLeafReplay, and fully closed theorem1_leaf_toy_R_closed/theorem1_leaf_toy_R_closed_keep (no remaining hypotheses beyond R, T, it); remaining: theorem1_leaf_toy_R/theorem1_with_mir_keep_R stay unclosed (universal fields false over arbitrary Exec), hseq/L3ModelL3R/HypToyL3R, arbitrary-K HasRes/Keep_BR, legacy Replay/KeepBE/Theorem1* still legacy-InToy, codeP0-codeP3 no concrete InToyR inhabitants, NotStackExhaustStep, executable/MIR correspondence, L2Sim degenerate, valid_sound -> Keep_B, no concrete Resources/Table instance, artifact package refreshed to 1545/24 in commit `a43e8fd` (`RESULT: PASS`, 129 checksum entries); 1562 batch: ResourcesInst.antt 17 (30e077f) constructs concrete modelR/modelT from trusted RattleSep.Proofs.Model.build_model (a_table ℕ zero) and instantiates allowModel/allowModel_zero/allow_spend_model/allow_split_model/allow_rejoin_model, res_ret_model, P0_model, leaf_keep_R_model and has_res_model, closing the no-semantic-Resources/Table-model-instance residual; 1701 batch: ResourcesInst.antt 17 -> 24 (1270a29) adds P1_model (all B >= 112), P2_model (per-x, x < 256, B >= 64 + (x+1)*32), P3_model (all B >= 104) and rowP0_model-rowP3_model over modelR/modelT, so all four P-code tables have concrete ResProof/ResRow instances, while no theorem links Allow modelT n to StackThread.used/B/w; the 1735 batch adds universal P2 at 8256 as `P2_universal_model` (`Toy.P2_universal` is now `pub`); 1611 batch: L3Closure.antt 49 (aaabd75) refutes HypToyL3R/HypL3R at the leaf by the empty-preamble lcBadExec (l3cNotHypToyL3R/l3cNotHypToyL3R_handshake/l3cNotHypL3R) and L3ModelL3R at the leaf by the aborting run l3cErunAbort (l3cNotL3ModelL3R), inhabits LeafHypPointed/l3cLeafHypPointed, T1CoreR/l3cLeafCore, SequentialSubset leafProgram/l3cSequential (universal refuted l3cNotUniversalSequential) and MeetsClaim_phi leafProgram zero K_toy 64 leafExec/l3cMeetsClaim, supplies returned-run-restricted witnesses l3cModelR_returned/l3cLegacyModel_returned/l3cLeafWitnessLegacy, and re-exports the closed leaf conclusion l3cLeafConcl (l3cTheorem1_leaf_from_L3m_only/l3cTheorem1_l3_toy_R_leaf/l3cLeafFromL3_empty); remaining: theorem1_leaf_toy_R/theorem1_with_mir_keep_R stay unclosed, unrestricted legacy L3ModelL3 at the leaf not refuted, arbitrary-program L3ModelL3R, arbitrary-K HasRes/Keep_BR, legacy Replay/KeepBE/Theorem1* still legacy-InToy, codeP0-codeP3 no concrete InToyR inhabitants, NotStackExhaustStep, executable/MIR correspondence, L2Sim degenerate, valid_sound -> Keep_B, H1 semantic link open (at the 1701 stage), artifact package refreshed to 1701/27 (`M1-toy-partial-1701`, 1701 declarations / 27 modules including `P03Concrete` 83; commit `5e22a45`, 141 checksum entries, `RESULT: PASS`), refreshed to 1734/28 in commit `e212334` (144 checksum entries), refreshed to 1735/28 in commit `a7efc79` (`M1-toy-partial-1735`, 145 checksum entries); P03Concrete.antt (83, 4c6d887) proves P0 blocked (p0_no_codeP0/p0_not_intoy_nil), documents P1-P3 blockers (handled-call continuation; P2 recursion calls; P1 state-dependent loop3; P3 choose (fin 1) not MIR-producible), and supplies a new non-empty-argument InToyR inhabitant puInToy with puRequires/puResProof/pu_keep_R for all B/puHasRes; P0-P3 threshold realizations for concrete programs remain unachieved; 1734 batch: H1Link.antt (33, 76e1a9f) adds concrete carrier AllowHolds on modelR.Carrier, AllowPossible/allow_possible, AllowHolds_drop/rejoin/split_upd/spend_upd, AllowCredit_calls/AllowSound/AllowSound_zero/AllowSoundSt/AllowSoundSt_zero/AllowSoundSt_calls/model_live_sound, AllowPossible_drop/AllowPossible_drop_model, Saved/CtxPossible (CtxPossible_nil/call/return/allow, model_ctx_nil), drop_cells/allow_drop/fresh_supply_zero/split_supply/split_fresh, LivePossible/LivePossible_sound/MatchPossible, so the possibility-level stack-credit link from Allow modelT n to StackThread.used/B is proved; still open: cell-level iff/countermodel for the old restore (blocked: RattleSep.Proofs.Model exports only build_model; carrier cells/holds/table_at private; exact needed trusted lemma in research/h1-link-2026-12-25.md), the concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; earlier attempt (StepMatchPossible hit kernel ResourceLimit unfolding each_below at 18 and 20 GiB; call/return semantics are CtxPossible_call/CtxPossible_return), universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)"

calls:
  syscall_table_sha256: null
  syscalls_needed: null
  runtime_calls: null
  handshake_calls: ["sysinfo", "getrlimit", "rt_sigprocmask(arg0=3)", "rt_sigaction", "exit_group"]
  new_syscalls: []
  seccomp_notes: null
  status: "not applicable to the toy; handshake proposal fields below are not proved; source-level unbuilt edits exist in D:\\rq1-work\\runtime-handshake and the fixed copy D:\\rq1-work\\work-runtime (report research/runtime-fixes-2026-12-24.md: MainReserveAtLeast/counts_main_reserve, is_for/with_main_runtime_reserve checks, bootstrap 0 (reserve + 16), tied constants, startup X_rt lemma stub, mechanical arity propagation across 22 files; still unbuilt, needs re-proof/regeneration before merge)"

residual_channels:
  - kind: stack_overflow
    status: OPEN_PENDING_HAS_RES
    blocks_progress: pending_has_res
    note: "Keep_B forbids StackFault and halted (aborted stack_overflow) for the toy; round 2's InToy + ResMatch/step_match/run_match gives has_res_no_faults; round 3 merges Term.antt and Witness.antt; HasRes.antt (90) proves has_res : InToy p code -> ResProof T w code K_toy ToyArgs B -> Keep_B p w K_toy B (O2 ToyRes/toy_res_of_toycode, O5 theight/run_terminates_toy2 with no RootFuel, O6 ending_toy, O7 has_res_toy/has_res_HasRes) for K_toy only; ToyProgram.antt (35) proves intoy_uninhabited : (p) (code) -> InToy p code -> bottom, so legacy InToy has no inhabitant and legacy-InToy theorems are vacuous; InToyFix.antt (62) defines inhabited wrapper-aware InToyR (leafInToy/leafInToyTables, leafResProof, wrap_res, code_adm/ToyCodeA/CodeAdm); PortR.antt (171) ports step_match/stepB_match/run_match/root_lm/init_match/starts_match/no_calls_fault/no_stack_fault/no_stack_abort/keep_no_faults/has_res_no_faults/theightR/step_toy_enter/run_terminates_toy2/ending_toy/has_res/has_res_HasRes to InToyR with wrapper-aware ToyResR/ResMatchR/ResCtxR/LiveMatchR/MatchStateR and concrete leaf_keep_R/leaf_keep_tables_R (Keep_BR PortNilArgs for leafProgram/leafProgramT); Replay/KeepBE/Theorem1* still take legacy InToy. Theorem1Closed.antt (12) proves replay_keep_BE and the old-only bridge (has_res_old_keep_BE/replay_has_res_old); Replay.antt (85) adds OldBy/OldMIRStep/OldStepE/OldStepBE, replay_by_old/replay_step_old; KeepBE.antt (89) proves toy_step_inv/toy_run_inv/toy_run_old, old_to_nse/toy_nse_to_old, live_match_call_fits/match_call_fits (CallFits from ResProof credit), replay_run_res/replay_has_res/replay_has_res_fair (four Keep_BE clauses, no old-only premise/CallFitsRun/NoSpawnStep, conditional on NotStackExhaustStep), fair_to_fairMIR (IsFair -> FairMIR)/fairMIR_to_fairBE/fair_to_fairBE/may_block_toy, and keep_BE_false (Keep_BE over arbitrary RunBE is false: toy frame node is a stack_overflow exhaust site). Theorem1.antt (16)/Theorem1L3.antt (7) add T1Hyp_close/theorem1_restricted_closed and l2model_l3/theorem1_l3/theorem1_l3_toy; ConcreteT1.antt (87) gives a concrete 4-step leaf run (leafStarts/leafRun/leafFair/leafRuns), leafKeepConcrete, concrete leaf ResProofs and L3 fields, T1HypR_toy/leafHypR_from, leafHypToyL3_uninhabited and theorem1_leaf_toy; Vacuity.antt (92) proves T1Hyp/T1Hyp_toy/HypL3/HypToyL3 empty, Keep_BE for leafProgram empty for all K/B (keepBE_leaf_false), Keep_B at B=0 empty (keepB_leaf_zero_false), leaf henter empty, HasRes/HasResNoFaults inhabited only vacuously, and inhabits Starts_B/RunB/FairB/Runs_B/Ends/NoStackFault/NoStackAbort/RequiresToy/ToyArgs/ResProof/Res/ResRow/ResMatch/ResCtx/LiveMatch/MatchState/L3 records/Term fuel records. L2SimInhabit.antt (47) inhabits L2Sim only degenerately (constant callR, pure-stutter stutterRun, no Starts_B/Runs_B/FairB; concreteFlatCallFits). Open: HasRes for arbitrary K without a K-side ensures assumption (ResK proves it under KZeroOK and refutes the unrestricted form at the leaf; Theorem1 still takes it as a hypothesis), Replay/KeepBE/Theorem1* still on legacy InToy (uninhabited), codeP0-P3 have no concrete InToyR inhabitants, no concrete Runs_B/FairB/Starts_B leaf run in PortR, T1HypR_toy is_built/handshake_code/no_residual open, concrete Theorem1 witness, NotStackExhaustStep not derivable from InToy/ToyCode alone, executable/MIR correspondence (RunOf/Explanation -> MIRRun), Term's old RootFuel unused, table_exhausts classified as aborted table_overflow not proved impossible, no genuine halting flat/tree L2Sim simulation, valid_sound/valid_sound_strong do not connect to Keep_B, project_run produces a local ErasedRun (no fairness/goal transfer beyond FairMIR->FairBE), no concrete Resources/Table instance, NoResidualAbort/MeetsClaim_φ/L3Model unknown, no concrete inhabitants for Exec/Handshake_code/IsBuiltFrom_φ/SequentialSubset/RunOf/NoResidualAbort in Theorem1L3 itself (ConcreteT1/Vacuity give leaf instances); 1465 batch PortR2.antt (124) adds ToyStateInvR/toy_step_inv_R/toy_run_inv_R/toy_run_old_R/toy_no_spawn_R, ToyOldStep/tos_table with replay_step_R replaying table_overflow exhaust as old table_exhausts, toy_step_old_MIR_R/toy_run_old_MIR_R under not TableExhaustStep, replay_run_res_R/replay_has_res_R, has_res_old_keep_BE_R, replay_has_res_fair_R, fair_to_fairMIR_R/fairMIR_to_fairBE_R/fair_to_fairBE_R/fair_to_fairBE_may_block_R, Keep_BE_R/keep_BE_R_false, T1HypR/T1HypR_toy/T1CoreR/T1HypR_close, theorem1_restricted_R/theorem1_restricted_closed_R/theorem1_at_witness_R/theorem1_at_witness_core_R/theorem1_at_witness_toy_R/theorem1_with_mir_keep_R, theorem1_l3_R/theorem1_l3_toy_R, leaf_keep_toyw_R (64 <= B), leafWitnessR, leafT1CoreR_from, theorem1_leaf_toy_R_core (only NoResidualAbort K_toy leafProgram left), theorem1_leaf_toy_R (also universal is_built/handshake_code), leaf_concl_inv_R/leaf_concl_run_R (refl), witness_fails_keep_BR/witness_fails_keep_BR_leaf (Keep_BR empty for B < 64 at leaf; threshold 64 sharp); 1545 batch LeafClose.antt (80) closes NoResidualAbort K_toy leafProgram (lcLeafNoResidual via LcReach/lcStepReach/lcStepsReach/lcStartEq/lcNoAbortKind/lcNoAbortAt), refutes the universal is_built/handshake_code fields (lcNotUniversalBuilt/lcNotUniversalHandshake/lcEmptyPreambleNoHandshake, strongest variant lcIsBuiltToHandshake), supplies concrete leaf lcMirRun/lcFairMIR/lcFairRun/lcStartsB/lcMirNoStackExhaust and lcLeafReplay, and proves the fully closed theorem1_leaf_toy_R_closed/theorem1_leaf_toy_R_closed_keep (no remaining hypotheses beyond R, T, it); theorem1_leaf_toy_R/theorem1_with_mir_keep_R stay unclosed (universal fields false over arbitrary Exec); open: L3ModelL3R/HypToyL3R, arbitrary-K HasRes/Keep_BR, legacy Replay/KeepBE/Theorem1* still on legacy InToy, codeP0-codeP3 no concrete InToyR inhabitants, NotStackExhaustStep, executable/MIR correspondence, L2Sim degenerate, valid_sound -> Keep_B, no concrete Resources/Table instance, artifact package refreshed to 1545/24 in commit `a43e8fd` (`RESULT: PASS`, 129 checksum entries); 1562 batch: ResourcesInst.antt 17 (30e077f) constructs concrete modelR/modelT from trusted RattleSep.Proofs.Model.build_model (a_table ℕ zero) and instantiates allowModel/allowModel_zero/allow_spend_model/allow_split_model/allow_rejoin_model, res_ret_model, P0_model, leaf_keep_R_model and has_res_model (closes the no-semantic-Resources/Table-model-instance residual); 1701 batch: ResourcesInst.antt 17 -> 24 (1270a29) adds P1_model (all B >= 112), P2_model (per-x, x < 256, B >= 64 + (x+1)*32), P3_model (all B >= 104) and rowP0_model-rowP3_model over modelR/modelT (all four P-code tables now have concrete ResProof/ResRow instances; the semantic link Allow modelT n <-> StackThread.used/B/w stays open; the 1735 batch adds universal P2 at 8256 as `P2_universal_model` (`Toy.P2_universal` is now `pub`)); 1611 batch: L3Closure.antt 49 (aaabd75) refutes HypToyL3R/HypL3R and L3ModelL3R at the leaf (l3cNotHypToyL3R/l3cNotHypToyL3R_handshake/l3cNotHypL3R; l3cNotL3ModelL3R via l3cErunAbort), inhabits LeafHypPointed/T1CoreR/SequentialSubset leafProgram/MeetsClaim_phi at the leaf (l3cLeafHypPointed/l3cLeafCore/l3cSequential/l3cMeetsClaim; universal SequentialSubset refuted l3cNotUniversalSequential), supplies returned-run-restricted witnesses (l3cModelR_returned/l3cLegacyModel_returned/l3cLeafWitnessLegacy) and re-exports l3cLeafConcl (l3cTheorem1_leaf_from_L3m_only/l3cTheorem1_l3_toy_R_leaf/l3cLeafFromL3_empty); open: unrestricted legacy L3ModelL3 at the leaf not refuted, arbitrary-program L3ModelL3R, arbitrary-K HasRes/Keep_BR, legacy Replay/KeepBE/Theorem1* still on legacy InToy, old codeP0-codeP3 no concrete InToyR inhabitants (P03Concrete.antt 83, 4c6d887, proves P0 blocked by p0_no_codeP0/p0_not_intoy_nil, documents P1-P3 blockers, and supplies a new non-empty-argument InToyR inhabitant puInToy with puRequires/puResProof/pu_keep_R for all B/puHasRes; P0-P3 threshold realizations unachieved), NotStackExhaustStep, executable/MIR correspondence, L2Sim degenerate, valid_sound -> Keep_B, H1 semantic link open (at the 1701 stage), artifact package refreshed to 1701/27 (M1-toy-partial-1701, 141 checksum entries, RESULT: PASS, 5e22a45), refreshed to 1734/28 in commit `e212334` (144 checksum entries), refreshed to 1735/28 in commit `a7efc79` (M1-toy-partial-1735, 145 checksum entries), real system obligation; 1734 batch: H1Link.antt (33, 76e1a9f) adds concrete carrier AllowHolds on modelR.Carrier, AllowPossible/allow_possible, AllowHolds_drop/rejoin/split_upd/spend_upd, AllowCredit_calls/AllowSound/AllowSound_zero/AllowSoundSt/AllowSoundSt_zero/AllowSoundSt_calls/model_live_sound, AllowPossible_drop(_model), Saved/CtxPossible split/rejoin invariant (CtxPossible_nil/call/return/allow, model_ctx_nil), so the possibility-level stack-credit link from Allow modelT n to StackThread.used/B is proved; still open: cell-level iff/countermodel for old restore (blocked: RattleSep.Proofs.Model exports only build_model; carrier cells/holds/table_at private; exact needed trusted lemma in research/h1-link-2026-12-25.md), concrete-state AllowSound (specific carrier state g) threading (the all-constructor StepMatchPossible/StepBMatchPossible wrappers are proved in H1StepMatch.antt 9 and model-level AllowSoundSt threading in H1StepSound.antt 2; single-term attempt (StepMatchPossible hit kernel ResourceLimit at 18 and 20 GiB); call/return semantics CtxPossible_call/CtxPossible_return), universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)"
  - kind: heap_overflow
    status: OPEN
    blocks_progress: true
    note: "P3.2; toy code tables contain no heap operations; InToy.no_system_calls and ToyCode exclude toy-level heap operators but no real-program relation is mechanized"
  - kind: table_overflow
    status: OPEN
    blocks_progress: true
    note: "StackStep.table_exhausts retained; toy trees have no for_tables; generic/with_witness/dyn still emit reserve for_tables; TableWitness (18) gives a concrete table_exhausts step/run at leafProgramT (twStep2, twRun/twRuns/twEnds) while generic table-overflow obligations remain open"
  - kind: type_overflow
    status: OPEN
    blocks_progress: true
    note: "halts via ending can carry aborted type_overflow; toy trees exclude it; layout/type depth remains"
  - kind: user_abort
    status: OPEN_WHEN_MAY_PANIC
    blocks_progress: depends_on_claim
    note: "K_toy.may_panic = false; no abort in toy trees"
  - kind: external_fatal_signal
    status: MEETSCLAIM_ONLY
    blocks_progress: false
    note: "outside toy; no kills/signals in the toy model; real side is MeetsClaim-only"
  - kind: thread_spawn
    status: OUT_OF_SCOPE
    blocks_progress: "if reachable"
    note: "StackStep has no spawn constructor; no spawn in toy"

handshake:
  mechanism: claimed_room_check_after_claim_stack_before_main
  status: proposed_not_proved
  implementation_note: "source-level edits in D:\\rq1-work\\runtime-handshake (added RuntimeConfig.main_stack_budget/main_runtime_reserve, check_room after claim_stack, H_FAIL=125, CLI flag --main-stack-budget default 8 MiB); unbuilt and unproved; runtime proof scripts stale; L3.antt (50) defines the record-based handshake arithmetic (RoomA/RoomB, E_rt_A = 16 + X_rt, E_rt_B = reserve + E_rt_A) and proves room_A_to_B/room_B_to_A/room_equiv/handshake_form_b; review in research/l3-2026-12-24.md finds source arithmetic/placement sound under form-B reading; the fixed copy D:\\rq1-work\\work-runtime (research/runtime-fixes-2026-12-24.md) applies MainReserveAtLeast/counts_main_reserve, is_for/with_main_runtime_reserve checks, bootstrap 0 (reserve + 16), tied constants, startup X_rt lemma stub and mechanical arity propagation across 22 files, but is still unbuilt and needs re-proof/regeneration of stale runtime theory/answer proofs before merge"
  min_claimed_room_expr: "B_root + E_rt + E_sig"
  B_root: "RuntimeConfig.main_stack_budget"
  E_rt: "RuntimeConfig.main_runtime_reserve"
  E_sig: "signal-handler envelope; 0 when no handlers"
  reserve_bytes: 4112               # existing reserve; already covers the vDSO page; do not add 4088 again
  entry_bytes: 16
  bytes_above_path: 9216
  outcome_on_failure: H_fail_exit_excluded_from_claim
  handshake_refusal_excluded_from_claim: true
  handshake_code: "Handshake_code(E,B) — code relation; obligation"
  handshake_ok: "Handshake_ok launch host world B — run/world premise; abstract parameter in M1"
  new_syscalls: []

reproduce: null                     # no build/reproduction artifact at M1
```

---

## Checked in the toy (exact declarations)

All forty-one `.antt` files are in [`m1/rattle/logic/stack/src/`](m1/rattle/logic/stack/src/)
and all declarations typecheck in `RattleStack` with no axioms at **1915 declarations**
(`Allow` 6, `Check` 111, `ConcreteT1` 87, `H1Link` 39, `H1StepMatch` 9, `H1StepSound` 6,
`HasRes` 90, `InToyFix` 62, `KeepBE` 89,
`L2Sim` 54, `L2SimBridge` 8, `L2SimBudget` 2, `L2SimHalting` 17, `L2SimInhabit` 47, `L2SimValidR` 1,
`L2SimValidRLeaf` 1, `L3` 50, `L3Closure` 54, `LeafClose` 80, `LeafK` 26, `Lib` 0, `P03Concrete`
96, `PortR` 171, `PortR2` 124, `Replay` 85, `ResJudge` 4, `ResK` 43, `ResKLeaf` 1,
`ResKModel` 14, `ResKReplay` 5, `ResourcesInst` 25, `StackMachine` 72, `TableWitness` 18,
`Term` 75, `Theorem1` 16, `Theorem1Closed` 12, `Theorem1L3` 7, `Toy` 124, `ToyProgram` 35,
`Vacuity` 92, `Witness` 57; sum 1915; 41 modules; 229 dependency modules; verified at HEAD `e54370b`
(library `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 on `0773c1c` docs on `393189d` on `2f972ab` trim imports, 0 warnings) on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605`, 2026-12-30;
**0 warnings**, peak process/job 18431.2 MB at the 18.0 GB cap; safe
wrapper 18 GiB Job Object cap default, 16 GiB cap OOMs at this size, the command uses
`--memory-limit 8GiB`).
"Defined" means the type/value is present without a soundness theorem; "proved" means a total
AnTT proof exists. The 2026-12-23 isolated-check drafts (`Term` 349 = 279 + 70;
`Witness`+`Theorem1` 349 = 279 + 57 + 13; `Allow` 221 on the round-1 tree; L2 313 = 279 + 30
+ 4) are merged at round 3 (457); the 2026-12-24 modules `L3` (50), `L2Sim` (54), `Replay`
(79) and `HasRes` (89) bring the library to 729; the late batch (`Theorem1` 16,
`Theorem1Closed` 14, `Theorem1L3` 7) brings it to 753; the 989 batch adds `ToyProgram` (35),
`L2SimInhabit` (47), `InToyFix` (60), `KeepBE` (89), `Replay` +6 → 85, `HasRes` +1 → 90,
`Theorem1Closed` −2 → 12 (989); the 1341 batch adds `ConcreteT1` (87 → 1076), `InToyFix`
+2 (60 → 62) and `PortR` (171 → 1249), and `Vacuity` (92 → 1341); the 1465 batch adds
`PortR2` (124 → 1465; `InToyR` replay/`Keep_BR`/fairness/Theorem 1 wiring and the concrete
leaf theorem) plus visibility-only `pub` marks in `PortR`/`ConcreteT1`/`Theorem1L3`/`Witness`
and `pub mod PortR2` in `Lib`; the 1545 batch adds `LeafClose` (80 → 1545; `lcLeafNoResidual`,
refutation of the universal `is_built`/`handshake_code` fields, concrete leaf `lcMirRun`/
`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust`, `lcLeafReplay`, fully closed
`theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`) with `pub mod LeafClose` in
`Lib`; the 1562 batch adds `ResourcesInst` (17 → 1562; concrete `modelR`/`modelT` from
`build_model (a_table ℕ zero)`, `allowModel`/`allow_spend_model`/`allow_split_model`/
`allow_rejoin_model`, ground 96/32 moves, `res_ret_model`, `P0_model`, `leaf_keep_R_model`,
`has_res_model`; dependency modules 180 → 229) with `pub mod ResourcesInst` in `Lib`; the
1611 batch adds `L3Closure` (49 → 1611; leaf refutations of `HypToyL3R`/`HypL3R` and
`L3ModelL3R`, `LeafHypPointed`/`T1CoreR`, `SequentialSubset leafProgram` with universal
refuted, `MeetsClaim_φ leafProgram zero K_toy 64 leafExec`, returned-run-restricted
`L3ModelL3R`/legacy witnesses, `l3cLeafConcl`) with `pub mod L3Closure` in `Lib` and
visibility-only `pub` marks in `ConcreteT1`/`LeafClose`/`PortR2`; the 1694 batch adds
`P03Concrete` (83 → 1694; concrete P0 MIR `Program` `p0Program` with exact denotation
`pc_denotation`/`p0_enter_eq`, handled-continuation values `pc_Cfinal_bool`/`pc_Cfinal_ret0`,
formal blockers `p0_no_codeP0`/`p0_not_intoy_nil`, new non-empty-argument `InToyR` inhabitant
`puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold
realizations unachieved) with `pub mod P03Concrete` in `Lib` and visibility-only `pub wrap` in
`InToyFix`; the 1701 batch grows `ResourcesInst` 17 → 24 with `P1_model`/`P2_model` (per-`x`)/
`P3_model`/`rowP0_model`–`rowP3_model` over `modelR`/`modelT`); the 1734 batch adds `H1Link.antt` (33: concrete
carrier `AllowHolds n g` on `modelR.Carrier`, `AllowPossible`/`allow_possible`, carrier moves,
credit `AllowCredit_calls`/`AllowSound`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`,
`Saved`/`CtxPossible` split/rejoin invariant) with `pub mod H1Link` in `Lib` (27 re-exported
modules; `Lib` is module 28); the 1735 batch adds `ResourcesInst.antt` +1 (24 → 25:
`P2_universal_model`, with `Toy.P2_universal` now `pub`), so universal P2 at 8256 is added
as `P2_universal_model` (`Toy.P2_universal` is now `pub`). At `f529373` misc2 adds `Term` 75
(private `p2_fuel`/`p2_rec_fd`/`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`, completing
the P0–P3 `RootFuel` family at 8256 via `P2_universal`), `L3Closure` 52 (`l3cMeetsClaim_gen`
general `MeetsClaim_φ` constructor + `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`
projections), `H1Link` 34 (`AllowSoundSt_used`; `AllowSoundSt_of_credit` reverted at
18431.5–18431.9 MB allocation failure), no new module, `Lib.antt` unchanged: 40 modules / 1885
declarations. At `ca72f75` L2SimBudget adds the new module `L2SimBudget.antt` (2 declarations:
`callFitsState_brMirCallsStep` — canonical `brMirCallsStep` satisfies `CallFitsState w B (live st
world)` × `NotStackExhaustStep` under `st.used + w callee.id ≤ B` — and `runB_step_match` —
single-step `RunB` `MatchPossible` → `StepBMatchPossible` at `r.step t`, section args `⦃R⦄ (T)`),
`Lib.antt` adds `pub mod L2SimBudget` between `pub mod L2SimBridge` and `pub mod L2SimHalting`
(40 `pub mod` exports + `Lib` = 41 modules), and existing `L2SimBridge.brMirCallsStep` is marked
visibility-only `pub` (`abbrev` → `abbrev pub`, 5 declarations unchanged): 41 modules / 1887
declarations at `ca72f75`. HEAD `393189d` adds the 2026-12-29 batch (`L3Closure` +2 → 54,
`LeafK` +1 → 26, `H1Link` +1 → 35, `Term` visibility-only `pub` marks, `P03Concrete` +13 → 96,
`L2SimBridge` +1 → 6 `flatCallBudget_of_succ`, visibility-only `pub` marks in `StackMachine`/
`Replay`/`Check`): 41 modules / 1906 declarations, 0 warnings, peak 18431.5 MB at the
18.0 GB cap. HEAD `942249a` adds the 2026-12-30 `sw-lemmas` batch (`H1Link` 36 → 37
`AllowSoundSt_credit`; `L2SimBridge` 6 → 8 `callFitsState_calls`/`callFitsState_calls_of_le`):
41 modules / **1909 declarations** after `sw-lemmas`, 0 warnings, peak 18431.7 MB at the 18.0 GB cap; `sw-lemmas2` adds `H1Link` 37 → 38 `AllowSoundSt_used_credit` and `H1StepSound` 2 → 4 `stepMatch_AllowSoundSt_credit`/`stepBMatch_AllowSoundSt_credit` for 41 modules / **1912 declarations**; `sw-lemmas3` adds `H1Link` 38 → 39 `AllowSoundSt_calls_credit` and `H1StepSound` 4 → 6 `stepMatch_used_le`/`stepBMatch_used_le` for 41 modules / **1915 declarations**, peak 18431.2 MB at the 18.0 GB cap. HEAD `e54370b` then adds cert-checker red-team round 10d (**838/838**, +32 `tests/test_redteam_round10d.py`, 8 finding groups fixed, 3 stale expectations updated) and the eval refresh to 838 (artifact 282 checksums now including docs-806, sw-lemmas3 and redteam-round10d; 283 after docs-838); library
unchanged at 41 modules / 1915 declarations. See the merge tables below.

### `StackMachine.antt`

- Defined: `ActiveFrame`, `frame_sum`, `StackThread`, `used_eq`, `stack_new`, `StackState`
  (`live`, `halted`, `stack_fault`), `StackStep` (`chooses`, `reserves`, `calls`,
  `calls_fault`, `returns`, `halts`, `table_exhausts`), `erase`, `StepB` (`actual`,
  `stutter`), `IsMove`, `RunB`, `Live`, `FairB`, `Starts_B`, `Runs_B`, `NoStackFault`,
  `NoStackAbort`, `Ends`, `RequiresToy`, `Keep_B`, plus helpers `some_is`, `none_is`;
  projection layer `erased_some`, `erased_same`, `ErasedAt`, `stepB_erased` (actual clause
  via `project_step`, stutter clause uses `Step.pauses` transported across `erased_same`),
  `ErasedRun {state : ℕ → State; step : (t) → Step p (state t) (state (suc t))}`.
- Round 1 additions: `ToyArgs`, `invocation_arguments`, invocation-constrained
  `RequiresToy` (`callee.id ≡ 0`, `generic_args ≡ []`, `ToyArgs arguments`, `result ≡
  scalar (Ty.int u8)`), `requiresToy_args`; root-credit lemmas `node_shape`, `thread_shape`,
  `step_kind`, `step_head`, `head_frame`, `root_step_kind`, `root_step_calls`,
  `root_step_head`, `root_fault_guard`, `root_calls_guard`, `entry_le_is_root_guard`; and the
  `used_eq` credit invariant `used_eq_start`, `used_eq_push`, `used_eq_restore`,
  `used_eq_push_at`, `used_eq_restore_at`, `stack_used_eq`, `used_eq_step`.
- Proved: `some_inj`, `no_none_some`, `transport`, **`project_step`**, **`project_run`**,
  **`project_run_of_runs`** (from `RunB`/`Runs_B` + `NoStackFault` to `ErasedRun p`), and the
  round-1 root/credit lemmas. Honest limit: local state/step shape only — no fairness or goal
  transfer into `Keep_B` or `RattleMachine.Fairness.Run`/`Terminates` yet. The `StepBy`
  cases missing from `StackStep` (`performs`, `violates`, `calls_platform`,
  `misuses_platform`, `cleans_up`, `wakes_up`, stack sites) remain the step-repertoire/
  projection-direction gap.

### `Allow.antt` (6 declarations)

- Defined: `Allow T n = each_below n (λ i. variable T i whole zero)` (a pile of `n` whole
  cells); section over `{R : Resources}` and `(T : Table ℕ)`; private `drop_cells`; `Top T k
  w = each_below w (λ j. variable T (k + j) whole zero)`.
- Proved: `allow_spend : (T) {m w} → w ≤ m → Allow T m ⊢ upd (Allow T (m - w))` (weakening
  the pile, no `Ghost.change`; `drop_cells` consumes `w ≤ m` structurally);
  `allow_split : w ≤ m → Allow T m ⊢ upd (Allow T (m - w) ∗ Top T (m - w) w)` (via
  `each_cut`); `allow_rejoin : Allow T k ∗ Top T k w ⊢ Allow T (k + w)` (via `each_append`,
  importing `RattleSep.Places.Runs`; dependency modules 137 → 180; `ResourcesInst` later
  raises 180 → 229).
- No strengthening/restore law: the old `change`-based restore term is not derivable; the
  guard is structural. H1: `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`)
  constructs concrete closed `modelR : Resources` and `modelT : Table ⦃R = modelR⦄ ℕ` from
  trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates
  `allowModel`/`allowModel_zero`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`,
  ground 96/32 moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–
  `rowP3_model`, `leaf_keep_R_model` and `has_res_model`, closing the "no concrete semantic
  `Resources`/`Table` instance" residual; `H1Link.antt` (34 at `f529373`; 33 at commit `76e1a9f`; adds `AllowSoundSt_used`, with `AllowSoundSt_of_credit` reverted at 18431.5–18431.9 MB allocation failure) adds concrete
  carrier semantics `AllowHolds n g` on `modelR.Carrier`, `AllowPossible n := Possible (Allow
  modelT n)`, `allow_possible : (n : ℕ) → AllowPossible n`, the carrier moves
  `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`, credit
  `AllowCredit`/`AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/
  `AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`, missing-cell weakening
  `AllowPossible_drop`/`AllowPossible_drop_model`, and the `Saved`/`CtxPossible` split/rejoin
  invariant (`CtxPossible_nil`/`CtxPossible_call`/`CtxPossible_return`/`CtxPossible_allow`/
  `model_ctx_nil`), proving the possibility-level stack-credit link from `Allow modelT n` to
  `StackThread.used`/`B`; still open: cell-level iff/countermodel for the old restore (blocked:
  `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/`table_at`
  private; exact needed trusted lemma in [`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)),
  concrete-state `AllowSound` (specific carrier state `g`) threading (`StepMatchPossible` /
  `StepBMatchPossible` are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` is
  threaded through live-to-live steps by `H1StepSound.antt` 2; the split route is green; the
  single-term attempt hit kernel `ResourceLimit` unfolding `each_below` at 18 and 20 GiB;
  call/return semantics are `CtxPossible_call`/`CtxPossible_return`; concrete-state
  `AllowSound` is not threaded through `step_match_enter`); universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`). `research/drafts/Allow.antt` is the
  historical 221-declaration isolated-check pile; the merged module adds `Top`/`allow_split`/
  `allow_rejoin` (at 6 declarations).

### `ResJudge.antt`

- Defined: `CodeTable`; section `{R} (T : Table ℕ)`; indexed data `Res` with constructors
  `d_ret`, `d_reserve`, `d_choose`, `d_call`; `ResRow` (`need`, `body`); round-1
  `ResProof w code K (Admitted : List Value → Type 0) B` with `entry_le : w 0 ≤ B`,
  `row : (args) → Admitted args → ResRow w code 0 args`, and pointwise `entry_need`.
- Round 3: `d_call.spend` has the split form `Allow T n ⊢ upd (Allow T (n - w callee.id) ∗ Top
  T (n - w callee.id) (w callee.id))` (built with `allow_split`/`allow_spend`); `ResCtx`
  carries `split`/`rejoin`; `step_match_enter` consumes `spend` and `allow_rejoin`; `root_lm`
  uses `allow_split`.
- No theorem yet derives the full `Keep_B` or any soundness statement from `Res`/`ResProof`;
  the arbitrary single `args`/`row0` fields that made the universal P2 statement false are
  gone.

### `Toy.antt` (124 declarations)

- Defined: `u8c`, `ret0v`, `ret0`, `callee_of`, `call_tree`, `frame`, `toy_w`, `K_toy`,
  `loop_step`, `loop1`–`loop3`, `p3_at`, `p3_next`, `codeP0`–`codeP3`; section `{R} (T :
  Table ℕ)` with `ret0_res`, `frame_res`, `leaf_res`, `rowP0`, `loop1_res`–`loop3_res`,
  `rowP1`, `rec_need`, `rec_body`, `rec_row`, `rowP2`, `p3_call4`, `p3_call5`,
  `p3_branch_res`, `rowP3`; tree-root observation helpers `res_root`, `res_root_eq`,
  `node_tag`, `reserve_child`, `call_obs_id`; inversion helpers `Res_at_reserve`,
  `Res_at_call`, `Res_at_call_full`, `arity_tag`, `choose_zero_child`, `p3_c0`,
  `Res_at_choose_zero`; call-observation helpers `call_obs_callee`, `call_obs_args`.
- Round 2 defined: `ToyId`, `ToyCode`, `InToy` (`main_fn`, `functions`, `enter_agree`,
  `enter_all`, `code_toy`, `no_foreign`, `no_system_calls`, `no_statics`), `ResMatch`
  (`rm_ret`, `rm_reserve`, `rm_choose`, `rm_call`), `ResCtx` (`rc_nil`/`rc_cons`; round 3
  adds `split`/`rejoin`), `LiveMatch`, `MatchState` (live → `LiveMatch`; halted → `Unit`;
  `stack_fault` → `Lift ⊥`). No concrete `Program` satisfying `InToy` is constructed.
- Proved (round 1): `P0`, `P1`, `P3` universal over `ToyArgs` (thresholds 96 / 112 / 104);
  `P2` per `x` at `64+(x+1)*32` and `P2_universal : 8256 ≤ B`; `rec_need_eq : rec_need x ≡
  32 * x`. Threshold necessity: `P0_need` (`32 ≤ n`), `P0_threshold : ResProof ... ToyArgs B
  → 96 ≤ B`, `P1_need`/`P1_threshold` (48 / 112), `P3_need`/`P3_threshold` (40 / 104),
  `P2_need : ... → 32 * x ≤ n`, universal `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B`,
  and `P2_threshold_args` per `x`.
- Stored negatives: `no_P0_at_64` (N2a), `no_P2_at_96` (N2b and the round-0 counterexample),
  `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`. `HasRes` is a checked
  *type* with remaining obligations O1–O7; no `has_res` proof term exists.
- Proved (round 2): `resmatch_of_res`, `step_match_enter`, `root_lm`, `first_thread`,
  `state_tag`, `some_is`, `some_inj`, `start_thread_eq`, `init_match`, `starts_match`,
  `stepB_match_enter`, `run_match_enter`, `outcome_tag`, `ending_ret_cases`,
  `ending_reserve_none`, `ending_choose_none`, `ending_call_none`, `halts_ne_stack`,
  `state_tag2`, `halt_outcome`, `abort_of_outcome`, `abort_tag`, `stepB_abort_imp`,
  `no_stack_abort_enter`, `no_calls_fault_enter`, `no_stack_fault_enter`, `toy_enter`,
  `step_match` (all seven `StackStep` constructors), `stepB_match`, `run_match`,
  `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `HasResNoFaults`
  (abbreviation), `has_res_no_faults : InToy p code → ResProof ... → RequiresToy inv →
  RunB → Runs_B → NoStackFault r × NoStackAbort r`. Round 3 adds the four bridge interface
  lemmas: `keep_B_no_stack_fault`, `keep_B_no_stack_abort`, `keep_no_faults_with_valid`,
  `keep_faults_of_res_and_valid` (the `Valid` premise is carried and unused; faults already
  follow from `keep_no_faults`). `HasRes` is a checked type; `has_res` itself is proved for
  `K_toy` in `HasRes.antt` (below), not for arbitrary `K`. `step_match` does not consume
  `ToyCode`/`code_toy`; `MatchState` at `halted` is `Unit` (no outcome/trace); `d_call.spend`
  is consumed in `step_match_enter`/`ResCtx`.

### `Check.antt` (111 declarations)

- Defined: `Instr`, `Cert`, `In`, `not_in_nil`, `TouchSeq`, `GapsOK` (round 1: strict
  `prev < k`), `AvoidsOne`, `Avoids`,
  `ProbeWitness`, `ProbeOK`, `StepOK`, `FrameOK`, `Valid`; fixtures `codeN1`, `certN1`,
  `N1_at`, `codeInd`, `in5`, `not_5_4`, `certDrop`, `codeIndAt`, `codeJump`; positive
  probed-`sub` fixture `fixtDelta`, `fixtProbes`, `fixtCert`, `codePosFixt` (`[ touch 4096,
  sub 8192, add 8192, ret ]`), `FixtCheck`, `fixt_probe_witness`; helpers
  `some_is`, `none_is`, `some_inj`, `no_none_some`; toy L2 machine `ToyCaller`, `ToyState`
  (`toy_live`/`toy_fault`), `ToyLive`/`ToyFaulted`, `toy_fn`/`toy_pc`/`toy_depth`/`toy_used`,
  `caller_of`, `ToyStep` (14 constructors: `t_nop`, `t_push`, `t_pop`, `t_sub`, `t_add`,
  `t_touch`, `t_call_direct_ok/fault`, `t_call_indirect_ok/fault`, `t_jmp`, `t_jcc_fall/take`,
  `t_ret`; calls push `caller_of` and enter `g` at `pc 0`, `depth 0`, `used + φ g`; overspend
  goes to `toy_fault`; indirect steps carry `In g table` and `resolved = some g`), `ToyMove`
  (`toy_move`/`toy_stop`), `ToyRun {state, resolved, step, starts}`, `toy_start`,
  `resolves_at`, `NoCallFault`, `CallerGood`/`CallersGood`/`StateGood`.
- Proved: **`N1_rejected`**, **`target_closure`**, **`not_in_5_4`**, **`drop_rejected`**,
  **`jump_probe_rejected_d`**/**`jump_probe_rejected`** (ProbeWitness level), Valid-level
  branch-jump rejection **`jump_valid_rejected`** (`Valid codeJump [] cert → cert.δ 6 2 ≡ some
  d → ⊥`) and **`jump_valid_rejected_all`** (`Valid codeJump [] cert → ⊥`), the positive
  probed-`sub` `Valid` fixture **`fixtValid : Valid codePosFixt [] fixtCert`** (built from
  `fixt_probe_witness`, `fixtCheck`, `fixtCheck1`–`fixtCheck4`), the descending-probe negative
  **`no_gaps_desc : ¬ GapsOK 8191 zero [4096, 4095]`**, and the soundness chain
  `good_init`, `step_good`, `good_step`, `good_at`, `step_at`, `offset_le`, `live_not_fault`,
  `state_delta`, `state_used`, `move_depth`, `valid_depth`, `valid_used`, `step_targets`,
  `move_targets`, `valid_targets`, **`valid_sound`**. `valid_sound` proves for every `ToyRun`
  from `toy_start`: at every live state `δ fn pc ≡ some depth ∧ depth ≤ φ fn`; at every live
  state `used ≤ B`; and every indirect resolution `g ∈ table` at time `t` lies in
  `cert.targets fn pc`. It takes no separate `NoCallFault` premise: the used bound is needed
  only at `ToyLive` states and `toy_stop` is terminal at faulted states, so faulted runs
  satisfy it vacuously. `valid_sound` does not yet connect to `Keep_B`.
- Round-3 merged L2 additions (Check +30, from 81 to 111):
  - **Page coverage (frame-relative).** `OffsetCovered`, `gaps_cover_from`, `pages_covered`,
    `probe_pages_covered`: every offset in `[4096, imm)` lies in a 4096-byte frame-relative
    block `[k, k + 4096)` of some touch `k` in `ks` for any `GapsOK imm zero ks`.
    `Gaps_boundary_at_8193` (a `GapsOK` witness) shows the current rule is not an
    absolute-page rule; absolute-page `PageGapsOK`/`pages_covered_abs` are now proved in
    `L2Sim.antt` (below).
  - **`valid_sound` consumption (state-level).** `move_live_step`, `step_of_live`,
    `valid_frame_at`, `valid_touch_frame`, `valid_probe_at`, `valid_probe_pages_at`, and
    `valid_sound_strong` bundle the original `valid_sound` conjuncts with frame and
    probe/coverage clauses for every live time. State-level in `Check.antt`; the path-history
    predecessor theorem for the touch sequence is proved in `L2Sim.antt`.
  - **Fault counterexample.** `codeFault`, `certFault`, `validFault`, `faultRun`,
    `valid_sound_faulted_run : Valid codeFault [] certFault × (r : ToyRun codeFault []
    certFault 32) × ¬ NoCallFault r`: a faulting run satisfies `valid_sound`, so `Valid`
    alone does not imply `NoCallFault`/`NoStackFault`.
  - **Open:** `PhiAgree`, `L2Sim`, `ValidNoCallFault`, `valid_sound_to_no_stack_fault`,
    `ProbeSequenceRun` were stated in the round-3 L2 report and are now mechanized in
    `L2Sim.antt` (below); `valid_sound` still does not connect to `Keep_B`; the
    `Valid.probe`/`ProbeOK` policy split is recommended only.

### `Term.antt` (75 declarations at `f529373`; 70 at round 3 merged; misc2 +5: private `p2_fuel`, `p2_rec_fd`, `rootfuel_P2`, `run_terminates_P2`, `ends_exists_P2`; P2 root fuel at 8256 via `P2_universal`, completing the P0–P3 `RootFuel` family)

- Fuel-indexed mirror of `Res`: `FDeriv` (`fd_ret`, `fd_reserve`, `fd_choose`, `fd_call`),
  `FCtx` (`fc_nil`/`fc_cons`), `LiveFuel` (`lf_ret`/`lf_reserve`/`lf_choose`/`lf_call`),
  `FuelState`/`fuel_state`, `lf_of_fderiv`, `step_fuel_enter`, `stepB_fuel`, `run_fuel`,
  `run_fuel_from`, `live_fuel_pos`; fairness/termination: `IsStutter`, `move_not_stutter`,
  `fair_move_later`, `fair_no_infinite_stutter`, `terminates_from_fuel`, `run_terminates`,
  `stackstate_halts`, `ends_exists`; root fuel: `RootFuel`, `starts_fuel_case`/`starts_fuel`,
  `run_terminates_toy`, `ends_exists_toy`, `rootfuel_P0/P1/P3`, `p3_call4_fd`/`p3_call5_fd`/
  `p3_branch_fd`, `run_terminates_P0/P1/P3`; first-actual-move wrapper: `scan_offset`,
  `scan_first`, `first_move_to_dead`, `first_actual`, `starts_data`, `stepB_actual_step`,
  `root_first_step`, `first_actual_root`; ending witnesses: `abort_tag`/
  `outcome_abort_tag`/`ne_table_stack`/`may_end_as_ret0`/`may_end_as_table`,
  `halts_live_returned`, `ending_clause_ret0`/`ending_clause_table`.
- Limits recorded in `Term.antt`: `RootFuel` is a separate certificate not tied to
  `ResProof` (and is unused by `HasRes.antt`); `ToyRes` was not mechanized in `Term.antt`
  (it is in `HasRes.antt`); `RootFuel` is complete for P0–P3 (`rootfuel_P2` at 8256 via
  `P2_universal` at `f529373`) but still a separate certificate not tied to `ResProof`, unused
  by `HasRes`, and vacuous over legacy `InToy`; full ending classification and `Keep_B`/
  `HasRes` assembly are supplied for `K_toy` by `HasRes.antt` (below).

### `Witness.antt` (57 declarations, round 3 merged)

- The `first-actions §2` witness (`main` is `reserve for_frame; ret 0`, `F = 64`):
  `witness_step`, `witness_run`, `witness_run_runs`, `witness_reaches_fault`,
  `witness_fails_keep_B`, `witness_no_resproof`, `codeW_resproof_iff` (for `codeW`,
  `ResProof` iff `64 ≤ B`), and the explicit abort analogue (`witness_abort_run`,
  `witness_abort_runs`, `witness_abort_reaches`, `witness_abort_fails_no_stack_abort`,
  `witness_abort_fails_keep_B`, `no_resproof_abort`, `res_root_not_abort`,
  `res_root_not_abort_imp`). Conditional on `Starts_B` / `enter p mainInv ≡ code ...`
  (`henter`) because legacy `InToy` has no inhabitant (`ToyProgram.intoy_uninhabited`).

### `Theorem1.antt` (16 declarations, round 3 merged + late batch)

- Restricted Theorem 1 statement: `ExecRun`, `Explains`, `L3Witness`, `L2Model`, `L3Model`,
  `T1Hyp`, `T1Hyp_toy`, `T1Hyp_close`, `T1Guarantee`, `T1Conclusion`, `Theorem1Statement`,
  `theorem1_restricted : (L2 : L2Model) (L3 : L3Model) → Theorem1Statement`,
  `theorem1_restricted_closed : (L2 : L2Model) (L3 : L3Model) → (H : T1Hyp_toy) → K ≡ K_toy →
  ... → T1Conclusion exec erun`; `theorem1_no_faults`, `T1Hyp_no_faults` (via
  `has_res_no_faults`), `T1Hyp_no_res_below` (via `entry_le`). `T1Hyp_close` derives
  `has_res : HasRes T p w code K B` from `HasRes.has_res_HasRes` for `K_toy` by transporting
  along `K ≡ K_toy`; `theorem1_restricted` is unchanged (type/body intact, visibility-only
  `pub` additions).
- `IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`,
  `SequentialSubset`, `Requires`, `EnvLedger`, `FairNonKilled`, `RunOf` are named
  parameters; `T1Hyp.has_res : HasRes ...` remains a hypothesis for arbitrary `K` (`has_res`
  is proved for `K_toy` only); `T1Hyp` also assumes `in_toy`, `resproof`, `is_built`,
  `table_agree`, `handshake_code`, `sequential`, `total`, `no_residual`, `side_w`. The
  theorem composes `Keep_B` from `H.has_res` and derives the matching decorated run's
  guarantee and `Keep_B` ending witness; it does not eliminate `HasRes` or `L2Model`/`L3Model`;
  `Effects`/`Allowed(K)` are absent from `Keep_B`; no completed-run elimination beyond the
  `Keep_B` witness.

### `L3.antt` (50 declarations, 2026-12-24, commit `7dc9e27`)

- Concrete record-based executable-side definitions: `Input` (`values`, `handshake_rsp` `S0`,
  `claimed_bottom` `C`, `reserve`, `x_rt` `X_rt`, `signal_envelope` `E_sig`, `fair`/`killed`);
  handshake arithmetic `r15 x = C + reserve`, `main_entry_rsp x = S0 − 8`, `entry_bytes = 16`,
  `E_rt_A x = 16 + X_rt`, `E_rt_B x = reserve + E_rt_A x`, `RoomA`/`RoomB`; `PreambleInstr`
  (`p_claim_stack`, `p_check_room`, `p_exit_group`, `p_record_settings`, `p_run_main`); `Exec`;
  `Handshake_code`; `Handshake_ok`; `TableAgree`; `IsBuiltFrom_φ`; `Requires`; `Side`;
  spawn-free scanners (`SpawnFreeRvalue`/`Vector`/`Body`/`Stmt`/`Arms`) + `SequentialSubset`;
  `RunOf`; `EnvLedger`; `FairNonKilled`; `AbortEnds`/`Admits`/`NoResidualAbort`;
  `ResidualStatus`/`ResidualLedger`/`ChannelClosed`/`ResidualLedgerOK`/`ManifestNoResidual`;
  `MeetsClaim_φ`.
- Proved: `room_A_to_B`, `room_B_to_A`, `room_equiv`, `main_entry_plus_8`,
  `main_entry_slack`, `handshake_form_b`, `side_requires`, `side_budget`,
  `no_residual_{heap,table,type,user}`, `manifest_no_residual_ok`.
- Limits: `Theorem1.antt` untouched; records lack concrete `Program`/ELF/run inhabitants;
  `Handshake_code` has no inhabitant; `Handshake_ok` is an input premise; `FairNonKilled`
  reads flags from `Input`; `RunOf.main_run` is a `MayEnd` field; `SequentialSubset` is a
  syntactic scanner. Manifest generator prototype at [`prototype/manifest/`](prototype/manifest/)
  (`gen_manifest.py`, README, sample log/manifest; Python stdlib; not the P3.5 output).
  Runtime-handshake review (read-only): source arithmetic/placement sound under form-B
  reading; fixes needed before merge (`CountsMainReserve`/lower bound in `Object.IsRuntime`/
  `is_for`, bootstrap `0 0` vs `usual_config`, tie constants, document/prove startup `X_rt`
  vs `reserve`, refresh stale runtime theory/proofs); runtime copy not built/re-proved. The
  fixed copy `D:\rq1-work\work-runtime` (report
  [`research/runtime-fixes-2026-12-24.md`](research/runtime-fixes-2026-12-24.md)) applies
  those fixes at source level (`MainReserveAtLeast`/`counts_main_reserve`, `is_for`/
  `with_main_runtime_reserve` checks, bootstrap `0 (reserve + 16)`, tied constants, startup
  `X_rt` lemma stub, mechanical arity propagation across 22 files); still unbuilt, needs
  re-proof/regeneration before merge.

### `L2Sim.antt` (54 declarations, 2026-12-24, commit `98f051d`)

- Absolute-page coverage: `PageOf x = x / 4096`; `PageStepsOK`/`PageGapsOK`; `pages_covered_abs`
  proved (with `page_mono_lt`/`page_mono_le`/`last`/`last_from`/`page_hit_from`).
- Bridge definitions: `PhiAgree w cert = (g) → cert.φ g ≡ w g`; `L2Sim` record (`R`, `start`,
  `at`, `live`, `fault`, `fault_back`, `abort`, `depth`; `Type 1`); `ValidNoCallFault`; local
  restatements of private `Check` names (`ToyLive`, `ToyFaulted`, `toy_depth`, `toy_fn`,
  `NoCallFault`, `AvoidsL`, `TouchSeqL`, Option lemmas).
- Proved: `l2sim_no_call_fault_to_no_stack_fault : L2Sim ... → NoCallFault rT → NoStackFault
  rB`; `valid_sound_to_no_stack_fault` (B4 pair `(NoCallFault rT → NoStackFault rB) ×
  (NoStackFault rB × NoStackAbort rB)`, second via `keep_no_faults`), conditional on `L2Sim`;
  `Valid`, `PhiAgree` and `Runs_B` are carried premises and `Valid`/`PhiAgree` are unused in
  the current proof; `probe_prev_touch`, `probe_history_from_seq`, `ProbeSequenceRun`,
  `probe_sequence_run` (proved unconditionally for every `ToyRun`).
- Limits: `L2Sim` was inhabited only degenerately by `L2SimInhabit.l2simCall` (constant `callR`,
  pure-stutter `stutterRun`, no `Starts_B`/`Runs_B`/`FairB`; no genuine halting flat/tree
  simulation); `L2SimHalting.antt` (17, `394d91a`) later adds the non-degenerate halting
  `l2simHalting` over `ConcreteT1.leafRun`/`L2SimInhabit.callRun`, `l2simHaltingNoStackFault`,
  root-call `valid_phi_leaf_call_fits` and `haltingClosure` (generic all-step bridge and
  compiled flat/tree simulation still open); `Valid + ToyRun → NoCallFault` remains false (`valid_sound_faulted_run`);
  `L2Sim.abort`/`fault_back`/`depth`/`start` are not consumed by the transfer; `valid_sound`
  still does not connect to `Keep_B`; `Valid.probe`/`ProbeOK` policy split open.

### `Replay.antt` (79 → 85 declarations, 2026-12-24, commits `0409a1e`/`503de89`)

- Extended decorated repertoire: `StackStepE` embeds the seven old `StackStep` constructors as
  `old` and adds `performs`, `violates`, `calls_platform` (one `cond` target covering exit and
  await-reply), `misuses_platform`, `cleans_up`, `wakes_up`, `exhausts_any`; `StepBE`/`RunBE`/
  `FairBE`/`Runs_BE`/`EndsE`/`Keep_BE`; `project_stepE` for all extended constructors.
- Predicates: `NotStackExhaustStep` (`⊥` exactly at `StepBy.exhausts {kind = stack_overflow}`),
  `NoSpawnStep` (excludes `spawns`/`spawn_fails`), `CallFits`/`CallFitsState` (`st.used +
  w callee.id ≤ B` at call moves), `IsPauseStep`, `FramesMirror` (`used ≡ frame_sum frames` ×
  `FrameWeights` × `length frames ≡ length (thread_callers thread)`), `MIRRun`, `FairMIR`,
  `ReplayResult`.
- Proved: `replay_step` (erasure, move/non-pause correspondence, frame mirror), `replay_run`
  (returns `RunBE` + `Runs_BE` + pointwise erasure + non-pause moves + `FairMIR → FairBE`),
  `for_frame_exhaust_rejected`, `call_over_budget_rejected`, `p0_replay_of_run`,
  `small_replay_example`. Toy `StackStep` untouched.
- 989 batch additions: `OldBy` (Unit for old moves/halts, bottom for `performs`/`violates`/
  `calls_platform`/`misuses_platform`/`exhausts`/`cleans_up`/`spawns`/`spawn_fails`),
  `OldMIRStep` (Unit for pauses/old schedules, bottom for `wakes_up`), `OldStepE`, `OldStepBE`,
  `replay_by_old`, `replay_step_old`; visibility-only `pub` on `replay_step`/`state_live`/
  `starts_frames_mirror`.
- Limits: no concrete P0 `Program`/`InToy` run; `NotStackExhaustStep` is not derivable from
  `InToy`/`ToyCode` alone (toy frame nodes are stack-exhaust sites); `Keep_BE` over arbitrary
  `RunBE` is false (`KeepBE.keep_BE_false`), per-run `KeepBE.replay_has_res` needs
  `NotStackExhaustStep`.

### `HasRes.antt` (89 → 90 declarations, 2026-12-24, commits `97877a3`/`503de89`)

- O2: `ToyRes` recursive predicate on `Res` derivations (`ToyRes (d_ret n v) = (v ≡ ret0v)`;
  reserves `for_frame`; choices `fin 0`/`fin 1`; calls toy callees with `generic_args ≡ []`
  and `result ≡ u8c`, closed under `callee_ok` and `then_ok ret0v`); `toy_res_of_toycode :
  InToy p code → ToyCode t → Res T w code g n t → ToyRes r`; supporting `toycode_root`/
  `toycode_root_eq`/`toycode_root_{ret,reserve,choose,call}`.
- O5: `theight` finite height on `Res` derivations; `ToyCtx`/`LiveToy`/`ToyState` carry
  `ToyRes` and the height; `step_toy_enter` strict decrease on every actual `StackStep`;
  `stepB_toy`/`run_toy`; `terminates_from_toy`/`run_terminates_toy2` prove termination for
  every `Runs_B` from `InToy` + `ResProof` with **no extra `RootFuel` hypothesis**;
  `root_lt`/`starts_toy`/`stackstate_halts`/`ends_exists_toy2`.
- O6: `ending_toy` proves for every ending `(o, tr)`: `¬ (o ≡ aborted stack_overflow) ×
  ∥ MayEndAs K_toy o tr ∥₁`; `halts` at a matched live state is only `ret v` with empty
  callers and `ToyRes` gives `v ≡ ret0v`; `table_exhausts` is handled as `aborted
  table_overflow`; `faulted`/`stopped`/`user_abort` cannot occur at a matched live state;
  supporting `ending_step`/`ending_stepB`/`ending_toy_at`, `ending_ret_toy`, `halts_toy`,
  `may_end_as_ret0`/`may_end_as_table`.
- O7: `has_res_toy` assembles the four conjuncts of `Keep_B p w K_toy B`; `has_res : InToy p
  code → ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B`; `has_res_HasRes : HasRes T
  p w code K_toy B`.
- 989 batch addition: `toycode_root_call_eq`; visibility-only `pub` on `choose_eq`/`toycode_root*`.
- Limits: `HasRes` for arbitrary `K` is proved for every `K` with `KZeroOK K` in `ResK.antt`
  (and refuted without a K-side `ensures` assumption at the leaf by `hasresR_leaf_K_bad_false`;
  `Theorem1.antt` still takes `HasRes` as a hypothesis); legacy `InToy` is uninhabited (`ToyProgram.intoy_uninhabited`),
  so `has_res` and its O2–O7 assembly are vacuous as stated; `Term.antt`'s old `RootFuel` is
  unused; `table_exhausts` is classified as `aborted table_overflow`, not proved impossible;
  `has_res_toy`'s total clause ignores `it`; no concrete legacy `InToy` inhabitant (the
  repaired `InToyR` port lives in `PortR.antt`).

### `Theorem1Closed.antt` (12 declarations, 2026-12-24 late batch `ba8b7c2`; 14 → 12 at `503de89`)

- Types: `NoStackFaultBE`, `NoStackAbortBE`, `EndsAsK_E`, `EndsTotalE`.
- Proved: `replay_keep_BE : MIRRun → Starts_B → NotStackExhaustStep → NoSpawnStep →
  CallFitsRun → FairMIR → RequiresToy → Keep_BE → (rB : RunBE) × Runs_BE rB ×
  NoStackFaultBE rB × NoStackAbortBE rB × EndsAsK_E K rB × EndsTotalE K rB`; old-only bridge
  `old_to_stepB`, `old_is_move`, `old_runB`, `old_runs_B`, `old_keep_BE`; inside the
  `Resources`/`Table` section, `has_res_old_keep_BE` (uses `has_res_HasRes` then `Keep_B` then
  `old_keep_BE`) and `replay_has_res_old` (composes `replay_run` with `has_res_old_keep_BE`).
  `OldStepE`/`OldStepBE` moved to `Replay.antt` (14 → 12).
- Limits: the `old` premise (every replayed step is `OldStepBE`) is not derivable from
  `replay_run`; `Keep_BE`/`HasRes` over the extended `StepBE` repertoire without run
  hypotheses is open (and unrestricted `Keep_BE` is false: `KeepBE.keep_BE_false`);
  `Keep_BE` for `K_toy` is not proved directly (per-run `KeepBE.replay_has_res` needs
  `NotStackExhaustStep`); legacy `InToy` is uninhabited and `Theorem1Closed` still takes it
  (the toy match/HasRes layer is ported to `InToyR` in `PortR.antt`).

### `Theorem1L3.antt` (7 declarations, 2026-12-24 late batch, commit `ba8b7c2`)

- Instantiates the `Theorem1` section predicates at `L3.Input`/`Exec`/`IsBuiltFrom_φ`/
  `TableAgree`/`Handshake_code`/`Handshake_ok`/`Side`/`NoResidualAbort`/`SequentialSubset`/
  `Requires`/`EnvLedger`/`FairNonKilled`/`RunOf` (level 0).
- Proved: `l2model_l3` (L2 model lemma from `SequentialSubset`/`TableAgree`, using
  `hseq.main_defined` and `TableAgree` to transport `w zero ≤ B` to `φ zero ≤ B`),
  `theorem1_l3` (calls `theorem1_restricted` with `L2 := l2model_l3 hseq`), `theorem1_l3_toy`
  (calls `theorem1_restricted_closed` with `K := K_toy`); aliases `HypL3`, `HypToyL3`,
  `L3ModelL3`, `ConclL3`.
- Limits: conditional on `L3ModelL3`/`HypToyL3` and the run premises (`Requires`, `RunOf`,
  `FairNonKilled`, `Handshake_ok`, `EnvLedger`); no concrete inhabitants for `Exec`,
  `Handshake_code`, `IsBuiltFrom_φ`, `SequentialSubset`, `RunOf`, `NoResidualAbort`, `InToy`
  or `ResProof`; `L3ModelL3` needs `L3Witness`/`Explains` for every fair executable run.

### `ToyProgram.antt` (35 declarations, 2026-12-24, commit `9e0d50b`; report [`research/l2sim-inhabit-2026-12-24.md`](research/l2sim-inhabit-2026-12-24.md))

- Concrete toy pieces: `leafDecls : Declarations`, `leafFunction : Function`,
  `leafCode : CodeTable`, `leafProgram : Program`, `leafProgram_functions_zero`.
- **Proved obstruction:** `intoy_uninhabited : (p : Program) (code : CodeTable) → InToy p code
  → ⊥`. `InToy.enter_all` quantifies over arbitrary `Callee.generic_args` and `Concrete`
  results while `CodeTable` ignores them; `prologue` wraps the denotation in
  `frame (tablesTree inner)` when `builds_tables f` and `frame (node fault)` when
  instantiation/context fails, neither of which `ToyCode` admits. Supports `nodeTag`, `toyRoot`,
  `toyKind`, `toyRootTag`, `toyIndexTag`, `frameChild`, `frameChildTree`, `frame_child_eq`,
  `tablesTree`, `toyNotTablesAt`, `toyNotFaultAt`, `toyNotTablesFrameAt`,
  `toyNotFaultFrameAt`, `toyNoTablesFrame`, `toyNoFaultFrame`, `toyNoFault`, `toyNoTables`,
  `fault_bind`, `boolCases`, `only_if_false`, `builds_zero_param`, `context_of_none_param0`,
  `denotationBody`, `denotation_false_fault`, `denotation_true_tables`.
- Consequence: legacy `InToy` has no inhabitant, so every legacy-`InToy` theorem (`has_res`,
  `step_match`/`run_match`, `Witness`, `Theorem1`'s `in_toy`) is vacuous; the implications
  themselves are not refuted.

### `InToyFix.antt` (60 → 62 declarations, 2026-12-24, commit `503de89`; 62 at `a116825`; reports [`research/intoy-fix-2026-12-24.md`](research/intoy-fix-2026-12-24.md), [`research/port-intoyr-2026-12-24.md`](research/port-intoyr-2026-12-24.md))

- Repaired relation `InToyR p code Admitted`: `main_fn`, `functions`, `params_zero`,
  `enter_agree` (toy callees only via `callee_of`, empty `generic_args`, result `u8c`,
  `Admitted args`, compared against `wrap (builds_tables f) (code g args)`), `code_toy :
  ToyCodeW (code g args)`, `no_foreign`, `no_system_calls`, `no_statics`; `tablesLayer`,
  `wrap`; `ToyCodeW` (`tw_ret`, `tw_frame`, `tw_tables`, `tw_choose0`, `tw_choose1`,
  `tw_call`), `toycode_to_W`, `wrap_code_toy`, `enter_agreement`, `enter_code_toy`.
- Inhabitants: `NilArgs args = (args ≡ [])`; `leafBody`; `leafInToy : InToyR leafProgram
  leafBody NilArgs` (`builds_tables = false`, denotation `frame ret0`) and `leafInToyTables :
  InToyR leafProgramT leafBody NilArgs` (`builds_tables = true`, denotation `frame
  (tablesLayer ret0)`); `leaf_wrap_false_code`, `leaf_wrap_true_code`; leaf computation
  lemmas `leaf_builds_false`/`leaf_builds_true`, `leaf_denotation_nil`/`leaf_denotation_tables`,
  `leaf_enter_nil`/`leaf_enter_tables`, `leaf_enter_agree(_t)`.
- Wrapper `Res` bridge: `zero_w`, `wrap_res` (`wrap_res t true` uses `d_reserve for_frame`
  with `d_reserve for_tables`), `leaf_row`, `leafResProof : (B) → ResProof T zero_w leafBody
  K_toy NilArgs B` (all `B`), `leaf_wrapped_res`, `leaf_wrapped_res_tables`.
- `a116825` addition: `ToyCodeA` (`ta_ret`, `ta_frame`, `ta_tables`, `ta_choose0`,
  `ta_choose1`, `ta_call`), `CodeAdm`, `InToyR.code_adm`; `leafInToy`/`leafInToyTables` set
  `code_adm = λ g args toyid. ta_ret`; `leafProgramT` made `pub` (60 → 62 declarations).
- Open: legacy `Toy.InToy` and legacy theorems remain untouched and vacuous;
  `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`; old `codeP0`–`codeP3` have no
  concrete `InToyR` inhabitants (`P03Concrete` proves P0 blocked and documents P1–P3 blockers;
  new non-empty-argument `puInToy` supplied; P0–P3 threshold realizations unachieved); no
  concrete `Runs_B`/`FairB`/`Starts_B` leaf run in `PortR`; concrete
  `Theorem1` witness open.

### `L2SimInhabit.antt` (47 declarations, 2026-12-24, commit `9e0d50b`; report [`research/l2sim-inhabit-2026-12-24.md`](research/l2sim-inhabit-2026-12-24.md))

- Flat side: `flatCert`, `callCode`, `callRun : ToyRun callCode [] flatCert 64` (one real call
  fn 0 → fn 1, `used` 0 → 32, then `jmp 0` loop), `validCall : Valid callCode [] flatCert`
  (local `FlatCheck`/`flatCheck`), `phiAgreeCall : PhiAgree toy_w flatCert`,
  `validNoCallFaultCall : ValidNoCallFault callCode [] flatCert 64 callRun`.
- MIR side: `inv0`, `worldEmpty`, `st0`, `stutterRun : RunB leafProgram toy_w 64 inv0` (all
  steps `stutter`), `callR t s st = (s ≡ live st0 worldEmpty) × (st ≡ callToyAt t)`;
  `l2simCall : L2Sim leafProgram toy_w 64 inv0 callCode [] flatCert stutterRun callRun`
  proves all eight fields (`start`, `at`, `live`, `fault`, `fault_back`, `abort`, `depth`).
- Transfers: `l2simCallNoStackFault : NoStackFault stutterRun`; `l2simCallBundle` bundles
  `L2Sim × Valid × PhiAgree × ValidNoCallFault`; `phiCallBudget : PhiAgree w cert →
  used + cert.φ g ≤ B → used + w g ≤ B`; `mirCallsStep`; `flatCallFitsMir` (step-level
  `CallFitsState × NotStackExhaustStep`; `Valid` carried but unused); `awakeEmpty`;
  `concreteFlatCallFits`.
- Limits/open: `callR` is a constant relation across `t`; `stutterRun` has no
  `Starts_B`/`Runs_B`/`FairB` (fairness fails for pure stutter); no terminal halt/root return
  in this flat fragment; no genuine halting flat/tree simulation; full `replay_run`
  hypotheses are not discharged from `Valid`/`PhiAgree`; `L2Sim` as stated is weak.

### `KeepBE.antt` (89 declarations, 2026-12-24, commit `503de89`; report [`research/keepbe-2026-12-24.md`](research/keepbe-2026-12-24.md))

- `Replay.antt` additions (79 → 85): `OldBy`, `OldMIRStep`, `OldStepE`, `OldStepBE`,
  `replay_by_old`, `replay_step_old`; visibility-only `pub` on `replay_step`/`state_live`/
  `starts_frames_mirror`.
- Toy invariant: `ToyCallers`, `ToyThread`, `ToyStateInv`; `toy_step_inv`, `toy_inv_start`,
  `toy_run_inv`, `toy_run_old`, `toy_no_spawn`.
- `old_to_nse` + `toy_nse_to_old`: for toy states `NotStackExhaustStep ↔ OldMIRStep`.
- `live_match_call_fits`/`match_call_fits`: `CallFits` discharged from `ResProof` credit
  (no `CallFitsRun` premise); `replay_node_credit`/`replay_transition_credit`.
- `replay_run_res`/`replay_has_res`: four `Keep_BE` clauses (`NoStackFaultBE`,
  `NoStackAbortBE`, `EndsAsK_E`, `EndsTotalE`) with no old-only premise/`CallFitsRun`/
  `NoSpawnStep`, conditional on `NotStackExhaustStep`.
- Fairness: `runOf`, `toy_in_calls_false`, `toy_is_runnable`, `mover_some_schedules`,
  `fair_to_fairMIR` (trusted `IsFair` → `FairMIR`), `fairMIR_to_fairBE`, `fair_to_fairBE`,
  `may_block_toy`, `fair_to_fairBE_may_block`, `replay_has_res_fair`.
- Negative: `keep_BE_false` (with `badStateOf`/`badStepOf`/`badRunOf`/`badFairOf`) — `Keep_BE`
  over arbitrary `RunBE` is false as stated: a toy frame node is `reserve for_frame`,
  `runs_out` is `some stack_overflow`, so `exhausts_any` violates `NoStackAbortBE`.
- Open: `NotStackExhaustStep` remains the exact run hypothesis; executable/MIR correspondence
  (`RunOf`/`Explanation` → `MIRRun`); concrete `Program`/`InToy`/`ResProof`/`T1Hyp_toy`
  inhabitants; `L2Sim`/`Valid` bridge; `L3`/`NoResidualAbort`/`MayEndAs` inhabitants.
  `Vacuity.antt` (92) strengthens the negative: `keepBE_leaf_false : (K) (B) → Keep_BE
  leafProgram toy_w K B → ⊥` without any `InToy` premise.

### `ConcreteT1.antt` (87 declarations, 2026-12-24, commit `ff8908f`; report [`research/concrete-t1-2026-12-24.md`](research/concrete-t1-2026-12-24.md))

- Concrete leaf pieces: `leafBodyC`, `NilArgsC`, `flatCertC`, `callCodeC`, `leafPlacement`,
  `record_eta`, `program_eta`, `initial_memory_nil`, `notInNilC`, `stack_tag`/`outcome_tag`/
  `halted_outcome`/`halted_trace`.
- Concrete 4-step leaf run `leafRun : RunB leafProgram toy_w 64 inv0` (root `calls`, `reserves
  for_frame`, `returns ret0v`, `halts` to `returned ret0v []`; then stutter): `leafStep0`–
  `leafStep3`, `leafRootEnter`, `leafRetRoot`, `leafPureRoot`, `leafStarts`, `leafFair`,
  `leafRuns`; non-vacuous `leafKeepConcrete` (no-fault, no-abort, full ending and total-ending
  clauses) via `leafNoStackFault`/`leafNoStackAbort`/`leafEnding`/`leafTotalEnding`/
  `leafEndsShape`.
- Concrete fields: `leafInToyC : InToyR leafProgram leafBodyC NilArgsC`; `leafResProofNil`,
  `leafResProofToyArgs`, `leafResProof64`; `leafTableAgree`, `leafSequential : SequentialSubset
  leafProgram`, `leafTotal`, `leafSide`, `leafRequires`; `leafPreamble`, `leafExec`,
  `leafHandshakeCode`, `leafBuilt : IsBuiltFrom_φ leafProgram leafExec toy_w toy_w 64`,
  `leafInput`, `leafErun`, `leafFairNonKilled`, `leafHandshakeOk`, `leafEnvLedger`, `leafRunOf`,
  `leafMayEnd`, `leafWitness : L3Witness T leafErun`, `leafExplains`.
- Bundles: `LeafT1Concrete`/`leafT1Concrete` (six of nine `T1Hyp_toy`-shaped fields concrete
  with `in_toy` repaired to `InToyR`), `T1HypR_toy`/`leafHypR_from` (remaining `is_built`/
  `handshake_code` universal over `Exec`, `no_residual`), `leafHypToyL3_uninhabited`,
  `theorem1_leaf_toy` (all run/process premises concrete; conditional on `L3m : L3ModelL3` and
  `H : HypToyL3`).
- Open: `T1HypR_toy.is_built`/`.handshake_code` (universal over arbitrary `Exec`; only
  `leafExec` instances proved; refuted in `LeafClose.lcNotUniversalBuilt`/
  `lcNotUniversalHandshake`); `.no_residual : NoResidualAbort K_toy leafProgram` not
  mechanised here (closed in `LeafClose.lcLeafNoResidual`); `Keep_B`/`has_res`/
  `replay_has_res`/`replay_has_res_fair` not instantiated at the leaf here (legacy `InToy`
  premise; `RequiresToy` admits singleton args unsupported by `leafFunction.parameters = []`;
  `PortR2`/`LeafClose` cover the leaf).

### `PortR.antt` (171 declarations, 2026-12-24, commit `a116825`; report [`research/port-intoyr-2026-12-24.md`](research/port-intoyr-2026-12-24.md))

- Wrapper-aware match layer: `ToyResR` (both `for_frame` and `for_tables` reserves),
  `ResMatchR` (`rmr_ret`/`rmr_reserve`/`rmr_choose`/`rmr_call` with `ToyCodeA` licenses),
  `ResCtxR` (`rcr_nil`/`rcr_cons`), `LiveMatchR` (`lmr`), `MatchStateR`; `wrap_res_toyres`,
  `resmatchR_of_res_codeA`, `toy_res_of_codeA`.
- Match layer: `step_match_R_enter`/`step_match`/`stepB_match`/`run_match`, `root_lm`/
  `init_match`/`starts_match`, `no_calls_fault`/`no_stack_fault`/`no_stack_abort`/
  `keep_no_faults`/`has_res_no_faults`; `RequiresToyR`/`Keep_BR` parameterised by `Admitted`.
- Fuel/HasRes: `theightR` (three-unit credit on `d_call`, `theight_wrap_le`), `ctx_fuelR`/
  `toy_fuelR`/`step_toy_enter`/`stepB_toy`/`run_toy`/`terminates_from_toy`/
  `run_terminates_toy2`/`ends_exists_toy2` (no `RootFuel`); `ending_toy`/`ending_toy_at_R`;
  `has_res_toy`/`has_res`/`HasResR`/`has_res_HasRes`.
- Concrete leaf: `leafInvR`, `leafRequiresR`, `leaf_keep_R : (B : ℕ) → Keep_BR PortNilArgs
  leafProgram port_zero_w K_toy B`, `leaf_keep_tables_R : (B : ℕ) → Keep_BR PortNilArgs
  leafProgramT port_zero_w K_toy B`.
- Open: legacy `Toy.InToy` and legacy theorems untouched/vacuous; `Replay`/`KeepBE`/`Theorem1*`
  still take legacy `InToy`; old `codeP0`–`codeP3` have no concrete `InToyR` inhabitants
  (`P03Concrete` proves P0 blocked and documents P1–P3 blockers; new non-empty-argument
  `puInToy` supplied; P0–P3 threshold realizations unachieved); no
  concrete `Runs_B`/`FairB`/`Starts_B` leaf run in `PortR`; `HasRes` for arbitrary `K` without a K-side `ensures` assumption refuted at the leaf (`hasresR_leaf_K_bad_false`); with `KZeroOK K` proved in `ResK`;
  `InToyR` record shape changed (`code_adm`).

### `PortR2.antt` (124 declarations, 2026-12-24, commit `1f3068e`; report [`research/portr2-2026-12-24.md`](research/portr2-2026-12-24.md))

- `InToyR` toy invariant and old-only steps: `ToyCallersR` (`tclr_nil`/`tclr_pure`/`tclr_const`),
  `ToyThreadR` (`ttr_init`/`ttr_node`), `ToyStateInvR`; `toy_step_inv_R`, `toy_inv_start_R`,
  `toy_run_inv_R`, `toy_run_old_R`, `toy_no_spawn_R`; `TableExhaustStep`, `ToyOldStep`
  (`tos_old`/`tos_table`); `replay_step_R` replays a `for_tables` exhaust as the old decorated
  `table_exhausts` step (so every replayed step is `OldStepBE`); literal `OldMIRStep` corollary
  `toy_step_old_MIR_R`/`toy_run_old_MIR_R` under `¬ TableExhaustStep`.
- Replay / `Keep_BR` / fairness: `live_match_call_fitsR`/`match_call_fitsR`; `old_keep_BE_R`,
  `Keep_BE_R`, `replay_node_credit_R`/`replay_transition_credit_R`; `replay_run_res_R`,
  `has_res_old_keep_BE_R`, `replay_has_res_R` (no old-only premise, no `CallFitsRun`, no
  `NoSpawnStep`; conditional on `NotStackExhaustStep`); `runOfR`, `toy_is_runnable_R`,
  `mover_some_schedulesR`, `fair_to_fairMIR_R` (`IsFair` → `FairMIR`), `fairMIR_to_fairBE_R`,
  `fair_to_fairBE_R`, `may_block_toy_R`, `fair_to_fairBE_may_block_R`, `replay_has_res_fair_R`;
  negative `keep_BE_R_false` (`Keep_BE_R` over arbitrary `RunBE` has no inhabitant at a frame
  node).
- Theorem 1R: `ExplainsR`, `L2ModelR`, `L3WitnessR`, `L3ModelR`, `T1HypR`, `T1HypR_toy`,
  `T1CoreR`, `T1HypR_close` (`has_res` from `PortR.has_res_HasRes_R`), `T1GuaranteeR`,
  `T1ConclusionR`, `theorem1_restricted_R`, `theorem1_restricted_closed_R`,
  `theorem1_at_witness_R`/`theorem1_at_witness_core_R`/`theorem1_at_witness_toy_R`,
  `theorem1_with_mir_keep_R`; L3 aliases `HypL3R`/`HypToyL3R`/`L3ModelL3R`/`ConclL3R` and
  `theorem1_l3_R`/`theorem1_l3_toy_R`.
- Concrete leaf: `leafRowToyw`/`leafResProofToyw`, `leaf_keep_toyw_R : (B) → 64 ≤ B →
  Keep_BR PortNilArgs leafProgram toy_w K_toy B`, `leafWitnessR`, `leafHypR_toy_from`,
  `leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (all fields concrete except
  `NoResidualAbort K_toy leafProgram`), `theorem1_leaf_toy_R` (also exposes universal
  `is_built`/`handshake_code`), `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`),
  `theorem1_leaf_toy_R_from_L3`; witness layer `not_keep_BR_of_fault_run`,
  `witness_fails_keep_BR`, `witness_fails_keep_BR_leaf` (`Keep_BR` empty for `B < 64` at the
  leaf; threshold 64 sharp with `leaf_keep_toyw_R`).
- Open: `NoResidualAbort K_toy leafProgram` (closed in `LeafClose.lcLeafNoResidual`);
  `is_built`/`handshake_code` universal over `Exec` (refuted in `LeafClose`);
  `hseq : SequentialSubset p`/`L3ModelL3R`/`HypToyL3R`; `replay_has_res_fair_R` hypotheses
  (`InToyR`, `ResProof ... K_toy`, `MIRRun`, `Starts_B`, `NotStackExhaustStep`, `IsFair
  (may_block it) (runOfR T r)`, `RequiresToyR`) — instantiated at the leaf by
  `LeafClose.lcLeafReplay` with concrete `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`;
  `Keep_BR`/`HasRes` for arbitrary `K`; legacy
  `KeepBE`/`Replay`/`Theorem1`/`Theorem1Closed`/`Theorem1L3` intact and legacy-`InToy` shaped;
  unconditional `OldMIRStep` for generic `InToyR` is false when `builds_tables = true`
  (`TableExhaustStep` handled via `tos_table`).

### `LeafClose.antt` (80 declarations, 2026-12-25, commit `8f8487a`; report [`research/leaf-close-2026-12-24.md`](research/leaf-close-2026-12-24.md))

- Finite reachability / `NoResidualAbort`: `LcReach` (`lr0`–`lr5`), `lcStepReach`,
  `lcStepsReach`, `lcProgramEta`, `lcInitialMemoryNil`, `lcStartEq`, `lcOutcomeTag`,
  `lcAbortKindOf`, `lcReturnedNeAborted`, `lcReachHalted`, `lcNoAbortKind`, `lcNoAbortAt`,
  `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` (only allowed halt beyond
  `returned ret0v` is `aborted stack_overflow`; heap/table/type/user aborts unreachable).
- Universal `is_built`/`handshake_code` refuted: `lcBadExec`, `lcEmptyPreambleNoHandshake`,
  `lcNotUniversalHandshake`, `lcNotUniversalBuilt`, strongest variant
  `lcIsBuiltToHandshake : IsBuiltFrom_φ leafProgram exec toy_w toy_w 64 → Handshake_code exec 64`.
- Concrete leaf MIR/fairness/starts/replay: `lcMirStep0`–`lcMirStep3`, `lcMirState`,
  `lcMirStep`, `lcMirRun : MIRRun leafProgram worldEmpty inv0`, `lcMirFairWitness`,
  `lcFairMIR : FairMIR lcMirRun`, `lcMirNoStackExhaust`, `lcStartsB`; inside the
  `Resources`/`Table` section `lcRun`, `lcMirMissedWritesTrue`, `lcFairRun : (it : Assumptions) →
  IsFair (may_block it) (runOfR T lcMirRun)`, `lcLeafReplay : (it : Assumptions) → …`
  (instantiates `replay_has_res_fair_R` at the leaf).
- Fully closed leaf theorem: `theorem1_leaf_toy_R_closed : ConclL3R T PortNilArgs leafProgram
  toy_w port_leafBody K_toy 64 toy_w usual_assumptions leafExec leafErun` and
  `theorem1_leaf_toy_R_closed_keep` (conclusion + replay package, no remaining hypotheses
  beyond `R`, `T`, `it`).
- Open: `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed (their `T1HypR_toy`
  universal fields are false over arbitrary `Exec`; the closed route uses
  `theorem1_leaf_toy_R_core`/`lcLeafReplay`); `L3ModelL3R`, `HypToyL3R`/legacy `HypToyL3`,
  general `SequentialSubset`, arbitrary-`K` `Keep_B`/`HasRes` remain unchanged at this module
  (later batches settle the leaf side: see `L3Closure.antt` below).

### `ResourcesInst.antt` (25 declarations: 17 at `30e077f`, 24 at `1270a29` on top of `30e077f`, 25 at `b3d0f13`; 2026-12-25; reports [`research/resources-instance-2026-12-25.md`](research/resources-instance-2026-12-25.md), [`research/modelp-2026-12-25.md`](research/modelp-2026-12-25.md), [`research/docs-1735-2026-12-25.md`](research/docs-1735-2026-12-25.md))

- The trusted construction: `modelW : Wanted`, `modelW = a_table ℕ zero`;
  `model : (R : Resources) × Available ⦃R = R⦄ modelW`, `model = build_model modelW` (from
  `RattleSep.Proofs.Model`); closed `modelR : Resources`, `modelR = model.0`; public instance
  `modelResources : Resources`, `modelResources = modelR`; `modelT : Table ⦃R = modelR⦄ ℕ`,
  `modelT = model.1.0`. No section parameters; no trusted file edited; no new
  `axiom`/`postulate`/`opaque`/`sorry`/`admit`.
- `Allow` at the concrete table: `allowModel : ℕ → Assertion ⦃R = modelR⦄`,
  `allowModel n = Allow ⦃R = modelR⦄ modelT n`; `allowModel_zero : allowModel zero ≡ emp
  ⦃R = modelR⦄` (`refl`); `allow_spend_model`, `allow_split_model`, `allow_rejoin_model` are
  `allow_spend`/`allow_split`/`allow_rejoin` instantiated at `modelT`; ground
  `allow_spend_96_32`, `allow_split_96_32`, `allow_rejoin_64_32`.
- Concrete resources: `res_ret_model : Res ⦃R = modelR⦄ modelT toy_w codeP0 0 0 ret0`
  (`d_ret {g = 0} 0 ret0v`); `P0_model : ResProof ⦃R = modelR⦄ modelT toy_w codeP0 K_toy ToyArgs
  96` (`P0 ⦃R = modelR⦄ modelT 96 omega`); `leaf_keep_R_model : Keep_BR PortNilArgs leafProgram
  port_zero_w K_toy 64` (`leaf_keep_R ⦃R = modelR⦄ modelT 64`);
  `has_res_model : {p : Program} {w : FunctionId → ℕ} {code : CodeTable} {B : ℕ} → HasRes
  ⦃R = modelR⦄ modelT p w code K_toy B` (`has_res_HasRes ⦃R = modelR⦄ modelT`).
- 1701 batch additions (commit `1270a29`): `P1_model : (B : ℕ) → 112 ≤ B → ResProof
  ⦃R = modelR⦄ modelT toy_w codeP1 K_toy ToyArgs B`; `P2_model : (x : ℕ) → x < 256 → (B : ℕ) →
  64 + (x + 1) * 32 ≤ B → ResProof ⦃R = modelR⦄ modelT toy_w codeP2 K_toy (P2Args ⦃R = modelR⦄
  modelT x) B`; `P3_model : (B : ℕ) → 104 ≤ B → ResProof ⦃R = modelR⦄ modelT toy_w codeP3
  K_toy ToyArgs B`; root rows `rowP0_model`/`rowP1_model`/`rowP3_model : (args : List Value) →
  ResRow ⦃R = modelR⦄ modelT toy_w codeP{0,1,3} 0 args` and `rowP2_model : (x : ℕ) → ResRow
  ⦃R = modelR⦄ modelT toy_w codeP2 0 [ Value.int u8 (pos x) ]`. All four P-code tables now
  have concrete `ResProof`/`ResRow` instances over `modelR`/`modelT`.
- 1735 batch addition (commit `b3d0f13`): `P2_universal_model : (B : ℕ) → 8256 ≤ B → ResProof
  ⦃R = modelR⦄ modelT toy_w codeP2 K_toy ToyArgs B` (`= P2_universal ⦃R = modelR⦄ modelT`),
  with `Toy.antt` making `P2_universal` `pub`; universal P2 at 8256 is added as
  `P2_universal_model` (`Toy.P2_universal` is now `pub`). `ResourcesInst.antt` 24 → 25; no
  new module, no `Lib.antt` change, no trusted file edited.
- What is closed / open: the H1 audit residual "no semantic `Resources`/`Table` model
  instance is constructed" is closed at the instance level; `H1Link.antt` (34 at `f529373`;
  33 at commit `76e1a9f`; adds `AllowSoundSt_used`, with `AllowSoundSt_of_credit` reverted at
  18431.5–18431.9 MB allocation failure) adds concrete carrier semantics `AllowHolds n g` on `modelR.Carrier`,
  `AllowPossible`/`allow_possible`, carrier moves, credit `AllowCredit_calls`/`AllowSound`/
  `AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and the `Saved`/`CtxPossible`
  split/rejoin invariant, proving the possibility-level stack-credit link from `Allow modelT
  n` to `StackThread.used`/`B`; still open: cell-level iff/countermodel for the old restore
  (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/
  `table_at` private; exact needed trusted lemma in
  [`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md)) and concrete-state
  `AllowSound` (specific carrier state `g`) threading; the all-constructor
  `step_match_enter` wrapper theorem is proved in `H1StepMatch.antt` 9 (`StepMatchPossible`
  and `StepBMatchPossible`; the single-term attempt hit kernel `ResourceLimit` unfolding
  `each_below` at 18 and 20 GiB; call/return semantics are `CtxPossible_call`/
  `CtxPossible_return`; model-level `AllowSoundSt` is threaded through live-to-live steps by
  `H1StepSound.antt` 2); universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); `has_res_model` is the model-only `HasRes` result, while legacy `InToy` is
  uninhabited (`ToyProgram.intoy_uninhabited`), so `has_res` cannot be applied to a concrete
  legacy-`InToy` inhabitant; the ground `Keep_BR` result is `leaf_keep_R_model` (repaired
  `InToyR`).
- Hygiene: `ResourcesInst.antt` 4,137 bytes, LF-only, no BOM, no forbidden tokens; only
  `ResourcesInst.antt` (new) and `Lib.antt` (one `pub mod ResourcesInst` line, 547 bytes)
  differ under `logic/stack/src`; dependency modules 180 → 229; check admission 17.

### `H1Link.antt` (34 declarations at `f529373`, 33 at 2026-12-25 commit `76e1a9f`; adds `abbrev pub AllowSoundSt_used : {B : ℕ} → {st st' : StackThread} → st.used ≡ st'.used → AllowSoundSt B st → AllowSoundSt B st'`; `AllowSoundSt_of_credit` reverted after `memory allocation of 22528 bytes failed` at 18431.5 MB, two-declaration `AllowSoundSt_used` + `AllowSoundSt_of_credit` batch after `memory allocation of 41664 bytes failed` at 18431.9 MB; report [`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md), [`research/misc2-2026-12-27.md`](research/misc2-2026-12-27.md))

- New module, 306 lines / 14,208 bytes, LF-only, no BOM; `Lib.antt` adds one `pub mod H1Link`
  line (27 re-exported modules; `Lib` is module 28); dependency modules stay 229; check
  admission 33; no trusted file edited (only `H1Link.antt` (new) and `Lib.antt` differ from
  the 1701 tree).
- Concrete carrier semantics: `AllowHolds n g` is
  `((allowModel n).at_view no_accesses).holds g` on `g : modelR.Carrier`;
  `AllowPossible n := Possible (Allow modelT n)`; `model_fresh_possible :
  Possible (fresh modelT zero)`; `allow_possible : (n : ℕ) → AllowPossible n`.
- Moves: `AllowHolds_drop : w ≤ m → AllowHolds m g → AllowHolds (m - w) g`;
  `AllowHolds_rejoin : ((allowModel k ∗ Top modelT k w).at_view no_accesses).holds g →
  AllowHolds (k + w) g`; `AllowHolds_split_upd : w ≤ m → AllowHolds m g →
  ((upd (allowModel (m - w) ∗ Top modelT (m - w) w)).at_view no_accesses).holds g`;
  `AllowHolds_spend_upd : w ≤ m → AllowHolds m g →
  ((upd (allowModel (m - w))).at_view no_accesses).holds g`; plus helpers `drop_cells`
  (`each_below m P ⊢ each_below (m - w) P`), `allow_drop`, `fresh_supply_zero` (`fresh T
  blank ≡ supply T blank zero`), `split_supply` (`supply T zero zero ⊢ Allow T n ∗ supply T
  zero n`), `split_fresh` (`fresh T zero ⊢ Allow T n ∗ supply T zero n`),
  `AllowPossible_drop`, `AllowPossible_drop_model` (`w ≤ m → AllowPossible m → AllowPossible
  (m - w)`).
- Credit link: `AllowCredit g B used n = (used + n ≡ B) × AllowHolds n g`;
  `AllowCredit_calls` (guard `used + w ≤ B`, same `g`, allowance `n - w`); `AllowSound g B st =
  ∃ n, st.used + n ≡ B × AllowHolds n g`; `AllowSound_zero`; `AllowSoundSt B st = ∃ n,
  st.used + n ≡ B × AllowPossible n`; `AllowSoundSt_zero`; `AllowSoundSt_calls` (preserved
  when `st.used` advances by `w` under `st.used + w ≤ B`, via `AllowPossible_drop_model`);
  `model_live_sound : LiveMatch ... → LivePossible ... → AllowSoundSt B st`.
- Context invariant: `Saved ctx` (stack of saved `Top T n' (w callee.id)` slices from a
  `ResCtx`, `emp` at `rc_nil`); `CtxPossible ctx = Possible (Allow T n ∗ Saved ctx)`;
  `CtxPossible_allow`, `CtxPossible_nil`, `CtxPossible_call` (split transition:
  `CtxPossible rest → CtxPossible (rc_cons ... rest)`), `CtxPossible_return` (rejoin
  transition), `model_ctx_nil`; `LivePossible`, `LivePossible_sound` (extracts `n`, credit and
  `Possible (Allow T n)`), `MatchPossible`.
- Open: cell-level iff ("`Allow modelT n` iff cells `0..n-1`") and semantic countermodel for
  the old restore are not formalized because trusted `RattleSep.Proofs.Model` exports only
  `build_model`; the carrier `Both`/`Cells`, `Key`, `Index`, `holds`, `from_scale`, and
  `table_at` are private. Exact trusted lemmas needed (not added; would edit trusted
  `logic/sep/src/Proofs/Model.antt` or add a public trusted helper): a public cell-level
  characterization `holds_table_cells`, public access to carrier/cells and a constructor/lemma
  for a state with `some (whole, zero)` at names `0..k-1` and `none` beyond, or directly a
  public semantic non-entailment `not_restore : ¬ (Allow T (m - w) ⊢ upd (Allow T m))`.
  Also open: concrete-state `AllowSound` (specific carrier state `g`) threading through
  `step_match_enter`; the all-constructor `step_match_enter` wrapper theorem is proved in
  `H1StepMatch.antt` 9 (`StepMatchPossible` and `StepBMatchPossible`; split route green; the
  single-term attempt hit kernel `ResourceLimit` unfolding `each_below` at 18 and 20 GiB), and
  model-level `AllowSoundSt` is threaded through live-to-live steps by `H1StepSound.antt` 2;
  call/return semantics are checked as `CtxPossible_call`/`CtxPossible_return`. Failed/reverted attempts:
  importing `modelResources` made the generic section ambiguous (reverted); `fresh_supply_zero`
  implicit-type fix; polymorphic `split_supply` retried at `T : Table ℕ`; `StepMatchPossible`
  reverted at the kernel `ResourceLimit`; opaque `Saved`/`CtxPossible` experiment kept;
  `model_live_sound` binder rename. Peak memory 18,430.3 MB at the 18 GiB cap.
- Note: an earlier isolated check of `H1Link` on the 1694/27 tree was green at 1727/28; merged
  with the 1701 tree it is 1735/28.

### `L3Closure.antt` (52 declarations at `f529373`, 49 at 2026-12-25 commit `aaabd75`; adds `abbrev pub l3cMeetsClaim_gen` general `MeetsClaim_φ` constructor + `abbrev pub l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends` projections; report [`research/l3model-2026-12-25.md`](research/l3model-2026-12-25.md), [`research/misc2-2026-12-27.md`](research/misc2-2026-12-27.md))

- Leaf refutations of the universal hypothesis records: `HypToyL3R` and `HypL3R` are empty
  at the leaf — `l3cNotHypToyL3R` via `lcNotUniversalBuilt H.is_built`,
  `l3cNotHypToyL3R_handshake` via `lcNotUniversalHandshake H.handshake_code`, `l3cNotHypL3R`
  via the same universal `is_built`; the obstruction is the empty-preamble
  `lcBadExec = record leafExec { preamble = [] }` (no `p_claim_stack` at `claim_at`).
- Inhabited pointed/core variants: `LeafHypPointed` (record keeping every `T1HypR_toy` field
  with `is_built`/`handshake_code` specialized to `leafExec`), `l3cLeafHypPointed` (via
  `leafInToyC`, `leafResProofNil T`, `leafBuilt`, `leafTableAgree`, `leafHandshakeCode`,
  `leafSequential`, `leafTotal`, `lcLeafNoResidual`, `leafSide`), and
  `l3cLeafCore : T1CoreR T Input Exec leafProgram toy_w port_leafBody K_toy 64 toy_w
  usual_assumptions PortNilArgs IsBuiltFrom_φ TableAgree Handshake_code Handshake_ok Side
  NoResidualAbort SequentialSubset Requires EnvLedger FairNonKilled RunOf` (`leafT1CoreR_from T
  lcLeafNoResidual`, no hypotheses).
- `L3ModelL3R` at the leaf refuted: the aborting MIR run `l3cErunAbort` (`outcome = aborted
  stack_overflow`, `trace = []`) built from `l3cS0`/`l3cD1`/`l3cS5` by `l3cMirStep0`
  (`calls`), `l3cExhaustStep` (`exhausts stack_overflow` at the `for_frame` root) and
  `l3cAbortSteps`; `l3cAbortRunOf`, `l3cAbortFair`, `l3cAbortHandshake`, `l3cAbortLedger`,
  `l3cSide` satisfy all premises; `l3cNoWitnessAbort` shows any `L3WitnessR` contradicts
  `leaf_keep_toyw_R T 64 omega`'s ending exclusion; hence `l3cNotL3ModelL3R`.
- Restricted witnesses for returned leaf runs: `l3cWitnessROfReturned`/`l3cModelR_returned`
  (`L3WitnessR` when `erun.outcome ≡ returned ret0v` and `erun.trace ≡ []`),
  `l3cLegacyWitnessOfReturned`/`l3cLegacyModel_returned` (legacy `L3Witness`),
  `l3cLeafWitnessLegacy = leafWitness T`. Unrestricted legacy `L3ModelL3` at the leaf is not
  refuted (missing: `Runs_B`-uninhabited for singleton `ToyArgs`; the fault-after-frame run
  fails `FairB`).
- Concrete leaf `SequentialSubset`/`MeetsClaim_φ`: `l3cSequential = leafSequential`;
  `l3cNotUniversalSequential` refutes `(p : Program) → SequentialSubset p` via
  `l3cNoMainProgram` (`functions = λ _. none`, `no_none_some`); finite reachability
  `l3cReachHaltedShape`/`l3cMayEndShape`/`l3cMayEndAs`; `l3cMeetsClaim : MeetsClaim_φ
  leafProgram zero K_toy 64 leafExec` (`handshake = leafHandshakeCode`, `no_residual =
  lcLeafNoResidual`, `ends_well = l3cMayEndAs`).
- Theorem 1 reductions: `l3cLeafConcl : ConclL3R T … leafExec leafErun` re-exports
  `theorem1_leaf_toy_R_core T lcLeafNoResidual`; `l3cTheorem1_leaf_from_L3m_only` reduces the
  leaf conclusion to `L3m` alone; `l3cTheorem1_l3_toy_R_leaf` instantiates
  `theorem1_l3_toy_R` at the leaf; `l3cLeafFromL3_empty` shows both premises of
  `theorem1_leaf_toy_R_from_L3` are empty at the leaf (`l3cNotL3ModelL3R`).
- Visibility-only `pub` marks in `ConcreteT1` (`leafHandshakeCode`, `leafBuilt`,
  `leafEndsShape`), `LeafClose` (`lcS0`, `lcStepReach`, `lcStepsReach`, `lcStartEq`,
  `lcLeafNoResidual`, `lcNotUniversalHandshake`, `lcNotUniversalBuilt`) and `PortR2`
  (`HypL3R`); `Lib.antt` adds `pub mod L3Closure`; no trusted file edited; no new
  `axiom`/`postulate`/`opaque`/`sorry`/`admit`. `L3Closure.antt` is 402 LF lines, 18,986
  bytes; check admission 49.

### `P03Concrete.antt` (83 declarations, 2026-12-25, commit `4c6d887`; report [`research/p03-intoyr-2026-12-25.md`](research/p03-intoyr-2026-12-25.md))

- Concrete P0 MIR `Program` `p0Program` (main calls function 1 then returns 0; other functions
  leaf) with exact denotation `pc_denotation` and `p0_enter_eq`; handled-continuation values
  `pc_Cfinal_bool : pc_Cfinal (bool true) ≡ node fault` and `pc_Cfinal_ret0 : pc_Cfinal ret0v ≡
  ret0`; formal blockers `p0_no_codeP0` (the concrete P0 program is not the old `codeP0` main
  entry `frame (call_tree 1 [] (λ _. ret0))`) and `p0_not_intoy_nil : (code) (Admitted) →
  Admitted [] → InToyR p0Program code Admitted → ⊥` (no non-vacuous `InToyR` for `p0Program`
  at empty main arguments); `pc_no_toyA_at_call` excludes every `ToyCodeA` root constructor.
- New concrete non-vacuous `InToyR` inhabitant with non-empty admitted arguments:
  `puFunction`/`puBody`/`OneU8` (`OneU8 args = args ≡ (ret0v ∷ [])`)/`puProgram`,
  `puInToy : InToyR puProgram puBody OneU8`, `puInv = call (callee_of zero) (ret0v ∷ []) u8c`,
  `puRequires : RequiresToyR OneU8 puInv`; inside the `Resources`/`Table` section
  `puResProof : (B : ℕ) → ResProof T pu_zero_w puBody K_toy OneU8 B`,
  `pu_keep_R : (B : ℕ) → Keep_BR OneU8 puProgram pu_zero_w K_toy B` (via `PortR.has_res`) and
  `puHasRes : (B : ℕ) → HasResR T OneU8 puProgram pu_zero_w puBody K_toy B` (via
  `PortR.has_res_HasRes`). Its code is trivial `ret0`; no concrete `Runs_B`/fair run for
  `puProgram` is supplied.
- Finding: old `codeP0`–`codeP3` cannot get concrete `InToyR` inhabitants — a concrete MIR
  `Statement.call` denotation continues with `finish_with` (returns `ret0` for `u8`, `node
  fault` for ill-typed values), while `ToyCodeW.tw_call`/`ToyCodeA.ta_call` only allow
  constant continuations `call_tree g args (λ _. t)`. P0 is formally blocked; P1–P3 blockers
  are documented (handled-call obstruction; P2 recursion calls; P1 state-dependent `loop3`;
  P3 `choose (fin 1)` not producible by the MIR denotation). P0–P3 threshold realizations for
  concrete programs remain unachieved.
- Visibility-only `pub wrap` in `InToyFix` (62 declarations unchanged); `Lib.antt` adds
  `pub mod P03Concrete`; no trusted file edited; no new `axiom`/`postulate`/`opaque`/`sorry`/
  `admit`. `P03Concrete.antt` is 787 LF lines, 34,099 bytes; check admission 83.

### `Vacuity.antt` (92 declarations, 2026-12-24, commit `d75d952`; report [`research/vacuity-audit-2026-12-24.md`](research/vacuity-audit-2026-12-24.md))

- Emptiness: `t1hyp_empty : T1Hyp → ⊥`, `t1hyp_toy_empty : T1Hyp_toy → ⊥` (hence `HypL3`/
  `HypToyL3` empty), `keepBE_leaf_false : (K) (B) → Keep_BE leafProgram toy_w K B → ⊥`,
  `keepB_leaf_zero_false : (K) → Keep_B leafProgram toy_w K 0 → ⊥`,
  `enter_leaf_never_abortTree` (leaf `henter` empty), `hasRes_witness`/`hasResNoFaults_witness`
  (inhabited vacuously), `theorem1Statement_witness` (inhabited vacuously).
- Inhabited: `startsB_leaf`, `badRunLeaf`/`stutterRun`, `badFairLeaf`, `badRunsLeaf`,
  `ends_witness`, `noStackAbort_stutter`, `requiresToy_witness`, `toyArgs_nil`/`toyArgs_single`,
  `res_witness`, `resRow_witness`, `resMatch_witness`, `resCtx_witness`, `liveMatch_witness`,
  `matchState_witness`, `leafCodeResProof` (`64 ≤ B`), `rootfuel_leaf` (`64 ≤ B`),
  `fderiv_witness`, `fuelState_witness`, `liveFuel_witness`, `probeWitness_witness`,
  `handshakeCode_witness`, `handshakeOk_witness`, `tableAgree_witness`, `isBuilt_witness`,
  `requires_witness`, `side_witness`, `envLedger_witness`, `fairNonKilled_witness`,
  `residualLedger_witness`, `manifestNoResidual_witness`.
- Unknown/blocked: `SequentialSubset` (inhabited at leaf by `ConcreteT1.leafSequential`),
  `RunOf` (inhabited at leaf by `ConcreteT1.leafRunOf`), `NoResidualAbort`, `MeetsClaim_φ`,
  `L3Model`, general `henter`, `Keep_B` at high `B` (legacy shape; `PortR.leaf_keep_R` gives
  `Keep_BR` for all `B`).

### `ResK.antt` (43 declarations, 2026-12-26, commit `90bc832`; report [`research/arbk-2026-12-26.md`](research/arbk-2026-12-26.md))

- `ResProof` is K-agnostic: `resproof_ignore_K : ResProof T w code K Admitted B → ResProof T w
  code K' Admitted B` (the `K` field is a phantom; `Res`/`ResRow` never mention it).
- `KZeroOK K := (trace : List Event) → K.ensures zero (calls_in trace)`; `K_bad` has
  `ensures = λ _ _. ⊥`; `k_toy_KZeroOK : KZeroOK K_toy`; `k_bad_not_OK : ¬ KZeroOK K_bad`.
- Concrete zero-weight leaf run at `B = 64`: `zCall`/`zResC`/`zHang`/`zStep0`/`zRootEnter`/
  `zStep1`/`zRetRoot`/`zStep2`/`zPureRoot`/`zStep3`/`zState`/`zRunStep`/`zRun`/`zFair`/`zRuns`/
  `zEnds`.
- Generic ending layer (`mod _ ⦃R : Resources⦄ (T : Table ℕ)`): `may_end_as_tableK`,
  `ending_ret_K`, `halts_toy_K`, `ending_clause_tableK`, `ending_step_K`, `ending_stepB_K`,
  `ending_toy_at_K`, `ending_toy_K`, `has_res_K : InToyR p code Admitted → (K : Claim {0,0}) →
  KZeroOK K → ResProof T w code K Admitted B → Keep_BR Admitted p w K B`, `HasResR_K`,
  `has_res_HasRes_K`.
- Refutation: `hasresR_leaf_K_bad_false : HasResR T PortNilArgs leafProgram port_zero_w
  port_leafBody K_bad 64 → ⊥`.
- Limits: `Claim {0,0}` only; `KZeroOK` is sufficient, not claimed necessary; leaf refutation
  is at `B = 64` with `port_zero_w`; `Keep_BE_R`/replay arbitrary-K not mechanised.

### `H1StepMatch.antt` (9 declarations, 2026-12-26, commits `394d91a`/`fa9c8f9`, 13,376 bytes / 242 lines; reports [`research/proof-closures-2026-12-26.md`](research/proof-closures-2026-12-26.md), [`research/h1-step-sound-2026-12-26.md`](research/h1-step-sound-2026-12-26.md))

- Per-constructor lemmas: `stepMatch_halts`, `stepMatch_table_exhausts`, `stepMatch_chooses`,
  `stepMatch_reserves`, `stepMatch_calls`, `stepMatch_calls_fault`, `stepMatch_returns`.
- Dispatcher: `StepMatchPossible : {p : Program} {w : FunctionId → ℕ} {code : CodeTable}
  {B : ℕ} → (henter : (callee : Callee) (args : List Value) (result : Concrete) → enter p
  (call callee args result) ≡ code callee.id args) → {s s' : StackState} → (step : StackStep
  p w B s s') → (ms : MatchState T w code B s) → MatchPossible T w code B s ms →
  MatchPossible T w code B s' (step_match_enter T {p = p} henter step ms)`.
- `StepBMatchPossible` (added in `fa9c8f9`): `{p} {w} {code} {B} → henter → {s s'} →
  (step : StepB p w B s s') → (ms : MatchState T w code B s) → MatchPossible T w code B s ms
  → MatchPossible T w code B s' (stepB_match_enter T {p = p} henter step ms)`; `actual step`
  dispatches to `StepMatchPossible`, `stutter` returns `hp` (closes the stutter case).
- The single-term route hit kernel/memory `ResourceLimit` at the 18 GiB cap (peak 18431.4
  MB); the split constructor-lemma route is green (peak 18430.4 MB).
- Limits: concrete-state `AllowSound` (specific carrier state `g`) threading through
  `step_match_enter` open; cell-level iff/countermodel remains blocked on the trusted
  `RattleSep.Proofs.Model` API (exports only `build_model`). Model-level `AllowSoundSt`
  threading through live-to-live steps is proved in `H1StepSound.antt` (below).

### `H1StepSound.antt` (2 declarations, new module, 2026-12-26, commit `fa9c8f9`, 2,582 bytes / 52 lines; report [`research/h1-step-sound-2026-12-26.md`](research/h1-step-sound-2026-12-26.md))

- `stepMatch_AllowSoundSt : henter → StackStep p w B (live st world) (live st' world') →
  MatchState ⦃R = modelR⦄ modelT w code B (live st world) → MatchPossible ⦃R = modelR⦄
  modelT w code B (live st world) ms → AllowSoundSt B st'`, proof
  `model_live_sound (step_match_enter ⦃R = modelR⦄ modelT {p = p} henter step ms)
  (StepMatchPossible ⦃R = modelR⦄ modelT {p = p} {w = w} henter step ms hp)`.
- `stepBMatch_AllowSoundSt : henter → StepB p w B (live st world) (live st' world') →
  MatchState ⦃R = modelR⦄ modelT w code B (live st world) → MatchPossible ⦃R = modelR⦄
  modelT w code B (live st world) ms → AllowSoundSt B st'`; `actual step` →
  `stepMatch_AllowSoundSt`, `stutter` → `model_live_sound ms hp`.
- Meaning: `AllowSoundSt B st = (n : ℕ) × (st.used + n ≡ B) × AllowPossible n` is threaded
  through every live-to-live `StepMatchPossible`/`StepBMatchPossible` step; `pub mod
  H1StepSound` in `Lib` (31 exports; `Lib` is module 32).
- Limits: concrete-state `AllowSound g B st` (a specific carrier state `g`) is not threaded
  (needs a relational carrier-state invariant / trusted model state API); cell-level
  iff/countermodel still blocked on trusted `RattleSep.Proofs.Model` (only `build_model`
  public); no trusted edit.

### `L2SimHalting.antt` (17 declarations, 2026-12-26, commit `394d91a`; report [`research/proof-closures-2026-12-26.md`](research/proof-closures-2026-12-26.md))

- `simEqR` ties concrete MIR `ConcreteT1.leafRun` and flat `L2SimInhabit.callRun` by state
  equality at every time (phase-changing, unlike the constant `l2simCall` relation);
  `simEq_not_both`/`simEq_live`/`simEq_fault`/`simEq_fault_back`/`simEq_abort`/`simEq_depth`,
  `hlCallLive`/`hlCallDepth`, `hlLeafAft0`, `leafRootCallStep`, generic `l2simSimEq`, and
  `haltingR := simEqR leafRun callRun`.
- `l2simHalting : L2Sim leafProgram toy_w 64 inv0 callCode [] flatCert leafRun callRun`
  (non-degenerate halting instance, all eight `L2Sim` fields), `l2simHaltingNoStackFault :
  NoStackFault leafRun`.
- `valid_phi_leaf_call_fits : Valid callCode [] flatCert → PhiAgree toy_w flatCert →
  CallFitsState toy_w 64 (live st0 worldEmpty) leafRootCallStep × NotStackExhaustStep
  leafRootCallStep` (root-call step only); `haltingClosure` is the 8-tuple packaging
  `L2Sim`, `Valid`, `PhiAgree`, `Runs_B`, `NoStackFault`, `NoStackAbort`, `CallFitsState`
  and `NotStackExhaustStep`.
- Single-record routes hit the 18 GiB cap (memory allocation failures / `ResourceLimit` in
  `Term.antt` during an intermediate edit); split lemmas check at peak 18430.4 MB.
- Limits: root-call bridge only (the generic all-step bridge is added by `L2SimBridge` below);
  flat half still loops by `jmp` (toy machine has no halt); no compiled flat/tree
  correspondence; legacy `valid_sound_to_no_stack_fault` premise (`InToy`) remains
  uninhabited (the `InToyR` port is in `L2SimValidR`/`L2SimValidRLeaf` below).

### `ResKModel.antt` (14 declarations, new module, 2026-12-26, `ff924d5`; report [`research/reskmodel-2026-12-26.md`](research/reskmodel-2026-12-26.md))

- `K_unit` (`ensures = λ _ _. Unit {0}`), `k_unit_KZeroOK : KZeroOK K_unit`;
  `leaf_keep_tables_R_model : Keep_BR PortNilArgs leafProgramT port_zero_w K_toy 64`;
  `has_res_K_model` (arbitrary-`K` `has_res_K` at `⦃R = modelR⦄ modelT`);
  `HasResR_unit_model`, `leaf_keep_unit_model`, `leaf_keep_tables_unit_model`,
  `has_resR_toy_model`, `pu_keep_R_model : (B : ℕ) → Keep_BR OneU8 puProgram pu_zero_w
  K_toy B`, `puHasRes_model : (B : ℕ) → HasResR ⦃R = modelR⦄ modelT OneU8 puProgram
  pu_zero_w puBody K_toy B`; the four `modelT` threshold negatives `no_P0_at_64_model`,
  `no_P1_at_111_model`, `no_P2_at_96_model`, `no_P3_at_103_model`.
- Visibility-only `pub` marks: `ResK` (`KZeroOK`, `k_toy_KZeroOK`, `resproof_ignore_K`,
  `has_res_K`, `HasResR_K`, `has_res_HasRes_K`), `P03Concrete` (`puBody`, `OneU8`,
  `puProgram`, `puInToy`, `pu_zero_w`), `Toy` (`no_P0_at_64`, `no_P1_at_111`,
  `no_P2_at_96`, `no_P3_at_103`).
- Limits: concrete-model corollaries; P0–P3 threshold realizations unachieved (P0 blocked
  by `p0_not_intoy_nil`; P1–P3 blockers unchanged); `KZeroOK` sufficient, not necessary.

### `ResKReplay.antt` (5 declarations, new module, 2026-12-26, `ff924d5`; report [`research/reskreplay-2026-12-26.md`](research/reskreplay-2026-12-26.md))

- `Keep_BE_R_old` (old-step `Keep_BE` shape for arbitrary claims), `has_res_old_BE_K`,
  `has_res_K_old_BE`, `replay_has_res_K_R` (generic `FairMIR` replay for arbitrary `K`
  under `KZeroOK K`), `replay_has_res_fair_K_R` (fair variant with `IsFair (may_block it)
  (runOfR T r)`).
- Visibility-only `pub` marks in `ResK` and `PortR2` (`toy_run_inv_R`, `may_block_toy_R`).
- Limits: old-step `RunBE` only; `Keep_BE_R` over arbitrary `RunBE` remains false as in
  `PortR2`; no concrete leaf instantiation in this module (`ResKLeaf` adds it for `K_unit`);
  `KZeroOK` remains sufficient, not claimed necessary; unrestricted arbitrary-`K` `HasResR`
  at the leaf stays refuted by `hasresR_leaf_K_bad_false`.

### `ResKLeaf.antt` (1 declaration, new module, 2026-12-26, `ff924d5`; report [`research/reskleaf-2026-12-26.md`](research/reskleaf-2026-12-26.md))

- `lcLeafReplay_unit : (it : Assumptions) → (rB : RunBE leafProgram toy_w 64 inv0) ×
  Runs_BE ... × NoStackFaultBE rB × NoStackAbortBE rB × EndsAsK_E K_unit rB ×
  EndsTotalE K_unit rB`, via `replay_has_res_fair_K_R` at `⦃R = modelR⦄ modelT` with
  `leafInToyC`, `k_unit_KZeroOK`, `resproof_ignore_K` of `leafResProofNil`, `lcMirRun`,
  `st0`, `lcStartsB`, `lcMirNoStackExhaust`, `lcFairRun`, `leafRequiresR`.
- Visibility-only `pub` marks in `LeafClose` (`lcMirRun`, `lcMirNoStackExhaust`,
  `lcStartsB`, `lcFairRun`).
- Limits: `K_unit` only; no fair-replay result for arbitrary MIR programs beyond the leaf.

### `L2SimBridge.antt` (5 declarations, new module, 2026-12-26, `ff924d5`; report [`research/l2sim-generic-2026-12-26.md`](research/l2sim-generic-2026-12-26.md))

- `FlatCallBudget` / `FlatCallBudgetIndirect` (named flat-side call-budget guards
  `used + cert.φ g ≤ B` at every live direct/indirect call site of a `ToyRun`),
  `brMirCallsStep` (canonical scheduled `ThreadStep.calls` move), and
  `flat_run_call_fits` / `flat_run_indirect_call_fits`: generic all-step, all-time bridge
  from `Valid` + `PhiAgree` + the named flat guard to `CallFitsState w B (live st world)
  (brMirCallsStep ...) × NotStackExhaustStep (...)` for arbitrary `ToyRun`, with explicit
  side premises `st.used ≡ used` and `callee.id ≡ g`.
- Limits: the flat guard is a hypothesis, not derived from `Valid + PhiAgree` (run-based
  guard-derivation routes — 26-declaration direct step-case module and 16-declaration
  `L2SimGuard` — hit the 18 GiB cap and were reverted); conclusion is about canonical
  `brMirCallsStep`, not the actual step of an arbitrary `RunB`; no all-time `CallFitsRun`,
  no replay discharge, no compiled flat/tree correspondence; `Valid` carried but unused in
  the arithmetic. `brMirCallsStep` is made visibility-only `pub` at `ca72f75` (`abbrev` →
  `abbrev pub`; 5 declarations unchanged) so `L2SimBudget` can use it.
- `ca72f75` `pub` mark: `brMirCallsStep` (`abbrev pub brMirCallsStep`).

### `L2SimBudget.antt` (2 declarations, new module, 2026-12-27, `ca72f75`; report [`research/l2sim3-2026-12-27.md`](research/l2sim3-2026-12-27.md))

- `callFitsState_brMirCallsStep` (`abbrev pub`): `{p : Program} {w : FunctionId → ℕ} {B : ℕ} →
  (st : StackThread) (world : World) (callee : Callee) (args : List Value) (result : Concrete) →
  (next : Caller) (callers : List Caller) (awake : is_asleep world zero ≡ false) →
  st.used + w callee.id ≤ B → CallFitsState w B (live st world) (brMirCallsStep p world callee args
  result next callers awake) × NotStackExhaustStep (brMirCallsStep p world callee args result next
  callers awake)`; proof `(le, tt)`: the canonical scheduled call step's `CallFitsState` reduces
  definitionally to the `w`-budget `le`, complementing `Replay.call_over_budget_rejected`.
- `runB_step_match` (`abbrev pub`, inside `mod _ ⦃R : Resources⦄ (T : Table ℕ) where`, so section
  args `⦃R⦄ (T)`): `{p : Program} {w : FunctionId → ℕ} {code : CodeTable} {B : ℕ} {inv :
  Invocation} → (henter : (callee : Callee) (args : List Value) (result : Concrete) → enter p
  (call callee args result) ≡ code callee.id args) → (r : RunB p w B inv) → (t : ℕ) → (ms :
  MatchState T w code B (r.state t)) → MatchPossible T w code B (r.state t) ms → MatchPossible T w
  code B (r.state (suc t)) (stepB_match_enter T {p = p} henter (r.step t) ms)`; proof
  `StepBMatchPossible T {p = p} {w = w} henter (r.step t) ms hp` — single-step `RunB`
  correspondence to `StepBMatchPossible`.
- `Lib.antt` adds `pub mod L2SimBudget` between `pub mod L2SimBridge` and `pub mod L2SimHalting`
  (40 `pub mod` exports + `Lib` = 41 modules). `Lib` 0 declarations; no other file edited.
- Limits: runB-level `CallFitsState`/`StepB` correspondence and `CallFitsRun` not built (`StepB`
  has a stutter constructor with no MIR step; projecting a `StackStep` to a MIR step needs the
  still-private `StackMachine.project_step`, which transports its result along erasure equalities
  of `StackState`); general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun`,
  replay discharge and compiled flat/tree simulation remain open. Failed routes at the 18 GiB cap:
  `cdStepLeLive` (15 clauses, `memory allocation of 1408 bytes failed`, peak 18432.0 MB),
  `cdStepLe`/`cdMoveLe` (14 clauses) and the 8-declaration helper subset (`memory allocation of
  45056 bytes failed`, 18431.5 MB), `flatCallBudget_callRun` (`memory allocation of 22528 bytes
  failed`, 18431.6 MB), `flatCallBudget_of_succ` with `Check` pub marks (`memory allocation of
  22528 bytes failed`, 18431.5 MB).

### `L2SimValidR.antt` (1 declaration, new module, 2026-12-26, `ff924d5`; report [`research/l2sim-generic-2026-12-26.md`](research/l2sim-generic-2026-12-26.md))

- `valid_sound_to_no_stack_fault_R`: legacy B4 statement shape with `InToy` replaced by
  `InToyR p code Admitted`, `ResProof` over `Admitted`, `RequiresToyR`, and the tree-level
  no-fault conjunct from `PortR.keep_no_faults`; first component `((t) → ToyFaulted
  (rT.state t) → ⊥) → NoStackFault rB`, second `NoStackFault rB × NoStackAbort rB`.
- Limits: legacy `L2Sim.valid_sound_to_no_stack_fault` and `Toy.InToy` remain untouched and
  vacuous; flat half of `l2simHalting` still loops.

### `L2SimValidRLeaf.antt` (1 declaration, new module, 2026-12-26, `ff924d5`; report [`research/l2sim-generic-2026-12-26.md`](research/l2sim-generic-2026-12-26.md))

- `leaf_valid_sound_to_no_stack_fault_R : (((t : ℕ) → ToyFaulted (callRun.state t) → ⊥) →
  NoStackFault leafRun) × (NoStackFault leafRun × NoStackAbort leafRun)`: concrete leaf
  instance of the B4 port at `leafProgram`/`leafBodyC`/`NilArgsC`/`leafInToyC`/
  `leafResProofNil T`/`leafRun`/`leafRun`/`callRun`/`validCall`/`phiAgreeCall`/
  `l2simHalting`/`inv0`/`leafRequiresR`.
- Limits: leaf instance only.

### `TableWitness.antt` (18 declarations, new module, 2026-12-26, `d29e743`; report [`research/table-witness-2026-12-26.md`](research/table-witness-2026-12-26.md))

- `twPlacement : Placement x86_64`; `twStarts : Starts_B leafProgramT inv0 (live st0 worldEmpty)`;
  `twCall`/`twTablesSt : StackThread` (current node `op (inl (reserve for_tables)) (λ _. ret0)`);
  `twRootEnter`/`twTablesRoot` transport the entry root to `tablesLayerR ret0`;
  `twStep0` (root call), `twStep1` (`for_frame` reserve), `twStep2 : StackStep leafProgramT
  port_zero_w 64 (live twTablesSt worldEmpty) (StackState.halted (aborted table_overflow) [])`
  (`table_exhausts` with `runs_out twTablesSt.thread ≡ some table_overflow` by `refl`);
  `twState`/`twRunStep`/`twRun : RunB leafProgramT port_zero_w 64 inv0`/`twFair`/`twRuns :
  Runs_B leafProgramT port_zero_w 64 inv0 twRun`/`twEnds : Ends twRun (aborted table_overflow)
  []` (time 3; time 2 takes actual `twStep2`; stutters after).
- `twAbortTag`/`twOutcomeAbortTag`/`twEndClause : {K : Claim {0,0}} {trace : List Event} → ¬
  (aborted table_overflow ≡ aborted stack_overflow) × ∥ MayEndAs K (aborted table_overflow)
  trace ∥₁` (local equivalent because `ResK.ending_clause_tableK`/`may_end_as_tableK` are
  private). Meaning: concrete non-vacuous witness that `table_exhausts` is inhabited/reachable.
- Limits: only the `leafProgramT` concrete witness; generic table-overflow
  inevitability/refutation not claimed; `ResK` private ending lemmas local; no `Keep_BR` /
  Theorem1 statement changed.

### Still not checked / open in the toy

- Soundness/porting: `HasRes`/`Keep_BR` for arbitrary `K`: `ResK.antt` (43, `90bc832`)
  proves them for every claim with `KZeroOK K` (`has_res_K`/`HasResR_K`/`has_res_HasRes_K`),
  and `hasresR_leaf_K_bad_false` refutes unrestricted arbitrary-K `HasResR` at the leaf;
  `ResKModel` (14) adds `K_unit`/`K_toy` model instances and four `modelT` threshold
  negatives, `ResKReplay` (5) adds old-step `Keep_BE_R_old` and arbitrary-`K`
  `replay_has_res_K_R`/`replay_has_res_fair_K_R` (old-step `RunBE` only; arbitrary
  `Keep_BE_R` remains false), and `ResKLeaf` (1) adds `lcLeafReplay_unit` for `K_unit`;
  `K_toy` remains closed over `InToyR` in `PortR.antt`; `LeafClose.antt` (80, commit `8f8487a`)
  closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual` via `LcReach`/`lcStepReach`/
  `lcStepsReach`/`lcStartEq`/`lcNoAbortKind`/`lcNoAbortAt`), refutes the universal
  `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/
  `lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake`), supplies concrete
  leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`,
  and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`
  (no remaining hypotheses beyond `R`, `T`, `it`); `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R`
  stay unclosed (universal fields false over arbitrary `Exec`); `hseq : SequentialSubset p`,
  `L3ModelL3R` and `HypToyL3R` in `theorem1_l3_toy_R` remain open for arbitrary programs, while
  at the leaf `L3Closure.antt` (52 at `f529373`; 49 at commit `aaabd75`; adds `l3cMeetsClaim_gen` + projections) refutes `HypToyL3R`/`HypL3R`
  (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`) and `L3ModelL3R`
  (`l3cNotL3ModelL3R` via `l3cErunAbort`), inhabits `LeafHypPointed`/`T1CoreR`
  (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`; universal
  refuted `l3cNotUniversalSequential`) and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec`
  (`l3cMeetsClaim`), supplies returned-run-restricted `L3ModelL3R`/legacy witnesses
  (`l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`) and re-exports
  `l3cLeafConcl` (`l3cTheorem1_leaf_from_L3m_only`/`l3cTheorem1_l3_toy_R_leaf`/
  `l3cLeafFromL3_empty`); unrestricted legacy `L3ModelL3` at the leaf is not refuted (needs
  `Runs_B`-uninhabited for singleton `ToyArgs`); legacy
  `InToy` proved uninhabited (`intoy_uninhabited`), legacy `Replay`/`KeepBE`/`Theorem1*` still
  take legacy `InToy` while `PortR2.antt` supplies the `InToyR` versions; old `codeP0`–`codeP3`
  have no concrete `InToyR` inhabitants (`P03Concrete.antt` 83, commit `4c6d887`, proves P0
  blocked by `p0_no_codeP0`/`p0_not_intoy_nil`, documents P1–P3 blockers — handled-call
  continuation, P2 recursion calls, P1 state-dependent `loop3`, P3 `choose (fin 1)` not
  MIR-producible — and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with
  `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold realizations
  for concrete programs remain unachieved);
  `Keep_BE`/`HasRes` over the extended `StepBE` repertoire without run hypotheses for legacy
  modules (unrestricted `Keep_BE` false: `keep_BE_false`; `Vacuity.keepBE_leaf_false` for
  `leafProgram` without `InToy`; `keep_BE_R_false` for `Keep_BE_R`); the old-only bridge still
  needs its premise; `NotStackExhaustStep` is not derivable from `InToy`/`ToyCode` alone;
  executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`); the original `L2Sim`
  inhabitant is degenerate (`l2simCall`: constant `callR`, pure-stutter `stutterRun`, no
  `Starts_B`/`Runs_B`/`FairB`), while `L2SimHalting.antt` (17, `394d91a`) adds the
  non-degenerate halting `l2simHalting` over `leafRun`/`callRun` (phase-changing `simEqR`,
  `Runs_B`, all 8 fields), `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits`
  and `haltingClosure`; `L2SimBridge` (5) supplies the generic all-step bridge
  `flat_run_call_fits`/`flat_run_indirect_call_fits` under the explicit `FlatCallBudget`/
  `FlatCallBudgetIndirect` guards (guard derivation from a run reverted at the 18 GiB cap;
  canonical `brMirCallsStep` only), and `L2SimValidR`/`L2SimValidRLeaf` give the `InToyR` B4
  port and its concrete leaf instance; compiled flat/tree simulation remains
  open; the `valid_sound` → `Keep_B` link; fairness/goal transfer from `project_run`'s local `ErasedRun` into
  `Keep_B`/`RattleMachine.Fairness.Run`/`Terminates` (trusted `IsFair → FairMIR → FairBE` and
  per-run `Keep_BE` clauses are proved, including the `InToyR` versions in `PortR2`); generic
  `Res` rules over `Rule.Logic`/`Leading`/`Measure`; the full restricted Theorem 1 proof beyond
  its named hypotheses (`theorem1_l3_toy`/`theorem1_leaf_toy` and the `R` versions
  `theorem1_l3_toy_R`/`theorem1_leaf_toy_R_core`/`theorem1_leaf_toy_R`/`theorem1_leaf_toy_R_closed`;
  `Vacuity` proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty; `ConcreteT1`/`PortR2`/`LeafClose`
  give concrete leaf instances of `Exec`/`Handshake_code`/`IsBuiltFrom_φ`/`SequentialSubset`/
  `RunOf`/`MIRRun`/`FairMIR`/`IsFair`/`Starts_B`, `P03Concrete` gives the concrete
  non-empty-argument `InToyR` inhabitant `puInToy` with `puResProof`/`pu_keep_R`/`puHasRes`,
  and `Vacuity`
  of `Exec`/`Handshake_code`/`Handshake_ok`/`TableAgree`/`IsBuiltFrom_φ`/`Requires`/`Side`/
  `EnvLedger`/`FairNonKilled`/`ResidualLedger`/`ManifestNoResidual`; `NoResidualAbort` is closed
  at the leaf (`lcLeafNoResidual`), `MeetsClaim_φ` is inhabited at the leaf by
  `L3Closure.l3cMeetsClaim`, and returned-run `L3Model` witnesses are supplied by
  `L3Closure.l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`; general `L3Model` remains unknown
  (`L3ModelL3R` refuted at the leaf; unrestricted legacy `L3ModelL3` at the leaf not refuted)).
- Other open items: `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs
  the concrete semantic `Resources`/`Table` model instance for `Allow` (`modelR`/`modelT` from
  trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`, `allowModel`/
  `allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32 moves,
  `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`,
  `leaf_keep_R_model`, `has_res_model`), closing the audit residual "no semantic
  `Resources`/`Table` model instance"; `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`) adds concrete carrier
  `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, credit `AllowCredit_calls`/
  `AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and the `Saved`/`CtxPossible`
  split/rejoin invariant, proving the possibility-level stack-credit link from `Allow modelT
  n` to `StackThread.used`/`B`; still open: cell-level iff/countermodel for the old restore
  (blocked: `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma
  in `research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier
  state `g`) threading (`StepMatchPossible` and `StepBMatchPossible` are proved in
  `H1StepMatch.antt` 9, and model-level `AllowSoundSt` is threaded through live-to-live
  steps by `H1StepSound.antt` 2; call/return semantics `CtxPossible_call`/
  `CtxPossible_return`); universal P2 at
  8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); (the pile/split/rejoin and consumed
  `spend` are merged); `Valid.probe`/`ProbeOK` policy
  split; `allocate_stack`/`find_thread_local` per-call charges; other N1 mutations (wrong
  per-PC offset, missing return offset); separate `≤` subtraction guards (strict wording
  caveat); `To`/`Goes`-style `Valid` formulation; `Term.antt`'s old `RootFuel` unused;
  `table_exhausts` classified as `aborted table_overflow` with a concrete `leafProgramT`
  witness (`TableWitness` 18: `twStep2`, `twRun`/`twRuns`/`twEnds`, `twEndClause`), generic
  table-overflow obligations open.
- Statement/artifacts: `IsBuiltFrom_φ`, `TableAgree`, `Side`, `Handshake_code`,
  `Handshake_ok`, `NoResidualAbort` are records in `L3.antt`; `ConcreteT1`/`Vacuity`/`PortR2`
  give concrete leaf instances of `Exec`/`Handshake_code`/`Handshake_ok`/`TableAgree`/
  `IsBuiltFrom_φ`/`Requires`/`Side`/`EnvLedger`/`FairNonKilled`/`ResidualLedger`/
  `ManifestNoResidual`; `LeafClose`/`L3Closure` supply the leaf `NoResidualAbort`, the
  `MeetsClaim_φ` leaf inhabitant (`l3cMeetsClaim`), `LeafHypPointed`/`T1CoreR` and
  returned-run-restricted `L3Model` witnesses, `P03Concrete` supplies the concrete
  non-empty-argument `InToyR` inhabitant `puInToy` (`puRequires`/`puResProof`/`pu_keep_R` for
  all `B`/`puHasRes`) while proving old `codeP0`–`codeP3` blocked, and general
  `MeetsClaim_φ`/`L3Model` have no
  inhabitant and `L3ModelL3R` is refuted at the leaf (`l3cNotL3ModelL3R`);
  real proved checker/analyzer (only a Python 3 stdlib `rq1-stack-cert/1` prototype at
  `prototype/cert-checker/`, **838/838 tests, no skips**, round 10 + red-team round 10 + red-team round 10b + red-team round 10c + red-team round 10d integrated (2026-12-30: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9; red-team round 10b: xchg r64 provenance swap; transformed slot loads/stores not raw pointer spills via `raw_mov`; P3 probe drop on `lea rsp,[rbp+disp]`; rbp spill/push-pop/XMM/cmov laundering taint (+15 `tests/test_redteam_round10b.py`); red-team round 10c: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation (+18 `tests/test_redteam_round10c.py`); red-team round 10d: 8 finding groups fixed — ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched mov rsp,reg restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance (+32 `tests/test_redteam_round10d.py`, 3 stale expectations updated in `tests/test_pointer_arith.py`, `tests/test_lea_access_and_crossbase.py`, `tests/test_leave_ripmem.py`)), hardened 2026-12-26 plus the
  2026-12-29 round 7 (constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32; real-ELF
  RELRO/dynamic/symbol shapes +38; hardening folded const-index restore + component-wise rbp
  widening + manifest/CODES audit +30; E7 prep Linux script + `backend_forms_pie` fixture +9),
  the 2026-12-27 round 6
  (sound intra-block constant propagation, 32 new tests in `tests/test_index_constprop.py`:
  decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov
  copies (`89`/`8B` w=4/8), same-reg xor/sub zero idiom (`28`/`29`/`30`/`31` mod=3 dest==src),
  add/sub imm (`81`/`83`, accumulator `05`/`2D`), inc/dec reg (`FF /0 /1`), shl/shr imm8
  (`C1 /4 /5`) and by-1 (`D1 /4 /5`) w=4/8 only; `checker.py` single `_const_result` shared
  helper before the `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned
  64-bit; 32-bit zero-extend; overflow/underflow/wrap and out-of-width shifts unknown);
  `analyzer.py` docstring-only; 3 stale no-propagation expectations in
  `tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no
  fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256
  `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register
  except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking
  unknown, no-base SIB never stack-folded, folded spilled-slot restores `unsupported_dynamic`)
  and the round 5 (8 new tests: 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in
  `tests/test_tooling.py`; 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended
  const-index folds pinned, high-bit zero-extension store rejects, REX.W `C7 -1` disp -24/depth
  56/bound 64, partial/copy writes kill and reject `indexed_stack_access`, no-base SIB
  constant/no-provenance index stays ordinary non-stack with escape tracking preserved while
  provenance index still rejects `indexed_stack_access`, checker.py docstring-only; fixture 12
  certified functions mir 0..11 (`const_index_fold` @0x1640 phi 80) + probes mir 12..18
  (`killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), `tests/test_hardening_round3.py` manifest ids 0..11) and
  the round 4 constant-index folding (36 tests in `tests/test_index_constfold.py`: `Instr.const_imm` for
  full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in
  `_resolve_lea_accesses` with kill/clear rules, `_s64`-reduced folding of `c*scale` into
  exact stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and
  analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects
  `indexed_stack_access`; limits: full-width immediate movs only per straight-line segment, no
  copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot restores
  `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets) and the
  round 3 hardening (13 tests in `tests/test_hardening_round3.py`: fixed-seed deterministic differential
  on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check
  determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent
  conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases,
  30 random large negative-disp samples, above-entry store and red-zone-with-call rejects;
  CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte
  determinism across two emits for both policies and single-byte raw tamper detection for
  cert/manifest/ELF; `certcheck/` untouched, no bugs found), the 2026-12-27 round 2
  (P2 window transient call dip, `0F AE E8/F0/F8` fences + `0F AE /7` clflush, 11-function ELF
  fixture + probes mir 11..16, 22 tests in `tests/test_forms_round2.py`) and the 2026-12-27
  widening/forms round: bounded threshold widening `WIDEN_AFTER = 64` ladder to `MAX_PHI`,
  per-component snapping, phase-2 post-fixpoint unchanged; `shld`/`shrd` `0F A4/A5/AC/AD`,
  `movbe` `0F 38 F0/F1`, `crc32` `F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`; indexed operand
  metadata `index_reg`/`scale`/`sib_base_reg` with `base_reg`/`mem_kind` shape preserved;
  shared-resolver reject codes `indexed_stack_access`/`stack_ptr_escape` (52 codes);
  `enter`/`ret imm16` still `unsupported_instr` with exact reasons; Rattle end-to-end
  fixtures; 45 new tests in `tests/test_widen_and_forms.py`; `tests/test_certcheck.py`
  unchanged); 2026-12-27 tooling round:
  `certcheck/tooling.py` strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring,
  `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar
  with `parse_manifest_bytes`/`verify_manifest_bytes`, `certcheck/emit_cli.py`
  `emit|verify|verify-manifest`, 20 new tests in `tests/test_tooling.py`, deterministic
  byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`
  (16384 B, sha256 `48819adf...`; 12 certified functions mir 0..11 + probes mir 12..18, text
  span 0x800, plan `bc978e60...`; 12 remaining
  real-Rattle-ELF rejection points in `tests/fixtures_elf/README.md`), decoder forms, P2 window in
  claim/explicit, dynamic-edge tests, synthesized realistic ELF fixtures, Rattle frame shape
  with `LeaStackAddr`/non-VEX `movaps`/above-entry callee-saved frame saves protecting
  return slot `[0,8)`/matched `mov rsp,reg` restores/analyzer rbp intervals, analyzer
  intra-function jump-table CFG edges for resolved `jmp [rip+slot]` read-only slots,
  explicit probe witnesses for matched restore drops >= 4096, 64-bit `mov GPR,rsp` copy
  origins, spilled stack-pointer restore provenance with exact static rsp drift, targeted rbp
  fallbacks, cross-base spilled restore slots canonicalized via the tracked in-block rbp-rsp
  gap and exact static rsp drift, `LeaStackAddr`-derived stack access resolution ([reg+k]
  accesses mapped to stack depth with rsp drift tracking; overwrite/branch/call/rbp-write
  ends provenance; rbp Top rejects fp_unknown except via the tracked in-block rbp-rsp gap
  fallback for rbp-based `LeaStackAddr` accesses/direct rbp `StackOp`s/call-jmp `[rbp+disp]`/
  probe touches/matched restores/rbp-slot spilled origins with P2 window delta `-(gap + disp)`;
  unmatched rbp Top still `fp_unknown`), 64-bit `mov GPR,rbp` copy origins, provenance-preserving
  pointer arithmetic (exact 64-bit add/sub reg,imm incl. accumulator 05/2D, lea reg,[reg+k],
  inc/dec, pure 64-bit mov reg,reg copies) feeding accesses, matched restores and spilled-slot
  origins, decoder neutral integer codegen forms (xchg accumulator 90–97, cbw/cwde/cdqe,
  cwd/cdq/cqo, lahf, wait, endbr64, multi-byte nop), explicit `Leave` for C9 (transfer
  `rsp := rbp; pop rbp`, depth `rbp_depth - 8`, rbp Top, saved-rbp read bound `rbp_hi + 8`,
  rbp-Top gap fallback, non-singleton interval bounds, P2 window drop accounting, P3 explicit
  probe requirement/synthesis via `_leave_drop_amount`), RIP-relative/absolute non-branch
  memory metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`, Neutral with
  width/read/write/dest/store; branch RIP handling unchanged), and push r/m64 memory / pop
  r/m64 register-memory forms with stack bounds, red-zone, `fp_unknown` gap fallback and
  spilled-restore matcher abort on memory pop; remaining `enter` (C8) and `ret imm16` rejected,
  privileged/runtime forms rejected, indexed stack-derived accesses rejected
  `indexed_stack_access`, post-escape non-stack reads rejected `stack_ptr_escape`
  (straight-line-segment scoped; non-indexed `push qword [reg]` through provenance still
  Neutral; storing rsp/rbp itself is not escape), non-exact/unknown pointer arithmetic,
  drift through unknown writes, no proved x86 checker, not
  the proved checker); runtime code (source-level private edits only in
  `D:\rq1-work\runtime-handshake`, `D:\rq1-work\work-runtime` and fresh
  `D:\rq1-work\work-runtime2` with the full 33-file patch + 5 comment markers; unbuilt,
  **do not merge yet**; see `research/runtime-integration-2026-12-26.md`); `RuntimeConfig` fields in the main tree; the
  P3.5 manifest generator (only a Python prototype at `prototype/manifest/`); the evaluation
  harness (only a dry-run harness at `prototype/eval/`: 125 rows, 69 pass, 0 fail, 56 blocked;
  not paper results; no `antt` run); the `artifact/` package skeleton (refreshed to 1915/41
  in the 2026-12-30 twenty-fifth pass (`M1-toy-partial-1915`, 1915 declarations / 41 modules including
  `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18,
  `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1,
  `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and
  `L2SimHalting` 17; zero warnings, peak 18431.2 MB, 838 cert tests, 282 checksum entries now
  including `docs-806`, `sw-lemmas3` and `redteam-round10d`; 283 after `docs-838`, `RESULT: PASS`); earlier 2026-12-30 twentieth pass 1915/41, 708 cert tests, 265 checksum entries; earlier 2026-12-29 nineteenth pass 1906/41, 263 checksum entries,
  peak 18431.5 MB; earlier 2026-12-27 sixteenth pass 1887/41, 424 cert tests,
  227 checksum entries; earlier 2026-12-27 fifteenth pass 392 cert tests,
  224 checksum entries; earlier 2026-12-27 fourteenth pass 384 cert tests,
  222 checksum entries; earlier 2026-12-27 thirteenth pass 348 cert tests,
  218 checksum entries; earlier 2026-12-27
  twelfth pass 1885/40 (335 cert tests, 213 entries); earlier 2026-12-27
  tenth pass 1876/40 (313 cert tests, 209 entries); earlier 2026-12-27
  ninth pass 1851/39 (268 cert tests, 204 entries); earlier: 1851/39 eighth pass (248
  cert tests, 193 entries), seventh pass (218
  cert tests, 190 entries), sixth pass (195
  cert tests, 187 entries), 1833/38 third/fourth passes (175/178
  entries), 1806/32 second pass (160 entries), 1803/31 first pass (157 entries), 1735/28 in
  `a7efc79` (145 entries), 1701/27 in `5e22a45` (141 entries), 1694/27 in `9d71b1f` (139
  entries), 1545/24 in `a43e8fd` (129 entries)).

---

## Round-3 merge history (2026-12-24, commit `5d4a10b`)

All previously checked drafts are now in the main library; `research/drafts/` keeps only the
historical isolated-check snapshots for provenance. Reports:
[`research/merge-round3-2026-12-24.md`](research/merge-round3-2026-12-24.md),
[`termination-endings-draft-2026-12-23.md`](research/termination-endings-draft-2026-12-23.md),
[`theorem1-witness-draft-2026-12-23.md`](research/theorem1-witness-draft-2026-12-23.md),
[`allow-h1-design-2026-12-23.md`](research/allow-h1-design-2026-12-23.md),
[`l2-probe-valid-sound-2026-12-23.md`](research/l2-probe-valid-sound-2026-12-23.md).

| Layer | Pre-merge isolated check | Merged module(s) | Declarations now |
|---|---|---|---:|
| `Term.antt` | 70; isolated 349 (279 + 70; 7 modules) | `Term.antt` (70) + visibility-only `pub` additions in `Toy.antt` | 70 |
| `Witness.antt` + `Theorem1.antt` | 57 + 13; isolated 349 (279 + 57 + 13; 8 modules) | `Witness.antt` (57), `Theorem1.antt` (13) + remaining `pub` additions in `Toy.antt` | 70 |
| `Allow.antt` (pile) + split/rejoin | 221 on round-1 tree (Allow.antt 3; historical) | `Allow.antt` 2 → 6 (`Allow`, `drop_cells`, `allow_spend`, `Top`, `allow_split`, `allow_rejoin`); `ResJudge.antt` `d_call.spend` split form; `Toy.antt` `ResCtx` split/rejoin and `step_match_enter` consumption | +4 in Allow; ResJudge stays 4; Toy changes within 124 |
| L2 additions | 313 isolated (Check +30, Toy +4) | `Check.antt` 81 → 111 (+30); `Toy.antt` +4 bridge declarations | +34 |
| **Round-3 library** | — | 9 modules, 180 dependency modules | **457** |

Per-module at round 3: Allow 6, Check 111, Lib 0, ResJudge 4, StackMachine 72, Toy 124,
Term 70, Theorem1 13, Witness 57 (sum 457). Related non-library artifacts: `prototype/budget/`
(Python stdlib prototype, 27/27 tests pass; not a P0 implementation), `witnesses/` (four
candidate witness sources + README, surface-syntax only; never compiled/proved/run; no
`rattle` binary), `research/runtime-handshake-impl-2026-12-23.md` (source-level edits in
`D:\rq1-work\runtime-handshake`, unbuilt/unproved; runtime proof scripts stale) and
`research/runtime-fixes-2026-12-24.md` (fixed copy `D:\rq1-work\work-runtime`, unbuilt; needs
re-proof/regeneration),
`research/references-2026-12-23.bib` (81 entries), and the design memos
`research/certificate-checker-design-2026-12-23.md`,
`research/no-residual-abort-design-2026-12-23.md`,
`research/esig-probing-memo-2026-12-23.md`.

## Post-round-3 additions (2026-12-24)

| Module | Commit | Declarations | Total | Report |
|---|---|---:|---:|---|
| `L3.antt` | `7dc9e27` | 50 | 507 | [`research/l3-2026-12-24.md`](research/l3-2026-12-24.md) |
| `L2Sim.antt` | `98f051d` | 54 | 561 | [`research/l2sim-2026-12-24.md`](research/l2sim-2026-12-24.md) |
| `Replay.antt` | `0409a1e` | 79 | 640 | [`research/replay-2026-12-24.md`](research/replay-2026-12-24.md) |
| `HasRes.antt` | `97877a3` | 89 | 729 | [`research/hasres-2026-12-24.md`](research/hasres-2026-12-24.md) |
| `Theorem1.antt` | `ba8b7c2` | 16 (was 13) | 732 | [`research/thm1-wire-2026-12-24.md`](research/thm1-wire-2026-12-24.md) |
| `Theorem1Closed.antt` | `ba8b7c2` | 14 | 746 | [`research/thm1-wire-2026-12-24.md`](research/thm1-wire-2026-12-24.md) |
| `Theorem1L3.antt` | `ba8b7c2` | 7 | 753 | [`research/thm1-wire-2026-12-24.md`](research/thm1-wire-2026-12-24.md) |
| `ToyProgram.antt` | `9e0d50b` | 35 | 788 | [`research/l2sim-inhabit-2026-12-24.md`](research/l2sim-inhabit-2026-12-24.md) |
| `L2SimInhabit.antt` | `9e0d50b` | 47 | 835 | [`research/l2sim-inhabit-2026-12-24.md`](research/l2sim-inhabit-2026-12-24.md) |
| `InToyFix.antt` | `503de89` | 60 | 895 | [`research/intoy-fix-2026-12-24.md`](research/intoy-fix-2026-12-24.md) |
| `KeepBE.antt` | `503de89` | 89 | 984 | [`research/keepbe-2026-12-24.md`](research/keepbe-2026-12-24.md) |
| `Replay.antt` | `503de89` | +6 (79 → 85) | 990 | [`research/keepbe-2026-12-24.md`](research/keepbe-2026-12-24.md) |
| `HasRes.antt` | `503de89` | +1 (89 → 90) | 991 | [`research/keepbe-2026-12-24.md`](research/keepbe-2026-12-24.md) |
| `Theorem1Closed.antt` | `503de89` | −2 (14 → 12) | 989 | [`research/keepbe-2026-12-24.md`](research/keepbe-2026-12-24.md) |
| `ConcreteT1.antt` | `ff8908f` | 87 | 1076 | [`research/concrete-t1-2026-12-24.md`](research/concrete-t1-2026-12-24.md) |
| `InToyFix.antt` | `a116825` | +2 (60 → 62) | 1078 | [`research/port-intoyr-2026-12-24.md`](research/port-intoyr-2026-12-24.md) |
| `PortR.antt` | `a116825` | 171 | 1249 | [`research/port-intoyr-2026-12-24.md`](research/port-intoyr-2026-12-24.md) |
| `Vacuity.antt` | `d75d952` | 92 | 1341 | [`research/vacuity-audit-2026-12-24.md`](research/vacuity-audit-2026-12-24.md) |
| `PortR2.antt` | `1f3068e` | 124 | 1465 | [`research/portr2-2026-12-24.md`](research/portr2-2026-12-24.md) |
| `LeafClose.antt` | `8f8487a` | 80 | 1545 | [`research/leaf-close-2026-12-24.md`](research/leaf-close-2026-12-24.md) |
| `ResourcesInst.antt` | `30e077f` | 17 | 1562 | [`research/resources-instance-2026-12-25.md`](research/resources-instance-2026-12-25.md) |
| `L3Closure.antt` | `aaabd75` | 49 | 1611 | [`research/l3model-2026-12-25.md`](research/l3model-2026-12-25.md) |
| `P03Concrete.antt` | `4c6d887` | 83 | 1694 | [`research/p03-intoyr-2026-12-25.md`](research/p03-intoyr-2026-12-25.md) |
| `ResourcesInst.antt` | `1270a29` | +7 (17 → 24) | 1701 | [`research/modelp-2026-12-25.md`](research/modelp-2026-12-25.md) |
| `H1Link.antt` | `76e1a9f` | 33 (new module) | 1734 | [`research/h1-link-2026-12-25.md`](research/h1-link-2026-12-25.md) |
| `ResourcesInst.antt` | `b3d0f13` | +1 (24 → 25) | 1735 | [`research/docs-1735-2026-12-25.md`](research/docs-1735-2026-12-25.md) |
| `ResK.antt` | `90bc832` | 43 (new module) | 1778 | [`research/arbk-2026-12-26.md`](research/arbk-2026-12-26.md) |
| `H1StepMatch.antt` + `L2SimHalting.antt` | `394d91a` | +8 +17 (new) | 1803 | [`research/proof-closures-2026-12-26.md`](research/proof-closures-2026-12-26.md) |
| `H1StepMatch.antt` | `fa9c8f9` | +1 (8 → 9: `StepBMatchPossible`) | 1805 | [`research/h1-step-sound-2026-12-26.md`](research/h1-step-sound-2026-12-26.md) |
| `H1StepSound.antt` | `fa9c8f9` | +2 (new module) | 1806 | [`research/h1-step-sound-2026-12-26.md`](research/h1-step-sound-2026-12-26.md) |
| `ResKModel.antt` | `ff924d5` | +14 (new module) | 1820 | [`research/reskmodel-2026-12-26.md`](research/reskmodel-2026-12-26.md) |
| `ResKReplay.antt` | `ff924d5` | +5 (new module) | 1825 | [`research/reskreplay-2026-12-26.md`](research/reskreplay-2026-12-26.md) |
| `ResKLeaf.antt` | `ff924d5` | +1 (new module) | 1826 | [`research/reskleaf-2026-12-26.md`](research/reskleaf-2026-12-26.md) |
| `L2SimBridge.antt` | `ff924d5` | +5 (new module) | 1831 | [`research/l2sim-generic-2026-12-26.md`](research/l2sim-generic-2026-12-26.md) |
| `L2SimValidR.antt` | `ff924d5` | +1 (new module) | 1832 | [`research/l2sim-generic-2026-12-26.md`](research/l2sim-generic-2026-12-26.md) |
| `L2SimValidRLeaf.antt` | `ff924d5` | +1 (new module) | 1833 | [`research/l2sim-generic-2026-12-26.md`](research/l2sim-generic-2026-12-26.md) |
| `TableWitness.antt` | `d29e743` | +18 (new module; `pub mod TableWitness` in `Lib.antt`) | 1851 | [`research/table-witness-2026-12-26.md`](research/table-witness-2026-12-26.md) |
| `LeafK.antt` | `07276ef` | +25 (new module; `pub mod LeafK` in `Lib.antt`; visibility-only `pub` marks in `ResK` 2 and `TableWitness` 5) | 1876 | [`research/leafk-2026-12-27.md`](research/leafk-2026-12-27.md) |
| `Term.antt`, `L3Closure.antt`, `H1Link.antt` | `f529373` | misc2 +9 (`Term` 70 → 75: `p2_fuel`/`p2_rec_fd`/`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`; `L3Closure` 49 → 52: `l3cMeetsClaim_gen`/`l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`; `H1Link` 33 → 34: `AllowSoundSt_used`; no new module; `Lib.antt` unchanged) | 1885 | [`research/misc2-2026-12-27.md`](research/misc2-2026-12-27.md) |
| `L2SimBudget.antt` | `ca72f75` | +2 (new module; `pub mod L2SimBudget` in `Lib.antt`, 40 exports + `Lib` = 41 modules; visibility-only `pub` on `L2SimBridge.brMirCallsStep`) | 1887 | [`research/l2sim3-2026-12-27.md`](research/l2sim3-2026-12-27.md) |
| 2026-12-29 batch | HEAD `393189d` | `L3Closure` +2 (52 → 54: `l3cMeetsClaim_gen_K`, `l3cMeetsClaim_always`), `LeafK` +1 (25 → 26: `theorem1_leaf_K_erun_ok`), `H1Link` +1 (34 → 35: `AllowSoundSt_of_credit`), `Term` visibility-only `pub` `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`, `P03Concrete` +13 (83 → 96 blocker package), `L2SimBridge` +1 (5 → 6: `flatCallBudget_of_succ`); visibility-only `pub` `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used`; `L2SimBudget.project_calls_callFits` reverted | 1906 | [`research/docs-1906-2026-12-29.md`](research/docs-1906-2026-12-29.md) |
| 2026-12-30 `sw-lemmas` batch | HEAD `942249a` | `L2SimBridge` +2 (6 → 8: `callFitsState_calls`, `callFitsState_calls_of_le`), `H1Link` +1 (36 → 37: `AllowSoundSt_credit`) → 1909; no `Lib.antt` change, no new module, no trusted edit | **1909** | [`research/sw-lemmas-2026-12-30.md`](research/sw-lemmas-2026-12-30.md), [`research/docs-1909-2026-12-30.md`](research/docs-1909-2026-12-30.md) |
| 2026-12-30 `sw-lemmas2` batch | HEAD `35842f9` | `H1Link` +1 (37 → 38: `AllowSoundSt_used_credit`), `H1StepSound` +2 (2 → 4: `stepMatch_AllowSoundSt_credit`, `stepBMatch_AllowSoundSt_credit`) → 1912; `L2SimBridge` stays 8; no `Lib.antt` change, no new module, no trusted edit | **1912** | [`research/sw-lemmas2-2026-12-30.md`](research/sw-lemmas2-2026-12-30.md) |
| 2026-12-30 `sw-lemmas3` batch | HEAD `942249a` (library) / `e54370b` (docs) | `H1Link` +1 (38 → 39: `AllowSoundSt_calls_credit`), `H1StepSound` +2 (4 → 6: `stepMatch_used_le`, `stepBMatch_used_le`) → 1915; `L2SimBridge` stays 8; no `Lib.antt` change, no new module, no trusted edit; peak 18431.2 MB at 18.0 GB cap | **1915** | [`research/sw-lemmas3-2026-12-30.md`](research/sw-lemmas3-2026-12-30.md) |
| 2026-12-30 cert-checker round 10 + red-team round 10 + round 10b + round 10c | HEAD `5838c3c` (docs-806) | library unchanged 1915/41; cert-checker +43 `tests/test_round10_decoder.py` + 22 `tests/test_redteam_round10.py` (9 soundness bug classes) + 15 `tests/test_redteam_round10b.py` (4 soundness bug classes) + 18 `tests/test_redteam_round10c.py` (4 soundness bug classes: xchg r64 with rbp provenance; rbp-relative slot taint; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest) → 806/806; eval refresh 806; artifact 280 checksums now (including docs-788 and redteam-round10c; 280 after docs-806) | **1915** | [`research/checker-round10-2026-12-30.md`](research/checker-round10-2026-12-30.md), [`research/redteam-round10-2026-12-30.md`](research/redteam-round10-2026-12-30.md), [`research/integrate4-round10-2026-12-30.md`](research/integrate4-round10-2026-12-30.md), [`research/redteam-round10b-2026-12-30.md`](research/redteam-round10b-2026-12-30.md), [`research/docs-788-2026-12-30.md`](research/docs-788-2026-12-30.md) |
| 2026-12-30 red-team round 10d | HEAD `e54370b` (docs-838) | library unchanged 1915/41; cert-checker +32 `tests/test_redteam_round10d.py` (8 finding groups fixed: ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched mov rsp,reg restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance; 3 stale expectations updated in `tests/test_pointer_arith.py`/`tests/test_lea_access_and_crossbase.py`/`tests/test_leave_ripmem.py`) → 838/838; eval refresh 838; artifact 282 checksums now (including docs-806, sw-lemmas3 and redteam-round10d; 283 after docs-838) | **1915** | [`research/redteam-round10d-2026-12-30.md`](research/redteam-round10d-2026-12-30.md), [`research/docs-838-2026-12-30.md`](research/docs-838-2026-12-30.md) |
| **Final library** | HEAD `e54370b` (library `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 on `0773c1c` docs on `393189d` on `2f972ab` on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605`) | — | **1915** | 41 modules, 229 dependency modules |

Per-module final: Allow 6, Check 111, ConcreteT1 87, H1Link 39, H1StepMatch 9, H1StepSound 6,
HasRes 90, InToyFix 62, KeepBE
89, L2Sim 54, L2SimBridge 8, L2SimBudget 2, L2SimHalting 17, L2SimInhabit 47, L2SimValidR 1, L2SimValidRLeaf 1,
L3 50, L3Closure 54, LeafClose 80, LeafK 26, Lib 0,
P03Concrete 96, PortR
171, PortR2 124, Replay 85, ResJudge 4, ResK 43, ResKLeaf 1, ResKModel 14, ResKReplay 5,
ResourcesInst 25, StackMachine 72, TableWitness 18, Term 75, Theorem1
16, Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92, Witness 57 (sum
1915; 41 modules, 229 dependency modules; verified at HEAD `e54370b` (library `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 on `0773c1c` docs on `393189d` on `2f972ab` trim, 0 warnings) on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605`,
2026-12-30; 0 warnings, peak 18431.2 MB at the 18.0 GB cap; no memory headroom recovered). The
`artifact/` package skeleton (commit `9cc291f`; report
[`research/artifact-2026-12-24.md`](research/artifact-2026-12-24.md)) is refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`); not the P3.5 build output). The manifest-generator prototype is at
[`prototype/manifest/`](prototype/manifest/) (`gen_manifest.py`, README, sample
log/manifest; Python stdlib; not the P3.5 output). The `rq1-stack-cert/1` checker prototype is
at [`prototype/cert-checker/`](prototype/cert-checker/) (Python 3 stdlib; canonical JSON,
ELF64 reader, x86-64 decoder subset, `V(E,C)` with corrected budget arithmetic
`reserve == 4112`/`E_rt >= 16`/`threshold = B_root + E_rt + E_sig`, interval post-fixpoint,
probe policies, 52 codes, reference analyzer for small fixtures; 838/838 tests pass, no
skips (round 10 + red-team round 10 + red-team round 10b + red-team round 10c + red-team round 10d: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9; red-team round 10b (+15 `tests/test_redteam_round10b.py`, 4 soundness bug classes fixed); red-team round 10c (+18 `tests/test_redteam_round10c.py`, 4 soundness bug classes fixed: xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation; red-team round 10d (+32 `tests/test_redteam_round10d.py`, 8 finding groups fixed)); 2026-12-29 round 7 + red-team + round 8: constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32,
real-ELF RELRO/dynamic/symbol shapes +38, hardening folded const-index restore +
component-wise rbp widening + manifest/CODES audit +30, red-team fixes +19+29, round 8 bitwise/not/neg/imul constprop + decoder forms + deterministic fuzz +22+21+10, E7 prep +9)
after the 2026-12-26 hardening, the 2026-12-27 tooling round, the 2026-12-27 round 6
(sound intra-block constant propagation, 32 new tests in `tests/test_index_constprop.py`:
decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov
copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single
`_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses`
(exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts
unknown); `analyzer.py` docstring-only; 3 stale no-propagation expectations in
`tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no
fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256
`48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register
except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking
unknown, no-base SIB never stack-folded, folded spilled-slot restores `unsupported_dynamic`),
the 2026-12-27 round 5
(8 new tests: 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in
`tests/test_tooling.py`; 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended
const-index folds pinned, no-base SIB constant/no-provenance index stays ordinary non-stack
with escape tracking preserved while provenance index still rejects `indexed_stack_access`,
checker.py docstring-only, fixture 12 certified functions mir 0..11 (`const_index_fold` phi 80)
+ probes mir 12..18 (`killed_const_index_probe` @0x1740), `tests/test_hardening_round3.py`
manifest ids 0..11; round-5 limits: constants only
from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero
propagation, no-base SIB never folded stack-relative, folded spilled-slot restores
`unsupported_dynamic`, TEXT_SPAN 0x800), the 2026-12-27 round 4
constant-index folding (36 tests in `tests/test_index_constfold.py`: `Instr.const_imm` for
full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses`
with kill on any write/partial write and clear at branch targets/calls/jumps/rets/leave,
`_s64`-reduced folding of `c*scale` into exact stack displacement via
`_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with
pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`; limits:
full-width immediate movs only per straight-line segment, no copy/arith/xor-zero propagation,
no-base SIB not folded, folded spilled-slot restores `unsupported_dynamic`, far offsets
>= 2^63 like directly encoded far offsets) and the 2026-12-27 round 3 hardening
(13 tests in `tests/test_hardening_round3.py`: fixed-seed deterministic differential on 160
structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism,
claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative
frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random
large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52
frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across
two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF;
`certcheck/` untouched, no bugs found), the 2026-12-27 round 2 (P2
window transient call dip, `0F AE E8/F0/F8` fences + `0F AE /7` clflush, 12-function ELF
fixture + probes mir 12..18, 22 tests in `tests/test_forms_round2.py`) and the 2026-12-27 widening/forms
round (bounded threshold widening `WIDEN_AFTER = 64` ladder to `MAX_PHI`, per-component
snapping, phase-2 post-fixpoint unchanged; `shld`/`shrd` `0F A4/A5/AC/AD`, `movbe`
`0F 38 F0/F1`, `crc32` `F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`; indexed operand metadata
`index_reg`/`scale`/`sib_base_reg`; shared-resolver reject codes `indexed_stack_access` and
`stack_ptr_escape`; `enter`/`ret imm16` still `unsupported_instr`; Rattle end-to-end
fixtures; 45 new tests in `tests/test_widen_and_forms.py`; `tests/test_certcheck.py`
unchanged); 2026-12-27 tooling round (`certcheck/tooling.py` strict
`rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer
driver, canonical `rq1-stack-cert-manifest/1` sidecar, `certcheck/emit_cli.py`
`emit|verify|verify-manifest`, 20 tests in `tests/test_tooling.py`, deterministic byte-built
x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf` sha256
`76b8090c...` with 12 remaining real-Rattle-ELF rejection points; Rattle frame shape, analyzer jump-table CFG edges, explicit
probes for matched restore drops; decoder forms, P2 window in claim/explicit, dynamic-edge
tests, synthesized realistic PIE/backend-shaped ELF fixtures, 64-bit `mov GPR,rsp` copy
origins, spilled stack-pointer restore provenance with exact static rsp drift, targeted rbp
fallbacks, cross-base spilled restore slots canonicalized via tracked in-block rbp-rsp gap
`LeaStackAddr`-derived stack access resolution, 64-bit `mov GPR,rbp` copy origins, provenance-preserving
pointer arithmetic (exact 64-bit add/sub reg,imm incl. accumulator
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
pop; remaining gaps: `enter` (C8) and `ret imm16` rejected, privileged/runtime forms rejected,
indexed stack-derived accesses rejected `indexed_stack_access`, post-escape non-stack reads
rejected `stack_ptr_escape` (straight-line-segment scoped; non-indexed `push qword [reg]`
through provenance still Neutral; storing rsp/rbp itself is not escape), non-exact/unknown
pointer arithmetic, drift through unknown writes, no proved x86 checker; reference model only). The **dry-run** evaluation
harness is at [`prototype/eval/`](prototype/eval/) (E1'–E12' runner + manifest generator;
125 rows: 69 pass, 0 fail, 56 blocked; deterministic; parses a captured 753/15 check log,
never invokes `antt`; harness shape only, not paper evaluation results). The runtime-fix
report is
[`research/runtime-fixes-2026-12-24.md`](research/runtime-fixes-2026-12-24.md)
(`D:\rq1-work\work-runtime`, unbuilt, needs re-proof/regeneration before merge); the
2026-12-26 report `research/runtime-integration-2026-12-26.md` puts the full 33-file patch on
fresh `D:\rq1-work\work-runtime2` (plus 5 comment-only markers; unbuilt, **do not merge
yet**), and `research/real-elf-2026-12-26.md` records no genuine ELF produced (zero blocked
eval rows are ELF-only; P3.5 blocked).

---

## Residual channels

The toy formulates the stack channel and proves `has_res` for `K_toy` over the repaired
`InToyR` (`PortR.antt`, with concrete `leaf_keep_R`/`leaf_keep_tables_R`) and, vacuously, under
legacy `InToy` (`HasRes.antt`; `ToyProgram.intoy_uninhabited` proves legacy `InToy` has no
inhabitant). `InToyFix.antt` (62) defines inhabited `InToyR` with `leafResProof` and
`code_adm`/`ToyCodeA`/`CodeAdm`; `P03Concrete.antt` (83, commit `4c6d887`) proves old
`codeP0`–`codeP3` blocked (P0 by `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3 blockers documented)
and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with
`puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes` (P0–P3 threshold realizations
unachieved); `ConcreteT1.antt` (87) gives a concrete 4-step leaf run
(`leafStarts`/`leafRun`/`leafFair`/`leafRuns`) and `leafKeepConcrete`; `Vacuity.antt` (92)
proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Keep_BE` for `leafProgram` empty for all
`K`/`B` (`keepBE_leaf_false`), `Keep_B` at `B = 0` empty (`keepB_leaf_zero_false`), leaf
`henter` empty, and `HasRes`/`HasResNoFaults` inhabited only vacuously. `Keep_B` forbids the
stack outcomes, `has_res : InToyR p code Admitted → ResProof T w code K_toy Admitted B →
Keep_BR Admitted p w K_toy B` assembles the no-fault, all-ending `MayEndAs` and total-ending
existence conjuncts, and `run_terminates_toy2` derives termination from `ResProof` with no
`RootFuel` hypothesis. `KeepBE.replay_run_res`/`replay_has_res`/`replay_has_res_fair` prove the
four `Keep_BE` clauses per run under `NotStackExhaustStep` (with `CallFits` from credit and the
`IsFair → FairMIR → FairBE` bridge); `keep_BE_false` shows `Keep_BE` over arbitrary `RunBE` is
false as stated. `LeafClose.antt` (80, commit `8f8487a`) closes `NoResidualAbort K_toy
leafProgram` (`lcLeafNoResidual`), refutes the universal `is_built`/`handshake_code` fields
(`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`, strongest
variant `lcIsBuiltToHandshake`), supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/
`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed
`theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining hypotheses beyond
`R`, `T`, `it`); `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed because their
universal fields are false over arbitrary `Exec`. `L3Closure.antt` (52 at `f529373`; 49 at commit `aaabd75`; adds `l3cMeetsClaim_gen` + projections)
refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf (`l3cNotHypToyL3R`/
`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`/`l3cNotL3ModelL3R` via the aborting run
`l3cErunAbort`), inhabits `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`),
`SequentialSubset leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`)
and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), supplies
returned-run-restricted `L3ModelL3R`/legacy witnesses (`l3cModelR_returned`/
`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`), and re-exports the closed conclusion
(`l3cLeafConcl`, `l3cTheorem1_leaf_from_L3m_only`, `l3cTheorem1_l3_toy_R_leaf`,
`l3cLeafFromL3_empty`); `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`)
constructs concrete `modelR`/`modelT` from trusted `RattleSep.Proofs.Model.build_model
(a_table ℕ zero)` and instantiates the `Allow` moves, `res_ret_model`, `P0_model`–`P3_model`
(P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model` and `has_res_model` (model-only;
legacy `InToy` remains vacuous; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)); `H1Link.antt` (34 at `f529373`; 33 at commit `76e1a9f`; adds `AllowSoundSt_used`, with `AllowSoundSt_of_credit` reverted at 18431.5–18431.9 MB allocation failure) adds concrete carrier semantics
`AllowHolds n g` on `modelR.Carrier`, `AllowPossible`/`allow_possible`, carrier moves,
credit `AllowCredit_calls`/`AllowSound`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`
and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level
stack-credit link from `Allow modelT n` to `StackThread.used`/`B`; still open: cell-level
iff/countermodel for the old restore (blocked: `RattleSep.Proofs.Model` exports only
`build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted lemma in
`research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier state
`g`) threading (`StepMatchPossible`/`StepBMatchPossible` proved in `H1StepMatch.antt` 9 and
model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; single-term attempt hit kernel
`ResourceLimit` unfolding `each_below` at 18 and 20 GiB; call/return semantics are
`CtxPossible_call`/`CtxPossible_return`). Closure is still not established
for the real system: `HasRes` for arbitrary `K` without a K-side `ensures` assumption (proved
under `KZeroOK K` by `ResK` 43 and refuted without it at the leaf by
`hasresR_leaf_K_bad_false`) is not proved (the `ResKModel`/`ResKReplay`/`ResKLeaf` add-ons cover model instances,
old-step replay and leaf `K_unit` replay only), `Replay`/`KeepBE`/`Theorem1*` still take the
uninhabited legacy `InToy`,
old `codeP0`–`codeP3` have no concrete `InToyR` inhabitants (`P03Concrete.antt` 83, commit
`4c6d887`, proves P0 blocked by `p0_no_codeP0`/`p0_not_intoy_nil`, documents P1–P3 blockers,
and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/
`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold realizations unachieved),
arbitrary-program
`L3ModelL3R`/`HypToyL3R` remain open (unrestricted legacy `L3ModelL3` at the leaf is not
refuted), `L2Sim` has the non-degenerate halting instance `L2SimHalting.l2simHalting`
(`L2SimBridge` gives the generic all-step bridge under explicit `FlatCallBudget`/
`FlatCallBudgetIndirect` guards, canonical `brMirCallsStep` only; `L2SimBudget` adds
`callFitsState_brMirCallsStep` and `runB_step_match` (single-step `RunB` → `StepBMatchPossible`);
`L2SimValidR`/`L2SimValidRLeaf` give the `InToyR` B4 port and leaf instance; general flat-guard
derivation, `CallFitsRun` at `RunB` level and the `StackMachine.project_step` pub mark remain
open), and
`NotStackExhaustStep`/executable-MIR correspondence are not discharged; the H1 semantic link
from `Allow modelT n` to `StackThread.used`/`B`/`w` is proved at the possibility level in
`H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`: `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves,
`AllowCredit_calls`/`AllowSoundSt`/`model_live_sound`, `Saved`/`CtxPossible` call/return
invariant), with the cell-level iff/countermodel and concrete-state `AllowSound` threading
remaining open (`StepMatchPossible`/`StepBMatchPossible` are proved in `H1StepMatch.antt` 9
and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2). Every other channel
remains as in [`evaluation-plan.md`](evaluation-plan.md) §11.
`blocks_progress: true` / `depends_on_claim` means the channel can still satisfy `ensures`
and blocks a total non-vacuity claim for a program that can reach it.

| Channel | Manifest status | blocks_progress | Where it stands at M1 |
|---|---|---|---|
| `stack_overflow` | `OPEN_PENDING_HAS_RES` | `pending_has_res` | `Keep_B` forbids `StackFault` and `halted (aborted stack_overflow)`; `HasRes.antt` (90) proves `has_res` for `K_toy` under legacy `InToy` (vacuous: `ToyProgram.intoy_uninhabited`); `InToyFix.antt` (62) defines inhabited `InToyR` (`leafInToy`, `leafInToyTables`, `leafResProof`, `code_adm`/`ToyCodeA`/`CodeAdm`); `PortR.antt` (171) ports the match/HasRes/fuel/ending layer to `InToyR` (`has_res` for `K_toy`, concrete `leaf_keep_R`/`leaf_keep_tables_R`); `PortR2.antt` (124) ports the old-only replay/`Keep_BE`/fairness/Theorem 1 wiring (`ToyStateInvR`/`toy_step_inv_R`/`toy_run_inv_R`/`toy_run_old_R`, `ToyOldStep`/`replay_step_R`, `replay_run_res_R`/`replay_has_res_R`/`replay_has_res_fair_R`, `fair_to_fairMIR_R`/`fairMIR_to_fairBE_R`/`fair_to_fairBE_R`, `T1HypR`/`T1CoreR`/`T1HypR_close`/`theorem1_restricted_R`/`theorem1_restricted_closed_R`, `leaf_keep_toyw_R` for `64 <= B`, `theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy leafProgram` left, `theorem1_leaf_toy_R`, `witness_fails_keep_BR_leaf` for `B < 64`); `LeafClose.antt` (80) closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`), refutes the universal `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`/`lcIsBuiltToHandshake`), supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`; `ConcreteT1.antt` (87) gives a concrete 4-step leaf run and `leafKeepConcrete`; `Vacuity.antt` (92) proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Keep_BE` for `leafProgram` empty for all `K`/`B` (`keepBE_leaf_false`), `Keep_B` at `B = 0` empty (`keepB_leaf_zero_false`), leaf `henter` empty, and inhabits `Starts_B`/`RunB`/`FairB`/`Runs_B`/`Ends`/`NoStackFault`/`NoStackAbort`; `KeepBE.antt` (89) proves per-run `replay_run_res`/`replay_has_res`/`replay_has_res_fair` and `keep_BE_false`; `Theorem1Closed.antt` (12) proves `replay_keep_BE` and the old-only bridge; `L2Sim.antt` proves `valid_sound_to_no_stack_fault` conditional on `L2Sim`; `L2SimInhabit.antt` (47) inhabits `L2Sim` only degenerately; `L2SimHalting.antt` (17) adds the non-degenerate halting `l2simHalting`; `L2SimBridge.antt` (5) gives the generic all-step `flat_run_call_fits`/`flat_run_indirect_call_fits` under explicit `FlatCallBudget`/`FlatCallBudgetIndirect` guards (canonical `brMirCallsStep` only); `L2SimValidR.antt` (1) and `L2SimValidRLeaf.antt` (1) give the `InToyR` B4 port and leaf instance; `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs concrete `modelR`/`modelT` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates `allowModel`/`allowModel_zero`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32 moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model` (H1 model-instance residual closed; `H1Link.antt` 33, `76e1a9f`, adds concrete carrier `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level stack-credit link to `StackThread.used`/`B`; cell-level iff/countermodel and concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; earlier attempt open; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)); `L3Closure.antt` (52 at `f529373`; 49 at commit `aaabd75`; adds `l3cMeetsClaim_gen` + projections) refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`/`l3cNotL3ModelL3R` via `l3cErunAbort`), inhabits `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`), `SequentialSubset leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`) and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), supplies returned-run-restricted `L3ModelL3R`/legacy witnesses (`l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`) and re-exports `l3cLeafConcl` (`l3cTheorem1_leaf_from_L3m_only`/`l3cTheorem1_l3_toy_R_leaf`/`l3cLeafFromL3_empty`); `P03Concrete.antt` (83, commit `4c6d887`) proves old `codeP0`–`codeP3` blocked (P0 by `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3 blockers documented) and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes` (P0–P3 threshold realizations unachieved). Open: `HasRes`/`Keep_BR` for arbitrary `K` without a K-side `ensures` assumption (proved under `KZeroOK` in `ResK`, refuted without it at the leaf; `ResKModel`/`ResKReplay`/`ResKLeaf` add model instances, old-step replay and leaf `K_unit` replay only); legacy `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`; `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed (universal fields false over arbitrary `Exec`); arbitrary-program `L3ModelL3R`/`HypToyL3R` and unrestricted legacy `L3ModelL3` at the leaf (not refuted); old `codeP0`–`codeP3` no concrete `InToyR` inhabitants (P0 blocked; P1–P3 blockers documented; new non-empty-argument `puInToy` supplied; P0–P3 threshold realizations unachieved); `NotStackExhaustStep` not derivable from `InToy`/`ToyCode` alone; executable/MIR correspondence; restricted old-only bridge premise; `Term.antt`'s old `RootFuel` unused; `table_exhausts` classified as `aborted table_overflow` with a concrete `leafProgramT` witness (`TableWitness` 18: `twStep2`, `twRun`/`twRuns`/`twEnds`, `twEndClause` for any `K`), generic table-overflow obligations open; `L2Sim` non-degenerate halting instance proved in `L2SimHalting`; `L2SimBridge` assumes explicit `FlatCallBudget`/`FlatCallBudgetIndirect` guards (guard derivation from a run reverted at the 18 GiB cap; canonical `brMirCallsStep` only; actual-`RunB` step correspondence, all-time `CallFitsRun` and compiled flat/tree correspondence open); `L2SimValidR`/`L2SimValidRLeaf` give the `InToyR` B4 port and leaf instance; `valid_sound -> Keep_B` open; `project_run` gives a local `ErasedRun`; H1 residuals (cell-level iff/countermodel and concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; single-term route hit the 18 GiB cap; split route green; possibility-level link proved in `H1Link.antt` 33); general `MeetsClaim_φ`/`L3Model` unknown beyond the leaf instances; artifact package refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39 modules including `TableWitness` 18, 268 cert tests, 204 checksum entries, `RESULT: PASS`, 2026-12-27 pass), refreshed to 1833/38 (175/178 entries) in the earlier 2026-12-26 passes, 1806/32 (160 entries), 1803/31 (157 entries), and 1735/28 in commit `a7efc79`; real system closure is an obligation (L1.sound, L2/L3) |
| `heap_overflow` | `OPEN` | `true` | P3.2. Toy code tables have no heap operations; `InToy.no_system_calls`/`ToyCode` exclude toy-level heap operators, but no mechanized real-program relation excludes it. |
| `table_overflow` | `OPEN` | `true` | `StackStep.table_exhausts` is retained; toy trees have no `for_tables`; generic entries, `with_witness`, generic `dyn` still emit `reserve for_tables`. `TableWitness` (18) gives a concrete `table_exhausts` step `twStep2` and `twRun`/`twRuns`/`twEnds` at `leafProgramT` plus `twEndClause` for any `K`; generic table-overflow obligations remain open. |
| `type_overflow` | `OPEN` | `true` | `halts` from `ending` can carry `aborted type_overflow`; excluded only by toy code tables; real layout/type-depth obligation. |
| `user_abort` | `OPEN_WHEN_MAY_PANIC` | `depends_on_claim` | `K_toy.may_panic = false` and toy trees contain no abort; real side permitted when `may_panic = true`, excluded from progress by `NoResidualAbort`. |
| `external_fatal_signal` | `MEETSCLAIM_ONLY` | `false` | Handled per `MeetsClaim` only: `always` + `limit` + `has_not_crashed` + an `Explanation`, no `ensures`/stack claim. Not modeled in the toy. |
| `thread_spawn` | `OUT_OF_SCOPE` | `if reachable` | `StackStep` has no spawn constructor; no spawn in toy. Out of scope for RQ1 (P3.4). |

Foreign code / FFI is out of scope for RQ1 (P3.3) and absent from the toy. The toy machine
still allows `table_overflow`/`type_overflow` outcomes through `halts`/`table_exhausts`;
`Keep_B` does not exclude them, matching D1. Because `MayEndAs _ (aborted _) _ = Unit`, on
`aborted table_overflow`/`aborted type_overflow` endings `Keep_B`'s `MayEndAs` conjunct is
trivial; only the explicit `¬ (o ≡ aborted stack_overflow)` guard closes the stack channel.

---

## Assumptions and obligations

Items marked `PROVED (toy)` are checked in the toy library but do not discharge the real RQ1
obligation; otherwise `status` is `OBLIGATION` (work to prove/mechanize), `ASSUMED` (named
parameter or trusted/existing fact taken as premise), or `PROPOSED` (definition/interface
not built).

| ID | status | Statement / role | Notes |
|---|---|---|---|
| `has_res` | PROVED (toy: `K_toy` over `InToyR`, every `K` with `KZeroOK K` via `ResK.has_res_K`, `K_unit` leaf replay via `ResKLeaf.lcLeafReplay_unit`, model instances via `ResKModel`, old-step arbitrary-`K` replay via `ResKReplay`, vacuously under legacy `InToy`; unrestricted arbitrary-K `HasResR` refuted at the leaf) + OBLIGATION | `ResProof w code K_toy B → Keep_B p w K_toy B` for a defined `InToy p` | L1.sound's toy form; M1 item 3. `HasRes.antt` (90) proves `has_res` for `K_toy` under legacy `InToy` (vacuous: `ToyProgram.intoy_uninhabited`); `InToyFix.antt` (62) defines inhabited `InToyR`; `PortR.antt` (171) ports the match/HasRes/fuel/ending layer to `InToyR` (`has_res`, `has_res_HasRes`, concrete `leaf_keep_R`/`leaf_keep_tables_R`); `PortR2.antt` (124) ports the old-only replay/`Keep_BE`/fairness/Theorem 1 wiring (`replay_has_res_R`/`replay_has_res_fair_R`, `theorem1_restricted_R`, `theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy leafProgram` remaining, `leaf_keep_toyw_R` for `64 <= B`, `witness_fails_keep_BR_leaf` for `B < 64`); `LeafClose.antt` (80) closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`), refutes the universal `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`/`lcIsBuiltToHandshake`), supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`; `ConcreteT1.antt` (87) gives a concrete 4-step leaf run and `leafKeepConcrete`; `Vacuity.antt` (92) proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty, `Keep_BE` for `leafProgram` empty for all `K`/`B` (`keepBE_leaf_false`), `Keep_B` at `B = 0` empty (`keepB_leaf_zero_false`), leaf `henter` empty, `HasRes`/`HasResNoFaults` inhabited only vacuously. Open: `HasRes`/`Keep_BR` for arbitrary `K` (not provable as stated), legacy `Replay`/`KeepBE`/`Theorem1*` still legacy-`InToy`, old `codeP0`–`codeP3` concrete `InToyR` inhabitants (`P03Concrete.antt` 83, commit `4c6d887`, proves P0 blocked by `p0_no_codeP0`/`p0_not_intoy_nil`, documents P1–P3 blockers, and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold realizations unachieved), `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed (universal fields false over arbitrary `Exec`), arbitrary-program `L3ModelL3R`/`HypToyL3R` (at the leaf `L3Closure.antt` 49 refutes `HypToyL3R`/`HypL3R`/`L3ModelL3R` and inhabits `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ`), `NotStackExhaustStep`/executable-MIR correspondence, `L2Sim` only degenerate; `Term`'s old `RootFuel` unused; `table_exhausts` classified not proved impossible; `ResourcesInst.antt` (25) instantiates `has_res_model` at `modelT` (model-only; legacy `InToy` vacuous); `P1_model`–`P3_model` (P2 per-`x`)/`rowP0_model`–`rowP3_model` instantiated at `modelT`; `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`) adds `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and `Saved`/`CtxPossible`, proving the possibility-level credit link; cell-level iff/countermodel and concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; earlier single-term attempt (`StepMatchPossible` hit kernel `ResourceLimit` at 18 and 20 GiB; split route green) |
| `project_run` | PROVED (toy) | fair `RunB`/`Runs_B` + `NoStackFault` projects to an `ErasedRun p {state, step}` via `erased_some`/`erased_same`/`stepB_erased` | proved in `StackMachine.antt` (`project_run`, `project_run_of_runs`); local state/step shape only — no fairness or goal transfer into `Keep_B`/`RattleMachine.Fairness.Run`/`Terminates` yet (`KeepBE.fair_to_fairMIR` bridges trusted `IsFair` to `FairMIR`, not `project_run`) |
| `InToy`/`step_match`/`run_match` | PROVED (toy, vacuous legacy + ported to `InToyR`) + OBLIGATION (remaining legacy modules) | `InToy p code`; `step_match : InToy → StackStep → MatchState s → MatchState s'`; `run_match` along `RunB`; `no_calls_fault`/`no_stack_fault`/`no_stack_abort`; `keep_no_faults`; `has_res_no_faults` | proved in `Toy.antt` against legacy `InToy`, which `ToyProgram.intoy_uninhabited` proves uninhabited (vacuous); `InToyFix.InToyR` inhabited by `leafInToy`/`leafInToyTables` with `leafResProof` and `code_adm`/`ToyCodeA`/`CodeAdm`; `PortR.antt` (171) ports `step_match`/`stepB_match`/`run_match`/`root_lm`/`init_match`/`starts_match`/`no_calls_fault`/`no_stack_fault`/`no_stack_abort`/`keep_no_faults`/`has_res_no_faults`/`theightR`/`run_terminates_toy2`/`ending_toy`/`has_res`/`has_res_HasRes` to `InToyR` with concrete `leaf_keep_R`/`leaf_keep_tables_R`; `PortR2.antt` (124) adds the `InToyR` toy invariant and replay (`ToyStateInvR`/`toy_step_inv_R`/`toy_run_inv_R`/`toy_run_old_R`, `ToyOldStep`/`replay_step_R`, `toy_step_old_MIR_R`/`toy_run_old_MIR_R` under `¬ TableExhaustStep`); legacy `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`; `step_match` does not consume `ToyCode`/`code_toy`; `MatchState` at halted is `Unit` |
| `Term.antt` fuel/termination | PROVED (toy) | `FDeriv`/`FCtx`/`LiveFuel`/`FuelState`, `step_fuel_enter`/`run_fuel`, `fair_no_infinite_stutter`, `run_terminates`, `ends_exists`, `first_actual`/`first_actual_root`, `rootfuel_P0/P1/P3`, ending lemmas | merged in round 3 (70 declarations), 75 at `f529373` with `p2_fuel`/`p2_rec_fd`/`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` (P2 at 8256 via `P2_universal`, completing the P0–P3 `RootFuel` family); `RootFuel` is a separate certificate not tied to `ResProof`, unused by `HasRes.antt`, and vacuous over legacy `InToy`; `run_terminates_toy2` derives termination from `ResProof` via `theight`; `table_exhausts` classified as `aborted table_overflow` |
| `Witness` | PROVED (toy, vacuous) | `witness_fails_keep_B`, `witness_reaches_fault`, `witness_no_resproof`, `codeW_resproof_iff`, `witness_abort_*`, `no_resproof_abort`, `res_root_not_abort` | merged in round 3 (57 declarations); conditional on `Starts_B`/`henter`; legacy `InToy` uninhabited (`intoy_uninhabited`) |
| `Theorem-1-statement` | PROVED (toy statement, conditional) | restricted Theorem 1 statement in AnTT with `IsBuiltFrom_φ`, handshake, ledger, L2/L3 lemmas as named parameters; `InToyR` version in `PortR2` | round 3 + late batch + 1341 batch (`Theorem1.antt` 16, `Theorem1Closed.antt` 12, `Theorem1L3.antt` 7, `ConcreteT1.antt` 87) + 1465 batch (`PortR2.antt` 124): legacy `T1Hyp`/`T1Hyp_toy`/`T1Hyp_close`, `theorem1_restricted`/`theorem1_restricted_closed`, `replay_keep_BE`/old-only bridge, `l2model_l3`/`theorem1_l3`/`theorem1_l3_toy`, `leafExec`/.../`theorem1_leaf_toy`; `PortR2`: `T1HypR`/`T1HypR_toy`/`T1CoreR`/`T1HypR_close`/`T1GuaranteeR`/`T1ConclusionR`, `theorem1_restricted_R`/`theorem1_restricted_closed_R`/`theorem1_at_witness_R`/`theorem1_at_witness_core_R`/`theorem1_at_witness_toy_R`/`theorem1_with_mir_keep_R`, `HypL3R`/`HypToyL3R`/`L3ModelL3R`/`ConclL3R`, `theorem1_l3_R`/`theorem1_l3_toy_R`, `leafWitnessR`/`leafHypR_toy_from`/`leafT1CoreR_from`, `theorem1_leaf_toy_R_core` (only `NoResidualAbort K_toy leafProgram` left), `theorem1_leaf_toy_R` (also `is_built`/`handshake_code` over `Exec`), `leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`), `theorem1_leaf_toy_R_from_L3`; `LeafClose.antt` (80) adds `lcLeafNoResidual`, refutes the universal `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`/`lcIsBuiltToHandshake`), supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining hypotheses beyond `R`, `T`, `it`). Open: `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed (universal fields false over arbitrary `Exec`); old `codeP0`–`codeP3` concrete `InToyR` inhabitants blocked/documented in `P03Concrete.antt` (83, commit `4c6d887`: P0 by `p0_no_codeP0`/`p0_not_intoy_nil`, P1–P3 blockers documented, new non-empty-argument `puInToy` supplied with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; P0–P3 threshold realizations unachieved); `hseq`/`L3ModelL3R`/`HypToyL3R` in general (at the leaf `L3Closure.antt` 49 refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R`, inhabits `l3cSequential`/`l3cMeetsClaim`/`l3cLeafHypPointed`/`l3cLeafCore`, supplies returned-run `l3cModelR_returned`/`l3cLegacyModel_returned` and re-exports `l3cLeafConcl`; unrestricted legacy `L3ModelL3` at the leaf not refuted, arbitrary-program `L3ModelL3R` open); `T1Hyp.in_toy`/legacy modules take legacy `InToy` (uninhabited); `T1Hyp.has_res`/`T1HypR` `has_res` remain hypotheses for arbitrary `K`; no completed-run elimination beyond `Keep_B`'s witness; `MeetsClaim_φ` is inhabited at the leaf by `L3Closure.l3cMeetsClaim` and returned-run `L3Model` witnesses are supplied by `l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`; general `MeetsClaim_φ`/`L3Model` unknown |
| `valid_sound` | PROVED (toy) | `Valid code table cert → (r : ToyRun code table cert B) →` live-state `δ`/`d ≤ φ`, `used ≤ B`, and target containment | proved in `Check.antt`; no separate `NoCallFault` premise (live states only; `toy_stop` terminal); no connection to `Keep_B` yet |
| `valid_sound_strong` / `pages_covered` / `valid_sound_faulted_run` | PROVED (toy) | frame/probe consumption companions (`valid_frame_at`, `valid_touch_frame`, `valid_probe_at`, `valid_probe_pages_at`, `valid_sound_strong`), frame-relative `pages_covered`/`probe_pages_covered`, absolute-page boundary witness `Gaps_boundary_at_8193`, faulted-run counterexample `valid_sound_faulted_run` | merged in round 3 (`Check.antt` +30 → 111, `Toy.antt` +4 → 124); absolute-page `PageGapsOK`/`pages_covered_abs` now proved in `L2Sim.antt`; state-level in `Check.antt`, path-level history in `L2Sim.antt`; `Valid` alone does not imply `NoCallFault` |
| `L2Sim` bridge | PROVED (toy, conditional) + DEGENERATE INHABITANT + non-degenerate halting instance | `PageGapsOK`/`pages_covered_abs`, `PhiAgree`, `L2Sim`, `ValidNoCallFault`, `l2sim_no_call_fault_to_no_stack_fault`, `valid_sound_to_no_stack_fault`, `probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run`; `L2SimInhabit.antt` (47): `flatCert`/`callCode`/`callRun`/`validCall`/`phiAgreeCall`/`validNoCallFaultCall`/`stutterRun`/`callR`/`l2simCall`/`l2simCallNoStackFault`/`l2simCallBundle`/`flatCallFitsMir`/`concreteFlatCallFits`; `L2SimHalting.antt` (17): non-degenerate halting `l2simHalting`, `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits`, `haltingClosure`; `L2SimBridge.antt` (5): `FlatCallBudget`/`FlatCallBudgetIndirect`, `brMirCallsStep`, `flat_run_call_fits`/`flat_run_indirect_call_fits` (generic all-step bridge under explicit guards; guard derivation from a run reverted at the 18 GiB cap; canonical `brMirCallsStep` only); `L2SimValidR.antt` (1): `valid_sound_to_no_stack_fault_R` (`InToyR` B4 port); `L2SimValidRLeaf.antt` (1): `leaf_valid_sound_to_no_stack_fault_R` (concrete leaf instance) | `L2Sim.antt` (54); transfer conditional on `L2Sim`; `L2SimInhabit.l2simCall` is degenerate (`callR` constant across `t`, `stutterRun` pure stutter with no `Starts_B`/`Runs_B`/`FairB`), while `L2SimHalting.l2simHalting` is the non-degenerate halting instance (phase-changing `simEqR`, `Runs_B`, all 8 fields; flat half loops by `jmp`); `Valid`/`PhiAgree` carried but unused in the B4 proof and `flatCallFitsMir`; `L2Sim.abort`/`fault_back`/`depth`/`start` not consumed; `Vacuity.antt` (92) records inhabited witnesses for `Valid`/`ToyRun`/`NoCallFault`/`ProbeWitness`/`L2Sim`/`PhiAgree`/`ValidNoCallFault`; `ConcreteT1.antt` (87) adds `leafSequential`/`leafRunOf`; `PageGapsOK`/`GapsOK`/`ProbeOK` are private; generic all-step bridge under explicit flat guards, actual-`RunB` step correspondence, all-time `CallFitsRun`, replay discharge and compiled flat/tree correspondence open; legacy `InToy` B4 vacuous |
| `valid_sound → Keep_B` | OBLIGATION | link the toy L2 run semantics/`valid_sound` to `Keep_B` and stack projection | M1 item 3; `keep_B_no_stack_fault`, `keep_B_no_stack_abort`, `keep_no_faults_with_valid`, `keep_faults_of_res_and_valid` are interface lemmas (`Valid` premise unused); `L2Sim.antt` proves `valid_sound_to_no_stack_fault` conditional on `L2Sim`; `L2SimInhabit` gives only a degenerate `L2Sim`; connecting `valid_sound` to `Keep_B` remains open |
| `Replay` | PROVED (toy, conditional) + OBLIGATION | `StackStepE`/`StepBE`/`RunBE` extended repertoire, `project_stepE`, `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FramesMirror`/`MIRRun`/`FairMIR`/`ReplayResult`, `replay_step`/`replay_run`, `OldBy`/`OldMIRStep`/`OldStepE`/`OldStepBE`/`replay_by_old`/`replay_step_old`; legacy `KeepBE.antt` (89) per-run `replay_run_res`/`replay_has_res`/`replay_has_res_fair`, fairness bridge, credit `CallFits`, `keep_BE_false`; `PortR2.antt` (124) `InToyR` invariant/replay/`Keep_BE`/fairness/Theorem 1 wiring (`replay_run_res_R`/`replay_has_res_R`/`replay_has_res_fair_R`, `fair_to_fairMIR_R`/`fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`fair_to_fairBE_may_block_R`, `Keep_BE_R`/`keep_BE_R_false`) | legacy `Replay.antt` (85) MIR→decorated replay conditional on `NotStackExhaustStep`/`NoSpawnStep`/`CallFits`/`FairMIR`; `PortR2.replay_step_R` replays a `for_tables` exhaust as old `table_exhausts` so every replayed step is `OldStepBE`; `PortR2.replay_has_res_R`/`replay_has_res_fair_R` need `NotStackExhaustStep` (not derivable from `InToy`/`ToyCode` alone); unconditional `OldMIRStep` for generic `InToyR` is false when `builds_tables = true`; unrestricted `Keep_BE` false (`keep_BE_false`; `Vacuity.keepBE_leaf_false`), `Keep_BE_R` false (`keep_BE_R_false`); `Theorem1Closed` old-only bridge still needs `OldStepBE`; executable/MIR correspondence open; `Vacuity`/`PortR2` give `Starts_B`/`RunB`/`FairB`/`Runs_B` inhabitants; `LeafClose.antt` (80) supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`; `L3Closure.antt` (49, `aaabd75`) refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`/`l3cNotL3ModelL3R`), inhabits `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram`/`MeetsClaim_φ` at the leaf (`l3cLeafHypPointed`/`l3cLeafCore`/`l3cSequential`/`l3cMeetsClaim`; universal `SequentialSubset` refuted `l3cNotUniversalSequential`), supplies returned-run-restricted witnesses (`l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`) and re-exports `l3cLeafConcl` |
| `positive-probed-Valid` | PROVED (toy) | a `Valid` fixture for a probed `sub 8192` (with `TouchSeq`/`ProbeWitness`) | proved in `Check.antt`: `fixtValid : Valid codePosFixt [] fixtCert` (`fixt_probe_witness`, `fixtCheck`/`fixtCheck1`–`4`); certificate-acceptance obligation only (not consumed by `valid_sound`'s live-state clauses) |
| `jump_probe_valid_level` | PROVED (toy) | package the branch-into-probe rejection at `Valid` level | proved in `Check.antt`: `jump_valid_rejected : Valid codeJump [] cert → cert.δ 6 2 ≡ some d → ⊥`, `jump_valid_rejected_all : Valid codeJump [] cert → ⊥` (uses `jump_probe_rejected_d`) |
| `P2_threshold_necessity` | PROVED (toy) | `ResProof T toy_w codeP2 K_toy ToyArgs B → 8256 ≤ B` unconditionally | round 1: `P2_need`, per-`x` `P2_threshold_args`, and universal `P2_threshold` proved; the old arbitrary-`ResProof.args` obstruction is gone |
| `negative-fixtures` | PROVED (toy) | stored N2a/N2b and named below-threshold reject fixtures for P0–P3 | `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`, plus `no_gaps_desc`; replaces the ad hoc `Neg.antt` evidence |
| `L1.credit` | PARTIAL (toy) | along a decorated run, `used = Σ_{(f,w)∈frames} w` (with `used_eq`) and `used ≤ B` | round 1: `used_eq_start/push/restore/_at`, `stack_used_eq`, `used_eq_step` checked; round 2 `LiveMatch`/`MatchState` carry `credit : used + n ≡ B` in matched live states; the `used ≤ B` run invariant and its use in `has_res` remain open |
| `L1.sound` | OBLIGATION | `⊢_res^w p : K@B → Keep^B_K(p)` over the sequential subset | toy instance is `has_res` for `K_toy` over `InToyR` (`PortR.antt`, concrete `leaf_keep_R`/`leaf_keep_tables_R`) and, vacuously, under legacy `InToy` (`HasRes.antt`; `ToyProgram.intoy_uninhabited`); `PortR2.antt` (124) ports replay/`Keep_BR`/fairness/Theorem 1 to `InToyR` (`replay_has_res_R`/`replay_has_res_fair_R`, `theorem1_restricted_R`, `theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy leafProgram` left); `LeafClose.antt` (80) closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`), refutes the universal `is_built`/`handshake_code` fields, supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`; `ConcreteT1.antt` gives a concrete leaf run and `leafKeepConcrete`; `P03Concrete.antt` (83, commit `4c6d887`) proves old `codeP0`–`codeP3` blocked (P0 by `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3 blockers documented) and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes` (P0–P3 threshold realizations unachieved); legacy `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`; arbitrary-`K` `HasRes`/`Keep_BR`, arbitrary-program `L3ModelL3R`/`HypToyL3R` (leaf refuted/inhabited by `L3Closure.antt` 49; unrestricted legacy `L3ModelL3` at the leaf not refuted), non-degenerate `L2Sim`, `NotStackExhaustStep`/executable-MIR correspondence remain open; `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs the concrete `Resources`/`Table` model instance and instantiates `allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`/`res_ret_model`/`P0_model`–`P3_model` (P2 per-`x`)/`rowP0_model`–`rowP3_model`/`leaf_keep_R_model`/`has_res_model`, while the H1 semantic link `Allow modelT n` <-> `StackThread.used`/`B`/`w` is proved at the possibility/credit level in `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`: `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSoundSt`/`model_live_sound`, `Saved`/`CtxPossible` call/return invariant) with the cell-level iff/countermodel (trusted `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and the concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; earlier attempt (`StepMatchPossible` hit kernel `ResourceLimit` at 18 and 20 GiB) remain open, and universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`) |
| `L1.toLogic` | ASSUMED | old component `⊢ p : K` yields `IsCorrect` fields via `Guarantees.Proofs` | existing soundness unchanged; no new link in AnTT |
| `L1.instantiate` | OBLIGATION | `TableAgree(φ,w,p)` + `∀ x ⊨ requires. Side(φ,B,params(x))` ⇒ concrete `⊢_res^φ p : K@B` | symbolic-to-concrete; `[check]` encoding |
| `L1.fair-exists` | OBLIGATION / `[check]` | from a reachable sequential start there exists a fair run | `FairB` defined as toy token; existence not proved |
| `L2.decode` | OBLIGATION | checker-decoded instructions agree with `model/decoding` and loaded bytes | M2 real x86 checker; not started |
| `L2.rsp` | OBLIGATION | per-PC interval `[lo,hi]` invariant, joins = interval hull, exact rsp at calls/returns | M2; toy uses single `Option ℕ` displacement |
| `L2.abi` | OBLIGATION | entry/exit convention, return-address slot, `φ(f)` includes slot; call/ret restore rsp | M2; toy `used : ℕ` has no return slot |
| `L2.dyn` | OBLIGATION | every runtime indirect target lies in `ρ`; table bytes agree with MIR | M2; toy has fixed `table` parameter only |
| `L2.probe` | OBLIGATION | page-spaced touches before large `rsp` decreases, flow-sensitive predecessor coverage (corrected model: per-PC in-span access bound, move-first window under P1 + handshake `E_sig`; explicit page-probe policy optional P3) | M2; toy `ProbeOK`/`ProbeWitness`/`Avoids` implement the flow-sensitive shape over the toy `code` list; `jump_probe_rejected_d`/`jump_probe_rejected` and `jump_valid_rejected`/`jump_valid_rejected_all` reject the branch fixture; `fixtValid` is the positive probed-`sub` fixture; `pages_covered`/`probe_pages_covered` are frame-relative and `valid_sound_strong` consumes frame/probe at state level; `L2Sim.antt` proves absolute-page `pages_covered_abs` and path-level `probe_prev_touch`/`probe_history_from_seq`/`probe_sequence_run`; `valid_sound` does not take the probe witness as a live-state premise |
| `L2.vdso` | OBLIGATION / `[check]` | vDSO `clock_gettime` caller stack ≤ 4088 (compiler assumption) covered by `reserve = 4112` | model `Settings.usual.vdsoStack` is 256; statement is a model assumption, code unproved |
| `L2.sig` | OBLIGATION | delivered subscribed signal writes ≤ `E_sig`; no `SA_ONSTACK`; handler stack | new `E_sig`, model handler stack not strictly checked (`CLAIM.md` L12); `research/esig-probing-memo-2026-12-23.md` proposes the accounting (no-user-handlers default `E_sig = 0`, xstate-dependent frame sizes) |
| `L2.agree` | OBLIGATION | `TableAgree(φ,w,p) ∧ IsBuiltFrom(...) ⇒ ∀ reachable f, φ(f) = w(f)` | plus entry-address mapping; `[check]` |
| `L3.cert` | OBLIGATION | `IsBuiltFrom_φ ∧ ⊢_res^w ∧ ∀x ⊨ requires. Side(φ,B,params(x))` ⇒ `MeetsClaim_φ` / `Runs_B` replay | main L3 gap: `Explanation` snapshots vs instruction stream; `L3.antt` (50) defines record-based `IsBuiltFrom_φ`/`MeetsClaim_φ`/`RunOf`/`EnvLedger`/`FairNonKilled`/`NoResidualAbort`/`ResidualLedger` and proves small lemmas (`room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/`handshake_form_b`/`side_requires`/`side_budget`/`no_residual_*`/`manifest_no_residual_ok`), but the records lack concrete `Program`/ELF/run inhabitants; `Theorem1.antt` (16) is a conditional statement with named model lemmas; `Theorem1L3.antt` (7) instantiates it at L3 definitions (`l2model_l3`, `theorem1_l3`, `theorem1_l3_toy`) but remains conditional on `L3ModelL3`/`HypToyL3`/run premises; `ConcreteT1.antt` (87) gives concrete leaf instances (`leafExec`/`leafHandshakeCode`/`leafBuilt`/`leafInput`/`leafErun`/`leafRunOf`/`leafWitness`/`leafExplains`) and `theorem1_leaf_toy`; `LeafClose.antt` (80) closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`), refutes the universal `is_built`/`handshake_code` fields, supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`; `Vacuity.antt` (92) proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty and inhabits `Exec`/`Handshake_code`/`Handshake_ok`/`TableAgree`/`IsBuiltFrom_φ`/`Requires`/`Side`/`EnvLedger`/`FairNonKilled`/`ResidualLedger`/`ManifestNoResidual`; `MeetsClaim_φ` is inhabited at the leaf by `L3Closure.l3cMeetsClaim`, `LeafHypPointed`/`T1CoreR`/`SequentialSubset leafProgram` are inhabited and `HypToyL3R`/`HypL3R`/`L3ModelL3R` refuted at the leaf by `L3Closure.antt` (49, `aaabd75`), returned-run `L3Model` witnesses supplied (`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`); general `L3Model`/`L3ModelL3R` open (unrestricted legacy `L3ModelL3` at the leaf not refuted) |
| `L3.handshake` | OBLIGATION | supplies `Handshake_ok launch host world B` and the effective-room guard for L3.cert | `L3.antt` defines `Handshake_code`/`Handshake_ok`/`PreambleInstr`/`Exec` and the handshake arithmetic; `ConcreteT1.antt` (87) gives concrete leaf `leafExec`/`leafHandshakeCode`/`leafHandshakeOk`, `LeafClose.antt` (80) proves `lcIsBuiltToHandshake : IsBuiltFrom_φ … → Handshake_code …` and refutes the universal `handshake_code` field (`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`), `L3Closure.antt` (52 at `f529373`; 49 at `aaabd75`) supplies the leaf `l3cNotHypToyL3R_handshake` refutation and `LeafHypPointed` handshake instance, and `Vacuity.antt` (92) gives `handshakeCode_witness`/`handshakeOk_witness`; no real-runtime inhabitant; source-level unbuilt edits in `D:\rq1-work\runtime-handshake` and the fixed copy `D:\rq1-work\work-runtime` (report `research/runtime-fixes-2026-12-24.md`: `MainReserveAtLeast`/`counts_main_reserve`, `is_for`/`with_main_runtime_reserve` checks, bootstrap `0 (reserve + 16)`, tied constants, startup `X_rt` lemma stub, mechanical arity propagation across 22 files; still unbuilt, needs re-proof/regeneration before merge) |
| `L3.strip` | OBLIGATION | killed-run clause | not started |
| `IsBuiltFrom_φ` | PROPOSED (record in `L3.antt`) | `∃ crates main bytes φ π ρ. IsBuiltFrom ... ∧ program_of ... = p ∧ TableAgree ∧ V ∧ Handshake_code ∧ Cover(ρ,crates)` | new relation, must not edit `Program.antt`; named parameter in `Theorem1.antt`; `L3.antt` defines a toy record (`exec.program ≡ p`, `Check.Valid`, `cert.φ ≡ φ`, `TableAgree`, `Handshake_code`, cover field); `ConcreteT1.leafBuilt : IsBuiltFrom_φ leafProgram leafExec toy_w toy_w 64` and `Vacuity.isBuilt_witness` inhabit it at the leaf; `LeafClose.lcNotUniversalBuilt` refutes the universal `is_built` field over arbitrary `Exec`; `L3Closure` supplies the leaf `l3cLeafHypPointed`/`l3cLeafCore` is_built instances and `l3cNotHypToyL3R`/`l3cNotHypL3R`; `P03Concrete` supplies concrete MIR `Program`s `p0Program`/`puProgram` (not real ELF images); no real `Program`/image inhabitant |
| `TableAgree(φ,w,p)` | PROPOSED (record in `L3.antt`) | single relation binding certificate weight table `φ` to logic table `w` over reachable ids of `p` | `L3.antt` defines `TableAgree φ w p = (g) (f) → p.functions g ≡ some f → φ g ≡ w g` (whole-program agreement); only instantiated as `w := toy_w`; no real `φ`/table relation object |
| `Cover(ρ,crates)` | PROPOSED | all indirect target map entries are functions/instances of `p` | not built (a cover field appears inside `L3.IsBuiltFrom_φ`) |
| `MeetsClaim_φ` | PROPOSED (record in `L3.antt`) | top-level guarantee conditioned on `Handshake_ok`; refusal branch outside claim | `L3.antt` defines a toy record (`Handshake_code`, `NoResidualAbort`, `always_ok`, `ends_well`); launch/host quantifier remains in the L3 composition theorem; leaf inhabitant `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`L3Closure.l3cMeetsClaim`); general no inhabitant |
| `Handshake_code(E,B)` | PROPOSED (record in `L3.antt`) | code relation: preamble checks effective claimed room after `claim_stack` | `L3.antt` defines `Handshake_code exec B` (threshold `B + (entry_bytes + x_rt) + signal_envelope`, `entry_bytes ≡ 16`, `budget ≡ exec.budget`, `fail_status ≡ 125`, preamble positions `claim_at < check_at < settings_at < main_at`); `ConcreteT1.leafHandshakeCode : Handshake_code leafExec 64` and `Vacuity.handshakeCode_witness` inhabit it at the leaf; `LeafClose.lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake` refute the universal field and `lcIsBuiltToHandshake` gives the strongest variant; no real-runtime inhabitant; source-level draft in `D:\rq1-work\runtime-handshake` adds `check_room` and redirects failure to `exit_group(H_FAIL=125)`, unbuilt |
| `Handshake_ok launch host world B` | ASSUMED (abstract parameter in M1; record in `L3.antt`) | run/world premise: effective claimed room after `claim_stack` ≥ `B + E_rt + E_sig` | `L3.antt` defines `Handshake_ok erun B` (`8 ≤ handshake_rsp` and `RoomA erun.input B`) as a launch premise record; no concrete run; `[check]` model-vs-runtime lemma |
| `NoResidualAbort(K,p)` | PROPOSED (record in `L3.antt`) / OBLIGATION | no reachable `heap_overflow`, `table_overflow`, `type_overflow`; `K.may_panic = false`/no reachable `user_abort` | needed for total non-vacuity; design memo `research/no-residual-abort-design-2026-12-23.md`; `L3.antt` defines `AbortEnds`/`Admits`/`NoResidualAbort` and proves `no_residual_{heap,table,type,user}`; `ResidualLedger`/`ResidualLedgerOK`/`ManifestNoResidual` and `manifest_no_residual_ok`; `Vacuity.antt` (92) inhabits `ResidualLedger`/`ManifestNoResidual`; `LeafClose.antt` (80) proves `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` (finite `LcReach`; heap/table/type/user aborts unreachable), closing the leaf instance; `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` is inhabited by `L3Closure.l3cMeetsClaim` (general `MeetsClaim_φ` unknown); `ConcreteT1.leafMayEnd` proves only the positive ending `returned ret0v []` |
| `Side(w,B,params)` / `Side(φ,B,params)` | OBLIGATION (record in `L3.antt`) | closed ℕ side conditions; symbolic in `w`, instantiated at `φ` under `requires` | toy has only literal `≤` premises; `L3.antt` defines `Requires x` (`values ≡ []`) and `Side w B x` (`admitted : Requires x`, `main_fits : w zero ≤ B`) with `side_requires`/`side_budget`; interface in [`p0-budget-interface.md`](p0-budget-interface.md) |
| `E_rt` / `E_sig` | PROPOSED | runtime reserve and signal envelope in `B_root + E_rt + E_sig` | `E_rt` fields proposed; `E_sig` new `[check]`; memo gives no-handler default 0 and xstate-dependent frame sizes (unverified numerics) |
| `RuntimeConfig.main_stack_budget` | PROPOSED | root budget `B_root` for verified `main` | not in main `Budget.antt`/`config.rt`; source-level edit in private copy only (unbuilt); main tree `RuntimeConfig.stack_size` is thread default/claim-path fallback/floor, not root budget |
| `RuntimeConfig.main_runtime_reserve` | PROPOSED | `E_rt` on main's stack | source-level edit in private copy only (unbuilt); `RuntimeConfig::new(reserve)` arity preserved there; policy default CLI flag `--main-stack-budget` (8 MiB, `0` = no check) is a proposal `[check]` |
| `RuntimeConfig` wiring | OBLIGATION | update `Budget.antt`, `runtime/src/config.rt`, `Model`, builders/getters, `codegen/src/program.rt`, `cli/src/arguments.rt`, `proofs.rt`, tests | not done in the main tree; the private copy `D:\rq1-work\runtime-handshake` has source-level edits (config, thread check, CLI flag, specs) and the fixed copy `D:\rq1-work\work-runtime` applies the review fixes at source level (`MainReserveAtLeast`/`counts_main_reserve`, `is_for`/`with_main_runtime_reserve` checks, bootstrap `0 (reserve + 16)`, tied constants, startup `X_rt` lemma stub, mechanical arity propagation across 22 files), but both are unbuilt and unproved; runtime theory lemmas/answer proofs are stale and need regeneration/re-proof before merge |
| model/runtime effective-room lemma | OBLIGATION / `[check]` | from `Launch-valid`/`stack_size_at` to `room_after_claim launch host world`; effective room after `claim_stack` (not raw `RLIMIT_STACK`) | `pick_most`/`pick_sizes` memory caps and `claim_stack` halving can shrink room; `[check]` `B`-relative combination with `entry_rsp`/`r15`; `L3.antt` proves `room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/`handshake_form_b` for the record arithmetic; runtime-handshake report gives the exact inequality in the private copy; `research/runtime-fixes-2026-12-24.md` adds the startup `X_rt` lemma stub (`startup_table_bytes = 3904`, `StartupFitsReserve`, `startup_fits_default`) and constant ties, unbuilt |
| `T_allow`/`Resources` instance | OBLIGATION / `[check]` | concrete `Resources`/`Table ℕ` instance for the full system | `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs closed `modelR : Resources` and `modelT : Table ⦃R = modelR⦄ ℕ` from trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates `allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`; `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`) adds concrete carrier `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level stack-credit link, while the cell-level iff/countermodel (trusted `RattleSep.Proofs.Model` exports only `build_model`; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and the concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; earlier attempt (`StepMatchPossible` hit kernel `ResourceLimit` at 18 and 20 GiB) remain open; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`) |
| `Allow`/H1 guard | PROVED (toy) + model OBLIGATION | `allow_spend`'s `w ≤ m` premise is load-bearing, not a wrapper over unconditional `Ghost.change`; `d_call.spend` consumed | round 3 merged the ghost-cell pile (`Allow` 6: `Allow`, `drop_cells`, `allow_spend`, `Top`, `allow_split`, `allow_rejoin`): pile blocks the restore term, `d_call.spend` has the split form and is consumed by `step_match_enter`/`ResCtx`; residual H1 caveat is the semantic link: `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) constructs the concrete semantic `Resources`/`Table` model instance and instantiates `allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model` (`ResourcesInst` 25 (24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`)), closing the "no semantic model instance" residual; `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`) adds concrete carrier `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSound`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level stack-credit link from `Allow modelT n` to `StackThread.used`/`B`; the cell-level iff/countermodel (blocked: trusted `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and the concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; earlier attempt (`StepMatchPossible` hit kernel `ResourceLimit` at 18 and 20 GiB; call/return semantics are `CtxPossible_call`/`CtxPossible_return`) remain open; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`) |
| `Leading.Leads` / `ResLeads` / `Measure` | OBLIGATION / `[check]` | generic loop/least-fold integration and `α : ℕ → Measure` for symbolic recursion | toy uses finite P1 unrolling and P2 structural recursion instead; `Term.antt` has a finite fuel mirror (`FDeriv`) for P0/P1/P3, not a generic `Measure` |
| `H_dynstack` | OBLIGATION (M2) | `for_scope`/`allocate_stack`/TLS cumulative room in an active frame ≤ that frame's weight | toy excludes these operators; remains an explicit L1/L3 hypothesis; step repertoire must handle them |
| return-slot/interval refinement | OBLIGATION (M2) | toy `used : ℕ`/`Valid` refines to real bytes-plus-return-slot and interval `[lo,hi]` | M1 proves shape only; `[check]` |
| P0 canonical budget syntax | OBLIGATION / `[check]` | canonical closed budget grammar, `w(f)` symbols, `phi_hash`/`side_condition_hash` | P0 is an external dependency; proposed interface in [`p0-budget-interface.md`](p0-budget-interface.md); prototype at [`prototype/budget/`](prototype/budget/README.md) (27/27 tests, Python stdlib, not P0) |

---

## Handshake proposal fields

Proposed in the main tree; `L3.antt` defines record-based `Handshake_code`/`Handshake_ok` and
the handshake arithmetic (`RoomA`/`RoomB`, `E_rt_A = 16 + X_rt`, `E_rt_B = reserve + E_rt_A`)
with `room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/
`handshake_form_b`, but there is no inhabitant and no proof for the real runtime. The
source-level edits in the private copies `D:\rq1-work\runtime-handshake` and
`D:\rq1-work\work-runtime` (reports
[`research/runtime-handshake-impl-2026-12-23.md`](research/runtime-handshake-impl-2026-12-23.md),
[`research/l3-2026-12-24.md`](research/l3-2026-12-24.md),
[`research/runtime-fixes-2026-12-24.md`](research/runtime-fixes-2026-12-24.md)) are **unbuilt
and unproved** and are not part of this repository; the main tree is unchanged. Fields follow
the `handshake` block in [`evaluation-plan.md`](evaluation-plan.md) §11.

| Field | Value | Status |
|---|---|---|
| `mechanism` | `claimed_room_check_after_claim_stack_before_main` | proposed |
| `status` | `proposed_not_proved` | source-level edits only in `D:\rq1-work\runtime-handshake`, `D:\rq1-work\work-runtime` and fresh `work-runtime2` (full 33-file patch + 5 comment markers; unbuilt; **do not merge yet**; `research/runtime-integration-2026-12-26.md`); no proof |
| `min_claimed_room_expr` | `B_root + E_rt + E_sig` | proposed |
| `B_root` | `RuntimeConfig.main_stack_budget` | proposed field; not in main `Budget.antt`; private-copy source adds it, default `0` |
| `E_rt` | `RuntimeConfig.main_runtime_reserve` | proposed field; constants `reserve = 4112` (`Reserve.antt:21–22`), `ENTRY_BYTES = 16`, `BYTES_ABOVE_PATH = 9216` exist; `[check]` exact `B`-relative algebra |
| `E_sig` | signal-handler envelope; `0` when no handlers subscribed | new `[check]`; handler stack not strictly checked (`CLAIM.md` L12); memo default no-user-handlers `E_sig = 0` |
| `reserve_bytes` | `4112` | existing; already covers vDSO page (`DETAILS.md:46` assumes 4088); do **not** add 4088 again |
| `entry_bytes` | `16` | existing `ENTRY_BYTES` (`thread.rt:33–34`) |
| `bytes_above_path` | `9216` | existing `BYTES_ABOVE_PATH` (`launch.rt:40`); above verified `main` entry `rsp` |
| `outcome_on_failure` | `H_fail_exit_excluded_from_claim` | H1 in [`design-decisions.md`](design-decisions.md) D2; no reserved numeric status exists (`main` may return any `u8`) |
| `handshake_refusal_excluded_from_claim` | `true` | H1; refusal is a pre-main launch-failure outcome, no correctness claimed |
| `Handshake_code(E,B)` | code relation: preamble checks effective room after `claim_stack` before `run_main`/`call main` | obligation; not proved; private-copy source emits `check_room` and `exit_group(H_FAIL=125)` (unbuilt); `work-runtime` fixes the review items at source level (unbuilt) |
| `Handshake_ok launch host world B` | run/world premise: effective claimed room ≥ `B + E_rt + E_sig` | abstract parameter in M1; not proved |
| `handshake_calls` | `["sysinfo", "getrlimit", "rt_sigprocmask(arg0=3)", "rt_sigaction", "exit_group"]` | existing startup calls per runtime notes; check adds no new syscall |
| `new_syscalls` | `[]` | proposed; check uses already-emitted calls |

Handshake notes:

- Check the **effective claimed room after `claim_stack`** (distance from entry `rsp` to
  `r15`, or claimed span minus top slack, as the runtime-spec lemma proves), not raw
  `RLIMIT_STACK`: `pick_most`/`pick_sizes` cap by memory/swap and `claim_stack` halves `r12`
  on refusal. Compare against `B_root + E_rt + E_sig` in checked unsigned arithmetic; on
  failure `exit_group(H_fail)` before `main`. Redirect `claim_stack`'s failed path
  (`Runtime::Overflow` breakpoint today) to the same exit. Do not use an `mmap` stack switch
  for `main`.
- `E_rt` components known today: thunk 8 bytes, `reserve = 4112` (already covers vDSO page
  and two words + return address), `ENTRY_BYTES = 16`, initial slack `BYTES_ABOVE_PATH =
  9216` above `main` entry; runtime helpers below `r15` ≤ 16 bytes or a clock page. Which
  combine below `entry_rsp` with `r15` is the `[check]` algebra in
  [`runtime-notes.md`](runtime-notes.md) §4.4; `B_root` is defined against the `rsp` at
  verified `main` entry.
- `RuntimeConfig.stack_size` remains the thread default and claim-path fallback/floor, not
  the root budget. `main_stack_budget`/`main_runtime_reserve` are new fields; keep
  `RuntimeConfig::new(reserve)` arity so callers compile; proposed CLI flag
  `--main-stack-budget` (default 8 MiB, `0` = no check) is a policy proposal `[check]`. The
  private-copy source edits implement the fields/check/flag but are unbuilt; runtime theory
  lemmas and proof scripts there are stale.
- `Handshake_code(E, B)` (code relation) and `Handshake_ok launch host world B` (run/world
  premise) are distinct and must not be conflated. `IsBuiltFrom_φ` carries
  `Handshake_code`, not `Handshake_ok`.

---

## What this manifest does not claim

- No real RQ1 theorem (`Theorem 1` / restricted form) is proved; no `⊢_res^w p : K@B` over
  real MIR `Program`. The restricted statement `Theorem1.antt` (16) is in the main library at
  1906 declarations in 41 modules, with `Theorem1Closed.antt` (12), `Theorem1L3.antt` (7),
  `ConcreteT1.antt` (87), `PortR2.antt` (124), `LeafClose.antt` (80), `L3Closure.antt`
  (54 at HEAD `393189d`; 52 at `f529373`; 49 at `aaabd75`; adds `l3cMeetsClaim_gen` + projections, then `l3cMeetsClaim_gen_K` + `l3cMeetsClaim_always`), `P03Concrete.antt` (96 at HEAD; 83 at `4c6d887`; adds formal blocker package for old `codeP1`–`codeP3`), `H1Link.antt` (36 at HEAD; 34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`, then `AllowSoundSt_of_credit` as cheaper direct tuple proof on 2026-12-29), `ResK.antt` (43), `ResKModel.antt`
  (14), `ResKReplay.antt` (5), `ResKLeaf.antt` (1), `H1StepMatch.antt`
  (9), `H1StepSound.antt` (2), `L2SimBridge.antt` (5; `brMirCallsStep` `pub`), `L2SimBudget.antt`
  (2: `callFitsState_brMirCallsStep`, `runB_step_match`; `pub mod L2SimBudget` in `Lib.antt`),
  `L2SimValidR.antt` (1),
  `L2SimValidRLeaf.antt` (1), `L2SimHalting.antt` (17), `TableWitness.antt` (18) and
  `LeafK.antt` (25: arbitrary-`K` closed leaf theorem under `KZeroOK K` and
  `K.total ≡ some A`, plus `TableWitness` `twRun` embedding and arbitrary-`K` table-ending
  corollaries); it is conditional on `T1Hyp.has_res`
  (arbitrary `K`; `has_res` is proved for `K_toy` over `InToyR` in `PortR.antt`, for every `K`
  with `KZeroOK K` in `ResK.antt`, and, vacuously, under legacy `InToy`, which
  `ToyProgram.intoy_uninhabited` proves has no inhabitant),
  `IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`,
  and the named `L2Model`/`L3Model` (or `L2ModelR`/`L3ModelR`) lemmas; `theorem1_l3_toy`/
  `theorem1_leaf_toy` (and `theorem1_l3_toy_R`/`theorem1_leaf_toy_R`) are conditional on
  model names and run premises (`Vacuity` proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty);
  `ConcreteT1`/`PortR2`/`LeafClose`/`L3Closure` give concrete leaf instances of `Exec`/`Handshake_code`/`IsBuiltFrom_φ`/
  `SequentialSubset`/`RunOf`/`EnvLedger`/`FairNonKilled`/`Handshake_ok`/`LeafHypPointed`/`T1CoreR`/`MeetsClaim_φ`
  (`l3cSequential`/`l3cMeetsClaim`/`l3cLeafHypPointed`/`l3cLeafCore`), and `P03Concrete` gives the
  concrete non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/
  `pu_keep_R` for all `B`/`puHasRes` while proving old `codeP0`–`codeP3` blocked (P0 by
  `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3 blockers documented; P0–P3 threshold realizations
  unachieved); `PortR2`'s
  `theorem1_leaf_toy_R_core` leaves only `NoResidualAbort K_toy leafProgram`, and
  `theorem1_leaf_toy_R` also exposes universal `is_built`/`handshake_code` over `Exec`;
  `L3Closure.antt` (52 at `f529373`; 49 at `aaabd75`) refutes `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf
  (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`/`l3cNotL3ModelL3R` via
  `l3cErunAbort`), refutes the universal `(p : Program) → SequentialSubset p`
  (`l3cNotUniversalSequential`), supplies returned-run-restricted `L3ModelL3R`/legacy witnesses
  (`l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`) and re-exports
  `l3cLeafConcl` (`l3cTheorem1_leaf_from_L3m_only`/`l3cTheorem1_l3_toy_R_leaf`/
  `l3cLeafFromL3_empty`), while unrestricted legacy `L3ModelL3` at the leaf is not refuted and
  arbitrary-program `L3ModelL3R` stays open;
  `LeafClose.antt` (80) closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`),
  refutes the universal `is_built`/`handshake_code` fields (`lcNotUniversalBuilt`/
  `lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`, strongest variant
  `lcIsBuiltToHandshake`), supplies concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/
  `lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves the fully closed
  `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep` (no remaining hypotheses
  beyond `R`, `T`, `it`); `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed;
  `replay_keep_BE`/`has_res_old_keep_BE`/`replay_has_res_old` (legacy modules) need the
  old-only premise, while `PortR2.replay_step_R` replays every toy step as `OldStepBE`
  (table exhaust as old `table_exhausts`); `KeepBE.replay_has_res(_fair)` and
  `PortR2.replay_has_res_R`/`replay_has_res_fair_R` give per-run `Keep_BE` clauses under
  `NotStackExhaustStep`; `keep_BE_false`/`keep_BE_R_false` show unrestricted `Keep_BE`/
  `Keep_BE_R` false (`Vacuity.keepBE_leaf_false` for `leafProgram` without `InToy`);
  `PortR2.leaf_keep_toyw_R` and `witness_fails_keep_BR_leaf` pin the leaf `Keep_BR` threshold
  at `B = 64`; the theorem does not derive a completed run beyond `Keep_B`'s ending witness.
- `L3.antt` defines toy records for `IsBuiltFrom_φ`, `TableAgree`, `MeetsClaim_φ`,
  `Handshake_code`, `Handshake_ok`, `NoResidualAbort`, `Side`, `Requires`, `RunOf`,
  `EnvLedger`, `FairNonKilled`, `SequentialSubset`, `ResidualLedger` and proves small lemmas
  (`room_A_to_B`/`room_B_to_A`/`room_equiv`/`main_entry_plus_8`/`main_entry_slack`/
  `handshake_form_b`/`side_requires`/`side_budget`/`no_residual_*`/`manifest_no_residual_ok`);
  `ConcreteT1`/`Vacuity`/`PortR2`/`LeafClose` give leaf instances of `Exec`/`Handshake_code`/
  `Handshake_ok`/`TableAgree`/`IsBuiltFrom_φ`/`Requires`/`Side`/`EnvLedger`/`FairNonKilled`/
  `ResidualLedger`/`ManifestNoResidual`/`MIRRun`/`FairMIR`/`IsFair`/`Starts_B`, while
  `L3Closure` inhabits `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`),
  `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`) and `SequentialSubset
  leafProgram` (`l3cSequential`), and supplies returned-run-restricted `L3Model` witnesses
  (`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`), while general `MeetsClaim_φ`/`L3Model`
  have no inhabitant (`L3ModelL3R` is refuted at the leaf and unrestricted legacy `L3ModelL3`
  at the leaf is not refuted) and
  no real `Program`/ELF/run inhabitant exists; no real `V(φ,E,π,ρ)` or `Cover(ρ,crates)` exists.
- No ELF binary, proved x86 checker, analyzer, runtime preamble, `RuntimeConfig` change in
  this repository, or executable evaluation exists. The private copies
  `D:\rq1-work\runtime-handshake`, `D:\rq1-work\work-runtime` and fresh
  `D:\rq1-work\work-runtime2` have source-level edits only (unbuilt, unproved;
  `work-runtime2` carries the full 33-file patch + 5 comment markers and still needs the
  Linux/Bazel rebuild, exit-125 `Prepares` case, `TheConstants` listing copy, proof
  regeneration and refusal-path test; **do not merge yet**; see
  `research/runtime-integration-2026-12-26.md`); `research/real-elf-2026-12-26.md` records
  that no ELF was produced (debug `antt.exe` exceeds the 12 GiB cap; x86-model extracted and
  mounts ported in `work-elf`); `witnesses/` has surface-syntax-checked candidates only (not
  compiled/proved/run). The Python 3 stdlib `rq1-stack-cert/1` checker prototype at
  `prototype/cert-checker/` (**838/838 tests, no skips**; round 10 + red-team round 10 + red-team round 10b + red-team round 10c + red-team round 10d: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9; round 10b (+15 tests), round 10c (+18 tests, 4 soundness bug classes fixed) and round 10d (+32 tests, 8 finding groups fixed); 2026-12-29 round 7 + red-team + round 8: constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32, real-ELF RELRO/dynamic/symbol shapes +38, hardening folded const-index restore + component-wise rbp widening + manifest/CODES audit +30, red-team fixes +19+29, round 8 bitwise/not/neg/imul constprop + decoder forms + deterministic fuzz +22+21+10, E7 prep `scripts/e7_real_elf_prepare.sh` + `backend_forms_pie` fixture +9; 2026-12-27 round 6: sound intra-block constant propagation, 32 new tests in `tests/test_index_constprop.py` — decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single `_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts unknown); `analyzer.py` docstring-only; 3 stale no-propagation expectations in `tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256 `48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB never stack-folded, folded spilled-slot restores `unsupported_dynamic`; 2026-12-27 round 5: 8 new tests — 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`, 1 in `tests/test_tooling.py`: 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended const-index folds pinned, high-bit zero-extension store rejects `access_above_entry`, REX.W `C7 -1` disp -24/depth 56/bound 64, partial/copy writes still kill and reject `indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack with escape tracking preserved while provenance index still rejects `indexed_stack_access`, checker.py docstring-only; fixture 12 certified functions mir 0..11 (`const_index_fold` @0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740 -> `indexed_stack_access` at 0x1750), TEXT_SPAN 0x800, `tests/test_hardening_round3.py` manifest ids 0..11; round-5 limits: constants only from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets); 2026-12-27 round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py` — `Instr.const_imm` for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses` with kill/clear rules, `_s64`-reduced folding of `c*scale` into exact stack displacement via `_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`; limits: full-width immediate movs only per straight-line segment, no copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets; 2026-12-27 round 3 hardening: 13 tests in `tests/test_hardening_round3.py` — fixed-seed deterministic differential on 160 structured + 100 unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found; canonical JSON, ELF64 reader, x86-64 decoder subset,
  `V(E,C)` with corrected budget arithmetic, interval post-fixpoint, probe policies, 52
  codes, reference analyzer for small fixtures; 2026-12-27 round 2: P2 window transient call
  dip, `0F AE E8/F0/F8` fences + `0F AE /7` clflush, 12-function ELF fixture + probes mir
  12..18, 22 tests in `tests/test_forms_round2.py`; 2026-12-27 widening/forms round: bounded
  threshold widening `WIDEN_AFTER = 64` ladder to `MAX_PHI`, per-component snapping,
  phase-2 post-fixpoint unchanged; `shld`/`shrd` `0F A4/A5/AC/AD`, `movbe` `0F 38 F0/F1`,
  `crc32` `F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`; indexed operand metadata
  `index_reg`/`scale`/`sib_base_reg` with `base_reg`/`mem_kind` shape preserved;
  shared-resolver reject codes `indexed_stack_access` and `stack_ptr_escape`; `enter`/`ret
  imm16` still `unsupported_instr` with exact reasons; Rattle end-to-end fixtures; 45 new
  tests in `tests/test_widen_and_forms.py`; `tests/test_certcheck.py` unchanged; 2026-12-27
  tooling round: strict
  `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job` analyzer
  driver, canonical `rq1-stack-cert-manifest/1` sidecar with `parse_manifest_bytes`/
  `verify_manifest_bytes`, `certcheck/emit_cli.py` `emit|verify|verify-manifest`, 20 new tests
  in `tests/test_tooling.py`, deterministic byte-built x86-64 ELF64 static PIE fixture
  `tests/fixtures_elf/rattle_shapes_pie.elf` (16384 B, sha256 `48819adf...`; 12 certified
  functions mir 0..11 + probes mir 12..18, text span 0x800, plan `bc978e60...`; 12 remaining real-Rattle-ELF rejection points); hardened
  2026-12-26 with Rattle frame shape
  (`LeaStackAddr`, non-VEX `movaps`/`movapd`, above-entry callee-saved frame saves protecting
  return slot `[0,8)`, matched `mov rsp,reg` restores, analyzer rbp intervals), analyzer
  intra-function jump-table CFG edges for resolved `jmp [rip+slot]` read-only slots, explicit
  probe witnesses for matched restore drops >= 4096, decoder forms, P2 window in
  claim/explicit, dynamic-edge tests and synthesized realistic PIE/backend-shaped ELF
  fixtures, 64-bit `mov GPR,rsp` copy origins, spilled stack-pointer restore provenance with
  exact static rsp drift, targeted rbp fallbacks, cross-base spilled restore slots via the
  tracked in-block rbp-rsp gap and exact static rsp drift, `LeaStackAddr`-derived stack
  access resolution, 64-bit `mov GPR,rbp` copy origins, and provenance-preserving pointer
  arithmetic (exact 64-bit add/sub reg,imm incl. accumulator 05/2D, lea reg,[reg+k], inc/dec,
  pure 64-bit mov reg,reg copies) feeding accesses, matched restores and spilled-slot origins,
  rbp-Top gap fallback for rbp-based accesses/restores/spilled slots with P2 window delta
  `-(gap + disp)` (unmatched rbp Top still `fp_unknown`), decoder neutral integer codegen
  forms (xchg accumulator 90–97, cbw/cwde/cdqe, cwd/cdq/cqo, lahf, wait, endbr64, multi-byte
  nop), explicit `Leave` for C9 (transfer `rsp := rbp; pop rbp`, depth `rbp_depth - 8`, rbp Top,
  saved-rbp read bound `rbp_hi + 8`, rbp-Top gap fallback, non-singleton interval bounds, P2
  window drop accounting, P3 explicit probe requirement/synthesis via `_leave_drop_amount`),
  RIP-relative/absolute non-branch memory metadata (`mem_kind="mem_rip"/"abs"`, `base_reg=None`,
  Neutral with width/read/write/dest/store; branch RIP handling unchanged), and push r/m64
  memory / pop r/m64 register-memory forms with stack bounds, red-zone, `fp_unknown` gap
  fallback and spilled-restore matcher abort on memory pop) is a behavioral reference model only,
  with known gaps (`enter` (C8) and `ret imm16` rejected, privileged/runtime forms rejected,
  non-constant indexed stack-derived accesses rejected `indexed_stack_access` (constant-index
  folding for full-width immediate movs in round 4), post-escape non-stack reads
  rejected `stack_ptr_escape` (straight-line-segment scoped; non-indexed `push qword [reg]`
  through provenance still Neutral; storing rsp/rbp itself is not escape), non-exact/unknown
  pointer arithmetic, drift through unknown writes, no proved x86 checker); it is not the proved checker and does not
  discharge `L2.decode`/`V_sound`. The `artifact/` package skeleton at
`artifact/` (commit `9cc291f`: `verify.py`, `reproduce.ps1`, `manifest.json`,
`checksums.sha256`, README; refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`)) only packages the non-AnTT checks and a §11-shaped v0 manifest skeleton.
The evaluation harness at
  `prototype/eval/` is a **dry-run** skeleton (E1'–E12': 125 rows, 69 pass, 0 fail, 56 blocked;
  parses a captured 753/15 check log, never invokes `antt`; deterministic manifest generator);
  its rows are harness-shape checks, not paper evaluation results and not an E1–E10 execution.
- No residual channel is closed for the real system. `stack_overflow` is *formulated* for the
  toy subset (`Keep_B` forbids `StackFault`/`aborted stack_overflow`), and `HasRes.antt` (90)
  proves `has_res : InToy p code → ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B`
  for `K_toy` (O2 `ToyRes`/`toy_res_of_toycode`, O5 `theight`/`run_terminates_toy2` with no
  `RootFuel`, O6 `ending_toy`, O7 `has_res_toy`/`has_res_HasRes`), but
  `ToyProgram.intoy_uninhabited` proves legacy `InToy` has no inhabitant, so those are vacuous;
  `InToyFix.antt` (62) defines inhabited `InToyR` (`leafInToy`, `leafInToyTables`,
  `leafResProof`, `wrap_res`, `code_adm`/`ToyCodeA`/`CodeAdm`); `PortR.antt` (171) ports the
  match/HasRes layer to `InToyR` (`has_res` for `K_toy`, concrete `leaf_keep_R`/
  `leaf_keep_tables_R`), while `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`;
  `ConcreteT1.antt` (87) gives a concrete 4-step leaf run (`leafStarts`/`leafRun`/`leafFair`/
  `leafRuns`) and `leafKeepConcrete`; `P03Concrete.antt` (83, commit `4c6d887`) proves old
  `codeP0`–`codeP3` blocked (P0 by `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3 blockers
  documented) and supplies a new non-empty-argument `InToyR` inhabitant `puInToy` with
  `puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes` (P0–P3 threshold realizations
  unachieved); `Vacuity.antt` (92) proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/
  `HypToyL3` empty, `Keep_BE` for `leafProgram` empty for all `K`/`B` (`keepBE_leaf_false`),
  `Keep_B` at `B = 0` empty (`keepB_leaf_zero_false`), leaf `henter` empty, and `HasRes`/
  `HasResNoFaults` inhabited only vacuously. `L2Sim.antt` proves
  `valid_sound_to_no_stack_fault` conditional on `L2Sim`; `L2SimInhabit.antt` (47) inhabits
  `L2SimInhabit.l2simCall` is degenerate (`callR` constant, pure-stutter `stutterRun`); `L2SimHalting.antt` (17, `394d91a`) adds the non-degenerate halting `l2simHalting` over `ConcreteT1.leafRun`/`L2SimInhabit.callRun`, `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits` and `haltingClosure`; `L2SimBridge.antt` (5) adds the generic all-step `flat_run_call_fits`/`flat_run_indirect_call_fits` under explicit `FlatCallBudget`/`FlatCallBudgetIndirect` guards (guard derivation from a run reverted at the 18 GiB cap; canonical `brMirCallsStep` only); `L2SimValidR.antt` (1) ports B4 to `InToyR` (`valid_sound_to_no_stack_fault_R`) and `L2SimValidRLeaf.antt` (1) gives its concrete leaf instance (flat call-budget guard derivation, actual-`RunB` step correspondence, all-time `CallFitsRun` and compiled flat/tree correspondence still open);
  `Replay.antt` (85) proves `replay_step`/`replay_run` conditional on `NotStackExhaustStep`/
  `NoSpawnStep`/`CallFits`/`FairMIR` and adds `OldBy`/`OldMIRStep`/`replay_by_old`/
  `replay_step_old`; `KeepBE.antt` (89) proves per-run `replay_run_res`/`replay_has_res`/
  `replay_has_res_fair` (four `Keep_BE` clauses, no old-only premise/`CallFitsRun`/
  `NoSpawnStep`, conditional on `NotStackExhaustStep`), `old_to_nse`/`toy_nse_to_old`, credit
  `CallFits`, the `IsFair` → `FairMIR` → `FairBE` bridge, and `keep_BE_false` (unrestricted
  `Keep_BE` is false as stated); `Theorem1Closed.antt` (12) proves `replay_keep_BE` and the
  old-only bridge (`has_res_old_keep_BE`, `replay_has_res_old`); `Theorem1.antt` (16) adds
  `T1Hyp_close`/`theorem1_restricted_closed`; `Theorem1L3.antt` (7) adds `l2model_l3`/
  `theorem1_l3`/`theorem1_l3_toy`; `LeafClose.antt` (80) proves `lcLeafNoResidual`, refutes
  the universal `is_built`/`handshake_code` fields, supplies concrete leaf `lcMirRun`/
  `lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`, and proves
  the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`;
  `ResourcesInst.antt` (25) constructs concrete `modelR`/`modelT` from
  `build_model (a_table ℕ zero)` and instantiates the `Allow` moves, `res_ret_model`,
  `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model` and
  `has_res_model` (model-only; legacy `InToy` remains vacuous; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)); `H1Link.antt` (34 at `f529373`; 33 at commit `76e1a9f`; adds `AllowSoundSt_used`, with `AllowSoundSt_of_credit` reverted at 18431.5–18431.9 MB allocation failure) adds concrete
  carrier semantics `AllowHolds n g` on `modelR.Carrier`, `AllowPossible`/`allow_possible`,
  carrier moves, credit `AllowCredit_calls`/`AllowSound`/`AllowSoundSt`/`AllowSoundSt_calls`/
  `model_live_sound` and the `Saved`/`CtxPossible` split/rejoin invariant, proving the
  possibility-level stack-credit link from `Allow modelT n` to `StackThread.used`/`B`; `L3Closure.antt` (52 at `f529373`; 49 at `aaabd75`) refutes
  `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf, inhabits `LeafHypPointed`/`T1CoreR`/
  `SequentialSubset leafProgram`/`MeetsClaim_φ` at the leaf, supplies returned-run-restricted
  `L3ModelL3R`/legacy witnesses and re-exports `l3cLeafConcl`.
  Closure is not established: `HasRes` for arbitrary `K` without a K-side `ensures` assumption
  (with `KZeroOK K`, `ResK.has_res_K`/`HasResR_K` prove it; unrestricted arbitrary-K `HasResR`
  is refuted at the leaf by `hasresR_leaf_K_bad_false`); `Replay`/`KeepBE`/
  `Theorem1*` still take the uninhabited legacy `InToy`; old `codeP0`–`codeP3` have no
  concrete `InToyR` inhabitants (`P03Concrete` proves P0 blocked, documents P1–P3 blockers,
  and supplies a new non-empty-argument `puInToy`; P0–P3 threshold realizations unachieved);
  `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed
  (universal fields false over arbitrary `Exec`); legacy
  `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`; arbitrary-program
  `L3ModelL3R`/`HypToyL3R` are open and unrestricted legacy `L3ModelL3` at the leaf is not
  refuted; `NotStackExhaustStep` is not
  derivable from `InToy`/`ToyCode` alone; executable/MIR correspondence is open; the generic
  all-step `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled flat/tree simulation are
  open (`L2SimHalting.antt` 17 proves the non-degenerate halting `l2simHalting` over
  `leafRun`/`callRun`, `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits` and
  `haltingClosure`); the `valid_sound` → `Keep_B` link is open; general
  `MeetsClaim_φ`/`L3Model` are unknown beyond the leaf instances; the H1 semantic link
  `Allow modelT n` ↔ `StackThread.used`/`B`/`w` is proved at the possibility/credit level by
  `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`: `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves,
  `AllowCredit_calls`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`, `Saved`/
  `CtxPossible` split/rejoin invariant), with the cell-level iff/countermodel (blocked:
  `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/`table_at`
  private; exact needed trusted lemma in `research/h1-link-2026-12-25.md`) and
  concrete-state `AllowSound` (specific carrier state `g`) threading
  (`StepMatchPossible`/`StepBMatchPossible` are proved in `H1StepMatch.antt` 9, model-level
  `AllowSoundSt` threading in `H1StepSound.antt` 2; split route green; call/return semantics are
  `CtxPossible_call`/`CtxPossible_return`) still open (all four P-code tables have
  concrete `ResProof`/`ResRow` instances at `modelT`: `P0_model`–`P3_model`, `rowP0_model`–
  `rowP3_model`); the 1735 batch adds `ResourcesInst` +1 (24 → 25: `P2_universal_model`, with
  `Toy.P2_universal` now `pub`), so universal P2 at 8256 is added as `P2_universal_model`
  (`Toy.P2_universal` is now `pub`); no concrete inhabitants exist for `Exec`/
  `Handshake_code`/`IsBuiltFrom_φ`/`SequentialSubset`/`RunOf`/`InToy`/
  `ResProof` in `Theorem1L3` itself (`ConcreteT1`/`Vacuity`/`LeafClose`/`L3Closure` give leaf
  instances; `NoResidualAbort` is closed at the leaf by `lcLeafNoResidual`); `project_run`
  gives only a local `ErasedRun`. Stored
  negative fixtures, the universal P2 threshold, root credit and `used_eq` are proved at the
  toy level. Valid-level branch-jump rejection, the positive probed-`sub` `Valid` fixture,
  absolute-page `pages_covered_abs` and path-level `probe_sequence_run` are proved.
- No concrete semantic `Resources`/`Table` model instance is constructed *outside* the toy
  library; `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`) now constructs
  closed `modelR : Resources` and `modelT : Table ⦃R = modelR⦄ ℕ` from trusted
  `RattleSep.Proofs.Model.build_model (a_table ℕ zero)` and instantiates `allowModel`/
  `allowModel_zero`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model` (plus ground
  96/32 moves), `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–
  `rowP3_model`, `leaf_keep_R_model` and `has_res_model`, closing the H1 audit residual "no
  semantic model instance"; the `Allow`/H1 guard is structural in the ghost algebra (`Allow` 6
  declarations, split/rejoin and consumed `spend`), `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`) adds the
  concrete carrier semantics and the possibility-level credit link (`AllowHolds`/
  `AllowPossible`/`allow_possible`, carrier moves, `AllowCredit_calls`/`AllowSoundSt`/
  `model_live_sound`, `Saved`/`CtxPossible` call/return invariant), while the cell-level
  iff/countermodel and the concrete-state `AllowSound` (specific carrier state `g`) threading (the all-constructor `StepMatchPossible`/`StepBMatchPossible` wrappers are proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` threading in `H1StepSound.antt` 2; earlier attempt (`StepMatchPossible`
  hit kernel `ResourceLimit` at 18 and 20 GiB) remain open; the 1735 batch adds universal P2 at
  8256 as `P2_universal_model` (`Toy.P2_universal` is now `pub`). `Term.antt`, `Witness.antt`,
  `Theorem1.antt`, `Theorem1Closed.antt`, `Theorem1L3.antt`, `L3.antt`, `L2Sim.antt`,
  `Replay.antt`, `HasRes.antt`, `ToyProgram.antt`, `L2SimInhabit.antt`, `InToyFix.antt`,
  `KeepBE.antt`, `ConcreteT1.antt`, `PortR.antt`, `Vacuity.antt`, `PortR2.antt`,
  `LeafClose.antt`, `ResourcesInst.antt`, `L3Closure.antt`, `P03Concrete.antt`,
  `ResK.antt`, `H1Link.antt`, `H1StepMatch.antt`, `H1StepSound.antt`, `L2SimHalting.antt`,
  `ResKModel.antt`, `ResKReplay.antt`, `ResKLeaf.antt`, `L2SimBridge.antt`, `L2SimBudget.antt`,
  `L2SimValidR.antt` and `L2SimValidRLeaf.antt` and `TableWitness.antt` and `LeafK.antt` are in
  the main library and included in the 1887 count (`L2SimBudget` additions at `ca72f75`, on
  `Term`/`L3Closure`/`H1Link` misc2 additions at `f529373`); `research/drafts/` holds only historical isolated-check
  snapshots.
- This document is hand-authored design-stage text, not the P3.5 generated manifest. The
  `phi_hash`, `side_condition_hash`, `certificate_hash`, `proof_manifest_sha256` and other
  `null` fields will be populated only by the real build/checker/proof pipeline.
