# Implementation round 1 — M1 AnTT toy library (2026-12-22)

Scope: `m1/rattle/logic/stack/src/{Allow,Check,Lib,ResJudge,StackMachine,Toy}.antt`.
Checker tree: `D:\rq1-work\rattle-src\rattle`; binary: `D:\rq1-work\target\debug\antt.exe`.
Baseline before this round: 6 modules, 180 declarations, 0 rejected, 0 holes
(Allow 2, Check 80, Lib 0, ResJudge 4, StackMachine 33, Toy 61).

## (a) Verdict

**The tree is green at 220 declarations. Items 1–5 are implemented and checked.
`has_res` itself is still not proved, and this report does not claim it is.**

Now checked:

- `ResProof` is indexed by an argument predicate and stores a row *for every admitted
  argument list*, not one arbitrary `args`. `RequiresToy` now constrains the whole
  invocation (callee id, generic arguments, `inv.arguments`, result type); `Keep_B` no
  longer quantifies a free `args`; `requiresToy_args` projects the argument component.
- P0/P1/P3 positives are universal over `ToyArgs`; P2 is preserved per `x` under
  `P2Args x`, and a new universal P2 positive exists at `B ≥ 8256`.
- The audit's P2 counterexample is *excluded by construction*: `no_P2_at_96` is a checked
  theorem, and `P2_threshold` proves any universal P2 proof needs `B ≥ 8256`.
- Stored negatives: `no_P0_at_64` (N2a), `no_P2_at_96` (N2b), `no_P0_at_95`,
  `no_P1_at_111`, `no_P3_at_103`, `no_P2_x1_at_96`.
- `GapsOK` is strictly increasing (`prev < k`); `no_gaps_desc` rejects the audit's
  `[4096, 4095]` counterexample, and `fixtValid` still checks.
- Root credit: `root_step_kind`, `root_step_head`, `root_step_calls`,
  `root_fault_guard`, `root_calls_guard`, and `entry_le_is_root_guard` are checked
  lemmas. They show that from the root call node only `calls`/`calls_fault` are possible,
  that `entry_le` excludes the fault and supplies the `calls` guard, and that the pushed
  head frame is `(0, w 0)`.
- `used_eq` credit invariant: `used_eq_start`, `used_eq_push`, `used_eq_restore`,
  `used_eq_push_at`, `used_eq_restore_at`, `stack_used_eq`, and `used_eq_step` are checked.
- A checked `HasRes` *type* names the `has_res` obligation and the seven remaining
  proof obligations O1–O7. No proof term is supplied.

Still open (unchanged by this round unless stated):

- `InToy : Program → CodeTable → Type` does not exist (audit C4); `HasRes` takes it as a
  parameter.
- `K` is still inert in `Res`/`ResProof` (audit C1); `HasRes` still carries it but no
  field proves `K_toy.ensures` or `K_toy.total`.
- `ResMatch`/`ResCtx`/`MatchState`, `step_match`, `run_match`, `no_calls_fault`,
  `no_stack_fault`, `no_stack_abort`, the ending/`MayEndAs` analysis, and the total
  clause (audit C5) are not proved.
- The `RunB`-level first-move selection (using `FairB` to pick the least actual move and
  the `Starts_B`-to-`new_thread inv` equality) is not mechanized. The root-step inversion
  and guard reconciliation are checked; the finite-search wrapper is not.
- `valid_sound → Keep_B` and the `Allow`/`allow_spend` guard issue (audit H1/H2) are
  untouched.
- `GapsOK` now rejects descending lists, but the page-coverage theorem (every page in
  `[d, d+imm]` is touched) and consumption of `frame`/`probe` by `valid_sound` are not
  added.

## (b) Changed files

Only library files were edited. `Allow.antt` and `Lib.antt` are unchanged.

| File | Declarations | Summary |
|---|---:|---|
| `ResJudge.antt` | 4 (same count) | `ResProof` lost `args`/`row0`; gained `Admitted : List Value → Type 0`, `row : (args) → Admitted args → ResRow w code 0 args`, and pointwise `entry_need`. `ResRow`/`Res` unchanged. |
| `StackMachine.antt` | 33 → 56 | Added `ToyArgs`, `invocation_arguments`, `requiresToy_args`; `RequiresToy` is now `Invocation → Type 0` and constrains `arguments`/`result`; `Keep_B` quantifies only `inv`. Added root-step helpers (`node_shape`, `thread_shape`, `step_kind`, `thread_node`, `node_call_id`, `step_head`, `head_frame`, `head_pair_eq`), root lemmas (`root_step_kind`, `root_step_head`, `root_fault_guard`, `root_calls_guard`, `root_step_calls`), and the credit invariant (`used_eq_start`, `used_eq_push`, `used_eq_restore`, `used_eq_push_at`, `used_eq_restore_at`, `stack_used_eq`, `used_eq_step`). `no_none_some` made `pub` (used by public root lemmas). |
| `Toy.antt` | 61 → 77 | Generalized `rowP0`/`rowP1`/`rowP3` to all argument lists; P0/P1/P3 now produce `ResProof ... ToyArgs B`. Added `P2Args`, `rowP2_nil`, `rowP2_single`, `rowP2_any`, `rowP2_any_need`, `P2_universal` (B ≥ 8256), `P2_root_need`, universal `P2_threshold`. Rewrote `P0_threshold`/`P1_threshold`/`P3_threshold` and `P2_threshold_args` for the family index. Added the six negative fixtures, `entry_le_is_root_guard`, and the `HasRes` type with obligations O1–O7. |
| `Check.antt` | 80 → 81 | `GapsOK` strict step `(prev < k)`; added `no_gaps_desc : ¬ GapsOK 8191 zero [4096, 4095]`; `fixt_probe_witness` gap proof updated to the three-part conjunction. |

All six `.antt` files in the repo and in `D:\rq1-work\rattle-src\rattle\logic\stack\src`
are byte-identical after the final copy. All are LF-only, no BOM, zero CR bytes. No new
`axiom`/`postulate`/`opaque`/`sorry`/`admit` token appears.

## (c) Final check

Exact command:

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 32GiB --no-cache -j 1 logic\stack\src
```

Exit code: 0. Exact final output:

```text
logic\stack\src\Allow.antt: 2 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Check.antt: 81 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt:10:26: warning: 13 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 10 more: take them off those lines (`antt check logic\stack\src\ResJudge.antt` says where)
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\StackMachine.antt:8:29: warning: 15 names that this file's `use` lines bring in are used by nothing in it: `String`, `for_frame`, `for_scope` and 12 more: take them off those lines (`antt check logic\stack\src\StackMachine.antt` says where)
logic\stack\src\StackMachine.antt: 56 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt:11:44: warning: 6 names that this file's `use` lines bring in are used by nothing in it: `Invocation`, `Room`, `Allow` and 3 more: take them off those lines (`antt check logic\stack\src\Toy.antt` says where)
logic\stack\src\Toy.antt: 77 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 6 module(s), 220 declaration(s) admitted, 0 not, with 137 module(s) of its dependencies (137 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 1226 kernel item(s) of this library or of what it reaches; each task was allowed 32GiB of values (--memory-limit; the default is 8GiB)
logic\stack\antt-project.json: 1 library checked together: 6 module(s), 220 declaration(s) admitted, 0 not, in 8.40 s
```

Per-module counts: Allow 2, Check 81, Lib 0, ResJudge 4, StackMachine 56, Toy 77
(sum 220). Warnings are pre-existing unused-import warnings plus the newly public helpers;
there are no rejected declarations and no holes.

## (d) `ResProof`/`RequiresToy` design

### New `ResProof` (`ResJudge.antt`)

```text
pub record ResProof (w) (code) (K) (Admitted : List Value → Type 0) (B) where
  pub entry_le : w 0 ≤ B
  pub row : (args : List Value) → Admitted args → ResRow w code 0 args
  pub entry_need : (args : List Value) → (h : Admitted args)
      → (row args h).need ≤ B - w 0
```

The single `args` field and `row0` are gone. A `ResProof` is now a *family* of root rows,
one for every list satisfying `Admitted`; `entry_need` is pointwise. `Admitted` is a
parameter rather than a reference to `RequiresToy`, so `ResJudge` stays below the
decorated machine and there is no module cycle. The toy instantiates `Admitted := ToyArgs`.

### New `RequiresToy` / `Keep_B` (`StackMachine.antt`)

```text
abbrev pub ToyArgs : List Value → Type 0
ToyArgs [] = Unit {0}
ToyArgs (v ∷ []) = (x : ℕ) × (x < 256) × (v ≡ int u8 (pos x))
ToyArgs _ = ⊥

abbrev pub RequiresToy : Invocation → Type 0
RequiresToy (call callee arguments result) =
    (callee.id ≡ 0) × (callee.generic_args ≡ [])
  × ToyArgs arguments
  × (result ≡ scalar (Ty.int u8))

abbrev pub Keep_B ... =
    (inv : Invocation) → RequiresToy inv
  → (r : RunB p w B inv) → Runs_B p w B inv r → ...
```

`inv.arguments` and `inv.result` are now part of the precondition; `Keep_B` has no free
`args` to disagree with the invocation.

### Why the P2 counterexample is excluded

At `B = 96`, the old `P2 0` stored `args = [int u8 (pos 0)]` and `RequiresToy` admitted
`x = 1` as a separate free list. The old run `main(1) -> rec(1) -> rec(0)` therefore
reached `calls_fault`. Under the new design, a `ResProof ... ToyArgs 96` would have to
provide a row for `[int u8 (pos 1)]`, whose body at `need` implies
`32 + 32 * 1 ≤ need` (`P2_root_need`) and `need ≤ 96 - 64 = 32` (`entry_need`) — a
contradiction. This is stored as the checked theorem:

```text
no_P2_at_96 :
  (B : ℕ) → ResProof T toy_w codeP2 K_toy ToyArgs B → B ≡ 96 → ⊥
```

Consequently:

- `P2` (per `x`) is preserved with the stronger index `P2Args x`, not a free `args` field.
- `P2_threshold` is the unconditional universal threshold:
  `ResProof ... ToyArgs B → 8256 ≤ B` (worst case `x = 255`).
- `P2_universal` is the inhabited universal positive: `8256 ≤ B →
  ResProof ... ToyArgs B`. The universal statement is therefore both statable and
  inhabited, but only at the budget that covers every admitted argument; it is honestly
  *false* at 96, which `no_P2_at_96` records.

P0/P1/P3 code tables ignore their arguments, so their rows were generalized to
`(args : List Value) → ResRow ... 0 args` and their positives now cover all `ToyArgs`.
Their threshold theorems still extract the empty-list row and remain 96/112/104.

Residual gap: `K` is still a parameter with no field in `ResProof`; `ResProof` proves the
row/threshold facts, not `K_toy.ensures`/`K_toy.total`. This is audit C1 and remains open.
The `Admitted` parameter is now linked to the invocation: `invocation_arguments` projects
the argument list and `requiresToy_args : (inv : Invocation) → RequiresToy inv →
ToyArgs (invocation_arguments inv)` is checked. Thus `HasRes` uses `Admitted := ToyArgs`
without a packaging gap; the universal statement is fully statable.

## (e) Negative fixtures and `GapsOK`

Checked negative theorems (all in `Toy.antt`, inside the `T` section):

| Name | Statement | Role |
|---|---|---|
| `no_P0_at_64` | `B ≡ 64 → ResProof ... codeP0 ToyArgs B → ⊥` | N2a |
| `no_P2_at_96` | `B ≡ 96 → ResProof ... codeP2 ToyArgs B → ⊥` | N2b / audit counterexample |
| `no_P0_at_95` | `B ≡ 95 → ResProof ... codeP0 ToyArgs B → ⊥` | P0 below threshold |
| `no_P1_at_111` | `B ≡ 111 → ResProof ... codeP1 ToyArgs B → ⊥` | P1 below threshold |
| `no_P3_at_103` | `B ≡ 103 → ResProof ... codeP3 ToyArgs B → ⊥` | P3 below threshold |
| `no_P2_x1_at_96` | `B ≡ 96 → ResProof ... (P2Args 1) B → ⊥` | per-`x` P2 below threshold |

`GapsOK` (`Check.antt`) now has the strict step:

```text
GapsOK imm prev [] = imm ≤ prev + 4096
GapsOK imm prev (k ∷ rest) = (prev < k) × (k ≤ prev + 4096) × GapsOK imm k rest
```

The added theorem

```text
no_gaps_desc : ¬ GapsOK 8191 zero [ 4096, 4095 ]
```

is checked. The previous condition accepted that list; the strict `prev < k` rejects it at
the second touch. The positive fixture `fixtValid` still checks with
`gaps = (omega, omega, omega)` for `ks = [4096]`, `imm = 8192`.

Open: this is a monotonicity fix, not the full page-coverage theorem. `TouchSeq` still
does not state that `ks` is strictly increasing at the instruction level, and no
`pages_covered` theorem relates `GapsOK` to every page in `[d, d+imm]`.

## (f) Attempted but reverted

1. **Toy.antt encoding accident (fully reverted).** A PowerShell
   `Get-Content`/`Set-Content` replacement of `r.body r.need refl` → `... omega` decoded
   the UTF-8 source under the console encoding, corrupting `ℕ`, `𝓁`, `⊕`, etc. (first
   failure: `Parse: control character U+009D`; the file also acquired a UTF-8 BOM). The
   file was restored with `git checkout -- m1/rattle/logic/stack/src/Toy.antt`, and every
   Toy edit was reapplied through the edit tool. The final file is LF-only, no BOM, and
   byte-identical to the checker-tree copy. No proof content was lost.
2. **`refl` for `need ≤ need` (corrected, not reverted).** `r.body r.need refl` was
   rejected because the second argument is a `≤` proof, not an equality; `omega` is used
   instead. This was a local syntax/type correction, not an abandoned design change.
3. **Direct `used_eq_push`/`used_eq_restore` in `used_eq_step` (superseded).** The
   record-update shape left the implicit `st`/`thread` undetermined. The `_at` variants
   (`used_eq_push_at`, `used_eq_restore_at`) are used for the step proof; the state-level
   lemmas remain as checked API. No declaration was removed.
4. **First `root_fault_guard`/`root_calls_guard` bodies (corrected).** `omega` on
   `hg : g ≡ zero` could not rewrite `w g`; `subst (λ x. w x ≤ B) (sym hg) hentry` is used.
   No functional rollback.

No functional theorem was attempted and abandoned. The only rollback was the file
encoding restore in item 1.

## (g) Next dependency-ordered steps

1. **Define `InToy` (audit C4).** A record over `Program`/`CodeTable` with `main_fn`,
   `functions`, `enter_agree`, `ToyCode`, and `no_foreign`/`no_system_calls`/`no_statics`
   as in audit f.2. Then `HasRes` is the theorem to prove, not a parameter.
2. **ResMatch layer.** Define `ResCtx` and `MatchState` (audit f.4 Stage 4), using the
   checked `stack_used_eq`/`used_eq_step` for the credit component. Prove `step_match` for
   all seven `StackStep` constructors; `calls_fault` is the credit contradiction
   (`st.used + n = B` versus `over`).
3. **First-move wrapper (remaining part of item 5).** From `Starts_B`, derive
   `st.thread ≡ new_thread inv`; from `FairB`, find the least actual move by finite search;
   stutters preserve the root state; then apply `root_step_kind`, `root_step_calls`,
   `root_step_head`, and `entry_le_is_root_guard`.
4. **Termination/ending (audit C5).** Add a finite `ResFuel`/`ToyRes` (constant
   continuations for P0–P3), prove `fair_no_infinite_stutter`, `run_terminates`,
   `ends_exists`, and the `MayEndAs K_toy` cases; prove the `K_toy` content (C1) from
   `ToyCode`/`ret0`.
5. **Assemble `has_res`** from steps 1–4; then, separately, build the
   `valid_sound → Keep_B` compile/refinement bridge and address the `Allow`/`allow_spend`
   unconditional `change` (audit H1).
6. **Probe coverage.** Add strict `TouchSeq`/`ProbeWitness` monotonicity and a
   `pages_covered` theorem; decide whether `valid_sound` should consume `frame`/`probe`.
7. Re-run the exact check command after each step; keep the tree at 0 rejected / 0 holes.
