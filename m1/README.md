# M1 toy library — `RattleStack` (AnTT)

Status: **partial M1 kill-gate artifact; M1 is not green.** This directory holds the AnTT
toy library that typechecks under the Rattle tree at commit `3237c14` (commit dated
2026-12-17). The library admits **1915 declarations in 41 modules** at HEAD `e54370b` (library commit `942249a` `sw-lemmas` + `sw-lemmas2` + `sw-lemmas3`; round 0: 180; round 1:
220; partial round-2 baseline: 239; round 2: 279; round 3: 457; then L3 507, L2Sim 561,
Replay 640, HasRes 729, Theorem1 16 + Theorem1Closed 14 + Theorem1L3 7 → 753; then
ToyProgram 35 + L2SimInhabit 47 → 835; InToyFix 60 → 895; KeepBE 89 + Replay +6 + HasRes +1 +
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
TableWitness`) → **1851 at 39 modules**; then LeafK.antt 25 (new module, `Lib` adds `pub mod
LeafK`; visibility-only `pub` marks in `ResK` 2 and `TableWitness` 5) → **1876 at 40
modules**; then misc2 +9 (Term 70 → 75, L3Closure 49 → 52, H1Link 33 → 34; no new module,
`Lib.antt` unchanged) → **1885 at 40 modules**; then L2SimBudget.antt 2 (new module,
`Lib` adds `pub mod L2SimBudget` → 40 `pub mod` exports + `Lib` = 41 modules; visibility-only
`pub` mark on `L2SimBridge.brMirCallsStep`) → **1887 at 41 modules**; then 2026-12-29 additions:
`L3Closure` +2 (52 → 54: `l3cMeetsClaim_gen_K` arbitrary-claim constructor + `l3cMeetsClaim_always`
projection; `l3cMeetsClaim_gen` unchanged), `LeafK` +1 (25 → 26: `theorem1_leaf_K_erun_ok`),
`H1Link` +1 (34 → 35: `AllowSoundSt_of_credit`), then proof6 `AllowSoundSt_calls_used` (35 → 36; report `research/proof6-2026-12-29.md`), `Term` visibility-only `pub` marks
`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` (0 new declarations), `P03Concrete` +13
(83 → 96: formal blocker package for old `codeP1`–`codeP3` — `toyA_call_const`,
`codeP1_zero_shape`, `codeP2_zero_shape`, `codeP2_base_shape`, `codeP2_rec_shape`,
`codeP3_zero_shape`, `codeP1_enter_required`, `codeP2_enter_required`,
`codeP3_enter_required`, private `res_root_not_fault`/`res_at_call_next`, public
`res_no_fault`/`res_no_handled_call`, pub `pc_no_toyA_at_call` and proof6 pub `p0_not_intoy_nil`; old `codeP1`–`codeP3`
structurally impossible with concrete MIR `Program`, P0 still blocked by `p0_not_intoy_nil`,
`puInToy` remains), `L2SimBridge` +1 (5 → 6: `flatCallBudget_of_succ`) plus visibility-only
`pub` marks `StackMachine.project_step`/`stepB_erased`/`project_run`/
`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used` (failed/reverted
`L2SimBudget.project_calls_callFits` — `memory allocation of 4718592 bytes failed`, peak
18429.4 MB, reverted byte-for-byte) → **1906 at 41 modules** (`Lib.antt` still 40 `pub mod`
exports + `Lib` = 41); then 2026-12-30 `sw-lemmas` adds 3 public lemmas (`L2SimBridge` 6 → 8:
`callFitsState_calls`/`callFitsState_calls_of_le`, canonical direct call-step `CallFitsState`
iff the stack-credit guard `st.used + w callee.id ≤ B`; `H1Link` 36 → 37: `AllowSoundSt_credit`
projecting `(n : ℕ) × (st.used + n ≡ B)` from `AllowSoundSt`; report
`research/sw-lemmas-2026-12-30.md`) → **1909 at 41 modules**; then 2026-12-30 `sw-lemmas2` adds
3 public lemmas (`H1Link` 37 → 38: `AllowSoundSt_used_credit` transporting the credit equation
along `st.used ≡ st'.used`; `H1StepSound` 2 → 4: `stepMatch_AllowSoundSt_credit`/
`stepBMatch_AllowSoundSt_credit` projecting `(n : ℕ) × (st'.used + n ≡ B)` from the post-step
match-soundness results; report `research/sw-lemmas2-2026-12-30.md`) → **1912 at 41 modules**; then 2026-12-30 `sw-lemmas3` adds
3 public lemmas (`H1Link` 38 → 39: `AllowSoundSt_calls_credit` projecting `(n : ℕ) × ((st.used + w) + n ≡ B)` after a guarded spend; `H1StepSound` 4 → 6: `stepMatch_used_le`/
`stepBMatch_used_le` post-step `st'.used ≤ B` bounds; report `research/sw-lemmas3-2026-12-30.md`) → **1915 at 41 modules**, per-module `H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8; unused imports trimmed at
`2f972ab` (890 unused names in 29 files, `use` lines only, 0 declaration changes, 0 warnings);
verified at HEAD `e54370b` (library `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 on `0773c1c` docs on `393189d` on `2f972ab` on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on
`07276ef` on `1737bfa` on `0034605` on `66ca182` on `7a793f8` on `25465b6` on `d5b4e30` on
`ed3fd28` on `7826f32` on `a908441` on `71713cc` on `d29e743`), docs/artifact at `e54370b`,
2026-12-30; **0 warnings**, peak process/job 18431.2 MB at
the 18.0 GB cap; no memory headroom recovered). Round 3
(2026-12-24, commit `5d4a10b`) merged `Term.antt` (70), `Witness.antt` (57) +
`Theorem1.antt` (13), the `Allow` ghost-cell pile with `Top`/`allow_split`/`allow_rejoin`
(Allow 2 → 6), and the L2 additions (Check 81 → 111, Toy 120 → 124);
`ResJudge.d_call.spend` has the split form consumed by `ResCtx`/`step_match_enter`. Four
further modules landed on 2026-12-24: `L3.antt` (50, `7dc9e27`), `L2Sim.antt` (54,
`98f051d`), `Replay.antt` (79, `0409a1e`) and `HasRes.antt` (89, `97877a3`, which proves
`has_res` for `K_toy`). The 989 batch adds `ToyProgram.antt` (35, `9e0d50b`, concrete leaf
`Program` and `intoy_uninhabited`), `L2SimInhabit.antt` (47, `9e0d50b`, degenerate `l2simCall`
inhabitant), `InToyFix.antt` (60, `503de89`, inhabited wrapper-aware `InToyR`, `leafResProof`)
and `KeepBE.antt` (89, `503de89`, per-run `replay_has_res`, `IsFair` bridge, credit
`CallFits`, `keep_BE_false`), with `Replay` 79 → 85, `HasRes` 89 → 90, `Theorem1Closed`
14 → 12. The 1341 batch adds `ConcreteT1.antt` (87, `ff8908f`: concrete 4-step leaf run
`leafRun`/`leafStarts`/`leafFair`/`leafRuns`, `leafKeepConcrete`, concrete leaf `ResProof`s
and L3 fields, `T1HypR_toy`/`leafHypR_from`, `leafHypToyL3_uninhabited`, `theorem1_leaf_toy`),
`PortR.antt` (171, `a116825`: `InToyR` port of `step_match`/`run_match`/`root_lm`/`HasRes`/
`has_res` with concrete `leaf_keep_R`/`leaf_keep_tables_R`) with `InToyFix` 60 → 62
(`ToyCodeA`/`CodeAdm`/`InToyR.code_adm`), and `Vacuity.antt` (92, `d75d952`: emptiness/
inhabitation audit). The 1465 batch (commit `1f3068e`) adds `PortR2.antt` (124: `InToyR` toy
invariant, old-only replay/`Keep_BR`/fairness bridge, Theorem 1 over `InToyR`,
`theorem1_leaf_toy_R_core` with only `NoResidualAbort K_toy leafProgram` remaining, sharp
`B = 64` `Keep_BR` threshold at the leaf) with visibility-only `pub` marks in
`PortR`/`ConcreteT1`/`Theorem1L3`/`Witness` and `pub mod PortR2` in `Lib`; legacy
`KeepBE`/`Replay`/`Theorem1`/`Theorem1Closed`/`Theorem1L3` are intact and legacy-`InToy`
shaped. The 1545 batch (commit `8f8487a`) adds `LeafClose.antt` (80: finite-reachability
`lcLeafNoResidual : NoResidualAbort K_toy leafProgram`; refutation of the universal
`is_built`/`handshake_code` fields with exact obstruction `lcEmptyPreambleNoHandshake` and
strongest variant `lcIsBuiltToHandshake`; concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/
`lcStartsB`/`lcMirNoStackExhaust`; `lcLeafReplay`; fully closed `theorem1_leaf_toy_R_closed`/
`theorem1_leaf_toy_R_closed_keep`) plus `pub mod LeafClose` in `Lib`; no other file changed.
The 1562 batch (commit `30e077f`) adds `ResourcesInst.antt` (17: concrete closed `modelR :
Resources`, `modelResources` and `modelT : Table ⦃R = modelR⦄ ℕ` from trusted
`RattleSep.Proofs.Model.build_model (a_table ℕ zero)`; `allowModel`/`allowModel_zero`;
`allow_spend_model`/`allow_split_model`/`allow_rejoin_model` and ground 96/32 moves;
`res_ret_model`, `P0_model`, `leaf_keep_R_model : Keep_BR PortNilArgs leafProgram port_zero_w
K_toy 64`, `has_res_model`) plus `pub mod ResourcesInst` in `Lib`; dependency modules 180 →
229. This closes H1's specific audit residual "no semantic `Resources`/`Table` model instance
is constructed"; still open: the semantic link from `Allow modelT n` to `StackThread.used`/`B`/`w`
(the model is the trusted generic model; the 1734 batch below adds the concrete carrier
semantics, `AllowPossible`/`allow_possible`, the `AllowSoundSt`/`model_live_sound` stack-credit
link and the `Saved`/`CtxPossible` split/rejoin invariant; remaining open: concrete-state
`AllowSound` (specific carrier state `g`) threading and the cell-level iff/countermodel;
`H1StepMatch.antt` 9 proves the all-constructor `StepMatchPossible` wrapper and
`StepBMatchPossible` and `H1StepSound.antt` 2 threads model-level `AllowSoundSt` through
live-to-live `StepMatchPossible`/`StepBMatchPossible` steps); the 1701 batch
(commit `1270a29`) adds
`P1_model`/`P2_model`/`P3_model`/`rowP0_model`–`rowP3_model`. The 1611
batch (commit `aaabd75`) adds `L3Closure.antt` (49: at the leaf, `HypToyL3R`/`HypL3R`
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
`lcNotUniversalHandshake`, `lcNotUniversalBuilt`) and `PortR2` (`HypL3R`); still open at the
leaf: unrestricted legacy `L3ModelL3` (missing `Runs_B`-uninhabited for singleton `ToyArgs`),
arbitrary-program `L3ModelL3R`, `L2Sim` bridge; arbitrary-`K` `Keep_B`/`HasRes` is proved
for every `K` with `KZeroOK K` (`ResK`) and refuted without it at the leaf. The 1694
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
edited. The 1701 batch (commit `1270a29`) grows `ResourcesInst.antt` 17 → 24 with `P1_model`
(all `B ≥ 112`), `P2_model` (per-`x`, `x < 256`, `B ≥ 64 + (x + 1) * 32`), `P3_model` (all
`B ≥ 104`) and `rowP0_model`–`rowP3_model` over `modelR`/`modelT` (report
[`../research/modelp-2026-12-25.md`](../research/modelp-2026-12-25.md)); all four P-code tables
now have concrete `ResProof`/`ResRow` instances over `modelR`/`modelT`. The 1734 batch (commit `76e1a9f`) adds
the new module `H1Link.antt` (33) and `pub mod H1Link` in `Lib` (27 re-exported modules; `Lib`
is module 28): concrete carrier predicate `AllowHolds n g` on `modelR.Carrier`, `AllowPossible
n := Possible (Allow modelT n)`, `allow_possible : (n : ℕ) → AllowPossible n` (from
`model.1.2` + `fresh_supply_zero`/`split_supply`/`split_fresh`), carrier moves
`AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`, credit
link `AllowCredit`/`AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/`AllowSoundSt`/
`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound`, missing-cell weakening
`AllowPossible_drop`/`AllowPossible_drop_model`, and the `Saved`/`CtxPossible` split/rejoin
context invariant (`CtxPossible_allow`/`CtxPossible_nil`/`CtxPossible_call`/
`CtxPossible_return`/`model_ctx_nil`); also `drop_cells`/`allow_drop`/`LivePossible`/
`LivePossible_sound`/`MatchPossible`. Still open: cell-level iff ("`Allow modelT n` iff cells
`0..n-1`") and semantic countermodel for old restore (blocked: `RattleSep.Proofs.Model` exports
only `build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted lemma in
[`../research/h1-link-2026-12-25.md`](../research/h1-link-2026-12-25.md)), and the
all-constructor `step_match_enter` wrapper theorem (`StepMatchPossible` reverted in the 1734
work tree: kernel unfolded `each_below` and hit `ResourceLimit` at 18 and 20 GiB; now proved in
`H1StepMatch.antt` 9 together with `StepBMatchPossible`, and model-level `AllowSoundSt` is
threaded through both by `H1StepSound.antt` 2). No new trusted edit; only `H1Link.antt` (new) and
one `pub mod H1Link` line in `Lib.antt` differ from the 1701 tree.
The 1735 batch (commit `b3d0f13`) makes `Toy.P2_universal` `pub` and grows `ResourcesInst.antt`
24 → 25 with `P2_universal_model : (B : ℕ) → 8256 ≤ B → ResProof ⦃R = modelR⦄ modelT toy_w
codeP2 K_toy ToyArgs B` (`= P2_universal ⦃R = modelR⦄ modelT`); universal P2 at 8256 is added
as `P2_universal_model` (`Toy.P2_universal` is now `pub`); no new module, no `Lib.antt` change,
no trusted file edited. The 2026-12-26 batch adds `ResK.antt` (43: `KZeroOK`,
`resproof_ignore_K`, generic `has_res_K`/`HasResR_K`/`has_res_HasRes_K`, concrete zero-weight
leaf run `zRun`/`zRuns`/`zEnds`, and `hasresR_leaf_K_bad_false` refuting unrestricted
arbitrary-K `HasResR` at the leaf), `H1StepMatch.antt` (8, `394d91a`: seven per-constructor
lemmas + `StepMatchPossible` wrapper; 9, `fa9c8f9`: `StepBMatchPossible` for actual and
stutter), `H1StepSound.antt` (2, new module, `fa9c8f9`: `stepMatch_AllowSoundSt`/
`stepBMatch_AllowSoundSt` threading model-level `AllowSoundSt` through live-to-live
`StepMatchPossible`/`StepBMatchPossible` steps), and
`L2SimHalting.antt` (17: non-degenerate `l2simHalting` over halting `leafRun`/`callRun`,
`l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits`, `haltingClosure`), with
visibility-only `pub` marks in `Check`/`ConcreteT1`/`L2SimInhabit` and `pub mod` lines in
`Lib`, reaching **1806 declarations in 32 modules** (`90bc832`/`394d91a`/`fa9c8f9`; reports
[`../research/arbk-2026-12-26.md`](../research/arbk-2026-12-26.md),
[`../research/proof-closures-2026-12-26.md`](../research/proof-closures-2026-12-26.md),
[`../research/h1-step-sound-2026-12-26.md`](../research/h1-step-sound-2026-12-26.md)).
`e36a3c4` hardens `prototype/cert-checker` to 97/97 tests and refreshes the dry-run eval
outputs; the third 2026-12-26 batch (library commit `ff924d5`) adds six new modules:
`ResKModel.antt` (14: `K_unit`/`k_unit_KZeroOK`, `has_res_K_model`, `HasResR_unit_model`,
`leaf_keep_unit_model`, `leaf_keep_tables_unit_model`, `has_resR_toy_model`,
`leaf_keep_tables_R_model`, `pu_keep_R_model`, `puHasRes_model`, four `modelT` threshold
negatives), `ResKReplay.antt` (5: old-step arbitrary-`K` `Keep_BE_R_old`,
`has_res_old_BE_K`, `has_res_K_old_BE`, `replay_has_res_K_R`, `replay_has_res_fair_K_R`;
old-step `RunBE` only), `ResKLeaf.antt` (1: `lcLeafReplay_unit`), `L2SimBridge.antt`
(5: `FlatCallBudget`/`FlatCallBudgetIndirect`, `brMirCallsStep`, `flat_run_call_fits`/
`flat_run_indirect_call_fits` under explicit flat call-budget guards; guard derivation from
a run reverted at the 18 GiB cap), `L2SimValidR.antt` (1: `valid_sound_to_no_stack_fault_R`)
and `L2SimValidRLeaf.antt` (1: `leaf_valid_sound_to_no_stack_fault_R`), with visibility-only
`pub` marks in `ResK`/`P03Concrete`/`Toy`/`PortR2`/`LeafClose` and six `pub mod` lines in
`Lib`, reaching **1833 declarations in 38 modules** (reports
[`../research/reskmodel-2026-12-26.md`](../research/reskmodel-2026-12-26.md),
[`../research/reskreplay-2026-12-26.md`](../research/reskreplay-2026-12-26.md),
[`../research/reskleaf-2026-12-26.md`](../research/reskleaf-2026-12-26.md),
[`../research/l2sim-generic-2026-12-26.md`](../research/l2sim-generic-2026-12-26.md)).
The same commit hardens `prototype/cert-checker` 97 → **125 tests** (Rattle frame shape,
analyzer jump-table CFG edges, explicit probes for matched restore drops; reports
[`../research/checker-rattleframe-2026-12-26.md`](../research/checker-rattleframe-2026-12-26.md),
[`../research/checker-analyzer-2026-12-26.md`](../research/checker-analyzer-2026-12-26.md))
and refreshes the dry-run eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; results
sha256 `febaa63b...`, manifest `ac09c46c...`). The fourth 2026-12-26 batch (`061c136` on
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
[`../research/checker-restoreprov-2026-12-26.md`](../research/checker-restoreprov-2026-12-26.md),
[`../research/docs-145-2026-12-26.md`](../research/docs-145-2026-12-26.md)); runtime/ELF reports:

The fifth 2026-12-26 batch (`71713cc` on `d29e743` on `d60dad8`) advances the library to
**1851 declarations in 39 modules** by adding `TableWitness.antt` (18 declarations;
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
[`../research/table-witness-2026-12-26.md`](../research/table-witness-2026-12-26.md),
[`../research/checker-crossbase-lea-2026-12-26.md`](../research/checker-crossbase-lea-2026-12-26.md),
[`../research/docs-1851-2026-12-26.md`](../research/docs-1851-2026-12-26.md)); runtime/ELF reports:
[`../research/runtime-integration-2026-12-26.md`](../research/runtime-integration-2026-12-26.md)
(33-file patch in `work-runtime2`, unbuilt, do not merge yet),
[`../research/real-elf-2026-12-26.md`](../research/real-elf-2026-12-26.md) (no ELF produced;
zero blocked eval rows are ELF-only; P3.5 blocked).

The 2026-12-26 sixth batch (commit `7826f32` on `a908441` on `71713cc`) leaves the library
unchanged at 1851 declarations in 39 modules (`TableWitness` 18 stays) and advances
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
`7c99a8565d0ec9ac4e05d3974a22ed751dbc184291dbd20e767efe84ab16f332`). Reports:
[`../research/checker-pointerarith-2026-12-26.md`](../research/checker-pointerarith-2026-12-26.md),
the documentary-only [`../research/e11-tabletop-2026-12-26.md`](../research/e11-tabletop-2026-12-26.md)
(manual mapping of blocked `E11-TABLETOP` and `E11-H-1`..`E11-H-10` to toy/prototype/doc
evidence; not execution evidence, not a pass row; `E11-TABLETOP` stays blocked; eval rows
unchanged) and [`../research/docs-195-2026-12-26.md`](../research/docs-195-2026-12-26.md).
The artifact package is refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39
modules, 195 cert tests, 187 checksum entries, `RESULT: PASS`).

The 2026-12-26 seventh batch (commit `d5b4e30` on `ed3fd28` on `7826f32`) leaves the library
unchanged at 1851 declarations in 39 modules (`TableWitness` 18 stays) and advances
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
[`../research/checker-rbpfallback-ops-2026-12-26.md`](../research/checker-rbpfallback-ops-2026-12-26.md)
and [`../research/docs-218-2026-12-26.md`](../research/docs-218-2026-12-26.md). The artifact
package is refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39 modules, 218 cert
tests, 190 checksum entries, `RESULT: PASS`).

The 2026-12-26 eighth batch (commit `7a793f8` on `25465b6` on `d5b4e30`) leaves the library
unchanged at 1851 declarations in 39 modules (`TableWitness` 18 stays) and advances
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
[`../research/checker-leave-ripmem-2026-12-26.md`](../research/checker-leave-ripmem-2026-12-26.md)
and [`../research/docs-248-2026-12-26.md`](../research/docs-248-2026-12-26.md). The artifact
package is refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39 modules, 248 cert
tests, 193 checksum entries, `RESULT: PASS`).

The 2026-12-27 ninth batch (commit `0034605` on `66ca182`) leaves the library unchanged at
1851 declarations in 39 modules (`TableWitness` 18 stays) and advances `prototype/cert-checker`
248 → **268 tests** (all files new; no existing `certcheck/` analyzer/decoder/checker file or
`tests/test_certcheck.py` changed, sha256 stays `1ea045d8b83c`): `certcheck/tooling.py`
(strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job`
analyzer driver, canonical `rq1-stack-cert-manifest/1` sidecar with
`parse_manifest_bytes`/`verify_manifest_bytes`), `certcheck/emit_cli.py`
(`python -m certcheck.emit_cli emit|verify|verify-manifest`), 20 new tests in
`tests/test_tooling.py`, and deterministic byte-built x86-64 ELF64 static PIE fixture
`tests/fixtures_elf/` (`rattle_shapes_pie.elf`, 16384 B, sha256 `76b8090c...`; `rattle_pie.py`,
`build_fixtures.py`, `rattle_shapes_pie.plan.json`, `README.md` with 12 remaining
real-Rattle-ELF rejection points). It refreshes the dry-run eval outputs (125 rows = 69 pass /
0 fail / 56 blocked; `E7-SUITE` expected `Ran 268 tests, OK (exit 0)` and `n == 268`;
`E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`d60c1fe370518a2a7bb36cea41c84f5db07ececb36de8801abb1b228823c0134`, manifest sha256
`529ee2708d33badde9abcafd9fe9df745514d7478af7821354adaab8bfb39ff1`). Reports:
[`../research/checker-tooling-elf-2026-12-27.md`](../research/checker-tooling-elf-2026-12-27.md)
and [`../research/docs-268-2026-12-27.md`](../research/docs-268-2026-12-27.md). The artifact
package is refreshed to 1851/39 (`M1-toy-partial-1851`, 1851 declarations / 39 modules, 268 cert
tests, 204 checksum entries, `RESULT: PASS`).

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
at the 18.0 GB cap (report [`../research/leafk-2026-12-27.md`](../research/leafk-2026-12-27.md);
docs pass `1737bfa`, [`../research/docs-268-2026-12-27.md`](../research/docs-268-2026-12-27.md)).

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
[`../research/checker-widen-forms-2026-12-27.md`](../research/checker-widen-forms-2026-12-27.md),
[`../research/docs-1876-2026-12-27.md`](../research/docs-1876-2026-12-27.md). No trusted file
edited.

The 2026-12-27 eleventh batch (`7dedf3f` on `522bc86` on `6bd11dd`) advances
`prototype/cert-checker` 313 -> **335 tests** (22 new tests in `tests/test_forms_round2.py`;
`tests/test_certcheck.py` unchanged, sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; existing methods in
`tests/test_tooling.py` extended in place for the expanded fixture): the P2 window pass treats
`CallRel`/`CallInd` as a transient return-slot dip (peak `s+8` checked against the reserve and
included in `W_max`, `s` propagated unchanged; stable-depth loops with call accept,
straight-line consecutive calls no longer accumulate, growing loops still reject); the decoder
adds exact bare `0F AE E8/F0/F8` lfence/mfence/sfence (GPR-free `Neutral`, no prefixes/REX) and
`0F AE /7` clflush m8 (read-class: `StackOp` rsp/rbp read or metadata `Neutral`;
provenance/indexed/red-zone/rbp rules apply; all other `0F AE` forms reject); the deterministic
ELF fixture is expanded to 11 certified functions mir 0..10 (8 `shld_shrd_forms` phi 40, 9
`movbe_crc32_forms` phi 40 incl. bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 `call_loop` phi
32) + probes mir 11..16 (15 `indexed_stack_access_probe`, 16 `stack_ptr_escape_probe`, text
span 0x800), fixture hashes elf sha256
`e6f8599166b12948337ab6d5c7865e01d5397bb9c7a0b9d119edfefc77a78e18` (16384 B) and plan
`6ec9d87ad884f294b5a96b51b2b72b56ce444cac34943eebb5b2d92d1f6334d1`. It refreshes the dry-run
eval outputs (125 rows = 69 pass / 0 fail / 56 blocked; `E7-SUITE` expects `Ran 335 tests, OK
(exit 0)` and `n == 335`; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`d0cf4677eff5a8c9c0e6edacbd59ff98ddf545ca53fb36cf37201ebefc8a7e74`, manifest sha256
`16b3cef06d95adc1b46094447025a94d0d7a1eb3e6455f7faa1c9dceddd51ba1`, eval manifest.yaml sha256
`53a99a24d4eb1681a63be3c8bb50622afdd71b8efd7f26e91ee99fa3d1e63e2c`). Reports:
[`../research/checker-forms-round2-2026-12-27.md`](../research/checker-forms-round2-2026-12-27.md),
[`../research/docs-1885-2026-12-27.md`](../research/docs-1885-2026-12-27.md).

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
[`../research/misc2-2026-12-27.md`](../research/misc2-2026-12-27.md); docs pass
[`../research/docs-1885-2026-12-27.md`](../research/docs-1885-2026-12-27.md). The artifact
package is refreshed to 40 modules / 1885 declarations (`M1-toy-partial-1885`, 335 cert tests,
212 checksum entries before that docs pass, 213 after
`../research/docs-1885-2026-12-27.md`, `RESULT: PASS`).

The 2026-12-27 thirteenth batch lands in two commits: `ca72f75` (on `518c805` docs-1885 on
`f529373`) adds the new module `L2SimBudget.antt` (2 declarations: `callFitsState_brMirCallsStep`
— the canonical scheduled call step `brMirCallsStep` satisfies `CallFitsState w B (live st world)`
× `NotStackExhaustStep` under `st.used + w callee.id ≤ B`, proof `(le, tt)` — and
`runB_step_match` — single-step `RunB` correspondence `MatchPossible T w code B (r.state t) ms →
MatchPossible T w code B (r.state (suc t)) (stepB_match_enter T {p = p} henter (r.step t) ms)`
inside `mod _ ⦃R : Resources⦄ (T : Table ℕ) where`, section args `⦃R⦄ (T)`), adds `pub mod
L2SimBudget` to `Lib.antt` (between `pub mod L2SimBridge` and `pub mod L2SimHalting`; now 40
`pub mod` exports + `Lib` = 41 modules) and marks existing `L2SimBridge.brMirCallsStep`
visibility-only `pub` (`abbrev` → `abbrev pub`; 5 declarations unchanged), reaching **1887
declarations in 41 modules**. Canonical wrapper check on `rattle-src`: exit 0, 41 modules /
1887 declarations admitted, 0 rejected, 0 holes, 229 dependency modules, peak process/job
**18431.3 MB** at the 18.0 GB cap. Blocked/reverted routes at the cap (recorded in
`../research/l2sim3-2026-12-27.md`): 15-clause concrete-source `cdStepLeLive` (`memory
allocation of 1408 bytes failed`, peak 18432.0 MB); 14-clause `cdStepLe`/`cdMoveLe` and the
8-declaration helper subset (`memory allocation of 45056 bytes failed`, 18431.5 MB); concrete
`flatCallBudget_callRun` (`memory allocation of 22528 bytes failed`, 18431.6 MB);
`flatCallBudget_of_succ` with `Check` pub marks (`memory allocation of 22528 bytes failed`,
18431.5 MB); general `FlatCallBudget`/`FlatCallBudgetIndirect` derivation, `CallFitsRun` at
`RunB` level and `StackMachine.project_step` pub mark remain open. `aa661f6` (on `ca72f75`)
advances `prototype/cert-checker` 335 → **348 tests** (+13 new tests in
`tests/test_hardening_round3.py`; `certcheck/` untouched; `tests/test_certcheck.py` unchanged,
sha256 `1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): fixed-seed
deterministic differential tests (structured 160 + unstructured 100 + 20 single-bit mutants:
no crashes, analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted
certs re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected,
8 targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and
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
before this docs pass, 218 after `../research/docs-1887-2026-12-27.md`, `RESULT: PASS`).
Reports: `../research/l2sim3-2026-12-27.md`,
`../research/checker-hardening-round3-2026-12-27.md`,
`../research/docs-1887-2026-12-27.md`.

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
18431.6–18432.0 MB (report `../research/trim-imports-2026-12-27.md`). `01c2527` (on
`2f972ab`) advances `prototype/cert-checker` 348 → **384 tests** (+36 new tests in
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
before this docs pass, 222 after `../research/docs-384-2026-12-27.md`, `RESULT: PASS`).
Reports: `../research/trim-imports-2026-12-27.md`,
`../research/checker-index-constfold-2026-12-27.md`,
`../research/docs-384-2026-12-27.md`.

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
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`): 32-bit `B8`/`C7`
zero-extended and REX.W `C7` sign-extended `Instr.const_imm` were already tracked in
`certcheck/decode.py`; new tests pin folds (`mov edx,2`, `lea rax,[rsp-0x10]`, `rdx*8` -> disp
0, frame bound 40), high-bit zero-extension store rejecting `access_above_entry`, REX.W
`C7 -1` disp -24/depth 56/bound 64 (`frame_bound` 63 rejects), partial/copy writes still
killing and rejecting `indexed_stack_access`; no-base SIB `[index*scale+disp]` constant/
no-provenance index stays ordinary non-stack with escape-store/read tracking preserved,
provenance index still rejects `indexed_stack_access`, storing a stack pointer through a
constant-index no-base SIB still arms `stack_ptr_escape`, `certcheck/checker.py`
docstring-only; deterministic ELF fixture expanded to **12 certified functions mir 0..11**
(new 11 `const_index_fold` @0x1640 phi 80) + probes mir 12..18 (new 18
`killed_const_index_probe` @0x1740 rejecting `indexed_stack_access` at 0x1750; extras
renumbered 12..17), `TEXT_SPAN` stays 0x800, elf sha256
`48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c` (16384 B), plan sha256
`bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0` (1681 B, 12 functions);
`tests/test_tooling.py` and `tests/test_hardening_round3.py` expectations updated (manifest ids
`range(11)` -> `range(12)`); remaining limits: constants only from full-width immediate movs in
straight-line blocks, any write kills, no copy/ALU/xor-zero propagation, no-base SIB never
folded stack-relative, folded spilled-slot restores `unsupported_dynamic`, far offsets >= 2^63
like directly encoded far offsets. It refreshes the dry-run eval outputs (125 rows = 69 pass /
0 fail / 56 blocked; `E7-SUITE` expects `Ran 392 tests, OK (exit 0)` and `n == 392`;
`E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results sha256
`df41e8282e94fb013e81a6b0fcb6a9b45e19c7a48818913c91852e3f80af4b17`, manifest sha256
`17361a333f74a34f709a2d631262f6af14fd572cf96dc85bfc5e81dcd33766f5`, eval manifest.yaml sha256
`3736da83e047ebeacb18a36d4ae7880969e404fbeb94ec7cafa5a6cedc7159d9`) and refreshes the artifact
to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 392 cert tests, 223 checksum entries
before this docs pass, 224 after `../research/docs-392-2026-12-27.md`, `RESULT: PASS`).
Reports: `../research/checker-const-index-2026-12-27.md`,
`../research/docs-392-2026-12-27.md`.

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
tests, OK (exit 0)` and `n == 424`; `E7-SUITE` inputs hash `tests_sha256=1ea045d8b83c`; results
sha256 `50f1b276739f54403a5611e27e263441d9c2eb5534a675099b54d76929762f54`, manifest sha256
`8e819e1d1618c9b7fde77e40a2c700c944ddae589ecfc07de7e3d3a7aa13cf20`, eval manifest.yaml sha256
`6e66b924b46c521b9a7f2cd4f661e0dc9926f99090ba3158b131261c060be6b7`) and refreshes the artifact
to 41 modules / 1887 declarations (`M1-toy-partial-1887`, 424 cert tests, 226 checksum entries
before this docs pass, 227 after `../research/docs-424-2026-12-27.md`, `RESULT: PASS`).
Reports: `../research/checker-const-prop-2026-12-27.md`,
`../research/docs-424-2026-12-27.md`.

The 2026-12-29 batch adds the `L3Closure`/`LeafK`/`H1Link`/`Term`/`P03Concrete`/`L2SimBridge`
changes above, brings `prototype/cert-checker` to **708/708 tests, no skips** (round 7: +32
constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` in `tests/test_constprop_round7.py`, +38
real-ELF RELRO/dynamic/symbol shapes in `tests/test_round7_elf_shapes.py`, +30 hardening in
`tests/test_hardening_round7.py`/`tests/test_tooling.py`, +19 red-team constprop in `tests/test_redteam_constprop.py`, +29 red-team ELF in `tests/test_redteam_elf_shapes.py`, +22 constprop round 8 in `tests/test_constprop_round8.py`, +21 decoder round 8 in `tests/test_round8_decoder.py`, +10 fuzz round 8 in `tests/test_fuzz_round8.py`, +9 E7 prep in
`tests/test_e7_backend_forms.py` with `scripts/e7_real_elf_prepare.sh` and
`backend_forms_pie.elf` sha256
`78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558`; reports
`research/checker-round7-2026-12-29.md`, `research/redteam-constprop-2026-12-29.md`, `research/redteam-elf-2026-12-29.md`, `research/checker-round8-2026-12-29.md`,  `research/checker-e7-prep-2026-12-29.md`, `research/proof6-2026-12-29.md`; new since `docs-1906` at HEAD `393189d` (library unchanged 41/1906): red-team round 8 (`research/redteam-round8-2026-12-29.md`, +25 tests: register-offset memory BT/BTS/BTC rejected `unsupported_operand`, imm8 `0F BA` CPU-verified sound, OtherRbpWrite memory metadata preserved, VEX `mulx` rbp/rsp `extra_writes`), static non-PIE ET_EXEC + static-only E7 prepare script (`research/checker-elf-exec-2026-12-29.md`, +12 tests), round 9 legacy SSE decoder forms (`research/checker-round9-2026-12-29.md`, `research/checker-round9-decoder-2026-12-29.md`, +19 tests: packed float arithmetic/converts/logical, comiss/comisd, F2/F3 `0F 2D`; no XMM state tracking, MMX/x87 rejected), red-team round 9 (`research/redteam-round9-2026-12-29.md`, +18 tests, final 708: `Instr.raw_load` plain-64-bit-mov RIP provenance, `prov` popped via `_written_gprs`; checker-side register-indirect targets remain L2 obligation, section-header SHT_RELA/IRELATIVE on ET_EXEC documented residual, script untested on Linux); fixture
`rattle_shapes_pie.elf` sha256
`ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`, plan sha256
`23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`), refreshes the eval
outputs (125 rows = 69 pass / 0 fail / 56 blocked; E7-SUITE expects `Ran 708 tests, OK (exit 0)`,
`n == 708`, `tests_sha256=1ea045d8b83c`; results sha256
`33f7acf2acf86fa249cf8284943a7d4c88f534e2091478201017f91774afa55a`, manifest sha256
`660751a5db0174f60142061745fc34c66a31ac978224d3b22b50d2ce621c168b`, manifest.yaml sha256
`b8121e3f17172a445eb3a31c60324b0da816b3ff7602e08c2dc7740168fa927c`) and refreshes the
artifact to `M1-toy-partial-1906` (41 modules / 1906 declarations, 708 cert tests, 263
checksum entries after `research/docs-1906-round9-2026-12-29.md`, `RESULT: PASS`). Reports:
`research/leafk2-2026-12-29.md`, `research/h1link2-2026-12-29.md`,
`research/aux-p2-2026-12-29.md`, `research/p03-realizability-2026-12-29.md`,
`research/l2sim4-2026-12-29.md`, `research/proof6-2026-12-29.md`,
`research/checker-round7-2026-12-29.md`, `research/redteam-constprop-2026-12-29.md`,
`research/redteam-elf-2026-12-29.md`, `research/checker-round8-2026-12-29.md`,
`research/checker-e7-prep-2026-12-29.md`, `research/docs-1906-2026-12-29.md`, `research/redteam-round8-2026-12-29.md`, `research/checker-elf-exec-2026-12-29.md`, `research/checker-round9-2026-12-29.md`, `research/checker-round9-decoder-2026-12-29.md`, `research/redteam-round9-2026-12-29.md`, `research/docs-1906-round9-2026-12-29.md`. The 2026-12-30 `sw-lemmas` batch adds `L2SimBridge` 6 → 8 (`callFitsState_calls`, `callFitsState_calls_of_le`) and `H1Link` 36 → 37 (`AllowSoundSt_credit`) → 1909 declarations; the 2026-12-30 `sw-lemmas2` batch adds `H1Link` 37 → 38 (`AllowSoundSt_used_credit`) and `H1StepSound` 2 → 4 (`stepMatch_AllowSoundSt_credit`, `stepBMatch_AllowSoundSt_credit`) → 1912 declarations in 41 modules; then the 2026-12-30 `sw-lemmas3` batch adds `H1Link` 38 → 39 (`AllowSoundSt_calls_credit`) and `H1StepSound` 4 → 6 (`stepMatch_used_le`, `stepBMatch_used_le`) → **1915 declarations in 41 modules** at HEAD `e54370b` (library commit `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3; `H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8; 0 warnings, peak 18431.2 MB at the 18.0 GB cap). The 2026-12-30 cert-checker round 10 adds rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups (+43 tests in `tests/test_round10_decoder.py` → 751); red-team round 10 + integration fixes 9 soundness bug classes RT10-1..RT10-9 (+22 tests in `tests/test_redteam_round10.py` → 773); red-team round 10b fixes 4 soundness bug classes (xchg r64 provenance swap; transformed slot loads/stores not raw pointer spills via `raw_mov`; P3 probe drop on `lea rsp,[rbp+disp]`; rbp spill/push-pop/XMM/cmov laundering taint; +15 tests in `tests/test_redteam_round10b.py`, one stale unsound expectation updated in `tests/test_rbp_fallback_ops.py`) → 788; red-team round 10c fixes 4 soundness bug classes (xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation; +18 tests in `tests/test_redteam_round10c.py`) → 806; red-team round 10d fixes 8 finding groups (ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched mov rsp,reg restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance; +32 tests in `tests/test_redteam_round10d.py`, 3 stale expectations updated in `tests/test_pointer_arith.py`/`tests/test_lea_access_and_crossbase.py`/`tests/test_leave_ripmem.py`) → **838/838**; eval 125 rows = 69 pass / 0 fail / 56 blocked, E7-SUITE 838, tests_sha256=309f881f86bc, results.json sha256 `d95fe4ed16faeb1fc413c5bcd16074358d53936b16b6517d74812d8a4b1cf12c`, manifest.json `8bbe22e86bce45bbbb1486a6eb186d5e73a656b631b007ef600b70bd08f573f8`, manifest.yaml `3930022ecb907be27738c7a0cf0bf954aab64d6c034264aa25312fdd56651456`; artifact `M1-toy-partial-1915`, 838 cert tests, **282 checksum entries now, including `research/docs-806-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md` and `research/redteam-round10d-2026-12-30.md`; 283 after `research/docs-838-2026-12-30.md`**, `RESULT: PASS`; budget 27/27; reports `research/sw-lemmas-2026-12-30.md`, `research/sw-lemmas2-2026-12-30.md`, `research/sw-lemmas3-2026-12-30.md`, `research/checker-round10-2026-12-30.md`, `research/redteam-round10-2026-12-30.md`, `research/integrate4-round10-2026-12-30.md`, `research/docs-773-2026-12-30.md`, `research/docs-1912-2026-12-30.md`, `research/redteam-round10b-2026-12-30.md`, `research/docs-788-2026-12-30.md`, `research/redteam-round10c-2026-12-30.md`, `research/docs-806-2026-12-30.md`, `research/redteam-round10d-2026-12-30.md`, `research/docs-838-2026-12-30.md`, `research/docs-1909-2026-12-30.md`; Linux host unavailable, runtime/real-ELF/E11-TABLETOP stay blocked).

**Legacy `InToy` is uninhabited** (`intoy_uninhabited`), so legacy-`InToy` theorems
are vacuous; the toy match/HasRes layer and the old-only replay/Theorem 1 wiring are ported
to `InToyR` in `PortR.antt`/`PortR2.antt`, while legacy `Replay`/`KeepBE`/`Theorem1*` still
take legacy `InToy`. It is a new library only: nothing under `logic/semantics`,
`logic/triples`, `logic/guarantees` or `logic/sep` is edited, and no `axiom` or trusted
primitive is added. Definitions are toy/proposed; see [`../m1-status.md`](../m1-status.md)
for item-by-item kill-gate status,
[`../research/merge-round3-2026-12-24.md`](../research/merge-round3-2026-12-24.md) for the
round-3 merge, [`../research/l3-2026-12-24.md`](../research/l3-2026-12-24.md),
[`../research/l2sim-2026-12-24.md`](../research/l2sim-2026-12-24.md),
[`../research/replay-2026-12-24.md`](../research/replay-2026-12-24.md),
[`../research/hasres-2026-12-24.md`](../research/hasres-2026-12-24.md),
[`../research/thm1-wire-2026-12-24.md`](../research/thm1-wire-2026-12-24.md),
[`../research/l2sim-inhabit-2026-12-24.md`](../research/l2sim-inhabit-2026-12-24.md),
[`../research/intoy-fix-2026-12-24.md`](../research/intoy-fix-2026-12-24.md),
[`../research/keepbe-2026-12-24.md`](../research/keepbe-2026-12-24.md),
[`../research/eval-harness-2026-12-24.md`](../research/eval-harness-2026-12-24.md),
[`../research/concrete-t1-2026-12-24.md`](../research/concrete-t1-2026-12-24.md),
[`../research/port-intoyr-2026-12-24.md`](../research/port-intoyr-2026-12-24.md),
[`../research/vacuity-audit-2026-12-24.md`](../research/vacuity-audit-2026-12-24.md),
[`../research/portr2-2026-12-24.md`](../research/portr2-2026-12-24.md),
[`../research/artifact-2026-12-24.md`](../research/artifact-2026-12-24.md),
[`../research/docs-1465-2026-12-24.md`](../research/docs-1465-2026-12-24.md),
[`../research/leaf-close-2026-12-24.md`](../research/leaf-close-2026-12-24.md),
[`../research/docs-1545-2026-12-25.md`](../research/docs-1545-2026-12-25.md),
[`../research/resources-instance-2026-12-25.md`](../research/resources-instance-2026-12-25.md),
[`../research/l3model-2026-12-25.md`](../research/l3model-2026-12-25.md),
[`../research/docs-cleanup-2026-12-25.md`](../research/docs-cleanup-2026-12-25.md),
[`../research/docs-1611-2026-12-25.md`](../research/docs-1611-2026-12-25.md),
[`../research/p03-intoyr-2026-12-25.md`](../research/p03-intoyr-2026-12-25.md),
[`../research/artifact-refresh-1611-2026-12-25.md`](../research/artifact-refresh-1611-2026-12-25.md),
[`../research/docs-1694-2026-12-25.md`](../research/docs-1694-2026-12-25.md),
[`../research/modelp-2026-12-25.md`](../research/modelp-2026-12-25.md),
[`../research/h1-link-2026-12-25.md`](../research/h1-link-2026-12-25.md),
[`../research/docs-1734-2026-12-25.md`](../research/docs-1734-2026-12-25.md),
[`../research/docs-1735-2026-12-25.md`](../research/docs-1735-2026-12-25.md),
[`../research/checker-hardening-2026-12-26.md`](../research/checker-hardening-2026-12-26.md),
[`../research/arbk-2026-12-26.md`](../research/arbk-2026-12-26.md),
[`../research/runtime-integration-2026-12-26.md`](../research/runtime-integration-2026-12-26.md),
[`../research/real-elf-2026-12-26.md`](../research/real-elf-2026-12-26.md),
[`../research/proof-closures-2026-12-26.md`](../research/proof-closures-2026-12-26.md),
[`../research/h1-step-sound-2026-12-26.md`](../research/h1-step-sound-2026-12-26.md),
[`../research/docs-1803-2026-12-26.md`](../research/docs-1803-2026-12-26.md),
[`../research/docs-1806-2026-12-26.md`](../research/docs-1806-2026-12-26.md),
[`../research/reskmodel-2026-12-26.md`](../research/reskmodel-2026-12-26.md),
[`../research/reskreplay-2026-12-26.md`](../research/reskreplay-2026-12-26.md),
[`../research/reskleaf-2026-12-26.md`](../research/reskleaf-2026-12-26.md),
[`../research/l2sim-generic-2026-12-26.md`](../research/l2sim-generic-2026-12-26.md),
[`../research/checker-rattleframe-2026-12-26.md`](../research/checker-rattleframe-2026-12-26.md),
[`../research/checker-analyzer-2026-12-26.md`](../research/checker-analyzer-2026-12-26.md),
[`../research/docs-1833-2026-12-26.md`](../research/docs-1833-2026-12-26.md),
[`../research/checker-restoreprov-2026-12-26.md`](../research/checker-restoreprov-2026-12-26.md),
[`../research/docs-145-2026-12-26.md`](../research/docs-145-2026-12-26.md),
[`../research/table-witness-2026-12-26.md`](../research/table-witness-2026-12-26.md),
[`../research/checker-crossbase-lea-2026-12-26.md`](../research/checker-crossbase-lea-2026-12-26.md),
[`../research/docs-1851-2026-12-26.md`](../research/docs-1851-2026-12-26.md),
[`../research/checker-pointerarith-2026-12-26.md`](../research/checker-pointerarith-2026-12-26.md),
[`../research/e11-tabletop-2026-12-26.md`](../research/e11-tabletop-2026-12-26.md),
[`../research/docs-195-2026-12-26.md`](../research/docs-195-2026-12-26.md),
[`../research/checker-rbpfallback-ops-2026-12-26.md`](../research/checker-rbpfallback-ops-2026-12-26.md),
[`../research/docs-218-2026-12-26.md`](../research/docs-218-2026-12-26.md),
[`../research/checker-leave-ripmem-2026-12-26.md`](../research/checker-leave-ripmem-2026-12-26.md),
[`../research/docs-248-2026-12-26.md`](../research/docs-248-2026-12-26.md),
[`../research/checker-tooling-elf-2026-12-27.md`](../research/checker-tooling-elf-2026-12-27.md),
[`../research/docs-268-2026-12-27.md`](../research/docs-268-2026-12-27.md),
[`../research/leafk-2026-12-27.md`](../research/leafk-2026-12-27.md),
[`../research/checker-widen-forms-2026-12-27.md`](../research/checker-widen-forms-2026-12-27.md),
[`../research/docs-1876-2026-12-27.md`](../research/docs-1876-2026-12-27.md),
[`../research/checker-forms-round2-2026-12-27.md`](../research/checker-forms-round2-2026-12-27.md),
[`../research/misc2-2026-12-27.md`](../research/misc2-2026-12-27.md),
[`../research/docs-1885-2026-12-27.md`](../research/docs-1885-2026-12-27.md),
[`../research/l2sim3-2026-12-27.md`](../research/l2sim3-2026-12-27.md),
[`../research/checker-hardening-round3-2026-12-27.md`](../research/checker-hardening-round3-2026-12-27.md),
[`../research/docs-1887-2026-12-27.md`](../research/docs-1887-2026-12-27.md),
[`../research/artifact-refresh-2026-12-24.md`](../research/artifact-refresh-2026-12-24.md),
[`../research/artifact-refresh-1545-2026-12-25.md`](../research/artifact-refresh-1545-2026-12-25.md),
[`../research/final-audit-2026-12-25.md`](../research/final-audit-2026-12-25.md) for the
2026-12-24 modules, 989 batch, late batch, 1341 batch, 1465 batch, 1545 batch, 1562 batch,
1611 batch, 1694 batch, 1701 batch and 1734 batch,
[`../audit/implementation-round-2-2026-12-23.md`](../audit/implementation-round-2-2026-12-23.md)
for round 2 (and [`../audit/implementation-round-1-2026-12-22.md`](../audit/implementation-round-1-2026-12-22.md)
for round 1), and [`../STACK-BOUNDED.md`](../STACK-BOUNDED.md) for the checked-versus-assumed
manifest. The 2026-12-23 and 2026-12-24 batches are indexed in
[`../research/README.md`](../research/README.md). The [`../artifact/`](../artifact/) package
skeleton is refreshed to 1915/41 (`M1-toy-partial-1915`, 1915 declarations / 41 modules including `H1Link` 39, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96, `L2SimBridge` 8, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-30 pass, 838 cert tests, 282 checksum entries now including `docs-806`, `sw-lemmas3` and `redteam-round10d`, 283 after `docs-838`, `RESULT: PASS`)).

## Contents

The layout mirrors Rattle's `rattle/logic/stack/`:

| Path | Content (toy/proposed M1 vocabulary) |
|---|---|
| `rattle/logic/stack/antt-project.json` | `RattleStack` project file; mounts `../assertions`, `../semantics/...`, `../triples`, `../../antt/...` |
| `rattle/logic/stack/src/Lib.antt` | re-exports `Allow`, `Check`, `ConcreteT1`, `H1Link`, `H1StepMatch`, `H1StepSound`, `HasRes`, `InToyFix`, `KeepBE`, `L2Sim`, `L2SimBridge`, `L2SimBudget`, `L2SimHalting`, `L2SimInhabit`, `L2SimValidR`, `L2SimValidRLeaf`, `L3`, `L3Closure`, `LeafClose`, `LeafK`, `P03Concrete`, `PortR`, `PortR2`, `Replay`, `ResJudge`, `ResK`, `ResKLeaf`, `ResKModel`, `ResKReplay`, `ResourcesInst`, `StackMachine`, `TableWitness`, `Term`, `Theorem1`, `Theorem1Closed`, `Theorem1L3`, `Toy`, `ToyProgram`, `Vacuity`, `Witness` (40 re-exported modules; `Lib` is module 41; 45 lines, 829 bytes; adds `pub mod L2SimBudget` between `pub mod L2SimBridge` and `pub mod L2SimHalting`; unchanged by misc2) |
| `rattle/logic/stack/src/StackMachine.antt` | `ActiveFrame`, `frame_sum`, `StackThread` (`thread`, `frames`, `used`), `used_eq`, `stack_new`, `StackState` (`live`, `halted`, `stack_fault`), `StackStep` (`chooses`, `reserves`, `calls`, `calls_fault`, `returns`, `halts`, `table_exhausts`; each with an `awake : is_asleep world 0 ≡ false` premise), `erase`, option-injectivity helpers (`some_is`, `none_is`, `some_inj`, `no_none_some`), `transport`, and the proved `project_step`; also `StepB` (`actual`/`stutter`), `IsMove`, `RunB`, `Live`, `FairB`, `Starts_B`, `Runs_B`, `NoStackFault`, `NoStackAbort`, `Ends`, `RequiresToy`, `Keep_B`; round 1: `ToyArgs`, invocation-constrained `RequiresToy` (callee id, generic args, arguments, result), `requiresToy_args`, root-credit lemmas (`root_step_kind`, `root_step_calls`, `root_step_head`, `root_fault_guard`, `root_calls_guard`, `entry_le_is_root_guard`), and the `used_eq` credit invariant (`used_eq_start`, `used_eq_push`, `used_eq_restore`, `_at` variants, `stack_used_eq`, `used_eq_step`); projection layer `erased_some`, `erased_same`, `ErasedAt`, `stepB_erased` (actual clause via `project_step`, stutter clause via `Step.pauses` transported across `erased_same`), `ErasedRun {state, step}`, and the proved `project_run` / `project_run_of_runs : ... → NoStackFault r → ErasedRun p` (local `Step`-run shape only; no fairness/goal transfer into `Keep_B` or `RattleMachine.Fairness.Run`) |
| `rattle/logic/stack/src/Allow.antt` | **round 3 (6 declarations):** ghost-cell pile `Allow T n = each_below n (λ i. variable T i whole zero)`, section-parameterized over `{R : Resources}` and `(T : Table ℕ)`; private `drop_cells` (consumes `w ≤ m` structurally); `allow_spend : w ≤ m → Allow T m ⊢ upd (Allow T (m - w))` (weakening only, no `Ghost.change`); `Top T k w`; `allow_split : w ≤ m → Allow T m ⊢ upd (Allow T (m - w) ∗ Top T (m - w) w)`; `allow_rejoin : Allow T k ∗ Top T k w ⊢ Allow T (k + w)`; no strengthening/restore law; `Allow.antt` keeps the section parameters, and the concrete semantic `Resources`/`Table` instance is constructed in `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`: `modelW = a_table ℕ zero`, `model = build_model modelW` from trusted `RattleSep.Proofs.Model`, closed `modelR`/`modelT`, `allowModel`/`allowModel_zero`, `allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32 moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`, `has_res_model`; H1 "no semantic model instance" residual closed; `H1Link.antt` (34 at `f529373`; 33 at `76e1a9f`; adds `AllowSoundSt_used`) adds concrete carrier `AllowHolds n g`, `AllowPossible`/`allow_possible`, carrier moves, credit link `AllowCredit_calls`/`AllowSound`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound` and `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level semantic link to `StackThread.used`/`B`; remaining open: cell-level iff/countermodel (trusted `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted lemma in `../research/h1-link-2026-12-25.md`) and concrete-state `AllowSound` (specific carrier state `g`) threading; `StepMatchPossible`/`StepBMatchPossible` and model-level `AllowSoundSt` are proved in `H1StepMatch.antt` 9 / `H1StepSound.antt` 2; `CtxPossible_call`/`CtxPossible_return` are the checked call/return semantics); universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)) |
| `rattle/logic/stack/src/ResJudge.antt` | `CodeTable = (g : FunctionId) → List Value → Tree (Op ⊕ Call) Value`; `Res w code g n t` with `d_ret`, `d_reserve`, `d_choose`, `d_call` (`le : w callee.id ≤ n`, split `spend : Allow T n ⊢ upd (Allow T (n - w callee.id) ∗ Top T (n - w callee.id) (w callee.id))`, inline `callee_ok`, `then_ok`); `ResRow` (`need : ℕ`, `body : (n) → need ≤ n → Res ...`); **round 1** `ResProof w code K (Admitted : List Value → Type 0) B` with `entry_le`, `row : (args) → Admitted args → ResRow ...`, and pointwise `entry_need` — the old single `args`/`row0` fields are gone |
| `rattle/logic/stack/src/Toy.antt` | 124 declarations. Weight table `toy_w` (0 main 64, 1 f 32, 2 loop 48, 3 rec 32, 4 g1 40, 5 g2 24, others 0), `K_toy`, code tables `codeP0`–`codeP3`, explicit trees and derivations; proved thresholds universal over `ToyArgs` (`P0 : 96 ≤ B`, `P1 : 112 ≤ B`, `P3 : 104 ≤ B`), `P2` per `x` (`x < 256 → 64 + (x + 1) * 32 ≤ B`) plus `P2_universal : 8256 ≤ B`; `rec_need`, `rec_need_eq : rec_need x ≡ 32 * x`, `rec_body`, `rec_row`, `rowP2`, `p3_branch_res`, `rowP3`; tree-root observation helpers `res_root`, `res_root_eq`, `node_tag`, `reserve_child`, `call_obs_id`; inversion helpers `Res_at_reserve`, `Res_at_call`, `Res_at_call_full`, `arity_tag`, `choose_zero_child`, `Res_at_choose_zero`; threshold-necessity theorems `P0_need : ... → 32 ≤ n`, `P0_threshold : ResProof ... B → 96 ≤ B`, `P1_need`/`P1_threshold` (48 / 112), `P3_need`/`P3_threshold` (40 / 104); P2 necessities `P2_need : ... → 32 * x ≤ n`, per-`x` `P2_threshold_args`, and the universal `P2_threshold : ResProof ... ToyArgs B → 8256 ≤ B`; stored negatives `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`, `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`; **round 2**: `ToyId`, `ToyCode`, `InToy` (`main_fn`, `functions`, `enter_agree`, `enter_all`, `code_toy`, `no_foreign`, `no_system_calls`, `no_statics`), `ResMatch` (`rm_ret`/`rm_reserve`/`rm_choose`/`rm_call`), `resmatch_of_res`, `ResCtx` (`rc_nil`/`rc_cons`, with `split`/`rejoin` in round 3), `LiveMatch` (`lm`), `MatchState` (live → `LiveMatch`; halted → `Unit`; `stack_fault` → `Lift ⊥`), `step_match_enter`, `root_lm`, `first_thread`, `state_tag`, `some_is`, `some_inj`, `start_thread_eq`, `init_match`, `starts_match`, `stepB_match_enter`, `run_match_enter`, `outcome_tag`, `ending_ret_cases`, `ending_reserve_none`, `ending_choose_none`, `ending_call_none`, `halts_ne_stack`, `state_tag2`, `halt_outcome`, `abort_of_outcome`, `abort_tag`, `stepB_abort_imp`, `no_stack_abort_enter`, `no_calls_fault_enter`, `no_stack_fault_enter`, `toy_enter`, `step_match` (all seven `StackStep` constructors), `stepB_match`, `run_match`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `HasResNoFaults`, `has_res_no_faults : ... → NoStackFault r × NoStackAbort r`; **round 3 (+4 bridge):** `keep_B_no_stack_fault`, `keep_B_no_stack_abort`, `keep_no_faults_with_valid`, `keep_faults_of_res_and_valid`; `HasRes` is a checked *type* with remaining obligations O1–O7, not a proof |
| `rattle/logic/stack/src/Check.antt` | 111 declarations. `Instr` (`nop`, `push`, `pop`, `sub`, `add`, `touch`, `call_direct`, `call_indirect`, `jmp`, `jcc`, `ret`), `Cert` (`φ`, `δ`, `probes`, `targets`), `In`, `TouchSeq`, `GapsOK` (round 1: strict `prev < k`; `no_gaps_desc : ¬ GapsOK 8191 zero [4096, 4095]`), `Avoids`/`AvoidsOne`, `ProbeWitness`, `ProbeOK`, `StepOK`, `FrameOK`, `Valid`; proved `N1_rejected`, `target_closure`, `not_in_5_4`, `drop_rejected`, `jump_probe_rejected_d`, `jump_probe_rejected` (at `ProbeWitness` level), Valid-level branch-jump rejection `jump_valid_rejected : Valid codeJump [] cert → cert.δ 6 2 ≡ some d → ⊥`, `jump_valid_rejected_all : Valid codeJump [] cert → ⊥`; positive probed-`sub` fixture `fixtDelta`, `fixtProbes`, `fixtCert`, `codePosFixt` (`[ touch 4096, sub 8192, add 8192, ret ]`), `FixtCheck`, `fixt_probe_witness`, `fixtCheck4`/`3`/`2`/`1`, `fixtCheck`, `fixtValid : Valid codePosFixt [] fixtCert`; toy L2 machine `ToyCaller`, `ToyState` (`toy_live`/`toy_fault`), `ToyLive`/`ToyFaulted`, `toy_fn`/`toy_pc`/`toy_depth`/`toy_used`, `caller_of`, `ToyStep` (14 constructors), `ToyMove` (`toy_move`/`toy_stop`), `ToyRun`, `toy_start`, `resolves_at`, `NoCallFault`, `CallerGood`/`CallersGood`/`StateGood`; proof chain `good_init`, `step_good`, `good_step`, `good_at`, `step_at`, `offset_le`, `live_not_fault`, `state_delta`, `state_used`, `move_depth`, `valid_depth`, `valid_used`, `step_targets`, `move_targets`, `valid_targets`, **`valid_sound`** (live-state `δ`/depth bound, `used ≤ B`, indirect-target containment for every `ToyRun`); **round 3 L2 additions (+30):** `OffsetCovered`, `gaps_cover_from`, `pages_covered`, `probe_pages_covered` (frame-relative coverage for the current `GapsOK`), `Gaps_boundary_at_8193` (absolute-page insufficiency witness), `move_live_step`, `step_of_live`, `valid_frame_at`, `valid_touch_frame`, `valid_probe_at`, `valid_probe_pages_at`, `valid_sound_strong` (state-level frame/probe consumption), `codeFault`/`certFault`/`validFault`/`faultRun`/`valid_sound_faulted_run` (a faulting `Valid` run, so `Valid` does not imply `NoCallFault`) |
| `rattle/logic/stack/src/Term.antt` | **75 declarations at `f529373` (70 at round 3 + misc2 +5):** `FDeriv`/`FCtx`/`LiveFuel`/`FuelState` (fuel-indexed mirror of `Res`/context/live match), `lf_of_fderiv`, `step_fuel_enter`/`stepB_fuel`/`run_fuel`/`run_fuel_from`/`live_fuel_pos`, `IsStutter`/`move_not_stutter`/`fair_move_later`/`fair_no_infinite_stutter`/`terminates_from_fuel`/`run_terminates`/`stackstate_halts`/`ends_exists`; `RootFuel` (separate certificate), `starts_fuel_case`/`starts_fuel`, `run_terminates_toy`, `ends_exists_toy`, `rootfuel_P0/P1/P3`, and at `f529373` private `p2_fuel`/`p2_rec_fd`/`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` (P2 root fuel at the universal threshold 8256 via `P2_universal`; `Term.antt` adds `◌*◌` to the `Prim.Native.Nat` use line and `P2_universal` to the `RattleStack.Toy` use line; completes the P0–P3 `RootFuel` family), `p3_call4_fd`/`p3_call5_fd`/`p3_branch_fd`, `run_terminates_P0/P1/P3`; `RunB` first-actual-move wrapper `scan_offset`/`scan_first`/`first_move_to_dead`/`first_actual`/`starts_data`/`stepB_actual_step`/`root_first_step`/`first_actual_root`; ending witnesses `abort_tag`/`outcome_abort_tag`/`ne_table_stack`/`may_end_as_ret0`/`may_end_as_table`/`halts_live_returned`/`ending_clause_ret0`/`ending_clause_table`. Limits: `RootFuel` not tied to `ResProof` (still unused by `HasRes`) and vacuous over legacy `InToy`; `ToyRes` not mechanized; no full ending classification or `Keep_B` assembly |
| `rattle/logic/stack/src/Witness.antt` | **round 3 (57 declarations, merged from draft):** `first-actions §2` witness (`main` is `reserve for_frame; ret 0`, `F = 64`): `witness_step`, `witness_run`, `witness_run_runs`, `witness_reaches_fault`, `witness_fails_keep_B`, `witness_no_resproof`, `codeW_resproof_iff` (`ResProof` iff `64 ≤ B` for `codeW`), and abort analogue `witness_abort_run`, `witness_abort_runs`, `witness_abort_reaches`, `witness_abort_fails_no_stack_abort`, `witness_abort_fails_keep_B`, `no_resproof_abort`, `res_root_not_abort`, `res_root_not_abort_imp`; conditional on `Starts_B` / `henter` (no concrete `Program`) |
| `rattle/logic/stack/src/Theorem1.antt` | **round 3 + late batch (16 declarations):** `ExecRun`, `Explains`, `L3Witness`, `L2Model`/`L3Model` named parameters, `T1Hyp`, `T1Hyp_toy`, `T1Hyp_close`, `T1Guarantee`, `T1Conclusion`, `Theorem1Statement`, `theorem1_restricted : (L2 : L2Model) (L3 : L3Model) → Theorem1Statement`, `theorem1_restricted_closed`, `theorem1_no_faults`, `T1Hyp_no_faults`, `T1Hyp_no_res_below`; `T1Hyp_close` derives `has_res` from `HasRes.has_res_HasRes` for `K_toy` (transport along `K ≡ K_toy`); `theorem1_restricted` unchanged (visibility-only `pub` additions); `IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`, `SequentialSubset`, `Requires`, `EnvLedger`, `FairNonKilled`, `RunOf` are named parameters; `T1Hyp.has_res : HasRes ...` remains a hypothesis for arbitrary `K`; no completed-run elimination beyond `Keep_B`'s witness |
| `rattle/logic/stack/src/Theorem1Closed.antt` | **late batch, 14 → 12 declarations:** `NoStackFaultBE`, `NoStackAbortBE`, `EndsAsK_E`, `EndsTotalE`; `replay_keep_BE` (MIR replay + `Keep_BE` premise → `RunBE`/`Runs_BE` + four guarantee clauses); old-only bridge `old_to_stepB`/`old_is_move`/`old_runB`/`old_runs_B`/`old_keep_BE` (`OldStepE`/`OldStepBE` moved to `Replay.antt`); `has_res_old_keep_BE` and `replay_has_res_old` (uses `has_res_HasRes`, needs the old-only premise `OldStepBE` at every step); `Keep_BE`/`HasRes` over the extended `StepBE` repertoire open (unrestricted `Keep_BE` false: `keep_BE_false`) |
| `rattle/logic/stack/src/Theorem1L3.antt` | **late batch (7 declarations):** instantiates the `Theorem1` section predicates at `L3.Input`/`Exec`/`IsBuiltFrom_φ`/`TableAgree`/`Handshake_code`/`Handshake_ok`/`Side`/`NoResidualAbort`/`SequentialSubset`/`Requires`/`EnvLedger`/`FairNonKilled`/`RunOf`; proves `l2model_l3`, `theorem1_l3`, `theorem1_l3_toy` (calls `theorem1_restricted_closed` with `K := K_toy`); aliases `HypL3`, `HypToyL3`, `L3ModelL3`, `ConclL3`; conditional on `L3ModelL3`/`HypToyL3` and the run premises; no concrete inhabitants for `Exec`/`Handshake_code`/`IsBuiltFrom_φ`/`SequentialSubset`/`RunOf`/`NoResidualAbort`/`InToy`/`ResProof` |
| `rattle/logic/stack/src/L3.antt` | **2026-12-24 (50 declarations):** concrete record-based executable-side definitions: `Input` (`handshake_rsp` `S0`, `claimed_bottom` `C`, `reserve`, `x_rt` `X_rt`, `signal_envelope` `E_sig`, `fair`/`killed`), handshake arithmetic (`r15`, `main_entry_rsp = S0 − 8`, `entry_bytes = 16`, `E_rt_A = 16 + X_rt`, `E_rt_B = reserve + E_rt_A`, `RoomA`/`RoomB`), `PreambleInstr`, `Exec`, `Handshake_code`, `Handshake_ok`, `TableAgree`, `IsBuiltFrom_φ`, `Requires`, `Side`, spawn-free scanners + `SequentialSubset`, `RunOf`, `EnvLedger`, `FairNonKilled`, `NoResidualAbort`, `ResidualStatus`/`ResidualLedger`/`ChannelClosed`/`ResidualLedgerOK`/`ManifestNoResidual`, `MeetsClaim_φ`; proved `room_A_to_B`, `room_B_to_A`, `room_equiv`, `main_entry_plus_8`, `main_entry_slack`, `handshake_form_b`, `side_requires`, `side_budget`, `no_residual_{heap,table,type,user}`, `manifest_no_residual_ok`; records lack concrete `Program`/ELF/run inhabitants; `Theorem1.antt` untouched |
| `rattle/logic/stack/src/L2Sim.antt` | **2026-12-24 (54 declarations):** absolute-page `PageOf`/`PageStepsOK`/`PageGapsOK`/`pages_covered_abs` (with `page_mono_lt`/`page_mono_le`/`last`/`last_from`/`page_hit_from`); `PhiAgree`, `L2Sim` record (`R`, `start`, `at`, `live`, `fault`, `fault_back`, `abort`, `depth`), `ValidNoCallFault`, local restatements of private `Check` names; proved `l2sim_no_call_fault_to_no_stack_fault`, `valid_sound_to_no_stack_fault` (B4 pair, conditional on `L2Sim`; `Valid`/`PhiAgree` carried but unused), `probe_prev_touch`, `probe_history_from_seq`, `ProbeSequenceRun`, `probe_sequence_run`; `L2Sim` was inhabited only degenerately by `L2SimInhabit.l2simCall` in the 989 batch; `L2SimHalting.antt` (17) adds the non-degenerate halting `l2simHalting` over concrete `leafRun`/`callRun` |
| `rattle/logic/stack/src/ToyProgram.antt` | **989 batch (35 declarations):** concrete `leafDecls`, `leafFunction`, `leafCode`, `leafProgram`, `leafProgram_functions_zero`; **`intoy_uninhabited : (p : Program) (code : CodeTable) → InToy p code → ⊥`** (legacy `InToy` uninhabitable: `enter_all` vs arbitrary `generic_args`; prologue wraps `frame (tablesTree inner)`/`frame (node fault)`, neither `ToyCode`); tree discriminators/lemmas `nodeTag`, `toyRoot`, `toyKind`, `toyRootTag`, `toyIndexTag`, `frameChild`, `frameChildTree`, `frame_child_eq`, `tablesTree`, `toyNotTablesAt`, `toyNotFaultAt`, `toyNotTablesFrameAt`, `toyNotFaultFrameAt`, `toyNoTablesFrame`, `toyNoFaultFrame`, `toyNoFault`, `toyNoTables`, `fault_bind`, `boolCases`, `only_if_false`, `builds_zero_param`, `context_of_none_param0`, `denotationBody`, `denotation_false_fault`, `denotation_true_tables` |
| `rattle/logic/stack/src/L2SimInhabit.antt` | **989 batch (47 declarations):** concrete `flatCert`, `callCode`, `callRun : ToyRun callCode [] flatCert 64`, `validCall : Valid callCode [] flatCert`, `phiAgreeCall`, `validNoCallFaultCall`; MIR `inv0`, `worldEmpty`, `st0`, `stutterRun`, `callR`; `l2simCall : L2Sim ...` with all eight fields proved (constant `callR`, pure-stutter `stutterRun`); `l2simCallNoStackFault`, `l2simCallBundle`, `phiCallBudget`, `mirCallsStep`, `flatCallFitsMir` (`Valid` carried but unused), `concreteFlatCallFits`; limits: degenerate inhabitant, no `Starts_B`/`Runs_B`/`FairB`, no genuine halting flat/tree simulation |
| `rattle/logic/stack/src/Replay.antt` | **2026-12-24 (79 → 85 declarations):** `StackStepE` (old 7 as `old` + `performs`, `violates`, `calls_platform`, `misuses_platform`, `cleans_up`, `wakes_up`, `exhausts_any`), `StepBE`/`RunBE`/`FairBE`/`Runs_BE`/`EndsE`/`Keep_BE`, `project_stepE`; `NotStackExhaustStep`, `NoSpawnStep`, `CallFits`, `CallFitsState`, `IsPauseStep`, `FramesMirror`, `MIRRun`, `FairMIR`, `ReplayResult`; proved `replay_step`, `replay_run` (erasure, move/non-pause, `FramesMirror`, `FairMIR → FairBE`), `for_frame_exhaust_rejected`, `call_over_budget_rejected`, `p0_replay_of_run`, `small_replay_example`; 989 batch adds `OldBy`, `OldMIRStep`, `OldStepE`, `OldStepBE`, `replay_by_old`, `replay_step_old`; toy `StackStep` untouched; no concrete P0 `Program`/`InToy` run; `NotStackExhaustStep` not derivable from `InToy`/`ToyCode` alone |
| `rattle/logic/stack/src/KeepBE.antt` | **989 batch (89 declarations):** toy invariant `ToyCallers`/`ToyThread`/`ToyStateInv`, `toy_step_inv`, `toy_inv_start`, `toy_run_inv`, `toy_run_old`, `toy_no_spawn`; `old_to_nse`/`toy_nse_to_old` (`NotStackExhaustStep ↔ OldMIRStep` for toy states); `live_match_call_fits`/`match_call_fits` (`CallFits` from `ResProof` credit); `replay_node_credit`/`replay_transition_credit`; `replay_run_res`/`replay_has_res` (four `Keep_BE` clauses, no old-only premise/`CallFitsRun`/`NoSpawnStep`, conditional on `NotStackExhaustStep`); fairness `runOf`, `toy_in_calls_false`, `toy_is_runnable`, `mover_some_schedules`, `fair_to_fairMIR` (`IsFair` → `FairMIR`), `fairMIR_to_fairBE`, `fair_to_fairBE`, `may_block_toy`, `fair_to_fairBE_may_block`, `replay_has_res_fair`; negative `keep_BE_false` (`Keep_BE` over arbitrary `RunBE` false: toy frame node is a `stack_overflow` exhaust site); limits: `NotStackExhaustStep` remains exact run hypothesis, executable/MIR correspondence open, concrete `Program`/`InToy`/`ResProof`/`T1Hyp_toy` inhabitants open |
| `rattle/logic/stack/src/HasRes.antt` | **2026-12-24 (89 → 90 declarations):** O2 `ToyRes` recursive predicate on `Res` derivations (`ToyRes (d_ret n v) = (v ≡ ret0v)`), `toy_res_of_toycode`, `toycode_root*`; O5 `theight`/`ToyCtx`/`LiveToy`/`ToyState`, `step_toy_enter` strict decrease, `stepB_toy`/`run_toy`, `terminates_from_toy`/`run_terminates_toy2` from `InToy` + `ResProof` with no `RootFuel` hypothesis, `root_lt`/`starts_toy`/`stackstate_halts`/`ends_exists_toy2`; O6 `ending_toy` (every ending is `returned ret0v` or `aborted table_overflow`, never `aborted stack_overflow`, with `∥ MayEndAs K_toy o tr ∥₁`), `ending_step`/`ending_stepB`/`ending_toy_at`; O7 `has_res_toy`, `has_res : InToy p code → ResProof T w code K_toy ToyArgs B → Keep_B p w K_toy B`, `has_res_HasRes : HasRes T p w code K_toy B`; 989 batch adds `toycode_root_call_eq`; limits: legacy `InToy` uninhabited (`intoy_uninhabited`), so `has_res` vacuous as stated; `HasRes` for arbitrary `K` not proved; `Term.antt`'s old `RootFuel` unused; `table_exhausts` classified as `aborted table_overflow` with a concrete `leafProgramT` witness in `TableWitness.antt` (18: `twStep2`, `twRun`/`twRuns`/`twEnds`, `twEndClause` for any `K`) while generic table-overflow obligations stay open; no concrete legacy `InToy` inhabitant (the repaired `InToyR` port lives in `PortR.antt`) |
| `rattle/logic/stack/src/InToyFix.antt` | **989 batch, 60 → 62 declarations at `a116825`:** repaired wrapper-aware relation `InToyR p code Admitted` (`main_fn`, `functions`, `params_zero`, `enter_agree`, `code_toy`, `no_foreign`, `no_system_calls`, `no_statics`, `code_adm`); `tablesLayer`, `wrap`, `ToyCodeW` (`tw_ret`/`tw_frame`/`tw_tables`/`tw_choose0`/`tw_choose1`/`tw_call`), `toycode_to_W`, `wrap_code_toy`, `enter_agreement`, `enter_code_toy`; `ToyCodeA` (`ta_ret`/`ta_frame`/`ta_tables`/`ta_choose0`/`ta_choose1`/`ta_call`), `CodeAdm`; concrete `NilArgs`, `leafBody`, `leafInToy` (`builds_tables=false`; `frame ret0`), `leafInToyTables` (`builds_tables=true`; `frame (tablesLayer ret0)`), `leaf_wrap_false_code`/`leaf_wrap_true_code`, `leafProgramT` `pub`; wrapper `Res` bridge `zero_w`, `wrap_res`, `leaf_row`, `leafResProof : (B) → ResProof T zero_w leafBody K_toy NilArgs B`, `leaf_wrapped_res`, `leaf_wrapped_res_tables`; limits: legacy `InToy` untouched/deprecated; `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`; old `codeP0`–`codeP3` have no concrete `InToyR` inhabitants (`P03Concrete` proves P0 blocked and documents P1–P3 blockers; new non-empty-argument `puInToy` supplied; P0–P3 threshold realizations unachieved); `wrap` made `pub` (visibility-only, 62 declarations unchanged) |
| `rattle/logic/stack/src/ConcreteT1.antt` | **1341 batch (87 declarations, `ff8908f`):** concrete leaf pieces `leafBodyC`/`NilArgsC`/`flatCertC`/`callCodeC`/`leafPlacement`; concrete 4-step leaf run `leafRun : RunB leafProgram toy_w 64 inv0` (`leafStep0`–`leafStep3`, `leafRootEnter`, `leafRetRoot`, `leafPureRoot`, `leafStarts`, `leafFair`, `leafRuns`); non-vacuous `leafKeepConcrete` (no-fault, no-abort, full ending and total-ending clauses) via `leafNoStackFault`/`leafNoStackAbort`/`leafEnding`/`leafTotalEnding`/`leafEndsShape`; concrete `leafInToyC`, `leafResProofNil`/`leafResProofToyArgs`/`leafResProof64`, `leafTableAgree`/`leafSequential`/`leafTotal`/`leafSide`/`leafRequires`; concrete L3 fields `leafPreamble`/`leafExec`/`leafHandshakeCode`/`leafBuilt`/`leafInput`/`leafErun`/`leafFairNonKilled`/`leafHandshakeOk`/`leafEnvLedger`/`leafRunOf`/`leafMayEnd`/`leafWitness`/`leafExplains`; `LeafT1Concrete`/`leafT1Concrete` (six of nine `T1Hyp_toy`-shaped fields concrete with `in_toy` repaired to `InToyR`), `T1HypR_toy`/`leafHypR_from`, `leafHypToyL3_uninhabited`, `theorem1_leaf_toy` (all run/process premises concrete; conditional on `L3m : L3ModelL3` and `H : HypToyL3`); limits: `T1HypR_toy.is_built`/`.handshake_code` universal over `Exec` (only `leafExec` instances proved), `.no_residual` not mechanised; `Keep_B`/`has_res`/`replay_has_res`/`replay_has_res_fair` not instantiated at the leaf (legacy `InToy` premise; `RequiresToy` admits singleton args unsupported by `leafFunction.parameters = []`) |
| `rattle/logic/stack/src/PortR.antt` | **1341 batch (171 declarations, `a116825`):** wrapper-aware match/HasRes layer over `InToyR`: `ToyResR` (both `for_frame` and `for_tables` reserves), `ResMatchR` (`rmr_ret`/`rmr_reserve`/`rmr_choose`/`rmr_call` with `ToyCodeA` licenses), `ResCtxR` (`rcr_nil`/`rcr_cons`), `LiveMatchR` (`lmr`), `MatchStateR`; `wrap_res_toyres`, `resmatchR_of_res_codeA`, `toy_res_of_codeA`; `step_match_R_enter`/`step_match`/`stepB_match`/`run_match`, `root_lm`/`init_match`/`starts_match`, `no_calls_fault`/`no_stack_fault`/`no_stack_abort`/`keep_no_faults`/`has_res_no_faults`; `theightR` (three-unit credit on `d_call`, `theight_wrap_le`), `ctx_fuelR`/`toy_fuelR`/`step_toy_enter`/`stepB_toy`/`run_toy`/`terminates_from_toy`/`run_terminates_toy2`/`ends_exists_toy2` (no `RootFuel`); `ending_toy`/`ending_toy_at_R`; `has_res_toy`/`has_res`/`HasResR`/`has_res_HasRes`; `RequiresToyR`/`Keep_BR` parameterised by `Admitted`; concrete `leafInvR`/`leafRequiresR`, `leaf_keep_R : (B : ℕ) → Keep_BR PortNilArgs leafProgram port_zero_w K_toy B`, `leaf_keep_tables_R : (B : ℕ) → Keep_BR PortNilArgs leafProgramT port_zero_w K_toy B`; limits: legacy `Toy.InToy` and legacy theorems untouched/vacuous; `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`; old `codeP0`–`codeP3` have no concrete `InToyR` inhabitants (`P03Concrete` proves P0 blocked and documents P1–P3 blockers; new non-empty-argument `puInToy` supplied; P0–P3 threshold realizations unachieved); no concrete `Runs_B`/`FairB`/`Starts_B` leaf run in `PortR`; `HasRes` for arbitrary `K` open; `InToyR` record shape changed (`code_adm`) |
| `rattle/logic/stack/src/PortR2.antt` | **1465 batch (124 declarations, `1f3068e`):** `InToyR` port of the old-only replay/`Keep_BR`/fairness/Theorem 1 wiring: `ToyCallersR`/`ToyThreadR`/`ToyStateInvR`, `toy_step_inv_R`/`toy_inv_start_R`/`toy_run_inv_R`/`toy_run_old_R`/`toy_no_spawn_R`, `TableExhaustStep`, `ToyOldStep` (`tos_old`/`tos_table`), `replay_step_R` (table-overflow exhaust replayed as old `table_exhausts`), `toy_step_old_MIR_R`/`toy_run_old_MIR_R` (`¬ TableExhaustStep`), `live_match_call_fitsR`/`match_call_fitsR`, `replay_run_res_R`/`replay_has_res_R`/`has_res_old_keep_BE_R`/`old_keep_BE_R`, `Keep_BE_R`/`keep_BE_R_false`, fairness `runOfR`/`fair_to_fairMIR_R`/`fairMIR_to_fairBE_R`/`fair_to_fairBE_R`/`may_block_toy_R`/`fair_to_fairBE_may_block_R`/`replay_has_res_fair_R`; `ExplainsR`/`L2ModelR`/`L3WitnessR`/`L3ModelR`/`T1HypR`/`T1HypR_toy`/`T1CoreR`/`T1HypR_close`/`T1GuaranteeR`/`T1ConclusionR`/`theorem1_restricted_R`/`theorem1_restricted_closed_R`/`theorem1_at_witness_R`/`theorem1_at_witness_core_R`/`theorem1_at_witness_toy_R`/`theorem1_with_mir_keep_R`; `HypL3R`/`HypToyL3R`/`L3ModelL3R`/`ConclL3R`/`theorem1_l3_R`/`theorem1_l3_toy_R`; concrete leaf `leafRowToyw`/`leafResProofToyw`/`leaf_keep_toyw_R : (B) → 64 ≤ B → Keep_BR PortNilArgs leafProgram toy_w K_toy B`/`leafWitnessR`/`leafHypR_toy_from`/`leafT1CoreR_from`/`theorem1_leaf_toy_R`/`theorem1_leaf_toy_R_core`/`leaf_concl_inv_R`/`leaf_concl_run_R` (`refl`)/`theorem1_leaf_toy_R_from_L3`; witness `not_keep_BR_of_fault_run`/`witness_fails_keep_BR`/`witness_fails_keep_BR_leaf` (`Keep_BR` empty for `B < 64` at the leaf; threshold sharp at 64); **limits:** `theorem1_leaf_toy_R_core` leaves only `NoResidualAbort K_toy leafProgram` (closed in `LeafClose.lcLeafNoResidual`); `theorem1_leaf_toy_R` also exposes `is_built`/`handshake_code` universal over `Exec` (refuted in `LeafClose`); `theorem1_l3_toy_R` takes `hseq`/`L3ModelL3R`/`HypToyL3R`; `replay_has_res_fair_R` takes `InToyR`/`ResProof ... K_toy`/`MIRRun`/`Starts_B`/`NotStackExhaustStep`/`IsFair`/`RequiresToyR` (instantiated at the leaf by `LeafClose.lcLeafReplay` with concrete `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`); legacy modules intact and legacy-`InToy` shaped; `Keep_BR`/`HasRes` for arbitrary `K` proved under `KZeroOK` in `ResK` and refuted without it at the leaf |
| `rattle/logic/stack/src/LeafClose.antt` | **1545 batch (80 declarations, `8f8487a`):** finite-reachability `lcLeafNoResidual : NoResidualAbort K_toy leafProgram` (`LcReach` `lr0`–`lr5`, `lcStepReach`, `lcStepsReach`, `lcStartEq`, `lcNoAbortKind`, `lcNoAbortAt`; only allowed halt beyond `returned ret0v` is `aborted stack_overflow`; heap/table/type/user aborts unreachable); universal `is_built`/`handshake_code` refuted (`lcNotUniversalBuilt`, `lcNotUniversalHandshake`, exact obstruction `lcEmptyPreambleNoHandshake`, strongest variant `lcIsBuiltToHandshake : IsBuiltFrom_φ … → Handshake_code …`); concrete leaf `lcMirRun : MIRRun leafProgram worldEmpty inv0`, `lcFairMIR : FairMIR lcMirRun`, `lcFairRun : (it) → IsFair (may_block it) (runOfR T lcMirRun)`, `lcStartsB`, `lcMirNoStackExhaust`; `lcLeafReplay : (it : Assumptions) → …` instantiates `replay_has_res_fair_R`; fully closed `theorem1_leaf_toy_R_closed : ConclL3R T … leafExec leafErun` and `theorem1_leaf_toy_R_closed_keep` (conclusion + replay package, no remaining hypotheses beyond `R`, `T`, `it`); `theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed (universal fields false over arbitrary `Exec`) |
| `rattle/logic/stack/src/ResourcesInst.antt` | **1562 batch + 1701 batch + 1735 batch (25 declarations: 17 at `30e077f`, 24 at `1270a29` on top of `30e077f`, 25 at `b3d0f13`):** concrete closed `modelW = a_table ℕ zero`, `model = build_model modelW` (trusted `RattleSep.Proofs.Model`), `modelR : Resources`, `modelResources`, `modelT : Table ⦃R = modelR⦄ ℕ`; `allowModel`, `allowModel_zero : allowModel zero ≡ emp`; `allow_spend_model`/`allow_split_model`/`allow_rejoin_model`; ground `allow_spend_96_32`/`allow_split_96_32`/`allow_rejoin_64_32`; `res_ret_model : Res ⦃R = modelR⦄ modelT toy_w codeP0 0 0 ret0`; `P0_model : ResProof ⦃R = modelR⦄ modelT toy_w codeP0 K_toy ToyArgs 96`; 1701 additions `P1_model` (all `B ≥ 112`), `P2_model` (per-`x`, `x < 256`, `B ≥ 64 + (x + 1) * 32`), `P3_model` (all `B ≥ 104`), `rowP0_model`/`rowP1_model`/`rowP3_model : (args : List Value) → ResRow ⦃R = modelR⦄ modelT toy_w codeP{0,1,3} 0 args`, `rowP2_model : (x : ℕ) → ResRow ⦃R = modelR⦄ modelT toy_w codeP2 0 [ Value.int u8 (pos x) ]`; `leaf_keep_R_model : Keep_BR PortNilArgs leafProgram port_zero_w K_toy 64`; `has_res_model : HasRes ⦃R = modelR⦄ modelT p w code K_toy B`; 1735 addition `P2_universal_model : (B : ℕ) → 8256 ≤ B → ResProof ⦃R = modelR⦄ modelT toy_w codeP2 K_toy ToyArgs B` (`= P2_universal ⦃R = modelR⦄ modelT`, with `Toy.P2_universal` made `pub`), so universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`); closes H1's "no semantic `Resources`/`Table` model instance" residual; open: cell-level iff/countermodel and concrete-state `AllowSound` threading (the possibility-level credit link is proved in `H1Link.antt`, and `StepMatchPossible`/`StepBMatchPossible` plus model-level `AllowSoundSt` threading are proved in `H1StepMatch.antt` 9 / `H1StepSound.antt` 2); legacy `InToy` remains vacuous |
| `rattle/logic/stack/src/H1Link.antt` | **34 declarations at `f529373` (1734 batch 33 at `76e1a9f` + misc2 `AllowSoundSt_used`):** concrete carrier semantics `AllowHolds n g` (`((allowModel n).at_view no_accesses).holds g` on `g : modelR.Carrier`), `AllowPossible n := Possible (Allow modelT n)`, `allow_possible : (n : ℕ) → AllowPossible n` (from `model.1.2` + `fresh_supply_zero`/`split_supply`/`split_fresh`); `drop_cells`, `allow_drop`, `AllowPossible_drop`/`AllowPossible_drop_model`; carrier moves `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/`AllowHolds_spend_upd`; credit `AllowCredit`, `AllowCredit_calls`, `AllowSound`, `AllowSound_zero`, `AllowSoundSt`, `AllowSoundSt_zero`, `AllowSoundSt_calls`, `AllowSoundSt_used` (`abbrev pub : {B : ℕ} → {st st' : StackThread} → st.used ≡ st'.used → AllowSoundSt B st → AllowSoundSt B st'`), `model_live_sound`; split/rejoin context invariant `Saved`, `CtxPossible`, `CtxPossible_allow`, `CtxPossible_nil`, `CtxPossible_call` (split), `CtxPossible_return` (rejoin), `model_ctx_nil`; `LivePossible`/`LivePossible_sound`/`MatchPossible`. Failed/reverted: the two-declaration H1Link batch (`AllowSoundSt_used` + `AllowSoundSt_of_credit`) hit `memory allocation of 41664 bytes failed` at 18431.9 MB; single `AllowSoundSt_of_credit` hit `memory allocation of 22528 bytes failed` at 18431.5 MB (exact blocked type `abbrev pub AllowSoundSt_of_credit : {B used n : ℕ} → {st : StackThread} → st.used ≡ used → used + n ≡ B → AllowPossible n → AllowSoundSt B st`; reverted). Open: cell-level iff ("`Allow modelT n` iff cells `0..n-1`") and semantic countermodel for old restore (blocked: `RattleSep.Proofs.Model` exports only `build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted lemma in `../research/h1-link-2026-12-25.md`), and concrete-state `AllowSound` (specific carrier state `g`) threading; the all-constructor `StepMatchPossible` wrapper (and `StepBMatchPossible`) is proved in `H1StepMatch.antt` 9 and model-level `AllowSoundSt` is threaded through both by `H1StepSound.antt` 2 (no 18 GiB `ResourceLimit` in the split route); no trusted edit |
| `rattle/logic/stack/src/L3Closure.antt` | **52 declarations at `f529373` (1611 batch 49 at `aaabd75` + misc2 3):** at the leaf, `HypToyL3R`/`HypL3R` refuted by the empty-preamble `lcBadExec` (`l3cNotHypToyL3R`/`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`); strongest inhabitable pointed variant `LeafHypPointed` (`l3cLeafHypPointed`) and `T1CoreR` (`l3cLeafCore = leafT1CoreR_from T lcLeafNoResidual`); `L3ModelL3R` at the leaf refuted via the aborting MIR run `l3cErunAbort` (`l3cNotL3ModelL3R`, `l3cNoWitnessAbort` against `leaf_keep_toyw_R T 64 omega`); returned-run-restricted witnesses `l3cModelR_returned`/`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`; concrete `SequentialSubset leafProgram` (`l3cSequential`) with universal refuted (`l3cNotUniversalSequential`); `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim` via finite `LcReach`/`l3cMayEndAs`); `l3cLeafConcl`, `l3cTheorem1_leaf_from_L3m_only`, `l3cTheorem1_l3_toy_R_leaf`, `l3cLeafFromL3_empty`. At `f529373` (all `abbrev pub` top-level, inserted after `l3cMeetsClaim`): general `MeetsClaim_φ` constructor `l3cMeetsClaim_gen : (p : Program) (main : FunctionId) (B : ℕ) (exec : Exec) → Handshake_code exec B → NoResidualAbort K_toy p → ((o : Outcome) (tr : List Event) → MayEnd p (main_call main) o tr → (o ≡ returned ret0v) × (tr ≡ [])) → MeetsClaim_φ p main K_toy B exec`, plus `l3cMeetsClaim_no_residual : MeetsClaim_φ p main K B exec → NoResidualAbort K p` and `l3cMeetsClaim_ends : MeetsClaim_φ p main K B exec → (o : Outcome) (tr : List Event) → MayEnd p (main_call main) o tr → MayEndAs K o tr`; open: unrestricted legacy `L3ModelL3` at the leaf (not refuted), arbitrary-program `L3ModelL3R`, arbitrary-`K` `Keep_B`/`HasRes`, `L2Sim` bridge |
| `rattle/logic/stack/src/P03Concrete.antt` | **1694 batch (83 declarations, `4c6d887`):** concrete P0 MIR `Program` `p0Program` with exact denotation `pc_denotation`/`p0_enter_eq`; handled-continuation values `pc_Cfinal_bool : pc_Cfinal (bool true) ≡ node fault` and `pc_Cfinal_ret0 : pc_Cfinal ret0v ≡ ret0`; formal blockers `p0_no_codeP0` and `p0_not_intoy_nil : (code) (Admitted) → Admitted [] → InToyR p0Program code Admitted → ⊥`; `pc_no_toyA_at_call`; new concrete non-vacuous `InToyR` inhabitant with non-empty arguments `puInToy : InToyR puProgram puBody OneU8` (`OneU8 args = args ≡ (ret0v ∷ [])`), `puInv`, `puRequires : RequiresToyR OneU8 puInv`, `puResProof : (B : ℕ) → ResProof T pu_zero_w puBody K_toy OneU8 B`, `pu_keep_R : (B : ℕ) → Keep_BR OneU8 puProgram pu_zero_w K_toy B` (via `PortR.has_res`), `puHasRes : (B : ℕ) → HasResR T OneU8 puProgram pu_zero_w puBody K_toy B` (via `PortR.has_res_HasRes`); finding: old `codeP0`–`codeP3` cannot get concrete `InToyR` inhabitants (handled-call continuation `finish_with` vs constant `tw_call`/`ta_call`; P3 `choose (fin 1)` not MIR-producible; P1 state-dependent `loop3`; P2 recursion calls); P0–P3 threshold realizations for concrete programs unachieved; `pu_keep_R`/`puHasRes` code is trivial `ret0`, no concrete `Runs_B`/fair run for `puProgram` |
| `rattle/logic/stack/src/Vacuity.antt` | **1341 batch (92 declarations, `d75d952`):** emptiness `t1hyp_empty : T1Hyp → ⊥`, `t1hyp_toy_empty : T1Hyp_toy → ⊥` (hence `HypL3`/`HypToyL3` empty), `keepBE_leaf_false : (K) (B) → Keep_BE leafProgram toy_w K B → ⊥` (unconditional, no `InToy`), `keepB_leaf_zero_false : (K) → Keep_B leafProgram toy_w K 0 → ⊥`, `enter_leaf_never_abortTree` (leaf `henter` empty), `hasRes_witness`/`hasResNoFaults_witness` (inhabited vacuously), `theorem1Statement_witness` (inhabited vacuously); inhabited `startsB_leaf`, `badRunLeaf`/`stutterRun`, `badFairLeaf`, `badRunsLeaf`, `ends_witness`, `noStackAbort_stutter`, `requiresToy_witness`, `toyArgs_nil`/`toyArgs_single`, `res_witness`, `resRow_witness`, `resMatch_witness`, `resCtx_witness`, `liveMatch_witness`, `matchState_witness`, `leafCodeResProof` (`64 ≤ B`), `rootfuel_leaf` (`64 ≤ B`), `fderiv_witness`, `fuelState_witness`, `liveFuel_witness`, `probeWitness_witness`, `handshakeCode_witness`, `handshakeOk_witness`, `tableAgree_witness`, `isBuilt_witness`, `requires_witness`, `side_witness`, `envLedger_witness`, `fairNonKilled_witness`, `residualLedger_witness`, `manifestNoResidual_witness`; unknown/blocked: `SequentialSubset` (inhabited at leaf by `ConcreteT1.leafSequential`), `RunOf` (inhabited at leaf by `ConcreteT1.leafRunOf`), `NoResidualAbort`, `MeetsClaim_φ`, `L3Model`, general `henter`, `Keep_B` at high `B` (legacy shape; `PortR.leaf_keep_R` gives `Keep_BR` for all `B`) |

| `rattle/logic/stack/src/ResK.antt` | **2026-12-26 (43 declarations, `90bc832`):** `KZeroOK K := (trace : List Event) → K.ensures zero (calls_in trace)`; `K_bad` (`ensures = ⊥`), `k_toy_KZeroOK`, `k_bad_not_OK`; `resproof_ignore_K`; concrete zero-weight leaf run `zCall`/`zResC`/`zHang`/`zStep0`/`zRootEnter`/`zStep1`/`zRetRoot`/`zStep2`/`zPureRoot`/`zStep3`/`zState`/`zRunStep`/`zRun`/`zFair`/`zRuns`/`zEnds`; `ending_ret_K`/`halts_toy_K`/`ending_clause_tableK`/`ending_step_K`/`ending_stepB_K`/`ending_toy_at_K`/`ending_toy_K`; `has_res_K : InToyR p code Admitted → (K : Claim {0,0}) → KZeroOK K → ResProof T w code K Admitted B → Keep_BR Admitted p w K B`; `HasResR_K`; `has_res_HasRes_K`; `hasresR_leaf_K_bad_false : HasResR T PortNilArgs leafProgram port_zero_w port_leafBody K_bad 64 → ⊥`. Limits: `Claim {0,0}` only; `KZeroOK` sufficient, not claimed necessary; leaf refutation at `B=64` with `port_zero_w`; `Keep_BE_R`/replay arbitrary-K not mechanised |
| `rattle/logic/stack/src/H1StepMatch.antt` | **2026-12-26 (8 declarations, `394d91a`; 9 declarations, `fa9c8f9`; 13,376 bytes / 242 lines):** `stepMatch_halts`, `stepMatch_table_exhausts`, `stepMatch_chooses`, `stepMatch_reserves`, `stepMatch_calls`, `stepMatch_calls_fault`, `stepMatch_returns`, the all-constructor dispatcher `StepMatchPossible : {p} {w} {code} {B} → henter → {s s'} → StackStep p w B s s' → MatchState T w code B s → MatchPossible T w code B s ms → MatchPossible T w code B s' (step_match_enter T {p = p} henter step ms)`, and `StepBMatchPossible : … → StepB p w B s s' → … → MatchPossible T w code B s' (stepB_match_enter T {p = p} henter step ms)` (actual dispatches to `StepMatchPossible`; stutter returns `hp`). Single-term route hit 18 GiB cap (`ResourceLimit`); split route green at peak 18430.4 MB. Limits: concrete-state `AllowSound` threading open; cell-level iff/countermodel blocked on trusted `Model` API |
| `rattle/logic/stack/src/H1StepSound.antt` | **2026-12-26 (2 declarations, new module, `fa9c8f9`; 2,582 bytes / 52 lines):** `stepMatch_AllowSoundSt : henter → StackStep p w B (live st world) (live st' world') → MatchState ⦃R = modelR⦄ modelT w code B (live st world) → MatchPossible … ms → AllowSoundSt B st'` (proof `model_live_sound (step_match_enter ⦃R = modelR⦄ modelT henter step ms) (StepMatchPossible ⦃R = modelR⦄ modelT henter step ms hp)`); `stepBMatch_AllowSoundSt` for `StepB` (actual → `stepMatch_AllowSoundSt`; stutter → `model_live_sound ms hp`). Threads `AllowSoundSt B st = (n : ℕ) × (st.used + n ≡ B) × AllowPossible n` through every live-to-live `StepMatchPossible`/`StepBMatchPossible` step; `pub mod H1StepSound` in `Lib` (31 exports). Limits: concrete-state `AllowSound g B st` not threaded (needs relational carrier-state invariant / trusted model state API); cell-level iff/countermodel blocked |
| `rattle/logic/stack/src/L2SimHalting.antt` | **2026-12-26 (17 declarations, `394d91a`):** phase-changing `simEqR` between `ConcreteT1.leafRun` and flat `L2SimInhabit.callRun`; `hlCallLive`/`hlCallDepth`/`hlLeafAft0`/`leafRootCallStep`; `simEq_not_both`/`simEq_live`/`simEq_fault`/`simEq_fault_back`/`simEq_abort`/`simEq_depth`; generic `l2simSimEq`; `haltingR`; `l2simHalting : L2Sim leafProgram toy_w 64 inv0 callCode [] flatCert leafRun callRun` (all 8 fields); `l2simHaltingNoStackFault`; `valid_phi_leaf_call_fits : Valid callCode [] flatCert → PhiAgree toy_w flatCert → CallFitsState ... leafRootCallStep × NotStackExhaustStep leafRootCallStep`; `haltingClosure` (8-tuple). Limits: root-call only; flat half loops by `jmp`; compiled flat/tree correspondence open; legacy `valid_sound_to_no_stack_fault` premise uninhabited (the `InToyR` port lives in `L2SimValidR`/`L2SimValidRLeaf`) |
| `rattle/logic/stack/src/ResKModel.antt` | **2026-12-26 third batch (14 declarations, new module, `ff924d5`):** `K_unit` (`ensures = λ _ _. Unit {0}`), `k_unit_KZeroOK`, `leaf_keep_tables_R_model`, `has_res_K_model`, `HasResR_unit_model`, `leaf_keep_unit_model`, `leaf_keep_tables_unit_model`, `has_resR_toy_model`, `pu_keep_R_model`, `puHasRes_model`, and the four `modelT` threshold negatives `no_P0_at_64_model`/`no_P1_at_111_model`/`no_P2_at_96_model`/`no_P3_at_103_model`. Limits: concrete-model corollaries only; P0–P3 threshold realizations unachieved; `KZeroOK` sufficient, not claimed necessary |
| `rattle/logic/stack/src/ResKReplay.antt` | **2026-12-26 third batch (5 declarations, new module, `ff924d5`):** `Keep_BE_R_old`, `has_res_old_BE_K`, `has_res_K_old_BE`, `replay_has_res_K_R`, `replay_has_res_fair_K_R` (arbitrary `K` under `KZeroOK K`, old-step `RunBE` only; `Keep_BE_R` over arbitrary `RunBE` remains false as in `PortR2`); visibility-only `pub` marks in `ResK` and `PortR2` (`toy_run_inv_R`, `may_block_toy_R`) |
| `rattle/logic/stack/src/ResKLeaf.antt` | **2026-12-26 third batch (1 declaration, new module, `ff924d5`):** `lcLeafReplay_unit`, the concrete leaf replay for `K_unit` (four `Keep_BE_R` clauses) via `replay_has_res_fair_K_R` at `modelR/modelT` with `leafInToyC`, `resproof_ignore_K` of `leafResProofNil`, `lcMirRun`, `lcStartsB`, `lcMirNoStackExhaust`, `lcFairRun`, `leafRequiresR`; visibility-only `pub` marks in `LeafClose` (`lcMirRun`, `lcMirNoStackExhaust`, `lcStartsB`, `lcFairRun`). Limits: `K_unit` only |
| `rattle/logic/stack/src/L2SimBridge.antt` | **2026-12-26 third batch (5 declarations, new module, `ff924d5`):** `FlatCallBudget`/`FlatCallBudgetIndirect` (explicit flat call-budget guards), `brMirCallsStep` (canonical scheduled `ThreadStep.calls` move), `flat_run_call_fits`/`flat_run_indirect_call_fits` (generic all-step, all-time bridge from `Valid` + `PhiAgree` + the named flat guard to `CallFitsState w B (live st world) (brMirCallsStep ...) × NotStackExhaustStep (...)` for arbitrary `ToyRun`, with side premises `st.used ≡ used` and `callee.id ≡ g`). Limits: guards are hypotheses (deriving the guard from a run hit the 18 GiB cap and was reverted); no actual-`RunB` step correspondence, all-time `CallFitsRun`, replay discharge or compiled flat/tree correspondence. `brMirCallsStep` is visibility-only `pub` at `ca72f75` (`abbrev pub brMirCallsStep`; 5 declarations unchanged) |
| `rattle/logic/stack/src/L2SimBudget.antt` | **2026-12-27 thirteenth batch (2 declarations, new module, `ca72f75`):** `callFitsState_brMirCallsStep` (`abbrev pub`: canonical scheduled call step `brMirCallsStep` satisfies `CallFitsState w B (live st world) x NotStackExhaustStep` under `st.used + w callee.id ≤ B`, proof `(le, tt)`) and `runB_step_match` (`abbrev pub`, inside `mod _ ⦃R : Resources⦄ (T : Table ℕ) where`, section args `⦃R⦄ (T)`: single-step `RunB` correspondence `MatchPossible T w code B (r.state t) ms → MatchPossible T w code B (r.state (suc t)) (stepB_match_enter T {p = p} henter (r.step t) ms)`). `Lib.antt` adds `pub mod L2SimBudget` (40 `pub mod` exports + `Lib` = 41 modules). Limits: no `CallFitsState`-level `RunB`/`StepB` correspondence or `RunB`-level `CallFitsRun`; `StackMachine.project_step` still private; blocked at the 18 GiB cap: `cdStepLeLive` (1408 B), `cdStepLe`/`cdMoveLe` and 8-decl subset (45056 B), `flatCallBudget_callRun` (22528 B), `flatCallBudget_of_succ` with `Check` pub marks (22528 B) |
| `rattle/logic/stack/src/L2SimValidR.antt` | **2026-12-26 third batch (1 declaration, new module, `ff924d5`):** `valid_sound_to_no_stack_fault_R`: B4 statement ported to `InToyR`/`RequiresToyR` using `PortR.keep_no_faults` (first component `NoCallFault → NoStackFault`, second `NoStackFault rB × NoStackAbort rB`). Limits: legacy `L2Sim.valid_sound_to_no_stack_fault` and `Toy.InToy` untouched/vacuous; flat half of `l2simHalting` still loops |
| `rattle/logic/stack/src/L2SimValidRLeaf.antt` | **2026-12-26 third batch (1 declaration, new module, `ff924d5`):** `leaf_valid_sound_to_no_stack_fault_R`: concrete leaf instance of `valid_sound_to_no_stack_fault_R` at `leafProgram`/`leafBodyC`/`NilArgsC`/`leafInToyC`/`leafResProofNil`/`leafRun`/`callRun`/`validCall`/`phiAgreeCall`/`l2simHalting`/`inv0`/`leafRequiresR` |
| `rattle/logic/stack/src/TableWitness.antt` | **2026-12-26 fifth batch (18 declarations, new module, `d29e743`; 168 LF, 0 CR):** concrete `for_tables` reserve witness: `twPlacement`, `twStarts : Starts_B leafProgramT inv0 (live st0 worldEmpty)`, `twRootEnter`, `twCall`, `twTablesSt : StackThread` (thread `at_node (op (inl (reserve for_tables)) (λ _. ret0)) (pure ∷ [])`), `twTablesRoot`, `twAbortTag`, `twOutcomeAbortTag`, `twEndClause` (for any `K` and trace, `¬ (aborted table_overflow ≡ aborted stack_overflow) × ∥ MayEndAs K (aborted table_overflow) trace ∥₁`), `twStep0`/`twStep1`/`twStep2 : StackStep leafProgramT port_zero_w 64 (live twTablesSt worldEmpty) (StackState.halted (aborted table_overflow) [])`, `twState`/`twRunStep`/`twRun : RunB leafProgramT port_zero_w 64 inv0`/`twFair`/`twRuns`/`twEnds` (time 3; time 2 takes actual `twStep2`; stutters after) |

Still open / not in this directory: `HasRes`/`Keep_BR` for arbitrary `K`: `ResK.antt` proves
them for every claim with `KZeroOK K` (`has_res_K`/`HasResR_K`; `K_toy` closed) and
`hasresR_leaf_K_bad_false` refutes unrestricted arbitrary-K `HasResR` at the leaf
(`Theorem1.antt` and `T1HypR` still take `HasRes`/`HasResR` as a hypothesis);
`theorem1_leaf_toy_R`/`theorem1_with_mir_keep_R` stay unclosed because their `T1HypR_toy`
universal `is_built`/`handshake_code` fields are false over arbitrary `Exec` (refuted in
`LeafClose`: `lcNotUniversalBuilt`/`lcNotUniversalHandshake`/`lcEmptyPreambleNoHandshake`,
strongest variant `lcIsBuiltToHandshake`; the closed route uses
`theorem1_leaf_toy_R_core`/`lcLeafReplay`); `theorem1_l3_toy_R` conditional on
`hseq : SequentialSubset p`, `L3ModelL3R`/`HypToyL3R` in general — at the leaf
`L3Closure.antt` (52 at `f529373`; 49 at commit `aaabd75`; adds the general `MeetsClaim_φ`
constructor `l3cMeetsClaim_gen` plus `l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`
projections) refutes `HypToyL3R`/`HypL3R` (`l3cNotHypToyL3R`/
`l3cNotHypToyL3R_handshake`/`l3cNotHypL3R`) and `L3ModelL3R` (`l3cNotL3ModelL3R` via
`l3cErunAbort`), inhabits `LeafHypPointed`/`T1CoreR` (`l3cLeafHypPointed`/`l3cLeafCore`),
`SequentialSubset leafProgram` (`l3cSequential`; universal refuted `l3cNotUniversalSequential`)
and `MeetsClaim_φ leafProgram zero K_toy 64 leafExec` (`l3cMeetsClaim`), supplies
returned-run-restricted `L3ModelL3R`/legacy witnesses (`l3cModelR_returned`/
`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`) and re-exports `l3cLeafConcl`
(`l3cTheorem1_leaf_from_L3m_only`/`l3cTheorem1_l3_toy_R_leaf`/`l3cLeafFromL3_empty`);
unrestricted legacy `L3ModelL3` at the leaf is not refuted and arbitrary-program `L3ModelL3R`
remains open; legacy `InToy` is uninhabited
(`ToyProgram.intoy_uninhabited`), so legacy-`InToy` theorems (`HasRes.has_res`,
`Toy.step_match`/`run_match`, `Witness`, `Theorem1`'s `in_toy`) are vacuous; the toy
match/HasRes layer is ported to `InToyFix.InToyR` in `PortR.antt` (`step_match`/`run_match`/
`root_lm`/`has_res`, concrete `leaf_keep_R`/`leaf_keep_tables_R`) and the old-only replay/
`Keep_BR`/fairness/Theorem 1 wiring in `PortR2.antt` (`replay_has_res_R`/
`replay_has_res_fair_R`, `theorem1_restricted_R`, `theorem1_leaf_toy_R_core`,
`leaf_keep_toyw_R` for `64 ≤ B`, `witness_fails_keep_BR_leaf` for `B < 64`), while legacy
`Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`; `LeafClose.antt` (80, commit
`8f8487a`) closes `NoResidualAbort K_toy leafProgram` (`lcLeafNoResidual`), supplies concrete
leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and `lcLeafReplay`,
and proves the fully closed `theorem1_leaf_toy_R_closed`/`theorem1_leaf_toy_R_closed_keep`
(no remaining hypotheses beyond `R`, `T`, `it`); `ResourcesInst.antt` (25: 24 at `1270a29` on top of `30e077f`, plus `P2_universal_model` at `b3d0f13`)
constructs the concrete semantic `Resources`/`Table` model instance (`modelR`/`modelT` from
trusted `RattleSep.Proofs.Model.build_model (a_table ℕ zero)`) and instantiates `allowModel`/
`allowModel_zero`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, ground 96/32
moves, `res_ret_model`, `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`,
`leaf_keep_R_model` and `has_res_model`; old `codeP0`–`codeP3` have no concrete
`InToyR` inhabitants (`P03Concrete.antt` 83, commit `4c6d887`, proves P0 blocked by
`p0_no_codeP0`/`p0_not_intoy_nil`, documents P1–P3 blockers, and supplies a new
non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/`pu_keep_R`
for all `B`/`puHasRes`; P0–P3 threshold realizations unachieved); `Keep_BE`/
`HasRes` over the extended `StepBE` repertoire without run hypotheses (unrestricted
`Keep_BE` is false: `KeepBE.keep_BE_false`; `PortR2.keep_BE_R_false`; `Vacuity.keepBE_leaf_false`
for `leafProgram` without `InToy`; the old-only bridge in `Theorem1Closed.antt` still needs
its premise; per-run `KeepBE.replay_has_res`/`replay_has_res_fair` and
`PortR2.replay_has_res_R` need `NotStackExhaustStep`); `NotStackExhaustStep` is not derivable
from `InToy`/`ToyCode` alone; executable/MIR correspondence (`RunOf`/`Explanation` → `MIRRun`);
the generic all-step `Valid` + `PhiAgree` → `CallFitsState` bridge and compiled flat/tree simulation (`L2SimInhabit.l2simCall` is degenerate: constant
`callR`, pure-stutter `stutterRun` with no `Starts_B`/`Runs_B`/`FairB`; `L2SimHalting.antt` 17 adds the non-degenerate halting `l2simHalting` over concrete `leafRun`/`callRun`, but the generic all-step bridge and compiled flat/tree correspondence remain open); the `valid_sound` → `Keep_B` link (the bridge lemmas carry an unused
`Valid` premise); `Valid.probe`/`ProbeOK` policy split; `allocate_stack`/`find_thread_local`
per-call charges; the H1 semantic link from `Allow modelT n` to `StackThread.used`/`B`/`w`
(the model is the trusted generic model, not a bespoke interpretation of the toy's allowance
cells; the concrete model instance itself is closed by `ResourcesInst.antt`, and all four
P-code tables now have concrete `ResProof`/`ResRow` instances at `modelT`: `P0_model`–
`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`; `H1Link.antt` (34 at `f529373`; 33 at
`76e1a9f`) adds concrete carrier `AllowHolds`/`AllowPossible`/`allow_possible`, carrier moves,
credit `AllowCredit_calls`/`AllowSound`/`AllowSoundSt`/`AllowSoundSt_calls`/`model_live_sound`
and the `Saved`/`CtxPossible` split/rejoin invariant, proving the possibility-level
stack-credit link to `StackThread.used`/`B`; still open: cell-level iff/countermodel for the
old restore — blocked because trusted `RattleSep.Proofs.Model` exports only `build_model`,
carrier cells/`holds`/`table_at` private, exact needed trusted lemma in
`../research/h1-link-2026-12-25.md` — and concrete-state `AllowSound` (specific carrier
state `g`) threading; `StepMatchPossible` and `StepBMatchPossible` are proved in
`H1StepMatch.antt` 9 (`394d91a`/`fa9c8f9`), model-level `AllowSoundSt` is threaded through
both by `H1StepSound.antt` 2 (`fa9c8f9`; `stepMatch_AllowSoundSt`/`stepBMatch_AllowSoundSt`),
and `CtxPossible_call`/`CtxPossible_return` are the checked call/return semantics;
`L2SimHalting.antt` (17, `394d91a`) proves the non-degenerate halting `l2simHalting` over
`leafRun`/`callRun`, `l2simHaltingNoStackFault`, root-call `valid_phi_leaf_call_fits` and
`haltingClosure`; universal P2 at 8256 is added as `P2_universal_model` (`Toy.P2_universal` is now `pub`)); and
generic `Rule.Logic`/`Leads`/`Measure` rules. `Term.antt`'s old `RootFuel` is unused;
`table_exhausts` is classified as `aborted table_overflow` and now has a concrete
`leafProgramT` witness in `TableWitness.antt` (18: `twStep2`, `twRun`/`twRuns`/`twEnds`,
`twEndClause` for any `K`), with generic table-overflow obligations open.
`valid_sound` and `valid_sound_strong` still do not connect to `Keep_B`. `has_res` for
`K_toy` assembles the full `Keep_BR` from `ResProof` over `InToyR` (`PortR.antt`);
`project_run` produces a local `ErasedRun` (state/step shape) with no fairness or goal
transfer into `Keep_B`/`RattleMachine.Fairness.Run` (the `KeepBE`/`PortR2` bridges
`fair_to_fairMIR`/`fair_to_fairMIR_R` map trusted `IsFair` to `FairMIR`). `theorem1_l3_toy`/
`theorem1_leaf_toy` (and the `R` versions) are conditional on model names/run premises;
`Vacuity.antt` proves `T1Hyp`/`T1Hyp_toy`/`HypL3`/`HypToyL3` empty and `Theorem1Statement`
inhabited only vacuously; `ConcreteT1.antt`/`PortR2.antt`/`LeafClose.antt`/`L3Closure.antt`
and `P03Concrete.antt` (concrete non-empty-argument `InToyR` inhabitant `puInToy` with
`puRequires`/`puResProof`/`pu_keep_R` for all `B`/`puHasRes`; old `codeP0`–`codeP3` blocked)
give concrete leaf instances of `Exec`, `Handshake_code`, `Handshake_ok`, `TableAgree`,
`IsBuiltFrom_φ`, `Requires`, `Side`, `EnvLedger`, `FairNonKilled`, `RunOf`,
`SequentialSubset`, `ResidualLedger`, `ManifestNoResidual`, `MIRRun`, `FairMIR`, `IsFair`,
`Starts_B`, `LeafHypPointed`/`T1CoreR`, `SequentialSubset leafProgram`, `MeetsClaim_φ`
(`l3cSequential`/`l3cLeafHypPointed`/`l3cLeafCore`/`l3cMeetsClaim`), and returned-run-restricted
`L3Model` witnesses (`l3cLegacyModel_returned`/`l3cLeafWitnessLegacy`); `NoResidualAbort` is
closed at the leaf (`lcLeafNoResidual`), `L3ModelL3R` is refuted at the leaf
(`l3cNotL3ModelL3R`); general `MeetsClaim_φ` and `L3Model` remain unknown (unrestricted legacy
`L3ModelL3` at the leaf is not refuted).

### Round-3 merge history (previously drafts; now in the library)

Round 3 (commit `5d4a10b`) merged every previously checked draft; no checked draft remains
unmerged. The files under `../research/drafts/` are historical isolated-check snapshots only.
Counts:

- `Term.antt` — 70 declarations; isolated check at 349 (279 + 70; 7 modules); now 70 in the
  library (with visibility-only `pub` additions in `Toy.antt`).
- `Witness.antt` + `Theorem1.antt` — 57 + 13 declarations; isolated check at 349
  (279 + 57 + 13; 8 modules); now 70 in the library.
- `Allow.antt` — ghost-cell pile checked in isolation at 221 declarations on the round-1
  tree (historical); merged as the pile plus `Top`/`allow_split`/`allow_rejoin` (Allow 2 → 6,
  `ResJudge` split `spend`, `ResCtx` split/rejoin, `step_match_enter` consumption).
- L2 additions — isolated check at 313 (Check +30, Toy +4); now merged (Check 81 → 111, Toy
  120 → 124); round-3 total 457 (Allow 6, Check 111, Lib 0, ResJudge 4, StackMachine 72, Toy
  124, Term 70, Theorem1 13, Witness 57), 180 dependency modules.

### Post-round-3 additions (2026-12-24)

| Module | Commit | Declarations | Total | Report |
|---|---|---:|---:|---|
| `L3.antt` | `7dc9e27` | 50 | 507 | `../research/l3-2026-12-24.md` |
| `L2Sim.antt` | `98f051d` | 54 | 561 | `../research/l2sim-2026-12-24.md` |
| `Replay.antt` | `0409a1e` | 79 | 640 | `../research/replay-2026-12-24.md` |
| `HasRes.antt` | `97877a3` | 89 | 729 | `../research/hasres-2026-12-24.md` |
| `Theorem1.antt` | `ba8b7c2` | 16 (was 13) | 732 | `../research/thm1-wire-2026-12-24.md` |
| `Theorem1Closed.antt` | `ba8b7c2` | 14 | 746 | `../research/thm1-wire-2026-12-24.md` |
| `Theorem1L3.antt` | `ba8b7c2` | 7 | 753 | `../research/thm1-wire-2026-12-24.md` |
| `ToyProgram.antt` | `9e0d50b` | 35 | 788 | `../research/l2sim-inhabit-2026-12-24.md` |
| `L2SimInhabit.antt` | `9e0d50b` | 47 | 835 | `../research/l2sim-inhabit-2026-12-24.md` |
| `InToyFix.antt` | `503de89` | 60 | 895 | `../research/intoy-fix-2026-12-24.md` |
| `KeepBE.antt` | `503de89` | 89 | 984 | `../research/keepbe-2026-12-24.md` |
| `Replay.antt` | `503de89` | +6 (79 → 85) | 990 | `../research/keepbe-2026-12-24.md` |
| `HasRes.antt` | `503de89` | +1 (89 → 90) | 991 | `../research/keepbe-2026-12-24.md` |
| `Theorem1Closed.antt` | `503de89` | −2 (14 → 12) | 989 | `../research/keepbe-2026-12-24.md` |
| `ConcreteT1.antt` | `ff8908f` | 87 | 1076 | `../research/concrete-t1-2026-12-24.md` |
| `InToyFix.antt` | `a116825` | +2 (60 → 62) | 1078 | `../research/port-intoyr-2026-12-24.md` |
| `PortR.antt` | `a116825` | 171 | 1249 | `../research/port-intoyr-2026-12-24.md` |
| `Vacuity.antt` | `d75d952` | 92 | 1341 | `../research/vacuity-audit-2026-12-24.md` |
| `PortR2.antt` | `1f3068e` | 124 | 1465 | `../research/portr2-2026-12-24.md` |
| `LeafClose.antt` | `8f8487a` | 80 | 1545 | `../research/leaf-close-2026-12-24.md` |
| `ResourcesInst.antt` | `30e077f` | 17 | 1562 | `../research/resources-instance-2026-12-25.md` |
| `L3Closure.antt` | `aaabd75` | 49 | 1611 | `../research/l3model-2026-12-25.md` |
| `P03Concrete.antt` | `4c6d887` | 83 | 1694 | `../research/p03-intoyr-2026-12-25.md` |
| `ResourcesInst.antt` | `1270a29` | +7 (17 → 24) | 1701 | `../research/modelp-2026-12-25.md` |
| `H1Link.antt` | `76e1a9f` | 33 (new module) | 1734 | `../research/h1-link-2026-12-25.md` |
| `ResourcesInst.antt` | `b3d0f13` | +1 (24 → 25) | 1735 | `../research/docs-1735-2026-12-25.md` |
| `ResK.antt` | `90bc832` | +43 (new) | 1778 | `../research/arbk-2026-12-26.md` |
| `H1StepMatch.antt` + `L2SimHalting.antt` | `394d91a` | +8 +17 (new) | 1803 | `../research/proof-closures-2026-12-26.md` |
| `H1StepMatch.antt` | `fa9c8f9` | +1 (8 → 9: `StepBMatchPossible`) | 1805 | `../research/h1-step-sound-2026-12-26.md` |
| `H1StepSound.antt` | `fa9c8f9` | +2 (new module) | 1806 | `../research/h1-step-sound-2026-12-26.md` |
| `ResKModel.antt` | `ff924d5` | +14 (new module) | 1820 | `../research/reskmodel-2026-12-26.md` |
| `ResKReplay.antt` | `ff924d5` | +5 (new module) | 1825 | `../research/reskreplay-2026-12-26.md` |
| `ResKLeaf.antt` | `ff924d5` | +1 (new module) | 1826 | `../research/reskleaf-2026-12-26.md` |
| `L2SimBridge.antt` | `ff924d5` | +5 (new module) | 1831 | `../research/l2sim-generic-2026-12-26.md` |
| `L2SimValidR.antt` | `ff924d5` | +1 (new module) | 1832 | `../research/l2sim-generic-2026-12-26.md` |
| `L2SimValidRLeaf.antt` | `ff924d5` | +1 (new module) | 1833 | `../research/l2sim-generic-2026-12-26.md` |
| `TableWitness.antt` | `d29e743` | +18 (new module; `pub mod TableWitness` in `Lib.antt`) | 1851 | `../research/table-witness-2026-12-26.md` |
| `LeafK.antt` | `07276ef` | +25 (new module; `pub mod LeafK` in `Lib.antt`; visibility-only `pub` marks in `ResK` 2 and `TableWitness` 5) | 1876 | `../research/leafk-2026-12-27.md` |
| `Term.antt`, `L3Closure.antt`, `H1Link.antt` | `f529373` | misc2 +9 (`Term` 70 → 75: `p2_fuel`/`p2_rec_fd`/`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`; `L3Closure` 49 → 52: `l3cMeetsClaim_gen`/`l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`; `H1Link` 33 → 34: `AllowSoundSt_used`; no new module; `Lib.antt` unchanged) | 1885 | `../research/misc2-2026-12-27.md` |
| `L2SimBudget.antt` | `ca72f75` | +2 (new module; `pub mod L2SimBudget` in `Lib.antt`, 40 exports + `Lib` = 41 modules; visibility-only `pub` on `L2SimBridge.brMirCallsStep`) | 1887 | `../research/l2sim3-2026-12-27.md` |
| 2026-12-29 batch | HEAD `393189d` | `L3Closure` +2 (52 → 54: `l3cMeetsClaim_gen_K`, `l3cMeetsClaim_always`), `LeafK` +1 (25 → 26: `theorem1_leaf_K_erun_ok`), `H1Link` +1 (34 → 35: `AllowSoundSt_of_credit`), then proof6 `AllowSoundSt_calls_used` (35 → 36; report `research/proof6-2026-12-29.md`), `Term` visibility-only `pub` `rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2`, `P03Concrete` +13 (83 → 96 blocker package incl. `toyA_call_const`/`codeP1_zero_shape`/`codeP2_zero_shape`/`codeP2_base_shape`/`codeP2_rec_shape`/`codeP3_zero_shape`/`codeP1_enter_required`/`codeP2_enter_required`/`codeP3_enter_required`/`res_no_fault`/`res_no_handled_call`), `L2SimBridge` +1 (5 → 6: `flatCallBudget_of_succ`); visibility-only `pub` `StackMachine.project_step`/`stepB_erased`/`project_run`/`Replay.call_over_budget_rejected`/`Check.toy_pc`/`toy_used`/`valid_used`; `L2SimBudget.project_calls_callFits` reverted | 1906 | `../research/docs-1906-2026-12-29.md` |
| 2026-12-30 `sw-lemmas` batch | HEAD `942249a` | `L2SimBridge` +2 (6 → 8: `callFitsState_calls`, `callFitsState_calls_of_le`), `H1Link` +1 (36 → 37: `AllowSoundSt_credit`) → 1909; no `Lib.antt` change, no new module, no trusted edit | **1909** | `../research/sw-lemmas-2026-12-30.md`, `../research/docs-1909-2026-12-30.md`, `../research/docs-773-2026-12-30.md` |
| 2026-12-30 `sw-lemmas2` batch | HEAD `942249a` | `H1Link` +1 (37 → 38: `AllowSoundSt_used_credit`), `H1StepSound` +2 (2 → 4: `stepMatch_AllowSoundSt_credit`, `stepBMatch_AllowSoundSt_credit`) → 1912; `L2SimBridge` stays 8; no `Lib.antt` change, no new module, no trusted edit | **1912** | `../research/sw-lemmas2-2026-12-30.md` |
| 2026-12-30 `sw-lemmas3` batch | HEAD `942249a` (library) / `e54370b` (docs) | `H1Link` +1 (38 → 39: `AllowSoundSt_calls_credit`), `H1StepSound` +2 (4 → 6: `stepMatch_used_le`, `stepBMatch_used_le`) → 1915; `L2SimBridge` stays 8; no `Lib.antt` change, no new module, no trusted edit; peak 18431.2 MB at 18.0 GB cap | **1915** | `../research/sw-lemmas3-2026-12-30.md` |
| 2026-12-30 cert-checker round 10 + red-team round 10 + round 10b + round 10c + red-team round 10d | HEAD `e54370b` (docs-838) | library unchanged 1915/41; cert-checker +43 `tests/test_round10_decoder.py` + 22 `tests/test_redteam_round10.py` (9 soundness bug classes) + 15 `tests/test_redteam_round10b.py` (4 soundness bug classes) + 18 `tests/test_redteam_round10c.py` (4 soundness bug classes: xchg r64 with rbp provenance; rbp-relative slot taint; lea rsp,[rbp+disp] depth preservation; tainted-pointer arithmetic/cmov-dest taint preservation) + 32 `tests/test_redteam_round10d.py` (8 finding groups fixed: ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR↔XMM/float-convert laundering; matched mov rsp,reg restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance; 3 stale expectations updated) → 838/838; eval refresh 838; artifact 282 checksums now (including docs-806, sw-lemmas3 and redteam-round10d; 283 after docs-838) | **1915** | `../research/checker-round10-2026-12-30.md`, `../research/redteam-round10-2026-12-30.md`, `../research/integrate4-round10-2026-12-30.md`, `../research/redteam-round10b-2026-12-30.md`, `../research/redteam-round10c-2026-12-30.md`, `../research/redteam-round10d-2026-12-30.md`, `../research/docs-838-2026-12-30.md` |
| **Final library** | HEAD `e54370b` (library `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 on `0773c1c` docs on `393189d` on `2f972ab` on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on `07276ef` on `1737bfa` on `0034605`) | — | **1915** | 41 modules, 229 dependency modules |

Final per-module: Allow 6, Check 111, ConcreteT1 87, H1Link 39, H1StepMatch 9, H1StepSound 6,
HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54, L2SimBridge 8, L2SimBudget 2, L2SimHalting 17, L2SimInhabit 47,
L2SimValidR 1, L2SimValidRLeaf 1, L3 50, L3Closure 54, LeafClose 80, LeafK 26, Lib 0, P03Concrete 96,
PortR 171, PortR2 124, Replay 85, ResJudge 4, ResK 43, ResKLeaf 1, ResKModel 14,
ResKReplay 5, ResourcesInst 25, StackMachine 72, TableWitness 18, Term 75, Theorem1 16,
Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92, Witness 57 (sum 1915), 41
modules, 229 dependency modules. `Lib.antt` re-exports 40 modules (adds `pub mod L2SimBudget`
between `pub mod L2SimBridge` and `pub mod L2SimHalting`; now 45 lines / 829 bytes); `Lib` is module 41.

### `L2SimBudget.antt` (2 declarations, new module `ca72f75`, report `../research/l2sim3-2026-12-27.md`)

- `callFitsState_brMirCallsStep` (`abbrev pub`): `{p : Program} {w : FunctionId → ℕ} {B : ℕ} →
  (st : StackThread) (world : World) (callee : Callee) (args : List Value) (result : Concrete) →
  (next : Caller) (callers : List Caller) (awake : is_asleep world zero ≡ false) →
  st.used + w callee.id ≤ B → CallFitsState w B (live st world) (brMirCallsStep p world callee args
  result next callers awake) × NotStackExhaustStep (brMirCallsStep p world callee args result next
  callers awake)`; proof `(le, tt)`.
- `runB_step_match` (`abbrev pub`, inside `mod _ ⦃R : Resources⦄ (T : Table ℕ) where`, section
  args `⦃R⦄ (T)`): `{p : Program} {w : FunctionId → ℕ} {code : CodeTable} {B : ℕ} {inv :
  Invocation} → (henter : (callee : Callee) (args : List Value) (result : Concrete) → enter p
  (call callee args result) ≡ code callee.id args) → (r : RunB p w B inv) → (t : ℕ) → (ms :
  MatchState T w code B (r.state t)) → MatchPossible T w code B (r.state t) ms → MatchPossible T w
  code B (r.state (suc t)) (stepB_match_enter T {p = p} henter (r.step t) ms)`; proof
  `StepBMatchPossible T {p = p} {w = w} henter (r.step t) ms hp`.
- `L2SimBridge.brMirCallsStep` is visibility-only `pub` (`abbrev` → `abbrev pub`; 5 declarations
  unchanged). Blocked at the 18 GiB cap: 15-clause `cdStepLeLive` (1408 bytes failed, peak
  18432.0 MB), 14-clause `cdStepLe`/`cdMoveLe` and the 8-declaration helper subset (45056 bytes
  failed, 18431.5 MB), `flatCallBudget_callRun` (22528 bytes failed, 18431.6 MB),
  `flatCallBudget_of_succ` with `Check` pub marks (22528 bytes failed, 18431.5 MB). Limits:
  no `CallFitsState`-level `RunB`/`StepB` correspondence, no `RunB`-level `CallFitsRun`, general
  `FlatCallBudget`/`FlatCallBudgetIndirect` derivation open, `StackMachine.project_step` still
  private.

Reports: `../research/merge-round3-2026-12-24.md`,
`../research/termination-endings-draft-2026-12-23.md`,
`../research/theorem1-witness-draft-2026-12-23.md`,
`../research/allow-h1-design-2026-12-23.md`,
`../research/l2-probe-valid-sound-2026-12-23.md`,
`../research/l3-2026-12-24.md`, `../research/l2sim-2026-12-24.md`,
`../research/replay-2026-12-24.md`, `../research/hasres-2026-12-24.md`,
`../research/thm1-wire-2026-12-24.md`, `../research/runtime-fixes-2026-12-24.md`,
`../research/cert-checker-2026-12-24.md`, `../research/l2sim-inhabit-2026-12-24.md`,
`../research/intoy-fix-2026-12-24.md`, `../research/keepbe-2026-12-24.md`,
`../research/eval-harness-2026-12-24.md`, `../research/concrete-t1-2026-12-24.md`,
`../research/port-intoyr-2026-12-24.md`, `../research/vacuity-audit-2026-12-24.md`,
`../research/portr2-2026-12-24.md`, `../research/artifact-2026-12-24.md`,
`../research/docs-1465-2026-12-24.md`, `../research/leaf-close-2026-12-24.md`,
`../research/docs-1545-2026-12-25.md`,
`../research/resources-instance-2026-12-25.md`, `../research/l3model-2026-12-25.md`,
`../research/docs-cleanup-2026-12-25.md`, `../research/docs-1611-2026-12-25.md`,
`../research/p03-intoyr-2026-12-25.md`, `../research/artifact-refresh-1611-2026-12-25.md`,
`../research/docs-1694-2026-12-25.md`, `../research/modelp-2026-12-25.md`,
`../research/h1-link-2026-12-25.md`, `../research/docs-1734-2026-12-25.md`,
`../research/docs-1735-2026-12-25.md`,
`../research/checker-hardening-2026-12-26.md`,
`../research/arbk-2026-12-26.md`,
`../research/runtime-integration-2026-12-26.md`,
`../research/real-elf-2026-12-26.md`,
`../research/proof-closures-2026-12-26.md`,
`../research/h1-step-sound-2026-12-26.md`,
`../research/docs-1803-2026-12-26.md`,
`../research/docs-1806-2026-12-26.md`,
`../research/reskmodel-2026-12-26.md`,
`../research/reskreplay-2026-12-26.md`,
`../research/reskleaf-2026-12-26.md`,
`../research/l2sim-generic-2026-12-26.md`,
`../research/checker-rattleframe-2026-12-26.md`,
`../research/checker-analyzer-2026-12-26.md`,
`../research/docs-1833-2026-12-26.md`,
`../research/checker-restoreprov-2026-12-26.md`,
`../research/docs-145-2026-12-26.md`,
`../research/leafk-2026-12-27.md`,
`../research/checker-widen-forms-2026-12-27.md`,
`../research/docs-1876-2026-12-27.md`,
`../research/checker-forms-round2-2026-12-27.md`,
`../research/misc2-2026-12-27.md`,
`../research/docs-1885-2026-12-27.md`,
`../research/l2sim3-2026-12-27.md`,
`../research/checker-hardening-round3-2026-12-27.md`,
`../research/docs-1887-2026-12-27.md`,
all indexed in `../research/README.md`. Related
non-library artifacts: `../artifact/` (commit `9cc291f`: `verify.py`,
`reproduce.ps1`, `manifest.json`, `checksums.sha256`, `verify-output.txt`, README; stage
`M1-toy-partial-1545`, 24-module/1545 static scan, 129 checksum entries, `RESULT: PASS`;
never invokes `antt`; refreshed to 1545 in commit `a43e8fd`, 129 checksum entries, refreshed to 1701/27 in commit `5e22a45`, refreshed to 1734/28 in commit `e212334` (144 checksum entries), refreshed to 1803/31 (`M1-toy-partial-1803`, 157 checksum entries, `RESULT: PASS`), refreshed to 1806/32 (`M1-toy-partial-1806`, 160 checksum entries, `RESULT: PASS`), refreshed to 1876/40 (`M1-toy-partial-1876`, 1876 declarations / 40 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-27 pass, 313 cert tests, 209 checksum entries, `RESULT: PASS`), and to 1885/40 (`M1-toy-partial-1885`, 1885 declarations / 40 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-27 pass, 335 cert tests, 213 checksum entries, `RESULT: PASS`; 212 before `docs-1885`), and to 1887/41 (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-27 pass, 348 cert tests, 218 checksum entries, `RESULT: PASS`; 217 before `docs-1887`), and to 1887/41 with zero warnings, peak 18431.8 MB, cert-checker 384 (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-27 pass, 384 cert tests, 222 checksum entries, `RESULT: PASS`; 221 before `docs-384`), and to 1887/41 with zero warnings, peak 18431.8 MB, cert-checker 392 (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-27 pass, 392 cert tests, 224 checksum entries, `RESULT: PASS`; 223 before `docs-392`), and to 1887/41 with zero warnings, peak 18431.8 MB, cert-checker 424 (`M1-toy-partial-1887`, 1887 declarations / 41 modules including `LeafK` 25, `TableWitness` 18, `ResK` 43, `ResKModel` 14, `ResKReplay` 5, `ResKLeaf` 1, `H1StepMatch` 9, `H1StepSound` 6, `L2SimBudget` 2, `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1 and `L2SimHalting` 17; 2026-12-27 pass, 424 cert tests, 227 checksum entries, `RESULT: PASS`; 226 before `docs-424`), and to 1906/41 with zero warnings, peak 18431.5 MB, cert-checker **634/634** (`M1-toy-partial-1906`, 1906 declarations / 41 modules including `H1Link` 36, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96 and `L2SimBridge` 6; 2026-12-29 pass, 634 cert tests, 253 checksum entries, `RESULT: PASS`; 252 before `docs-1906`), 1851/39 ninth pass (268 cert tests, 204 entries), 1851/39 eighth pass (248 cert tests, 193 entries), 1851/39 seventh pass (218 cert tests, 190 entries), 1851/39 sixth pass (195 cert tests, 187 entries)),
`../prototype/budget/` (Python stdlib prototype, 27/27 tests pass, not
a P0 implementation); `../prototype/manifest/` (Python stdlib manifest-generator prototype,
sample log/manifest, not the P3.5 output); `../prototype/eval/` (dry-run E1'–E12' harness:
125 rows, 69 pass, 0 fail, 56 blocked; manifest generator; deterministic; parses captured
753/15 check log, no `antt` run; harness shape only, **not paper results**);
`../prototype/cert-checker/` (Python 3 stdlib
`rq1-stack-cert/1` checker prototype: canonical JSON, ELF64 reader, x86-64 decoder subset,
`V(E,C)` with corrected budget arithmetic `reserve == 4112`/`E_rt >= 16`/`threshold = B_root +
E_rt + E_sig`, interval post-fixpoint, probe policies, 52 codes, reference analyzer for
small fixtures; **838/838 tests pass, no skips** via `python -m unittest discover -s tests` (round 10 + red-team round 10 + round 10b + round 10c + round 10d: +43 `tests/test_round10_decoder.py` rol/ror constprop incl. by-CL, F7 /4-/7 one-operand mul/imul/div/idiv rax/rdx folding, packed integer SSE2 `66 0F 60-6D/74-76` read-only decode + `66 0F 71-73` imm8 shift groups; +22 `tests/test_redteam_round10.py` 9 soundness bug classes fixed RT10-1..RT10-9; round 10b (+15 tests, 4 soundness bug classes fixed); round 10c (+18 tests, 4 soundness bug classes fixed); round 10d (+32 tests, 8 finding groups fixed, 3 stale expectations updated in `tests/test_pointer_arith.py`/`tests/test_lea_access_and_crossbase.py`/`tests/test_leave_ripmem.py`); 2026-12-29
round 7 + red-team + round 8: constprop `lea`/`movzx`/`movsx`/`movsxd`/`sal`/`sar` +32, real-ELF RELRO/dynamic/symbol
shapes +38, hardening folded const-index restore + component-wise rbp widening + manifest/CODES
audit +30, red-team fixes +19+29, round 8 bitwise/not/neg/imul constprop + decoder forms +
deterministic fuzz +22+21+10, E7 prep Linux script + `backend_forms_pie` fixture +9; 2026-12-27
round 6: sound intra-block constant propagation, 32 new tests in `tests/test_index_constprop.py`
— decode additive `const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov
copies, same-reg xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single
`_const_result` shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses`
(exact unsigned 64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts
unknown); `analyzer.py` docstring-only; 3 stale no-propagation expectations in
`tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no
fixture changes (12 certified functions mir 0..11 + probes mir 12..18, elf sha256
`48819adf...`, plan `bc978e60...`); limits: straight-line only, no memory/lea/multi-register
except same-reg zero idiom propagation, wrap-exact add/sub and hardware shift-count masking
unknown, no-base SIB never folded stack-relative, folded spilled-slot restores
`unsupported_dynamic`; 2026-12-27 round 5: 8 new tests — 7 in `tests/test_index_constfold.py` `TestRound5ImmIndexAndNoBaseSib`,
1 in `tests/test_tooling.py`: 32-bit `B8`/`C7` zero-extended and REX.W `C7` sign-extended
const-index folds pinned, high-bit zero-extension store rejects `access_above_entry`, REX.W
`C7 -1` disp -24/depth 56/bound 64, partial/copy writes still kill and reject
`indexed_stack_access`, no-base SIB constant/no-provenance index stays ordinary non-stack
with escape tracking preserved while provenance index still rejects `indexed_stack_access`,
checker.py docstring-only; fixture 12 certified functions mir 0..11 (`const_index_fold`
@0x1640 phi 80) + probes mir 12..18 (`killed_const_index_probe` @0x1740 ->
`indexed_stack_access` at 0x1750), TEXT_SPAN 0x800, `tests/test_hardening_round3.py`
manifest ids 0..11; round-5 limits: constants only
from full-width immediate movs in straight-line blocks, any write kills, no copy/ALU/xor-zero
propagation, no-base SIB never folded stack-relative, folded spilled-slot restores
`unsupported_dynamic`, far offsets >= 2^63 like directly encoded far offsets; 2026-12-27
round 4 constant-index folding: 36 tests in `tests/test_index_constfold.py` — `Instr.const_imm`
for full-width `B8`/`C7` reg-immediate moves, intra-block `consts` state in
`_resolve_lea_accesses` with kill on any write/partial write and clear at branch targets/calls/
jumps/rets/leave, `_s64`-reduced folding of `c*scale` into exact stack displacement via
`_check_access(depth_shift=...)`, folded Push/Pop bounds and analyzer phase-3 validation with
pop post-pop rsp semantics, non-constant index still rejects `indexed_stack_access`; limits:
full-width immediate movs only per straight-line segment, no copy/arith/xor-zero propagation,
no-base SIB not folded, folded spilled-slot restores `unsupported_dynamic`, far offsets
>= 2^63 like directly encoded far offsets; 2026-12-27
round 3 hardening: 13 tests in `tests/test_hardening_round3.py` — fixed-seed deterministic
differential on 160 structured + 100 unstructured programs + 20 single-bit mutants,
analyzer/cert/check determinism, claim/explicit `policy_report` agreement, accepted certs
re-verify, independent conservative frame bound and `frame_bound = req - 1` rejected, 8 targeted
out-of-frame cases, 30 random large negative-disp samples, above-entry store and
red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0
dead/reserved; CLI/manifest byte determinism across two emits for both policies and single-byte
raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no bugs found; 2026-12-27
round 2: P2 window transient call dip (`CallRel`/`CallInd` peak `s+8` checked against the
reserve and included in `W_max`, `s` propagated unchanged; stable-depth loops with call
accept, straight-line consecutive calls no longer accumulate, growing loops still reject),
decoder `0F AE E8/F0/F8` lfence/mfence/sfence exact bare `Neutral` and `0F AE /7` clflush m8
read-class (other `0F AE` forms reject), expanded deterministic ELF fixture 12 certified
functions mir 0..11 + probes mir 12..18, text span 0x800, elf sha256 `48819adf...`, plan
`bc978e60...`, 22 tests in `tests/test_forms_round2.py`; 2026-12-27
widening/forms round: bounded threshold widening `WIDEN_AFTER = 64` ladder to `MAX_PHI`,
per-component snapping, phase-2 post-fixpoint unchanged; `shld`/`shrd` `0F A4/A5/AC/AD`,
`movbe` `0F 38 F0/F1`, `crc32` `F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`; indexed operand
metadata `index_reg`/`scale`/`sib_base_reg` with `base_reg`/`mem_kind` shape preserved;
shared-resolver reject codes `indexed_stack_access`/`stack_ptr_escape`; `enter`/`ret imm16`
still `unsupported_instr` with exact reasons; Rattle end-to-end fixtures; 45 tests in
`tests/test_widen_and_forms.py`; `tests/test_certcheck.py` unchanged; 2026-12-27
tooling round: `certcheck/tooling.py` strict `rq1-stack-cert-job/1` job parser, P2/P3 policy
wiring, `emit_certificate`/`emit_job` analyzer driver, canonical `rq1-stack-cert-manifest/1`
sidecar with `parse_manifest_bytes`/`verify_manifest_bytes`; `certcheck/emit_cli.py`
`emit|verify|verify-manifest`; 20 new tests in `tests/test_tooling.py`; deterministic
byte-built x86-64 ELF64 static PIE fixture `tests/fixtures_elf/rattle_shapes_pie.elf`, 16384 B,
sha256 `76b8090c...`, covering 8 certified + 4 uncertified probe functions; 12 remaining
real-Rattle-ELF rejection points in `tests/fixtures_elf/README.md`; `tests/test_certcheck.py`
unchanged `1ea045d8b83c`); hardened 2026-12-26 with Rattle frame shape (`LeaStackAddr`, non-VEX `movaps`/`movapd`, above-entry
callee-saved frame saves protecting return slot `[0,8)`, matched `mov rsp,reg` restores,
analyzer rbp intervals), analyzer intra-function jump-table CFG edges for resolved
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
pop; gaps: `enter` (C8) and `ret imm16` rejected, privileged/runtime forms rejected,
indexed stack-derived accesses rejected `indexed_stack_access`, post-escape non-stack reads
rejected `stack_ptr_escape` (straight-line-segment scoped; non-indexed `push qword [reg]`
through provenance still Neutral; storing rsp/rbp itself is not escape), non-exact/unknown
pointer arithmetic, drift through unknown writes, no proved x86 checker; reference model only, not the
proved checker);
`../witnesses/` (candidate witness sources, surface-syntax checked only, not
compiled/proved/run); `../research/runtime-handshake-impl-2026-12-23.md`,
`../research/l3-2026-12-24.md` and `../research/runtime-fixes-2026-12-24.md` (source-level
runtime edits in `D:\rq1-work\runtime-handshake` and the fixed copy
`D:\rq1-work\work-runtime`: `MainReserveAtLeast`/`counts_main_reserve`, `is_for`/
`with_main_runtime_reserve` checks, bootstrap `0 (reserve + 16)`, tied constants, startup
`X_rt` lemma stub, mechanical arity propagation across 22 files; still unbuilt/unproved,
needs re-proof/regeneration before merge).

## Dropping into a Rattle tree

Copy the `rattle/` subtree of this directory into a Rattle checkout at commit `3237c14`:

```text
copy m1\rattle\logic\stack  ->  <rattle>\logic\stack
```

so the sibling mount paths in `antt-project.json` (`../assertions`, `../semantics/denotation`,
`../semantics/machine`, `../../antt/port/collections`, ...) resolve. Do not merge anything
into `logic/semantics` or `logic/triples`. Keep every `.antt` file LF: CRLF is rejected by
AnTT. The copied files are byte-identical to the verified library (LF, no CR bytes).

## Check

Fresh no-cache check on the build machine (exit 0; recorded for the 1915 state at HEAD `e54370b` —
library commit `942249a` sw-lemmas + sw-lemmas2 + sw-lemmas3 (`H1Link` 39, `H1StepSound` 6, `L2SimBridge` 8) on `0773c1c` docs on `393189d` on `2f972ab` (trim imports, 0 warnings) on `a1679d9` on `aa661f6` on `ca72f75` on `518c805` on `f529373` on `7dedf3f` on `522bc86` on `6bd11dd` on
`07276ef` on `1737bfa` on `0034605` on `66ca182` on `7a793f8` on `25465b6` on `d5b4e30` on
`ed3fd28` on `7826f32` on `a908441` on `71713cc` on `d29e743`, docs/artifact at `e54370b`,
on 2026-12-30;
**0 warnings**, peak process/job 18431.2 MB at the 18.0 GB cap; the
safe wrapper
`D:\rq1-work\check-stack.ps1` defaults to an 18 GiB Job Object cap because a 16 GiB cap OOMs
at this size):

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src
```

Expected output summary (2026-12-30, 1915 declarations; per-module counts below updated for 2026-12-30: `H1Link` 39, `L2SimBridge` 8, `L3Closure` 54, `LeafK` 26, `P03Concrete` 96):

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
`Theorem1L3` 7, `Toy` 124, `ToyProgram` 35, `Vacuity` 92, `Witness` 57 (sum 1915). History:
round 2 was 279 (Allow 2, Check 81, Lib 0, ResJudge 4, StackMachine 72, Toy 120); partial
round-2 baseline was 239 (2/81/0/4/72/80); round 1 was 220 (2/81/0/4/56/77); round 0 was 180
(2/80/0/4/33/61); round 3 was 457 (9 modules); L3 507, L2Sim 561, Replay 640, HasRes 729; late
batch Theorem1 +3, Theorem1Closed +14, Theorem1L3 +7 → 753; ToyProgram +35 and L2SimInhabit
+47 → 835; InToyFix +60 → 895; KeepBE +89, Replay +6, HasRes +1, Theorem1Closed −2 → 989;
ConcreteT1 +87 → 1076; InToyFix +2 (60 → 62) and PortR +171 → 1249; Vacuity +92 → 1341;
PortR2 +124 → 1465; LeafClose +80 → 1545; ResourcesInst +17 → 1562; L3Closure +49 → 1611;
P03Concrete +83 → 1694; ResourcesInst +7 (17 → 24) → 1701; H1Link +33 (new module) → 1734
(28 modules); ResourcesInst +1 (24 → 25: `P2_universal_model`) → 1735; ResK +43 (new module)
→ 1778 (29 modules); H1StepMatch +8 and L2SimHalting +17 (two new modules) → 1803 (31
modules); H1StepMatch +1 (8 → 9: `StepBMatchPossible`) and new H1StepSound +2 → 1806 (32
modules); ResKModel +14, ResKReplay +5, ResKLeaf +1, L2SimBridge +5, L2SimValidR +1 and
L2SimValidRLeaf +1 (six new modules) → 1833 (38 modules); TableWitness +18 (new module) →
1851 (39 modules); LeafK +25 (new module; visibility-only `pub` marks in `ResK` 2 and
`TableWitness` 5) → 1876 (40 modules); misc2 +9 (Term 70 → 75 with `p2_fuel`/`p2_rec_fd`/`rootfuel_P2`/`run_terminates_P2`/`ends_exists_P2` completing the P0–P3 `RootFuel` family, L3Closure 49 → 52 with `l3cMeetsClaim_gen`/`l3cMeetsClaim_no_residual`/`l3cMeetsClaim_ends`, H1Link 33 → 34 with `AllowSoundSt_used`; no new module; `Lib.antt` unchanged) → 1885 (40 modules); L2SimBudget +2 (`callFitsState_brMirCallsStep`, `runB_step_match`; new module, `Lib.antt` adds `pub mod L2SimBudget`, 40 exports + `Lib` = 41 modules; visibility-only `pub` on `L2SimBridge.brMirCallsStep`) → 1887 (41 modules); cert-checker 168 tests at `71713cc` (cross-base spilled restore slots,
`LeaStackAddr`-derived stack accesses), then cert-checker 195 at `7826f32` (64-bit
`mov GPR,rbp` copy origins, provenance-preserving pointer arithmetic), then cert-checker 218 at
`d5b4e30` (rbp-Top gap fallback for rbp-based accesses/restores/spilled slots, neutral integer
codegen forms), then cert-checker 248 at `7a793f8` (explicit `Leave` (C9) semantics,
RIP-relative/absolute non-branch memory metadata, push/pop r/m64 memory forms; `enter` and
`ret imm16` still rejected), then cert-checker 268 at `0034605` (2026-12-27 tooling round:
strict `rq1-stack-cert-job/1` job parser, P2/P3 policy wiring, `emit_certificate`/`emit_job`
driver, canonical `rq1-stack-cert-manifest/1` sidecar, `emit_cli`, 20 tests in
`tests/test_tooling.py`, deterministic byte-built ELF64 static PIE fixture
`tests/fixtures_elf/`), then cert-checker 313 at `6bd11dd` (2026-12-27 widening/forms round:
bounded threshold widening `WIDEN_AFTER = 64` ladder to `MAX_PHI`, per-component snapping,
phase-2 post-fixpoint unchanged; `shld`/`shrd` `0F A4/A5/AC/AD`, `movbe` `0F 38 F0/F1`,
`crc32` `F2 0F 38 F0/F1` incl. `66 F2 0F 38 F1`; indexed operand metadata
`index_reg`/`scale`/`sib_base_reg`; shared-resolver reject codes `indexed_stack_access` and
`stack_ptr_escape`; `enter`/`ret imm16` still `unsupported_instr` with exact reasons; Rattle
end-to-end fixtures; 45 tests in `tests/test_widen_and_forms.py`; `tests/test_certcheck.py`
unchanged), then cert-checker 335 at `7dedf3f` (2026-12-27 round 2: P2 window transient call
dip (`CallRel`/`CallInd` peak `s+8` checked against the reserve and included in `W_max`, `s`
propagated unchanged; stable-depth loops with call accept, straight-line consecutive calls no
longer accumulate, growing loops still reject); decoder `0F AE E8/F0/F8` lfence/mfence/sfence
exact bare `Neutral` and `0F AE /7` clflush m8 read-class, other `0F AE` forms reject; ELF
fixture expanded to 12 certified functions mir 0..11 + probes mir 12..18, text span 0x800, elf
sha256 `48819adf...`, plan `bc978e60...`; 22 tests in `tests/test_forms_round2.py`), then
cert-checker 348 at `aa661f6` (2026-12-27 round 3 hardening: 13 tests in
`tests/test_hardening_round3.py` — fixed-seed deterministic differential on 160 structured + 100
unstructured programs + 20 single-bit mutants, analyzer/cert/check determinism, claim/explicit
`policy_report` agreement, accepted certs re-verify, independent conservative frame bound and
`frame_bound = req - 1` rejected, 8 targeted out-of-frame cases, 30 random large negative-disp
samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with
literal raise sites, 0 dead/reserved; CLI/manifest byte determinism across two emits for both
policies and single-byte raw tamper detection for cert/manifest/ELF; `certcheck/` untouched, no
bugs found), then cert-checker 384 at `01c2527` (2026-12-27 round 4 constant-index folding: 36,
then 392 at `4b4db4f` round 5: 8 new tests (7 in `tests/test_index_constfold.py`, 1 in
`tests/test_tooling.py`), 32-bit/sign-extended const-index folds pinned, no-base SIB constant
index stays ordinary non-stack with escape tracking preserved (provenance index still
`indexed_stack_access`), fixture 12 certified functions mir 0..11 (`const_index_fold` phi 80) +
probes mir 12..18 (`killed_const_index_probe` @0x1740), TEXT_SPAN 0x800, elf sha256
`48819adf...`, plan `bc978e60...`, `tests/test_hardening_round3.py` manifest ids 0..11,
then 424 at `64e5b2a` round 6: 32 new tests in `tests/test_index_constprop.py` (decode additive
`const_op`/`const_src`/`const_width`/`const_arg` metadata for reg-reg mov copies, same-reg
xor/sub zero idiom, add/sub imm, inc/dec, shl/shr imm8/1; `checker.py` single `_const_result`
shared helper before the `_written_gprs` kill loop in `_resolve_lea_accesses` (exact unsigned
64-bit, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts unknown);
`analyzer.py` docstring-only; 3 stale no-propagation expectations in
`tests/test_index_constfold.py` updated to non-propagated killers (43 cases unchanged); no
fixture changes; limits: straight-line only, no memory/lea/multi-register except same-reg zero
idiom propagation, wrap-exact add/sub and hardware shift-count masking unknown, no-base SIB
never folded stack-relative, folded spilled-slot restores `unsupported_dynamic`), eval refresh
(E7-SUITE 424, n == 424, tests_sha256 1ea045d8b83c, results 50f1b276, manifest 8e819e1d,
manifest.yaml 6e66b924), artifact 226/227 checksums, then **634** at HEAD `4226ca9` round 7:
424 baseline + 9 E7 (`tests/test_e7_backend_forms.py`) + 32 constprop round 7
(`tests/test_constprop_round7.py`: `lea` const_index/const_scale, `movzx`/`movsx`/`movsxd`,
`sal`/`sar`; combined fixture 15 certified functions mir 0..14 (incl. `const_prop_chain` @0x1680 phi 72, `bitwise_const_chain` @0x16C0 phi 72, `backend_ops_round8` @0x1780 phi 72) + 9 probes mir 15..23 (incl. `imul_overflow_probe` @0x1800→0x1811), TEXT_SPAN 0xA00, elf sha256
`ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8`, plan sha256
`23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d`) + 38 real-ELF shapes
(`tests/test_round7_elf_shapes.py`: `.data.rel.ro`/`.data.rel.ro.local` pointer slots,
dynamic-tag policy, `.symtab`/`.dynsym` STT_FUNC discovery `symbols` job form, PT_LOAD alignment,
`ElfImage.pointer_slot`) + 30 hardening (`tests/test_hardening_round7.py` 22 +
`tests/test_tooling.py` 8: folded const-index spilled-slot restore, component-wise rbp widening
snapping, manifest canonical key-order + cross-checks + verdict consistency, reject-code AST
audit); E7 prep `scripts/e7_real_elf_prepare.sh` + `backend_forms_pie.elf` sha256
`78adf329b12ab7a89755c8db3b4b332fa5e209b9c4657c81900e6c8d90922558` / plan sha256
`997f1ff1051f8f9dbd02997b18b655d21f56be7956184d849ad60dcd5296bd04`, 9 tests, host probe no
WSL/gcc/clang/nm, bash WSL stub, script static-tested only; no skips;
`tests/test_certcheck.py` unchanged sha256
`1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035`; limits: straight-line
const scope, `.data.rel.ro` not `ro_bytes` dynamic-witness source, DT_NEEDED/PT_INTERP/TEXTREL/
writable+exec PT_LOAD/nonzero init-fini rejected, symbol discovery needs section headers,
`p_align` < 4096 uses 4096 congruence, no proved x86 checker, E7 real-ELF needs Linux x86_64
host), eval refresh (E7-SUITE 634, n == 634, tests_sha256 1ea045d8b83c, results 1371b10c,
manifest d7790db3, manifest.yaml 58bc93c0), artifact 252/253 checksums; 36
tests in `tests/test_index_constfold.py` — `Instr.const_imm` for full-width `B8`/`C7`
reg-immediate moves, intra-block `consts` state in `_resolve_lea_accesses` with kill on any
write/partial write and clear at branch targets/calls/jumps/rets/leave, `_s64`-reduced folding
of `c*scale` into exact stack displacement via `_check_access(depth_shift=...)`, folded
Push/Pop bounds and analyzer phase-3 validation with pop post-pop rsp semantics, non-constant
index still rejects `indexed_stack_access`, folded spilled-slot restores `unsupported_dynamic`;
limits: full-width immediate movs only per straight-line segment, no copy/arith/xor-zero
propagation, no-base SIB not folded, far offsets >= 2^63 like directly encoded far offsets),
and the `2f972ab` trim removes 890 unused import names across 29 files (`use` lines only, 0
declaration changes, no memory headroom recovered so the cap-blocked L2Sim call-budget route
stays blocked).
The per-module
lines use `0 rejected, 0 with holes`; the library line uses `0 not`. There are now 0 warnings
(previously unused-import only; removed by the `2f972ab` trim).

Cached run on the same machine (after the cache exists):

```powershell
$env:ANTT_CACHE_DIR = "D:\rq1-work\antt-cache2"
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 -j 1 logic\stack\src
```

Substitute the AnTT binary path for your checkout. `--arena-nodes 33554432` and
`--memory-limit 8GiB` are machine workarounds, not properties of the library. Use
`--memory-limit 8GiB` for fresh no-cache checks: the earlier larger memory-limit value caused
host commit spikes and is not used; the safe wrapper `D:\rq1-work\check-stack.ps1` defaults
to an 18 GiB Job Object cap because a 16 GiB cap OOMs at this size. `--arena-nodes 16777216`
worked on an earlier check but
intermittently failed to open a session on this machine during the fresh check, so use
`33554432`.

## Environment note

- AnTT source was extracted from the `antt/` directory of Rattle @ `3237c14`'s git store.
  The `antt` binary was built with stable Rust 1.100.1 on Windows GNU with local source
  patches for Windows (e.g. `mmap` → `VirtualAlloc`). The build tree, patches and binary are
  environment-only and are not part of this repository.
- AnTT requires LF line endings; CRLF `.antt` files are rejected. The files under
  `m1/rattle/logic/stack/` preserve the verified bytes and LF.
- The default AnTT arena size failed on this machine, so checks pass
  `--arena-nodes 33554432` (earlier checks used `--arena-nodes 16777216`, which intermittently
  failed to open a session on this machine); a fresh no-cache full check also needs
  `--memory-limit 8GiB` (do not raise it: the old larger value caused host commit spikes).
  Cached checks use `--arena-nodes 33554432 -j 1` with `ANTT_CACHE_DIR`. The safe wrapper
  `D:\rq1-work\check-stack.ps1` defaults to an 18 GiB Job Object cap because a 16 GiB cap OOMs
  at this size; the exact `antt.exe` command keeps `--memory-limit 8GiB`.
- Round 3's `Allow.antt` imports `RattleSep.Places.Runs` (`each_cut`, `each_append`), so the
  dependency count rose from 137 to 180 modules; the 2026-12-24 modules (`L3`, `L2Sim`,
  `Replay`, `HasRes`, `ToyProgram`, `L2SimInhabit`, `InToyFix`, `KeepBE`, `ConcreteT1`,
  `PortR`, `Vacuity`, `PortR2`) and `LeafClose` keep the same 180 dependency modules;
  `ResourcesInst` (importing `RattleSep.Proofs.Model`) raises the dependency count to 229, and
  `L3Closure`, `P03Concrete`, the 1701 `ResourcesInst` additions, `H1Link`, the 1735
  `P2_universal_model` addition, and the 2026-12-26 `ResK`/`H1StepMatch`/`H1StepSound`/
  `L2SimHalting`/`ResKModel`/`ResKReplay`/`ResKLeaf`/`L2SimBridge`/`L2SimValidR`/
  `L2SimValidRLeaf` modules keep 229.
- Everything under `logic/stack/src` is toy/proposed M1 vocabulary for the kill-gate, not
  the final RQ1 stack logic, checker, or runtime. Remaining obligations and `[check]` items
  are listed in [`../m1-status.md`](../m1-status.md). Legacy `InToy` is proved uninhabited
  (`ToyProgram.intoy_uninhabited`); `InToyFix.InToyR` is inhabited and the toy match/HasRes
  layer is ported to it in `PortR.antt` (`has_res` for `K_toy`, concrete `leaf_keep_R`/
  `leaf_keep_tables_R`), while `Replay`/`KeepBE`/`Theorem1*` still take legacy `InToy`;
  `ConcreteT1.antt` gives a concrete leaf run and `theorem1_leaf_toy`; `PortR2.antt` ports
  the old-only replay/`Keep_BR`/fairness/Theorem 1 wiring to `InToyR` (concrete
  `theorem1_leaf_toy_R_core` leaves only `NoResidualAbort K_toy leafProgram`; leaf `Keep_BR`
  threshold sharp at 64); `LeafClose.antt` (80) closes `NoResidualAbort K_toy leafProgram`
  (`lcLeafNoResidual`), refutes the universal `is_built`/`handshake_code` fields, supplies
  concrete leaf `lcMirRun`/`lcFairMIR`/`lcFairRun`/`lcStartsB`/`lcMirNoStackExhaust` and
  `lcLeafReplay`, and proves the fully closed `theorem1_leaf_toy_R_closed`/`_closed_keep`;
  `ResourcesInst.antt` (25) constructs the concrete `modelR`/`modelT` instance and instantiates
  `allowModel`/`allow_spend_model`/`allow_split_model`/`allow_rejoin_model`, `res_ret_model`,
  `P0_model`–`P3_model` (P2 per-`x`), `rowP0_model`–`rowP3_model`, `leaf_keep_R_model`,
  `has_res_model` (H1 model residual closed); `H1Link.antt` (34 at `f529373`, 33 at `76e1a9f`;
  adds `AllowSoundSt_used`, with `AllowSoundSt_of_credit` reverted at 18431.5–18431.9 MB
  allocation failure) adds concrete
  carrier semantics `AllowHolds n g` on `modelR.Carrier`, `AllowPossible`/`allow_possible`,
  carrier moves `AllowHolds_drop`/`AllowHolds_rejoin`/`AllowHolds_split_upd`/
  `AllowHolds_spend_upd`, credit `AllowCredit_calls`/`AllowSound`/`AllowSound_zero`/
  `AllowSoundSt`/`AllowSoundSt_zero`/`AllowSoundSt_calls`/`model_live_sound` and the
  `Saved`/`CtxPossible` split/rejoin invariant (`CtxPossible_nil`/`CtxPossible_call`/
  `CtxPossible_return`/`CtxPossible_allow`/`model_ctx_nil`), proving the possibility-level
  stack-credit link from `Allow modelT n` to `StackThread.used`/`B`; still open: cell-level
  iff/countermodel for the old restore (blocked: `RattleSep.Proofs.Model` exports only
  `build_model`; carrier cells/`holds`/`table_at` private; exact needed trusted lemma in
  `../research/h1-link-2026-12-25.md`), concrete-state `AllowSound` (specific carrier state
  `g`) threading (`StepMatchPossible` and `StepBMatchPossible` are proved in `H1StepMatch.antt`
  9 and model-level `AllowSoundSt` is threaded through both by `H1StepSound.antt` 2; the split
  route is green; `CtxPossible_call`/`CtxPossible_return` are the checked call/return
  semantics; `AllowSound` for a specific carrier state is not threaded through
  `step_match_enter`); universal P2 at 8256 is added
  as `P2_universal_model` (`Toy.P2_universal` is now `pub`); `Term`/`L3Closure`/`H1Link` misc2
  additions at `f529373` (`rootfuel_P2` completing P0–P3 `RootFuel`; `l3cMeetsClaim_gen` +
  projections; `AllowSoundSt_used`); `L3Closure.antt` (52 at `f529373`; 49 at `aaabd75`) refutes
  `HypToyL3R`/`HypL3R` and `L3ModelL3R` at the leaf, inhabits `LeafHypPointed`/`T1CoreR`,
  `SequentialSubset leafProgram` and `MeetsClaim_φ` at the leaf, supplies returned-run-restricted
  witnesses and re-exports `l3cLeafConcl`; `P03Concrete.antt` (83) proves old `codeP0`–`codeP3`
  blocked (P0 by `p0_no_codeP0`/`p0_not_intoy_nil`; P1–P3 blockers documented) and supplies a
  new non-empty-argument `InToyR` inhabitant `puInToy` with `puRequires`/`puResProof`/
  `pu_keep_R` for all `B`/`puHasRes` (P0–P3 threshold realizations unachieved);
  `Vacuity.antt` proves `T1Hyp`/`T1Hyp_toy` empty and
  `Keep_BE` for `leafProgram` empty; M1 is not green.
