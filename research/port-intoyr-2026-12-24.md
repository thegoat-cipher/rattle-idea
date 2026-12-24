# Port of the toy theorems from legacy `InToy` to the repaired `InToyR` — 2026-12-24

Work tree: `D:\rq1-work\work-portr` (fresh copy of the green
`D:\rq1-work\rattle-src\rattle`, 989 declarations / 19 modules; baseline verified
before edits). `D:\rq1-work\rattle-src\rattle` was not edited. The only file written
outside the work tree is this report; `cipher-portfolio/` was not touched. No
commit or push. No `antt.exe` was run directly; the only checker command was the
safe wrapper (global mutex, 16 GiB Job Object cap, 180 s):

```powershell
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-portr
```

Final result: **green at 1,162 declarations, 0 rejected, 0 holes, 20 modules**,
exit code 0. Changes in the work tree:

- new `logic/stack/src/PortR.antt` (171 declarations, 111,483 bytes)
- `logic/stack/src/InToyFix.antt` (60 → 62 declarations, 26,584 bytes):
  added `ToyCodeA`/`CodeAdm`, added `InToyR.code_adm`, added `ta_ret` witnesses to
  `leafInToy`/`leafInToyTables`, made `leafProgramT` `pub`
- `logic/stack/src/Lib.antt` (added `pub mod PortR`)

---

## 1. What was ported and proved

### 1.1 `InToyFix` extension: the admitted-call invariant is now part of `InToyR`

The repaired relation previously had `enter_agree` only for admitted arguments and
`ToyCodeW` with unrestricted inner call arguments. Inner calls in the match/HasRes
analysis therefore still needed a side invariant. That invariant is now carried by
the repaired relation itself:

```antt
pub data ToyCodeA (Admitted : List Value → Type 0) : Tree (Op ⊕ Call) Value → Type 0 where
  ta_ret : ToyCodeA Admitted ret0
  ta_frame : {t} → ToyCodeA Admitted t → ToyCodeA Admitted (frame t)
  ta_tables : {t} → ToyCodeA Admitted t → ToyCodeA Admitted (tablesLayer t)
  ta_choose0 : {t} → ToyCodeA Admitted t → ToyCodeA Admitted (node (choose (fin 0) (λ _. t)))
  ta_choose1 : ((c : Choice (fin 1)) → ToyCodeA Admitted (next c))
      → ToyCodeA Admitted (node (choose (fin 1) next))
  ta_call : {g args t} → ToyId g → Admitted args → ToyCodeA Admitted t
      → ToyCodeA Admitted (call_tree g args (λ _. t))

abbrev pub CodeAdm : (Admitted : List Value → Type 0) → (code : CodeTable) → Type 0
CodeAdm Admitted code =
    (g : FunctionId) (args : List Value) → ToyId g → ToyCodeA Admitted (code g args)
```

`InToyR` gains one field:

```antt
pub code_adm :
    (g : FunctionId) (args : List Value) → ToyId g → ToyCodeA Admitted (code g args)
```

Both existing inhabitants extend without new axioms:

- `leafInToy` and `leafInToyTables` set `code_adm = λ g args toyid. ta_ret`
  (their inner code is constantly `ret0`, which has no inner call sites).
- `leafProgramT` was made `pub` so the tables-building leaf can be instantiated by
  name in `PortR`.

All earlier `InToyFix` declarations and legacy modules remain intact; no existing
declaration in `Toy`, `HasRes`, `StackMachine`, etc. was changed.

### 1.2 Wrapper-aware match layer (`PortR.antt`)

New declarations (inside `mod _ ⦃R : Resources⦄ (T : Table ℕ)` unless noted):

```antt
abbrev ToyResR (Admitted) : Res T w code g n t → Type 0
-- d_ret ↦ v ≡ ret0v
-- d_reserve ↦ ((room ≡ for_frame) ⊎ (room ≡ for_tables)) × ToyResR ok
-- d_choose ↦ ((arity ≡ fin 0) ⊎ (arity ≡ fin 1)) × ((c) → ToyResR (branches c))
-- d_call ↦ ToyId callee.id × (callee.generic_args ≡ []) × (result ≡ u8c)
--          × ToyResR callee_ok × ToyResR (then_ok ret0v) × Admitted args

pub data ResMatchR (w) (code) (Admitted) : {g n t} → (node) → Res T w code g n t → Type
-- rmr_ret, rmr_reserve (carries child ToyCodeA license),
-- rmr_choose (carries branch licenses), rmr_call (carries toyid/hid/hgen/hadm/hres
-- and a dependent continuation license next_lic : (v) → v ≡ ret0v → ToyCodeA (next v))

pub data ResCtxR (w) (code) (Admitted) : (n) → (callers) → (frames) → Type
-- rcr_nil, rcr_cons with then_ok, ToyResR (then_ok ret0v), hn, next_lic, rest

pub data LiveMatchR (w) (code) (Admitted) (B) : (thread) → (frames) → (used) → Type
-- lmr : (r) (rm : ResMatchR) (ctx : ResCtxR) (credit : used + n ≡ B) (tr : ToyResR r)

pub abbrev ToyCtxR = ResCtxR
pub abbrev MatchStateR (w) (code) (Admitted) (B) : StackState → Type
-- live ↦ LiveMatchR; halted ↦ Unit; stack_fault ↦ Lift ⊥
```

Analysis lemmas:

```antt
abbrev wrap_res_toyres : (b : Bool) (r : Res ...) → ToyResR Admitted r
  → ToyResR Admitted (wrap_res T t b r)
abbrev resmatchR_of_res_codeA : ToyCodeA Admitted t → Res T w code g n t
  → ResMatchR w code Admitted (root t) r
abbrev toy_res_of_codeA : CodeAdm Admitted code → ToyCodeA Admitted t
  → (r : Res T w code g n t) → ToyResR Admitted r
```

`resmatchR_of_res_codeA` builds match derivations from licensed roots;
`toy_res_of_codeA` recurses on `Res`, deriving `ToyResR` including the admitted
argument at every inner call via `InToyR.code_adm` + the licensed call root.

Step/match transition:

- `step_match_R_enter`: all seven `StackStep` constructors:
  - `chooses`: consumes stored branch licenses;
  - `reserves`: handles both wrapper reserves, using the child license stored by
    `rmr_reserve`;
  - `calls`: from an `rmr_call` with `toyid/hid/hgen/hadm/hres`, uses
    `InToyR.functions` + `builds_tables`, `wrap_res T (code callee.id args) b
    callee_ok`, `enter_agreement` transported to the actual callee record, and
    transports the `ResMatchR` node index to `root (enter p ...)`;
  - `calls_fault`: excluded by `credit` and `le` as before;
  - `returns`: consumes the context continuation license and `ToyResR`'s
    `value ≡ ret0v`;
  - `halts`, `table_exhausts`: `Unit`.
- `root_lm_R`: builds the root `LiveMatchR` from `InToyR` + `CodeAdm` +
  `ResProof` + `RequiresToyR Admitted it` (`callee.id ≡ 0`, empty generic args,
  admitted arguments, result `u8c`) + `st.thread ≡ new_thread it`, empty frames,
  zero used.
- `init_match_R`, `starts_match_R`, `stepB_match_R_enter`, `run_match_R_enter`
  port the start/run propagation.
- Fault/abort layer: `halts_ne_stackR`, `stepB_abort_impR`,
  `no_stack_abort_R_enter`, `no_calls_fault_R_enter`, `no_stack_fault_R_enter`,
  `step_match_R`, `stepB_match_R`, `run_match_R`, `no_calls_fault_R`,
  `no_stack_fault_R`, `no_stack_abort_R`, `keep_no_faults_R`,
  `HasResNoFaultsR`, `has_res_no_faults_R`.

### 1.3 HasRes layer, fuel/termination, ending classification

- `ToyResR` is wrapper-aware (both `for_frame` and `for_tables` reserves allowed);
  `toy_res_of_codeA` proves every licensed `Res` derivation is `ToyResR`, including
  the admitted-argument invariant at calls.
- `LiveToyR` / `ToyStateR` are the same state invariant as `LiveMatchR` /
  `MatchStateR` (aliases), carrying `ToyResR` along the run.
- `theightR` modifies the old height by giving `d_call` a three-unit credit:
  `theightR (d_call ...) = suc (suc (suc (theightR callee_ok + theightR (then_ok ret0v))))`.
  This is needed because entering a tables-building callee adds two wrapper reserve
  layers; with the credit, the `calls` move strictly decreases height too.
  `theight_wrap_le` proves `theightR (wrap_res T t b r) ≤ suc (suc (theightR r))`.
- `ctx_fuelR`, `toy_fuelR`, `step_toy_R_enter`, `stepB_toy_R`,
  `toy_step_leR`, `run_toy_R`, `run_toy_R_from`, `step_move_toy_R`,
  `terminates_from_toy_R`, `run_terminates_toy_state_R` port strict decrease and
  termination; no `RootFuel` hypothesis is added.
- `root_lt_R`, `starts_toy_R`, `run_terminates_toy2_R`, `ends_exists_toy2_R`.
- `ending_step_R`, `ending_stepB_R`, `ending_toy_at_R`, `ending_toy_R` port the
  ending classification: every ending is not `aborted stack_overflow` and satisfies
  `∥ MayEndAs K_toy o tr ∥₁`; `table_exhausts` is classified as
  `aborted table_overflow` via `ending_clause_tableR`.
- `has_res_toy_R`, `has_res_R`, `HasResR` (no extra `CodeAdm` premise; `InToyR`
  supplies it), `has_res_HasRes_R`, `leaf_keep_R`, `leaf_keep_tables_R`.

Main closed theorem types (no side license; `hin.code_adm` supplies it):

```antt
step_match : InToyR p code Admitted → StackStep p w B s s'
  → MatchStateR w code Admitted B s → MatchStateR w code Admitted B s'
stepB_match : InToyR p code Admitted → StepB p w B s s'
  → MatchStateR w code Admitted B s → MatchStateR w code Admitted B s'
root_lm : InToyR p code Admitted → ResProof T w code K Admitted B
  → RequiresToyR Admitted it → ... → LiveMatchR w code Admitted B ...
init_match / starts_match : ... → MatchStateR w code Admitted B ...
run_match : InToyR p code Admitted → ResProof T w code K Admitted B
  → RequiresToyR Admitted inv → RunB p w B inv → Starts_B p inv (r.state zero)
  → (t : ℕ) → MatchStateR w code Admitted B (r.state t)
no_calls_fault / no_stack_fault / no_stack_abort / keep_no_faults /
has_res_no_faults : same premises → NoStackFault / NoStackAbort clauses

step_toy_enter : InToyR p code Admitted → StackStep ... → ToyStateR ...
  → (ts' : ToyStateR ...) × (Live s' → toy_fuelR s' ts' < toy_fuelR s ts)
run_terminates_toy2 : InToyR p code Admitted → ResProof T w code K_toy Admitted B
  → RequiresToyR Admitted inv → RunB p w B inv → Runs_B p w B inv r
  → (t : ℕ) × ¬ Live (r.state t)
ending_toy : same premises → Ends r o tr
  → ¬ (o ≡ aborted stack_overflow) × ∥ MayEndAs K_toy o tr ∥₁
has_res : InToyR p code Admitted → ResProof T w code K_toy Admitted B
  → Keep_BR Admitted p w K_toy B
has_res_HasRes : HasResR Admitted p w code K_toy B
```

### 1.4 Concrete non-vacuous leaf instantiation

Root predicate and guarantee are parameterised by `Admitted`, with
`RequiresToyR Admitted` using the same `InToyR` argument family and `Keep_BR`
mirroring `Keep_B`. Concrete witnesses:

```antt
abbrev pub leafInvR : Invocation
leafInvR = call (callee_of zero) [] u8c

abbrev pub leafRequiresR : RequiresToyR PortNilArgs leafInvR
leafRequiresR = (refl, refl, refl, refl)

abbrev pub leaf_keep_R :
    (B : ℕ) → Keep_BR PortNilArgs leafProgram port_zero_w K_toy B

abbrev pub leaf_keep_tables_R :
    (B : ℕ) → Keep_BR PortNilArgs leafProgramT port_zero_w K_toy B
```

- `leaf_keep_R B` instantiates `has_res` at `leafInToy`, `leafCodeAdmR`,
  `leafResProof T B` (builds_tables = false).
- `leaf_keep_tables_R B` instantiates it at `leafInToyTables` and the same inner
  `leafResProof T B` (builds_tables = true; both wrapper reserves are handled).
- `leafRequiresR` shows the repaired root predicate is actually inhabited.
- The leaf `ResProof`, `leafInToy`, `leafInToyTables`, `leafProgram`, and
  `leafProgramT` are all constructed without axioms; the previous vacuity through
  `ToyProgram.intoy_uninhabited` no longer applies to these `_R` results.

---

## 2. New declarations

All 171 declarations in `PortR.antt` are new; summary by group:

- Wrapper/grammar helpers (top level): `tablesLayerR`, `wrapR`, `PortNilArgs`,
  `port_zero_w`, `port_leafBody`, `wrap_codeA`, `leafCodeAdmR`, `leafInvR`,
  `leafRequiresR`.
- Root predicate/guarantee: `RequiresToyR`, `invocation_argumentsR`, `Keep_BR`.
- Root projections: `pnode_tag`, `toyA_root`, `toyA_root_eq`, `node_ret_arg`,
  `node_op`, `retN`, `opN`, `chooseN`, `node_reserve_next`, `node_call_next`,
  `node_choose_arity`, `node_choose_next_at`, `sum_builtin`, `sum_invocation`,
  `sum_tag`, `builtin_reserve_room`, `call_callee`, `call_args`, `call_result`,
  `choose_eq_R`, `toyA_root_ret`, `toyA_root_reserve`, `toyA_root_choose`,
  `toyA_root_call`.
- Match/toy analysis: `ToyResR`, `wrap_res_toyres`, `ResMatchR` (`rmr_ret`,
  `rmr_reserve`, `rmr_choose`, `rmr_call`), `ResCtxR` (`rcr_nil`, `rcr_cons`),
  `ToyCtxR`, `LiveMatchR` (`lmr`), `MatchStateR`, `resmatchR_of_res_codeA`,
  `toy_res_of_codeA`.
- Match layer: `step_match_R_enter`, `root_lm_R`, `init_match_R`,
  `starts_match_R`, `stepB_match_R_enter`, `run_match_R_enter`, `outcome_tagR`,
  `some_isR`, `some_injR`, `ending_ret_casesR`, `ending_reserve_noneR`,
  `ending_choose_noneR`, `ending_call_noneR`, `halts_ne_stackR`, `state_tag2R`,
  `halt_outcomeR`, `abort_of_outcomeR`, `abort_tagR`, `stepB_abort_impR`,
  `no_stack_abort_R_enter`, `no_calls_fault_R_enter`, `no_stack_fault_R_enter`,
  `step_match_R`, `stepB_match_R`, `run_match_R`, `no_calls_fault_R`,
  `no_stack_fault_R`, `no_stack_abort_R`, `keep_no_faults_R`,
  `HasResNoFaultsR`, `has_res_no_faults_R`.
- Fuel/HasRes: `LiveToyR`, `ToyStateR`, `fin_val_path`, `fin_embed`, `fin_last`,
  `max_fin`, `bound_ge_fin`, `bound`, `bound_ge`, `theightR`, `theight_wrap_le`,
  `ctx_fuelR`, `toy_fuelR`, `step_toy_R_enter`, `stepB_toy_R`, `toy_step_leR`,
  `run_toy_R`, `IsStutterR`, `move_not_stutterR`, `nadd`, `nadd_suc_left`,
  `nadd_ge`, `nadd_plus`, `nadd_zero`, `stepB_splitR`, `scan_offset`,
  `stepB_stutter_eqR`, `stutter_prefix_eqR`, `scan_firstR`,
  `first_move_to_deadR`, `live_or_notR`, `theight_posR`, `live_toy_posR`,
  `run_toy_R_from`, `step_move_toy_R`, `terminates_from_toy_R`,
  `run_terminates_toy_state_R`, `root_lt_R`, `starts_toy_R`,
  `run_terminates_toy2_R`, `stackstate_haltsR`, `ends_exists_toy2_R`,
  `outcome_abort_tagR`, `ne_table_stackR`, `may_end_as_ret0R`,
  `may_end_as_tableR`, `ending_clause_ret0R`, `ending_clause_tableR`,
  `ending_ret_toyR`, `halts_toyR`, `stack_tagR`, `halted_outcomeR`,
  `halted_traceR`, `ending_step_R`, `ending_stepB_R`, `ending_toy_at_R`,
  `ending_toy_R`, `has_res_toy_R`, `has_res_R`, `HasResR`,
  `has_res_HasRes_R`, `leaf_keep_R`, `leaf_keep_tables_R`.
- Closed legacy-named wrappers: `step_match_enter`, `step_match`,
  `stepB_match_enter`, `stepB_match`, `root_lm`, `init_match`, `starts_match`,
  `run_match_enter`, `run_match`, `no_stack_abort_enter`, `no_calls_fault_enter`,
  `no_stack_fault_enter`, `no_calls_fault`, `no_stack_fault`, `no_stack_abort`,
  `keep_no_faults`, `has_res_no_faults`, `step_toy_enter`, `stepB_toy`, `run_toy`,
  `run_toy_from`, `step_move_toy`, `terminates_from_toy`,
  `run_terminates_toy_state`, `root_lt`, `starts_toy`, `run_terminates_toy2`,
  `ends_exists_toy2`, `ending_toy`, `has_res_toy`, `has_res`, `has_res_HasRes`.

`InToyFix.antt` additions: `ToyCodeA` with constructors `ta_ret`, `ta_frame`,
`ta_tables`, `ta_choose0`, `ta_choose1`, `ta_call`; `CodeAdm`; `InToyR.code_adm`;
`leafInToy.code_adm`, `leafInToyTables.code_adm`; `leafProgramT` made `pub`.
Declaration count rises 60 → 62 (the additional record field is not counted as a
separate top-level declaration by the checker).

---

## 3. Final check output (exact)

Command (exit code 0):

```powershell
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-portr
```

```text
True
logic\stack\src\Allow.antt: 6 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Check.antt: 111 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt:10:26: warning: 13 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 10 more: take them off those lines (`antt check logic\stack\src\ResJudge.antt` says where)
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\StackMachine.antt:8:29: warning: 15 names that this file's `use` lines bring in are used by nothing in it: `String`, `for_frame`, `for_scope` and 12 more: take them off those lines (`antt check logic\stack\src\StackMachine.antt` says where)
logic\stack\src\StackMachine.antt: 72 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt:23:55: warning: 4 names that this file's `use` lines bring in are used by nothing in it: `is_asleep`, `Live`, `Bool` and 1 more: take them off those lines (`antt check logic\stack\src\Toy.antt` says where)
logic\stack\src\Toy.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\HasRes.antt:13:52: warning: 56 names that this file's `use` lines bring in are used by nothing in it: `upd`, `◌∗◌`, `◌⊢◌` and 53 more: take them off those lines (`antt check logic\stack\src\HasRes.antt` says where)
logic\stack\src\HasRes.antt: 90 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ToyProgram.antt:7:50: warning: 25 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `◌-◌`, `lt_of_not-le` and 22 more: take them off those lines (`antt check logic\stack\src\ToyProgram.antt` says where)
logic\stack\src\ToyProgram.antt: 35 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\InToyFix.antt:19:52: warning: 17 names that this file's `use` lines bring in are used by nothing in it: `upd`, `◌∗◌`, `◌⊢◌` and 14 more: take them off those lines (`antt check logic\stack\src\InToyFix.antt` says where)
logic\stack\src\InToyFix.antt: 62 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Replay.antt:26:88: warning: 17 names that this file's `use` lines bring in are used by nothing in it: `returned`, `Ends`, `FairB` and 14 more: take them off those lines (`antt check logic\stack\src\Replay.antt` says where)
logic\stack\src\Replay.antt: 85 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1.antt:24:26: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌≤◌`, `◌+◌` and 7 more: take them off those lines (`antt check logic\stack\src\Theorem1.antt` says where)
logic\stack\src\Theorem1.antt: 16 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1Closed.antt:9:26: warning: 26 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 23 more: take them off those lines (`antt check logic\stack\src\Theorem1Closed.antt` says where)
logic\stack\src\Theorem1Closed.antt: 12 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\KeepBE.antt:10:50: warning: 91 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `◌-◌`, `await_reply` and 88 more: take them off those lines (`antt check logic\stack\src\KeepBE.antt` says where)
logic\stack\src\KeepBE.antt: 89 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2Sim.antt: 54 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimInhabit.antt:8:50: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `Call`, `Op` and 7 more: take them off those lines (`antt check logic\stack\src\L2SimInhabit.antt` says where)
logic\stack\src\L2SimInhabit.antt: 47 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L3.antt:12:26: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `suc`, `Assumptions`, `Intrinsic` and 7 more: take them off those lines (`antt check logic\stack\src\L3.antt` says where)
logic\stack\src\L3.antt: 50 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\PortR.antt:24:67: warning: 32 names that this file's `use` lines bring in are used by nothing in it: `usual_assumptions`, `pos`, `Ty` and 29 more: take them off those lines (`antt check logic\stack\src\PortR.antt` says where)
logic\stack\src\PortR.antt: 171 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt:10:92: warning: 48 names that this file's `use` lines bring in are used by nothing in it: `for_tables`, `calls_in`, `pos` and 45 more: take them off those lines (`antt check logic\stack\src\Term.antt` says where)
logic\stack\src\Term.antt: 70 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1L3.antt:9:26: warning: 27 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌+◌`, `◌<◌` and 24 more: take them off those lines (`antt check logic\stack\src\Theorem1L3.antt` says where)
logic\stack\src\Theorem1L3.antt: 7 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Witness.antt:14:55: warning: 14 names that this file's `use` lines bring in are used by nothing in it: `◌-◌`, `Event`, `Outcome` and 11 more: take them off those lines (`antt check logic\stack\src\Witness.antt` says where)
logic\stack\src\Witness.antt: 57 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 20 module(s), 1162 declaration(s) admitted, 0 not, with 180 module(s) of its dependencies (180 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 3427 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 20 module(s), 1162 declaration(s) admitted, 0 not, in 8.81 s
antt-cap: peak process 16367.2 MB, peak job 16367.2 MB, cap 16.0 GB
```

Per-module admitted: Allow 6, Check 111, ResJudge 4, StackMachine 72, Toy 124,
HasRes 90, ToyProgram 35, **InToyFix 62**, Replay 85, Theorem1 16,
Theorem1Closed 12, KeepBE 89, L2Sim 54, L2SimInhabit 47, L3 50, Lib 0,
**PortR 171**, Term 70, Theorem1L3 7, Witness 57 (sum 1162). Warnings are
unused-import warnings only.

Hygiene: all 20 `.antt` files in `logic/stack/src` are LF-only with zero CR bytes,
no BOM, and zero matches for `\b(axiom|postulate|opaque|sorry|admit)\b`.
Only `InToyFix.antt`, `Lib.antt`, and the new `PortR.antt` were edited in
`work-portr`; no trusted `logic/semantics`, `logic/triples`, `logic/guarantees`,
or `logic/sep` file was edited.

---

## 4. Proved vs open

### Proved (checked)

| Item | Status | Where |
|---|---|---|
| `ToyCodeA` + `CodeAdm`; `InToyR.code_adm` field; leaf witnesses `ta_ret` | **Proved / checked** | `InToyFix.antt` |
| Wrapper-aware `ToyResR`, `ResMatchR`, `ResCtxR`, `LiveMatchR`, `MatchStateR` | **Defined / checked** | `PortR.antt` |
| `wrap_res_toyres`, `resmatchR_of_res_codeA`, `toy_res_of_codeA` | **Proved** | `PortR.antt` |
| `step_match` / `stepB_match` / `run_match` for `InToyR` (wrapper reserves, admitted calls, `wrap_res`) | **Proved** | `PortR.antt` |
| `root_lm`, `init_match`, `starts_match` from `InToyR` + `ResProof` + `RequiresToyR` | **Proved** | `PortR.antt` |
| `no_calls_fault`, `no_stack_fault`, `no_stack_abort`, `keep_no_faults`, `has_res_no_faults` | **Proved** | `PortR.antt` |
| `theightR`, `step_toy_enter`, `stepB_toy`, `run_toy`, strict decrease, `terminates_from_toy`, `run_terminates_toy2`, `ends_exists_toy2` | **Proved** (no `RootFuel`) | `PortR.antt` |
| `ending_toy` classification for `K_toy` over `InToyR` | **Proved** | `PortR.antt` |
| `has_res`, `has_res_toy`, `has_res_HasRes` for `K_toy` over `InToyR` | **Proved** | `PortR.antt` |
| Concrete non-vacuous `Keep_BR PortNilArgs` for `leafProgram` (builds_tables=false) | **Proved** `leaf_keep_R` | `PortR.antt` |
| Concrete non-vacuous `Keep_BR PortNilArgs` for `leafProgramT` (builds_tables=true) | **Proved** `leaf_keep_tables_R` | `PortR.antt` |
| Concrete root invocation `leafInvR` satisfying `RequiresToyR PortNilArgs` | **Proved** `leafRequiresR` | `PortR.antt` |

### Open / remaining gaps

- **Legacy `Toy.InToy` and legacy theorems are untouched and remain vacuous.**
  `ToyProgram.intoy_uninhabited`, old `Toy.HasRes`, `HasRes.has_res`, etc. keep
  their old types. `Replay.antt`, `KeepBE.antt`, `Theorem1*` still take legacy
  `InToy p code` and were not ported.
- **Root/guarantee shapes are the `_R` shapes.** `RequiresToyR Admitted` and
  `Keep_BR Admitted` replace legacy `RequiresToy`/`ToyArgs`/`Keep_B`. For the leaf,
  `PortNilArgs` admits only `[]`; the legacy `ToyArgs` also admits singleton
  `[int u8 x]`, and the leaf `Function.parameters = []` does not accept singleton
  arguments. No `Keep_B` over `RequiresToy` for the leaf is claimed.
- **Only leaf programs are concretely inhabited under `InToyR`.** `codeP0..P3`
  still have no concrete `InToyR` inhabitants (same function-parameter shape
  obstruction as before); the generic `has_res` theorem applies to any inhabited
  `InToyR` + `ResProof`, but no such inhabitant is constructed for P0–P3.
- **No concrete `Runs_B` / fair run / `Starts_B` inhabitant for the leaf is
  constructed.** `leaf_keep_R` is a function over any `RunB`/`Runs_B`; the root
  predicate and leaf `ResProof` are concretely inhabited, but the full execution
  side (`Starts_B`, `FairB`, `Runs_B`) remains open as in previous rounds.
- **`HasRes` for arbitrary `Claim K` remains open** (only `K_toy`, as before);
  `Theorem1` arbitrary-`K` premises were not reproved.
- **`InToyR` changed record shape** by adding `code_adm`; no other module in the
  library referenced `InToyR`, so all existing modules remain green. External
  consumers would need the extra field.

---

## 5. Failed / reverted attempts and corrections

1. **PowerShell `Add-Content` on `PortR.antt` produced invalid UTF-8** (after the
   first chunk). Reverted by rewriting the entire file with the write tool; all
   subsequent edits used read/edit/write only. File is now LF/no BOM.
2. **Abbrev signatures with juxtaposed named binders** (`abbrev CodeAdm (Admitted)
   (code) : ...`) rejected by parser (`expected × after Σ binder`). Changed to
   arrow binders `(Admitted : ...) → (code : ...) → Type 0`; same for `RequiresToyR`
   and `Keep_BR`.
3. **Implicit `Admitted` not in clause scope** in `toyA_root_reserve/choose/call`.
   Added `{Admitted = Admitted}` on the affected clause left-hand sides.
4. **`wrap_res` named implicit `{w = w}` rejected** when called outside its module
   (`no implicit argument w is expected, only ⦃R⦄`). Replaced with
   `wrap_res T t b r`; also renamed a pattern variable hiding `tr`.
5. **`resmatchR_of_res_codeA` `w` not in clause scope** in the `d_ret` clause; added
   explicit `{w = w} {code = code}` binders to the clauses.
6. **`next_lic` type mismatch** (`ToyCodeA (next ret0v)` vs `ToyCodeA (next v)`).
   Fixed by first transporting the tail license to `next ret0v`, then transporting
   along `ap (λ x. next x) hv` for arbitrary `v ≡ ret0v`.
7. **`hcall_c` orientation under `subst`** rejected (`one has callee_of g0`). Replaced
   the `subst` chains by direct `ap (λ c. call c arguments result) hcal` and
   `ap (λ r. call (callee_of g0) arguments r) hres`.
8. **Imported `std.Option.some_inj` mismatch** in `ending_ret_casesR`. Replaced by
   local `some_isR` / `some_injR` (same construction as HasRes).
9. **Pattern variable `rm_ret` hid constructor `rmr_ret`** (warning and type failure).
   Renamed pattern to `rmr_ret`.
10. **`halts_ne_stackR` `callers` out of scope** because the `lmr` pattern did not
    bind it. Added `{callers = callers}` on all four clauses.
11. **`B` not in scope** in `step_toy_R_enter` choose/reserve clause type
    annotations. Added `{B = B}` to their left-hand sides.
12. **`leafProgram` not imported**; added `from RattleStack.ToyProgram use
    leafProgram`; later `leafProgramT` import moved to `InToyFix` after making it
    `pub`.
13. **`has_res` forward reference** from `leaf_keep_tables_R` (declared later in
    file) rejected by scope. Used `has_res_R` instead.
14. **`run_toy_from` wrapper implicits undetermined** (`w`, `B`, `inv`, `r`).
    Added explicit `{p = p} {w = w} {B = B} {inv = inv} {code = code}
    {Admitted = Admitted} {r = r}` on the clause and explicit arguments to
    `run_toy_R_from`.
15. **Design correction for wrapper fuel.** The old `theight` would strictly
    decrease on `calls` only when no wrapper was added; with `for_tables` the
    entered tree has two extra `d_reserve` layers. Introduced `theightR` with a
    three-unit credit on `d_call` and `theight_wrap_le`; this makes `calls` plus the
    wrapper reserves all strictly decrease height.
16. No rejected declaration remains in the tree; the final check is green at 1,162
    declarations with 0 rejected and 0 holes.
