# TableWitness report — 2026-12-26

Copy: `D:\rq1-work\work-tabw` (from `D:\rq1-work\rattle-src\rattle`).
New module: `logic/stack/src/TableWitness.antt` (18 declarations, added to `Lib.antt`).
No trusted files modified. No new axiom/postulate/opaque/sorry/admit.

## Definitions found

### `RattleMachine.Machine.runs_out` (`logic/semantics/machine/src/Machine.antt:58-64`)

```antt
abbrev pub runs_out : Thread → Option AbortKind
runs_out (at_node (op (inl (reserve for_frame)) _) _) = some stack_overflow
runs_out (at_node (op (inl (reserve (for_scope _))) _) _) = some stack_overflow
runs_out (at_node (op (inl (reserve for_tables)) _) _) = some table_overflow
runs_out (at_node (op (inl (on_world (plain (allocate_stack _ _)))) _) _) = some stack_overflow
runs_out (at_node (op (inl (on_world (find_thread_local _ _ _))) _) _) = some stack_overflow
runs_out _ = none
```

So `runs_out th ≡ some table_overflow` holds definitionally for any thread whose node is
`op (inl (reserve for_tables)) next` with any callers. The concrete witness therefore only
needs a `StackThread` whose current node is a `for_tables` reserve.

### `RattleStack.StackMachine.table_exhausts` (`StackMachine.antt:127-131`)

```antt
table_exhausts :
    {st : StackThread} {world : World}
    (h : runs_out st.thread ≡ some table_overflow)
    (awake : is_asleep world zero ≡ false)
    → StackStep p w B (live st world) (halted (aborted table_overflow) world.trace)
```

### Concrete node source

`RattleStack.InToyFix` (`InToyFix.antt:55-56`, private `tablesLayer`; public copy in
`PortR.tablesLayerR` at `PortR.antt:64-65`):

```antt
abbrev tablesLayerR : Tree (Op ⊕ Call) Value → Tree (Op ⊕ Call) Value
tablesLayerR t = node (op (inl (reserve for_tables)) (λ _. t))
```

`InToyFix.leafProgramT` has `builds_tables leafFunctionT ≡ true` (`leaf_builds_true`),
and `leaf_enter_tables` (`InToyFix.antt:477-485`) gives

```antt
enter leafProgramT (call (callee_of g) [] u8c) ≡ frame (tablesLayer ret0)
```

for any `ToyId g`. Thus entering `leafProgramT` at `inv0 = call (callee_of zero) [] u8c`
reaches `frame (tablesLayer ret0)`: a `for_frame` reserve whose continuation is the
`for_tables` reserve node.

`L2SimInhabit` supplies:

```antt
inv0 = call (callee_of zero) [] u8c
worldEmpty = record { memory = []; history = empty_history; sleepers = []; trace = [] }
awakeEmpty : is_asleep worldEmpty zero ≡ false   -- refl
st0 = stack_new inv0
```

`PortR.port_zero_w _ = zero`; `StackMachine.stack_new inv = record { thread = new_thread inv; frames = []; used = zero }`.
`StackMachine.Starts_B` requires a `Placement`, empty frames, zero used, and
`start inv (initial_memory p placement) ≡ some (running [ st.thread ] world)`.

## Constructed witness

State sequence of `twRun : RunB leafProgramT port_zero_w 64 inv0`:

| time | state | step into it |
|---|---|---|
| 0 | `live st0 worldEmpty` | `Starts_B` root |
| 1 | `live twCall worldEmpty` | `twStep0 = calls ...` (root call) |
| 2 | `live twTablesSt worldEmpty` | `twStep1 = reserves for_frame ...` |
| 3 | `halted (aborted table_overflow) []` | `twStep2 = table_exhausts {st = twTablesSt} {world = worldEmpty} refl awakeEmpty` |
| >=4 | same halted state | `stutter` |

`twTablesSt.thread = at_node (op (inl (reserve for_tables)) (λ _. ret0)) (pure ∷ [])`.
`runs_out twTablesSt.thread` reduces to `some table_overflow` by `refl`. The third step
(time 2) is an actual `table_exhausts` step; `twRunStep (suc (suc zero)) = actual twStep2`.

`twStarts` is proved with a local `twPlacement : Placement x86_64` and `refl` for the start
equation; `twFair` is the standard single-thread fairness proof (live at times 0,1,2,
halted afterwards); `twEnds = (suc (suc (suc zero)), refl)`.

Ending clause: because `Guarantee.MayEndAs _ (aborted _) _ = Unit`, `twEndClause` proves for
every `K : Claim {0,0}` and every trace

```antt
¬ (aborted table_overflow ≡ aborted stack_overflow)
  × ∥ MayEndAs K (aborted table_overflow) trace ∥₁
```

using a local abort tag (`twAbortTag`, `twOutcomeAbortTag`) and `∣ tt ∣₁`. This is the same
content as the private `ResK.ending_clause_tableK` / `ResK.may_end_as_tableK`; those exact
names are private in `ResK` and cannot be imported (see failed route 1).

## Declarations in `logic/stack/src/TableWitness.antt`

| # | name | type |
|---|---|---|
| 1 | `twPlacement` | `Placement x86_64` |
| 2 | `twStarts` | `Starts_B leafProgramT inv0 (live st0 worldEmpty)` |
| 3 | `twRootEnter` | `root (enter leafProgramT (call (callee_of zero) [] u8c)) ≡ op (inl (reserve for_frame)) (λ _. tablesLayerR ret0)` |
| 4 | `twCall` | `StackThread` |
| 5 | `twTablesSt` | `StackThread` |
| 6 | `twTablesRoot` | `root (tablesLayerR ret0) ≡ op (inl (reserve for_tables)) (λ _. ret0)` |
| 7 | `twAbortTag` | `AbortKind → ℕ` |
| 8 | `twOutcomeAbortTag` | `Outcome → ℕ` |
| 9 | `twEndClause` | `{K : Claim {0, 0}} {trace : List Event} → ¬ (aborted table_overflow ≡ aborted stack_overflow) × ∥ MayEndAs K (aborted table_overflow) trace ∥₁` |
| 10 | `twStep0` | `StackStep leafProgramT port_zero_w 64 (live st0 worldEmpty) (live twCall worldEmpty)` |
| 11 | `twStep1` | `StackStep leafProgramT port_zero_w 64 (live twCall worldEmpty) (live twTablesSt worldEmpty)` |
| 12 | `twStep2` | `StackStep leafProgramT port_zero_w 64 (live twTablesSt worldEmpty) (StackState.halted (aborted table_overflow) [])` |
| 13 | `twState` | `ℕ → StackState` |
| 14 | `twRunStep` | `(t : ℕ) → StepB leafProgramT port_zero_w 64 (twState t) (twState (suc t))` |
| 15 | `twRun` | `RunB leafProgramT port_zero_w 64 inv0` |
| 16 | `twFair` | `FairB twRun` |
| 17 | `twRuns` | `Runs_B leafProgramT port_zero_w 64 inv0 twRun` |
| 18 | `twEnds` | `Ends twRun (aborted table_overflow) []` |

## Final green check tail

```text
logic\stack\src\TableWitness.antt: 18 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt: 70 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Vacuity.antt: 92 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 39 module(s), 1851 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 4070 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 39 module(s), 1851 declaration(s) admitted, 0 not, in 11.56 s
antt-cap: peak process 18431.2 MB, peak job 18431.2 MB, cap 18.0 GB
```

Baseline was 38 modules, 1833 declarations, peak 18431.1 MB. Delta: +1 module,
+18 declarations. `TableWitness.antt` is LF-only, no BOM, zero CR (168 LF, 0 CR).

## Failed / limited routes

1. Direct import of private lemmas from the first draft failed with two scope errors
   outside any declaration (5 declarations still admitted, 0 rejected in the module):
   - `TableWitness.antt:33:63: Scope: module RattleStack.InToyFix has no leaf_enter_agree_t that can be named from here: it is private to RattleStack.InToyFix and the modules below it`
   - `TableWitness.antt:38:31: Scope: module RattleStack.ResK has no ending_clause_tableK that can be named from here: it is private to RattleStack.ResK and the modules below it`
   Removed those imports; replaced `ending_clause_tableK` with local `twEndClause`.
2. First `twStep1` failed with `TypeMismatch`: the endpoint
   `root (tablesLayerR ret0)` did not reduce definitionally to
   `op (inl (reserve for_tables)) (λ _. ret0)` from outside `Tree`/constructor modules.
   That failed check also hit the memory ceiling in an unrelated module:
   ```text
   logic\stack\src\Term.antt:190:10: ResourceLimit: in `step_fuel_enter`: ... the process could not allocate more memory (one of the checker's tables had grown to 4 MiB when its growth was refused): the process's address-space or memory limit is reached
   logic\stack\src\Term.antt: 58 declaration(s) admitted, 12 rejected, 0 with holes
   logic\stack\antt-project.json: ... 39 module(s) (1 with errors; 1 at a limit), 1831 declaration(s) admitted, 13 not ...
   ```
   Route fixed without reverting the module: added `twTablesRoot` using `root-node` and
   transported both endpoints of `twStep1` along `twRootEnter` and `twTablesRoot`. The
   next check was green with 12 declarations and no ResourceLimit.

## Remaining limits

- The direct `ResK.may_end_as_tableK` / `ResK.ending_clause_tableK` names remain
  inaccessible from a new module because they are private (and under the anonymous
  `Resources`/`Table` parameterized module). The local `twEndClause` proves the identical
  generic ending clause without editing `ResK`.
- The witness run is a real `Runs_B` run of `leafProgramT` at `B = 64` using `port_zero_w`,
  but it is not fed through `Keep_BR`: obtaining a `Keep_BR` conclusion would require
  instantiating the public `HasResR` / `has_res_R` layer at `leafProgramT` and passing
  `twRun`/`twRuns`; no new trusted facts are needed for that, it was simply not needed to
  establish non-vacuity of `table_exhausts`.
- The witness depends on `leafProgramT` (`builds_tables leafFunctionT ≡ true`), not on the
  old `leafProgram` (which has `builds_tables ≡ false` and never enters a `for_tables` node).
