# Model/leaf 3f add-ons (`ResKModel.antt`) — 2026-12-26

Work tree: `D:\rq1-work\work-3f` (copy of the 31-module / 1,803-declaration tree,
baseline-synced with `H1StepSound` and merged in `D:\rq1-work\work-merge1`
together with `ResKReplay`, `H1StepMatch` 9 and the `PortR2` visibility marks).
Only the safe stack wrapper was used
(`powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree <tree>`, global
mutex, 18 GiB Job Object cap). No trusted file was edited. No
`axiom`/`postulate`/`opaque`/`sorry`/`admit` was added. All `.antt` files are
LF-only, no BOM, zero CR.

## Verdict

**Green.** New module `ResKModel.antt` (14 declarations) plus visibility-only
`pub` marks in `ResK.antt` (`k_toy_KZeroOK`, `HasResR_K`, `has_res_HasRes_K`
additionally to `KZeroOK`, `resproof_ignore_K`, `has_res_K`), `P03Concrete.antt`
(`puBody`, `OneU8`, `puProgram`, `puInToy`, `pu_zero_w`), and `Toy.antt`
(`no_P0_at_64`, `no_P1_at_111`, `no_P2_at_96`, `no_P3_at_103`). In `work-3f`
(without `ResKReplay`): 33 modules, 1,819 declarations, 0 rejected, 0 holes,
peak 18431.0 MB. In `work-merge1` (with `ResKReplay`): 34 modules, 1,825
declarations, 0 rejected, 0 holes, peak 18431.3 MB.

## Declarations in `ResKModel.antt` (14)

| # | Declaration | Role |
|---:|---|---|
| 1 | `K_unit` | Non-`K_toy` claim at `Claim {0, 0}` (same as `K_toy` except `ensures = λ _ _. Unit {0}`). |
| 2 | `k_unit_KZeroOK` | `KZeroOK K_unit` (`λ trace. tt`). |
| 3 | `leaf_keep_tables_R_model` | `Keep_BR PortNilArgs leafProgramT port_zero_w K_toy 64` (tables-wrapper leaf at the concrete model). |
| 4 | `has_res_K_model` | Arbitrary-`K` `has_res_K` instantiated at `⦃R = modelR⦄ modelT`. |
| 5 | `HasResR_unit_model` | `HasResR ⦃R = modelR⦄ modelT ... K_unit B` via `has_res_HasRes_K`. |
| 6 | `leaf_keep_unit_model` | `Keep_BR PortNilArgs leafProgram port_zero_w K_unit 64`. |
| 7 | `leaf_keep_tables_unit_model` | `Keep_BR PortNilArgs leafProgramT port_zero_w K_unit 64`. |
| 8 | `has_resR_toy_model` | `HasResR ⦃R = modelR⦄ modelT ... K_toy B` via `has_res_HasRes_K` + `k_toy_KZeroOK`. |
| 9 | `no_P0_at_64_model` | Threshold negative P0 at 64 transported to `modelT`. |
| 10 | `no_P1_at_111_model` | Threshold negative P1 at 111 transported to `modelT`. |
| 11 | `no_P2_at_96_model` | Threshold negative P2 at 96 transported to `modelT`. |
| 12 | `no_P3_at_103_model` | Threshold negative P3 at 103 transported to `modelT`. |
| 13 | `pu_keep_R_model` | `(B : ℕ) → Keep_BR OneU8 puProgram pu_zero_w K_toy B`. |
| 14 | `puHasRes_model` | `(B : ℕ) → HasResR ⦃R = modelR⦄ modelT OneU8 puProgram pu_zero_w puBody K_toy B`. |

## Check output (merged tree `work-merge1`)

```text
logic\stack\src\ResKModel.antt: 14 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResKReplay.antt: 5 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 34 module(s), 1825 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated); ...
logic\stack\antt-project.json: 1 library checked together: 34 module(s), 1825 declaration(s) admitted, 0 not, in ...
antt-cap: peak process 18431.3 MB, peak job 18431.3 MB, cap 18.0 GB
```

Warnings are unused-import only (`ResKModel.antt` has an unused-import warning; no
rejections).

## Failed / reverted routes

- No item was reverted and no `ResourceLimit` occurred (peak stayed 18431.0 MB in
  `work-3f`, 18431.3 MB in `work-merge1`, 18.0 GB cap).
- One intermediate batch was rejected on missing imports for the threshold models
  (`≡` from `std.Path`, `no_P0_at_64`/`no_P1_at_111`/`no_P2_at_96`/`no_P3_at_103`
  from `RattleStack.Toy {0}`); fixed by extending the `use` lines, next check
  admitted all 12/12 in that batch with 0 rejected.

## Limits

- The threshold negatives and `K_unit` add-ons are concrete-model corollaries; they
  do not realize new programs at new thresholds and do not change the open P0–P3
  status (`P0` blocked by `p0_not_intoy_nil`; P1–P3 blockers unchanged).
- `KZeroOK` remains sufficient, not claimed necessary; `K_unit` is a second witness
  next to `K_toy`.
