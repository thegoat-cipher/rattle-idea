# H1StepSound — model-level `AllowSoundSt` threaded through live-to-live steps — 2026-12-26

Scope: library commit `fa9c8f9` ("H1StepSound: StepBMatchPossible (stutter) and model
AllowSoundSt threading (32 modules, 1806 decls)") on top of `394d91a` on `90bc832` on
`e36a3c4`. It adds `logic/stack/src/H1StepSound.antt` (new module, 2 declarations) and
one declaration to `logic/stack/src/H1StepMatch.antt` (8 → 9, `StepBMatchPossible`),
plus `pub mod H1StepSound` in `Lib.antt` (30 → 31 `pub mod` exports). No trusted file was
edited; no `axiom`/`postulate`/`opaque`/`sorry`/`admit` was added. Checked with the safe
wrapper only; no `antt` invocation by `artifact/verify.py`.

## Verified library state

- **32 modules, 1806 declarations admitted, 0 rejected, 0 holes, 229 dependency modules
  elaborated.** Per-module admitted sum 1806: Allow 6, Check 111, ConcreteT1 87, H1Link 33,
  **H1StepMatch 9**, **H1StepSound 2**, HasRes 90, InToyFix 62, KeepBE 89, L2Sim 54,
  L2SimHalting 17, L2SimInhabit 47, L3 50, L3Closure 49, LeafClose 80, Lib 0, P03Concrete 83,
  PortR 171, PortR2 124, Replay 85, ResJudge 4, ResK 43, ResourcesInst 25, StackMachine 72,
  Term 70, Theorem1 16, Theorem1Closed 12, Theorem1L3 7, Toy 124, ToyProgram 35, Vacuity 92,
  Witness 57.
- **History:** 1803/31 (`394d91a` on `90bc832` on `e36a3c4`) → `H1StepMatch` 8 → 9
  (+`StepBMatchPossible`) and new `H1StepSound` 2 → **1806/32 (`fa9c8f9`)**.
- **Exact wrapper check** (exit 0):
  `powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\rattle-src\rattle`
  → exit 0, peak process/job 18431.0 MB at the 18.0 GB cap; warnings are unused-import only.
  Output line:
  `logic\stack\antt-project.json: library RattleStack: 32 module(s), 1806 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated)`.
- **Files:** `H1StepMatch.antt` 13,376 bytes / 242 lines (was 12,658 / 229);
  `H1StepSound.antt` 2,582 bytes / 52 lines (new); `Lib.antt` 656 bytes / 36 lines with
  31 `pub mod` exports (was 636 / 35 / 30). All 32 `.antt` files in
  `m1/rattle/logic/stack/src` are byte-identical to
  `D:\rq1-work\rattle-src\rattle\logic\stack\src`, LF-only, no BOM, zero CR, zero matches
  for `axiom`/`postulate`/`opaque`/`sorry`/`admit`.
- **Unchanged:** cert-checker 97/97 tests; dry-run eval 125 rows = 69 pass / 0 fail /
  56 blocked (results sha256 `3b70664af32e328ad703d5967ebd73527b6e4bf34f554b269e73057c1af150a4`,
  manifest sha256 `1b4d8bd79d67488a5fbb7696f41db6e602fb9220d165f101f5600dfc6dda72ad`);
  budget 27/27; runtime `work-runtime2` not merged; ELF/P3.5 blocked; artifact stage
  `M1-toy-partial-1803` → `M1-toy-partial-1806`.

## New declarations

### `H1StepMatch.StepBMatchPossible` (+1, now 9 declarations)

```antt
abbrev pub StepBMatchPossible :
    {p : Program} {w : FunctionId → ℕ} {code : CodeTable} {B : ℕ}
    → (henter : (callee : Callee) (args : List Value) (result : Concrete)
        → enter p (call callee args result) ≡ code callee.id args)
    → {s s' : StackState}
    → (step : StepB p w B s s')
    → (ms : MatchState T w code B s)
    → MatchPossible T w code B s ms
    → MatchPossible T w code B s' (stepB_match_enter T {p = p} henter step ms)
StepBMatchPossible {p = p} {w = w} henter (actual step) ms hp =
  StepMatchPossible {p = p} {w = w} henter step ms hp
StepBMatchPossible {p = p} {w = w} henter stutter ms hp = hp
```

- `actual step` dispatches to `StepMatchPossible` (the existing all-constructor
  `StackStep` wrapper); `stutter` returns `hp`. `stepB_match_enter` is `Toy`'s
  `StepB` → `MatchState` wrapper.
- This closes the stutter case left open in
  [`proof-closures-2026-12-26.md`](proof-closures-2026-12-26.md) §(e); the possibility-level
  `StepB` wrapper is now complete (actual and stutter).

### `H1StepSound` (new module, 2 declarations)

Module header: `mod H1StepSound {𝓁} where`, top-level definitions, with `pub mod H1StepSound`
in `Lib.antt`.

```antt
abbrev pub stepMatch_AllowSoundSt :
    {p : Program} {w : FunctionId → ℕ} {code : CodeTable} {B : ℕ}
    → (henter : (callee : Callee) (args : List Value) (result : Concrete)
        → enter p (call callee args result) ≡ code callee.id args)
    → {st st' : StackThread} {world world' : World}
    → (step : StackStep p w B (live st world) (live st' world'))
    → (ms : MatchState ⦃R = modelR⦄ modelT w code B (live st world))
    → MatchPossible ⦃R = modelR⦄ modelT w code B (live st world) ms
    → AllowSoundSt B st'
stepMatch_AllowSoundSt {p = p} {w = w} henter step ms hp =
  model_live_sound
    (step_match_enter ⦃R = modelR⦄ modelT {p = p} henter step ms)
    (StepMatchPossible ⦃R = modelR⦄ modelT {p = p} {w = w} henter step ms hp)

abbrev pub stepBMatch_AllowSoundSt :
    {p : Program} {w : FunctionId → ℕ} {code : CodeTable} {B : ℕ}
    → (henter : (callee : Callee) (args : List Value) (result : Concrete)
        → enter p (call callee args result) ≡ code callee.id args)
    → {st st' : StackThread} {world world' : World}
    → (step : StepB p w B (live st world) (live st' world'))
    → (ms : MatchState ⦃R = modelR⦄ modelT w code B (live st world))
    → MatchPossible ⦃R = modelR⦄ modelT w code B (live st world) ms
    → AllowSoundSt B st'
stepBMatch_AllowSoundSt {p = p} {w = w} henter (actual step) ms hp =
  stepMatch_AllowSoundSt {p = p} {w = w} henter step ms hp

stepBMatch_AllowSoundSt {p = p} {w = w} henter stutter ms hp =
  model_live_sound ms hp
```

- Fixed type/instance: `R = modelR`, `T = modelT` (from `ResourcesInst`), explicit
  implicit-instance arguments `⦃R = modelR⦄` on `step_match_enter` / `StepMatchPossible`
  and on `MatchState` / `MatchPossible`.
- Meaning: `AllowSoundSt B st = (n : ℕ) × (st.used + n ≡ B) × AllowPossible n`. Every
  live-to-live decorated step and every live-to-live `StepB` step now yields
  `AllowSoundSt` for the resulting stack thread, using `model_live_sound` on the
  `MatchPossible` credit obtained from `StepMatchPossible`/`StepBMatchPossible`.
- `stepBMatch_AllowSoundSt` handles the `actual` case by the `StackStep` lemma and the
  `stutter` case by `model_live_sound ms hp` (the state is unchanged).
- Fixed drafts during the edit: missing imports (`call` from `RattleDenotation.Operations`;
  `actual`/`stutter`; `MatchPossible` from `H1Link`), explicit implicit-instance args
  `⦃R = modelR⦄` on `step_match_enter`/`StepMatchPossible`, and no level arguments on
  `AllowSoundSt`/`model_live_sound`. The route was small and checked green on the first
  try once scoped; no 18 GiB `ResourceLimit` occurred in the final route.

## Check output (exact command and reported summary)

```powershell
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\rattle-src\rattle
```

```text
exit 0
logic\stack\antt-project.json: library `RattleStack`: 32 module(s), 1806 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated)
peak process 18431.0 MB, peak job 18431.0 MB, cap 18.0 GB
warnings: unused-import only
```

Changed per-module admitted counts relative to 1803/31: `H1StepMatch` 8 → 9
(`StepBMatchPossible`), `H1StepSound` 0 → 2 (new module), and `Lib.antt` adds one
`pub mod H1StepSound` line (30 → 31 exports, 35 → 36 lines, 636 → 656 bytes).

## Limits / still open

- **Concrete-state `AllowSound` is not threaded.** `AllowSound g B st` carries a specific
  carrier state `g`; `H1StepSound` only proves the model-level possibility predicate
  `AllowSoundSt B st = (n) × (st.used + n ≡ B) × AllowPossible n` through every
  live-to-live `StepMatchPossible`/`StepBMatchPossible` step. Threading `AllowSound`
  needs a relational carrier-state invariant (or a trusted model state API).
- **Cell-level iff / semantic countermodel still blocked** on trusted
  `RattleSep.Proofs.Model`, which exports only `pub build_model` (carrier
  `Both`/`Cells`/`Key`/`Index`/`holds`/`from_scale`/`table_at` are private); see
  [`proof-closures-2026-12-26.md`](proof-closures-2026-12-26.md) §(b). No trusted edit was
  made.
- **No new trusted primitive**, no change to `logic/semantics`, `logic/triples`,
  `logic/guarantees`, or `logic/sep`. `StepBMatchPossible` and `H1StepSound` are
  visibility-only/new-module additions to the toy stack library; the wall remains open,
  so M1 is not green.
