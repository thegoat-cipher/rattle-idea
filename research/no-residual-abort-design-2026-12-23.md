# `NoResidualAbort(K,p)` — formal definition, residual-channel ledger, and Theorem-1 wording

Status: design/research document only, 2026-12-23. Grounded against the Rattle tree at
commit `3237c14` (`D:\rq1-work\rattle-src\rattle`, the `rattle/` subtree with prefix
stripped). Source paths below are relative to that tree, as in the other memos. Everything
marked **[proposed]** is new and not in the tree; **[check]** marks points not settled by
this pass. Nothing here is proved or mechanized, and no existing document is edited.

Inputs: `README.md` (scope table, Theorem 1 shape), `design-decisions.md` D1,
`proof-obligations.md` §1, §5 (E23), §8, `first-actions.md` §1, `m1-status.md`,
`m1-killgate.md` §1–§3, `STACK-BOUNDED.md`, `evaluation-plan.md` §2 and §11,
`audit/m1-library-audit-2026-12-22.md`, `research/reviewer-audit-2026-12-22.md` (R2-07),
`research/evaluation-expansion-2026-12-22.md` (E2', residual classes),
`research/rattle-source-verification-2026-12-22.md` (§d new sites, D1–D17, W5).

---

## 0. Result on one screen

**Semantic predicate (used by Theorem 1; `Type 0`, definitional).**

```antt
-- `Admits p inv` : `inv` is a start invocation of `p` for an input admitted by `requires(p)`
--   (real side: `main_call main` with arguments from `x ⊨ requires(p)`; toy: `RequiresToy inv`).

abbrev AbortEnds (p : Program) (inv : Invocation) (k : AbortKind) : Type 0
AbortEnds p inv k = (tr : List Event) × MayEnd p inv (aborted k) tr

abbrev NoResidualAbort (K : Claim {0, 0}) (p : Program) : Type 0
NoResidualAbort K p =
  (inv : Invocation) → Admits p inv →
      ¬ AbortEnds p inv heap_overflow
    × ¬ AbortEnds p inv table_overflow
    × ¬ AbortEnds p inv type_overflow
    × ((K.may_panic ≡ false) → ¬ AbortEnds p inv user_abort)
```

- `MayEnd` is `Machine.antt:187–189`; `aborted`/`Outcome` is `Machine.antt:39–43`;
  `AbortKind` has exactly five constructors (`Syntax.antt:259–264`) and the four listed
  above are the non-stack ones. `stack_overflow` is deliberately **not** in
  `NoResidualAbort`: RQ1's judgment `⊢_res^w` closes it (`Keep_B`,
  `StackMachine.antt:464–474`; `proof-obligations.md` §1 clause 2).
- `faulted` is not a residual either: `MayEndAs _ faulted _ = Lift ⊥`
  (`Guarantee.antt:72`), so a faulted run cannot satisfy `ensures`.
- `K.may_panic = true` does not by itself fail the predicate: the last conjunct is
  vacuous, and a program that cannot reach `abort user_abort` still satisfies it.

**Syntactic candidate (`Type 0`, checkable on `Program`/denotation trees).**

```antt
-- `Reaches p` : closure of `enter p inv` over admitted invocations and call nodes in the
-- trees (no `spawn` clause: sequential subset, E25). `At t n` : node occurrence in tree `t`.

abbrev BadNode (K : Claim {0, 0}) : Op ⊕ Call → Type 0
BadNode K (abort heap_overflow)  = Unit {0}
BadNode K (abort type_overflow)  = Unit {0}
BadNode K (reserve for_tables)   = Unit {0}
BadNode K (abort user_abort)     = cond (K.may_panic ≡ false) (Unit {0}) ⊥
BadNode K _                      = ⊥

abbrev NoResidualSyntax (K : Claim {0, 0}) (p : Program) : Type 0
NoResidualSyntax K p =
  (inv : Invocation) (t : Tree (Op ⊕ Call) Value) → Reaches p inv t
  → (n : Node (Op ⊕ Call) Value (Tree (Op ⊕ Call) Value)) → At t n → ¬ BadNode K n
```

Then the linking lemma is `[proposed]`:

```text
noResidualSyntax_sound : NoResidualSyntax K p → NoResidualAbort K p
```

Concretely: a residual abort can only be an `ending` at an `abort kind` node or an
`exhausts` at a `reserve for_tables` node (`Machine.antt:53`, `:61`, `:125–127`), and every
node a run reaches is a node of a tree in `Reaches p`. A stronger, purely static
`NoResidualSyntaxStatic K p` (§1.5) is what a build check can populate cheaply.

---

## 1. Formal definition

### 1.1 Objects

- `p : Program` (`RattleDenotation.Program.Program`, the linked program as in
  `Program.antt:73–74`), `K : Claim {0, 0}` (`Guarantee.antt:39–49`), `main : FunctionId`.
- `Admits p inv : Type 0` — the admitted start invocations. It is a parameter of the
  definition so the same predicate serves the real theorem and the toy:
  - real: `inv = call (record { id = main; generic_args = [] }) args (scalar (Ty.int u8))`
    with `args` drawn from an input `x` with `x ⊨ requires(p)` (the same quantifier domain as
    `Side(φ,B,params)` in `proof-obligations.md` §1 (iii));
  - toy: `RequiresToy inv` (`StackMachine.antt:449–453`), i.e. callee id 0, no generic
    arguments, `ToyArgs arguments`, `u8` result.
- `MayEnd program inv outcome trace` (`Machine.antt:187–189`): there are `first : State`
  with `Starts program inv first` and a `Steps` chain from `first` to
  `halted outcome trace`. `Steps` is over `StepBy`, which includes `halted` transitions
  via `ending` (`Machine.antt:51–55`) and `exhausts` (`Machine.antt:125–127`).

Note `MayEnd` quantifies runs, not fair runs (`Fairness.antt` is a separate layer). This is
deliberate: `AbortEnds` is then closed under taking any `Runs_B` member once the toy
decorated run is projected to `Machine` steps (`project_step`/`project_run`,
`StackMachine.antt` §3), so the semantic predicate covers `Runs_B` endings too
(`NoResidualAbort_pull`, below).

### 1.2 Semantic predicate (theorem form)

```antt
abbrev AbortEnds (p : Program) (inv : Invocation) (k : AbortKind) : Type 0
AbortEnds p inv k = (tr : List Event) × MayEnd p inv (aborted k) tr

abbrev NoResidualAbort (K : Claim {0, 0}) (p : Program) : Type 0
NoResidualAbort K p =
  (inv : Invocation) → Admits p inv →
      ¬ AbortEnds p inv heap_overflow
    × ¬ AbortEnds p inv table_overflow
    × ¬ AbortEnds p inv type_overflow
    × ((K.may_panic ≡ false) → ¬ AbortEnds p inv user_abort)
```

Reading of each conjunct, grounded in the machine:

| Conjunct | Why it is exactly this kind's whole channel |
|---|---|
| `¬ AbortEnds p inv heap_overflow` | `runs_out` has no heap site (`Machine.antt:58–64`). `heap_overflow` arrives only through `ending id (at_node (op (inl (abort heap_overflow)) _) _) = some (aborted heap_overflow)` (`Machine.antt:53`). |
| `¬ AbortEnds p inv table_overflow` | The only source is `runs_out (... reserve for_tables) = some table_overflow` (`Machine.antt:61`) followed by the optional `exhausts` step (`Machine.antt:125–127`). `exhausts` is always available when `runs_out` holds, so a reachable `reserve for_tables` node produces a `MayEnd … (aborted table_overflow)`. |
| `¬ AbortEnds p inv type_overflow` | Only through `ending` at an `abort type_overflow` node (`Machine.antt:53`); all denotation sites emit `aborting type_overflow`, i.e. `node (op (inl (abort type_overflow)) absurd)` (`Denotation.antt:46–47`, sites in §2). |
| `K.may_panic ≡ false → ¬ AbortEnds p inv user_abort` | `MayEndAs claim (aborted user_abort) _ = Lift (claim.may_panic ≡ true)` (`Guarantee.antt:68`); `may_panic = false` already makes `user_abort` unable to satisfy `ensures`. The premise is needed only so the clause is not stronger than necessary. |

Equivalent **reachable-repeat** form, useful for mechanization and for the ledger. Define

```antt
abbrev ReachableEnds (p : Program) (k : AbortKind) : Type 0
ReachableEnds p k =
  (inv : Invocation) × Admits p inv × (tr : List Event) × MayEnd p inv (aborted k) tr
```

Then the lemma `[proposed]`, essentially by unfolding:

```text
noResidualAbort_reach :
  NoResidualAbort K p
    ≃  (¬ ReachableEnds p heap_overflow)
     × (¬ ReachableEnds p table_overflow)
     × (¬ ReachableEnds p type_overflow)
     × ((K.may_panic ≡ false) → ¬ ReachableEnds p user_abort)
```

and the **site form**, which is the one an induction over runs uses:

```text
noResidualAbort_sites :
  NoResidualAbort K p
    ⟺ (inv : Invocation) → Admits p inv →
        (every thread state reachable from `Starts p inv _` whose current node is
           `op (inl (abort heap_overflow)) _`  is unreachable)
      × (every reachable thread state has `runs_out thread ≠ some table_overflow`)
      × (every reachable node is not `op (inl (abort type_overflow)) _`)
      × (K.may_panic ≡ false → no reachable node is `op (inl (abort user_abort)) _`)
```

(`runs_out thread ≡ some table_overflow` unfolds to the current node being
`reserve for_tables`, `Machine.antt:61`.) The site form is exactly what `NoResidualSyntax`
discharges from above; `noResidualAbort_sites` is the lemma to mechanize.

**Pull-back to the toy machine.** `Runs_B p w B inv r` runs over `StackState`; its
`halts`/`table_exhausts` steps reproduce `Machine.ending`/`Machine.exhausts`, and erasing
the decoration yields `Machine.Step` (`project_step`). So

```text
NoResidualAbort_pull :
  {p w B inv K} → NoResidualAbort K p → (r : RunB p w B inv) → Runs_B p w B inv r
  → (o : Outcome) → (tr : List Event) → Ends r o tr →
      (o ≠ aborted heap_overflow) × (o ≠ aborted table_overflow)
    × (o ≠ aborted type_overflow)
    × ((K.may_panic ≡ false) → o ≠ aborted user_abort)
```

with the caveat that `Runs_B` must be shown to project to a `MayEnd` run (the toy's
`project_run` provides `ErasedRun`; the fairness/`Machine.Run` packaging is still
`[check]`, `STACK-BOUNDED.md:320`).

**Executable side.** No separate executable predicate is needed. Theorem 1 clause 1
(`Explanation`/`Shows`, `proof-obligations.md` §1) carries endings from `E`'s fair
non-killed runs to MIR `Runs_B` runs; `NoResidualAbort_pull` on the target run then
forbids the residual endings on the executable side under the same hypotheses.

### 1.3 What "reachable" means (tree/denotation form)

For the syntactic predicate, reachability is a closure over **entered denotation trees**,
not over source syntax:

- `enter p inv` (`Denotation.antt` / `Program.antt:33–42`, as in `m1-killgate.md:16`):
  the body tree of `program.functions inv.callee.id` at the concrete generic arguments
  `inv.callee.generic_args` and the argument values `inv.arguments`.
- `Reaches p` is the least relation generated by:
  1. `start`: `Admits p inv → Reaches p inv (enter p inv)`.
  2. `call`: if `Reaches p inv t`, `node (op (inr inv') next)` occurs in `t` at any path
     (through `choose` branches, `op` continuations, `ret` leaves), then
     `Reaches p inv' (enter p inv')`.
- **No `spawn` clause.** A `spawn inv' size` node creates `new_thread inv'`
  (`Machine.antt:135–140`), so a sequential subset excludes it (E25); a `spawn`-free
  program's runs never enter an invocation outside this closure. For a later extension add
  `spawn : At t (node (op (inl (spawn inv' _)) _)) → Reaches p inv' (enter p inv')`; it
  does not introduce a residual abort by itself but widens the reachable set.
- **Monomorphic generic arguments.** `inv.callee.generic_args` is whatever the call site
  supplies. In a closed `Program` the reachable generic argument lists are the finite set
  occurring at reachable call sites (`Syntax.antt:90–101` for `GenericArg`/`Callee`); the
  predicate does **not** quantify over all possible generic instantiations. That matches
  `Denotation.denotation` being indexed by `generic_args` (`Denotation.antt:295–304`) and
  `Tables.builds_tables f` (`Tables.antt:23–24`).
- `At t n` is ordinary subterm occurrence (a `Path` in the tree); it is decidable for
  finite trees and does not require evaluating arguments.

The semantic content: since a run at a live state holds `at_node t callers` where `t` is
obtained by descending from some `enter p inv` through `op`/`choose`/`calls`/`returns`
steps (`Thread.antt:29–47`, `Machine.antt:79–140`), every node of every tree a run can
stand on is in the closure. Conversely, from an occurrence at a path, the machine can
step to it (taking `reserves`/`chooses`/`calls` along the path; `runs_out` steps are
optional, `Machine.antt:125–127`), so occurrence implies a run can stand there. That
two-way correspondence is the `[check]` content of `noResidualSyntax_sound` and mirrors
the `InToy` ↔ `enter` gap recorded in `m1-status.md:235–236`.

### 1.4 `NoResidualSyntax(K,p)`

```antt
data BadNode (K : Claim {0, 0}) : Op ⊕ Call → Type 0 where
  heap    : BadNode K (abort heap_overflow)
  ty      : BadNode K (abort type_overflow)
  tables  : BadNode K (reserve for_tables)
  panic   : (K.may_panic ≡ false) → BadNode K (abort user_abort)

-- every node of t avoids BadNode K
abbrev NoBad (K : Claim {0, 0}) : Tree (Op ⊕ Call) Value → Type 0
-- (structural recursion over Tree/Node, recursing into every continuation/choice)

abbrev NoResidualSyntax (K : Claim {0, 0}) (p : Program) : Type 0
NoResidualSyntax K p =
  (inv : Invocation) (t : Tree (Op ⊕ Call) Value) → Reaches p inv t → NoBad K t
```

Only four node shapes are banned because the machine offers no other source of those
outcomes (§2). A node `abort stack_overflow` is not banned here because `NoResidualAbort`
excludes only non-stack aborts; stack closure is the judgment's job. `abort` at
`user_abort` is banned only when `K.may_panic ≡ false`.

Entry-level `builds_tables` is covered without a separate case: `prologue` wraps every
function in `reserving (builds_tables f) for_tables`, so a generic entry with a reachable
tree contains the `reserve for_tables` node (`Denotation.antt:289–291`,
`Tables.antt:23–24`). `with_witness` and `late_method` likewise appear as
`reserve for_tables` nodes inside the tree (`Denotation.antt:218–223`, `:245–247`).

### 1.5 `NoResidualSyntaxStatic(K,p)` and the soundness chain

`NoResidualSyntax` is a predicate on the denotation tree, which may be as expensive as
evaluating it for all reachable `enter`s. For a build-time ledger, a static sufficient
candidate on the `Program` syntax:

```text
NoResidualSyntaxStatic K p  [proposed]
  (1) every reachable function g (call-graph closure from main) has `builds_tables f ≡ false`
      and no `method … (first ∷ rest)` function reference (`Tables.antt:23–34`);
  (2) no reachable body contains `Statement.abort _` or `Statement.abort` of kinds in
      BadNode K; no `with_witness` (`Syntax.antt:281–282`); no statement that the
      denotation turns into `type_overflow` under (4);
  (3) no reachable body contains `spawn`, `system_call`, `on_world`, `fault`, `unreachable`
      (last two not required for NoResidualAbort but for the ending analysis);
  (4) every type and term occurring in reachable signatures/locals/parameters is laid out:
      `layout_of` is defined and type/term depth ≤ `max_type_depth` (the `type_overflow`
      side conditions `Context.antt:75–77`, `Expressions.antt:122`, `Denotation.antt:195,
      202, 219–223, 304`).
```

The chain to mechanize is:

```text
NoResidualSyntaxStatic K p → NoResidualSyntax K p → NoResidualAbort K p
```

The first arrow is lemma work over the denotation definitions (`goes_on`, `can_enter`,
`callee_too_deep`, `part_too_deep` in `Denotation.antt`/`Context.antt`/`Expressions.antt`);
the second is `noResidualSyntax_sound` (§1.3, §2). Component (4) is the static face of
`type_overflow` and is the only part that is not purely syntactic; a cheapest M1 check
can omit it and return `unknown` for `type_overflow` (ledger status `OPEN`) rather than
claiming `NOT_REACHABLE`. `[check]` whether `InToy p code` is the natural place to carry
(1)–(4) for the toy.

### 1.6 Not included in `NoResidualAbort`

- **`stack_overflow`.** Closed by `Keep_B`/L1.sound for the theorem fragment
  (`StackMachine.antt:464–474`; `proof-obligations.md` §1 clause 2), not by this predicate.
- **`faulted`.** `MayEndAs _ faulted _ = Lift ⊥` (`Guarantee.antt:72`): a fault never
  satisfies `ensures`; it is an `is_allowed`/`NoFault` obligation, not vacuity.
- **Externally killed runs.** `KeepsClaim` only (`DETAILS.md:113`; `proof-obligations.md`
  §1 accounting), no `ensures`/stack claim, unchanged.
- **Handshake refusal.** Pre-main launch-failure outcome excluded from the claim (H1,
  `design-decisions.md` D2), not a `MayEndAs` case.
- **Multithreading.** `spawn` is excluded by E25; `NoResidualAbort` as stated is for a
  spawn-free `p` (`MayEnd` would otherwise include spawned-thread aborts exiting through
  thread 0; the definition still applies, but the fragment does not).

---

## 2. Mapping of residual abort kinds to sources

Line numbers are from the checkout. "Excluded by toy" refers to `InToy` as drafted in
`m1-killgate.md:18–33, 46` — no generics, no `with_witness`, no `for_tables`/`for_scope`,
no `abort`, no `fault`, no `on_world`, no `spawn`, no `system_call`, no heap operations,
no `type_overflow`; monomorphic ids 0..5. The toy predicate is not mechanized
(`m1-status.md:235–236`, `Toy.antt:696–709` O1); the exclusions below are by its
specification.

### 2.1 `table_overflow` (OPEN)

MIR/semantics sources of `reserve for_tables`:

| Site | Where | Reachable how |
|---|---|---|
| Function entry with generics | `Denotation.antt:289–291` `prologue f next = reserving true for_frame (reserving (builds_tables f) for_tables next)`; `Tables.antt:23–24` `builds_tables f = ltb 0 (f.generics.parameter_count + length f.generics.terms)` | any `enter p inv` of a function with a generic parameter or term |
| `with_witness` | `Denotation.antt:218–223` (`reserving true for_tables` at `:218`, inside `for_scope` at `:220`); `Syntax.antt:281–282` | any reachable `with_witness` statement |
| `dyn` generic method | `Denotation.antt:245–247` `reserving (is_some (late_method first)) for_tables (run_statement …)`; `Tables.antt:26–34` `late_method`/`if_late` matches `method _ _ (first ∷ rest)` | a call/`function_pointer` statement naming a `dyn` generic method |

Machine rule: `runs_out (at_node (op (inl (reserve for_tables)) _) _) = some table_overflow`
(`Machine.antt:61`); `exhausts` turns it into `halted (aborted table_overflow) trace`
(`Machine.antt:125–127`). Denotation-level note: `Tables.antt:6–12` — a function builds
all tables its body can use at entry; `with_witness` too; a `dyn` generic method later;
and `"That says only which aborts MIR calls table_overflow. A backend that builds a table
at any other entry, or before main, reports a full cache as an overflow of that frame."`
(`Tables.antt:11–12`; `README.md:77` same, with "may count that as a stack overflow, on
any entry or before `main`"). `Fold.antt:68, 87`: `Allows`/`MayAbort` return `Unit` for
`table_overflow` — no fold field can forbid it. `Limit.antt:44–54` does not mention it.

Compiled lowerings (all share `Runtime::Overflow`, see §2.5):

- `prologue.rt:66–75, 203–219`: `prologue` calls `find_tables(id, instantiates)` →
  `find_own_table(...)`; `statement.rt:275` dispatches `Statement::WithWitness`;
  `scopes/witness.rt:90–96` calls `find_scope_table` and stores `TABLES`.
- `generic/pools.rt:271–291` (`allocate_pool`): the `with_witness` pool; product guard
  `Runtime::Overflow` at `:282–284` when `count > (1<<62)/size`, stack check at `:289`.
- `generic.rt:141–147` `overflow_if` → `Symbol::Runtime(Runtime::Overflow)`;
  `:267–274` `test_info` and `:286–302` `table_of`/`TablePart` call it when a table word is
  zero.
- `abi/tables/src/line.rt:117` (`Line::Refer … Runtime::Table(index)`), `:123–127`
  (`Line::FindOverflow` loads `Runtime::Overflow`, `Line::Fail` jumps there);
  `abi/tables/src/reserve.rt:9–12` `stack_reserve() = 4112`.

Excluded by toy: yes — `InToy` (1) `builds_tables = false`, no `with_witness`/`dyn`.
`StackStep.table_exhausts` is kept in the toy relation, so the channel is not closed
semantically (`m1-killgate.md:138`; `STACK-BOUNDED.md:296`).

### 2.2 `heap_overflow` (OPEN)

There is no `runs_out` site for the heap (`Machine.antt:58–64`). The construction is an
explicit `Statement.abort heap_overflow` (`Syntax.antt:292`; `Denotation.antt:240`
`run_statement … (abort kind) = aborting kind`; `aborting` at `Denotation.antt:46–47`),
turned into an outcome by `ending … (at_node (op (inl (abort kind)) _) _) = some (aborted kind)`
(`Machine.antt:53`). Sources in practice:

- Library out-of-memory: `alloc.rt:51–57` `out_of_memory` (`#[inline(never)]`, `ensures {
  ⊥ }`) body `intrinsics::heap_overflow()`; `vec.rt:783–790` `from_elem` calls it
  (verified as W5 in `research/rattle-source-verification-2026-12-22.md:238`; also
  `witness-notes.md:12`). `from_elem(0u8,!0)` is the witness
  (`evaluation-plan.md:92–94`). A calling program's reachable tree then contains the call
  to `out_of_memory`, hence (via `Reaches` closure) the `abort heap_overflow` node.
- Any other `abort heap_overflow` in MIR.

Semantics: `Fold.antt:56–57` `Allows fold (abort heap_overflow) = IsAmong fold.only
(abort heap_overflow)` (a fold may ban it through `only`); `Fold.antt:86` `MayAbort fold
heap_overflow = IsAmong fold.only (abort heap_overflow)`; `Limit.antt:52–54`
`DoesOnly.runs_out_of_heap` is the one heap check a limit may carry (`KeepsWithin none =
Unit`, `Limit.antt:57–62`, so with `limit = none` nothing bans it). `Guarantee.antt:71`
accepts `aborted heap_overflow` as `Unit`.

Compiled: `statement.rt:364` `Statement::Abort(kind) => self.call_runtime(trap_for(kind))`;
`statement.rt:655–662` `trap_for`: `AbortKind::UserAbort => Runtime::Panic`, `_ =>
Runtime::Overflow`. So an explicit `abort heap_overflow` reaches the same trap as a stack
overflow.

Excluded by toy: yes — `InToy` (3)/(1): no heap operations, no `abort` nodes; `K_toy`'s
trees have no abort (`m1-killgate.md:46`). Not excluded by the stack logic: `MayAbort`
leaves it to `fold.only` (`Fold.antt:86`), i.e. the judgment does not say anything about
it unless the new `⊢_res` adds it.

### 2.3 `type_overflow` (OPEN)

Denotation sites that emit `aborting type_overflow` (a node `op (inl (abort type_overflow))`):

| Site | Condition |
|---|---|
| `Context.antt:73–78` `with_layout`: `none → performs (abort type_overflow) absurd` | a type with no layout (too large or too deep; `README.md:60`: larger than `isize` or deeper than `max_type_depth`) |
| `Expressions.antt:122` `unless_too_deep too_deep = cond too_deep (performs (abort type_overflow) absurd)` | term/type depth |
| `Denotation.antt:193–196` `call` | `callee_too_deep context locals name` → `aborting type_overflow` (a generic function value too deep) |
| `Denotation.antt:200–203` `read_constant` | `part_too_deep context locals source` |
| `Denotation.antt:218–223` `with_witness` | `can_enter inner (types ++ variables)` false → `aborting type_overflow` |
| `Denotation.antt:295–304` `denotation` | `goes_on context f arguments result` false → `aborting type_overflow` (entry cannot lay out its locals/terms) |

`Syntax.antt:261–263`: "A type has no layout, or a term has no value. Generic code is
proved without ruling this out." `README.md:60, 78`. `Fold.antt:68, 87` `Unit`;
`Limit.antt:44–54` silent.

Compiled lowerings: `generic.rt:267–274` `test_info` loads the term's info word and
`overflow_if(Rax, 0)` → `Runtime::Overflow` (no layout/term value); `generic.rt:292–299`
`TablePart` `overflow_if(Rax, 0)`; all explicit `Statement::Abort` via
`statement.rt:655–662`. Depth limit value: `abi/tables/src/line.rt:133–139`
`Limit::TypeDepth => config.max_type_depth()`.

Excluded by toy: yes — monomorphic, closed types, no `with_witness`/`dyn`/generic
methods; toy trees never have `type_overflow` (`m1-killgate.md:46`). Note this exclusion is
semantic (the denotation of toy trees never hits these conditions), not syntactic.

### 2.4 `user_abort` (OPEN_WHEN_MAY_PANIC)

- Explicit `Statement.abort user_abort` (`Syntax.antt:292`; `Denotation.antt:240`;
  `Machine.antt:53`).
- Coroutine default arm: `Coroutine.antt:53–59` `or_abort none = abort user_abort ? skip`
  — a labelled switch reaching a label with no entry aborts with `user_abort`.
- Panic reports counted as panics: `Fold.antt:71–74` `counts_as` maps a `system_call` whose
  name `is_report` to `(abort user_abort)`; `Limit.antt:28–29` the same `Allowed`
  convention. So the trace of a reporting panic counts as `abort user_abort` for
  `Fold`/`Limit`. Lowering: `report.rt:27–31` uses 16 bytes below `rsp`
  (`research/rattle-source-verification-2026-12-22.md:734–751`); compiled `trap_for`
  `statement.rt:659` `Runtime::Panic` (`ud2` → `panicked`, status mapping verified as C4
  in `research/rattle-source-verification-2026-12-22.md:156`).
- A `read_constant` witness of another trait is stated as a **fault** (`Syntax.antt:273`),
  i.e. `faulted`, not `user_abort`; do not count it here.

Guarantee: `MayEndAs claim (aborted user_abort) _ = Lift (claim.may_panic ≡ true)`
(`Guarantee.antt:68`); `Fold.antt:56, 85` let `fold.may_abort` decide. Permitted exactly
when `K.may_panic ≡ true`; excluded from the `NoResidualAbort` condition either by
`K.may_panic ≡ false` or by no reachable user-abort node.

Excluded by toy: yes — `K_toy.may_panic = false` (`Toy.antt:67`) and no `abort` in toy
trees (`m1-killgate.md:46`).

### 2.5 Cross-cutting findings from source verification

- **One trap for all non-user aborts.** `statement.rt:655–662` `trap_for` sends every
  `AbortKind` except `user_abort` to `Runtime::Overflow` (`[0xcc,0x0f,0x0b]`); user abort
  goes to `Runtime::Panic`. `semantics/README.md` and `DETAILS.md:99,111` say all
  overflows look alike; the `has_cause`/`Explanation` trace (MIR `Outcome`) is the only
  discriminator, not the trap or wait status
  (`research/rattle-source-verification-2026-12-22.md:669–685`). This is why the ledger
  witness fields are MIR kinds/sites and why E2/E2' classify by `Explanation`/instrumented
  interpreter (`evaluation-plan.md:96–99`).
- **`Runtime::Overflow` is also shared by the stack path and other guards.**
  `codegen.rt:216–225` `lower_stack`, `:229–237` `check_stack`, `prologue.rt:282–292`
  open-type local `allocate` (`lower_stack` at `:291`), `statement/storage.rt:169–192`
  `allocate_storage` (`:188`), `call.rt:198–206` `make_room`, `thunks.rt:250–252` thunk
  `OpenFrame`, `statics/main_thunk.rt:39`, `generic/pools.rt:282–284`. Classify by MIR.
- **`for_scope`/`allocate_stack` are stack-channel sites, not residual aborts**
  (`Machine.antt:60, 62`), but the emits that produce them are: `with_witness`'s
  `for_scope total_size` at `Denotation.antt:218–222`; `with_storage` via
  `statement/storage.rt:169–192`; witness pool `generic/pools.rt:271–291`. They matter for
  `H_dynstack` and `L2.probe`, not for `NoResidualAbort` (except that `with_witness` also
  brings `for_tables` into the tree).
- **`find_thread_local`** is a `runs_out` stack site (`Machine.antt:63`) but this backend
  reads the static TLS copy for `main` and charges a spawned thread's copy to
  `locals_size` (`thread.rt:155–156, 349–369, 405–418`; verified D2 in
  `research/rattle-source-verification-2026-12-22.md:878–886`). Not a residual abort.
- **`Fold.Allows`/`MayAbort` catch-alls** (`Fold.antt:68, 87`) leave stack/table/type
  unrestricted, so today only `heap_overflow` and `user_abort` have fold/limit hooks
  (`Fold.antt:56–57, 85–86`; `Limit.antt:49–54`). No existing judgment can state
  `NoResidualAbort`; it is a side condition, not a judgment.

---

## 3. Toy alignment: `K_toy`, `InToy`, `HasRes`

### 3.1 What the toy already fixes

- `K_toy` (`Toy.antt:63–71`): `always = λ _. Unit`, `ensures = λ status _. status ≡ 0`,
  `may_panic = false`, `total = some usual_assumptions`, `detaches = false`, `limit = none`.
  So the panic conjunct of `NoResidualAbort K_toy p` is vacuous after unfolding
  (`K_toy.may_panic ≡ false`), and the other three conjuncts are the obligations.
- `Toy.antt`'s code tables `codeP0`–`codeP3` and their trees use only
  `ret`/`choose`/`reserve for_frame`/`call` (the toy grammar, `m1-killgate.md:21–24`), with
  no `for_tables`, no `abort`, no `with_witness`, no generic args. Their denotations are
  therefore `NoBad K_toy`, and `builds_tables = false` (no generics).
- `Keep_B` (`StackMachine.antt:464–474`) already has the clause-3 shape
  `Ends r o tr → ¬ (o ≡ aborted stack_overflow) × ∥ MayEndAs K o tr ∥₁` and the total
  clause. `table_exhausts` is retained in the toy relation (`StackMachine.antt:127, 217`),
  so `Keep_B`'s `MayEndAs` conjunct is trivially satisfied on an `aborted table_overflow`
  ending (`Guarantee.antt:71`) — the vacuity that `NoResidualAbort` is meant to plug.
- `HasRes` (`Toy.antt:710–714`) is a checked *type* parameterized by `p, w, code, K, B`;
  its body is `InToy p code → ResProof T w code K ToyArgs B → Keep_B p w K B`; O1–O7 are
  comments (`Toy.antt:696–709`). `InToy` does not exist; `HasRes` takes it as a parameter;
  `has_res` is not proved (`m1-status.md:204–205, 235–242`).
- `K` is **inert** in `Res`/`ResRow`/`ResProof`: those data/records take no `K` fields
  (`ResJudge.antt:33–67`; audit `audit/m1-library-audit-2026-12-22.md:503–512` C1, and
  `P0`–`P3` hold for any `K`). `K` is only read by `Keep_B`.

### 3.2 What `NoResidualAbort K_toy p` is in the toy

Because `InToy p code` puts `p`'s reachable trees inside the toy grammar:

```text
noResidualAbort_toy :
  (p : Program) (code : CodeTable) → InToy p code → NoResidualAbort K_toy p
```

Proof route (`[proposed]`, needs O1 `InToy`): `InToy` gives that every reachable
`enter p inv` tree is generated by the toy grammar; the grammar has no `reserve for_tables`
and no `abort` node; `K_toy.may_panic ≡ false`; so `NoResidualSyntax K_toy p` holds by
structural induction over the grammar, then `noResidualSyntax_sound`. `noResidualAbort_toy`
is the toy witness that the syntactic-to-semantic implication is non-vacuous.

`InToy` as drafted asserts "no `abort`, no `with_witness`, no `for_tables`, no generics"
(`m1-killgate.md:20–24,46`); `NoResidualSyntax` is the residual-relevant shadow of those
clauses. For the real `Program`, `NoResidualSyntax` is what should replace "make InToy the
fragment" in the manifest (the toy is a special case).

### 3.3 What `has_res` needs from `K`

`Keep_B` mentions `K` only through `MayEndAs K o tr` and `K.total`. Without assumptions on
`K`:

- `Keep_B` is false for a `K` with `ensures ≡ λ _ _. ⊥` even on `returned ret0v`, and the
  `total` clause is false for `K.total ≡ none`.
- `K`'s `may_panic`, `ensures`, `total` are not fields of `ResProof` or `Res`.

So `has_res` needs a claim-content hypothesis. Concrete record `[proposed]`:

```antt
record ClaimOK (p : Program) (code : CodeTable) (K : Claim {0, 0}) : Type 0 where
  ret_value  : (v : Value) → -- every terminal `ret` value of a toy tree is `int u8 (pos 0)`
               (v ≡ int u8 (pos 0))
  ensures_ok : K.ensures 0 []                 -- status 0 satisfies K.ensures
  may_panic  : K.may_panic ≡ false
  total      : K.total ≡ some usual_assumptions
  no_res     : NoResidualAbort K p            -- or derived from InToy + NoResidualSyntax
```

`ret_value` and `ensures_ok` instantiate for `K_toy` by `refl` (`Toy.antt:63–71`;
`ret0v`/`ret0` in `Toy.antt`), `may_panic`/`total` by `refl`, and `no_res` by
`noResidualAbort_toy`. `O2` in `Toy.antt:698–699` already names the `K`-content gap (the
audit C1 text says the `ret0`/status-0 fact must come from `InToy`/`ToyCode`).

### 3.4 Lemma shape that discharges `MayEndAs K_toy` and `K_toy.total`

With `InToy p code`, `ClaimOK p code K_toy`, `NoResidualAbort K_toy p` (or its syntactic
route) and `ResProof T w code K_toy ToyArgs B`:

```antt
-- (A) ending analysis: every ending is the returned value (O6)
abbrev EndsRet0 (p) (w) (B) (inv) (r : RunB p w B inv) : Type 0
EndsRet0 p w B inv r =
  (o : Outcome) (tr : List Event) → Ends r o tr → o ≡ returned (int u8 (pos 0))

-- (B) MayEndAs on that ending
abbrev MayEndAsRet0 (K) (tr : List Event) : Type 0   -- ∥ MayEndAs K (returned (int u8 (pos 0))) tr ∥₁
MayEndAsRet0 K tr = (status : ℕ) × (status < 256) × (int u8 (pos status) ≡ int u8 (pos 0))
                    × K.ensures status (calls_in tr)
```

Steps:

1. **`Ends` case split.** `Ends r o tr` unfolds to a time `t` with `r.state t ≡ halted o tr`
   (`StackMachine.antt:436–438`). `halts` on the last step means `ending 0 thread ≡
   some o` (`Machine.antt:51–55`): `returned v`, or `aborted k` at an `abort k` node. The
   only other halt constructor is `table_exhausts` (gives `aborted table_overflow`,
   `StackMachine.antt:127, 217`).
2. **Exclude each `o`:**
   - `aborted stack_overflow`: `NoStackAbort` (`StackMachine.antt:432–434`);
   - `aborted table_overflow`/`heap_overflow`/`type_overflow`: `NoResidualAbort_pull` from
     `NoResidualAbort K_toy p`;
   - `aborted user_abort`: `NoResidualAbort_pull` with `K_toy.may_panic ≡ false`
     (equivalently `InToy`'s no-`abort` clause);
   - `stopped`: requires `it.row.exits` in a `system_call` step (`Machine.antt:102–114`);
     no `system_call` node in reachable toy trees (`InToy`), so unreachable;
   - `faulted`: requires a `fault` node (`ending` at `fault` gives `some faulted`) or
     `violates`/`misuses_platform` on a system call; `InToy` excludes `fault` and
     `system_call`;
   - `returned v`: `InToy` says every `ret` leaf carries `ret0v`/`int u8 (pos 0)`
     (`m1-status.md`/`Toy.antt`), so `v ≡ int u8 (pos 0)`.
   Hence `(A)`.
3. **`MayEndAs`.** Unfold `Guarantee.antt:60–63` with `status := 0`: need `0 < 256`
   (`refl`/`omega`), `int u8 (pos 0) ≡ int u8 (pos 0)` (`refl`), and
   `K_toy.ensures 0 (calls_in tr)` which is `0 ≡ 0` (`refl`). This gives the `∥ MayEndAs K
   (returned (int u8 (pos 0))) tr ∥₁` of `Keep_B` conjunct 3.
4. **`total` clause.** `K_toy.total ≡ some usual_assumptions` is `refl`. `Keep_B` conjunct 4
   asks for `(o : Outcome) × (tr : List Event) × Ends r o tr × … × ∥ MayEndAs K o tr ∥₁`.
   The existential `Ends` is termination, which is `O5`/`ResFuel` (a termination proof from
   `ResProof`'s derivation, not from `NoResidualAbort`), and `(A)`+step 3 supply the
   outcome and `MayEndAs`. This is where `NoResidualAbort` changes the conclusion from
   "either `returned` or an allowed abort" (`Keep_B` today) to "`returned ret0v`".
5. **Assembly.** `HasRes` becomes `InToy p code → ClaimOK p code K_toy → ResProof T w code
   K_toy ToyArgs B → Keep_B p w K_toy B`; the three missing obligations beyond the current
   `HasRes` type are `InToy` (O1), `ClaimOK`/`K` content (O2), and ending analysis using
   `NoResidualAbort` (extend O6).

Without step 2's residual exclusions, `table_exhausts` gives `aborted table_overflow`,
`MayEndAs K_toy (aborted table_overflow) tr = Unit` (`Guarantee.antt:71`) is trivial, and
the total clause holds with a non-returned ending — the toy analogue of the vacuous
`total` witness in `first-actions.md` §2.

---

## 4. Residual-channel ledger schema

### 4.1 Per-program block (machine-readable)

Aligned with `STACK-BOUNDED.md:112–140` and `evaluation-plan.md` §11 (`:392–400, :422–427`).
The existing `residual_channels` list in §11 is build-global; the per-program ledger is a
new field that the build populates for each `(p, K)` pair in the corpus. Proposed JSON
(canonical, sorted keys):

```json
"residual_ledger": {
  "no_residual_abort": true,
  "no_residual_syntax": true,
  "syntax_check": "NoResidualSyntaxStatic",
  "claim_may_panic": false,
  "claim_total": "some usual_assumptions",
  "entries": [
    {
      "kind": "heap_overflow",
      "status": "NOT_REACHABLE",
      "reachable": false,
      "witness": null,
      "blocks_progress": false,
      "note": "no abort node on any reachable denotation tree"
    },
    {
      "kind": "table_overflow",
      "status": "NOT_REACHABLE",
      "reachable": false,
      "witness": null,
      "blocks_progress": false,
      "note": "builds_tables=false on all reachable functions; no with_witness/dyn method"
    },
    {
      "kind": "type_overflow",
      "status": "NOT_REACHABLE",
      "reachable": false,
      "witness": null,
      "blocks_progress": false,
      "note": "all reachable types laid out, depth <= max_type_depth"
    },
    {
      "kind": "user_abort",
      "status": "NOT_REACHABLE",
      "reachable": false,
      "witness": null,
      "blocks_progress": false,
      "note": "K.may_panic=false (excluded by NoResidualAbort even if reached); no abort node"
    }
  ]
}
```

Field semantics:

| Field | Values |
|---|---|
| `kind` | `heap_overflow`, `table_overflow`, `type_overflow`, `user_abort` (the channel `stack_overflow` stays in the §11 build-global list as `CLOSED_BY_THEOREM` under the judgment; `external_fatal_signal`, `thread_spawn` stay there as `MEETSCLAIM_ONLY`/`OUT_OF_SCOPE`). |
| `status` | `NOT_REACHABLE` (discharged by syntax/tree check; witness null), `OPEN` (reachable or `unknown`; blocks progress), `OPEN_WHEN_MAY_PANIC` (only for `user_abort` when `K.may_panic = true`; `blocks_progress: depends_on_claim`), `CLOSED_BY_THEOREM` (stack only; not a residual row). |
| `reachable` | `true`/`false`/`unknown`. `unknown` is honest when the static check cannot settle `type_overflow` (component (4)) or when `InToy`/`Reaches` is not yet mechanized. |
| `witness` | `null`, or `{ "mir_kind": "abort heap_overflow" | "abort type_overflow" | "abort user_abort" | "reserve for_tables", "function_id": n, "site": "<source>:<line>", "path": "<tree path>", "trace_sha256": "…" }`. The `mir_kind` is from the MIR `Explanation`/denotation, never from the trap (§2.5). For `reserve for_tables` an example `site` is `prologue`/`with_witness`/`late_method` (`Denotation.antt:291, 218, 246`), or the lowering site from §2.1. |
| `blocks_progress` | `false` for `NOT_REACHABLE`; `true` for reachable residuals (`OPEN`); `depends_on_claim` for `user_abort` when `may_panic = true` (`STACK-BOUNDED.md:298`). |
| `note` | free text; should name the check (`NoResidualSyntaxStatic` clause) or the open obligation (`P3.2`, etc.). |

Top-level keys:

- `no_residual_abort` — `true` only when (a) the three non-panic entries are `NOT_REACHABLE`
  (or closed by a budget/limit proof, none exists for RQ1) and (b) either
  `claim_may_panic = false` or `user_abort` is `NOT_REACHABLE`. It is the per-program
  instance of `NoResidualAbort(K,p)`; the ledger records the *evidence*, the manifest flag
  records its checked result.
- `no_residual_syntax` — result of `NoResidualSyntax`/`NoResidualSyntaxStatic`;
  `null` until `InToy`/`Reaches` exists to mechanize it.
- `claim_may_panic`, `claim_total` — copied from `K` so a reader can see why `user_abort`
  blocks or not and whether the total clause is claimed.

### 4.2 How the build/checker populates it

- **Source of each row is the MIR/denotation layer, not the certificate checker `V`.**
  `V(φ,E,π,ρ)` validates stack offsets, `φ(f)`, indirect targets and probes
  (`proof-obligations.md` §3); it has no abort-kind information and the trap is shared
  (§2.5). The ledger comes from the linked `Program`/denotation (`Program.antt:64–74`),
  the claim `K`, and the build config.
- **Build step:** after linking, enumerate the reachable `enter` trees (`Reaches p`, closure
  via call nodes) and test `NoResidualSyntax`; for the static version, scan reachable
  function bodies for `Statement.abort`, `Statement.with_witness`, `builds_tables`, `method`
  references, `system_call`/`spawn`/etc., and run the type-layout check (clause (4)). Emit
  `NOBad`/witness per kind. Populate `no_residual_abort`.
- **Claim fields:** read `K.may_panic` and `K.total` from the canonical claim
  (`claim.canonical_claim_hash` in §11).
- **Checker verdict:** joins `certificate.checker_verdict` and `checker_verdict:
  "valid"` from `STACK-BOUNDED.json`; the stack row is `CLOSED_BY_THEOREM` only when the
  judgment `⊢_res^w`, `TableAgree`, `Side` and `V` are all present (none at M1).
- **M1/toy:** no generator exists. The toy analogue is by inspection of `Toy.antt`'s
  grammar: all four rows `NOT_REACHABLE`, `no_residual_syntax: true` once `InToy` is
  stated; `blocks_progress: false`. `STACK-BOUNDED.md:112–140` keeps the build-global
  partial list; the per-program block is to be added by the real generator.
- **Hashing:** the ledger bytes and its hash enter the manifest's hash chain after the
  claim hash and certificate hash (`evaluation-plan.md:419–421`: binary → cert → φ →
  symbolic proof → side conditions → manifest); changing a tree changes the ledger.

### 4.3 Interaction with the manifest and E2' classification

- Manifest rule in `evaluation-plan.md:422–427` becomes: every `total` non-vacuity claim
  requires `residual_ledger.no_residual_abort = true` (equivalently `NoResidualAbort(K,p)`);
  otherwise the claim is only stack safety. `residual_channels[].blocks_progress` stays
  the build-global summary for the corpus; the per-program ledger says which programs are
  affected.
- E2' classes (`research/evaluation-expansion-2026-12-22.md:488`; `evaluation-plan.md:108–113,
  125–128`; `research/evaluation-expansion-2026-12-22.md:719, 732`):
  - `W-frame`/`W-rec` that lose the verdict under `⊢_res` are **closed stack escape**
    (`stack_overflow` row `CLOSED_BY_THEOREM` in the manifest, `no_residual_abort = true`
    usually).
  - `W-heap` → residual class `R-heap`; ledger `heap_overflow` row `OPEN`, witness
    `{mir_kind: "abort heap_overflow", site: "alloc.rt:51–57"}` (or via `vec.rt:783–790`).
  - `W-drop`/deep types → `R-type`; ledger `type_overflow` row `OPEN` (witness
    `Denotation.antt:304` or `:219–223` etc.).
  - Generic or witness programs → `R-table`; ledger `table_overflow` row `OPEN` (witness
    `Denotation.antt:291`/`:218`/`:246`).
  - `R-panic` → `user_abort` row `OPEN_WHEN_MAY_PANIC` (only when `K.may_panic = true`).
  - A program with `no_residual_abort = false` is **not** an RQ1 success; it is reported in
    the ledger with its residual class, and the "lost verdict" numerator excludes residuals
    from success (as `evaluation-plan.md:108–113` requires). Only programs with
    `no_residual_abort = true` may be counted in the "completed run exists" statement.
- `unsupported_tables` and `residual` rows in the E2 failure-code table
  (`evaluation-expansion-2026-12-22.md:719, 732`) map onto `R-table` and the four residual
  classes respectively.

### 4.4 Example A — monomorphic allocation-free program

Source shape (a closed `main` returning 0, no calls, no generics; the toy P0 program or
`fn main() -> u8 { 0 }`):

```json
"residual_ledger": {
  "no_residual_abort": true,
  "no_residual_syntax": true,
  "syntax_check": "NoResidualSyntaxStatic",
  "claim_may_panic": false,
  "claim_total": "some usual_assumptions",
  "entries": [
    { "kind": "heap_overflow",  "status": "NOT_REACHABLE", "reachable": false, "witness": null, "blocks_progress": false, "note": "no abort node" },
    { "kind": "table_overflow", "status": "NOT_REACHABLE", "reachable": false, "witness": null, "blocks_progress": false, "note": "builds_tables=false; no with_witness/dyn method" },
    { "kind": "type_overflow",  "status": "NOT_REACHABLE", "reachable": false, "witness": null, "blocks_progress": false, "note": "closed types, depth <= max_type_depth" },
    { "kind": "user_abort",     "status": "NOT_REACHABLE", "reachable": false, "witness": null, "blocks_progress": false, "note": "K.may_panic=false; no abort node" }
  ]
}
```

`NoResidualAbort K p` holds; with `K.total = some usual_assumptions` and a fair non-killed
run, the completed-run consequence applies. Its `stack_overflow` row is `CLOSED_BY_THEOREM`
only under the judgment + certificate + handshake.

### 4.5 Example B — generic allocating program

Source shape: a generic function reachable from `main` (so `builds_tables = true`), a
`with_witness`/`dyn` method reachable, and a `from_elem(0u8,!0)` allocation path whose body
calls `out_of_memory` (`alloc.rt:51–57` via `vec.rt:783–790`), plus maybe an open-type
local (`prologue.rt:282–292`). `K.may_panic = true`.

```json
"residual_ledger": {
  "no_residual_abort": false,
  "no_residual_syntax": false,
  "syntax_check": "NoResidualSyntaxStatic",
  "claim_may_panic": true,
  "claim_total": "some usual_assumptions",
  "entries": [
    { "kind": "heap_overflow",  "status": "OPEN", "reachable": true,
      "witness": { "mir_kind": "abort heap_overflow", "function_id": 12, "site": "library/third_party/rust/alloc/src/alloc.rt:51-57", "path": "call out_of_memory -> op (inl (abort heap_overflow))" },
      "blocks_progress": true, "note": "from_elem path; traps to Runtime::Overflow (statement.rt:660)" },
    { "kind": "table_overflow", "status": "OPEN", "reachable": true,
      "witness": { "mir_kind": "reserve for_tables", "function_id": 7, "site": "Denotation.antt:291", "path": "prologue of generic f" },
      "blocks_progress": true, "note": "generic entry; also with_witness/dyn method possible; runtime trap via Runtime::Table/Fail (line.rt:117-127)" },
    { "kind": "type_overflow",  "status": "OPEN", "reachable": true,
      "witness": { "mir_kind": "abort type_overflow", "function_id": 8, "site": "Denotation.antt:219-223", "path": "with_witness can_enter failure" },
      "blocks_progress": true, "note": "open-type local / with_witness; compiled test_info overflow_if (generic.rt:267-274)" },
    { "kind": "user_abort",     "status": "OPEN_WHEN_MAY_PANIC", "reachable": true,
      "witness": { "mir_kind": "abort user_abort", "function_id": 7, "site": "Coroutine.antt:55", "path": "default arm of labelled switch" },
      "blocks_progress": "depends_on_claim", "note": "K.may_panic=true permits it (Guarantee.antt:68)" }
  ]
}
```

E2' classification: `R-heap` (and `R-table`/`R-type`/`R-panic` depending on which witness
the old proof used); the program keeps a vacuous verdict at baseline unless the residual
has a budget; it is **not** a completed-run success. If `K.may_panic = false`, the
`user_abort` row would be `NOT_REACHABLE`-eligible only via `NoResidualAbort`'s vacuous
panic conjunct, not the node scan (node scan still sees `abort user_abort` if present;
`BadNode` then makes `NoResidualSyntax` false, which is fine — the semantic predicate
still holds if no path is admitted, or is `unknown`).

---

## 5. Beyond RQ1: closing residuals later

For each channel, the delta relative to the RQ1 Theorem-1 shape. Effort is calendar
weeks at the current pace, from the M3 start point in `m1-killgate.md:378–382`; all
`[check]`.

### 5.1 Bounded tables (`ψ` weight + room bound)

- **Theorem-1 change.** Replace `NoResidualAbort`'s `table_overflow` conjunct by a
  second budgeted judgment and a room premise:
  `⊢_res^{(w, ψ)} p : K@(B, B_t)` with `Side((w,ψ), (B,B_t), params)`, plus
  `TableRoom launch host world ≥ B_t + E_rt_t` in the ledger (the table cache is not
  on the stack; it is memory, cf. `Budget.antt:29` `table_space` "loaded with the file, so
  no theorem uses it"). New corollary: for a generic program, `table_overflow` becomes
  `CLOSED_BY_THEOREM_BUDGET` instead of `OPEN`.
- **`Allow`/certificate change.** Second single-owner cell `TableAllow(n)` (`variable
  T_tables 0 whole n`) or a `ψ` component in `Call` spending `ψ(g)` at every
  `reserve for_tables` node (`Denotation.antt:291, 218, 246`); `ResProof` rows gain
  `need_t(args)` and `ψ`; the weigh table `φ` gains `ψ(f)` per function and `V` gains
  per-function `ψ` and table-site coverage (`V(φ_ψ, E, π, ρ)`), `TableAgree` extended;
  the certificate must check `BuildsTables(f) ⇒ ψ(f) ≥ cost` including the backend's
  non-MIR table builds (`Tables.antt:11–12`; `mode` releases the MIR `table_overflow` rule).
- **Runtime config.** `RuntimeConfig.table_space` moves from "loaded with the file,
  unused" (`Budget.antt:29`) to a checked bound: runtime `make_tables`/table cache allocator
  (`runtime/src/thread.rt`, `make_tables`; `generic/pools.rt:271–291`) caps its bump
  pointer at `table_space`, and the preamble checks `claimed room` for tables (or table
  room comes from the heap/`RuntimeConfig` and a refusal is a distinct pre-main outcome,
  like `H_fail`). A full cache counted as a stack overflow on an arbitrary entry
  (`README.md:77`; `Tables.antt:11–12`) must become a distinct outcome or be certified.
- **Effort.** 8–12 weeks `[check]`: new ghost algebra + table room model + runtime table
  allocator bound + backend-site coverage (`find_own_table` in `prologue.rt:209–214`,
  `find_scope_table` `scopes/witness.rt:94`, `pool` `generic/pools.rt:282–284`,
  `table_of` `generic.rt:298`). Highest coupling of the four: the backend builds tables at
  sites MIR does not call `for_tables` (`Tables.antt:11–12`).

### 5.2 Heap budget / reserved arena

- **Theorem-1 change.** Replace `NoResidualAbort`'s `heap_overflow` conjunct by an
  allocation budget: `HeapBudget launch host world ≥ B_h` and "every reachable
  `abort heap_overflow` is guarded by a failed allocation that the budget rules out" — or,
  one step earlier, use the existing `Limit` hook: set `K.limit = some A` with
  `A (abort heap_overflow) ≡ false` so `DoesOnly.runs_out_of_heap`
  (`Limit.antt:52–54`) and `Fold.Allows (abort heap_overflow)` (`Fold.antt:57`) become the
  binding conditions, under a proof that no reachable `abort heap_overflow` exists (a
  syntactic check as in §1). The full version models heap room in `Machine`/`Budget`
  (there is no `runs_out` heap site today, `Machine.antt:58–64`).
- **`Allow`/certificate change.** `AllowHeap(n)` + heap-spend at allocations (allocator
  calls are library MIR / `map_pages` requests, `Operations.antt` `on_world`; an allocator
  contract that returns null or uses a reserved arena), certificate covers the arena cap
  and `φ_heap(f)` allocation per call, `V` must add heap room accounting (not in the
  current §3 clusters). `Limit` already has `runs_out_of_heap`.
- **Runtime config.** `main_heap_budget` + reserved arena (`mmap` with a cap distinct from
  the stack's `claim_stack`); `from_elem`/`out_of_memory` (`alloc.rt:51–57`) must observe
  the arena; `Budget.antt:34–56` `Resource.mapped_bytes`/`asks` is the existing carrier for
  memory requests (`map_pages` accounting, `:47–56`).
- **Effort.** 10–14 weeks `[check]`: heap is outside the current `Machine` aborts and
  `Fold`/`Limit` only partially hooks it; new world/allocator model needed. The cheap
  policy version (`K.limit` banning `abort heap_overflow` plus syntactic no-abort) is
  1–2 weeks and closes only programs with no reachable `abort heap_overflow`.

### 5.3 Type-depth / layout budget

- **Theorem-1 change.** Replace `NoResidualAbort`'s `type_overflow` conjunct by a static
  `LayoutGood(p)`: every type/term occurring in reachable signatures/locals/terms has
  `layout_of` defined with depth ≤ `max_type_depth`, and no reachable node reaches the
  denotation conditions `Context.antt:75–77`, `Expressions.antt:122`,
  `Denotation.antt:195, 202, 219–223, 304`. This is `NoResidualSyntaxStatic` clause (4)
  discharged as a lemma; no runtime budget needed.
- **`Allow`/certificate change.** None for the stack logic. Optional checker item: the
  compiled `overflow_if(Rax, 0)` sites (`generic.rt:267–274, 292–299`) must be unreachable
  or must have a layout; `V` can check that every `test_info` zero-guard is dominated by a
  laid-out term (or leave it to the static side). `Limit::TypeDepth` uses
  `config.max_type_depth()` (`line.rt:133–139`) — make the two agree.
- **Runtime config.** `max_type_depth` already exists in the compiler config
  (`line.rt:133–139`); no new `RuntimeConfig` field. A refused layout at build time is a
  compile-time rejection (better than a runtime abort).
- **Effort.** 4–6 weeks `[check]`; mostly a static check + denotation coverage proof.
  Note the `can_enter`/`goes_on` conditions depend on concrete values only through types
  (generic depth of a function value, `callee_too_deep`, `part_too_deep`), so the static
  check is over-approximating and complete for the monomorphic fragment.

### 5.4 Permitted-panic policy

- **Theorem-1 change.** Replace `K.may_panic ≡ false → ¬ AbortEnds … user_abort` by a
  declared policy `PanicPolicy(K, p)`: either no reachable `abort user_abort` (as a
  syntactic/`NoResidualSyntax` check), or `user_abort` is permitted only with a panic
  contract that `K.ensures`/`MayEndAs` accepts (e.g. `K.ensures (panic_status) …` or a
  `PanicOK` record), and `report` system calls counted as `user_abort` (`Fold.antt:71–74`)
  obey the same policy.
- **`Allow`/certificate change.** None for stack; the certificate is orthogonal. The
  runtime panic path (`trap_for` → `Runtime::Panic`, `statement.rt:659`; `report.rt:27–31`)
  already surfaces as `panicked` (C4).
- **Runtime config.** None; policy lives in `Claim`/prover, not `RuntimeConfig`.
- **Effort.** 2–3 weeks `[check]`: small rule/contract change.

Ordering suggestion: §5.3 (static type depth) and §5.4 (panic policy) first; then §5.2's
cheap `Limit` version; §5.1 and the heap-arena §5.2 after, since both add a second resource
model. Every item should update §4's ledger row status to a closed value and remove the
`R-*` class from E2' denominators only when the corresponding obligation is proved.

---

## 6. Theorem-1 wording impact

All wording is consistent with `proof-obligations.md` §1 and `README.md:68–99`; the only
substantive insertion is `NoResidualAbort(K,p)` into the completed-run consequence and
Corollary 2, plus the explicit residual list in clause 3. `NoResidualAbort` is added to
the "New trusted definitions / assumptions" row of `proof-obligations.md` §5.1 and to E23
in §5.2 as a *definition*, not an axiom.

### 6.1 Theorem 1 (revised statement paragraphs)

> **Theorem 1 (Stack-Bounded Totality, `[proposed]`).** Assume:
> (i) `⊢_res^w p : K@B` with symbolic side conditions `Side(w, B, params)` (L1, §2);
> (ii) `IsBuiltFrom_φ(p, E, w, B)` (§4): existing `IsBuiltFrom` holds, a certificate
> `(π, ρ)` decodes `φ` from `E`'s bytes and passes `V(φ, E, π, ρ)`, `TableAgree(φ, w, p)`,
> and `Handshake_code(E, B)`;
> (iii) **build condition:** `∀ x ⊨ requires(p). Side(φ, B, params(x))` is checked (AnTT);
> (iv) the environment/resource ledger of §5 holds for the launch and world of the run.
> Then for every input `x ⊨ requires(p)` whose launch/world satisfies (iv), **every fair
> run of `E` on `x` that is not killed by an external fatal signal** satisfies:
> 1. its calls and replies are those of a fair run `r ∈ Runs_B(p, x)` of the instrumented
>    MIR machine, in the same order, and it ends the same way (`Behavior.Explanation`,
>    `Behavior.Shows`);
> 2. `r` takes no `StackFault` and no `halted (aborted stack_overflow)` outcome, and the
>    executable never ends `overflowed`/`aborted stack_overflow` via a stack site;
> 3. if `K.total = some A`, the run ends `exited` with `K.ensures` on its trace, **or**
>    ends in a residual non-stack abort permitted by `MayEndAs`: one of
>    `aborted heap_overflow`, `aborted table_overflow`, `aborted type_overflow`, or
>    `aborted user_abort` when `K.may_panic = true`; if `K.total = none`, every
>    returning/exiting run satisfies `K.ensures`.

> **Completed-run consequence (scoped).** If, in addition, **`NoResidualAbort(K,p)`** holds
> — no admitted run of `p` ends in `aborted heap_overflow`, `aborted table_overflow`, or
> `aborted type_overflow` (`Machine.antt:53, 61, 125–127`), and if `K.may_panic = false`
> no admitted run ends in `aborted user_abort` — and `K.total = some A`, then **given that a
> fair non-killed run exists** (ledger E16), every such fair non-killed run ends `exited`
> and satisfies `K.ensures`, and at least one completed run exists. This is the only
> clause that turns "may halt via an allowed abort" into "returns/exits".
> `NoResidualAbort(K,p)` is a definition on `Machine.MayEnd` and `MayEndAs`, discharged
> either by proof or by the syntactic predicate `NoResidualSyntax(K,p)`
> (`NoResidualSyntax(K,p) → NoResidualAbort(K,p)`); it is **not** a consequence of
> `⊢_res^w`, which forbids only the stack channel (`Keep_B`,
> `StackMachine.antt:464–474`). It is recorded per program in the manifest's residual
> ledger (`research/no-residual-abort-design-2026-12-23.md` §4). For clauses 1–3 it is not
> assumed; clause 3 is exactly why it is needed.

> **Accounting (unchanged from §1).** Externally killed runs keep `KeepsClaim.always`/
> `limit`/`has_not_crashed` and an `Explanation` from `RunsWell.is_explained`, and are
> given no `ensures`/stack claim. Handshake refusal is a pre-main launch-failure outcome
> (`exit_group(H_fail)`), excluded from the claim (H1); `MeetsClaim_φ` is conditioned on
> `Handshake_ok launch host world B`. Fair-run existence (E16) is new and not supplied by
> `⊢_res^w`. `heap_overflow` is not produced by any `runs_out` site (`Machine.antt:58–64`);
> it arrives only through an explicit `abort heap_overflow` (`Machine.antt:53`).
> `table_overflow` arises only from `reserve for_tables` (`Machine.antt:61`), which the
> denotation inserts at generic entries, `with_witness`, and `dyn` generic methods
> (`Denotation.antt:291, 218–223, 245–247`; `semantics/README.md:77`). `type_overflow`
> arises only from the layout/depth aborts listed in §2.3. `MayEndAs` accepts all of them
> as `Unit` except `user_abort` (`Guarantee.antt:68–71`); `Fold.Allows`/`MayAbort` have
> catch-all `Unit` equations for stack/table/type (`Fold.antt:68, 87`), and
> `Limit.DoesOnly` covers only requests/panics/heap (`Limit.antt:44–54`).

### 6.2 Corollary 2 (non-vacuity, scoped; revised)

> **Corollary 2 (non-vacuity, scoped).** Given satisfiable `requires`, an environment
> satisfying (iv) in which a fair non-killed run exists, **`K.total = some A`**, and
> **`NoResidualAbort(K,p)`**, every fair non-killed run of `E` on every admitted input
> ends `exited` and satisfies `K.ensures`; in particular a completed run exists. The
> corollary is not specification consistency (`requires { ⊥ }` is out of scope), makes no
> claim about killed runs or handshake-refused launches, and makes no claim about stack/
> table/type/heap/panic channels when `NoResidualAbort(K,p)` fails: without it, residual
> aborts still satisfy `ensures` vacuously (`MayEndAs _ (aborted _) _ = Unit`,
> `Guarantee.antt:71`); without `K.total = some A` an endless partial run is allowed; and
> without a fair non-killed run in the environment (E16) both `ends` and `Terminates` are
> vacuous (`Fairness.antt:90–100`, `Guarantee.antt:127–128`). It is not a claim about
> generic, allocating, panicking, multithreaded, or FFI code unless the corresponding
> ledger entries are closed.

### 6.3 Corollary 1 (unchanged, stack-scoped)

> **Corollary 1 (escape hatch closed, stack-scoped).** No `total`/non-panic proof whose
> only discharge on some run is a stack abort — including an explicit
> `abort stack_overflow` — has a `⊢_res^w p : K@B` derivation: `Keep^B_K` forbids both
> `StackFault` and `halted (aborted stack_overflow)`. `heap_overflow`, `table_overflow`,
> `type_overflow`, and permitted `user_abort` are not covered; a program that can reach
> one of them is reported in the residual ledger (§4). Monotonicity
> (`⊢_res^w p : K@B` ⇒ `B' ≥ B`): **[check]** direction and rules; no free
> `Allow(k) ⊩ Allow(l)` for `l > k`.

### 6.4 Where this lands in the ledger tables of the existing documents

- `proof-obligations.md` §5.1: `NoResidualAbort` already appears in the "New trusted
  definitions" row with `IsBuiltFrom_φ` etc.; it becomes a definition (no new axiom) with
  this document as its statement.
- `proof-obligations.md` §5.2 E23: restate as "Residual aborts excluded from progress by
  `NoResidualAbort(K,p)`, a defined predicate on `Machine.MayEnd`/`MayEndAs`; not implied
  by `⊢_res^w`; syntactic sufficient condition `NoResidualSyntax`; per-program ledger".
- `STACK-BOUNDED.md:112–140` and `evaluation-plan.md:392–400`: leave the global list
  intact; add `residual_ledger` per program (§4.1) and `no_residual_abort` flag.
- `README.md:68–99`: the Theorem 1 shape already says "if `K.total = some A` **and**
  `NoResidualAbort(K,p)` holds … every such run ends `exited` with `ensures`: a completed
  run exists". That wording is compatible; only the definition and the syntactic/
  ledger backing are new.
