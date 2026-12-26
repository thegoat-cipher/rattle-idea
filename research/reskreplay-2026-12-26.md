# Arbitrary-K replay and old-step `Keep_BE_R` (`ResKReplay.antt`) — 2026-12-26

Work tree: `D:\rq1-work\work-keepk` (copy of the 32-module / 1,806-declaration
green tree), merged with `ResKModel` in `D:\rq1-work\work-merge1` (34 modules,
1,824 declarations). Only the safe stack wrapper was used
(`powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree <tree>`, global
mutex, 18 GiB Job Object cap). No trusted file was edited. No
`axiom`/`postulate`/`opaque`/`sorry`/`admit` was added. `.antt` files are
LF-only, no BOM, zero CR.

## Verdict

**Green.** New module `ResKReplay.antt` (5 declarations) plus visibility-only
`pub` marks in `ResK.antt` (`KZeroOK`, `resproof_ignore_K`, `has_res_K`; the
merged tree also carries `k_toy_KZeroOK`, `HasResR_K`, `has_res_HasRes_K` from
`ResKModel`) and in `PortR2.antt` (`toy_run_inv_R`, `may_block_toy_R`). In
`work-keepk` (without `ResKModel`): 33 modules, 1,811 declarations, 0 rejected,
0 holes, peak 18431.1 MB at the 18.0 GB cap. In `work-merge1` (with
`ResKModel` and `H1StepSound`): 34 modules, 1,825 declarations, 0 rejected,
0 holes, peak 18431.3 MB.

## Declarations

| # | Declaration | Type / role |
|---:|---|---|
| 1 | `Keep_BE_R_old` | `(Admitted : List Value → Type 0) (p : Program) (w : FunctionId → ℕ) (K : Claim {0, 0}) (B : ℕ) → Type 0`; `(inv) → RequiresToyR Admitted inv → (r : RunBE p w B inv) → ((t : ℕ) → OldStepBE (r.step t)) → Runs_BE p w B inv r → NoStackFaultBE r × NoStackAbortBE r × EndsAsK_E K r × EndsTotalE K r`. The old-step `Keep_BE_R` shape for arbitrary claims. |
| 2 | `has_res_old_BE_K` | For arbitrary `K`, `KZeroOK K`, `InToyR p code Admitted`, `ResProof T w code K Admitted B`, and an all-old `RunBE`: converts to `RunB` via `Theorem1Closed.old_runB`, transports `Runs_BE` via `old_runs_B`, applies `ResK.has_res_K`, and returns the four `Keep_BE_R` clauses (`NoStackFaultBE`, `NoStackAbortBE`, `EndsAsK_E K`, `EndsTotalE K`). |
| 3 | `has_res_K_old_BE` | Packaged form: `InToyR → KZeroOK K → ResProof T w code K Admitted B → Keep_BE_R_old Admitted p w K B`. |
| 4 | `replay_has_res_K_R` | Generic arbitrary-K replay corollary: given `InToyR`, `KZeroOK K`, `ResProof T w code K Admitted B`, a `MIRRun`, `Starts_B` from a live state, all-step `NotStackExhaustStep`, `FairMIR`, and `RequiresToyR`, returns `(rB : RunBE) × Runs_BE rB × NoStackFaultBE rB × NoStackAbortBE rB × EndsAsK_E K rB × EndsTotalE K rB`. Proof: `resproof_ignore_K T rp` feeds `PortR2.replay_run_res_R`, whose all-old replayed run is discharged by `has_res_old_BE_K` with the original `rp`. |
| 5 | `replay_has_res_fair_K_R` | Fair variant for arbitrary `K`: same conclusion, replacing `FairMIR r` by `(it : Assumptions) → IsFair (may_block it) (runOfR T r)`. Proof mirrors `PortR2.replay_has_res_fair_R` using the now-public `toy_run_inv_R`/`may_block_toy_R` and `fair_to_fairMIR_R T`, then applies `replay_has_res_K_R`. |

## Exact check output (merged tree `work-merge1`)

```text
logic\stack\src\ResKModel.antt: 14 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResKReplay.antt: 5 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 34 module(s), 1825 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated); ...
logic\stack\antt-project.json: 1 library checked together: 34 module(s), 1825 declaration(s) admitted, 0 not, in ...
antt-cap: peak process 18431.3 MB, peak job 18431.3 MB, cap 18.0 GB
```

Warnings are unused-import only. `ResKReplay.antt` itself has no warnings.

## Route note

The first drafts failed only on scope/level plumbing, fixed in place:

- `KZeroOK`/`has_res_K`/`resproof_ignore_K` were private in `ResK` → visibility-only `pub` marks in `ResK.antt` (no bodies changed).
- Explicit instance argument needed on `replay_run_res_R ⦃R = R⦄ T` (`ImplicitRequired`).
- `PortR2` lives at level 0 (`mod PortR2 where`), so `ResKReplay` is also level 0 and imports the level-polymorphic modules at `{0}` (matching `PortR2`); a `{𝓁}` version mismatched `Resources {0}` vs `Resources`.

No `ResourceLimit` occurred; the final route checked green in one pass.

## Limits / what remains open

- `Keep_BE_R` over an arbitrary (not all-old) `RunBE` is still false, as recorded in `PortR2` (a toy run can take `exhausts_any` at a `reserve for_frame` node); `Keep_BE_R_old` only covers runs whose steps are all `OldStepBE`.
- No concrete leaf instantiation of `replay_has_res_K_R` / `replay_has_res_fair_K_R` is added (the leaf replay helpers in `LeafClose` stay private to that module); it can be added later as a visibility-only change.
- The `<T>` explicit-argument plumbing for `PortR2` declarations at level 0 (`replay_run_res_R T`, `fair_to_fairMIR_R T`, `may_block_toy_R T`, `runOfR T`) is required from outside `PortR2`; recorded for future callers.
- `KZeroOK` remains sufficient, not claimed necessary; unrestricted arbitrary-K `HasResR` at the leaf stays refuted by `hasresR_leaf_K_bad_false`.
