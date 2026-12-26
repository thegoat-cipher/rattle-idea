# L2Sim generic all-step bridge and `InToyR` B4 port — 2026-12-26

Note on the combined tree: this report records the isolated `work-l2g` check
(35 modules, 1,813 declarations). Merged with `ResKModel`/`ResKReplay`/`ResKLeaf`
in `D:\rq1-work\work-merge1`, the combined tree checks green at **38 modules,
1,833 declarations, 0 rejected, 0 holes, peak 18431.1 MB** at the 18.0 GB cap;
relative to `rattle-src` the combined tree adds these three `L2Sim*` modules plus
the `ResK*` modules and visibility-only `pub` marks only.

Work tree: `D:\rq1-work\work-l2g`. Only
`powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-l2g`
was used for checking (global mutex, one antt at a time, 18 GiB Job Object cap).
No file under `logic/sep`, `logic/semantics`, `logic/triples`, or
`logic/guarantees` was touched; no `axiom`/`postulate`/`opaque`/`sorry`/`admit`
was added. `D:\rq1-work\rattle-src` and
`C:\Users\Avi\Documents\Default Project` were not modified.

## Verdict

**Green at 1,813 declarations, 35 modules, 0 rejected, 0 holes** (exit code 0).
Baseline is 1,806 declarations in 32 modules (the task baseline: includes
`H1StepSound` and `H1StepMatch.StepBMatchPossible`). Added **7 declarations**
in three new modules:

- `logic/stack/src/L2SimBridge.antt` (5 declarations, 7,235 bytes)
- `logic/stack/src/L2SimValidR.antt` (1 declaration, 2,414 bytes)
- `logic/stack/src/L2SimValidRLeaf.antt` (1 declaration, 2,153 bytes)
- `logic/stack/src/Lib.antt` (700 bytes): added `pub mod L2SimBridge`,
  `pub mod L2SimValidR`, `pub mod L2SimValidRLeaf` only.

Note on the copy timing: the initial `robocopy` snapshot of `rattle-src\rattle`
was taken just before another session's `H1StepSound` / `H1StepMatch`
`StepBMatchPossible` edits landed (the first snapshot checked green at
1,803 declarations / 31 modules). Before final checking those two baseline
files were brought in read-only unchanged from `rattle-src\rattle`, so the
final tree relative to `rattle-src\rattle` differs only in `Lib.antt` and the
three new files (checked by byte comparison). `H1StepMatch.antt` and
`H1StepSound.antt` are byte-identical to `rattle-src\rattle`.

## New declarations

### `logic/stack/src/L2SimBridge.antt` (5)

| # | Declaration | Type / role |
|---:|---|---|
| 1 | `FlatCallBudget` | `(codeL : FunctionId → List Instr) → (table : List FunctionId) → (cert : Cert) → (B : ℕ) → (rT : ToyRun codeL table cert B) → Type 0`, defined as `(t : ℕ) (f : FunctionId) (pc d used : ℕ) (cs : List ToyCaller) (g : FunctionId) → rT.state t ≡ toy_live f pc d used cs → get_elem? (codeL f) pc ≡ some (call_direct g) → used + cert.φ g ≤ B`. Named flat-side call-budget guard. |
| 2 | `FlatCallBudgetIndirect` | Same shape for resolved indirect calls: `… → (site : ℕ) (g : FunctionId) → rT.state t ≡ toy_live f pc d used cs → get_elem? (codeL f) pc ≡ some (call_indirect site) → rT.resolved t ≡ some g → used + cert.φ g ≤ B`. |
| 3 | `brMirCallsStep` | `(p : Program) (world : World) (callee : Callee) (args : List Value) (result : Concrete) (next : Caller) (callers : List Caller) (awake : is_asleep world zero ≡ false) → Step p (running [ at_node (op (inr (call callee args result)) next) callers ] world) (running [ at_node (root (enter p (call callee args result))) (next ∷ callers) ] world)`; canonical scheduled `ThreadStep.calls` move. |
| 4 | `flat_run_call_fits` | `{p} {w} {B} {codeL} {table} {cert} → Valid codeL table cert → PhiAgree w cert → (rT : ToyRun codeL table cert B) → FlatCallBudget codeL table cert B rT → (t : ℕ) (f : FunctionId) (pc d used : ℕ) (cs : List ToyCaller) (g : FunctionId) → rT.state t ≡ toy_live f pc d used cs → get_elem? (codeL f) pc ≡ some (call_direct g) → (st : StackThread) → st.used ≡ used → (callee : Callee) → callee.id ≡ g → (args : List Value) (result : Concrete) → (next : Caller) (callers : List Caller) (world : World) → (awake : is_asleep world zero ≡ false) → CallFitsState w B (live st world) (brMirCallsStep p world callee args result next callers awake) × NotStackExhaustStep (brMirCallsStep p world callee args result next callers awake)`. Proof: guard gives `used + cert.φ g ≤ B`, then `flatCallFitsMir`. |
| 5 | `flat_run_indirect_call_fits` | Same conclusion as #4 with `FlatCallBudgetIndirect`, `get_elem? (codeL f) pc ≡ some (call_indirect site)` and `rT.resolved t ≡ some g` premises; proof: guard, `phiCallBudget`, transport along `st.used ≡ used` and `callee.id ≡ g`, pair `(hw2, tt)`. |

### `logic/stack/src/L2SimValidR.antt` (1)

Inside `mod _ ⦃R : Resources⦄ (T : Table ℕ) where`:

| # | Declaration | Type |
|---:|---|---|
| 6 | `valid_sound_to_no_stack_fault_R` | `(p : Program) (w : FunctionId → ℕ) (code : CodeTable) (codeL : FunctionId → List Instr) (table : List FunctionId) (cert : Cert) (Admitted : List Value → Type 0) (K : Claim {0, 0}) (B : ℕ) → Valid codeL table cert → PhiAgree w cert → InToyR p code Admitted → ResProof T w code K Admitted B → (inv : Invocation) → RequiresToyR Admitted inv → (rB : RunB p w B inv) → (rT : ToyRun codeL table cert B) → Runs_B p w B inv rB → L2Sim p w B inv codeL table cert rB rT → (((t : ℕ) → ToyFaulted (rT.state t) → ⊥) → NoStackFault rB) × (NoStackFault rB × NoStackAbort rB)`. Proof: `l2sim_no_call_fault_to_no_stack_fault` + `PortR.keep_no_faults T hin rp inv hinv rB runs`. |

### `logic/stack/src/L2SimValidRLeaf.antt` (1)

Inside `mod _ ⦃R : Resources⦄ (T : Table ℕ) where`:

| # | Declaration | Type |
|---:|---|---|
| 7 | `leaf_valid_sound_to_no_stack_fault_R` | `(((t : ℕ) → ToyFaulted (callRun.state t) → ⊥) → NoStackFault leafRun) × (NoStackFault leafRun × NoStackAbort leafRun)`. Concrete leaf instance: `valid_sound_to_no_stack_fault_R T leafProgram toy_w leafBodyC callCode [] flatCert NilArgsC K_toy 64 validCall phiAgreeCall leafInToyC (leafResProofNil T) inv0 leafRequiresR leafRun callRun leafRuns l2simHalting`. |

## What was proved

1. **Generic all-step bridge (item 1).** `flat_run_call_fits` /
   `flat_run_indirect_call_fits` lift the step-level `flatCallFitsMir` from
   `L2SimInhabit` to an arbitrary `ToyRun` and arbitrary time `t`: for any flat
   run `rT` with `Valid` + `PhiAgree` and the named flat call-budget guard
   (`FlatCallBudget` / `FlatCallBudgetIndirect`, i.e. the corresponding flat
   `t_call_direct_ok` / `t_call_indirect_ok` budget `used + cert.φ g ≤ B` holds
   at every live call site), every such flat call step at any time `t` is a
   `CallFitsState` for the canonical MIR call step `brMirCallsStep` and is
   `NotStackExhaustStep`. `CallFitsState` is the `w`-budget
   `st.used + w callee.id ≤ B` after `PhiAgree`; `NotStackExhaustStep` is `tt`
   (a scheduled move step). The concrete root-call `valid_phi_leaf_call_fits`
   is unchanged and is the root-state special case.
2. **`InToyR` version of B4 (item 2).** `valid_sound_to_no_stack_fault_R`
   has the exact legacy B4 statement shape with `InToy` replaced by
   `InToyR p code Admitted`, `ResProof` over `Admitted`, `RequiresToy` replaced
   by `RequiresToyR Admitted`, and the tree-level no-fault conjunct supplied by
   `PortR.keep_no_faults`. The second component is the full
   `NoStackFault rB × NoStackAbort rB`; the first is the
   `NoCallFault → NoStackFault` L2 transfer (with the `NoCallFault` shape written
   as `(t) → ToyFaulted (rT.state t) → ⊥`). `leaf_valid_sound_to_no_stack_fault_R`
   discharges it at the concrete leaf (`leafProgram`, `leafBodyC`/`NilArgsC`,
   `leafInToyC`, `leafResProofNil T`, `leafRun`, `leafRuns`, `callRun`,
   `validCall`, `phiAgreeCall`, `l2simHalting`, `inv0`, `leafRequiresR`).
   Legacy `L2Sim.valid_sound_to_no_stack_fault` and `Toy.InToy` remain untouched.

## Failed / reverted routes (exact evidence)

1. **Full budget-extraction module (26 declarations, direct step-case
   analysis).** First route tried to derive the budget guard from a live call
   step by a 14-constructor `ToyStep` elimination (`brStepDirectBudget`,
   `brStepIndirectBudget`, move/run wrappers, `runB_calls_step_fits`). After
   fixing scope errors, all three new modules together were killed by the cap:
   - `memory allocation of 22528 bytes failed`
   - `antt-cap: peak process 18431.5 MB, peak job 18431.5 MB, cap 18.0 GB`
   The same full `L2SimBridge` alone (with `L2SimValidR`/`L2SimValidRLeaf`
   detached from `Lib`) also failed:
   - `memory allocation of 5632 bytes failed`
   - `antt-cap: peak process 18432.0 MB, peak job 18432.0 MB, cap 18.0 GB`
   **Reverted** to the 5-declaration guard-hypothesis module above (`FlatCallBudget`
   as an explicit premise); re-checked green.
2. **`L2SimGuard.antt` (deriving `FlatCallBudget` from `NoCallFault`).**
   A smaller 16-declaration version (`gStepDirectBudget`/`gMoveDirectBudget`/
   `flat_call_budget_of_ncf`) was added on top of the green 1,810-declaration
   tree. It first had two scope/refl errors:
   - `logic\stack\src\L2SimGuard.antt:65:42: ConstructorOfWrongType: in \`gSomeInj\`: bring in the \`refl\` of paths with a \`use\` line, from the module that has \`◌≡◌\`, or write the path from \`a\` to \`a\` as \`λ i. a\``
   - `logic\stack\src\L2SimGuard.antt:76:30: Scope: in \`gInstrAt\`: \`p\` is not in scope: \`gInstrAt\`'s signature binds it, but a signature's names do not reach the clauses; bind it on the left of the clause, \`gInstrAt {p = p} … = …\``
   The same run hit the memory cap in an existing module (only 0.9–1.1 MB
   headroom below the 18 GiB cap; baseline peak is 18,430.8 MB):
   - `logic\stack\src\Term.antt:190:10: ResourceLimit: in \`step_fuel_enter\`: in its elaboration (it was elaborating the text at 199:3–232:83): the process could not allocate more memory (one of the checker's tables had grown to 5 MiB when its growth was refused): the process's address-space or memory limit is reached`
   - `antt-cap: peak process 18431.9 MB, peak job 18431.9 MB, cap 18.0 GB`
   **Reverted**: `L2SimGuard.antt` deleted and its `pub mod` line removed;
   restored the green tree.
3. **In-place corrections from the first check (no green route lost).**
   - `L2SimBridge.antt`: `brInstrAt` needed `{f = f} {p0 = p0}` bound on the
     clause; `brStepDirectBudget`/`brStepIndirectBudget` needed `{cert = cert}`
     `{B = B}` (and `{g = g}`) on clauses; `brMoveIndirectBudget` needed
     `{codeL = codeL} {table = table} {cert = cert} {B = B} {s = s} {s' = s'}`;
     `false` import was missing for `is_asleep ... ≡ false`.
   - `L2SimValidR.antt`: `keep_no_faults` takes explicit `T` with the
     module's implicit `R`; named `{p = p} …` implicits were rejected with
     `TypeMismatch: {p = …}: no implicit argument p is expected here, only ⦃R⦄`;
     removed them and used `keep_no_faults T hin rp inv hinv rB runs`.

## Precise remaining limits

- **The flat call-budget guard is a hypothesis, not a consequence of
  `Valid + PhiAgree`.** `Valid` alone does not give the per-call budget
  (`Check.valid_sound_faulted_run` exhibits a `Valid` certificate with a faulting
  run). The run-based guard derivation (direct and indirect) is not in the
  library: even with a `NoCallFault`/live-successor premise, its step-case
  analysis exceeded the remaining ~1 MB of memory under the 18 GiB cap (routes
  1–2 above). `FlatCallBudget` / `FlatCallBudgetIndirect` are therefore explicit
  premises of the new bridge; no inhabitant of either guard is proved here.
- **Only the canonical MIR call step.** The bridge's conclusion is about
  `brMirCallsStep` built from the flat call's callee/args/result/next/callers
  and a world/awake witness; it is not tied to the actual step of an arbitrary
  `RunB` (the L2Sim relation `R` is arbitrary and does not expose `used` or
  callee-id equalities). The side premises `st.used ≡ used` and
  `callee.id ≡ g` remain explicit. No all-time `CallFitsRun`, no `replay_run`
  discharge, and no structural/compiled flat-to-MIR run correspondence are
  proved.
- **`Valid` is carried but unused in the arithmetic** (same as
  `flatCallFitsMir`); only `PhiAgree` converts `cert.φ g` to `w g`.
- **B4_R still takes `Valid`/`PhiAgree` for statement parity** and the legacy
  `InToy` B4 remains vacuous (`intoy_uninhabited`); only the repaired
  `InToyR` statement and its concrete leaf instance are proved. The flat half
  still loops after its call (no flat halt state), so `l2simHalting` remains
  the non-constant relation over the genuine halting `leafRun` and the looped
  `callRun`.
- **Memory headroom is ~1 MB.** The final peak is 18,431.0 MB against the
  18,432.0 MB cap; adding more than a few small declarations can trigger an
  `allocation failed` abort or the `Term.step_fuel_enter` `ResourceLimit`
  cascade. The three new modules were kept minimal for this reason.
- **Instruction-level compiled flat/tree correspondence (item 3, lower
  priority)** was not attempted as a proof: it would require a relation linking
  the flat toy state's `(fn, pc, depth, used, callers)` with the MIR
  `StackThread`'s thread/frames and a whole-run simulation theorem proving the
  per-step side equalities used here. Only the step-level bridge above is
  delivered; the analysis is recorded in this section.

## Exact final check command and output

Command (exit code 0):

```powershell
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-l2g
```

```text
logic\stack\src\L2Sim.antt: 54 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimInhabit.antt: 47 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimBridge.antt: 5 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimHalting.antt: 17 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimValidR.antt: 1 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimValidRLeaf.antt: 1 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Vacuity.antt: 92 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 35 module(s), 1813 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 4039 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 35 module(s), 1813 declaration(s) admitted, 0 not, in 11.70 s
antt-cap: peak process 18431.0 MB, peak job 18431.0 MB, cap 18.0 GB
```

Per-module new counts: `L2SimBridge` 5, `L2SimValidR` 1, `L2SimValidRLeaf` 1.
Warnings in the new modules are unused-import warnings only.

## Hygiene summary

- `logic/stack/src`: 35 `.antt` files, all LF-only (zero CR, no BOM), zero
  matches for `\b(axiom|postulate|opaque|sorry|admit)\b`.
- Relative to `D:\rq1-work\rattle-src\rattle`: only `Lib.antt` changed (three
  `pub mod` lines added) and the three new files exist; no other file differs.
- No edits to `logic/sep`, `logic/semantics`, `logic/triples`,
  `logic/guarantees`, `D:\rq1-work\rattle-src`, or
  `C:\Users\Avi\Documents\Default Project`.
- Final tree is green at 1,813 declarations / 35 modules / 0 rejected / 0 holes.
