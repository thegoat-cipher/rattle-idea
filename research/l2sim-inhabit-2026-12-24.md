# L2Sim inhabitation, concrete toy program pieces, and the `InToy` obstruction — 2026-12-24

Work tree: `D:\rq1-work\work-l2sim2` (fresh copy of the green
`D:\rq1-work\rattle-src\rattle`, 753 declarations / 15 modules).
Only two new files were added under `logic/stack/src` and `Lib.antt` was edited:

- `logic/stack/src/ToyProgram.antt` (new, 35 declarations, 19,856 bytes)
- `logic/stack/src/L2SimInhabit.antt` (new, 47 declarations, 13,567 bytes)
- `logic/stack/src/Lib.antt` (393 bytes; added `pub mod ToyProgram`, `pub mod L2SimInhabit`)

No trusted `logic/semantics`, `logic/triples`, `logic/guarantees`, or
`logic/sep` file was touched. `D:\rq1-work\rattle-src\rattle`,
`cipher-portfolio/`, and the rest of `C:\Users\Avi\Documents\Default Project`
were not edited; the only file written outside the work tree is this report.
No commit/push. No `axiom`/`postulate`/`opaque`/`sorry`/`admit` added.

Checker: the only command run against the tree was

```powershell
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-l2sim2
```

Final result: **835 declarations admitted, 0 rejected, 0 holes, 17 modules**,
exit code 0 (753 baseline + 35 `ToyProgram` + 47 `L2SimInhabit`).

---

## 1. Task 1 — concrete `Program` pieces and why `InToy` cannot be inhabited

### 1.1 Concrete leaf definitions (`ToyProgram.antt`)

```antt
abbrev pub leafDecls : Declarations          -- x86_64 target, max_type_depth = 0, no types/impls/thread locals
abbrev pub leafFunction : Function           -- no generics/parameters/vars, result u8, body = return (constant u8 0); skip
abbrev pub leafCode : CodeTable              -- λ _ _. frame ret0
abbrev pub leafProgram : Program             -- leafDecls; functions λ g. cond (ltb g 6) (some leafFunction) none;
                                             -- statics []; system_calls none; foreign λ _ _ _. node fault
abbrev pub leafProgram_functions_zero : leafProgram.functions zero ≡ some leafFunction
```

So a full `Program` record and a `CodeTable` are constructible without axioms.
What is **not** constructible is an `InToy p code` inhabitant.

### 1.2 The obstruction, proved

```antt
abbrev pub intoy_uninhabited :
    (p : Program) (code : CodeTable) → InToy p code → ⊥
```

The proof uses `InToy.enter_all` at the same `id = zero`, same `args = []`,
same `result = u8c`, for two callees that differ only in `generic_args`:
`[]` and `[scalar (Ty.int u8)]`. Both `enter p (call callee [] u8c)` values must
equal the same `code zero []` (via `hin.main_fn` to reduce `enter` to
`denotation p.declarations f ...`). The split is on `builds_tables f`:

- `builds_tables f ≡ true`: `prologue` wraps the denotation in
  `reserving true for_frame (reserving true for_tables inner)`.
  With `generic_args = []`, `enter` is definitionally `frame (tablesTree inner)`.
  `ToyCode (frame (tablesTree inner))` is impossible: `toyNoTablesFrame` (and
  `toyNotTablesAt`/`toyNotTablesFrameAt`) discriminate the `Node` root via
  `nodeTag`/`toyRootTag`/`toyIndexTag` and `frameChildTree_frame`/`frame_child_eq`.
- `builds_tables f ≡ false`: `builds_zero_param` gives
  `parameter_count ≡ zero` from `ltb-eq-false_iff`. With
  `generic_args = [scalar (Ty.int u8)]`, `length [c] = 1`, `eqb 1 0` is false, so
  `instantiate`/`context_of` is `none`; `or_fault none` is `node fault`;
  `fault_bind` shows the bad tree absorbs the continuation; `prologue` (with
  `builds_tables f ≡ false`) gives `denotation ... ≡ frame (node fault)`.
  `ToyCode (frame (node fault))` is impossible via `toyNoFaultFrame` /
  `toyNoFaultAt` and `toyNoFault`.

Supporting checked declarations include `nodeTag`, `toyRoot`, `toyKind`,
`toyRootEq`, `toyRootTag`, `toyIndexTag`, `frameChild`, `frameChildTree`,
`frameChildTree_frame`, `frame_child_eq`, `tablesTree`, `toyNotTablesAt`,
`toyNotFaultAt`, `toyNotTablesFrameAt`, `toyNotFaultFrameAt`, `fault_bind`,
`boolCases`, `only_if_false`, `builds_zero_param`, `context_of_none_param0`,
`denotationBody`, `denotation_false_fault`, `denotation_true_tables`.

**Precise blocker statement.** `InToy.enter_all` quantifies over every
`Callee`/`args`/`result`, while `CodeTable` ignores `callee.generic_args`.
Any `Function` either has `parameter_count = 0` (so non-empty `generic_args`
falls into `context_of = none` → `node fault`) or has `parameter_count > 0`
(so `[]` falls into the same `node fault`, and the `for_tables` layer appears
whenever `builds_tables f` is true). `ToyCode` excludes both the `for_tables`
reserve layer and `node fault`; hence `enter_all` and `code_toy` are
contradictory for every `p`, `code`. Consequently `InToy` (and therefore any
theorem whose premises include `InToy p code`, such as `ResProof`/`has_res`/
`valid_sound_to_no_stack_fault`) has no concrete instance. This does **not**
refute the implications themselves; it makes their `InToy` premise vacuous.

---

## 2. Task 2 — `L2Sim` inhabitation

### 2.1 Concrete flat run and MIR run (`L2SimInhabit.antt`)

```antt
abbrev flatCert : Cert
flatCert = record { φ = toy_w; δ = λ _ _. some zero; probes = λ _ _. none; targets = λ _ _. []; }

abbrev callCode : FunctionId → List Instr
callCode zero = [ call_direct (suc zero) ]
callCode _ = [ jmp zero ]

abbrev callToyAt : ℕ → ToyState
callToyAt zero = toy_live zero zero zero zero []
callToyAt (suc _) = toy_live (suc zero) zero zero callUsed1 calls1
-- callUsed1 = zero + toy_w (suc zero), calls1 = [caller of zero at pc 1, depth 0, used 0]

abbrev pub callRun : ToyRun callCode [] flatCert 64
-- state = callToyAt; step 0 = t_call_direct_ok (g = 1, le 0 + 32 ≤ 64),
-- subsequent states loop with t_jmp 0; starts = refl.

abbrev pub validCall : Valid callCode [] flatCert
abbrev pub phiAgreeCall : PhiAgree toy_w flatCert
abbrev pub validNoCallFaultCall : ValidNoCallFault callCode [] flatCert 64 callRun
```

The flat run performs one real call (fn 0 → fn 1, used 0 → 32) and then a
`jmp 0` loop. `validCall` is proved by a local `FlatCheck` helper; the private
`Check` abbreviation bodies `StepOKL`, `FrameOKL`, `ProbeOKL` and the private
`L2Sim` projections `ToyLiveS`, `ToyFaultedS`, `toyDepthS`, `toyFnS`,
`toyUsedS` are restated locally with definitionally equal clauses.

For the MIR side:

```antt
abbrev pub inv0 : Invocation        -- call (callee_of 0) [] u8c
abbrev pub worldEmpty : World       -- memory []; history empty_history; sleepers []; trace []
abbrev pub st0 : StackThread        -- stack_new inv0
abbrev pub stutterRun : RunB leafProgram toy_w 64 inv0
-- state = λ _. live st0 worldEmpty; step = λ _. stutter

abbrev pub callR : (t : ℕ) → StackState → ToyState → Type 0
callR t s st = (s ≡ live st0 worldEmpty) × (st ≡ callToyAt t)
```

### 2.2 All fields proved

```antt
abbrev pub l2simCall :
    L2Sim leafProgram toy_w 64 inv0 callCode [] flatCert stutterRun callRun
```

`l2simCall` is checked with all eight fields:

- `start : R zero (stutterRun.state zero) (callRun.state zero)` — `(refl, refl)`
- `at : (t : ℕ) → R t (stutterRun.state t) (callRun.state t)` — `(refl, refl)`
- `live : R t s st → Live s → ToyLive st` — transports `callLiveOK t` along `sym hr.1`
- `fault : R t s st → s ≡ stack_fault th → ToyFaulted st` — contradicts
  `live st0 worldEmpty ≡ stack_fault th` via `stackTag` (`liveNotFault`)
- `fault_back : R t s st → ToyFaulted st → (th : StackThread) × (s ≡ stack_fault th)`
  — contradicts `ToyFaultedS (callToyAt t)` (`callNotFaulted` after transport)
- `abort : R t (halted (aborted stack_overflow) trace) st → ⊥` — `liveNotHalted`
  (tag 0 vs 1)
- `depth : R t s st → Live s → ToyLive st → toy_depth st ≤ cert.φ (toy_fn st)`
  — transports `callDepthOK t` (0 ≤ 64 / 0 ≤ 32) along `sym hr.1`

The transfer theorem is exercised on this concrete pair:

```antt
abbrev pub l2simCallNoStackFault : NoStackFault stutterRun
-- l2sim_no_call_fault_to_no_stack_fault l2simCall
--   (valid_no_call_fault_elim validNoCallFaultCall)

abbrev pub l2simCallBundle :
    L2Sim leafProgram toy_w 64 inv0 callCode [] flatCert stutterRun callRun
  × Valid callCode [] flatCert
  × PhiAgree toy_w flatCert
  × ValidNoCallFault callCode [] flatCert 64 callRun
```

### 2.3 What this inhabitation does and does not show

- Inhabited: the record is satisfiable, and all eight fields are actually
  proved for a concrete pair (not by a vacuously false `R`; `R` is an equality
  relation, though constant across `t`). `Valid`, `PhiAgree`, `ValidNoCallFault`
  and `NoStackFault stutterRun` are also checked.
- Open: `stutterRun` is only a `RunB` (state + steps). Its steps are all
  `stutter`, and no `Starts_B`/`Runs_B`/`FairB` proof is given for it:
  `Starts_B` needs a `Placement` and a reduction of `start inv0 (initial_memory
  leafProgram placement)` to the concrete world, and fairness fails for a pure
  stutter run (`IsMove` never holds). The flat machine also has no terminal
  halt state and no root return (`t_ret` requires a caller), so a non-degenerate
  halting flat/tree trace simulation is not available in this fragment.
- `L2Sim` as stated is weak: `R` can be any per-time relation, including the
  constant relation above; `depth` alone is already supplied by `Valid`
  (`valid_depth`), and `fault`/`fault_back`/`abort` are vacuously satisfied for
  pairs that never reach stack faults/toy faults/aborts. A "repaired" relation
  forcing pc/fn/used correspondence between flat and MIR states would need a
  compiled-code correspondence that does not exist yet; no such repaired
  relation is claimed here.

---

## 3. Task 3 — `Valid`/`PhiAgree` to `CallFits`/`NotStackExhaustStep`

```antt
abbrev pub phiCallBudget :
    {w : FunctionId → ℕ} {cert : Cert} → PhiAgree w cert
    → (g used B : ℕ) → used + cert.φ g ≤ B → used + w g ≤ B
-- subst (λ k. used + k ≤ B) (agree g) le

abbrev mirCallsStep :
    (p : Program) (world : World) (callee : Callee) (args : List Value)
    (result : Concrete) (next : Caller) (callers : List Caller)
    (awake : is_asleep world zero ≡ false)
    → Step p (running [ at_node (op (inr (call callee args result)) next) callers ] world)
          (running [ at_node (root (enter p (call callee args result))) (next ∷ callers) ] world)

abbrev pub flatCallFitsMir :
    {p : Program} {w : FunctionId → ℕ} {B : ℕ}
    {codeL : FunctionId → List Instr} {table : List FunctionId} {cert : Cert}
    → Valid codeL table cert
    → PhiAgree w cert
    → (f : FunctionId) (pc d used : ℕ) (g : FunctionId)
    → get_elem? (codeL f) pc ≡ some (call_direct g)
    → used + cert.φ g ≤ B
    → (st : StackThread) → st.used ≡ used
    → (callee : Callee) → callee.id ≡ g
    → (args : List Value) (result : Concrete)
    → (next : Caller) (callers : List Caller) (world : World)
    → is_asleep world zero ≡ false
    → CallFitsState w B (live st world) (mirCallsStep p world callee args result next callers awake)
      × NotStackExhaustStep (mirCallsStep p world callee args result next callers awake)
```

`flatCallFitsMir` proves the first component by `phiCallBudget` plus transport
along `hused` (`st.used ≡ used`) and `hg` (`callee.id ≡ g`); the second component
is `tt` because `NotStackExhaustStep` of a scheduled `StepBy.moves` step is
`Unit {0}`. `Valid` is carried as requested but is not consumed by the
arithmetic core; the call budget is the flat `t_call_direct_ok` premise
`used + cert.φ g ≤ B`, and `Valid` itself does not imply call-fits
(`Check.valid_sound_faulted_run`).

Concrete discharge:

```antt
abbrev pub awakeEmpty : is_asleep worldEmpty zero ≡ false
abbrev pub concreteFlatCallFits :
    CallFitsState toy_w 64 (live st0 worldEmpty)
        (mirCallsStep leafProgram worldEmpty (callee_of (suc zero)) [] u8c pure [] awakeEmpty)
      × NotStackExhaustStep
        (mirCallsStep leafProgram worldEmpty (callee_of (suc zero)) [] u8c pure [] awakeEmpty)
```

Open beyond this: the full `replay_run` hypotheses (`Starts_B`, `FairMIR`,
`OldStepBE`/extended steps, `CallFitsRun` across all times) are not discharged
from `Valid`/`PhiAgree`; only the step-level `CallFitsState` /
`NotStackExhaustStep` pair is connected, and the MIR run used for `L2Sim` is a
stuttering `RunB`, not a replay run.

---

## 4. New declarations

### `ToyProgram.antt` (35)

`leafDecls : Declarations`, `leafFunction : Function`, `leafCode : CodeTable`,
`leafProgram : Program`, `leafProgram_functions_zero : leafProgram.functions zero ≡ some leafFunction`,
`builtinTag`, `opTag`, `nodeTag`, `frameChild`, `frameChildTree`,
`frameChildTree_frame`, `frame_child_eq`, `toyRoot`, `toyRootEq`, `toyKind`,
`toyRootTag`, `toyIndexTag`, `tablesTree`, `toyNotTablesAt`, `toyNotFaultAt`,
`toyNotTablesFrameAt`, `toyNotFaultFrameAt`, `toyNoTablesFrame`, `toyNoFaultFrame`,
`toyNoFault`, `toyNoTables`, `fault_bind`, `boolCases`, `only_if_false`,
`builds_zero_param`, `context_of_none_param0`, `denotationBody`,
`denotation_false_fault`, `denotation_true_tables`, `intoy_uninhabited`.

Key types:

```antt
abbrev pub intoy_uninhabited :
    (p : Program) (code : CodeTable) → InToy p code → ⊥

abbrev pub toyNoTablesFrame : (inner : Tree (Op ⊕ Call) Value)
    → ToyCode (frame (tablesTree inner)) → ⊥

abbrev pub toyNoFaultFrame : ToyCode (frame (node fault)) → ⊥

abbrev pub fault_bind :
    {E : Signature} {A B : Type 0} (k : A → Tree E B)
    → ((node fault) >>= k) ≡ node fault
```

### `L2SimInhabit.antt` (47)

`ToyLiveS`, `ToyFaultedS`, `toyDepthS`, `toyFnS`, `toyUsedS`, `StepOKL`,
`FrameOKL`, `ProbeOKL`, `someIs`, `someInj`, `noneIs`, `noNoneSome`, `notInNil`,
`flatCert`, `callCode`, `calls1`, `callUsed1`, `callToyAt`, `callResolved`,
`callStep`, `callRun`, `FlatCheck`, `flatCheckJmp`, `flatCheckCall`, `flatCheck`,
`validCall`, `phiAgreeCall`, `callNotFaulted`, `validNoCallFaultCall`, `inv0`,
`worldEmpty`, `st0`, `stutterRun`, `callR`, `stackTag`, `liveNotFault`,
`liveNotHalted`, `callLiveOK`, `callDepthOK`, `l2simCall`,
`l2simCallNoStackFault`, `phiCallBudget`, `mirCallsStep`, `flatCallFitsMir`,
`awakeEmpty`, `concreteFlatCallFits`, `l2simCallBundle`.

Key types:

```antt
abbrev pub callRun : ToyRun callCode [] flatCert 64
abbrev pub validCall : Valid callCode [] flatCert
abbrev pub phiAgreeCall : PhiAgree toy_w flatCert
abbrev pub validNoCallFaultCall : ValidNoCallFault callCode [] flatCert 64 callRun
abbrev pub stutterRun : RunB leafProgram toy_w 64 inv0
abbrev pub callR : (t : ℕ) → StackState → ToyState → Type 0
abbrev pub l2simCall :
    L2Sim leafProgram toy_w 64 inv0 callCode [] flatCert stutterRun callRun
abbrev pub l2simCallNoStackFault : NoStackFault stutterRun
abbrev pub phiCallBudget :
    {w : FunctionId → ℕ} {cert : Cert} → PhiAgree w cert
    → (g used B : ℕ) → used + cert.φ g ≤ B → used + w g ≤ B
abbrev pub flatCallFitsMir : ... -- exact type in §3
abbrev pub concreteFlatCallFits : ... -- exact type in §3
abbrev pub l2simCallBundle : L2Sim ... × Valid ... × PhiAgree ... × ValidNoCallFault ...
```

No existing declaration in `Check`, `Toy`, `HasRes`, `L2Sim`, `StackMachine`,
`ResJudge`, `Replay`, `Term`, `Theorem1*`, `L3`, `Witness`, `Allow` was changed
(byte-identical to the shared tree); only `Lib.antt` changed.

---

## 5. Exact final check output

Command (exit code 0):

```powershell
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-l2sim2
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
logic\stack\src\HasRes.antt: 89 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2Sim.antt: 54 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Replay.antt:26:88: warning: 17 names that this file's `use` lines bring in are used by nothing in it: `returned`, `Ends`, `FairB` and 14 more: take them off those lines (`antt check logic\stack\src\Replay.antt` says where)
logic\stack\src\Replay.antt: 79 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ToyProgram.antt:7:50: warning: 25 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `◌-◌`, `lt_of_not-le` and 22 more: take them off those lines (`antt check logic\stack\src\ToyProgram.antt` says where)
logic\stack\src\ToyProgram.antt: 35 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimInhabit.antt:8:50: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `Call`, `Op` and 7 more: take them off those lines (`antt check logic\stack\src\L2SimInhabit.antt` says where)
logic\stack\src\L2SimInhabit.antt: 47 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1.antt:24:26: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌≤◌`, `◌+◌` and 7 more: take them off those lines (`antt check logic\stack\src\Theorem1.antt` says where)
logic\stack\src\Theorem1.antt: 16 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L3.antt:12:26: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `suc`, `Assumptions`, `Intrinsic` and 7 more: take them off those lines (`antt check logic\stack\src\L3.antt` says where)
logic\stack\src\L3.antt: 50 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt:10:92: warning: 48 names that this file's `use` lines bring in are used by nothing in it: `for_tables`, `calls_in`, `pos` and 45 more: take them off those lines (`antt check logic\stack\src\Term.antt` says where)
logic\stack\src\Term.antt: 70 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1Closed.antt:9:26: warning: 24 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 21 more: take them off those lines (`antt check logic\stack\src\Theorem1Closed.antt` says where)
logic\stack\src\Theorem1Closed.antt: 14 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1L3.antt:9:26: warning: 27 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌+◌`, `◌<◌` and 24 more: take them off those lines (`antt check logic\stack\src\Theorem1L3.antt` says where)
logic\stack\src\Theorem1L3.antt: 7 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Witness.antt:14:55: warning: 14 names that this file's `use` lines bring in are used by nothing in it: `◌-◌`, `Event`, `Outcome` and 11 more: take them off those lines (`antt check logic\stack\src\Witness.antt` says where)
logic\stack\src\Witness.antt: 57 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 17 module(s), 835 declaration(s) admitted, 0 not, with 180 module(s) of its dependencies (180 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 3115 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 17 module(s), 835 declaration(s) admitted, 0 not, in 8.22 s
antt-cap: peak process 16358.1 MB, peak job 16358.1 MB, cap 16.0 GB
```

Per-module admitted: Allow 6, Check 111, ResJudge 4, StackMachine 72, Toy 124,
HasRes 89, L2Sim 54, Replay 79, **ToyProgram 35**, **L2SimInhabit 47**, Term 70,
Theorem1 16, L3 50, Lib 0, Theorem1Closed 14, Theorem1L3 7, Witness 57 (sum 835).
Warnings are unused-import warnings only.

Hygiene: all 17 `.antt` files in `logic/stack/src` are LF-only with zero CR bytes,
no BOM, and zero matches for `\b(axiom|postulate|opaque|sorry|admit)\b`.

---

## 6. Proved vs open

| Item | Status | Where |
|---|---|---|
| Concrete `Program`/`Function`/`Declarations`/`CodeTable` leaf definitions | **Defined / checked** | `ToyProgram.antt` |
| `leafProgram.functions zero ≡ some leafFunction` | **Proved** | `ToyProgram.antt` |
| `InToy` inhabitant for P0–P3 / leaf | **Impossible — proved** `(p) (code) → InToy p code → ⊥` | `intoy_uninhabited` |
| `enter_all` + `code_toy` contradiction mechanism | **Proved** (both `builds_tables` branches) | `ToyProgram.antt` |
| Concrete flat call run `callRun`, `Valid`, `PhiAgree`, `ValidNoCallFault` | **Proved** | `L2SimInhabit.antt` |
| Concrete `RunB` `stutterRun` (stutter steps) | **Defined / checked** | `L2SimInhabit.antt` |
| Concrete relation `callR` and all eight `L2Sim` fields (`start`, `at`, `live`, `fault`, `fault_back`, `abort`, `depth`) | **Proved** in `l2simCall` | `L2SimInhabit.antt` |
| Transfer `NoCallFault rT → NoStackFault rB` on concrete pair | **Proved** `l2simCallNoStackFault` | `L2SimInhabit.antt` |
| `PhiAgree` budget conversion `used + cert.φ g ≤ B → used + w g ≤ B` | **Proved** `phiCallBudget` | `L2SimInhabit.antt` |
| `Valid`/`PhiAgree` + flat call step → matching MIR `CallFitsState × NotStackExhaustStep` | **Proved** `flatCallFitsMir`; concrete instance `concreteFlatCallFits` | `L2SimInhabit.antt` |
| Non-degenerate trace simulation between flat toy run and MIR run; `Starts_B`/`Runs_B`/`FairB` for a moving concrete pair | **Open** (only stuttering `RunB` + looped flat run; no compiled flat-halting correspondence) | — |
| Replay-level discharge (`replay_run` fair/start/all-time `CallFitsRun`, `OldStepBE` premise) | **Open** (step-level pair only) | — |
| `HasRes`/`Keep_B`/Theorem 1 instantiation with a concrete `InToy` premise | **Vacuous / impossible** because no `InToy` inhabitant exists | `intoy_uninhabited` |
| `Valid + ToyRun → NoCallFault` | Still **false** (`Check.valid_sound_faulted_run`) | Check |

---

## 7. Failed / reverted attempts and corrections

All rejected drafts were fixed in place before the final green check; no failed
declaration remains admitted and no green route was reverted.

`ToyProgram.antt`:

1. Type ascription in an expression `((node fault : Tree E A) >>= k)` was a
   parse error; replaced by `let`-bound typed values (`t`, `nA`, `nG`, `nF`).
2. `builtinTag` failed because `for_scope`/`end_of_scope` patterns were not in
   scope; added those imports.
3. `fault_bind` needed the `unfolding ◌>>=◌ generate` line under its signature.
4. `omega (toyIndexTag tc ∙ h1)` had the wrong composition direction (expected
   `nodeTag … ≡ …`, not the toyKind equality); changed to
   `omega (sym (toyIndexTag tc) ∙ h1)` throughout.
5. `frameChild` applied directly to `frame t0 ≡ frame …` was a Tree/Node type
   mismatch; introduced `frameChildTree`, `frameChildTree_frame`, and
   `frame_child_eq` (both sides are Trees; child extraction goes through `root`).
6. `boolCases` failed with plain `elim b [ … ]` (branch expected `b ≡ b`);
   switched to `elim b as (λ b'. …) [ | true ↦ inl refl | false ↦ inr refl ]`.
   `builds_zero_param` left `{f}` ambiguous in a projection goal; called as
   `builds_zero_param {f = f}`.
7. `intoy_uninhabited` was initially `pub` while `fault_bind` (unfolded in a
   helper body) was private; marked `fault_bind` `pub`.

`L2SimInhabit.antt`:

1. Imported private `Check` names `FrameOK`, `ProbeOK`, `StepOK` and private
   `L2Sim` names `ToyLive`, `ToyFaulted`, `toy_depth`, `toy_fn`, `toy_used`;
   rejected by scope. Removed those imports and restated the local
   definitionally-equal abbreviations (`StepOKL`, `FrameOKL`, `ProbeOKL`,
   `ToyLiveS`, `ToyFaultedS`, `toyDepthS`, `toyFnS`, `toyUsedS`).
2. `callResolved zero = some 1` mismatched `t_call_direct_ok`'s `none` result
   index (only indirect calls resolve a target); changed `callResolved` to
   constant `none`.
3. `l2simCall.live` used bare `tt` for the stuck type `ToyLiveS (callToyAt t)`;
   introduced `callLiveOK : (t) → ToyLiveS (callToyAt t)` by clauses.
4. `flatCallFitsMir` left implicit `p` unresolved for `CallFitsState` /
   `NotStackExhaustStep`; `{p = p}` was rejected ("no implicit argument `p` is
   expected"); added `mirCallsStep` with an explicit `Step p …` result type and
   used that term.
5. `phiCallBudget` left `{cert}` ambiguous in a goal mentioning only `cert.φ`;
   passed explicit `{w = w} {cert = cert}` in `flatCallFitsMir`.
6. `l2simCallNoStackFault` left all implicits of the transfer and
   `valid_no_call_fault_elim` unresolved; supplied all explicit `{p} {w} {B}
   {inv} {codeL} {table} {cert} {rB} {rT}` and `{codeL} {table} {cert} {B} {r}`.
7. `callUsed1` was set to `zero + toy_w (suc zero)` so the `t_call_direct_ok`
   target state and the looping `t_jmp` state match definitionally.

No changes were made to `D:\rq1-work\rattle-src\rattle`,
`C:\Users\Avi\Documents\Default Project` (other than this report), or
`cipher-portfolio/`.
