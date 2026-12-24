# Round 3 draft merge — 2026-12-24

Scope: `m1/rattle/logic/stack/src` (mirrored byte-identically to
`D:\rq1-work\rattle-src\rattle\logic\stack\src`). Checker:
`D:\rq1-work\target\debug\antt.exe`. Baseline: 279 declarations (round 2).

## Verdict

**Green at 457 declarations, 0 rejected, 0 holes.** All four checked drafts are now in
the main library:

| Step | Change | Declarations |
|---|---|---:|
| baseline | round-2 library | 279 |
| (a) | `Term.antt` (70) + `pub mod Term` + visibility-only `pub` additions in `Toy.antt` | 349 |
| (b) | `Witness.antt` (57) + `Theorem1.antt` (13) + `pub mod` exports + remaining `pub` additions in `Toy.antt` | 419 |
| (c) | `Allow.antt` ghost-cell pile (`Allow`, `drop_cells`, `allow_spend`, `Top`, `allow_split`, `allow_rejoin` = 6) | 423 |
| (c+) | `d_call.spend` split form in `ResJudge.antt`; `ResCtx` carries `split`/`rejoin`; `step_match_enter` consumes `spend` and `allow_rejoin`; `Toy.antt` call sites use `allow_split` | 457 |
| (d) | L2 additions: `Check.antt` 81 → 111 (+30); `Toy.antt` +4 bridge declarations and `Cert`/`Instr`/`Valid` import | 457 |

Final per-module admitted: Allow 6, Check 111, Lib 0, ResJudge 4, StackMachine 72,
Toy 124, Term 70, Theorem1 13, Witness 57 (sum 457).

## Exact final check (shared tree)

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src
```

Exit code 0. Output:

```text
logic\stack\src\Allow.antt: 6 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Check.antt: 111 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\StackMachine.antt: 72 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Term.antt: 70 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1.antt: 13 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Witness.antt: 57 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 9 module(s), 457 declaration(s) admitted, 0 not, with 180 module(s) of its dependencies (180 elaborated)
logic\stack\antt-project.json: 1 library checked together: 9 module(s), 457 declaration(s) admitted, 0 not, in 10.67 s
```

Warnings are unused-import warnings only (ResJudge, StackMachine, Toy, Term, Theorem1,
Witness). No `axiom`/`postulate`/`opaque`/`sorry`/`admit` declaration. All nine `.antt`
files are LF-only, zero CR bytes, no BOM, and repo/tree copies are byte-identical.

## Notes on (c+)

- `Allow.antt` is the pile draft plus `Top`, `allow_split` (via `each_cut`) and
  `allow_rejoin` (via `each_append`), importing `RattleSep.Places.Runs` (dependency
  modules 137 → 180).
- `ResJudge.d_call.spend` now has type
  `Allow T n ⊢ upd (Allow T (n - w callee.id) ∗ Top T (n - w callee.id) (w callee.id))`.
- `ResCtx.rc_cons` carries `split` and `rejoin`; `step_match_enter`'s `calls` clause
  binds `n` from `lm`, consumes the `spend` field from `rm_call`, and builds the
  `rejoin` term with `allow_rejoin` + `along` (`omega (le1)`). `root_lm` uses
  `allow_split`. The `returns` clause pops `split0`/`rejoin0`.
- `Toy.antt` imports `along, ◌⨾◌` from `RattleSpecs.Proofs.SepAssertion`.

## Open items (unchanged)

- `HasRes` / `has_res` is still not proved (O2/O5/O6/O7); `HasRes` remains a checked
  type and `has_res_no_faults` the checked no-fault/no-abort part.
- `Keep_B` step repertoire and MIR→decorated replay direction are open.
- `Theorem1.antt` still takes `HasRes` and the L2/L3 model lemmas as hypotheses.
- `Allow` H1: the pile blocks the old `change`-based restore; `d_call.spend` is now
  consumed by `step_match_enter`/`ResCtx`, but no semantic `Resources`/`Table` model
  instance is constructed.
