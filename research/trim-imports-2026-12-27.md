# RQ1 trim-1 — unused-import trimming and headroom measurement (2026-12-27)

Work tree: `D:\rq1-work\work-trim1` (private copy; 41 modules, 1,887 declarations).
Checks used only `powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-trim1`
(global mutex `antt-check-rq1`, one antt at a time, 18 GiB Job Object cap). No commit, no push,
no edits outside `D:\rq1-work\work-trim1` and this report; only header `use` lines changed.

## Verdict

**Green at 41 modules, 1,887 declarations admitted, 0 rejected, 0 holes, 229 dependency modules
elaborated; exit 0.** All 29 unused-import warnings reported by the wrapper were removed:
**29 files trimmed, 890 unused names removed, 0 warnings remaining.**

**No meaningful headroom was recovered.** Baseline peak was **18431.5 MB** (wrapper run
`trim1-check.log`); after trimming the final peak was **18431.9 MB** (run `trim1-check3.log`;
an intermediate trimmed check was 18431.8 MB in `trim1-check2.log`), against the 18432 MB cap.
Because the peak did not drop to <= ~18431.0 MB (it remained >= ~18431.3 MB), **no L2Sim
declaration route was attempted**; the tree was left at the green trimmed state and the L2Sim
call-budget route remains blocked by the cap (see Remaining limits / blockers below).

## Check evidence

Baseline before trimming (exit 0; log `D:\rq1-work\trim1-check.log`; 29 modules warned unused):

```text
logic\stack\antt-project.json: library `RattleStack`: 41 module(s), 1887 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 4102 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 41 module(s), 1887 declaration(s) admitted, 0 not, in 29.17 s
antt-cap: peak process 18431.5 MB, peak job 18431.5 MB, cap 18.0 GB
```

Final after trimming (exit 0; log `D:\rq1-work\trim1-check3.log`; 0 warnings in the log):

```text
logic\stack\antt-project.json: library `RattleStack`: 41 module(s), 1887 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 4102 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 41 module(s), 1887 declaration(s) admitted, 0 not, in 14.55 s
antt-cap: peak process 18431.9 MB, peak job 18431.9 MB, cap 18.0 GB
```

Final per-module lines (all 41 modules admitted, 0 rejected, 0 holes; counts unchanged):

```text
logic\stack\src\Allow.antt: 6 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Check.antt: 111 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\StackMachine.antt: 72 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ToyProgram.antt: 35 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\InToyFix.antt: 62 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Replay.antt: 85 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2Sim.antt: 54 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimInhabit.antt: 47 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\HasRes.antt: 90 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1.antt: 16 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L3.antt: 50 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1L3.antt: 7 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ConcreteT1.antt: 87 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\PortR.antt: 171 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResourcesInst.antt: 25 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\H1Link.antt: 34 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\H1StepMatch.antt: 9 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\H1StepSound.antt: 2 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1Closed.antt: 12 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\KeepBE.antt: 89 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimBridge.antt: 5 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimBudget.antt: 2 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimHalting.antt: 17 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimValidR.antt: 1 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimValidRLeaf.antt: 1 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Witness.antt: 57 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\PortR2.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\LeafClose.antt: 80 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L3Closure.antt: 52 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResK.antt: 43 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\P03Concrete.antt: 83 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResKModel.antt: 14 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResKReplay.antt: 5 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\TableWitness.antt: 18 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\LeafK.antt: 25 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResKLeaf.antt: 1 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt: 75 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Vacuity.antt: 92 declaration(s) admitted, 0 rejected, 0 with holes
```

(Per-module line counts above are copied from the final `trim1-check3.log`; all 41 match the
baseline `trim1-check.log`.)

## Trimmed files and counts

All 29 files with wrapper unused-import warnings were trimmed using the exact leaf spans from
`antt report --no-cache -j 1 logic\stack\src` (same mutex/cap via `check-any.ps1`, exit 0,
peak 18431.5 MB; JSON at `D:\rq1-work\trim1-report.json`). No name outside the tool's own
`unused_use` list was touched. LF-only, no BOM, zero CR verified on all `.antt` files.

| File | Removed names |
|---|---:|
| `logic/stack/src/ConcreteT1.antt` | 34 |
| `logic/stack/src/H1StepMatch.antt` | 14 |
| `logic/stack/src/HasRes.antt` | 56 |
| `logic/stack/src/InToyFix.antt` | 17 |
| `logic/stack/src/KeepBE.antt` | 91 |
| `logic/stack/src/L2SimBridge.antt` | 5 |
| `logic/stack/src/L2SimInhabit.antt` | 10 |
| `logic/stack/src/L2SimValidR.antt` | 2 |
| `logic/stack/src/L2SimValidRLeaf.antt` | 20 |
| `logic/stack/src/L3.antt` | 10 |
| `logic/stack/src/L3Closure.antt` | 58 |
| `logic/stack/src/LeafClose.antt` | 68 |
| `logic/stack/src/P03Concrete.antt` | 6 |
| `logic/stack/src/PortR.antt` | 32 |
| `logic/stack/src/PortR2.antt` | 89 |
| `logic/stack/src/Replay.antt` | 17 |
| `logic/stack/src/ResJudge.antt` | 13 |
| `logic/stack/src/ResK.antt` | 32 |
| `logic/stack/src/ResKModel.antt` | 13 |
| `logic/stack/src/StackMachine.antt` | 15 |
| `logic/stack/src/TableWitness.antt` | 59 |
| `logic/stack/src/Term.antt` | 45 |
| `logic/stack/src/Theorem1.antt` | 10 |
| `logic/stack/src/Theorem1Closed.antt` | 26 |
| `logic/stack/src/Theorem1L3.antt` | 27 |
| `logic/stack/src/Toy.antt` | 4 |
| `logic/stack/src/ToyProgram.antt` | 25 |
| `logic/stack/src/Vacuity.antt` | 78 |
| `logic/stack/src/Witness.antt` | 14 |
| **Total** | **890** |

No other `.antt` file differs from its starting snapshot. Originals are preserved at
`D:\rq1-work\trim1-backup-src` (scratch backups); only `use` lines were edited (reconstruction
kept original line wrapping and removed statements that became empty).

## New declarations / visibility marks / module list

- New declarations: **none** (`0` added; declarations stay `1,887`).
- Visibility-only `pub` marks: **none**; `Check.antt` was not touched.
- New modules: **none**; `Lib.antt` and its `pub mod` lines are unchanged.
- Per-module declaration count changes: **none** (41 modules, 1,887 declarations; every
  module's admitted/rejected/holes counts match baseline exactly).
- `axiom` / `postulate` / `opaque` / `sorry` / `admit`: none added (unchanged).

## L2Sim retry routes — not attempted (headroom gate not met)

Per contract, because trimming did not recover meaningful headroom (baseline 18431.5 MB,
trimmed peaks 18431.8-18431.9 MB; cap 18432 MB), **no declaration route was added**, so there
are **no new failed routes and nothing reverted** in this pass. The previously blocked routes
from `D:\rq1-work\reports-stage\report-l2sim3-2026-12-27.md` remain blocked:

- (a) `flatCallBudget_callRun : FlatCallBudget callCode [] flatCert 64 callRun`
  (needed visibility-only `pub` on `Check.toy_pc` and `Check.toy_used`): prior failure
  `memory allocation of 22528 bytes failed`, peak process/job `18431.6 MB` (log
  `l2sim3-check10.log`), reverted four declarations and both pub marks.
- (b) `flatCallBudget_of_succ` with `Check.valid_used` / `Check.toy_used` pub marks: prior
  failure `memory allocation of 22528 bytes failed`, peak `18431.7 MB` (log
  `l2sim3-check12.log`), reverted declaration and both pub marks (`Check.antt` baseline bytes).
- (c) 15-clause direct-call budget elimination `cdStepLeLive`: prior failure
  `memory allocation of 1408 bytes failed`, peak `18432.0 MB` (log `l2sim3-check6.log`),
  reverted immediately; tree re-checked green at 18431.3 MB.
- (d) General `FlatCallBudget` / `FlatCallBudgetIndirect` derivation: still hypotheses in
  `L2SimBridge.antt`; no `RunB`-level analogue or `replay_run` discharge from
  `CallFitsState + guard` is proved.
- Previous helper-only attempts also failed at this margin: full 14-constructor `ToyStep`
  elimination (11 declarations) `memory allocation of 45056 bytes failed`, peak 18431.7 MB
  (`l2sim3-check2.log`); 8-declaration helper subset `memory allocation of 45056 bytes failed`,
  peak 18431.7 MB (`l2sim3-check3.log`).

Diagnostic note (not a proof route, no tree edit): a single-file `antt check` of
`logic\stack\src\Term.antt` via `check-any.ps1 -CapGb 18` failed with
`memory allocation of 65536 bytes failed` and `memory allocation of 12672 bytes failed`,
peak process/job `18432.0 MB`; full `antt report --no-cache -j 1 logic\stack\src` did complete
(exit 0, peak 18431.5 MB) and was used only to read exact `unused_use` spans.

## Remaining limits / blockers (unchanged)

- **Headroom**: final peak 18431.9 MB against 18432 MB cap (0.1 MB at this run's peak; observed
  green peaks 18431.2-18431.9 MB). There is not enough margin to add even the smallest
  elaborated declaration batch; re-testing declarations requires lower fixed memory or a
  smaller serialization footprint for `Check.antt`/`L2SimBridge.antt` (~1 MB).
- **Missing step-level budget lemmas** (same minimal signatures needed to unblock a new
  `logic/stack` module):

```antt
abbrev pub callDirect_step_le :
    {code : FunctionId → List Instr} {table : List FunctionId}
    {cert : Cert} {B : ℕ} {res : Option FunctionId} {s s' : ToyState}
    → (st : ToyStep code table cert B res s s')
    → (f : FunctionId) (pc d used : ℕ) (cs : List ToyCaller) (g : FunctionId)
    → s ≡ toy_live f pc d used cs
    → get_elem? (code f) pc ≡ some (call_direct g)
    → ToyLive s'
    → used + cert.φ g ≤ B

abbrev pub callIndirect_step_le :
    {code : FunctionId → List Instr} {table : List FunctionId}
    {cert : Cert} {B : ℕ} {res : Option FunctionId} {s s' : ToyState}
    → (st : ToyStep code table cert B res s s')
    → (f : FunctionId) (pc d used : ℕ) (cs : List ToyCaller) (site : ℕ) (g : FunctionId)
    → s ≡ toy_live f pc d used cs
    → get_elem? (code f) pc ≡ some (call_indirect site)
    → res ≡ some g
    → ToyLive s'
    → used + cert.φ g ≤ B
```

- With `ToyMove`/`NoCallFault` wrappers these give `FlatCallBudget codeL table cert B rT` and
  `FlatCallBudgetIndirect codeL table cert B rT`; a direct `ToyMove` version is equally
  sufficient.
- **RunB-level correspondence** landed only as `runB_step_match` (StepBMatchPossible at
  `r.step t`). A `CallFitsState`-level `RunB`/`StepB` correspondence and `CallFitsRun` for
  `RunB` were not built; the next needed visibility-only mark is `pub` on
  `StackMachine.project_step` (its result transports along `StackState` erasure equalities,
  plus a `stutter` constructor with no MIR step).

## Appendix — before/after `use` lines

Multiline statements are joined to one spaces-normalized line in this appendix; statements
that became empty are shown as `<removed line>` (the whole line was deleted).

#### `logic/stack/src/ConcreteT1.antt` — 34 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌-◌`
- before: `from RattleDenotation.Expressions use nonzero_addresses`
  after:  `<removed line>`
- before: `from RattleDenotation.Operations use Builtin, Call, Invocation, Op, Room, call, for_frame, reserve`
  after:  `from RattleDenotation.Operations use Call, Invocation, Op, call, for_frame, reserve`
- before: `from RattleGuarantees.Guarantee use Claim, MayEndAs, Assumptions, main_call, usual_assumptions`
  after:  `from RattleGuarantees.Guarantee use MayEndAs, Assumptions, main_call, usual_assumptions`
- before: `from RattleIntegers.Integer use pos`
  after:  `<removed line>`
- before: `from RattleLanguage.Syntax use AbortKind, Function, FunctionId, Ty, heap_overflow, stack_overflow, table_overflow, type_overflow, user_abort, u8`
  after:  `from RattleLanguage.Syntax use FunctionId, stack_overflow`
- before: `from RattleLanguage.Target use Target, address_space, x86_64`
  after:  `from RattleLanguage.Target use address_space, x86_64`
- before: `from RattleLanguage.Types use Concrete, scalar`
  after:  `<removed line>`
- before: `from RattleLanguage.Value use Callee, Value, int`
  after:  `from RattleLanguage.Value use Value`
- before: `from RattleMachine.Machine use MayEnd, Outcome, State, Step, StepBy, Steps, Starts, aborted, ending, faulted, halted, is_asleep, returned, running, start, stopped`
  after:  `from RattleMachine.Machine use MayEnd, Outcome, State, Step, StepBy, Steps, Starts, aborted, faulted, halted, is_asleep, returned, running, start, stopped`
- before: `from RattleMachine.Thread use Caller, Computation, Thread, ThreadStep, at_node, new_thread`
  after:  `from RattleMachine.Thread use Thread, ThreadStep, at_node, new_thread`
- before: `from RattleStack.Check use Cert, In, Instr, Valid, call_direct, jmp`
  after:  `from RattleStack.Check use Cert, In, Instr, call_direct, jmp`
- before: `from RattleStack.InToyFix {0} use InToyR, leafInToy, leafInToyTables, leafResProof, leaf_enter_nil`
  after:  `from RattleStack.InToyFix {0} use InToyR, leafInToy, leafResProof, leaf_enter_nil`
- before: `from RattleStack.L2Sim use PhiAgree`
  after:  `<removed line>`
- before: `from RattleStack.ResJudge {0} use CodeTable, Res, ResProof, ResRow, d_ret`
  after:  `from RattleStack.ResJudge {0} use CodeTable, ResProof, ResRow, d_ret`
- before: `from RattleStack.StackMachine use Ends, FairB, IsMove, Keep_B, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, halts, live, no_none_some, reserves, returns, stack_fault, stutter`
  after:  `from RattleStack.StackMachine use Ends, FairB, IsMove, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, halts, live, no_none_some, reserves, returns, stack_fault, stutter`
- before: `from RattleStack.Toy {0} use K_toy, ToyId, callee_of, ret0, ret0v, toy_w, u8c`
  after:  `from RattleStack.Toy {0} use K_toy, callee_of, ret0, ret0v, toy_w, u8c`
- before: `from RattleStack.ToyProgram {0} use leafDecls, leafFunction, leafProgram, leafProgram_functions_zero, intoy_uninhabited`
  after:  `from RattleStack.ToyProgram {0} use leafFunction, leafProgram, leafProgram_functions_zero, intoy_uninhabited`
- before: `from RattleTrees.Node use Node, op, ret, ◌⊕◌`
  after:  `from RattleTrees.Node use op, ret, ◌⊕◌`
- before: `from RattleTrees.Tree use Tree, node, pure, root`
  after:  `from RattleTrees.Tree use pure, root`
- before: `from std.Bool use Bool, cond, false, not, true, ◌&&◌`
  after:  `from std.Bool use Bool, cond, false, true`

#### `logic/stack/src/H1StepMatch.antt` — 14 removed

- before: `from RattleAssertions.Assertion {𝓁} use Resources, upd, ◌∗◌, ◌⊢◌`
  after:  `from RattleAssertions.Assertion {𝓁} use Resources, ◌∗◌, ◌⊢◌`
- before: `from RattleDenotation.Operations use Call, Invocation, Op, Room, call, reserve`
  after:  `from RattleDenotation.Operations use Room, call, reserve`
- before: `from RattleMachine.Machine use Outcome, aborted, ending, halted, is_asleep, runs_out`
  after:  `from RattleMachine.Machine use Outcome, aborted, ending, is_asleep, runs_out`
- before: `from RattleMachine.Thread use Caller, Computation, Thread, at_node`
  after:  `from RattleMachine.Thread use Caller, Computation, at_node`
- before: `from RattleStack.Toy {𝓁} use MatchState, ResMatch, ResCtx, LiveMatch, rc_cons, lm, rm_choose, rm_reserve, rm_call, rm_ret, step_match_enter, stepB_match_enter`
  after:  `from RattleStack.Toy {𝓁} use MatchState, rc_cons, lm, rm_choose, rm_reserve, rm_call, rm_ret, step_match_enter, stepB_match_enter`
- before: `from std.Logic use Lift, inl, inr`
  after:  `from std.Logic use inl, inr`
- before: `from std.Path use ap, refl, subst, sym, ◌≡◌`
  after:  `from std.Path use ◌≡◌`

#### `logic/stack/src/HasRes.antt` — 56 removed

- before: `from RattleAssertions.Assertion {𝓁} use Resources, upd, ◌∗◌, ◌⊢◌`
  after:  `from RattleAssertions.Assertion {𝓁} use Resources`
- before: `from RattleGuarantees.Guarantee use Claim, MayEndAs, Assumptions, usual_assumptions`
  after:  `from RattleGuarantees.Guarantee use MayEndAs, Assumptions`
- before: `from RattleIntegers.Integer use pos`
  after:  `<removed line>`
- before: `from RattleLanguage.Syntax use AbortKind, FunctionId, Ty, heap_overflow, stack_overflow, table_overflow, type_overflow, u8, user_abort`
  after:  `from RattleLanguage.Syntax use AbortKind, FunctionId, heap_overflow, stack_overflow, table_overflow, type_overflow, user_abort`
- before: `from RattleLanguage.Types use Concrete, scalar`
  after:  `from RattleLanguage.Types use Concrete`
- before: `from RattleLanguage.Value use Callee, Value, int`
  after:  `from RattleLanguage.Value use Callee, Value`
- before: `from RattleMachine.Machine use Outcome, State, aborted, ending, faulted, halted, returned, running, start, stopped, runs_out`
  after:  `from RattleMachine.Machine use Outcome, aborted, ending, faulted, halted, returned, stopped`
- before: `from RattleMachine.Thread use Caller, Computation, Thread, at_node, new_thread`
  after:  `from RattleMachine.Thread use Caller, Thread, at_node, new_thread`
- before: `from RattleMachine.World use World`
  after:  `<removed line>`
- before: `from RattleMemory.Memory use Memory`
  after:  `<removed line>`
- before: `from RattleMemory.Result use Result, done, impossible, undefined`
  after:  `<removed line>`
- before: `from RattleStack.Allow {𝓁} use Allow, Top, allow_split, allow_rejoin, allow_spend`
  after:  `from RattleStack.Allow {𝓁} use allow_split`
- before: `from RattleStack.StackMachine use ActiveFrame, Ends, FairB, IsMove, Keep_B, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, calls_fault, chooses, halts, halted, live, no_none_some, reserves, returns, root_calls_guard, stack_fault, stutter, table_exhausts, step_kind, step_head, head_frame`
  after:  `from RattleStack.StackMachine use ActiveFrame, Ends, FairB, IsMove, Keep_B, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, calls_fault, chooses, halts, halted, live, no_none_some, reserves, returns, stack_fault, stutter, table_exhausts`
- before: `from RattleStack.Toy {𝓁} use ToyId, ToyCode, tc_ret, tc_frame, tc_choose0, tc_choose1, tc_call, InToy, ResMatch, rm_ret, rm_reserve, rm_choose, rm_call, ResCtx, rc_nil, rc_cons, LiveMatch, lm, MatchState, resmatch_of_res, toy_w, K_toy, ret0v, u8c, ret0, frame, call_tree, callee_of, loop_step, loop1, loop2, loop3, p3_at, p3_next, codeP0, codeP1, codeP2, codeP3, P0, P1, P2, P3, HasRes, node_tag, start_thread_eq, no_stack_fault, no_stack_abort`
  after:  `from RattleStack.Toy {𝓁} use ToyId, ToyCode, tc_ret, tc_frame, tc_choose0, tc_choose1, tc_call, InToy, ResMatch, rm_ret, rm_reserve, rm_choose, rm_call, resmatch_of_res, K_toy, ret0v, u8c, ret0, callee_of, HasRes, node_tag, start_thread_eq, no_stack_fault, no_stack_abort`
- before: `from RattleTrees.Node use Arity, Choice, Node, choose, fault, fin, op, ret, ω, ◌⊕◌`
  after:  `from RattleTrees.Node use Arity, Choice, Node, choose, fin, op, ret, ω, ◌⊕◌`
- before: `from std.Bool use Bool, false, true`
  after:  `<removed line>`

#### `logic/stack/src/InToyFix.antt` — 17 removed

- before: `from RattleAssertions.Assertion {𝓁} use Resources, upd, ◌∗◌, ◌⊢◌`
  after:  `from RattleAssertions.Assertion {𝓁} use Resources`
- before: `from RattleDenotation.Context use Context, has_type, type_layout`
  after:  `from RattleDenotation.Context use Context, has_type`
- before: `from RattleDenotation.Denotation use Flow, aborting, and_then, check_result, context_of, denotation, goes_on, or_fault, prologue, reserving, returned_value, run_body, run_function, run_statement, returning`
  after:  `from RattleDenotation.Denotation use Flow, aborting, and_then, check_result, context_of, denotation, goes_on, or_fault, returned_value, run_body, run_function, returning`
- before: `from RattleDenotation.Operations use Call, Invocation, Op, Room, call, for_frame, for_tables, reserve`
  after:  `from RattleDenotation.Operations use Call, Op, call, for_frame, for_tables, reserve`
- before: `from RattleIntegers.Integer use pos`
  after:  `<removed line>`
- before: `from RattleLanguage.Layout use layout_of`
  after:  `<removed line>`
- before: `from RattleLanguage.Syntax use Body, Function, FunctionId, Local, Ty, const_term, constant, local_types, return, seq, skip, type_overflow, u8`
  after:  `from RattleLanguage.Syntax use Function, FunctionId, Local, Ty, const_term, constant, local_types, return, seq, skip, type_overflow, u8`
- before: `from RattleLanguage.Types use Concrete, a_const, scalar, same_type`
  after:  `from RattleLanguage.Types use a_const, same_type`
- before: `from RattleTrees.Node use Choice, choose, fault, fin, op, ret, ◌⊕◌`
  after:  `from RattleTrees.Node use Choice, choose, fault, fin, op, ◌⊕◌`
- before: `from std.Bool use Bool, cond, false, true, ◌&&◌, ◌||◌`
  after:  `from std.Bool use Bool, cond, false, true`

#### `logic/stack/src/KeepBE.antt` — 91 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌`
- before: `from RattleDenotation.Operations use Builtin, BuiltinAnswer, Call, Invocation, Op, Request, RequestAnswer, Room, abort, await_reply, call, end_of_scope, find_thread_local, for_frame, for_scope, for_tables, on_memory, on_world, plain, reserve, spawn, system_call`
  after:  `from RattleDenotation.Operations use Builtin, BuiltinAnswer, Call, Invocation, Op, Request, RequestAnswer, Room, abort, call, end_of_scope, for_frame, for_scope, for_tables, on_memory, on_world, plain, reserve, spawn, system_call`
- before: `from RattleDenotation.Platform use Event, OpenCall`
  after:  `<removed line>`
- before: `from RattleGuarantees.Guarantee use Claim, MayEndAs, Assumptions, may_block`
  after:  `from RattleGuarantees.Guarantee use Assumptions, may_block`
- before: `from RattleLanguage.MemoryOp use MemoryOp, allocate_stack`
  after:  `from RattleLanguage.MemoryOp use MemoryOp`
- before: `from RattleLanguage.Syntax use AbortKind, Function, FunctionId, Ty, heap_overflow, stack_overflow, table_overflow, type_overflow, u8, user_abort`
  after:  `from RattleLanguage.Syntax use AbortKind, FunctionId, heap_overflow, stack_overflow, table_overflow, type_overflow, user_abort`
- before: `from RattleLanguage.Types use Concrete, scalar`
  after:  `from RattleLanguage.Types use Concrete`
- before: `from RattleLanguage.Value use BlockId, Callee, Value, int`
  after:  `from RattleLanguage.Value use Callee, Value`
- before: `from RattleMachine.Fairness use HasTurn, IsFair, MayHang, Run, in_calls, is_runnable, mover`
  after:  `from RattleMachine.Fairness use IsFair, MayHang, Run, in_calls, is_runnable, mover`
- before: `from RattleMachine.Machine use Outcome, State, Step, StepBy, aborted, awaken, ending, faulted, halted, has_ended, has_returned, is_asleep, is_blocked, returned, runs_out, running, start, stopped`
  after:  `from RattleMachine.Machine use State, Step, StepBy, aborted, faulted, halted, has_ended, has_returned, is_asleep, is_blocked, runs_out, running, start`
- before: `from RattleMachine.World use RequestChoice, Sleeper, World, perform, start_call`
  after:  `from RattleMachine.World use Sleeper, World`
- before: `from RattleMemory.Memory use Block, BlockKind, Memory, ThreadId, thread_local`
  after:  `from RattleMemory.Memory use Memory, ThreadId`
- before: `from RattleStack.HasRes {𝓁} use choose_eq, has_res_HasRes, toycode_root, toycode_root_call_eq, toycode_root_eq, toycode_root_choose, toycode_root_reserve, toycode_root_ret`
  after:  `from RattleStack.HasRes {𝓁} use toycode_root, toycode_root_call_eq, toycode_root_eq, toycode_root_choose, toycode_root_reserve, toycode_root_ret`
- before: `from RattleStack.Replay use CallFits, CallFitsRun, CallFitsState, EndsE, FairBE, FairMIR, FramesMirror, FramesMirrorState, IsMoveE, IsPauseStep, Keep_BE, MIRRun, NoSpawnStep, NotStackExhaustStep, OldBy, OldMIRStep, OldStepBE, OldStepE, ReplayResult, RunBE, Runs_BE, StackStepE, StepBE, actualE, calls_platform, cleans_up, exhausts_any, misuses_platform, old, performs, replay_run, replay_step, replay_step_old, starts_frames_mirror, state_live, stutterE, violates, wakes_up`
  after:  `from RattleStack.Replay use CallFitsState, FairBE, FairMIR, FramesMirrorState, IsMoveE, IsPauseStep, Keep_BE, MIRRun, NoSpawnStep, NotStackExhaustStep, OldMIRStep, OldStepBE, ReplayResult, RunBE, Runs_BE, StackStepE, StepBE, actualE, replay_step, replay_step_old, starts_frames_mirror, state_live, stutterE`
- before: `from RattleStack.ResJudge {𝓁} use CodeTable, Res, ResProof, ResRow, d_call, d_choose, d_reserve, d_ret`
  after:  `from RattleStack.ResJudge {𝓁} use CodeTable, Res, ResProof`
- before: `from RattleStack.StackMachine use ActiveFrame, Ends, FairB, IsMove, Keep_B, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, calls_fault, chooses, erase, frame_sum, halted, live, no_none_some, node_shape, reserves, returns, stack_fault, stack_new, stutter, table_exhausts, thread_node, used_eq`
  after:  `from RattleStack.StackMachine use ActiveFrame, Live, RequiresToy, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, erase, halted, live, no_none_some, node_shape, stack_fault, thread_node`
- before: `from RattleStack.Theorem1Closed use EndsAsK_E, EndsTotalE, NoStackAbortBE, NoStackFaultBE, has_res_old_keep_BE, old_keep_BE, old_runs_B, old_to_stepB`
  after:  `from RattleStack.Theorem1Closed use EndsAsK_E, EndsTotalE, NoStackAbortBE, NoStackFaultBE, has_res_old_keep_BE, old_to_stepB`
- before: `from RattleStack.Toy {𝓁} use HasRes, InToy, K_toy, LiveMatch, MatchState, ResCtx, ResMatch, ToyCode, ToyId, call_tree, callee_of, codeP0, codeP1, codeP2, codeP3, frame, init_match, lm, loop_step, no_stack_abort, no_stack_fault, rc_cons, rc_nil, resmatch_of_res, ret0, ret0v, rm_call, rm_choose, rm_reserve, rm_ret, root_lm, start_thread_eq, stepB_match_enter, step_match_enter, tc_call, tc_choose0, tc_choose1, tc_frame, tc_ret, toy_w, u8c`
  after:  `from RattleStack.Toy {𝓁} use InToy, K_toy, MatchState, ResCtx, ResMatch, ToyCode, ToyId, callee_of, init_match, lm, ret0, ret0v, rm_call, rm_choose, rm_reserve, rm_ret, start_thread_eq, stepB_match_enter, tc_call, tc_choose0, tc_choose1, tc_frame, tc_ret, u8c`
- before: `from std.List use List, [], ◌++◌, ◌∷◌`
  after:  `from std.List use List, [], ◌∷◌`
- before: `from std.Logic use Lift, inl, inr, ◌⊎◌`
  after:  `from std.Logic use inl, inr, ◌⊎◌`
- before: `from native.List use get_elem?, length, set`
  after:  `from native.List use get_elem?, set`
- before: `from native.Nat use suc_inj`
  after:  `<removed line>`

#### `logic/stack/src/L2SimBridge.antt` — 5 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌`
  after:  `from Prim.Native.Nat use zero, ℕ, ◌+◌, ◌≤◌`
- before: `from RattleDenotation.Operations use Call, Invocation, Op, call`
  after:  `from RattleDenotation.Operations use call`
- before: `from RattleStack.Check use Cert, Instr, ToyCaller, ToyRun, ToyState, Valid, call_direct, call_indirect, toy_live`
  after:  `from RattleStack.Check use Cert, Instr, ToyCaller, ToyRun, Valid, call_direct, call_indirect, toy_live`

#### `logic/stack/src/L2SimInhabit.antt` — 10 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌-◌`
- before: `from RattleDenotation.Operations use Call, Invocation, Op, call`
  after:  `from RattleDenotation.Operations use Invocation, call`
- before: `from RattleMachine.Machine use Outcome, State, Step, StepBy, aborted, is_asleep, running`
  after:  `from RattleMachine.Machine use Outcome, Step, StepBy, is_asleep, running`
- before: `from RattleStack.Check use Cert, In, Instr, ProbeWitness, ToyCaller, ToyMove, ToyRun, ToyState, ToyStep, Valid, add, call_direct, call_indirect, jcc, jmp, nop, pop, push, ret, sub, t_call_direct_ok, t_jmp, touch, toy_live, toy_fault, toy_move, toy_stop`
  after:  `from RattleStack.Check use Cert, In, Instr, ProbeWitness, ToyCaller, ToyMove, ToyRun, ToyState, Valid, add, call_direct, call_indirect, jcc, jmp, nop, pop, push, ret, sub, t_call_direct_ok, t_jmp, touch, toy_live, toy_fault, toy_move`
- before: `from RattleStack.ResJudge {𝓁} use CodeTable`
  after:  `<removed line>`
- before: `from RattleStack.StackMachine use Live, NoStackFault, RunB, StackState, StackThread, StepB, halted, live, stack_fault, stack_new, stutter`
  after:  `from RattleStack.StackMachine use NoStackFault, RunB, StackState, StackThread, halted, live, stack_fault, stack_new, stutter`

#### `logic/stack/src/L2SimValidR.antt` — 2 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ`
  after:  `from Prim.Native.Nat use ℕ`

#### `logic/stack/src/L2SimValidRLeaf.antt` — 20 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ`
  after:  `from Prim.Native.Nat use ℕ`
- before: `from RattleDenotation.Operations use Invocation`
  after:  `<removed line>`
- before: `from RattleDenotation.Program use Program`
  after:  `<removed line>`
- before: `from RattleGuarantees.Guarantee use Claim`
  after:  `<removed line>`
- before: `from RattleLanguage.Syntax use FunctionId`
  after:  `<removed line>`
- before: `from RattleLanguage.Value use Value`
  after:  `<removed line>`
- before: `from RattleStack.Check use Cert, Instr, ToyFaulted, ToyRun, Valid`
  after:  `from RattleStack.Check use ToyFaulted`
- before: `from RattleStack.InToyFix {0} use InToyR`
  after:  `<removed line>`
- before: `from RattleStack.L2Sim {0} use L2Sim, PhiAgree`
  after:  `<removed line>`
- before: `from RattleStack.PortR {0} use RequiresToyR, leafRequiresR`
  after:  `from RattleStack.PortR {0} use leafRequiresR`
- before: `from RattleStack.ResJudge {0} use CodeTable, ResProof`
  after:  `<removed line>`
- before: `from RattleStack.StackMachine use NoStackAbort, NoStackFault, RunB, Runs_B`
  after:  `from RattleStack.StackMachine use NoStackAbort, NoStackFault`
- before: `from std.List use List, []`
  after:  `from std.List use []`

#### `logic/stack/src/L3.antt` — 10 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
- before: `from RattleGuarantees.Guarantee use Claim, Assumptions, MayEndAs, main_call`
  after:  `from RattleGuarantees.Guarantee use Claim, MayEndAs, main_call`
- before: `from RattleLanguage.Syntax use AbortKind, Arms, Body, Function, FunctionId, Intrinsic, Rvalue, Statement, VectorOp, all_ones_if, arm, assign, block, cond, each_lane, heap_overflow, intrinsic, loop, otherwise, seq, skip, spawn, switch, table_overflow, type_overflow, user_abort, vector, with_storage, with_witness`
  after:  `from RattleLanguage.Syntax use AbortKind, Arms, Body, Function, FunctionId, Rvalue, Statement, VectorOp, all_ones_if, arm, assign, block, cond, each_lane, heap_overflow, intrinsic, loop, otherwise, seq, skip, spawn, switch, table_overflow, type_overflow, user_abort, vector, with_storage, with_witness`
- before: `from RattleMachine.Machine use MayEnd, MayHaveTrace, Outcome, aborted, faulted, returned, stopped`
  after:  `from RattleMachine.Machine use MayEnd, MayHaveTrace, Outcome, aborted`
- before: `from std.Bool use Bool, false, not, true, ◌&&◌, ◌||◌`
  after:  `from std.Bool use Bool, false, true, ◌&&◌`
- before: `from std.List use List, [], ◌∷◌`
  after:  `from std.List use List, []`
- before: `from std.Logic use ◌↔◌, ◌⊎◌`
  after:  `from std.Logic use ◌↔◌`

#### `logic/stack/src/L3Closure.antt` — 58 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use zero, ℕ`
- before: `from RattleDenotation.Operations use Call, Invocation, Op, call, for_frame, reserve`
  after:  `from RattleDenotation.Operations use for_frame, reserve`
- before: `from RattleGuarantees.Guarantee use Claim, MayEndAs, Assumptions, main_call, usual_assumptions`
  after:  `from RattleGuarantees.Guarantee use Claim, MayEndAs, main_call, usual_assumptions`
- before: `from RattleLanguage.Syntax use AbortKind, FunctionId, Ty, stack_overflow, u8`
  after:  `from RattleLanguage.Syntax use FunctionId, stack_overflow`
- before: `from RattleLanguage.Types use Concrete, scalar`
  after:  `<removed line>`
- before: `from RattleLanguage.Value use Value`
  after:  `<removed line>`
- before: `from RattleMachine.Thread use Caller, Computation, Thread, ThreadStep, at_node, new_thread`
  after:  `from RattleMachine.Thread use Thread, ThreadStep, at_node, new_thread`
- before: `from RattleMachine.World use World`
  after:  `<removed line>`
- before: `from RattleMachine.History use empty_history`
  after:  `<removed line>`
- before: `from RattleMemory.Memory use Memory`
  after:  `<removed line>`
- before: `from RattleMemory.Result use Result, done, impossible, undefined`
  after:  `<removed line>`
- before: `from RattleStack.L2SimInhabit {0} use inv0, st0, worldEmpty`
  after:  `from RattleStack.L2SimInhabit {0} use inv0, worldEmpty`
- before: `from RattleStack.LeafClose use LcReach, lcLeafNoResidual, lcNotUniversalBuilt, lcNotUniversalHandshake, lcS0, lcStartEq, lcStepReach, lcStepsReach, lr0, lr4, lr5`
  after:  `from RattleStack.LeafClose use LcReach, lcLeafNoResidual, lcNotUniversalBuilt, lcNotUniversalHandshake, lcS0, lcStartEq, lcStepsReach, lr0, lr4, lr5`
- before: `from RattleStack.PortR2 use ConclL3R, HypL3R, HypToyL3R, L3ModelL3R, L3WitnessR, T1CoreR, T1HypR, T1HypR_toy, leafHypR_toy_from, leafT1CoreR_from, leafWitnessR, leaf_keep_toyw_R, theorem1_leaf_toy_R_core, theorem1_leaf_toy_R_from_L3, theorem1_l3_toy_R`
  after:  `from RattleStack.PortR2 use ConclL3R, HypL3R, HypToyL3R, L3ModelL3R, L3WitnessR, T1CoreR, leafT1CoreR_from, leaf_keep_toyw_R, theorem1_leaf_toy_R_core, theorem1_l3_toy_R`
- before: `from RattleStack.ResJudge {0} use CodeTable, ResProof`
  after:  `from RattleStack.ResJudge {0} use ResProof`
- before: `from RattleStack.StackMachine use RunB, Runs_B, Starts_B, live, no_none_some`
  after:  `from RattleStack.StackMachine use no_none_some`
- before: `from RattleStack.Theorem1 {0} use ExecRun, Explains, L3Model, L3Witness`
  after:  `from RattleStack.Theorem1 {0} use ExecRun, L3Witness`
- before: `from RattleStack.Theorem1L3 use ConclL3, HypToyL3, L3ModelL3, theorem1_l3_toy`
  after:  `<removed line>`
- before: `from RattleStack.Toy {0} use K_toy, callee_of, ret0, ret0v, toy_w, u8c`
  after:  `from RattleStack.Toy {0} use K_toy, ret0, ret0v, toy_w`
- before: `from RattleStack.ToyProgram {0} use leafFunction, leafProgram, leafProgram_functions_zero`
  after:  `from RattleStack.ToyProgram {0} use leafProgram`
- before: `from RattleTrees.Node use Node, op, ret, ◌⊕◌`
  after:  `from RattleTrees.Node use op`
- before: `from RattleTrees.Tree use Tree, pure, root`
  after:  `from RattleTrees.Tree use pure, root`
- before: `from native.List use get_elem?, set`
  after:  `from native.List use set`
- before: `from std.Bool use Bool, cond, false, not, true, ◌&&◌`
  after:  `from std.Bool use false`
- before: `from std.Logic use Lift, inl, inr, ◌⊎◌`
  after:  `from std.Logic use inl, inr, ◌⊎◌`

#### `logic/stack/src/LeafClose.antt` — 68 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use suc, zero, ℕ, ◌≤◌`
- before: `from Prim.Native.String use String`
  after:  `<removed line>`
- before: `from RattleDenotation.Operations use Builtin, BuiltinAnswer, Call, Invocation, Op, Request, RequestAnswer, Room, abort, call, end_of_scope, for_frame, for_scope, for_tables, on_memory, on_world, plain, reserve, spawn, system_call`
  after:  `from RattleDenotation.Operations use Builtin, Call, Invocation, Op, Room, abort, for_frame, on_world, reserve, spawn, system_call`
- before: `from RattleGuarantees.Guarantee use Claim, MayEndAs, Assumptions, usual_assumptions, main_call, may_block`
  after:  `from RattleGuarantees.Guarantee use Assumptions, usual_assumptions, main_call, may_block`
- before: `from RattleIntegers.Integer use ℤ`
  after:  `<removed line>`
- before: `from RattleLanguage.Syntax use AbortKind, FunctionId, Ty, heap_overflow, stack_overflow, table_overflow, type_overflow, u8, user_abort`
  after:  `from RattleLanguage.Syntax use AbortKind, heap_overflow, stack_overflow, table_overflow, type_overflow, user_abort`
- before: `from RattleLanguage.Types use Concrete, scalar`
  after:  `<removed line>`
- before: `from RattleMachine.Fairness use IsFair, MayHang, Run, access_count, in_calls, is_runnable, missed_writes, mover`
  after:  `from RattleMachine.Fairness use IsFair, MayHang, Run, access_count, is_runnable, missed_writes`
- before: `from RattleMachine.History use Message, empty_history`
  after:  `from RattleMachine.History use Message`
- before: `from RattleMemory.Memory use Memory, ThreadId`
  after:  `from RattleMemory.Memory use ThreadId`
- before: `from RattleMemory.Result use Result, done, impossible, undefined`
  after:  `from RattleMemory.Result use done`
- before: `from RattleStack.ConcreteT1 use leafExec, leafErun, leafFairNonKilled, leafHandshakeOk, leafInToyC, leafInput, leafRequires, leafResProofNil, leafRunOf, leafRuns, leafSequential, leafSide, leafStarts, leafTableAgree, leafTotal, leafWitness`
  after:  `from RattleStack.ConcreteT1 use leafExec, leafErun, leafInToyC, leafResProofNil, leafStarts`
- before: `from RattleStack.L3 use AbortEnds, Admits, EnvLedger, Exec, FairNonKilled, Handshake_code, Handshake_ok, Input, IsBuiltFrom_φ, NoResidualAbort, PreambleInstr, Requires, RunOf, SequentialSubset, Side, TableAgree, p_claim_stack`
  after:  `from RattleStack.L3 use AbortEnds, Admits, Exec, Handshake_code, IsBuiltFrom_φ, NoResidualAbort`
- before: `from RattleStack.PortR {0} use PortNilArgs, leafInvR, leafRequiresR, port_leafBody`
  after:  `from RattleStack.PortR {0} use PortNilArgs, leafRequiresR, port_leafBody`
- before: `from RattleStack.ResJudge {0} use CodeTable, ResProof`
  after:  `<removed line>`
- before: `from RattleStack.StackMachine use Starts_B, live, no_none_some, node_shape, thread_shape`
  after:  `from RattleStack.StackMachine use Starts_B, live, no_none_some, thread_shape`
- before: `from RattleStack.Theorem1 {0} use ExecRun`
  after:  `<removed line>`
- before: `from RattleStack.Toy {0} use K_toy, callee_of, frame, ret0, ret0v, toy_w, u8c`
  after:  `from RattleStack.Toy {0} use K_toy, ret0, ret0v, toy_w`
- before: `from RattleStack.ToyProgram {0} use leafDecls, leafFunction, leafProgram, leafProgram_functions_zero`
  after:  `from RattleStack.ToyProgram {0} use leafProgram`
- before: `from RattleTrees.Node use Choice, Node, choose, fault, op, ret, ◌⊕◌`
  after:  `from RattleTrees.Node use Node, op, ret, ◌⊕◌`
- before: `from std.Bool use Bool, cond, false, not, true, ◌&&◌`
  after:  `from std.Bool use Bool, false, true`
- before: `from std.Logic use Lift, inl, inr, ◌⊎◌`
  after:  `from std.Logic use inl, inr, ◌⊎◌`

#### `logic/stack/src/P03Concrete.antt` — 6 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌<◌, ◌≤◌`
  after:  `from Prim.Native.Nat use suc, zero, ℕ, ◌≤◌`
- before: `from RattleDenotation.Denotation use denotation, prologue, context_of, goes_on, check_result, run_statement, finish_with, or_fault, aborting, run_body, and_then, Flow, returned_value, returning, normally, run_function, reserving`
  after:  `from RattleDenotation.Denotation use denotation, context_of, goes_on, check_result, run_statement, finish_with, or_fault, aborting, run_body, and_then, Flow, returned_value, returning, normally, run_function, reserving`
- before: `from RattleLanguage.Syntax use Body, Function, FunctionId, Generics, Local, Statement, Ty, call, constant, function, local_types, return, seq, skip, u8, type_overflow`
  after:  `from RattleLanguage.Syntax use Body, Function, FunctionId, Local, Statement, Ty, call, constant, function, local_types, return, seq, skip, u8, type_overflow`
- before: `from RattleLanguage.Types use Concrete, Declarations`
  after:  `from RattleLanguage.Types use Concrete`
- before: `from RattleStack.ToyProgram {0} use leafDecls, leafFunction, leafProgram`
  after:  `from RattleStack.ToyProgram {0} use leafDecls, leafFunction`
- before: `from std.Bool use true, false, cond, ◌&&◌`
  after:  `from std.Bool use true, false, cond`

#### `logic/stack/src/PortR.antt` — 32 removed

- before: `from RattleGuarantees.Guarantee use Claim, MayEndAs, Assumptions, usual_assumptions`
  after:  `from RattleGuarantees.Guarantee use Claim, MayEndAs, Assumptions`
- before: `from RattleIntegers.Integer use pos`
  after:  `<removed line>`
- before: `from RattleLanguage.Syntax use AbortKind, Function, FunctionId, Ty, heap_overflow, stack_overflow, table_overflow, type_overflow, u8, user_abort`
  after:  `from RattleLanguage.Syntax use AbortKind, Function, FunctionId, heap_overflow, stack_overflow, table_overflow, type_overflow, user_abort`
- before: `from RattleLanguage.Types use Concrete, scalar`
  after:  `from RattleLanguage.Types use Concrete`
- before: `from RattleLanguage.Value use Callee, Value, int`
  after:  `from RattleLanguage.Value use Callee, Value`
- before: `from RattleMachine.Machine use Outcome, State, aborted, ending, faulted, halted, returned, running, start, stopped, runs_out`
  after:  `from RattleMachine.Machine use Outcome, aborted, ending, faulted, halted, returned, stopped`
- before: `from RattleMachine.Statics use Placement, initial_memory`
  after:  `from RattleMachine.Statics use initial_memory`
- before: `from RattleMemory.Memory use Memory`
  after:  `<removed line>`
- before: `from RattleMemory.Result use Result, done, impossible, undefined`
  after:  `<removed line>`
- before: `from RattleStack.StackMachine use ActiveFrame, Ends, FairB, IsMove, Keep_B, Live, NoStackAbort, NoStackFault, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, calls_fault, chooses, halts, halted, live, no_none_some, reserves, returns, root_calls_guard, stack_fault, stutter, table_exhausts, step_kind, step_head, head_frame`
  after:  `from RattleStack.StackMachine use ActiveFrame, Ends, FairB, IsMove, Live, NoStackAbort, NoStackFault, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, actual, calls, calls_fault, chooses, halts, halted, live, no_none_some, reserves, returns, stack_fault, stutter, table_exhausts`
- before: `from RattleStack.Toy {𝓁} use K_toy, ToyId, ToyCode, call_tree, callee_of, frame, start_thread_eq, ret0, ret0v, u8c`
  after:  `from RattleStack.Toy {𝓁} use K_toy, ToyId, callee_of, frame, start_thread_eq, ret0, ret0v, u8c`
- before: `from RattleStack.InToyFix {𝓁} use CodeAdm, InToyR, ToyCodeA, ToyCodeW, enter_agreement, enter_code_toy, leafInToy, leafInToyTables, leafProgramT, leafResProof, leaf_wrap_false_code, ta_call, ta_choose0, ta_choose1, ta_frame, ta_ret, ta_tables, wrap_res`
  after:  `from RattleStack.InToyFix {𝓁} use CodeAdm, InToyR, ToyCodeA, enter_agreement, leafInToy, leafInToyTables, leafProgramT, leafResProof, ta_call, ta_choose0, ta_choose1, ta_frame, ta_ret, ta_tables, wrap_res`
- before: `from std.Bool use Bool, cond, false, not, true, ◌&&◌, ◌||◌`
  after:  `from std.Bool use Bool, false, true`
- before: `from std.Option use Option, none, some, some_inj`
  after:  `from std.Option use Option, none, some`

#### `logic/stack/src/PortR2.antt` — 89 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌`
- before: `from RattleDenotation.Operations use Builtin, BuiltinAnswer, Call, Invocation, Op, Request, RequestAnswer, Room, abort, await_reply, call, end_of_scope, find_thread_local, for_frame, for_scope, for_tables, on_memory, on_world, plain, reserve, spawn, system_call`
  after:  `from RattleDenotation.Operations use Builtin, BuiltinAnswer, Call, Invocation, Op, Request, RequestAnswer, Room, abort, call, end_of_scope, for_frame, for_scope, for_tables, on_memory, on_world, plain, reserve, spawn, system_call`
- before: `from RattleDenotation.Platform use Event, OpenCall`
  after:  `from RattleDenotation.Platform use Event`
- before: `from RattleIntegers.Integer use ℤ, pos`
  after:  `from RattleIntegers.Integer use ℤ`
- before: `from RattleLanguage.MemoryOp use MemoryOp, allocate_stack`
  after:  `from RattleLanguage.MemoryOp use MemoryOp`
- before: `from RattleLanguage.Syntax use AbortKind, Function, FunctionId, Ty, heap_overflow, stack_overflow, table_overflow, type_overflow, u8, user_abort`
  after:  `from RattleLanguage.Syntax use AbortKind, Function, FunctionId, heap_overflow, stack_overflow, table_overflow, type_overflow, user_abort`
- before: `from RattleLanguage.Types use Concrete, scalar`
  after:  `from RattleLanguage.Types use Concrete`
- before: `from RattleLanguage.Value use BlockId, Callee, Value, int`
  after:  `from RattleLanguage.Value use Callee, Value`
- before: `from RattleMachine.Fairness use HasTurn, IsFair, MayHang, Run, in_calls, is_runnable, mover`
  after:  `from RattleMachine.Fairness use IsFair, MayHang, Run, in_calls, is_runnable, mover`
- before: `from RattleMachine.Machine use Outcome, State, Step, StepBy, aborted, awaken, ending, faulted, halted, has_ended, has_returned, is_asleep, is_blocked, returned, runs_out, running, start, stopped`
  after:  `from RattleMachine.Machine use Outcome, State, Step, StepBy, aborted, faulted, halted, has_ended, has_returned, is_asleep, is_blocked, runs_out, running, start`
- before: `from RattleMachine.World use RequestChoice, Sleeper, World, perform, start_call`
  after:  `from RattleMachine.World use Sleeper, World`
- before: `from RattleMemory.Memory use Block, BlockKind, Memory, ThreadId, thread_local`
  after:  `from RattleMemory.Memory use Memory, ThreadId`
- before: `from RattleStack.InToyFix {0} use InToyR, ToyCodeA, ToyCodeW, enter_agreement, leafInToy, leafInToyTables, leafProgramT, leafResProof, ta_call, ta_choose0, ta_choose1, ta_frame, ta_ret, ta_tables`
  after:  `from RattleStack.InToyFix {0} use InToyR, ToyCodeA, enter_agreement, ta_call, ta_choose0, ta_choose1, ta_frame, ta_ret, ta_tables`
- before: `from RattleStack.PortR {0} use HasResR, Keep_BR, LiveMatchR, MatchStateR, PortNilArgs, ResCtxR, ResMatchR, RequiresToyR, call_args, call_callee, call_result, chooseN, has_res, has_res_HasRes_R, has_res_R, init_match, invocation_argumentsR, leafInvR, leafRequiresR, lmr, node_op, opN, port_leafBody, port_zero_w, rcr_cons, rcr_nil, retN, rmr_call, rmr_choose, rmr_reserve, rmr_ret, stepB_match, sum_builtin, sum_invocation, sum_tag, toyA_root, toyA_root_call, toyA_root_choose, toyA_root_eq, toyA_root_reserve, toyA_root_ret, wrapR, wrap_codeA`
  after:  `from RattleStack.PortR {0} use HasResR, Keep_BR, MatchStateR, PortNilArgs, ResCtxR, ResMatchR, RequiresToyR, call_callee, chooseN, has_res, has_res_HasRes_R, init_match, leafInvR, leafRequiresR, lmr, node_op, port_leafBody, retN, rmr_call, rmr_choose, rmr_reserve, rmr_ret, stepB_match, sum_invocation, toyA_root, toyA_root_call, toyA_root_choose, toyA_root_eq, toyA_root_reserve, toyA_root_ret, wrapR, wrap_codeA`
- before: `from RattleStack.ConcreteT1 use NilArgsC, leafBodyC, leafEnvLedger, leafErun, leafExec, leafFairNonKilled, leafHandshakeOk, leafHypR_from, leafInToyC, leafInput, leafRequires, leafRequiresToy, leafResProofNil, leafRun, leafRunOf, leafRuns, leafSequential, leafSide, leafStarts, leafTableAgree, leafTotal, leafWitness`
  after:  `from RattleStack.ConcreteT1 use leafEnvLedger, leafErun, leafExec, leafFairNonKilled, leafHandshakeOk, leafInToyC, leafInput, leafRequires, leafResProofNil, leafRun, leafRunOf, leafSequential, leafSide, leafStarts, leafTableAgree, leafTotal, leafWitness`
- before: `from RattleStack.Replay use CallFits, CallFitsRun, CallFitsState, EndsE, FairBE, FairMIR, FramesMirror, FramesMirrorState, IsMoveE, IsPauseStep, Keep_BE, MIRRun, NoSpawnStep, NotStackExhaustStep, OldBy, OldMIRStep, OldStepBE, OldStepE, ReplayResult, RunBE, Runs_BE, StackStepE, StepBE, actualE, calls_platform, cleans_up, exhausts_any, misuses_platform, old, performs, replay_step, replay_step_old, starts_frames_mirror, state_live, stutterE, violates, wakes_up`
  after:  `from RattleStack.Replay use CallFitsState, FairBE, FairMIR, FramesMirrorState, IsMoveE, IsPauseStep, MIRRun, NoSpawnStep, NotStackExhaustStep, OldMIRStep, OldStepBE, ReplayResult, RunBE, Runs_BE, StackStepE, StepBE, actualE, replay_step, replay_step_old, starts_frames_mirror, state_live, stutterE`
- before: `from RattleStack.ResJudge {0} use CodeTable, Res, ResProof, ResRow, d_call, d_choose, d_reserve, d_ret`
  after:  `from RattleStack.ResJudge {0} use CodeTable, Res, ResProof, ResRow, d_ret`
- before: `from RattleStack.StackMachine use ActiveFrame, Ends, FairB, IsMove, Keep_B, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, calls_fault, chooses, erase, frame_sum, halted, live, no_none_some, node_shape, reserves, returns, stack_fault, stack_new, stutter, table_exhausts, thread_node, used_eq`
  after:  `from RattleStack.StackMachine use ActiveFrame, Ends, Live, NoStackAbort, NoStackFault, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, erase, halted, live, no_none_some, node_shape, stack_fault, thread_node`
- before: `from RattleStack.Theorem1Closed {0} use EndsAsK_E, EndsTotalE, NoStackAbortBE, NoStackFaultBE, old_is_move, old_runB, old_runs_B, old_to_stepB`
  after:  `from RattleStack.Theorem1Closed {0} use EndsAsK_E, EndsTotalE, NoStackAbortBE, NoStackFaultBE, old_runB, old_runs_B, old_to_stepB`
- before: `from RattleStack.Toy {0} use K_toy, ToyCode, ToyId, call_tree, callee_of, frame, loop_step, ret0, ret0v, start_thread_eq, toy_w, u8c`
  after:  `from RattleStack.Toy {0} use K_toy, ToyId, callee_of, ret0, ret0v, start_thread_eq, toy_w, u8c`
- before: `from RattleTrees.Node use Arity, Choice, Node, choose, fault, fin, op, ret, ω, ◌⊕◌`
  after:  `from RattleTrees.Node use Arity, Choice, Node, choose, op, ret, ◌⊕◌`
- before: `from std.List use List, [], ◌++◌, ◌∷◌`
  after:  `from std.List use List, [], ◌∷◌`
- before: `from std.Logic use Lift, inl, inr, ◌⊎◌`
  after:  `from std.Logic use inl, inr, ◌⊎◌`
- before: `from native.List use get_elem?, length, set`
  after:  `from native.List use get_elem?, set`
- before: `from native.Nat use suc_inj`
  after:  `<removed line>`

#### `logic/stack/src/Replay.antt` — 17 removed

- before: `from RattleMachine.Machine use Outcome, State, Step, StepBy, aborted, awaken, ending, faulted, halted, is_asleep, returned, runs_out, running, start, stopped`
  after:  `from RattleMachine.Machine use Outcome, State, Step, StepBy, aborted, awaken, ending, faulted, halted, is_asleep, runs_out, running, start, stopped`
- before: `from RattleStack.StackMachine use ActiveFrame, Ends, FairB, Keep_B, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, erase, frame_sum, halted, live, stack_fault, stack_new, used_eq`
  after:  `from RattleStack.StackMachine use ActiveFrame, Live, RequiresToy, StackState, StackStep, StackThread, Starts_B, erase, frame_sum, halted, live, stack_fault, stack_new`
- before: `from RattleTrees.Node use Arity, Choice, Node, choose, fault, op, ret, ◌⊕◌`
  after:  `from RattleTrees.Node use choose, op, ret, ◌⊕◌`
- before: `from std.Bool use Bool, cond, false, not, true`
  after:  `from std.Bool use Bool, cond, false, true`
- before: `from std.List use List, [], ◌++◌, ◌∷◌`
  after:  `from std.List use List, [], ◌∷◌`
- before: `from std.Logic use Lift, inl, inr`
  after:  `from std.Logic use inl, inr`

#### `logic/stack/src/ResJudge.antt` — 13 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use ℕ, ◌≤◌, ◌-◌`
- before: `from RattleAssertions.Assertion {𝓁} use Assertion, Resources, upd, ◌∗◌, ◌⊢◌`
  after:  `from RattleAssertions.Assertion {𝓁} use Resources, upd, ◌∗◌, ◌⊢◌`
- before: `from RattleDenotation.Operations use Call, Invocation, Op, Room, call, reserve`
  after:  `from RattleDenotation.Operations use Call, Op, Room, call, reserve`
- before: `from RattleDenotation.Program use Program`
  after:  `<removed line>`
- before: `from RattleTrees.Node use Arity, Choice, choose, op, ret, ◌⊕◌`
  after:  `from RattleTrees.Node use Arity, Choice, choose, op, ◌⊕◌`
- before: `from std.Bool use Bool, false, true`
  after:  `<removed line>`
- before: `from std.List use List, []`
  after:  `from std.List use List`
- before: `from std.Path use ◌≡◌`
  after:  `<removed line>`

#### `logic/stack/src/ResK.antt` — 32 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌-◌`
- before: `from RattleDenotation.Operations use Builtin, Call, Invocation, Op, Room, call, for_frame, reserve`
  after:  `from RattleDenotation.Operations use Call, Invocation, Op, call, for_frame, reserve`
- before: `from RattleLanguage.Syntax use AbortKind, FunctionId, Ty, heap_overflow, stack_overflow, table_overflow, type_overflow, u8, user_abort`
  after:  `from RattleLanguage.Syntax use AbortKind, FunctionId, heap_overflow, stack_overflow, table_overflow, type_overflow, user_abort`
- before: `from RattleLanguage.Types use Concrete, scalar`
  after:  `<removed line>`
- before: `from RattleLanguage.Value use Callee, Value`
  after:  `from RattleLanguage.Value use Value`
- before: `from RattleMachine.Machine use Outcome, State, aborted, ending, faulted, halted, returned, running, start, stopped`
  after:  `from RattleMachine.Machine use Outcome, aborted, ending, faulted, returned, stopped`
- before: `from RattleMachine.Thread use Caller, Computation, Thread, at_node, new_thread`
  after:  `from RattleMachine.Thread use Caller, at_node`
- before: `from RattleMachine.World use World`
  after:  `<removed line>`
- before: `from RattleStack.InToyFix {𝓁} use InToyR, CodeAdm, leafInToy, leafResProof, leaf_enter_nil`
  after:  `from RattleStack.InToyFix {𝓁} use InToyR, leafInToy, leafResProof, leaf_enter_nil`
- before: `from RattleStack.L2SimInhabit {𝓁} use inv0, st0, worldEmpty`
  after:  `from RattleStack.L2SimInhabit {𝓁} use st0, worldEmpty`
- before: `from RattleStack.PortR {𝓁} use PortNilArgs, port_zero_w, port_leafBody, leafInvR, leafRequiresR, Keep_BR, HasResR, RequiresToyR, ResMatchR, rmr_ret, rmr_reserve, rmr_choose, rmr_call, LiveMatchR, lmr, ToyStateR, run_toy, keep_no_faults, starts_toy, ends_exists_toy2`
  after:  `from RattleStack.PortR {𝓁} use PortNilArgs, port_zero_w, port_leafBody, leafInvR, leafRequiresR, Keep_BR, HasResR, RequiresToyR, rmr_ret, rmr_reserve, rmr_choose, rmr_call, LiveMatchR, lmr, ToyStateR, run_toy, keep_no_faults, starts_toy, ends_exists_toy2`
- before: `from RattleStack.ResJudge {𝓁} use CodeTable, Res, ResProof, ResRow`
  after:  `from RattleStack.ResJudge {𝓁} use CodeTable, ResProof`
- before: `from RattleStack.StackMachine use ActiveFrame, Ends, FairB, IsMove, Keep_B, Live, NoStackAbort, NoStackFault, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, actual, calls, calls_fault, chooses, halts, halted, live, no_none_some, reserves, returns, stack_fault, stutter, table_exhausts`
  after:  `from RattleStack.StackMachine use Ends, FairB, IsMove, Live, NoStackAbort, NoStackFault, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, actual, calls, calls_fault, chooses, halts, live, no_none_some, reserves, returns, stack_fault, stutter, table_exhausts`
- before: `from RattleStack.Toy {𝓁} use K_toy, ToyId, callee_of, ret0, ret0v, u8c`
  after:  `from RattleStack.Toy {𝓁} use K_toy, callee_of, ret0, ret0v, u8c`
- before: `from RattleTrees.Node use Node, op, ret, ◌⊕◌`
  after:  `from RattleTrees.Node use op, ret, ◌⊕◌`
- before: `from RattleTrees.Tree use Tree, node, pure, root`
  after:  `from RattleTrees.Tree use pure, root`
- before: `from std.Bool use Bool, false, true`
  after:  `from std.Bool use false`
- before: `from std.Logic use inl, inr, ◌⊎◌, ∥∥₁_elim`
  after:  `from std.Logic use inl, ∥∥₁_elim`

#### `logic/stack/src/ResKModel.antt` — 13 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use ℕ`
- before: `from RattleAssertions.Assertion {0} use Resources`
  after:  `<removed line>`
- before: `from RattleAssertions.Ghost {0} use Table`
  after:  `<removed line>`
- before: `from RattleGuarantees.Guarantee use Claim, MayEndAs, Assumptions, usual_assumptions`
  after:  `from RattleGuarantees.Guarantee use Claim, usual_assumptions`
- before: `from RattleStack.P03Concrete use OneU8, puBody, puProgram, pu_zero_w, puInToy, pu_keep_R, puHasRes`
  after:  `from RattleStack.P03Concrete use OneU8, puBody, puProgram, pu_zero_w, pu_keep_R, puHasRes`
- before: `from RattleStack.ResK {0} use KZeroOK, has_res_K, HasResR_K, has_res_HasRes_K, k_toy_KZeroOK, resproof_ignore_K`
  after:  `from RattleStack.ResK {0} use KZeroOK, has_res_K, has_res_HasRes_K, k_toy_KZeroOK, resproof_ignore_K`
- before: `from std.Path use refl, ◌≡◌`
  after:  `from std.Path use ◌≡◌`

#### `logic/stack/src/StackMachine.antt` — 15 removed

- before: `from Prim.Native.String use String`
  after:  `<removed line>`
- before: `from RattleDenotation.Operations use Call, Invocation, Op, Room, call, reserve, for_frame, for_scope, for_tables`
  after:  `from RattleDenotation.Operations use Call, Invocation, Op, Room, call, reserve`
- before: `from RattleMachine.Machine use Outcome, State, Step, StepBy, aborted, ending, halted, is_asleep, returned, runs_out, running, start, trace_of`
  after:  `from RattleMachine.Machine use Outcome, State, Step, StepBy, aborted, ending, halted, is_asleep, runs_out, running, start`
- before: `from RattleMemory.Memory use ThreadId`
  after:  `<removed line>`
- before: `from RattleTrees.Tree use Tree, pure, root`
  after:  `from RattleTrees.Tree use Tree, root`
- before: `from std.Bool use Bool, cond, false, not, true, ◌&&◌, ◌||◌`
  after:  `from std.Bool use false`
- before: `from std.Logic use Lift, inl, inr, ◌⊎◌`
  after:  `from std.Logic use inl, inr, ◌⊎◌`

#### `logic/stack/src/TableWitness.antt` — 59 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌-◌`
- before: `from RattleDenotation.Expressions use nonzero_addresses`
  after:  `<removed line>`
- before: `from RattleDenotation.Operations use Builtin, Call, Invocation, Op, Room, call, for_frame, for_tables, reserve`
  after:  `from RattleDenotation.Operations use call, for_frame, for_tables, reserve`
- before: `from RattleDenotation.Program use Program, enter`
  after:  `from RattleDenotation.Program use enter`
- before: `from RattleGuarantees.Guarantee use Claim, MayEndAs, Assumptions`
  after:  `from RattleGuarantees.Guarantee use Claim, MayEndAs`
- before: `from RattleIntegers.Integer use pos`
  after:  `<removed line>`
- before: `from RattleLanguage.Syntax use AbortKind, FunctionId, Ty, heap_overflow, stack_overflow, table_overflow, type_overflow, u8, user_abort`
  after:  `from RattleLanguage.Syntax use AbortKind, heap_overflow, stack_overflow, table_overflow, type_overflow, user_abort`
- before: `from RattleLanguage.Target use Target, address_space, x86_64`
  after:  `from RattleLanguage.Target use address_space, x86_64`
- before: `from RattleLanguage.Types use Concrete, scalar`
  after:  `<removed line>`
- before: `from RattleLanguage.Value use Callee, Value, int`
  after:  `<removed line>`
- before: `from RattleMachine.Machine use Outcome, aborted, ending, halted, is_asleep, returned, runs_out`
  after:  `from RattleMachine.Machine use Outcome, aborted`
- before: `from RattleMachine.Thread use Caller, Computation, Thread, ThreadStep, at_node, new_thread`
  after:  `from RattleMachine.Thread use at_node`
- before: `from RattleMachine.World use World`
  after:  `<removed line>`
- before: `from RattleStack.InToyFix {0} use InToyR, leafInToyTables, leafProgramT, leaf_enter_tables`
  after:  `from RattleStack.InToyFix {0} use leafProgramT, leaf_enter_tables`
- before: `from RattleStack.PortR {0} use PortNilArgs, tablesLayerR, port_zero_w, leafInvR`
  after:  `from RattleStack.PortR {0} use tablesLayerR, port_zero_w`
- before: `from RattleStack.StackMachine use Ends, FairB, IsMove, Live, NoStackAbort, NoStackFault, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, actual, calls, chooses, halts, halted, live, no_none_some, reserves, returns, stack_fault, stack_new, stutter, table_exhausts, used_eq`
  after:  `from RattleStack.StackMachine use Ends, FairB, IsMove, Live, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, actual, calls, live, reserves, stutter, table_exhausts`
- before: `from RattleStack.Toy {0} use K_toy, callee_of, frame, ret0, ret0v, u8c`
  after:  `from RattleStack.Toy {0} use callee_of, ret0, u8c`
- before: `from RattleTrees.Node use Node, op, ret`
  after:  `from RattleTrees.Node use op`
- before: `from RattleTrees.Tree use Tree, pure, node, root`
  after:  `from RattleTrees.Tree use pure, root`
- before: `from std.Bool use Bool, false, true`
  after:  `<removed line>`
- before: `from std.Logic use inl, inr, ◌⊎◌`
  after:  `from std.Logic use inl`
- before: `from std.Option use Option, none, some`
  after:  `<removed line>`

#### `logic/stack/src/Term.antt` — 45 removed

- before: `from RattleDenotation.Operations use Call, Invocation, Op, Room, call, for_frame, reserve, for_tables`
  after:  `from RattleDenotation.Operations use Call, Invocation, Op, Room, call, for_frame, reserve`
- before: `from RattleDenotation.Platform use Event, calls_in`
  after:  `from RattleDenotation.Platform use Event`
- before: `from RattleLanguage.Syntax use AbortKind, FunctionId, Ty, heap_overflow, stack_overflow, table_overflow, type_overflow, u8, user_abort`
  after:  `from RattleLanguage.Syntax use AbortKind, FunctionId, heap_overflow, stack_overflow, table_overflow, type_overflow, u8, user_abort`
- before: `from RattleLanguage.Types use Concrete, scalar`
  after:  `from RattleLanguage.Types use Concrete`
- before: `from RattleLanguage.Value use Callee, Value, int`
  after:  `from RattleLanguage.Value use Callee, Value`
- before: `from RattleMachine.Machine use Outcome, State, aborted, ending, faulted, halted, returned, running, start, stopped`
  after:  `from RattleMachine.Machine use Outcome, aborted, ending, faulted, halted, returned, stopped`
- before: `from RattleMachine.Thread use Caller, Computation, Thread, at_node, new_thread`
  after:  `from RattleMachine.Thread use Caller, Thread, at_node, new_thread`
- before: `from RattleMemory.Memory use Memory`
  after:  `<removed line>`
- before: `from RattleMemory.Result use Result, done, impossible, undefined`
  after:  `<removed line>`
- before: `from RattleStack.ResJudge {𝓁} use CodeTable, Res, ResProof, ResRow, d_call, d_choose, d_reserve, d_ret`
  after:  `from RattleStack.ResJudge {𝓁} use CodeTable, ResProof`
- before: `from RattleStack.StackMachine use ActiveFrame, Ends, FairB, IsMove, Keep_B, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, calls_fault, chooses, halts, halted, live, no_none_some, reserves, returns, root_calls_guard, stack_fault, stutter, table_exhausts, root_step_calls, root_step_head, step_kind, step_head, head_frame`
  after:  `from RattleStack.StackMachine use ActiveFrame, Ends, FairB, IsMove, Live, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, calls_fault, chooses, halts, halted, live, no_none_some, reserves, returns, stack_fault, stutter, table_exhausts, root_step_calls, root_step_head, step_kind, step_head, head_frame`
- before: `from RattleStack.Toy use ToyId, ResMatch, rm_ret, rm_reserve, rm_choose, rm_call, ResCtx, rc_nil, rc_cons, LiveMatch, lm, MatchState, init_match, root_lm, starts_match, stepB_match_enter, run_match_enter, resmatch_of_res, start_thread_eq, InToy, toy_w, K_toy, codeP0, codeP1, codeP2, codeP3, P0, P1, P2, P3, P2_universal, ret0v, u8c, ret0, call_tree, frame, callee_of, loop1, loop2, loop3, p3_at, p3_next`
  after:  `from RattleStack.Toy use rm_ret, rm_reserve, rm_choose, rm_call, LiveMatch, lm, start_thread_eq, InToy, toy_w, K_toy, codeP0, codeP1, codeP2, codeP3, P0, P1, P3, P2_universal, ret0v, u8c, ret0, call_tree, callee_of, loop1, loop2, loop3, p3_at, p3_next`
- before: `from RattleTrees.Node use Arity, Choice, Node, choose, fault, fin, op, ret, ω, ◌⊕◌`
  after:  `from RattleTrees.Node use Arity, Choice, choose, fin, op, ret, ◌⊕◌`
- before: `from std.Bool use Bool, cond, false, not, true`
  after:  `<removed line>`

#### `logic/stack/src/Theorem1.antt` — 10 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌≤◌, ◌<◌, ◌+◌, ◌-◌`
  after:  `from Prim.Native.Nat use zero, ℕ, ◌<◌`
- before: `from RattleDenotation.Operations use Call, Invocation, call`
  after:  `from RattleDenotation.Operations use Invocation`
- before: `from RattleLanguage.Value use Value`
  after:  `<removed line>`
- before: `from RattleStack.ResJudge {𝓁} use CodeTable, ResProof, ResRow`
  after:  `from RattleStack.ResJudge {𝓁} use CodeTable, ResProof`
- before: `from std.Option use Option, none, some`
  after:  `from std.Option use some`

#### `logic/stack/src/Theorem1Closed.antt` — 26 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use ℕ`
- before: `from Prim.Native.String use String`
  after:  `<removed line>`
- before: `from RattleDenotation.Operations use Invocation, call, for_frame`
  after:  `from RattleDenotation.Operations use Invocation`
- before: `from RattleLanguage.Syntax use AbortKind, FunctionId, heap_overflow, stack_overflow, table_overflow, type_overflow, user_abort`
  after:  `from RattleLanguage.Syntax use FunctionId, stack_overflow`
- before: `from RattleStack.Replay use CallFitsRun, EndsE, FairBE, FairMIR, IsMoveE, Keep_BE, MIRRun, NoSpawnStep, NotStackExhaustStep, OldStepBE, OldStepE, RunBE, Runs_BE, StepBE, StackStepE, actualE, calls_platform, cleans_up, exhausts_any, misuses_platform, old, performs, replay_run, stutterE, violates, wakes_up`
  after:  `from RattleStack.Replay use CallFitsRun, EndsE, FairMIR, IsMoveE, Keep_BE, MIRRun, NoSpawnStep, NotStackExhaustStep, OldStepBE, RunBE, Runs_BE, StepBE, actualE, calls_platform, cleans_up, exhausts_any, misuses_platform, old, performs, replay_run, stutterE, violates, wakes_up`
- before: `from RattleStack.StackMachine use Ends, FairB, IsMove, Keep_B, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackThread, Starts_B, StepB, ToyArgs, actual, halted, live, stack_fault, stutter`
  after:  `from RattleStack.StackMachine use FairB, IsMove, Keep_B, RequiresToy, RunB, Runs_B, StackState, StackThread, Starts_B, StepB, ToyArgs, actual, halted, live, stack_fault, stutter`
- before: `from RattleStack.Theorem1 use theorem1_restricted`
  after:  `<removed line>`
- before: `from RattleStack.Toy {𝓁} use HasRes, InToy, K_toy, toy_w`
  after:  `from RattleStack.Toy {𝓁} use HasRes, InToy, K_toy`
- before: `from std.Option use Option, some`
  after:  `from std.Option use some`
- before: `from std.Path use ◌≡◌, sym, subst, ◌∙◌`
  after:  `from std.Path use ◌≡◌`

#### `logic/stack/src/Theorem1L3.antt` — 27 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use zero, ℕ, ◌≤◌`
- before: `from RattleDenotation.Operations use Invocation, call`
  after:  `<removed line>`
- before: `from RattleGuarantees.Guarantee use Claim, Assumptions, MayEndAs`
  after:  `from RattleGuarantees.Guarantee use Claim, Assumptions`
- before: `from RattleLanguage.Syntax use FunctionId, stack_overflow`
  after:  `from RattleLanguage.Syntax use FunctionId`
- before: `from RattleMachine.Machine use Outcome, aborted`
  after:  `<removed line>`
- before: `from RattleStack.ResJudge {0} use CodeTable, ResProof`
  after:  `from RattleStack.ResJudge {0} use CodeTable`
- before: `from RattleStack.StackMachine use Keep_B, RequiresToy, RunB, Runs_B, ToyArgs`
  after:  `<removed line>`
- before: `from RattleStack.Toy {0} use HasRes, InToy, K_toy, toy_w`
  after:  `from RattleStack.Toy {0} use K_toy`
- before: `from RattleStack.Theorem1 use Explains, ExecRun, L2Model, L3Model, L3Witness, T1Conclusion, T1Guarantee, T1Hyp, T1Hyp_close, T1Hyp_toy, Theorem1Statement, theorem1_restricted, theorem1_restricted_closed`
  after:  `from RattleStack.Theorem1 use ExecRun, L3Model, T1Conclusion, T1Hyp, T1Hyp_toy, theorem1_restricted, theorem1_restricted_closed`
- before: `from std.Option use none, some`
  after:  `from std.Option use some`
- before: `from std.Path use ◌≡◌, sym, subst, ◌∙◌`
  after:  `from std.Path use ◌≡◌, sym, subst`

#### `logic/stack/src/Toy.antt` — 4 removed

- before: `from RattleMachine.Machine use Outcome, State, aborted, ending, faulted, halted, is_asleep, returned, running, start, stopped`
  after:  `from RattleMachine.Machine use Outcome, State, aborted, ending, faulted, halted, returned, running, start, stopped`
- before: `from RattleStack.StackMachine use ActiveFrame, Keep_B, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, calls_fault, chooses, halts, halted, live, no_none_some, reserves, returns, root_calls_guard, stack_fault, stutter, table_exhausts`
  after:  `from RattleStack.StackMachine use ActiveFrame, Keep_B, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, calls_fault, chooses, halts, halted, live, no_none_some, reserves, returns, root_calls_guard, stack_fault, stutter, table_exhausts`
- before: `from std.Bool use Bool, false, true`
  after:  `from std.Bool use false`

#### `logic/stack/src/ToyProgram.antt` — 25 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌`
- before: `from native.Nat use lt_of_not-le`
  after:  `<removed line>`
- before: `from native.Decide use dec_le`
  after:  `<removed line>`
- before: `from RattleDenotation.Operations use Builtin, Call, Invocation, Op, Room, abort, call, end_of_scope, for_frame, for_scope, for_tables, reserve`
  after:  `from RattleDenotation.Operations use Builtin, Call, Invocation, Op, call, end_of_scope, for_frame, for_scope, for_tables, reserve`
- before: `from RattleLanguage.Syntax use AbortKind, Body, Function, FunctionId, Generics, Statement, Static, StaticId, Ty, constant, return, seq, skip, type_overflow, u8`
  after:  `from RattleLanguage.Syntax use Function, Ty, constant, return, seq, skip, type_overflow, u8`
- before: `from RattleLanguage.Limits use CompilationConfig`
  after:  `<removed line>`
- before: `from RattleLanguage.Target use Target, x86_64`
  after:  `from RattleLanguage.Target use x86_64`
- before: `from RattleStack.Toy {𝓁} use InToy, ToyCode, ToyId, callee_of, codeP0, codeP1, codeP2, codeP3, frame, ret0, ret0v, u8c, tc_call, tc_choose0, tc_choose1, tc_frame, tc_ret`
  after:  `from RattleStack.Toy {𝓁} use InToy, ToyCode, callee_of, frame, ret0, ret0v, u8c, tc_call, tc_choose0, tc_choose1, tc_frame, tc_ret`
- before: `from RattleTrees.Tree use Tree, generate, grow_bind, node, pure, root, ◌>>=◌`
  after:  `from RattleTrees.Tree use Tree, generate, grow_bind, node, root, ◌>>=◌`
- before: `from native.List use get_elem?, length`
  after:  `from native.List use length`
- before: `from std.Bool use Bool, cond, false, not, true, ◌&&◌`
  after:  `from std.Bool use Bool, cond, false, true`
- before: `from std.Option use Option, none, some`
  after:  `from std.Option use none, some`

#### `logic/stack/src/Vacuity.antt` — 78 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use suc, zero, ℕ, ◌≤◌, ◌<◌, ◌-◌`
- before: `from Prim.Native.String use String`
  after:  `<removed line>`
- before: `from RattleDenotation.Operations use Builtin, Call, Invocation, Op, Room, abort, call, for_frame, reserve`
  after:  `from RattleDenotation.Operations use Builtin, Call, Invocation, Op, abort, call, for_frame, reserve`
- before: `from RattleDenotation.Platform use Event`
  after:  `<removed line>`
- before: `from RattleDenotation.Denotation use denotation, prologue, reserving`
  after:  `<removed line>`
- before: `from RattleDenotation.Tables use builds_tables`
  after:  `<removed line>`
- before: `from RattleLanguage.Syntax use AbortKind, Function, FunctionId, Ty, heap_overflow, stack_overflow, table_overflow, type_overflow, u8, user_abort`
  after:  `from RattleLanguage.Syntax use FunctionId, stack_overflow, u8`
- before: `from RattleLanguage.Types use Concrete, scalar`
  after:  `from RattleLanguage.Types use Concrete`
- before: `from RattleMachine.Machine use MayEnd, Outcome, State, aborted, ending, halted, is_asleep, returned, runs_out, start`
  after:  `from RattleMachine.Machine use aborted, halted, returned, runs_out`
- before: `from RattleMachine.Statics use Placement, initial_memory`
  after:  `from RattleMachine.Statics use Placement`
- before: `from RattleMachine.Thread use Caller, Computation, Thread, at_node, new_thread`
  after:  `from RattleMachine.Thread use at_node`
- before: `from RattleMemory.Memory use Memory`
  after:  `<removed line>`
- before: `from RattleMemory.Result use done`
  after:  `<removed line>`
- before: `from RattleStack.Check use Cert, In, Instr, ProbeWitness, Valid, add, call_direct, jmp, nop, ret, sub, touch`
  after:  `from RattleStack.Check use Cert, In, Instr, ProbeWitness, Valid, ret, touch`
- before: `from RattleStack.StackMachine use Ends, FairB, IsMove, Keep_B, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls_fault, halted, live, stack_fault, stack_new, stutter`
  after:  `from RattleStack.StackMachine use Ends, FairB, IsMove, Keep_B, Live, NoStackAbort, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls_fault, halted, live, stack_fault, stack_new, stutter`
- before: `from RattleStack.Toy {𝓁} use HasRes, HasResNoFaults, InToy, K_toy, LiveMatch, MatchState, ResCtx, ResMatch, ToyCode, ToyId, callee_of, call_tree, codeP0, codeP1, codeP2, codeP3, frame, lm, rc_nil, resmatch_of_res, ret0, ret0v, rm_ret, tc_frame, tc_ret, toy_w, u8c`
  after:  `from RattleStack.Toy {𝓁} use HasRes, HasResNoFaults, InToy, K_toy, LiveMatch, MatchState, ResCtx, ResMatch, callee_of, frame, lm, rc_nil, ret0, ret0v, rm_ret, toy_w, u8c`
- before: `from RattleStack.ToyProgram {𝓁} use leafCode, leafDecls, leafFunction, leafProgram, leafProgram_functions_zero, intoy_uninhabited`
  after:  `from RattleStack.ToyProgram {𝓁} use leafCode, leafDecls, leafProgram, intoy_uninhabited`
- before: `from RattleStack.InToyFix {𝓁} use InToyR, leafInToy, leaf_enter_nil`
  after:  `from RattleStack.InToyFix {𝓁} use leaf_enter_nil`
- before: `from RattleStack.L2Sim {𝓁} use L2Sim, PhiAgree, ValidNoCallFault`
  after:  `<removed line>`
- before: `from RattleStack.L2SimInhabit use callRun, concreteFlatCallFits, l2simCall, l2simCallBundle, phiAgreeCall, st0, stutterRun, validCall, validNoCallFaultCall, worldEmpty`
  after:  `from RattleStack.L2SimInhabit use stutterRun`
- before: `from RattleStack.Term {𝓁} use FDeriv, FCtx, FuelState, LiveFuel, RootFuel, fc_nil, fd_reserve, fd_ret, lf_ret`
  after:  `from RattleStack.Term {𝓁} use FDeriv, FuelState, LiveFuel, RootFuel, fc_nil, fd_reserve, fd_ret, lf_ret`
- before: `from RattleStack.Theorem1 use ExecRun, T1Conclusion, T1Hyp, T1Hyp_toy, Theorem1Statement`
  after:  `from RattleStack.Theorem1 use ExecRun, T1Conclusion, T1Hyp, T1Hyp_toy`
- before: `from RattleStack.L3 use EnvLedger, Exec, FairNonKilled, Handshake_code, Handshake_ok, Input, IsBuiltFrom_φ, MeetsClaim_φ, NoResidualAbort, PreambleInstr, Requires, ResidualLedger, RunOf, SequentialSubset, Side, TableAgree, ManifestNoResidual, manifest_no_residual_ok, p_claim_stack, p_check_room, p_exit_group, p_record_settings, p_run_main, rs_not_reachable, r15, threshold_A`
  after:  `from RattleStack.L3 use EnvLedger, Exec, FairNonKilled, Handshake_code, Handshake_ok, Input, IsBuiltFrom_φ, Requires, ResidualLedger, Side, TableAgree, ManifestNoResidual, p_claim_stack, p_check_room, p_exit_group, p_record_settings, p_run_main, rs_not_reachable`
- before: `from RattleStack.Replay use FairBE, IsMoveE, Keep_BE, RunBE, Runs_BE, StackStepE, StepBE, actualE, old, stutterE`
  after:  `from RattleStack.Replay use FairBE, IsMoveE, Keep_BE, RunBE, Runs_BE, StackStepE, StepBE, actualE, stutterE`
- before: `from native.Nat use lt_of_not-le, zero-lt-suc`
  after:  `from native.Nat use lt_of_not-le`
- before: `from std.Bool use Bool, false, not, true, ◌&&◌`
  after:  `from std.Bool use false, true`
- before: `from std.Logic use Lift, inl, inr, ◌⊎◌`
  after:  `from std.Logic use inl, inr`

#### `logic/stack/src/Witness.antt` — 14 removed

- before: `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌, ◌-◌`
  after:  `from Prim.Native.Nat use suc, zero, ℕ, ◌+◌, ◌≤◌, ◌<◌`
- before: `from RattleDenotation.Platform use Event`
  after:  `<removed line>`
- before: `from RattleMachine.Machine use Outcome, State, aborted, ending, faulted, halted, is_asleep, running, start`
  after:  `from RattleMachine.Machine use State, aborted, faulted, halted, is_asleep, running, start`
- before: `from RattleMachine.Statics use Placement, initial_memory`
  after:  `from RattleMachine.Statics use initial_memory`
- before: `from RattleStack.StackMachine use ActiveFrame, FairB, IsMove, Keep_B, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, calls_fault, halts, live, no_none_some, reserves, stack_fault, step_kind, stutter`
  after:  `from RattleStack.StackMachine use FairB, IsMove, Keep_B, Live, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, StackState, StackStep, StackThread, Starts_B, StepB, ToyArgs, actual, calls, calls_fault, halts, live, no_none_some, stack_fault, stutter`
- before: `from RattleStack.Toy {𝓁} use InToy, K_toy, ToyCode, ToyId, frame, node_tag, res_root, res_root_eq, ret0, tc_frame, tc_ret, toy_w`
  after:  `from RattleStack.Toy {𝓁} use ToyCode, ToyId, frame, node_tag, res_root, res_root_eq, ret0, tc_frame, tc_ret, toy_w`
- before: `from RattleTrees.Node use Node, choose, fin, op, ret, ◌⊕◌`
  after:  `from RattleTrees.Node use Node, op, ◌⊕◌`
- before: `from std.Logic use inl, inr`
  after:  `from std.Logic use inl`
