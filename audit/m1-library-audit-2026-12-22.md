# M1 AnTT toy library — deep technical audit (2026-12-22)

Audit target: `m1/rattle/logic/stack/` (Allow, Check, Lib, ResJudge, StackMachine, Toy) plus
`antt-project.json`. Status artifacts read: `m1-status.md`, `m1/README.md`, `m1-killgate.md`,
`STACK-BOUNDED.md`. Trusted Rattle tree: `D:\rq1-work\rattle-src\rattle`; checker:
`D:\rq1-work\target\debug\antt.exe`.

Method: every `.antt` file read in full; declaration counts extracted by hand and reconciled
with the checker; the library checked both cached and fresh no-cache; trusted definitions used
by the toy (`Claim`, `MayEndAs`, `Outcome`, `ending`, `runs_out`, `start`, `Step`,
`ThreadStep`, `enter`, `denotation`, `Table.change`, `variable`, `IsFair`) read at their
definitions. All line citations below are 1-based. Citations of the form
`StackMachine.antt:76-90` refer to
`m1/rattle/logic/stack/src/StackMachine.antt`; trusted-tree citations name the file under
`D:\rq1-work\rattle-src\rattle`.

No existing file was modified. This audit file is the only artifact this audit wrote.

---

## (a) Verdict

**Typechecking status: green. M1 kill-gate status: not green, and the central obligation is
not merely unproved — `has_res` is false/unprovable as currently typed.**

What is genuinely there:

- All 180 top-level declarations typecheck in a fresh no-cache run; 0 rejected, 0 holes
  (section (g)). No `axiom`, `postulate`, `opaque`, `assume`, `sorry`, `admit`, or `hole`
  declaration exists in the six files (section (c)).
- `project_step` and `project_run`/`project_run_of_runs` are real proofs
  (`StackMachine.antt:163-222`, `:339-350`). They project a fault-free decorated step/run to
  the trusted `Step`, with `calls_fault` discharged by `no_none_some`.
- P0–P3 positive `ResProof`s are real at the claimed thresholds
  (`Toy.antt:143-149`, `:172-178`, `:217-224`, `:254-260`). P0/P1/P3 threshold necessity
  (`Toy.antt:360-381`, `:383-404`, `:437-463`), P2_need and conditional
  `P2_threshold_args` (`Toy.antt:467-514`), `N1_rejected` (`Check.antt:168-172`),
  `drop_rejected` (`Check.antt:210-211`), the two jump rejections (`Check.antt:219-244`),
  `fixtValid` (`Check.antt:705-724`), `toy_stop` terminality (`Check.antt:381-384`), and
  `valid_sound` (`Check.antt:614-625`) are real proofs.
- The 180-declaration count and the per-module counts in `m1-status.md:33-38` are exact under
  the checker's top-level-declaration convention (section (b)). There is no count mismatch.
- The root-frame concern in `m1-status.md:103-110` / `:385` is **overstated**: `Starts_B` is
  the pre-call state, and the first actual `StackStep` is a `calls` to `main` which charges
  `w 0`. `ResProof.entry_le` is exactly that first call's guard. There is a proof obligation
  (first-move lemma), not a type/definition conflict. See (d.7).

What blocks the gate, in descending order:

1. **`has_res` is false as stated for P2.** `ResProof` carries one `args` and one root row
   (`ResJudge.antt:58-63`); `P2` is proved per concrete `x` (`Toy.antt:217-224`); `Keep_B`
   quantifies over every invocation and argument list satisfying `RequiresToy`
   (`StackMachine.antt:285-288`), and `RequiresToy` admits any `x < 256`
   (`StackMachine.antt:278-282`). At `B = 96`, `P2 0` supplies a valid `ResProof` for
   `x = 0`; `RequiresToy` also admits `x = 1`; the run `main(1) -> rec(1) -> rec(0)` spends
   `64 + 32 + 32 = 128 > 96` and takes `calls_fault`. So `ResProof ... 96 -> Keep_B ... 96`
   cannot hold for a genuine P2 `p`. This is a specification defect, not a missing lemma.
2. **`RequiresToy` does not constrain the invocation.** It ignores `inv.arguments` and
   `inv.result`; its second parameter is a free list (`StackMachine.antt:278-282`). Even for
   P0/P1/P3 (whose code ignores arguments) the theorem must relate the run's entry arguments
   to the row's arguments; for P2 it is fatal. The `has_res` signature in
   `m1-status.md:228` does not repair this.
3. **No `InToy`/`Program`-to-`CodeTable` relation exists.** `Res`/`ResProof` are over a
   `CodeTable` function (`ResJudge.antt:28-29`, `:52-63`); `StackStep` enters the denotation
   `enter p` (`StackMachine.antt:76-90`); nothing ties the two. `CodeTable` ignores
   `callee.generic_args` and `result`, both of which `enter`/`denotation` use
   (`Program.antt:33-42`, `Denotation.antt:295-304`). A `ResProof` for `code` therefore says
   nothing about runs of `p` without a new `InToy p code`.
4. **`ResProof` carries no claim content.** `K` is a parameter of the record
   (`ResJudge.antt:58`) but no field or constructor uses it (`:60-63`, `:33-48`). `P0`–P3
   pass `K_toy` (`Toy.antt:143-149` etc.) but `K_toy.ensures = status ≡ zero`
   (`Toy.antt:60-68`) is never proved by `Res`. For the concrete code tables every leaf is
   `ret0` (`Toy.antt:33-37`, `:93-114`), so a concrete `InToy` can supply the fact; a generic
   `ResProof w code K_toy B` cannot. The status's `ResProof` story overstates what the record
   proves.
5. **The total clause is not derivable from `FairB`.** `FairB` is weak progress, not
   termination (`StackMachine.antt:246-250`); `Runs_B` is `Starts_B × FairB` (`:261-263`);
   a run with infinitely many actual moves satisfies `FairB` and has no `Ends`
   (`:273-275`). `ResProof` has no fuel/size bound, and `Res`'s `d_call` continuation is an
   arbitrary function (`ResJudge.antt:42-48`), so a generic finite-derivation termination
   measure is not available. The clause is not vacuous (`K_toy.total = some usual_assumptions`,
   `Toy.antt:65`), but it is unproved and needs new data (a `ResFuel`/`ToyRes` certificate or a
   per-invocation termination proof). Even then, `MayEndAs _ (aborted _) _ = Unit`
   (`Guarantee.antt:71`) means the ending can be an allowed abort, not a normal return.
6. **`Allow`/`allow_spend` is not a guarded spend at the primitive level.** `allow_spend`'s
   type has `w ≤ m` (`Allow.antt:23-26`) but its body is `change T 0 m (m - w)` and the `le`
   argument is unused (`Allow.antt:27`). `RattleSep.Ghost.change` is the unconditional
   variable update (`logic/sep/src/Ghost.antt:98-101`, derived from `Table.change` at
   `logic/assertions/src/Ghost.antt:33-34`), and it remains importable. The library declares
   no restore lemma, but the trusted parameter law can restore/inflate any value. The `spend`
   field of `d_call` is never consumed by any inversion or soundness lemma
   (`Toy.antt:314-358`), so the ghost algebra is decorative for the current theorems.
7. **`valid_sound` is not a fault-freedom or `Keep_B` soundness theorem.** It constrains only
   live `ToyRun` states (`Check.antt:614-625`); `StateGood` at a `toy_fault` state is
   `Unit` (`:423`), `toy_stop` is terminal (`:381-384`), so a faulting run satisfies
   `valid_sound`. It does not use `Valid.frame` (`:100-102`) or `Valid.probe` (`:80-83`);
   only `first`, `offsets`, `local`, `targets` are consumed (`:425-429`, `:518-528`,
   `:431-476`, `:579-611`). `NoCallFault` (`:403-406`) is defined but unconnected.
   `valid_sound` is about a flat `ToyState` machine, not `RunB`/`StackStep`; it cannot be
   connected to `Keep_B` without a new compile/refinement relation.
8. **The probe witness is weaker than the design.** `GapsOK` only requires
   `k ≤ prev + 4096` (`Check.antt:54-56`), not monotonicity; a non-monotone sequence such as
   `ks = [4096, 4095]` with `imm = 8191` satisfies it while never touching page 0. `TouchSeq`
   and `ProbeWitness` have no monotonicity field (`:45-50`, `:68-76`). The `Avoids` branch
   condition is fine, but the page-coverage condition is not. `valid_sound` does not consume
   the witness anyway.

Severity shorthand used below: **C** critical (blocks the central theorem or makes a stated
type false), **H** high (strong logical/coverage gap), **M** medium (model/claim mismatch),
**L** low (hygiene/naming).

| ID | Severity | Definition/area | One-line issue |
|---|---|---|---|
| C1 | Critical | `ResProof`/`Res` | `K` is inert; no claim/`ensures`/`total` content |
| C2 | Critical | `RequiresToy` | ignores `inv.arguments` and `inv.result`; `args` is free |
| C3 | Critical | `ResProof` vs `Keep_B` | one root `args` cannot cover all `RequiresToy` args; P2 counterexample at `B=96` |
| C4 | Critical | `InToy`/`CodeTable`/`Program` | no relation between `ResProof` and `enter p`; no `InToy` |
| C5 | Critical | `Keep_B` total clause | `FairB` is progress, not termination; no `ResFuel` in `ResProof` |
| H1 | High | `Allow`/`allow_spend` | `le` unused; trusted `change` is unconditional; `spend` never consumed |
| H2 | High | `valid_sound` | live-state invariant only; faulted runs pass; `frame`/`probe` unused; no `Keep_B` link |
| H3 | High | `GapsOK`/`ProbeWitness` | non-monotone gaps; no page-coverage theorem; witness not consumed by soundness |
| H4 | High | `StackStep.used_eq` | `calls_fault` preserves the arithmetic invariant, but it is unstated/unproved; `returns` accepts arbitrary `fr` |
| H5 | High | `Res`/`ResRow` | root-only row; no callee rows; `need` is only an upper bound; no `enough` premise |
| M1 | Medium | `StackStep.reserves`/`Res.d_reserve` | any `Room` accepted; `for_tables` has both a normal and an exhaust step; status says only `table_exhausts` |
| M2 | Medium | `Valid` | offsets only for listed PCs; `push`/`sub` at the last PC can exceed `φ`; no ret/closure/progress condition |
| M3 | Medium | `ToyStep.t_ret` | no `d ≡ zero` premise, unlike `StepOK.ret`; toy operational deviation |
| M4 | Medium | `certN1`/`N1_rejected` | fixture `δ` is wrong versus the design's N1; proof only uses `probe` |
| M5 | Medium | `FairB`/`Runs_B` | weak progress, not `IsFair`; not termination; `project_run_of_runs` ignores `Runs_B` |
| M6 | Medium | `Starts_B`/`entry_le` | status frames this as a gap; it is not a conflict, but the first-move/args link is missing |
| M7 | Medium | truncated subtraction guards | `entry_need`/`fits` guards are sibling record fields, not attached to `B - w 0`/`pc - length ks` |
| M8 | Medium | `Keep_B`/`MayEndAs` | allowed aborts make the total clause weak; `faulted`/`user_abort` are empty, not `Unit` |
| M9 | Medium | `project_run`/`ErasedRun` | local state/step shape; no `Starts`/`IsFair`/`Terminates`; `runs` argument unused |
| L1 | Low | hygiene | unused imports, duplicate option helpers, unused `hx`/`h1`/`h2`, stale `res_call` comment |

---

## (b) Declaration inventory

Counting convention used by the checker and by the claimed totals: one count per top-level
`abbrev`, `pub abbrev`, `data`, `pub data`, `record`, or `pub record`. `mod`/section headers,
`pub mod` re-exports, `use` lines, data constructors, and record fields are **not** counted.
The counts below use that convention; the "not counted" column records what the convention
excludes. The checker's output (section (g)) admits exactly these counts.

### Count reconciliation

| Module | Claimed (`m1-status.md:36-38`) | Counted here | Delta | Not counted by the convention |
|---|---:|---:|---:|---|
| Allow | 2 | 2 | 0 | 2 `mod`s (`Allow.antt:9,16`) |
| Check | 80 | 80 | 0 | 31 constructors, 25 record fields, 1 `mod` header |
| Lib | 0 | 0 | 0 | 5 `pub mod` re-exports (`Lib.antt:6-10`) |
| ResJudge | 4 | 4 | 0 | 4 `Res` constructors, 6 record fields, 2 `mod` headers |
| StackMachine | 33 | 33 | 0 | 12 constructors, 8 record fields |
| Toy | 61 | 61 | 0 | 2 `mod` headers (`Toy.antt:7,116`); no data/record |
| **Total** | **180** | **180** | **0** | — |

The claimed per-module totals are exact under this convention. Counting constructors/fields
would change the totals (for example, `Check` has 11+2+2+14+2 = 31 constructors and
4+7+6+4+4 = 25 fields), but that is not what the checker's "declaration(s) admitted" counts.

### Allow.antt (2/2)

| # | Line | Name | Type signature |
|---:|---:|---|---|
| 1 | 18 | `Allow` | `abbrev pub Allow : Table ℕ → ℕ → Assertion` (`Allow T n = variable T 0 whole n`, line 19) |
| 2 | 23 | `allow_spend` | `pub allow_spend : (T : Table ℕ) {m w : ℕ} → w ≤ m → Allow T m ⊢ upd (Allow T (m - w))` |

### ResJudge.antt (4/4)

| # | Line | Name | Type signature |
|---:|---:|---|---|
| 1 | 28 | `CodeTable` | `abbrev pub CodeTable : Type 0`; `(g : FunctionId) → List Value → Tree (Op ⊕ Call) Value` (line 29) |
| 2 | 33 | `Res` | `pub data Res (w : FunctionId → ℕ) (code : CodeTable) : (g : FunctionId) → (n : ℕ) → Tree (Op ⊕ Call) Value → Type (𝓁 + 2)` |
| 3 | 52 | `ResRow` | `pub record ResRow (w) (code) (g : FunctionId) (args : List Value) : Type (𝓁 + 2)`; fields `need : ℕ` (54), `body : (n) → need ≤ n → Res w code g n (code g args)` (55) |
| 4 | 58 | `ResProof` | `pub record ResProof (w) (code) (K : Claim {0, 0}) (B : ℕ) : Type (𝓁 + 2)`; fields `args : List Value` (60), `row0 : ResRow w code 0 args` (61), `entry_le : w 0 ≤ B` (62), `entry_need : row0.need ≤ B - w 0` (63) |

Not counted: `Res` constructors `d_ret` (35), `d_reserve` (36), `d_choose` (39), `d_call` (42).

### StackMachine.antt (33/33)

| # | Line | Name | Type signature |
|---:|---:|---|---|
| 1 | 34 | `ActiveFrame` | `abbrev pub ActiveFrame : Type 0`; `(id : FunctionId) × ℕ` (35) |
| 2 | 38 | `frame_sum` | `abbrev pub frame_sum : List ActiveFrame → ℕ` |
| 3 | 42 | `StackThread` | `pub record StackThread : Type 0`; fields `thread : Thread` (43), `frames : List ActiveFrame` (44), `used : ℕ` (45) |
| 4 | 47 | `used_eq` | `abbrev pub used_eq : StackThread → Type 0`; `st.used ≡ frame_sum st.frames` (48) |
| 5 | 50 | `stack_new` | `abbrev pub stack_new : (inv : Invocation) → StackThread` |
| 6 | 54 | `StackState` | `pub data StackState : Type 0`; `live : StackThread → World → StackState` (55), `halted : Outcome → List Event → StackState` (56), `stack_fault : StackThread → StackState` (57) |
| 7 | 61 | `StackStep` | `pub data StackStep (p : Program) (w : FunctionId → ℕ) (B : ℕ) : StackState → StackState → Type 0`; constructors `chooses` (62), `reserves` (69), `calls` (76), `calls_fault` (91), `returns` (106), `halts` (122), `table_exhausts` (127) |
| 8 | 134 | `erase` | `abbrev pub erase : StackState → Option State` |
| 9 | 140 | `some_is` | `some_is : {A : Type 0} → A → Option A → Type 0` |
| 10 | 144 | `some_inj` | `some_inj : {A : Type 0} {x y : A} → some x ≡ some y → x ≡ y` |
| 11 | 148 | `none_is` | `none_is : {A : Type 0} → Option A → Type 0` |
| 12 | 152 | `no_none_some` | `no_none_some : {A : Type 0} {x : A} → none ≡ some x → ⊥` |
| 13 | 157 | `transport` | `transport : {p : Program} {a a' b b' : State} → a ≡ a' → b ≡ b' → Step p a' b' → Step p a b` |
| 14 | 163 | `project_step` | `project_step : {p} {w} {B} {s s'} → StackStep p w B s s' → (a b : State) → erase s ≡ some a → erase s' ≡ some b → Step p a b` |
| 15 | 225 | `StepB` | `pub data StepB (p) (w) (B) : StackState → StackState → Type 0`; `actual` (226), `stutter` (227) |
| 16 | 229 | `IsMove` | `abbrev pub IsMove : {p} {w} {B} {a b} → (step : StepB p w B a b) → Type 0` |
| 17 | 235 | `RunB` | `pub record RunB (p) (w) (B) (inv : Invocation) : Type 0`; fields `state : ℕ → StackState` (236), `step : (time) → StepB p w B (state time) (state (suc time))` (237) |
| 18 | 240 | `Live` | `abbrev pub Live : StackState → Type 0` |
| 19 | 246 | `FairB` | `pub record FairB {p} {w} {B} {inv} (r : RunB p w B inv) : Type 0`; field `to_thread : (now : ℕ) → (later : ℕ) × (now ≤ later) × ((s : StackState) → r.state later ≡ s → Live s → IsMove (r.step later))` (248-250) |
| 20 | 252 | `Starts_B` | `abbrev pub Starts_B : (p : Program) → (inv : Invocation) → StackState → Type 0` |
| 21 | 261 | `Runs_B` | `abbrev pub Runs_B : (p) → (w) → (B) → (inv) → RunB p w B inv → Type 0`; `Starts_B p inv (r.state 0) × FairB r` (263) |
| 22 | 265 | `NoStackFault` | `abbrev pub NoStackFault : {p} {w} {B} {inv} → (r : RunB p w B inv) → Type 0`; `(time) (st) → ¬ (r.state time ≡ stack_fault st)` (267) |
| 23 | 269 | `NoStackAbort` | `abbrev pub NoStackAbort : {p} {w} {B} {inv} → (r : RunB p w B inv) → Type 0`; `(time) (trace) → ¬ (r.state time ≡ halted (aborted stack_overflow) trace)` (271) |
| 24 | 273 | `Ends` | `abbrev pub Ends : {p} {w} {B} {inv} → RunB p w B inv → (outcome : Outcome) → (trace : List Event) → Type 0`; `(time) × (r.state time ≡ halted outcome trace)` (275) |
| 25 | 278 | `RequiresToy` | `abbrev pub RequiresToy : Invocation → List Value → Type 0` |
| 26 | 285 | `Keep_B` | `abbrev pub Keep_B : (p : Program) → (w : FunctionId → ℕ) → (K : Claim {0, 0}) → (B : ℕ) → Type 0` |
| 27 | 299 | `erased_some` | `erased_some : (s : StackState) → ((st : StackThread) → s ≡ stack_fault st → ⊥) → (a : State) × (erase s ≡ some a)` |
| 28 | 307 | `erased_same` | `erased_same : (s : StackState) (h1 h2 : ...) → (erased_some s h1).0 ≡ (erased_some s h2).0` |
| 29 | 315 | `ErasedAt` | `ErasedAt : {p} {w} {B} {inv} → (r : RunB p w B inv) → NoStackFault r → (t : ℕ) → State` |
| 30 | 320 | `stepB_erased` | `stepB_erased : {p} {w} {B} {s s'} → (sb : StepB p w B s s') → (nf_s : ...) → (nf_s' : ...) → Step p (erased_some s nf_s).0 (erased_some s' nf_s').0` |
| 31 | 335 | `ErasedRun` | `pub record ErasedRun (p : Program) : Type 0`; fields `state : ℕ → State` (336), `step : (t) → Step p (state t) (state (suc t))` (337) |
| 32 | 339 | `project_run` | `project_run : {p} {w} {B} {inv} → (r : RunB p w B inv) → NoStackFault r → ErasedRun p` |
| 33 | 347 | `project_run_of_runs` | `project_run_of_runs : {p} {w} {B} {inv} → (r : RunB p w B inv) → Runs_B p w B inv r → NoStackFault r → ErasedRun p` |

### Toy.antt (61/61)

Outside the section (`Toy.antt:7`), 18 declarations:

| # | Line | Name | Type signature |
|---:|---:|---|---|
| 1 | 30 | `u8c` | `abbrev u8c : Concrete`; `scalar (Ty.int u8)` (31) |
| 2 | 33 | `ret0v` | `abbrev ret0v : Value`; `Value.int u8 (pos zero)` (34) |
| 3 | 36 | `ret0` | `abbrev ret0 : Tree (Op ⊕ Call) Value`; `pure ret0v` (37) |
| 4 | 39 | `callee_of` | `abbrev callee_of : FunctionId → Callee` |
| 5 | 42 | `call_tree` | `abbrev call_tree : (g : FunctionId) (args : List Value) → (next : Value → Tree (Op ⊕ Call) Value) → Tree (Op ⊕ Call) Value` |
| 6 | 46 | `frame` | `abbrev frame : Tree (Op ⊕ Call) Value → Tree (Op ⊕ Call) Value` |
| 7 | 50 | `toy_w` | `abbrev toy_w : FunctionId → ℕ`; 0→64, 1→32, 2→48, 3→32, 4→40, 5→24, other→0 (51-57) |
| 8 | 60 | `K_toy` | `abbrev K_toy : Claim {0, 0}`; `always = λ _. Unit {0}`, `ensures = λ status _. status ≡ zero`, `may_panic = false`, `total = some usual_assumptions`, `detaches = false`, `limit = none` (61-68) |
| 9 | 71 | `loop_step` | `abbrev loop_step : Tree (Op ⊕ Call) Value → Tree (Op ⊕ Call) Value` |
| 10 | 74 | `loop1` | `abbrev loop1 : Tree (Op ⊕ Call) Value` |
| 11 | 77 | `loop2` | `abbrev loop2 : Tree (Op ⊕ Call) Value` |
| 12 | 80 | `loop3` | `abbrev loop3 : Tree (Op ⊕ Call) Value` |
| 13 | 84 | `p3_at` | `abbrev p3_at : ℕ → Tree (Op ⊕ Call) Value` |
| 14 | 88 | `p3_next` | `abbrev p3_next : Choice (fin 1) → Tree (Op ⊕ Call) Value` |
| 15 | 93 | `codeP0` | `abbrev codeP0 : CodeTable` |
| 16 | 98 | `codeP1` | `abbrev codeP1 : CodeTable` |
| 17 | 103 | `codeP2` | `abbrev codeP2 : CodeTable` |
| 18 | 110 | `codeP3` | `abbrev codeP3 : CodeTable` |

Inside `mod _ ⦃R : Resources⦄ (T : Table ℕ)` (`Toy.antt:116`), 43 declarations:

| # | Line | Name | Type signature |
|---:|---:|---|---|
| 19 | 118 | `ret0_res` | `(code : CodeTable) (g : FunctionId) (n : ℕ) → Res T toy_w code g n ret0` |
| 20 | 122 | `frame_res` | `(code) (g) (n) (t) → Res T toy_w code g n t → Res T toy_w code g n (frame t)` |
| 21 | 127 | `leaf_res` | `(code) (g) (n) → Res T toy_w code g n (frame ret0)` |
| 22 | 133 | `rowP0` | `ResRow T toy_w codeP0 0 []` |
| 23 | 143 | `P0` | `(B : ℕ) → 96 ≤ B → ResProof T toy_w codeP0 K_toy B` |
| 24 | 153 | `loop1_res` | `(n : ℕ) → Res T toy_w codeP1 2 n loop1` |
| 25 | 156 | `loop2_res` | `(n : ℕ) → Res T toy_w codeP1 2 n loop2` |
| 26 | 159 | `loop3_res` | `(n : ℕ) → Res T toy_w codeP1 2 n loop3` |
| 27 | 162 | `rowP1` | `ResRow T toy_w codeP1 0 []` |
| 28 | 172 | `P1` | `(B : ℕ) → 112 ≤ B → ResProof T toy_w codeP1 K_toy B` |
| 29 | 182 | `rec_need` | `ℕ → ℕ` |
| 30 | 186 | `rec_need_eq` | `(x : ℕ) → rec_need x ≡ 32 * x` |
| 31 | 190 | `rec_body` | `(x : ℕ) (n : ℕ) → rec_need x ≤ n → Res T toy_w codeP2 3 n (codeP2 3 [ Value.int u8 (pos x) ])` |
| 32 | 200 | `rec_row` | `(x : ℕ) → ResRow T toy_w codeP2 3 [ Value.int u8 (pos x) ]` |
| 33 | 206 | `rowP2` | `(x : ℕ) → ResRow T toy_w codeP2 0 [ Value.int u8 (pos x) ]` |
| 34 | 217 | `P2` | `(x : ℕ) → x < 256 → (B : ℕ) → 64 + (x + 1) * 32 ≤ B → ResProof T toy_w codeP2 K_toy B` |
| 35 | 228 | `p3_call4` | `(n : ℕ) → 40 ≤ n → Res T toy_w codeP3 0 n (call_tree 4 [] (λ _. ret0))` |
| 36 | 234 | `p3_call5` | `(n : ℕ) → 24 ≤ n → Res T toy_w codeP3 0 n (call_tree 5 [] (λ _. ret0))` |
| 37 | 240 | `p3_branch_res` | `(n : ℕ) → 40 ≤ n → (c : Choice (fin 1)) → Res T toy_w codeP3 0 n (p3_next c)` |
| 38 | 247 | `rowP3` | `ResRow T toy_w codeP3 0 []` |
| 39 | 254 | `P3` | `(B : ℕ) → 104 ≤ B → ResProof T toy_w codeP3 K_toy B` |
| 40 | 264 | `res_root` | `{w} {code} {g} {n} {t} → Res T w code g n t → Node (Op ⊕ Call) Value (Tree (Op ⊕ Call) Value)` |
| 41 | 274 | `res_root_eq` | `{w} {code} {g} {n} {t} → (r : Res T w code g n t) → root t ≡ res_root r` |
| 42 | 284 | `node_tag` | `{X : Type 0} → Node (Op ⊕ Call) Value X → ℕ` |
| 43 | 291 | `reserve_child` | `Node (Op ⊕ Call) Value (Tree (Op ⊕ Call) Value) → Tree (Op ⊕ Call) Value` |
| 44 | 296 | `call_obs_id` | `Node (Op ⊕ Call) Value (Tree (Op ⊕ Call) Value) → FunctionId` |
| 45 | 300 | `Res_at_reserve` | `{w} {code} {g} {n} {t} {next : Unit {0} → Tree ...} → (r : Res ...) → res_root r ≡ op (inl (reserve for_frame)) next → Res T w code g n (next tt)` |
| 46 | 314 | `Res_at_call` | `{w} {code} {g} {n} {t} {h} → (r : Res ...) → res_root r ≡ op (inr (call (callee_of h) [] u8c)) (λ _. ret0) → w h ≤ n` |
| 47 | 327 | `call_obs_callee` | `Node (Op ⊕ Call) Value (Tree ...) → Callee` |
| 48 | 332 | `call_obs_args` | `Node (Op ⊕ Call) Value (Tree ...) → List Value` |
| 49 | 337 | `Res_at_call_full` | `{w} {code} {g} {n} {t} {callee} {args} {result} {next} → (r : Res ...) → res_root r ≡ op (inr (call callee args result)) next → (w callee.id ≤ n) × Res T w code callee.id (n - w callee.id) (code callee.id args)` |
| 50 | 360 | `P0_need` | `(args : List Value) (n : ℕ) → Res T toy_w codeP0 0 n (codeP0 0 args) → 32 ≤ n` |
| 51 | 375 | `P0_threshold` | `(B : ℕ) → ResProof T toy_w codeP0 K_toy B → 96 ≤ B` |
| 52 | 383 | `P1_need` | `(args) (n) → Res T toy_w codeP1 0 n (codeP1 0 args) → 48 ≤ n` |
| 53 | 398 | `P1_threshold` | `(B) → ResProof T toy_w codeP1 K_toy B → 112 ≤ B` |
| 54 | 406 | `arity_tag` | `Node (Op ⊕ Call) Value (Tree ...) → ℕ` |
| 55 | 411 | `choose_zero_child` | `Node (Op ⊕ Call) Value (Tree ...) → Tree ...` |
| 56 | 416 | `p3_c0` | `Choice (fin 1)` |
| 57 | 419 | `Res_at_choose_zero` | `{w} {code} {g} {n} {t} {next : Choice (fin 1) → Tree ...} → (r : Res ...) → res_root r ≡ choose (fin 1) next → Res T w code g n (next p3_c0)` |
| 58 | 437 | `P3_need` | `(args) (n) → Res T toy_w codeP3 0 n (codeP3 0 args) → 40 ≤ n` |
| 59 | 457 | `P3_threshold` | `(B) → ResProof T toy_w codeP3 K_toy B → 104 ≤ B` |
| 60 | 467 | `P2_need` | `(x : ℕ) (n : ℕ) → Res T toy_w codeP2 3 n (codeP2 3 [ Value.int u8 (pos x) ]) → 32 * x ≤ n` |
| 61 | 489 | `P2_threshold_args` | `(B : ℕ) (x : ℕ) (p : ResProof T toy_w codeP2 K_toy B) → (p.args ≡ [ Value.int u8 (pos x) ]) → 64 + (x + 1) * 32 ≤ B` |

### Check.antt (80/80)

| # | Line | Name | Type signature |
|---:|---:|---|---|
| 1 | 17 | `Instr` | `pub data Instr : Type 0`; `nop`, `push`, `pop`, `sub imm`, `add imm`, `touch k`, `call_direct g`, `call_indirect site`, `jmp pc`, `jcc pc`, `ret` (18-28) |
| 2 | 30 | `Cert` | `pub record Cert : Type 0`; `φ : FunctionId → ℕ` (31), `δ : FunctionId → ℕ → Option ℕ` (32), `probes : FunctionId → ℕ → Option (List ℕ)` (33), `targets : FunctionId → ℕ → List FunctionId` (34) |
| 3 | 37 | `In` | `pub data In (x : A) : List A → Type 0`; `here` (38), `there` (39) |
| 4 | 41 | `not_in_nil` | `{A : Type 0} {x : A} → ¬ In x []` |
| 5 | 45 | `TouchSeq` | `(cert : Cert) (f : FunctionId) (d : ℕ) → List Instr → ℕ → List ℕ → Type 0` |
| 6 | 54 | `GapsOK` | `(imm prev : ℕ) → List ℕ → Type 0` |
| 7 | 59 | `AvoidsOne` | `Instr → (q pc : ℕ) → Type 0` |
| 8 | 64 | `Avoids` | `List Instr → (q pc : ℕ) → Type 0` |
| 9 | 68 | `ProbeWitness` | `pub record ProbeWitness (cert) (f) (pc imm d : ℕ) (code : List Instr) : Type 0`; `ks` (70), `same : cert.probes f pc ≡ some ks` (71), `nonempty : zero < length ks` (72), `fits : length ks ≤ pc` (73), `touches : TouchSeq cert f d code (pc - length ks) ks` (74), `gaps : GapsOK imm zero ks` (75), `avoids : Avoids code (pc - length ks) pc` (76) |
| 10 | 80 | `ProbeOK` | `List Instr → Cert → FunctionId → ℕ → ℕ → Instr → Type 0`; `sub imm` with `4096 ≤ imm` demands `ProbeWitness` (81-83) |
| 11 | 86 | `StepOK` | `Cert → FunctionId → ℕ → ℕ → Instr → Type 0` |
| 12 | 100 | `FrameOK` | `Cert → FunctionId → ℕ → ℕ → Instr → Type 0`; `touch k` ⇒ `d + k + 8 ≤ cert.φ f` (101) |
| 13 | 105 | `Valid` | `pub record Valid (code : FunctionId → List Instr) (table : List FunctionId) (cert : Cert) : Type 0`; `first` (107), `offsets` (108), `local` (112), `frame` (117), `probe` (122), `targets` (127) |
| 14 | 134 | `codeN1` | `FunctionId → List Instr` |
| 15 | 138 | `certN1` | `Cert`; `φ = 8192`, `δ = λ _ _. some zero`, `probes = none`, `targets = []` (139-144) |
| 16 | 147 | `some_is` | `{A : Type 0} → A → Option A → Type 0` |
| 17 | 151 | `some_inj` | `{A : Type 0} {x y : A} → some x ≡ some y → x ≡ y` |
| 18 | 155 | `none_is` | `{A : Type 0} → Option A → Type 0` |
| 19 | 159 | `no_none_some` | `{A : Type 0} {x : A} → none ≡ some x → ⊥` |
| 20 | 163 | `N1_at` | `get_elem? (codeN1 6) zero ≡ some (sub 8192)` |
| 21 | 168 | `N1_rejected` | `¬ Valid codeN1 [] certN1` |
| 22 | 176 | `codeInd` | `FunctionId → List Instr` |
| 23 | 180 | `in5` | `In 5 [ 4, 5 ]` |
| 24 | 183 | `target_closure` | `{code} {table} {cert} → Valid code table cert → (pc site : ℕ) → get_elem? (code 0) pc ≡ some (call_indirect site) → (g) → In g table → In g (cert.targets 0 pc)` |
| 25 | 190 | `not_5_4` | `¬ (5 ≡ 4)` |
| 26 | 193 | `not_in_5_4` | `¬ In 5 [ 4 ]` |
| 27 | 199 | `certDrop` | `Cert`; `φ = zero`, `δ = some zero`, `probes = none`, `targets = [4]` (200-205) |
| 28 | 207 | `codeIndAt` | `get_elem? (codeInd zero) zero ≡ some (call_indirect zero)` |
| 29 | 210 | `drop_rejected` | `¬ Valid codeInd [ 4, 5 ] certDrop` |
| 30 | 215 | `codeJump` | `FunctionId → List Instr`; function 6 = `[ jmp 1, touch 4096, sub 8192 ]` (216) |
| 31 | 219 | `jump_probe_rejected_d` | `(d : ℕ) (cert : Cert) → ProbeWitness cert 6 2 8192 d (codeJump 6) → ⊥` |
| 32 | 226 | `jump_probe_rejected` | `(cert : Cert) → ProbeWitness cert 6 2 8192 zero (codeJump 6) → ⊥` |
| 33 | 230 | `jump_valid_rejected` | `(cert : Cert) (d : ℕ) → Valid codeJump [] cert → cert.δ 6 2 ≡ some d → ⊥` |
| 34 | 239 | `jump_valid_rejected_all` | `(cert : Cert) → Valid codeJump [] cert → ⊥` |
| 35 | 248 | `ToyCaller` | `pub record ToyCaller : Type 0`; `fn` (249), `pc` (250), `depth` (251), `used` (252) |
| 36 | 254 | `ToyState` | `pub data ToyState : Type 0`; `toy_live f pc depth used callers` (255), `toy_fault f pc depth used callers` (257) |
| 37 | 260 | `ToyLive` | `ToyState → Type 0` |
| 38 | 264 | `ToyFaulted` | `ToyState → Type 0` |
| 39 | 268 | `toy_fn` | `ToyState → FunctionId` |
| 40 | 272 | `toy_pc` | `ToyState → ℕ` |
| 41 | 276 | `toy_depth` | `ToyState → ℕ` |
| 42 | 280 | `toy_used` | `ToyState → ℕ` |
| 43 | 284 | `caller_of` | `(fn : FunctionId) → (pc : ℕ) → (depth : ℕ) → (used : ℕ) → ToyCaller` |
| 44 | 287 | `ToyStep` | `pub data ToyStep (code) (table) (cert) (B) : Option FunctionId → ToyState → ToyState → Type 0`; 14 constructors `t_nop` (289), `t_push` (294), `t_pop` (299), `t_sub` (304), `t_add` (309), `t_touch` (314), `t_call_direct_ok` (319), `t_call_direct_fault` (327), `t_call_indirect_ok` (335), `t_call_indirect_fault` (344), `t_jmp` (353), `t_jcc_fall` (358), `t_jcc_take` (363), `t_ret` (368) |
| 45 | 375 | `ToyMove` | `pub data ToyMove (code) (table) (cert) (B) : Option FunctionId → ToyState → ToyState → Type 0`; `toy_move` (377), `toy_stop` (381) |
| 46 | 387 | `toy_start` | `ToyState`; `toy_live zero zero zero zero []` (388) |
| 47 | 390 | `ToyRun` | `pub record ToyRun (code) (table) (cert) (B) : Type 0`; `state : ℕ → ToyState` (392), `resolved : ℕ → Option FunctionId` (393), `step : (t) → ToyMove code table cert B (resolved t) (state t) (state (suc t))` (394), `starts : state zero ≡ toy_start` (395) |
| 48 | 397 | `resolves_at` | `{code} {table} {cert} {B} → (r : ToyRun code table cert B) → (t : ℕ) → (g : FunctionId) → Type 0`; `r.resolved t ≡ some g` (401) |
| 49 | 403 | `NoCallFault` | `{code} {table} {cert} {B} → (r : ToyRun code table cert B) → Type 0`; `(t) → ToyFaulted (r.state t) → ⊥` (406) |
| 50 | 409 | `CallerGood` | `(cert : Cert) → (B : ℕ) → (c : ToyCaller) → Type 0`; `cert.δ c.fn c.pc ≡ some c.depth` × `c.used ≤ B` (411-412) |
| 51 | 414 | `CallersGood` | `(cert : Cert) → (B : ℕ) → List ToyCaller → Type 0` |
| 52 | 418 | `StateGood` | `(cert : Cert) → (B : ℕ) → ToyState → Type 0`; live: δ/depth, `u ≤ B`, `CallersGood` (419-422); fault: `Unit {0}` (423) |
| 53 | 425 | `good_init` | `{code} {table} {cert} {B} → Valid code table cert → StateGood cert B toy_start` |
| 54 | 431 | `step_good` | `{code} {table} {cert} {B} → Valid code table cert → {res} {s s'} → ToyStep code table cert B res s s' → StateGood cert B s → StateGood cert B s'` |
| 55 | 478 | `good_step` | `{code} {table} {cert} {B} → Valid code table cert → {res} {s s'} → ToyMove code table cert B res s s' → StateGood cert B s → StateGood cert B s'` |
| 56 | 488 | `good_at` | `{code} {table} {cert} {B} → Valid code table cert → (r : ToyRun code table cert B) → (t : ℕ) → StateGood cert B (r.state t)` |
| 57 | 498 | `step_at` | `{code} {table} {cert} {B} {res} {s s'} → ToyStep code table cert B res s s' → (i : Instr) × (get_elem? (code (toy_fn s)) (toy_pc s) ≡ some i)` |
| 58 | 518 | `offset_le` | `{code} {table} {cert} {B} → (v : Valid code table cert) → {f} {pc} {d} {i} → get_elem? (code f) pc ≡ some i → cert.δ f pc ≡ some d → d ≤ cert.φ f` |
| 59 | 530 | `live_not_fault` | `{s : ToyState} → ToyLive s → ToyFaulted s → ⊥` |
| 60 | 534 | `state_delta` | `{cert} {B} {s} → StateGood cert B s → ToyLive s → cert.δ (toy_fn s) (toy_pc s) ≡ some (toy_depth s)` |
| 61 | 541 | `state_used` | `{cert} {B} {s} → StateGood cert B s → ToyLive s → toy_used s ≤ B` |
| 62 | 547 | `move_depth` | `{code} {table} {cert} {B} {res} {s s'} → Valid code table cert → ToyMove code table cert B res s s' → StateGood cert B s → ToyLive s → (cert.δ (toy_fn s) (toy_pc s) ≡ some (toy_depth s)) × (toy_depth s ≤ cert.φ (toy_fn s))` |
| 63 | 561 | `valid_depth` | `{code} {table} {cert} {B} → Valid code table cert → (r : ToyRun) → (t) → ToyLive (r.state t) → (δ ... ≡ some depth) × (depth ≤ φ ...)` |
| 64 | 571 | `valid_used` | `{code} {table} {cert} {B} → Valid code table cert → (r : ToyRun) → (t) → ToyLive (r.state t) → toy_used (r.state t) ≤ B` |
| 65 | 579 | `step_targets` | `{code} {table} {cert} {B} {s s'} {g} → Valid code table cert → (st : ToyStep code table cert B (some g) s s') → In g table → In g (cert.targets (toy_fn s) (toy_pc s))` |
| 66 | 593 | `move_targets` | `{code} {table} {cert} {B} {res} {s s'} {g} → Valid code table cert → ToyMove code table cert B res s s' → res ≡ some g → In g table → In g (cert.targets (toy_fn s) (toy_pc s))` |
| 67 | 605 | `valid_targets` | `{code} {table} {cert} {B} → Valid code table cert → (r : ToyRun) → (t) (g) → resolves_at r t g → In g table → In g (cert.targets (toy_fn (r.state t)) (toy_pc (r.state t)))` |
| 68 | 614 | `valid_sound` | `{code} {table} {cert} {B} → Valid code table cert → (r : ToyRun) → ((t) → ToyLive → δ/depth × depth ≤ φ) × ((t) → ToyLive → used ≤ B) × ((t) (g) → resolves_at → In table → In targets)` |
| 69 | 629 | `fixtDelta` | `FunctionId → ℕ → Option ℕ`; 0→0, 1→0, 2→8192, 3→0, else none (630-634) |
| 70 | 636 | `fixtProbes` | `FunctionId → ℕ → Option (List ℕ)`; `some [4096]` (637) |
| 71 | 639 | `fixtCert` | `Cert`; `φ = 8192`, `δ = fixtDelta`, `probes = fixtProbes`, `targets = []` (640-645) |
| 72 | 647 | `codePosFixt` | `FunctionId → List Instr`; `[ touch 4096, sub 8192, add 8192, ret ]` (648) |
| 73 | 650 | `FixtCheck` | `(f : FunctionId) (pc : ℕ) (i : Instr) → Type 0`; δ/offset × StepOK × FrameOK × ProbeOK (651-655) |
| 74 | 657 | `fixt_probe_witness` | `(f : FunctionId) → ProbeWitness fixtCert f 1 8192 zero (codePosFixt f)` |
| 75 | 669 | `fixtCheck4` | `(f) (p) (i) → get_elem? [] p ≡ some i → FixtCheck f (suc (suc (suc (suc p)))) i` |
| 76 | 674 | `fixtCheck3` | `(f) (p) (i) → get_elem? [ ret ] p ≡ some i → FixtCheck f (suc (suc (suc p))) i` |
| 77 | 682 | `fixtCheck2` | `(f) (p) (i) → get_elem? [ add 8192, ret ] p ≡ some i → FixtCheck f (suc (suc p)) i` |
| 78 | 690 | `fixtCheck1` | `(f) (p) (i) → get_elem? [ sub 8192, add 8192, ret ] p ≡ some i → FixtCheck f (suc p) i` |
| 79 | 698 | `fixtCheck` | `(f) (pc) (i) → get_elem? (codePosFixt f) pc ≡ some i → FixtCheck f pc i` |
| 80 | 705 | `fixtValid` | `Valid codePosFixt [] fixtCert` |

### Lib.antt (0/0)

`Lib.antt:6-10` is five `pub mod` re-exports (`Allow`, `Check`, `ResJudge`, `StackMachine`,
`Toy`). Under the checker convention these are module declarations, not counted value
declarations; hence 0. It is the only module with no declarations.

---

## (c) Trust and axiom findings

### Exact grep result

A token/word-boundary scan of all six `.antt` files for `axiom`, `trusted`, `postulate`,
`opaque`, `assume`, `sorry`, `admit`, and `hole` finds **no declaration** of any of these.
The `trusted` matches are comments in `StackMachine.antt:4` ("trusted RattleMachine"),
`:162` ("trusted MIR step"), and `:297` ("trusted MIR run"). A raw substring scan for `hole`
also hits `whole` at `Allow.antt:5,13,19` and `ResJudge.antt:57`; those are comments/uses of
the share name `whole`, not proof holes. There is no `unfoldable` or `opaque` declaration in
the new files. All new definitions are transparent `abbrev`/`data`/`record` declarations.

### Consequences and caveats

- **No new axiom/postulate.** The library does not declare a trusted constant. `Res`,
  `ResRow`, `ResProof`, `StackState`, `StackStep`, `ToyState`, `Valid`, etc. are ordinary
  inductive/data/record definitions (`ResJudge.antt:33-63`; `StackMachine.antt:54-131`;
  `Check.antt:17-130`; `Toy.antt:30-260`).
- **Trusted imports are substantial.** `ResJudge.antt:10-25`, `StackMachine.antt:7-30`, and
  `Check.antt:7-13` import trusted types, tactics (`omega`, `absurd`, `subst`), and the
  option/list machinery. That is expected for a new layer; none of it is a new axiom.
- **`Allow`/`allow_spend` is a wrapper around an unconditional trusted law.**
  `Allow T n = variable T 0 whole n` (`Allow.antt:18-19`). `allow_spend`'s type carries
  `w ≤ m` (`:23-26`), but the body is `change T 0 m (m - w)` (`:27`) and the `le` argument
  does not occur in the term. `RattleSep.Ghost.change` is
  `variable T ? whole x ⊢ upd (variable T ? whole y)` (`logic/sep/src/Ghost.antt:98-101`),
  derived from the `Table.change` field (`logic/assertions/src/Ghost.antt:33-34`). It has no
  numeric side condition. Any module that imports `RattleSep.Ghost` can therefore update
  `Allow T m` to `Allow T k` for arbitrary `k`, including `k > m`. The library declares no
  restore lemma, but the trusted parameter law can restore. The `Allow.antt:6-7` comment
  ("No other module gets a restore law") is true only at the level of the declarations in
  `Allow.antt`; it is not enforced at the project level.
- **The `spend` field of `d_call` is not load-bearing.** `d_call` carries
  `spend : Allow T n ⊢ upd (Allow T (n - w callee.id))` (`ResJudge.antt:45`), but no
  inversion or soundness lemma projects it: `res_root`/`res_root_eq` (`Toy.antt:264-282`),
  `Res_at_reserve` (`:300-312`), `Res_at_call` (`:314-325`), `Res_at_call_full`
  (`:337-358`), and `Res_at_choose_zero` (`:419-435`) all ignore `spend`. The numeric
  `le : w callee.id ≤ n` does the work. The logical obligations of P0–P3 and the threshold
  theorems would not change if `Allow`/`spend` were dropped; only the terms would need their
  `spend` arguments removed. This is not a trust violation, but it means the
  "allowance algebra" is decorative for the current theorems.
- **No concrete `Resources`/`Table ℕ` instance is built.** `Allow` and `ResJudge` are
  section-parameterized over `{R : Resources}` and `(T : Table ℕ)` (`Allow.antt:9,16`;
  `ResJudge.antt:31`); no `Table` value is supplied, and
  `RattleSep.Proofs.Model.build_model` is not used. The status (`m1-status.md:122-124`,
  `:407`) says this; it means the ghost assertions are never interpreted in a model. This
  is an obligation, not a new axiom.
- **Trusted-edits check.** All six `m1` files are byte-identical (SHA-256) to the copies in
  `D:\rq1-work\rattle-src\rattle\logic\stack` (section (g)). Every `.antt` file under
  `D:\rq1-work\rattle-src\rattle` is byte-identical to its counterpart in
  `D:\rq1-work\rattle-tree\rattle`, and `rattle-tree` has no `logic/stack` directory. So the
  M1 library is additive and no trusted `.antt` file was edited. There is no `.git` in
  `D:\rq1-work\rattle-src\rattle` or the sibling trees, so commit `3237c14` provenance cannot
  be verified through VCS here; the claim "trusted-edits-free" is supported by the
  byte-comparison, not by history.
- **Line endings.** All six `m1` files are LF, zero CR bytes (checked bytewise), matching the
  status's `m1/README.md:42-44` and `m1-status.md:41-43`.

**Bottom line on trust:** the library is axiom-free in the narrow sense (no new `axiom`/
`postulate`/trusted constant), and no trusted `.antt` file was changed. It is not
trusted-primitive-free: it relies on the trusted `Table.change`/`RattleSep.Ghost.change` law,
and that law is unconditional, so the library's guarded-spend claim is not enforced below the
wrapper.

---

## (d) Per-definition issue analysis

### d.1 `Res` (`ResJudge.antt:33-48`)

Definition: an indexed data type with `d_ret`, `d_reserve`, `d_choose`, `d_call`. It is a
pure derivation over `Tree (Op ⊕ Call) Value`, not over `Program`/`Thread`/ghost state.

Concrete issues:

- **C1 — no claim content.** `Res` has no `K`, `ensures`, `total`, or `may_panic` parameter;
  `d_ret` accepts any `v` (`:35`). Together with `ResProof`'s inert `K` (`:58-63`), a `Res`
  derivation proves only a shape/allowance fact, not the P0–P3 claim. For P0–P3 the code
  tables happen to end in `ret0` (`Toy.antt:33-37`, `:93-114`), so a concrete `InToy` can
  supply the claim; the generic `ResProof` cannot.
- **H1 — `spend` is inert.** `d_call`'s `spend` (`:45`) is never consumed; the numeric
  `le` (`:44`) is the real guard. The `Allow` ghost algebra does not participate in any
  inversion/soundness result. See (c).
- **H5 — no callee rows and no `enough` premise.** `d_call` takes a full `callee_ok`
  derivation at `n - w callee.id` (`:46`), not a `ResRow` lookup plus
  `need_g(args) ≤ n - w`. A leaf callee can be derived at an allowance below its row's
  `need` because a leaf genuinely needs 0; `ResRow.need` is only an upper bound. This is
  acceptable for the toy but means `ResRow` is not a compositional contract.
- **M1 — `d_reserve` accepts any `Room`.** The constructor has `(room : Room)` with no
  side condition (`:36-38`). A `Res` derivation therefore exists for
  `reserve for_scope`/`for_tables`, even though the real MIR `runs_out` reports
  `stack_overflow` at `for_scope` and `table_overflow` at `for_tables`
  (`logic/semantics/machine/src/Machine.antt:60-61`). The toy `StackStep.reserves` also
  accepts any room (`StackMachine.antt:69-75`), so the decorated machine intentionally
  disables those exhausts; the real-MIR safety claim requires `InToy` to exclude every room
  except `for_frame`. `d_reserve` itself does not.
- **C5 — no termination measure/finite branching.** `d_choose` accepts any `Arity`
  (`:39-41`), including `ω`; `d_call`'s continuation is an arbitrary function
  `(v : Value) → Res ...` (`:47`). The data type is inductive, so a particular derivation is
  finite, but there is no finite size/fuel bound on the function-valued continuation and no
  monotone measure. This is exactly what the total clause needs (see d.9/d.11).
- **C4 — no `Program` relation.** `Res` is indexed by `code : CodeTable`
  (`:28-29`, `:33`), a total function `(g, args) → Tree`; it ignores `callee.generic_args`
  and `result`. `enter p inv` uses both (`Program.antt:33-42`,
  `Denotation.antt:295-304`). Without `InToy p code` there is no theorem that a `Res`
  derivation is about the tree the machine actually enters.

### d.2 `ResRow` (`ResJudge.antt:52-55`)

Definition: `need : ℕ` and `body : (n) → need ≤ n → Res w code g n (code g args)`.

- **H5 — `need` is an upper bound only.** `body` is total for `n ≥ need`; nothing says a
  `Res` derivation is impossible below `need`. The threshold-necessity theorems
  (`Toy.antt:360-381` etc.) correctly use `Res`, not `need`, so this is not an unsoundness;
  it means `need` cannot be read as "the minimum".
- **H5 — no callee rows.** `ResProof` stores only `row0` (`ResJudge.antt:61`); callee
  contracts are inline `Res` terms inside `d_call`. This is the "ResProof carries only the
  root row" deviation recorded at `m1-status.md:380`; it is not merely a threshold issue —
  it is the reason a single `ResProof` cannot cover a function whose code depends on
  arguments (see d.3/C3).
- **C1 — no `K`.** `ResRow` has no claim fields; `K_toy` is not represented.

### d.3 `ResProof` (`ResJudge.antt:58-63`)

Definition: `args`, `row0 : ResRow w code 0 args`, `entry_le : w 0 ≤ B`,
`entry_need : row0.need ≤ B - w 0`.

- **C1 — `K` is a parameter only.** The fields do not mention `K`; `ResProof` is a stack
  derivation, not a proof of `K_toy`. `P0`–P3 would typecheck with any `K : Claim {0,0}`.
  A concrete `InToy`/`code_toy` can supply the return-0 fact; the generic record cannot.
- **C2/C3 — one `args`, universal `Keep_B`.** `args` is a single list (`:60`); `row0` is one
  `ResRow` for that list (`:61`); `entry_need` is a single inequality (`:63`). `Keep_B`
  quantifies `(inv) (args)` and only requires `RequiresToy inv args`
  (`StackMachine.antt:285-288`), and `RequiresToy`'s second parameter is free
  (`:278-282`). For P2:
  - `P2 0 _ 96 _` gives a `ResProof` at `B = 96` with `args = [int u8 (pos 0)]`
    (`Toy.antt:217-224`; `hB` is `64 + (0+1)*32 = 96 ≤ 96`).
  - `RequiresToy` accepts `args = [int u8 (pos 1)]` (`x = 1 < 256`).
  - The run `main(1) -> rec(1) -> rec(0)` has `used = 64` after the main call, `96` after
    the `rec(1)` call, and `128` after the `rec(0)` call; the second recursive call has
    `B < used + w 3 = 96 < 128`, so `StackStep.calls_fault` applies and `NoStackFault`
    fails (`StackMachine.antt:91-105`; `toy_w` at `Toy.antt:50-57`).
  - Therefore `ResProof ... 96 -> Keep_B ... 96` is **false** for the P2 code table, even
    before any `InToy` subtlety. The status's conditional `P2_threshold_args`
    (`Toy.antt:489-514`) does not fix this: it constrains `p.args`, not the `args` that
    `Keep_B` may choose.
  This is the single most important defect. A single-`args` `ResProof` is compatible with
  a universal `Keep_B` only for argument-independent code (P0/P1/P3), not P2.
- **C4 — no `Program`/`InToy`.** `ResProof` is over `code`; `Keep_B` is over `p`; there is
  no field `InToy p code`, no `enter_agree`, and no `p.args`/`inv.arguments` equality.
- **C5 — no fuel.** No field bounds the derivation size or the `then_ok` continuation; the
  total clause cannot be derived from this record (see d.9).
- **M7 — the root guard is a sibling field.** `entry_need`'s type contains `B - w 0`
  (`:63`) and `entry_le` (`:62`) is a separate field. Constructing a `ResProof` requires
  both, so a *value* is safe; but projecting `entry_need` alone drops the guard, and the
  field type itself is an unguarded truncated subtraction. The strict
  "no unguarded truncated subtraction in any statement" wording at
  `m1-killgate.md:354` is not met at the field-type level. This is a wording/robustness
  issue, not a counterexample to a constructed record.
- **M6 — root-frame charging.** See d.7: the root frame is charged by the first
  `StackStep.calls`; `entry_le` is its guard. The status's "Starts_B ... does not push the
  root frame ... gap" (`m1-status.md:103-110`, `:385`) is not a definitional conflict; it is
  a proof obligation (first-move lemma) plus the C2/C4 agreement.

### d.4 `Allow` (`Allow.antt:18-27`)

- **H1 — the guard is not enforced by the primitive.** As above: `allow_spend`'s type has
  `w ≤ m`, but line 27 is `change T 0 m (m - w)`; `le` is unused. The trusted `change` is
  unconditional. The library's "guarded spend" is a wrapper; a client can use `change`
  directly. This is the main trust-level caveat.
- **H1 — no semantic link.** `Allow T n` is an `Assertion` in a section over
  `{R : Resources}` and `T : Table ℕ`; there is no `Resources`/`Table` instance and no
  theorem relating `Allow` to `StackThread.used`, `B`, or `w`. `d_call.spend` is the only
  consumer, and it is ignored by inversion. The "single-owner allowance ghost cell" is a
  definition, not a verified resource invariant.
- **L2 — stale naming.** The `Allow.antt:6-7` comment says the allowance is restored "only
  as the conclusion of `res_call` (ResJudge)"; `ResJudge` has no `res_call`, only the
  `d_call` constructor (`ResJudge.antt:42-48`). The comment and `m1-status.md:120-124` use
  the design name; the implementation name is `d_call`. Cosmetic, but it obscures where the
  "restore" is (the `then_ok` index at `n`).
- **L1 — `Allow` import unused in `Toy`.** `Toy.antt:17` imports both `Allow` and
  `allow_spend`; the checker warns that `Allow` is unused (section (g)). Not a correctness
  issue.

### d.5 `StackStep` (`StackMachine.antt:61-131`)

Seven constructors: `chooses`, `reserves`, `calls`, `calls_fault`, `returns`, `halts`,
`table_exhausts`.

- **H4 — `used = Σ frames` is preserved by `calls_fault`, but not stated/proved.**
  `calls_fault` pushes `(callee.id, w callee.id)` and sets
  `used = st.used + w callee.id` (`:91-105`). If `used_eq st` held, then
  `used_eq` holds in the fault state:
  `frame_sum ((id,w) ∷ frames) = w + frame_sum frames = w + st.used`. `calls` has the same
  arithmetic (`:76-90`). `returns` pops `fr` and subtracts `fr.1` with `fr.1 ≤ st.used`
  (`:106-121`), which also preserves the equation if it held. `Starts_B` gives
  `frames = []`, `used = 0` (`:252-258`), so the invariant holds initially. **So the direct
  answer to the question is yes for `calls_fault`.** But `used_eq` (`:47-48`) is not part of
  `StackThread`/`StackState`, the fields are `pub` (`:42-45`), and no theorem states the
  invariant. A `RunB` is an arbitrary sequence from `Starts_B`; the invariant is true for
  reachable states by an induction that is not in the library. The status's
  `used_eq` "defined but not yet used" (`m1-status.md:107-108`) is accurate.
- **H4 — `returns` does not tie `fr` to the callee.** The constructor accepts any
  `fr : ActiveFrame` in `frames = fr ∷ rest` (`:106-121`) and does not require
  `fr.0` to be the current function or `fr.1 = w (current function)`. `Thread.callers` is a
  list of functions, not ids (`Thread.antt:19-24`), so the state cannot even compare the
  frame id to the caller. For reachable states, the head frame is the one pushed by the
  last `calls`, so the weight is correct by construction; but the stronger "frames mirror
  the active call stack" invariant is not a type invariant and `returns` does not enforce
  it. A `has_res` proof must establish it by induction; it cannot read it off the state.
- **M1 — `reserves` accepts any `Room`.** `(room : Room)` with no side condition
  (`:69-75`). A `reserve for_tables` node has both `reserves` (continue) and
  `table_exhausts` (`:127-131`, premise `runs_out ... = some table_overflow`; `runs_out`
  for `for_tables` is at `Machine.antt:61`). Thus the status's "`for_tables` is represented
  only by `table_exhausts`" (`m1-status.md:80-81`) is false: the normal `reserves` step also
  applies. A fair run can avoid table overflow by choosing `reserves`. `Keep_B` allows
  table overflow anyway, so this is a modeling/claim mismatch, not a safety bug. It matters
  if one wants to claim the toy forces the residual channel.
- **M1 — `reserves` at stack rooms has no capacity check.** `for_frame`, `for_scope`,
  `end_of_scope` all step normally with no `used` change. The design intends the `calls`
  step to charge the frame and the four stack sites to disable exhaust; the toy implements
  the disable but not a cumulative `for_scope`/`allocate_stack`/TLS charge. `Res.d_reserve`
  also accepts all rooms. The toy code tables contain only `for_frame`
  (`Toy.antt:46-47`), so the concrete P0–P3 are unaffected; a generic `InToy` must exclude
  the rest.
- **M3 — `t_ret`/`returns` and `d = 0`.** `StackStep.returns` has no `d = 0` premise
  (`:106-121`), matching the trusted `ThreadStep.returns` (`Thread.antt:44-47`), but
  `StepOK.ret` in the toy L2 requires `d ≡ zero` (`Check.antt:97`). The two machines differ;
  see d.12/d.13. For `StackStep` this is not a bug (the tree machine has no `d`), but it
  means the flat `Valid` check is not a refinement of the tree return rule.
- **Root-frame charging (M6).** The `calls` constructor's guard is
  `st.used + w callee.id ≤ B` (`:80`); at `Starts_B` `used = 0`, so the first call to
  `main` has guard `w 0 ≤ B`, exactly `ResProof.entry_le` (`ResJudge.antt:62`). The target
  pushes `(0, w 0)` and enters `enter p inv` (`:86-90`). There is no conflict with
  `Starts_B`'s empty frames: the root frame is pushed by that first call. The first actual
  move is forced to be a call because `new_thread inv = at_node (op (inr inv) pure) []`
  (`Thread.antt:26-27`) and only `calls`/`calls_fault` match that node; `FairB` excludes an
  infinite stutter at the live start (`:246-250`). `calls_fault` is ruled out by
  `entry_le`. This is the clean reconciliation; the status's framing as a "gap" is
  overstated (but the first-move lemma and the `enter`/`args` agreement are still needed).

### d.6 `StackState` (`StackMachine.antt:54-57`)

`live`, `halted`, `stack_fault`. `erase` maps `stack_fault` to `none` (`:134-137`).
`stack_fault` is terminal because no constructor has it as a source; `halted` is terminal
because no constructor has it as a source (only `StepB.stutter`). The type is fine. The only
notable point is that `stack_fault` carries a `StackThread` with `used` possibly greater
than `B` (from `calls_fault`), and `NoStackFault` (`:265-267`) is the only thing excluding
it; `Keep_B` includes it. No issue.

### d.7 `Keep_B` (`StackMachine.antt:285-295`)

Definition: for all `inv`, `args` with `RequiresToy inv args`, for all `r : RunB` with
`Runs_B`, `NoStackFault r × NoStackAbort r ×` all-ending `MayEndAs` `×` total-ending
existence.

- **C2 — `RequiresToy` disconnect.** `Keep_B` binds `(inv : Invocation) (args : List Value)`
  and only requires `RequiresToy inv args` (`:287`). `RequiresToy` ignores
  `inv.arguments`/`inv.result` (`:278-282`), so `args` can be `[]` while the actual
  invocation has `[int u8 (pos 7)]`, or vice versa. The status's `Keep_B` snippet
  (`m1-status.md:208-219`) reproduces the shape but does not flag this. This alone makes
  `has_res` unprovable for argument-dependent code.
- **C3 — universal args vs single `ResProof.args`.** See d.3. The P2 counterexample at
  `B = 96` is a direct refutation of the stated `has_res` for the P2 code table.
- **C1 — no `K` connection.** `Keep_B` uses `K.ensures`/`K.total` via `MayEndAs`
  (`:291-295`); `ResProof` has no field proving either. The `K_toy` code tables happen to
  return 0, but that fact is in `Toy`/`InToy`, not `ResProof`.
- **C5 — total clause not derivable.** `Runs_B = Starts_B × FairB` (`:261-263`);
  `FairB` is weak progress (`:246-250`), not termination. A run with infinitely many
  actual moves satisfies `FairB` and has no `Ends`. `ResProof` has no fuel/size bound, and
  `Res`'s `d_call` continuation is an arbitrary function (`ResJudge.antt:42-48`), so the
  finite `Res` term does not by itself bound the run's steps. The total clause is **not
  vacuous** (`K_toy.total = some usual_assumptions`, `Toy.antt:65`), but it is unproved and
  needs new data. Even if a termination proof is supplied, `MayEndAs _ (aborted _) _ = Unit`
  (`Guarantee.antt:71`) means the ending may be an allowed `aborted table_overflow`/
  `type_overflow`/`heap_overflow`, not a normal return; the total clause is weaker than
  "terminates normally".
- **M8 — `MayEndAs`/`faulted`.** `MayEndAs _ faulted _ = Lift {0,?} ⊥` (`Guarantee.antt:72`)
  and `MayEndAs _ (aborted user_abort) _` requires `may_panic` (`:68`). `Keep_B`'s
  all-ending `MayEndAs` conjunct therefore forbids `faulted` and (for `K_toy`) `user_abort`
  too, even though `NoStackAbort` only names stack_overflow. The status's summary
  "`MayEndAs _ (aborted _) _ = Unit`, so only the explicit stack guard closes the channel"
  (`m1-status.md:222-225`) is a simplification: `faulted` and `user_abort` are empty, not
  Unit. This is a strength of `Keep_B` (it forbids faults), but it is an unmentioned
  premise for `has_res`: `InToy`/`Res` must prove no `fault`/`abort`, not just no stack
  fault.
- **M6 — root frame.** See d.5. The root is charged by the first call; `Starts_B` is the
  pre-call state. The status's "gap" is a proof obligation, not a contradiction; the real
  gaps are C2/C4.
- **No `InToy`/`p` relation.** `Keep_B` quantifies an abstract `p : Program` and arbitrary
  `w : FunctionId → ℕ`; there is no `InToy p` parameter. `has_res` must add it.

### d.8 `RequiresToy` (`StackMachine.antt:278-282`)

- **C2 — ignores `arguments`/`result`.** The definition is
  `(callee.id ≡ 0) × (callee.generic_args ≡ []) × ((args' ≡ []) ⊎ (x) × x < 256 ×
  args' ≡ [int u8 (pos x)])`. The `arguments` and `result` fields of the `Invocation` are
  not mentioned. It constrains a *separate* `args'` list. `Keep_B` passes its own `args`.
- **C2 — no `p.functions 0`/no `result` type.** It does not require the program to have a
  function 0 or the invocation's result to be `scalar (Ty.int u8)`. A `p` with no main or a
  non-`u8` result can satisfy `RequiresToy`; `Keep_B`'s `MayEndAs` would then be about a
  different value type. `InToy` can repair the program side; the precondition should still
  be tied to the invocation.
- **L1 — `⊎` shape.** The `⊎` allows exactly `[]` or one `int u8 (pos x)`; `x < 256`; this
  part is fine for the toy. It does not allow `arguments` with more than one value; P0/P1/P3
  use `[]`, P2 one; okay.
- **Hidden premise for P2.** See C2/C3. A repaired `RequiresToy` should take only `inv`
  and use `inv.arguments`, and should probably include `Side_B B` (or `Keep_B` should be
  per-invocation) to avoid the P2 universal counterexample.

### d.9 `FairB` (`StackMachine.antt:246-250`)

- **M5 — weak progress, not fairness in the `IsFair` sense.** The field is
  `to_thread : (now) → (later) × (now ≤ later) × ((s) → r.state later ≡ s → Live s →
  IsMove (r.step later))`. This says: for every `now`, some `later ≥ now` has an actual move
  if the state at `later` is live. It excludes an eventually permanently stuttering live
  run; it does **not** require that every enabled action is eventually taken, and it is not
  `RattleMachine.Fairness.IsFair` (`logic/semantics/machine/src/Fairness.antt:78-88`), which
  has `to_threads` with `HasTurn` (the mover must be the thread) and `to_writes`. For a
  single-thread toy with no sleepers/writes, the omission is defensible; the name "FairB"
  is a toy weak-progress condition, not a full fairness condition.
- **C5 — not termination.** A run that moves forever (e.g., a loop with actual steps)
  satisfies `FairB`; `Ends` is false. `FairB` cannot prove the total clause.
- **M5 — not used by the projection.** `project_run_of_runs` takes `Runs_B` but the `runs`
  argument is unused in the body (`:347-350`); `project_run` needs only `NoStackFault`.
  So the fairness component of `Runs_B` is inert in the only run-level theorem.
- **M5 — `later = now` allowed.** `now ≤ later` is not strict; if the step at `now` is a
  move, `later = now` satisfies the field. This is stronger at live moving states, not
  weaker; no bug, but it shows the condition is a "some move" condition, not a "later turn"
  condition. `IsFair` uses the same `now ≤ later` shape, so this is not a deviation from
  the trusted style.

### d.10 `Runs_B` (`StackMachine.antt:261-263`)

`Runs_B = Starts_B × FairB`. It does not include `NoStackFault`, `Ends`, or maximality.
`Start_B` is only defined for `live` (`:252-258`); `start` returns `running [new_thread inv]`
or `halted faulted []` (`Machine.antt:173-176`); a `Runs_B` requires the live case. The
definition is a reasonable toy package, but:

- **M5 — no `Starts`/`IsFair`/`Terminates`.** It is not `RattleMachine.Fairness.Run`
  (`Fairness.antt:26-28`) or `Terminates` (`:97-100`). The status says this
  (`m1-status.md:100-102`, `:384`); it remains a gap for Theorem 1.
- **M6 — empty root frames are intentional.** `Starts_B` requires `frames ≡ []`,
  `used ≡ zero`, and `start inv ... = some (running [st.thread] world)`. `st.thread` is
  `new_thread inv`; the first actual step is `calls` to `main`, which pushes `(0,w0)` and
  charges `w0`. So the empty-frame start is not a conflict with `entry_le`; see d.5/d.7.
- **C3 — universal `args`.** See d.7.

### d.11 `Valid` (`Check.antt:105-130`)

Record fields: `first`, `offsets`, `local`, `frame`, `probe`, `targets`.

- **H2 — `frame`/`probe` are not consumed by `valid_sound`.** `valid_sound` uses
  `v.first` (via `good_init`, `:425-429`), `v.offsets` (via `offset_le`, `:518-528`),
  `v.local` (via `step_good`, `:431-476`), and `v.targets` (via `step_targets`,
  `:579-591`). It never projects `v.frame` (`:100-102`) or `v.probe` (`:80-83`). A
  certificate's `FrameOK` and `ProbeWitness` obligations are therefore certificate-
  acceptance conditions only; the "soundness" theorem is silent about them. For a real L2
  checker this is a major coverage gap.
- **M2 — `offsets` only covers listed PCs; successors can escape `φ`.** `offsets` requires
  `d ≤ φ f` for every `pc` with `get_elem? (code f) pc = some i` (`:108-111`). `local` for
  `push`/`sub` sets `δ f (suc pc) = some (d + 8)` / `some (d + imm)` (`:87-90`), but if
  `suc pc` is not a listed PC, `offsets` has no obligation there, and `FrameOK` for
  `push`/`sub` is `Unit` (`:100-102`). So `Valid` accepts a code ending in `push`/`sub`
  whose successor offset exceeds `φ`. A `ToyRun` that steps there cannot continue (no
  instruction at `suc pc`), so `valid_sound` is vacuous on such a run; but the certificate
  is not "valid" in a progress/closure sense. The design's clause 6 ("every executed path
  leaving a function must end in `ret`", `m1-killgate.md:247`) is not implemented. A
  `Valid` for `[nop]` with `δ 0 = 0`, `δ 1 = 0`, `φ = 0` is accepted; there is no `ret`.
- **M2 — no code-range/target closure.** `Valid` does not require every `jmp`/`jcc` target
  to be a listed PC, nor every function's code to end in `ret`. A `Valid` cert can accept a
  jump to an unlisted PC; no `ToyRun` can continue there, so `valid_sound` is vacuous, but
  the "total correctness" claim is not supported. The design's clause 1/2/6 intended more;
  the implementation is a safety (not progress) certificate.
- **M4 — `N1` fixture.** The design's N1 cert (`m1-killgate.md:337-344`) has
  `δ(6,0)=0`, `δ(6,1)=8192`, `φ(6)=8192`, `probes(6,0)=none`. The implemented `certN1`
  has `φ=8192`, `δ=λ _ _. some zero`, `probes=none`, `targets=[]`
  (`Check.antt:138-144`). Thus at pc0 `sub 8192`, `StepOK` requires `δ 6 1 = some 8192`
  but the cert has `some 0`; at pc1 `add 8192`, `StepOK` requires `8192 ≤ 0`; the fixture
  is rejected by `local` as well as by `probe`. `N1_rejected` (`:168-172`) proves the
  intended probe failure, but the fixture does not isolate it; a corrected `δ` would still
  be rejected by `probe`. This is a fixture-fidelity issue, not a proof error.
- **H3/M4 — probe witness.** See d.13; `GapsOK` is non-monotone. `Valid.probe` accepts a
  witness that may not cover every page; `fixtValid` uses a single touch, so it does not
  expose the gap.
- **`targets` is completeness only.** `targets` requires every `g ∈ table` at every
  `call_indirect` to be in `cert.targets` (`:127-130`); extra targets are allowed. That is
  the design's "cannot shrink the table" but not "every target is sound"; the toy
  `ToyStep.t_call_indirect_ok` requires `In g table` (`Check.antt:335-343`), so the
  operational machine only resolves table members. Fine for the toy; real `ρ`/`Cover` is
  M2.

### d.12 `ToyStep` (`Check.antt:287-373`)

14 constructors. Notable issues:

- **M3 — `t_ret` has no `d ≡ zero`.** `t_ret` (`:368-373`) just requires `at` and pops the
  caller; `StepOK.ret` requires `d ≡ zero` (`:97`). The operational toy machine can return
  at nonzero depth; `Valid` rejects such a code, so `valid_sound` (which assumes `Valid`)
  does not see it. This is a toy deviation/refinement obligation, as the status says
  (`m1-status.md:273-278`).
- **M2 — `t_sub`/`t_push` do not bound `d` by `φ`.** `t_sub` sets `d + imm` (`:304-308`),
  `t_push` `d + 8` (`:294-298`), with no `d + imm ≤ φ f`/`d + 8 ≤ φ f` premise. `Valid`'s
  `offsets` at the next listed PC supplies the bound; if the next PC is unlisted, no
  `ToyRun` can continue; the same closure gap as d.11. A real L2 machine should have a
  `d + imm ≤ φ` guard or `FrameOK` for `sub`/`push`.
- **Indirect resolution is a free choice.** `t_call_indirect_ok`/`_fault` carry
  `ig : In g table` and `res = some g` (`:335-352`); `ToyRun.resolved` is an input, not
  derived from the code. `valid_sound`'s target clause then says the chosen `g` is in
  `targets`; since `Valid.targets` requires all table members, this is almost tautological.
  It does not prove that the *actual* indirect target is the intended one; that is the
  `ρ`/`IsBuiltFrom` M2 obligation.
- **No `NoCallFault`.** `t_call_*_fault` transitions to `toy_fault` when
  `B < used + φ g` (`:327-334`, `:344-352`); `toy_stop` keeps it there (`:381-384`).
  Nothing in `Valid`/`valid_sound` rules this out; `NoCallFault` (`:403-406`) is defined but
  unproved. A faulted `ToyRun` satisfies `valid_sound`; see d.13.
- **No progress/ret obligation.** A live `ToyState` at a pc with no instruction has no
  `ToyStep`; a `ToyRun` cannot continue; `valid_sound` is vacuous. A code with no `ret` can
  be `Valid`; `valid_sound` does not prove termination or normal return.

### d.13 `valid_sound` (`Check.antt:614-625`)

- **H2 — it is a live-state invariant, not a fault-freedom theorem.** The statement is
  `Valid → (r : ToyRun) → live δ/depth × live used ≤ B × target containment`. `StateGood`
  at `toy_fault` is `Unit` (`:423`); `toy_stop` is terminal (`:381-384`); all post-fault
  states are faulted, so the live clauses are vacuous. A faulting run satisfies
  `valid_sound`. `NoCallFault` is separate and unproved.
- **H2 — `frame`/`probe` unused.** As above; the theorem would hold if those fields were
  weaker, as long as they are inhabited. The `GapsOK` non-monotonicity therefore does not
  affect `valid_sound`, but the certificate's probe condition is not semantically checked.
- **C4/M9 — different machine.** `valid_sound` is about `ToyState`/`ToyStep` (flat
  function/pc/depth/used/callers), not `StackState`/`StackStep` (tree `Thread` with
  `frames`/`used`). There is no `ToyOf`/`StackCompilesTo` relation. It cannot be used as a
  `Keep_B` soundness theorem without a new refinement/compile relation (section (f)).
- **No `NoCallFault` / termination.** See d.12. The status's "honest note" at
  `m1-status.md:329-336` is accurate; the only correction is that `frame` is also unused,
  not just `probe`.
- **`used ≤ B` is by construction.** `StateGood` at live states includes `u ≤ B`
  (`:419-422`); `good_init` proves `0 ≤ B`; `t_call_*_ok` requires `used + φ g ≤ B` and
  sets the new used to that; `t_ret` restores the caller's `used ≤ B`; `t_sub`/push/touch
  leave used unchanged. So `valid_sound`'s `used ≤ B` is a well-formed invariant of the
  toy step relation, not an independent safety theorem; a call can still fault if the
  dynamic `used + φ g` exceeds `B`.

---

## (e) Status-claim verification

`typechecked?` means "the declaration is admitted by the fresh no-cache check"; `proved?`
means the checker accepted the body. For claims that are semantic rather than typing, the
last column gives the audit's assessment. The fresh command and output are in section (g).

| Claim | Source | Typechecked? | Notes |
|---|---|---|---|
| 180 declarations; 6 modules; 0 rejected/holes; 137 dependency modules | `m1-status.md:33-38`; `m1/README.md:57-62`; `STACK-BOUNDED.md:34-38` | Yes | Fresh no-cache: 180 admitted, 0 not, 137 elaborated. Per-module 2/80/0/4/33/61 matches. |
| `project_step` type/proof | `m1-status.md:84-87`; `StackMachine.antt:163-222` | Yes | Actual type has explicit `(a b : State)`; equivalent to the status. `calls_fault` vacuous. |
| `project_run`/`project_run_of_runs` | `m1-status.md:92-102`; `StackMachine.antt:339-350` | Yes | `ErasedRun` local; no fairness/goal transfer. `project_run_of_runs`'s `Runs_B` argument is unused. |
| `Allow`/`allow_spend` type | `m1-status.md:119-124`; `Allow.antt:18-27` | Yes | The type has `w ≤ m`; the *term* at line 27 does not use `le`; trusted `change` is unconditional. |
| `Res`/`ResRow`/`ResProof` types | `m1-status.md:125-136`; `ResJudge.antt:28-63` | Yes | `K` is inert; `ResProof` has one `args`/root row; no `InToy`/`Program` relation. |
| P0–P3 positives at 96 / 112 / `64+(x+1)*32` / 104 | `m1-status.md:146-157`; `Toy.antt:143-178`, `:217-260` | Yes | P2's `hx` is unused; the positive is per concrete `x`. |
| P0/P1/P3 threshold necessity | `m1-status.md:158-176`; `Toy.antt:360-381`, `:383-404`, `:437-463` | Yes | No stored `¬ ResProof` corollaries at `B=95/111/103`; the implication is proved. |
| `P2_need` and conditional `P2_threshold_args` | `m1-status.md:165-184`; `Toy.antt:467-514` | Yes | Conditional only. It does not rescue `has_res`/`Keep_B`, which quantifies all `args`; see C3. |
| Unconditional P2 threshold over arbitrary `ResProof.args` | `m1-status.md:177-184`; `:380` | No | Correctly recorded as not provable. The audit adds the stronger C3 reason: even a per-`x` threshold does not give universal `Keep_B` with one `ResProof`. |
| `N1_rejected` | `m1-status.md:289-292`; `Check.antt:138-172` | Yes | Type/proof real. Fixture `certN1.δ = some zero` differs from the design's N1 `δ(6,1)=8192`; it also fails `local`, so the fixture is not a minimal probe-only test. |
| `target_closure`, `not_in_5_4`, `drop_rejected` | `m1-status.md:292-295`; `Check.antt:183-211` | Yes | `drop_rejected` is the P3 negative-target cert. |
| `jump_probe_rejected_d`/`jump_probe_rejected` | `m1-status.md:296-299`; `Check.antt:219-228` | Yes | ProbeWitness-level; `h1`/`h2` unused. |
| `jump_valid_rejected`/`jump_valid_rejected_all` | `m1-status.md:300-305`; `Check.antt:230-244` | Yes | Valid-level branch-into-probe rejection; actual `jump_valid_rejected` has `(cert) (d)`, matching the status. |
| `fixtValid` positive probed-`sub` fixture | `m1-status.md:306-312`; `Check.antt:629-724` | Yes | `Valid codePosFixt [] fixtCert`; acceptance fixture only. `frame`/`probe` are not consumed by `valid_sound`. |
| `valid_sound` type/proof | `m1-status.md:323-336`; `Check.antt:614-625` | Yes | Live-state invariant only; no `NoCallFault`, no fault freedom, no `Keep_B` link; `frame`/`probe` unused. |
| `toy_stop` terminality | `m1-status.md:280-283`; `Check.antt:381-384` | Yes | `ToyFaulted s` → `ToyMove ... none s s`; `ToyStep` has no `toy_fault` source. |
| `Keep_B` defined | `m1-status.md:208-219`; `StackMachine.antt:285-295` | Yes | Defined; `RequiresToy` disconnect (C2), single-`args` vs universal (C3), total clause (C5), `K` inert (C1). |
| `Starts_B` empty frames/used=0 vs `entry_le` | `m1-status.md:103-110`, `:385`; `StackMachine.antt:252-258`; `ResJudge.antt:62-63` | Yes | Not a definitional conflict: the first actual step is `calls` to main, charging `w 0`; `entry_le` is its guard. The status's "gap" is a proof obligation, not a type conflict. |
| `FairB` single-thread fairness | `m1-status.md:88-91`, `:384`; `StackMachine.antt:246-250` | Yes | Weak progress; not `IsFair` (no `to_writes`/`HasTurn`); not termination; not used by `project_run`. |
| `used_eq` defined but not used in a theorem | `m1-status.md:107-108`; `StackMachine.antt:47-48` | Yes | `calls_fault` preserves the arithmetic invariant if it held; no theorem; `returns` accepts arbitrary `fr`; see H4. |
| `RequiresToy` accepts id 0/generic []/args [] or one u8 | `m1-status.md:226-228`; `StackMachine.antt:278-282` | Yes | It ignores `inv.arguments`/`inv.result`; the second parameter is free; see C2. |
| `NoStackAbort` defined | `m1-status.md:220-225`; `StackMachine.antt:269-271` | Yes | Only `aborted stack_overflow`; `faulted`/`user_abort` are handled (emptily) by `MayEndAs`, not by `NoStackAbort`. |
| `NoCallFault` defined but unconnected | `m1-status.md:329-336`; `Check.antt:403-406` | Yes | No theorem `Valid → NoCallFault`; `valid_sound` does not prove it. |
| `valid_sound → Keep_B` link | `m1-status.md:57`, `:334-336`; `STACK-BOUNDED.md:307-308` | No | Not present; also not a small lemma: the two machines (`ToyState` flat vs `StackState` tree) need a compile/refinement relation. |
| `has_res : ResProof w p K_toy B → Keep_B p w K_toy B` for `InToy p` | `m1-status.md:228-236`; `m1-killgate.md:355` | No | Not proved; and false as stated for P2 with a single-`args` `ResProof` (C3). The status's `p` in `ResProof w p` is a design typo; implementation is `ResProof w code`. |
| `InToy`/concrete toy `Program` | `m1-status.md:229-231`; `STACK-BOUNDED.md:253-257` | No | Absent. A record-over-`enter` `InToy` is the pragmatic path; a concrete `Program` is expensive. |
| `first-actions §2` witness (MIR `ret 0`, `F > B`, `stack_fault`) | `m1-status.md:232-236`; `STACK-BOUNDED.md:254-255` | No | Not mechanized; no theorem `¬ResProof` at `B < F` or `stack_fault` run. A proposed signature is in (f.14). |
| Stored N2a/N2b / named below-threshold negatives | `m1-status.md:185-190`, `:420-441` | No | No stored `¬ ResProof` fixtures; only the ad hoc `Neg.antt` claim (`bad : 32 ≤ zero; bad = omega`) which is not in the repo. That claim is not independently verifiable here; the file is deleted. |
| `N1`/`N2` not accepted; stop trigger (e) not fired | `m1-status.md:410`; `m1-killgate.md:360` | Partial | N1 rejected; N2 has no stored fixture; P0/P1/P3 necessity implies non-inhabitance; P2 only conditional. The stop trigger "N1 or N2 accepted" is not fired, but "negatives complete" is not met. |
| No new `axiom`/trusted primitive | `m1-status.md:4`, `:406`; `m1/README.md:6-7` | Yes* | No `axiom`/`postulate`/`opaque`/`sorry` declarations; but `Allow` relies on the trusted unconditional `change`. The statement is true for *new declarations*, not for "no trusted law". |
| No trusted edits | `m1-status.md:41-46`; `m1/README.md:35-44` | Yes* | All `.antt` files under `rattle-src` match `rattle-tree`; `rattle-tree` has no `logic/stack`. No `.git`, so commit history is not verified; LF/no-CR verified. |
| `M1 not green`; item 3, item 5, negatives, P2 limitation remain | `m1-status.md:3-17`, `:468-472` | Yes | The audit concurs, but adds the stronger C1–C5 spec defects; "criteria 1 and 4 green" is true only in the narrow checklist sense (criterion 4's `valid_sound` is not a fault-freedom/`Keep_B` theorem). |

---

## (f) Proposed `InToy` and `has_res` proof strategy

This section is a design, not checked code. It assumes the following **specification repairs**;
without at least R1–R4 the stated `has_res` is false/unprovable, not just unproved.

### f.1 Repairs required before `has_res`

- **R1 — tie `RequiresToy` to the invocation.** Replace the two-argument
  `RequiresToy` with a predicate on `inv` alone:
  ```
  abbrev ToyArgs : List Value → Type 0
  ToyArgs [] = Unit {0}
  ToyArgs (v ∷ []) = (x : ℕ) × (x < 256) × (v ≡ int u8 (pos x))
  ToyArgs _ = ⊥

  abbrev RequiresToy (inv : Invocation) : Type 0
  RequiresToy (call callee arguments result) =
      (callee.id ≡ 0) × (callee.generic_args ≡ [])
    × ToyArgs arguments
    × (result ≡ scalar (Ty.int u8))
  ```
  `Keep_B` then quantifies only `(inv : Invocation) → RequiresToy inv → ...`; no free `args`.
  If the old shape must be kept, add `args ≡ inv.arguments` and `result ≡ u8c`, but the
  current `RequiresToy` does not imply that, so it cannot be a lemma; it must be a change.
- **R2 — make the root contract per-args or per-invocation.** Either:
  - (a) `ResProof` becomes a family:
    ```
    pub record ResProof (w) (code) (K) (B) where
      pub rows : (args : List Value) → ResRow w code 0 args
      pub entry_le : w 0 ≤ B
      pub entry_need : (args : List Value) → RequiresToyArgs args →
          (rows args).need ≤ B - w 0
    ```
    or
  - (b) `Keep_B` is per-args: `Keep_B p w K B args` and `has_res` takes the same `args` as
    `ResProof`.
  For P2, even (a) needs a `Side_B B args` premise (`64 + (x+1)*32 ≤ B`) or the universal
  `Keep_B` is false at small `B`; `RequiresToy` admits all `x<256`. The minimal honest P2
  statement is per-`x`:
  ```
  has_res_P2 :
    (x : ℕ) → x < 256 → (B : ℕ) → 64 + (x + 1) * 32 ≤ B →
    InToy p codeP2 → ResProof T toy_w codeP2 K_toy B →
    Keep_B_for_args p toy_w K_toy B [ int u8 (pos x) ]
  ```
  The current `P2` positive supplies the per-`x` `ResProof`; the fixed `B` in a universal
  `Keep_B` cannot be covered by one `ResProof`.
- **R3 — add `InToy p code`.** Use the record in f.2; `has_res` takes it as a premise. It is
  an assumption package (like `InToy` in the design), not a proof of a concrete program.
  A concrete `ToyProgram` with `enter_agree` by unfolding `denotation` is optional and
  expensive (`[check]` in `m1-killgate.md:18`, `:376`); the record-over-`enter` version is
  the pragmatic M1 path.
- **R4 — add a finite fuel/termination certificate.** Either add to `ResProof`:
  ```
  pub fuel : ℕ
  pub fuel_ok : ResFuelBound (rows args).body fuel
  ```
  or require a `ToyRes` predicate/`ResFuel` on the derivation, or state `has_res` with a
  separate `fuel` argument and `fuel_ok`. Without a bound on the function-valued
  `d_call.then_ok` and (for `d_choose ω`) the branching, the total clause has no measure.
  For P0–P3 the concrete derivations are finite and constant-continuation; a `ToyRes`/
  `ToyCode` predicate can compute the fuel.
- **R5 — decide the `Allow` story.** If the ghost algebra is meant to be load-bearing, add
  a model/representation theorem `Allow T n ↔ used/credit` and do not expose `change`; if it
  is decorative, say so and drop `spend` from the soundness path. The current `spend` is not
  consumed; the numeric `le` is the actual guard.
- **R6 — separate the L2 bridge.** Do not make `has_res` depend on `valid_sound`; define a
  `StackCompilesTo`/`CertAgrees`/`ToyOf` relation for the flat L2 machine if the L2 link is
  wanted (f.13). `valid_sound` is not a `Keep_B` theorem.

### f.2 Proposed `InToy`

```
abbrev ToyId : FunctionId → Type 0
ToyId g = (g ≡ 0) ⊎ (g ≡ 1) ⊎ (g ≡ 2) ⊎ (g ≡ 3) ⊎ (g ≡ 4) ⊎ (g ≡ 5)

-- The toy tree grammar; ret0 is the only leaf, frame is the only reserve.
data ToyCode : Tree (Op ⊕ Call) Value → Type 0 where
  tc_ret : ToyCode ret0
  tc_frame : {t} → ToyCode t → ToyCode (frame t)
  tc_choose0 : {t} → ToyCode t → ToyCode (loop_step t)
  tc_choose1 : {t0 t1} → ToyCode t0 → ToyCode t1 →
      ToyCode (node (choose (fin 1) (λ c. cond (eqb c.0 zero) t0 t1)))
  tc_call : {g : FunctionId} {args : List Value} {t} →
      ToyId g → ToyCode t → ToyCode (call_tree g args (λ _. t))

pub record InToy (p : Program) (code : CodeTable) : Type 0 where
  -- 0 really is main, and every toy id has a MIR function.
  pub main_fn : (f : Function) × (p.functions 0 ≡ some f)
  pub functions : (g : FunctionId) → ToyId g →
      (f : Function) × (p.functions g ≡ some f)
  -- The denotation of a call is exactly the code table tree (prologue included).
  pub enter_agree : (g : FunctionId) (args : List Value) → ToyId g →
      enter p (call (callee_of g) args u8c) ≡ code g args
  -- Every reachable code tree is in the toy grammar (no fault/abort/tables/scope).
  pub code_toy : (g : FunctionId) (args : List Value) → ToyId g →
      ToyCode (code g args)
  -- No other entry points / foreign code / system calls / statics.
  pub no_foreign : (g : FunctionId) (args : List Value) (r : Concrete) →
      ¬ ToyId g → p.functions g ≡ none
  pub no_system_calls : (name : String) → p.system_calls name ≡ none
  pub no_statics : p.statics ≡ []
```

Notes:

- `enter_agree` is the key field. `enter` is `denotation` = `prologue` + body
  (`Program.antt:33-42`; `Denotation.antt:289-304`); `frame` in `Toy.antt:46-47` is the
  prologue's `for_frame`. `ToyCode` excludes `for_tables`, `for_scope`, `abort`, `fault`,
  `on_world`, `spawn`, and `choose ω`; that is the semantic content of "toy subset".
- `ToyCode`'s `tc_ret` is only `ret0`, so every function returns 0, not just main. This is
  stronger than needed for `K_toy` (which only constrains main) but matches all four P0–P3
  code tables and makes `MayEndAs` easy. If a callee returns a nonzero value that the
  continuation ignores, a weaker grammar could allow it; the current toy does not need it.
- `ToyId` is a finite disjunction; `tc_call` carries it, so a call cannot escape to a
  non-toy function.
- `no_foreign`/`no_system_calls`/`no_statics` are mostly implied by `enter_agree` +
  `code_toy`; keep them if the `enter` unfolding is done through `Program.functions`/
  `foreign`. They are cheap assumptions for M1.
- The record is a `Type 0` proposition package; `has_res` is conditional on it. It does not
  prove that a concrete `ToyProgram` exists. A concrete instance is a separate `[check]`
  (constructing `Function`/`Body`/`Declarations` is substantial).

### f.3 `Side_B`, `Keep_B` variants

```
abbrev Side_B (B : ℕ) : List Value → Type 0
Side_B B [] = Unit {0}
Side_B B (v ∷ []) = (x : ℕ) × (x < 256) × (v ≡ int u8 (pos x))
                    × (64 + (x + 1) * 32 ≤ B)
Side_B B _ = ⊥
```

For P0/P1/P3 the side condition is just the literal threshold (96/112/104), which can be a
separate `Side_B` case or a `ResProof` field. `Keep_B_for_args p w K B args` is
`Keep_B` with the outer `args` fixed and `RequiresToy` repaired; it is the honest P2 form.
If one insists on the current universal `Keep_B`, the theorem must be stated at a `B` large
enough for all `x<256` (`64 + 256*32 = 8256`) and with a `ResProof` family for all args; the
current `P2`/`ResProof` does not provide that.

### f.4 Lemma plan, dependency order

The signatures are proposed AnTT; `[proposed]` means not checked. `T`, `w`, `code`, `B`,
`p`, `inv` are as in the library. `Tr` = `Tree (Op ⊕ Call) Value`.

**Stage 0 — arithmetic/list/option helpers (mostly `omega`/`subst`).**

```
frame_sum_cons : {fr : ActiveFrame} {rest} → frame_sum (fr ∷ rest) ≡ fr.1 + frame_sum rest
frame_sum_app  : {xs ys} → frame_sum (xs ++ ys) ≡ frame_sum xs + frame_sum ys
```

These are definitional/`omega`; no new principle.

**Stage 1 — `used_eq` and frame bookkeeping.**

```
used_eq_start : {inv : Invocation} → used_eq (stack_new inv)
used_eq_calls :
  {st : StackThread} {callee : Callee} →
  used_eq st →
  used_eq (record st { frames = (callee.id, w callee.id) ∷ st.frames;
                       used = st.used + w callee.id })
used_eq_calls_fault : ... -- same arithmetic, stack_fault branch
used_eq_return :
  {st : StackThread} {fr : ActiveFrame} {rest} →
  used_eq st → st.frames ≡ fr ∷ rest → fr.1 ≤ st.used →
  used_eq (record st { frames = rest; used = st.used - fr.1 })
used_eq_step :
  {s s' : StackState} → StackStep p w B s s' →
  (st : StackThread) → s ≡ live st world → used_eq st →
  (st' : StackThread) → s' ≡ live st' world' → used_eq st'
```

`used_eq_step` is the theorem the library lacks; it must case all seven constructors. For
`calls_fault` the target is `stack_fault`, not `live`, so either state a separate
`used_eq_fault` or define `used_eq` on `StackState` (live and stack_fault) rather than
`StackThread`. The cleanest is a `StackGood` predicate on `StackState` with `used_eq` for
both `live` and `stack_fault`; `Starts_B` establishes it; `calls_fault` preserves it. This
also answers the `calls_fault` question: the invariant is preserved, but it must be a
predicate on the decorated state, not a field of `StackThread`.

```
frames_len_callers :
  (st : StackThread) → (st.thread = at_node node callers) →
  length st.frames ≡ length callers
frames_match_calls :
  -- The head frame was pushed by the last call; its id/weight are those of the
  -- callee. This is the invariant `returns` does not type.
  ...
```

`frames_match_calls` is needed to align `frames` with the `Res` continuation stack. It is
provable by induction on the run because `calls` is the only push and `returns` is the only
pop; the `Thread.callers` list has no ids, so the `Res` context is the source of the id.

**Stage 2 — first call and root credit.**

```
first_actual :
  {p w B inv} {r : RunB p w B inv} →
  Starts_B p inv (r.state 0) → FairB r →
  (t : ℕ) × (r.state t ≡ r.state 0) × IsMove (r.step t)

first_call :
  {p w B inv} {r : RunB p w B inv} →
  Starts_B p inv (r.state 0) → FairB r →
  ResProof w code K_toy B → InToy p code →
  (t : ℕ) × (step : StackStep p w B (r.state t) (r.state (suc t))) ×
    (erase (r.state t) ≡ some (running [new_thread inv] world)) ×
    -- the step is `calls` to main, not `calls_fault`
    ...

first_call_guard :
  ... → w 0 ≤ B → ¬ (B < 0 + w 0)

root_credit :
  {r} {t0} → first_call ... → ResProof w code K_toy B →
  -- after the first call: frames = [(0,w0)], used = w0, thread = enter p inv
  (st : StackThread) × (st.used ≡ w 0) × (st.frames ≡ [ (0, w 0) ]) ×
    (st.thread ≡ at_node (root (enter p inv)) [ pure ]) ×
    (w 0 ≤ B)
```

`first_actual` uses `FairB` at `now = 0` and induction on the finite `later`; if every step
before `later` is a stutter, the state at `later` is still the start; `FairB` gives
`IsMove` there; otherwise an earlier actual step exists. `first_call` then uses the fact
that `new_thread inv` is a call node and only `calls`/`calls_fault` match; `calls_fault` is
excluded by `entry_le`. This is the precise reconciliation the status calls a "gap": the
root frame is charged by the first call, not by `Starts_B`. The hidden premises are
`InToy.enter_agree` and the repaired `RequiresToy`/`inv.arguments` equality (R1/R3).

**Stage 3 — credit invariant.**

Define a `Credit` predicate on a live `MatchState`:

```
abbrev Credit (w : FunctionId → ℕ) (B n : ℕ) (st : StackThread) : Type 0
Credit w B n st = (st.used + n ≡ B) × (n ≤ B)
```

At the root after the first call: `st.used = w 0`, `n = B - w 0`; `Credit` holds by
`entry_need`/`entry_le` (`omega`). At a nested call with `le : w callee.id ≤ n`:
`used' = used + w`, `n' = n - w`; `used' + n' = used + w + (n - w) = used + n = B` using
`le`. At a return: `used' = used - fr.1`, `n' = n + fr.1`; `used' + n' = used + n = B` using
`fr.1 ≤ used`. This is the "used_eq credit invariant" requested.

```
credit_init :
  {r} {t0} → first_call ... → ResProof ... →
  (st : StackThread) × (n : ℕ) × (n ≡ B - w 0) × Credit w B n st
credit_calls :
  Credit w B n st → (le : w callee.id ≤ n) →
  Credit w B (n - w callee.id)
    (record st { frames = (callee.id, w callee.id) ∷ st.frames;
                 used = st.used + w callee.id })
credit_returns :
  Credit w B n st → (fr : ActiveFrame) → st.frames ≡ fr ∷ rest →
  fr.1 ≤ st.used →
  Credit w B (n + fr.1) (record st { frames = rest; used = st.used - fr.1 })
credit_step : ... -- case over seven constructors
```

`credit_step` uses `used_eq`/`frames_match` and the `Res` derivation's `le` at calls; at
`calls_fault` it derives a contradiction `B < used + w ≤ used + n = B`; at `returns` it uses
the guard. This is the source of `NoStackFault`.

**Stage 4 — `ResMatch` / `MatchState`.**

The relation must track the current `Res` derivation and the stack of saved caller
continuations. A compact encoding:

```
data ResCtx (w : FunctionId → ℕ) (code : CodeTable) (B : ℕ) : Type 0 where
  rc_nil : ResCtx w code B
  rc_call : {g n : ℕ} {t : Tr} (callee : Callee) (args : List Value)
      (result : Concrete) (next : Value → Tr)
      (then_ok : (v : Value) → Res T w code g n (next v))
      (rest : ResCtx w code B) → ResCtx w code B

data MatchState (p : Program) (w : FunctionId → ℕ) (code : CodeTable)
    (B : ℕ) : StackState → Type 0 where
  ms_live :
    {st : StackThread} {world : World} {g : FunctionId} {n : ℕ} {t : Tr}
    (r : Res T w code g n t)
    (m : ResMatch r st.thread)
    (ctx : ResCtx w code B)
    (credit : Credit w B n st)
    (fuel : ℕ) → MatchState p w code B (live st world)
  ms_halted :
    (o : Outcome) (tr : List Event) → MatchState p w code B (halted o tr)
```

`ResMatch` is the structural relation between the `Res` tree and the `Thread`:

```
data ResMatch (w) (code) : {g n t} → Res T w code g n t → Thread → Type 0 where
  rm_ret : {n v} → ResMatch (d_ret n v) (at_node (ret v) callers)
  rm_reserve : {n room next ok} → ResMatch ok (at_node (root (next tt)) callers) →
      ResMatch (d_reserve n room next ok) (at_node (op (inl (reserve room)) next) callers)
  rm_choose : {n arity next branches} {c : Choice arity} →
      ResMatch (branches c) (at_node (root (next c)) callers) →
      ResMatch (d_choose n arity next branches) (at_node (choose arity next) callers)
  rm_call : {n callee args result next le spend callee_ok then_ok} →
      ResMatch callee_ok (at_node (root (enter p (call callee args result))) (next ∷ callers)) →
      ResMatch (d_call n callee args result next le spend callee_ok then_ok)
        (at_node (op (inr (call callee args result)) next) callers)
```

The `rm_call` case leaves the continuation `then_ok` in the `ResCtx`; the `rm_reserve`
case must restrict `room` to `for_frame` via `InToy.code_toy`; the `rm_choose` case handles
the actual `c`; `rm_ret` handles a leaf. `ResCtx` stores the `then_ok` function; for the
fuel measure, `ToyCode`/`ToyRes` should store a constant `then_ok` (all P0–P3
continuations are `λ _. ret0_res`), so a finite `ResFuel` can be computed.

**Stage 5 — step preservation.**

```
step_match :
  {p w code B} → InToy p code → {s s' : StackState} →
  StackStep p w B s s' → MatchState p w code B s → MatchState p w code B s'
```

Cases:

- `chooses`: `Match` at `d_choose`; pick the branch `c`; `ResMatch` subderivation; fuel
  decreases by at least 1 (the `d_choose` node is consumed).
- `reserves`: `Match` at `d_reserve`; `InToy.code_toy`/`Match` gives `room = for_frame`;
  subderivation; fuel decreases.
- `calls`: `Match` at `d_call`; `credit` + `le` give the `calls` guard; push the callee
  `Res` and the `then_ok` context; fuel: `callee + then` (context) vs `1 + callee + then`;
  decreases.
- `calls_fault`: contradiction: `credit` gives `used + n = B`, `le` gives `w ≤ n`, so
  `used + w ≤ B`, but `over : B < used + w`; `omega`.
- `returns`: `Match` at the callee's `d_ret`; pop `ResCtx`; apply `then_ok v`; `ResMatch`
  for the caller; `credit_returns`; fuel decreases by 1.
- `halts`: `Match` at `d_ret`; `ending 0 st.thread = some o`; case on `o`; for `returned v`,
  `v = ret0v` from `ToyCode`/`Match`; for `aborted kind`, `Res`/`InToy` excludes
  `stack_overflow`/`user_abort`/`type_overflow`/`heap_overflow` if `ToyCode` has no abort;
  `table_overflow` is not reachable without `for_tables`; `faulted` is excluded by
  `ToyCode`; produce `ms_halted`.
- `table_exhausts`: `InToy.code_toy` excludes `for_tables`; contradiction (or allow
  `aborted table_overflow` if the toy keeps it; then `ms_halted` and `MayEndAs` Unit).

The `MatchState` at `live` has `credit` and `fuel`; at `halted`, no credit. The `step_match`
must also preserve `used_eq`/`frames_match`, either as fields of `MatchState` or as
separate lemmas.

**Stage 6 — run induction.**

```
run_match :
  {p w code B} → InToy p code → ResProof w code K_toy B →
  (r : RunB p w B inv) → Runs_B p w B inv r →
  (t : ℕ) → MatchState p w code B (r.state t)
```

Base: `Starts_B` + `first_call`/`root_credit` + `ResProof.row0.body (B - w 0)
entry_need` + `InToy.enter_agree` + R1 `inv.arguments`; after the first call, `MatchState`.
Step: `step_match`; stutters keep the same `MatchState` (the run's `StepB.stutter`).
`RunB` is an infinite sequence; the induction on `t` is total; `FairB` is used only for
`first_actual` and termination, not for each step.

**Stage 7 — no faults/aborts.**

```
no_calls_fault :
  {p w code B} → InToy p code → ResProof w code K_toy B →
  (r : RunB p w B inv) → Runs_B p w B inv r →
  (t : ℕ) → (st : StackThread) → ¬ (r.state t ≡ stack_fault st)
no_stack_fault : ... → NoStackFault r
no_stack_abort :
  ... → (t : ℕ) (tr : List Event) →
  ¬ (r.state t ≡ halted (aborted stack_overflow) tr)
```

`no_calls_fault` is immediate from `step_match`/`calls_fault` contradiction; it does not
need the fuel. `no_stack_abort` uses `Match` + `ToyCode` no `abort` (or `Res` no `abort`)
and the `ending` case analysis. `NoStackFault`/`NoStackAbort` are the first two conjuncts
of `Keep_B`.

**Stage 8 — termination/fuel.**

```
ResFuel : {w code g n t} → Res T w code g n t → ℕ
ResFuel (d_ret ...) = 1
ResFuel (d_reserve ... ok) = 1 + ResFuel ok
ResFuel (d_choose n (fin k) ... branches) = 1 + sum_{i<k+1} ResFuel (branches i)
ResFuel (d_call ... callee_ok then_ok) = 1 + ResFuel callee_ok + ResFuel (then_ok v)
  -- for a ToyRes/constant continuation; v is the actual return; a generic
  -- `then_ok` needs a supplied bound, hence R4.
```

`ResFuel` for `choose ω` is not finite; `InToy.code_toy` excludes `ω`. For `d_call` a
generic `then_ok` function is not bounded; `ToyRes`/`ToyCode` stores a constant continuation
(all P0–P3 `call_tree` continuations are `λ _. ret0`; `Toy.antt:42-44`, `:93-114`). Then:

```
res_fuel_pos : (r : Res ...) → zero < ResFuel r
res_fuel_step :
  MatchState ... s → StackStep ... s s' → IsMove ... →
  fuel(s') < fuel(s)
fair_no_infinite_stutter :
  FairB r → ¬ ((t : ℕ) → Live (r.state t))
run_terminates :
  InToy p code → ResProof ... → (r : RunB) → Runs_B ... →
  (t : ℕ) × ¬ Live (r.state t)
ends_exists :
  ... → (o : Outcome) × (tr : List Event) × Ends r o tr
```

The measure is the sum of `ResFuel` of the current derivation and all saved `ResCtx`
continuations. At a call, the current `d_call` (size `1 + callee + then`) is replaced by
the callee (size `callee`) and the context `then`; total decreases by 1. At a return, the
current `d_ret` (size 1) is replaced by `then`; total decreases by 1. At choose/reserve,
the node is replaced by a subderivation; total decreases by at least 1. `FairB` rules out
an infinite stutter while live; an infinite run would have infinitely many actual moves
(after the last actual move, `FairB` would force another), contradicting the decreasing ℕ
fuel. Hence eventually not live; `NoStackFault` excludes `stack_fault`; so `halted`; `Ends`.
This is the "total-run existence" proof. It is **not** available from the current
`ResProof` without R4: a generic `then_ok : (v) → Res ...` may have unbounded outputs, and
`d_choose ω` has infinite branching. For the concrete P0–P3, `ToyCode`/constant
continuations give a finite `ResFuel`; P2's `rec_body` is structurally recursive on `x`, so
its `ResFuel` is finite for each concrete `x`.

**Stage 9 — ending / `MayEndAs`.**

```
ending_cases :
  InToy p code → MatchState ... (halted o tr) →
  (o ≡ returned ret0v) ⊎ (o ≡ aborted table_overflow) ⊎ ... -- no fault/user_abort/stopped/stack
may_end_as_ret0 :
  ... → ∥ MayEndAs K_toy (returned ret0v) tr ∥₁
may_end_as_abort :
  ... → ∥ MayEndAs K_toy (aborted table_overflow) tr ∥₁  -- Unit
may_end_as :
  {p w code B} → InToy p code → ResProof ... →
  (r) (o) (tr) → Ends r o tr →
  ¬ (o ≡ aborted stack_overflow) × ∥ MayEndAs K_toy o tr ∥₁
```

`MayEndAs K_toy (returned ret0v) trace` needs `status = 0`, `status < 256`,
`int u8 (pos 0) ≡ ret0v`, and `K_toy.ensures 0 (calls_in trace)`; `ret0v` is exactly
`int u8 (pos zero)` (`Toy.antt:33-34`), and `K_toy.ensures` is `status ≡ zero`
(`Toy.antt:60-68`). `MayEndAs _ (aborted table_overflow) _ = Unit`
(`Guarantee.antt:71`); `¬ (aborted table_overflow ≡ aborted stack_overflow)` by
constructor discrimination. `faulted`/`user_abort`/`stopped` are excluded by `ToyCode`/
`InToy` and `MayEndAs` (the latter two are empty/guarded; `Guarantee.antt:68-72`).
`NoStackAbort`/`¬ stack` are the stack-specific part.

**Stage 10 — `Keep_B` and `has_res`.**

```
keep_B_intro :
  {p w code B} → InToy p code → ResProof w code K_toy B →
  Keep_B p w K_toy B
has_res :
  {p w code B} → InToy p code → ResProof w code K_toy B →
  Keep_B p w K_toy B
```

`keep_B_intro`/`has_res` assemble `no_stack_fault`, `no_stack_abort`,
`may_end_as` (all endings), and the total clause (`ends_exists` + `may_end_as`). The
signature must include `InToy p code`; the status's `has_res` omits it and uses `p` in
`ResProof` (design typo). With R1/R2, P2 is per-`x`/per-args; with R4, the total clause is
derivable for `ToyCode`; without, it is not.

**Stage 11 — P0–P3 corollaries.**

```
has_res_P0 :
  {p} → InToy p codeP0 → (B : ℕ) → 96 ≤ B →
  Keep_B p toy_w K_toy B
has_res_P1 :
  {p} → InToy p codeP1 → (B : ℕ) → 112 ≤ B →
  Keep_B p toy_w K_toy B
has_res_P3 :
  {p} → InToy p codeP3 → (B : ℕ) → 104 ≤ B →
  Keep_B p toy_w K_toy B
has_res_P2 :
  {p} → InToy p codeP2 → (x : ℕ) → x < 256 → (B : ℕ) →
  64 + (x + 1) * 32 ≤ B →
  Keep_B_for_args p toy_w K_toy B [ int u8 (pos x) ]
```

P0/P1/P3 are argument-independent (`codeP0`/`P1`/`P3` ignore `args`; `Toy.antt:93-114`), so
one `ResProof` for `[]` covers all `ToyArgs`; `P0`/`P1`/`P3` provide it. P2 needs the
per-`x` form and R2/R3; the current `P2` (`Toy.antt:217-224`) supplies the per-`x`
`ResProof`, and `P2_threshold_args` (`Toy.antt:489-514`) supplies the side condition. A
universal P2 `Keep_B` at one `B` is false for small `B` (the `x=1`, `B=96` counterexample);
do not state it.

**Stage 12 — `valid_sound` → `Keep_B` (separate, M2).**

There is no small lemma. `valid_sound` (`Check.antt:614-625`) is about `ToyState`; `Keep_B`
is about `RunB`/`StackState`. A bridge needs:

```
abbrev StackCompilesTo (p : Program) (code : CodeTable)
    (codeL : FunctionId → List Instr) : Type 0
abbrev CertAgrees (cert : Cert) (w : FunctionId → ℕ) (code : CodeTable) : Type 0
abbrev ToyOf : StackState → ToyState
stack_toy_sim :
  StackCompilesTo p code codeL → CertAgrees cert w code →
  (s s' : StackState) → StackStep p w B s s' →
  ToyStep codeL table cert B (ToyOf s) (ToyOf s')
valid_sound_keep_link :
  ... → Valid codeL table cert → ... → NoCallFault (toy_run_of r) →
  ... -- then combine with ResProof for the stack bound
```

`CertAgrees` must include `φ f = w f`, the flat code `codeL f` is the compilation of the
tree `code f args`, and the target map covers the toy table. `NoCallFault` must be proved
from `ResProof`/`InToy`, not from `valid_sound`; `valid_sound` only gives `used ≤ B` at live
states (`Check.antt:622`). This bridge is a compile/refinement obligation, not a lemma that
can be added to the current `has_res`; keep it out of the tree-level proof.

**Stage 13 — probe witness mechanization (separate, L2).**

The current `GapsOK` is insufficient; add strict monotonicity and a coverage theorem, or
rename the theorem to a structural invariant. Proposed:

```
abbrev StrictGaps (imm : ℕ) : List ℕ → Type 0
StrictGaps imm [] = imm ≤ 4096
StrictGaps imm (k ∷ rest) = (k ≤ 4096) × ... -- increasing, gaps ≤ 4096, last + 4096 ≥ imm

gaps_strict :
  (imm prev : ℕ) (ks : List ℕ) → GapsOK imm prev ks →
  (Monotone ks) → ... → StrictGaps imm ks

pages_covered :
  (d imm : ℕ) (ks : List ℕ) → StrictGaps imm ks →
  (p : ℕ) → d ≤ p → p < d + imm →
  (k : ℕ) × (k ∈ ks) × (d + k ≤ p) × (p < d + k + 4096)

probe_witness_sound :
  {cert f pc imm d code} → ProbeWitness cert f pc imm d code →
  -- TouchSeq + StrictGaps imply every page in [d, d+imm] is touched
  PagesCovered d imm code

valid_probe_sound :
  Valid code table cert → ... → -- if the code is executed, the probe covers
  PagesCovered ...
```

`TouchSeq` must also require `ks` strictly increasing (`Check.antt:45-50`); `ProbeWitness`
must carry the monotonicity proof (`:68-76`). Without this, the current `GapsOK` accepts
`ks = [4096, 4095]`, `imm = 8191` (page 0 untouched); that is a concrete counterexample to
the intended probe coverage. `valid_sound` still will not consume it unless the toy machine
tracks touched pages; add a `touched`/`PageOK` state or a separate `probe_sound` theorem.
`FrameOK` similarly needs to be consumed by a real frame/stack model; the toy `touch` is a
no-op.

**Stage 14 — `first-actions §2` witness.**

```
first_actions_fault :
  {B F : ℕ} → B < F → (p : Program) (w : FunctionId → ℕ) (inv : Invocation) →
  (w 0 ≡ F) → (r : RunB p w B inv) → Starts_B p inv (r.state 0) →
  (t : ℕ) × (r.state t ≡ stack_fault ...) × ¬ NoStackFault r
witness_no_res :
  {B F : ℕ} → B < F → (w 0 ≡ F) →
  ¬ ResProof w code K_toy B
```

`first_actions_fault` uses the first `calls_fault` at the root: `Starts_B` gives `used=0`,
`calls_fault` needs `B < 0 + w0 = F`, which is the premise; the fault state is
`stack_fault` with `(0,F)` pushed. `witness_no_res` uses `entry_le : w0 ≤ B`, contradicting
`B < F = w0`. This mechanizes the first-actions witness at the abstract `RunB` level; a
concrete `p`/`InToy`/`w` is still needed to connect it to a MIR program. The status says
this is not mechanized (`m1-status.md:232-236`); this is the missing theorem.

### f.5 Dependency order (summary)

1. R1/R2/R3/R4 spec repairs (not lemmas).
2. Stage 0 arithmetic/list; Stage 1 `used_eq`/frames.
3. Stage 2 `first_actual`/`first_call`/`root_credit`.
4. Stage 3 `credit_init`/`credit_calls`/`credit_returns`/`credit_step`.
5. Stage 4 `ResMatch`/`ResCtx`/`MatchState`.
6. Stage 5 `step_match`.
7. Stage 6 `run_match`.
8. Stage 7 `no_calls_fault`/`no_stack_fault`/`no_stack_abort`.
9. Stage 8 `ResFuel`/`fair_no_infinite_stutter`/`run_terminates`/`ends_exists`.
10. Stage 9 `ending_cases`/`may_end_as`.
11. Stage 10 `keep_B_intro`/`has_res`.
12. Stage 11 P0–P3 corollaries; P2 per-`x`.
13. Stage 12 `valid_sound` bridge (separate, M2).
14. Stage 13 probe coverage (separate, L2).
15. Stage 14 first-actions witness (independent).

Stages 2–11 are the `has_res` path. Stage 12/13 are not needed for `has_res`; they are
separate L2 obligations. This is an important scoping correction: `valid_sound` is not a
premise of `Keep_B`; `Keep_B` is a tree-level statement. Trying to make `has_res` depend on
`valid_sound` creates a false dependency and does not address C1–C5.

---

## (g) Check-attempt log

### Environment

- `D:\rq1-work\rattle-src\rattle` exists; `D:\rq1-work\rattle-src\rattle\logic\stack\src`
  exists with the six `.antt` files.
- `D:\rq1-work\target\debug\antt.exe` exists.
- `D:\rq1-work\antt-cache3` exists and was used for the cached run.
- The `m1` copy and the `D:\rq1-work` copy are byte-identical:
  `Allow.antt` SHA-256 match, `Check.antt`, `Lib.antt`, `ResJudge.antt`,
  `StackMachine.antt`, `Toy.antt`, and `antt-project.json` all match. LF/CR check:
  all six files have 0 CR bytes; LF counts 27/723/10/63/349/514 respectively.
- The second extracted tree `D:\rq1-work\rattle-tree\rattle` has **no** `logic/stack`
  directory; every `.antt` file common to `rattle-src` and `rattle-tree` is byte-identical.
  This supports the "new library, no trusted `.antt` edits" claim; no `.git` is present, so
  commit `3237c14` provenance is not VCS-verified.

### Cached run

Command:

```powershell
$env:ANTT_CACHE_DIR = "D:\rq1-work\antt-cache3"
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 -j 1 logic\stack\src
```

Result: exit 0. Exact summary:

```text
Allow.antt: 2 declaration(s) admitted, 0 rejected, 0 with holes
Check.antt: 80 declaration(s) admitted, 0 rejected, 0 with holes
Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
StackMachine.antt: 33 declaration(s) admitted, 0 rejected, 0 with holes
Toy.antt: 61 declaration(s) admitted, 0 rejected, 0 with holes
library RattleStack: 6 module(s), 180 declaration(s) admitted, 0 not,
  with 137 module(s) of its dependencies (131 elaborated and 6 loaded from the cache);
  381 kernel item(s) of the loaded modules admitted on trust, not checked again;
  in 8.49 s
```

Warnings (not errors): `ResJudge.antt:10:26` 13 unused imports (`suc`, `zero`, `◌+◌`, ...);
`StackMachine.antt:8:29` 20 unused imports (`String`, `Call`, `Op`, ...);
`Toy.antt:11:44` 6 unused imports (`Invocation`, `Room`, `Allow`, ...). The cached run
admits 381 kernel items on trust (the 6 cached modules); this is why a fresh no-cache run
was also done.

### Fresh no-cache run

Command:

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 32GiB --no-cache -j 1 logic\stack\src
```

Result: exit 0. Exact summary:

```text
Allow.antt: 2 declaration(s) admitted, 0 rejected, 0 with holes
Check.antt: 80 declaration(s) admitted, 0 rejected, 0 with holes
Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
StackMachine.antt: 33 declaration(s) admitted, 0 rejected, 0 with holes
Toy.antt: 61 declaration(s) admitted, 0 rejected, 0 with holes
library RattleStack: 6 module(s), 180 declaration(s) admitted, 0 not,
  with 137 module(s) of its dependencies (137 elaborated);
  1193 kernel item(s) ...; each task allowed 32GiB of values;
  in 8.68 s
```

This is the run that verifies the status's `m1-status.md:33-38` claim. It finished in under
9 seconds, well inside the 15-minute box. No `TacticRefused`, no `NoModule`, no `Parse`, no
rejected declaration.

### Stale-log note

`D:\rq1-work\check_final_nocache.log` (an older log) reports 153 declarations with
`Check` 65 / `StackMachine` 26 / `Toy` 56; it predates the current source revision and
should not be used as evidence for the 180 claim. `D:\rq1-work\check_final2.log` reports
180 with the same per-module counts as above; the fresh run here is the authoritative
check. The status's "fresh no-cache" claim is correct for the current files.

### What the check does and does not establish

- It establishes that every declaration is admitted and every proof term is accepted under
  the checker; there are no AnTT syntax/type errors in the six files. This is why this
  audit does not assert any "syntax error" or "type error": the fresh check is green.
- It does **not** establish any of the semantic gaps in (d): the P2 universal counterexample,
  the `Allow`/`change` guard, the total clause, the `valid_sound` fault gap, or the
  `GapsOK` coverage gap are all checker-invisible. They are specification/logical gaps, not
  parser/type failures.
- `0 holes` means no unfinished proof holes in the admitted declarations; it does not mean
  the library's specifications are adequate for M1.

---

## Appendix A — the 180-count versus alternative conventions

Under the checker convention: `Allow` 2 + `Check` 80 + `Lib` 0 + `ResJudge` 4 +
`StackMachine` 33 + `Toy` 61 = 180. The following are **not** counted:

- `Allow.antt` two `mod` headers (`:9`, `:16`).
- `ResJudge.antt` two `mod` headers (`:9`, `:31`); `Res`'s four constructors
  (`d_ret` 35, `d_reserve` 36, `d_choose` 39, `d_call` 42); `ResRow`'s two fields and
  `ResProof`'s four fields.
- `StackMachine.antt` `StackState`'s three constructors, `StackStep`'s seven, `StepB`'s two;
  `StackThread`'s three fields, `FairB`'s one, `RunB`'s two, `ErasedRun`'s two.
- `Toy.antt` two `mod` headers (top-level `:7`, section `:116`); no data/record declarations.
- `Check.antt` one `mod` header (`:6`); 31 constructors and 25 record fields.
- `Lib.antt` five `pub mod` re-exports.

If one counted `mod`s/constructors/fields, the totals would be larger and would not match
the checker's "declaration(s) admitted" line. The claimed 2/80/0/4/33/61 is exactly the
checker convention; there is no mismatch to explain.

## Appendix B — exact `calls_fault`/`used_eq` arithmetic

`frame_sum : List ActiveFrame → ℕ` is
`frame_sum [] = zero`, `frame_sum (fr ∷ rest) = fr.1 + frame_sum rest`
(`StackMachine.antt:38-40`). `used_eq st` is `st.used ≡ frame_sum st.frames` (`:47-48`).
`stack_new inv` has `frames = []`, `used = zero` (`:50-51`), so `used_eq` holds. If
`used_eq st` holds and `calls` pushes `(callee.id, w callee.id)` and sets
`used = st.used + w callee.id` (`:83-90`), then

```
frame_sum ((callee.id, w callee.id) ∷ st.frames)
  = w callee.id + frame_sum st.frames
  = w callee.id + st.used
  = st.used + w callee.id.
```

`calls_fault` uses exactly the same push and used increment (`:101-105`), so it preserves
the equation in the `stack_fault` state. `returns` with `frames = fr ∷ rest` and
`used = st.used - fr.1` (`:113-121`) preserves it if `fr.1 ≤ st.used`:
`st.used = fr.1 + frame_sum rest`, so `st.used - fr.1 = frame_sum rest`. `chooses` and
`reserves` leave both components unchanged (`:62-75`). Thus **`calls_fault` does maintain
`used = Σ frames`**; the issue is that this is an external invariant, not a type field, and
no theorem states it. `Starts_B` only gives `frames ≡ []` and `used ≡ zero` (`:252-258`);
`used_eq` follows definitionally, but the library never uses it. `returns` also does not
require `fr` to be the callee's frame; for reachable states the head frame is the one pushed
by the last call, but the type does not enforce that stronger invariant.

## Appendix C — P2 counterexample, fully explicit

Take the P2 code table `codeP2` (`Toy.antt:103-108`), `toy_w 0 = 64`, `toy_w 3 = 32`
(`Toy.antt:50-57`), and `B = 96`.

- `P2 0 _ 96 _` is a `ResProof T toy_w codeP2 K_toy 96`: `x=0`, `hx : 0<256`,
  `hB : 64 + (0+1)*32 = 96 ≤ 96` (`Toy.antt:217-224`).
- `RequiresToy (call (callee_of 0) [ int u8 (pos 1) ] u8c) [ int u8 (pos 1) ]` holds:
  `callee.id = 0`, `generic_args = []`, `x=1<256` (`StackMachine.antt:278-282`).
- The actual run at `B=96`:
  - `Starts_B` gives `used=0`, `frames=[]`, thread `new_thread inv`.
  - First `calls` to main: guard `0 + 64 ≤ 96`; push `(0,64)`, `used=64`; enter
    `codeP2 0 [int 1] = frame (call_tree 3 [int 1] ...)`.
  - `reserves` for the frame; then `calls` to rec(1): guard `64 + 32 ≤ 96`; push `(3,32)`,
    `used=96`; enter `codeP2 3 [int 1] = frame (call_tree 3 [int 0] ...)`.
  - `reserves`; then `calls` to rec(0): guard `96 + 32 ≤ 96` is false; `calls_fault`
    applies (`over : 96 < 128`); `stack_fault` with `used=128`.
  - `NoStackFault` fails at that time. `Keep_B` requires `NoStackFault` for every
    `Runs_B`; the run is fair (it moves until the fault, then stutters at a non-live
    state), so `Runs_B` holds; `Keep_B` is false.
- Therefore `has_res : ResProof ... 96 → Keep_B ... 96` is false for this P2 instance.
  A single `ResProof` for `x=0` cannot cover the `x=1` invocation. The same argument works
  for any `B` smaller than `64 + (x+1)*32` for some `x<256`; a universal `Keep_B` needs
  either a per-args statement or a `ResProof` family plus a `Side_B`/`RequiresToy` budget
  premise.

This counterexample does not contradict the P2 positive theorem: `P2 1 _ 128 _` is a
separate proof at `B=128`. It contradicts the *universal* `Keep_B`/single-`ResProof`
interface, which is what `m1-status.md:228` states.
