# Concrete `Resources` / `Table ℕ` instance — 2026-12-25

Work tree: `D:\rq1-work\work-resources` (fresh copy of `D:\rq1-work\rattle-src\rattle`).
Checker: only `powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-resources`
(16 GiB Job Object cap, one at a time, 180 s timeout).

## Verdict

**Green at 1562 declarations, 25 modules, 0 rejected, 0 holes.**
Baseline was 1545 declarations, 24 modules. Added one module, `ResourcesInst.antt`
(17 declarations), and one `pub mod ResourcesInst` line in `Lib.antt`.

A concrete `Resources` and `Table ℕ` are constructed from the trusted
`RattleSep.Proofs.Model.build_model`:

```antt
abbrev pub modelW : Wanted
modelW = a_table ℕ zero

abbrev pub model : (R : Resources) × Available ⦃R = R⦄ modelW
model = build_model modelW

abbrev pub modelR : Resources
modelR = model.0

instance abbrev pub modelResources : Resources
modelResources = modelR

abbrev pub modelT : Table ⦃R = modelR⦄ ℕ
modelT = model.1.0
```

`modelR` and `modelT` are closed terms (no section parameters). `modelT` is the
`Table ℕ` component of the trusted model's `Available` package for
`a_table ℕ zero`. No new axiom, postulate, opaque, sorry, or admit was added.
No trusted file was edited.

## New declarations in `logic/stack/src/ResourcesInst.antt` (17)

| # | Name | Type |
|---:|---|---|
| 1 | `modelW` | `Wanted` |
| 2 | `model` | `(R : Resources) × Available ⦃R = R⦄ modelW` |
| 3 | `modelR` | `Resources` |
| 4 | `modelResources` | `Resources` (public instance abbrev, body `modelR`) |
| 5 | `modelT` | `Table ⦃R = modelR⦄ ℕ` |
| 6 | `allowModel` | `ℕ → Assertion ⦃R = modelR⦄` |
| 7 | `allowModel_zero` | `allowModel zero ≡ emp ⦃R = modelR⦄` |
| 8 | `allow_spend_model` | `{m w : ℕ} → w ≤ m → Allow ⦃R = modelR⦄ modelT m ⊢ upd (Allow ⦃R = modelR⦄ modelT (m - w))` |
| 9 | `allow_split_model` | `{m w : ℕ} → w ≤ m → Allow ⦃R = modelR⦄ modelT m ⊢ upd (Allow ⦃R = modelR⦄ modelT (m - w) ∗ Top ⦃R = modelR⦄ modelT (m - w) w)` |
| 10 | `allow_rejoin_model` | `{k w : ℕ} → Allow ⦃R = modelR⦄ modelT k ∗ Top ⦃R = modelR⦄ modelT k w ⊢ Allow ⦃R = modelR⦄ modelT (k + w)` |
| 11 | `res_ret_model` | `Res ⦃R = modelR⦄ modelT toy_w codeP0 0 0 ret0` |
| 12 | `P0_model` | `ResProof ⦃R = modelR⦄ modelT toy_w codeP0 K_toy ToyArgs 96` |
| 13 | `allow_spend_96_32` | `Allow ⦃R = modelR⦄ modelT 96 ⊢ upd (Allow ⦃R = modelR⦄ modelT 64)` |
| 14 | `allow_split_96_32` | `Allow ⦃R = modelR⦄ modelT 96 ⊢ upd (Allow ⦃R = modelR⦄ modelT 64 ∗ Top ⦃R = modelR⦄ modelT 64 32)` |
| 15 | `allow_rejoin_64_32` | `Allow ⦃R = modelR⦄ modelT 64 ∗ Top ⦃R = modelR⦄ modelT 64 32 ⊢ Allow ⦃R = modelR⦄ modelT 96` |
| 16 | `leaf_keep_R_model` | `Keep_BR PortNilArgs leafProgram port_zero_w K_toy 64` |
| 17 | `has_res_model` | `{p : Program} {w : FunctionId → ℕ} {code : CodeTable} {B : ℕ} → HasRes ⦃R = modelR⦄ modelT p w code K_toy B` |

## What is constructed / proved

- **Concrete model instance:** `modelR : Resources` and `modelT : Table ℕ` are
  closed terms from `build_model (a_table ℕ zero)`. The `Resources` record is the
  trusted model's `resources` (carrier `Both`, product algebra of cells and slots);
  the table is the trusted `table_at` table for `ℕ` with blank `zero`.
- **`Allow` over the concrete table:** `allowModel n = Allow ⦃R = modelR⦄ modelT n`
  is an `Assertion ⦃R = modelR⦄`; `allowModel_zero` is `refl` (the zero allowance is
  `emp`).
- **Allowance moves at the concrete table:** `allow_spend_model`,
  `allow_split_model`, and `allow_rejoin_model` are the three public moves
  instantiated at `modelT`; `allow_spend_96_32`, `allow_split_96_32`, and
  `allow_rejoin_64_32` are ground 96/32 instances.
- **Concrete `Res` and `ResProof`:** `res_ret_model` inhabits
  `Res ⦃R = modelR⦄ modelT toy_w codeP0 0 0 ret0`; `P0_model` inhabits
  `ResProof ⦃R = modelR⦄ modelT toy_w codeP0 K_toy ToyArgs 96` (from `Toy.P0`).
- **Ground `Keep_BR`:** `leaf_keep_R_model` is `leaf_keep_R ⦃R = modelR⦄ modelT 64`,
  a parameter-free `Keep_BR PortNilArgs leafProgram port_zero_w K_toy 64` for the
  concrete leaf program and the repaired `InToyR` relation.
- **`HasRes` at the concrete model:** `has_res_model` is
  `has_res_HasRes ⦃R = modelR⦄ modelT`, giving `HasRes` for every program, weight,
  code table, and budget at `modelT`.

## What is still abstract / open

- **H1 semantic-model residual:** the specific audit residual "no semantic
  `Resources`/`Table` model instance is constructed" is now closed: `modelR` and
  `modelT` are concrete and `Allow`/`Res`/`ResProof` are instantiated at them.
- **H1 semantic link remains open:** no theorem relates `Allow modelT n` to
  `StackThread.used`, `B`, or `w`; the model is the trusted generic model, not a
  bespoke interpretation of the toy's allowance cells. `d_call.spend` is consumed by
  `step_match_enter`/`ResCtx` (round 3), but there is still no semantic soundness
  theorem for `Allow` in the model.
- **`has_res` with legacy `InToy`:** `Toy.InToy` is uninhabited
  (`ToyProgram.intoy_uninhabited`), so `has_res` cannot be applied to a concrete
  `InToy` inhabitant. `has_res_model` is the model-only `HasRes` result; the ground
  `Keep_BR` result is `leaf_keep_R_model`, which uses the repaired `InToyR`.
- **P1/P2/P3 at the concrete model:** not included (see failed attempt below).
  `P0_model` is the concrete `ResProof`; the other P-code tables remain available
  only in their section-parameterized forms.

## Failed / reverted attempts

1. **Private-name imports.** First draft imported `ToyArgs` from `RattleStack.Toy`
   and `leafBody`, `NilArgs`, `zero_w` from `RattleStack.InToyFix`. Checker rejected:
   `ToyArgs` is in `RattleStack.StackMachine`; the three `InToyFix` names are private.
   Fixed by importing `ToyArgs` from `StackMachine` and dropping the private leaf
   names.
2. **`ConcreteT1` import with level parameter.** `from RattleStack.ConcreteT1 {𝓁}`
   was rejected: `ConcreteT1` has no level parameters. Dropped; `ConcreteT1` is also
   monomorphic at level 0, while `ResourcesInst` is level-polymorphic.
3. **Implicit `Resources` arguments.** `Assertion` and the infix `⊢` needed an
   explicit `⦃R = modelR⦄` / instance. Fixed with `Assertion ⦃R = modelR⦄` and
   `instance abbrev pub modelResources : Resources` (body `modelR`), which the
   checker accepted after marking it `pub`.
4. **OOM on extra P-code instances.** Adding `P1_model`, `P2_model`, `P3_model`,
   `res_ret_model`, and `rowP0_model` in one step hit the 16 GiB cap:
   `memory allocation of 917504 bytes failed`, peak 16383.9 MB, exit 1. Reverted to
   the 16-declaration version, then added only `res_ret_model`; that passed at
   16376.4 MB. `P1_model`, `P2_model`, `P3_model`, and `rowP0_model` are not in the
   final tree.

## Dependency count and check time

- Dependency modules: **229** (baseline 180; +49 from importing
  `RattleSep.Proofs.Model` and its closure).
- Final check: **12.85 s**, peak process/job **16376.5 MB**, cap 16.0 GB.
- `ResourcesInst.antt`: 17 declarations admitted, 0 rejected, 0 holes.
- `Lib.antt`: 0 declarations admitted (only the added `pub mod ResourcesInst`).

## Hygiene

- `ResourcesInst.antt`: 4137 bytes, 0 CR, no BOM, no `axiom`/`postulate`/`opaque`/
  `sorry`/`admit` tokens.
- `Lib.antt`: 529 bytes, 0 CR, no BOM, no forbidden tokens.
- `logic/sep` in `work-resources` is byte-identical to `rattle-src/rattle` (0 diffs).
- Only `logic/stack/src/ResourcesInst.antt` (new) and `logic/stack/src/Lib.antt`
  (one `pub mod` line) differ from the source tree under `logic/stack/src`.

## Exact final check output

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
logic\stack\src\ToyProgram.antt:7:50: warning: 25 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `◌-◌`, `lt_of_not-le` and 22 more: take them off those lines (`antt check logic\stack\src\ToyProgram.antt` says where)
logic\stack\src\ToyProgram.antt: 35 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\InToyFix.antt:19:52: warning: 17 names that this file's `use` lines bring in are used by nothing in it: `upd`, `◌∗◌`, `◌⊢◌` and 14 more: take them off those lines (`antt check logic\stack\src\InToyFix.antt` says where)
logic\stack\src\InToyFix.antt: 62 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Replay.antt:26:88: warning: 17 names that this file's `use` lines bring in are used by nothing in it: `returned`, `Ends`, `FairB` and 14 more: take them off those lines (`antt check logic\stack\src\Replay.antt` says where)
logic\stack\src\Replay.antt: 85 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2Sim.antt: 54 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L2SimInhabit.antt:8:50: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `Call`, `Op` and 7 more: take them off those lines (`antt check logic\stack\src\L2SimInhabit.antt` says where)
logic\stack\src\L2SimInhabit.antt: 47 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\HasRes.antt:13:52: warning: 56 names that this file's `use` lines bring in are used by nothing in it: `upd`, `◌∗◌`, `◌⊢◌` and 53 more: take them off those lines (`antt check logic\stack\src\HasRes.antt` says where)
logic\stack\src\HasRes.antt: 90 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1.antt:24:26: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌≤◌`, `◌+◌` and 7 more: take them off those lines (`antt check logic\stack\src\Theorem1.antt` says where)
logic\stack\src\Theorem1.antt: 16 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\L3.antt:12:26: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `suc`, `Assumptions`, `Intrinsic` and 7 more: take them off those lines (`antt check logic\stack\src\L3.antt` says where)
logic\stack\src\L3.antt: 50 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1L3.antt:9:26: warning: 27 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌+◌`, `◌<◌` and 24 more: take them off those lines (`antt check logic\stack\src\Theorem1L3.antt` says where)
logic\stack\src\Theorem1L3.antt: 7 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ConcreteT1.antt:8:50: warning: 34 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `nonzero_addresses`, `Builtin` and 31 more: take them off those lines (`antt check logic\stack\src\ConcreteT1.antt` says where)
logic\stack\src\ConcreteT1.antt: 87 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1Closed.antt:9:26: warning: 26 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 23 more: take them off those lines (`antt check logic\stack\src\Theorem1Closed.antt` says where)
logic\stack\src\Theorem1Closed.antt: 12 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\KeepBE.antt:10:50: warning: 91 names that this file's `use` lines bring in are used by nothing in it: `◌<◌`, `◌-◌`, `await_reply` and 88 more: take them off those lines (`antt check logic\stack\src\KeepBE.antt` says where)
logic\stack\src\KeepBE.antt: 89 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\PortR.antt:24:67: warning: 32 names that this file's `use` lines bring in are used by nothing in it: `usual_assumptions`, `pos`, `Ty` and 29 more: take them off those lines (`antt check logic\stack\src\PortR.antt` says where)
logic\stack\src\PortR.antt: 171 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Witness.antt:14:55: warning: 14 names that this file's `use` lines bring in are used by nothing in it: `◌-◌`, `Event`, `Outcome` and 11 more: take them off those lines (`antt check logic\stack\src\Witness.antt` says where)
logic\stack\src\Witness.antt: 57 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\PortR2.antt:17:55: warning: 89 names that this file's `use` lines bring in are used by nothing in it: `◌-◌`, `await_reply`, `find_thread_local` and 86 more: take them off those lines (`antt check logic\stack\src\PortR2.antt` says where)
logic\stack\src\PortR2.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\LeafClose.antt:11:40: warning: 68 names that this file's `use` lines bring in are used by nothing in it: `◌+◌`, `◌<◌`, `◌-◌` and 65 more: take them off those lines (`antt check logic\stack\src\LeafClose.antt` says where)
logic\stack\src\LeafClose.antt: 80 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResourcesInst.antt: 17 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt:10:92: warning: 48 names that this file's `use` lines bring in are used by nothing in it: `for_tables`, `calls_in`, `pos` and 45 more: take them off those lines (`antt check logic\stack\src\Term.antt` says where)
logic\stack\src\Term.antt: 70 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Vacuity.antt:8:40: warning: 78 names that this file's `use` lines bring in are used by nothing in it: `◌+◌`, `String`, `Room` and 75 more: take them off those lines (`antt check logic\stack\src\Vacuity.antt` says where)
logic\stack\src\Vacuity.antt: 92 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 25 module(s), 1562 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 3824 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 25 module(s), 1562 declaration(s) admitted, 0 not, in 12.85 s
antt-cap: peak process 16376.5 MB, peak job 16376.5 MB, cap 16.0 GB
```
