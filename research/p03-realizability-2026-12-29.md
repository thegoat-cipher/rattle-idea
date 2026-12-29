# p03b proof-engineering report — 2026-12-29

Work tree: `D:\rq1-work\work-sw-p03` (fresh copy of the green 41-module /
1887-declaration canonical tree, 18 GiB cap). Only
`powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-sw-p03`
was used for checking. No raw `antt.exe`, no commit, no push. No trusted file
(`logic/semantics`, `logic/triples`, `logic/guarantees`, `logic/sep`,
`rattles-src`) was edited. No `axiom`/`postulate`/`opaque`/`sorry`/`admit` was
added. No new module; `Lib.antt` is unchanged.

## Verdict

**Structurally impossible to give concrete MIR `Program`s `pP1`/`pP2`/`pP3`
with `InToyR pPi codePi Admitted` for the existing `Toy.codeP1`/`codeP2`/`codeP3`
(or any `codePi`-like table with the old `frame` wrappers), and impossible to
give a concrete MIR call-containing `Program` any `ResProof` row at all.**
The old `codeP0`–`codeP3` tables cannot be realized by any MIR `Program` for two
independent reasons: (1) every entry has an extra `Toy.frame` layer that MIR's
prologue cannot supply as an inner `for_frame` node, and (2) MIR call statements
emit a state-dependent handled continuation (`finish_with`) rather than the
constant `λ _. t0` required by `ToyCodeA.ta_call`/`ToyCodeW.tw_call`, and that
continuation hits `node fault` at `bool true`, which `Res` cannot derive.

**Green partial result delivered:** the private tree is green at **41 modules,
1900 declarations, 0 rejected, 0 holes**, exit code 0, peak **18,431.8 MB**.
`P03Concrete.antt` 83 → **96 declarations (+13)**, all inside `P03Concrete`
(no new file, no `Lib.antt` edit). The 13 new declarations formalize the
handled-call / fault obstruction (`toyA_call_const`, `res_root_not_fault`,
`res_no_fault`, `res_at_call_next`, `res_no_handled_call`), pin the exact old
`codeP1`/`codeP2`/`codeP3` entry shapes (`codeP1_zero_shape`,
`codeP2_zero_shape`, `codeP2_base_shape`, `codeP2_rec_shape`,
`codeP3_zero_shape`), and state the exact main-entry equality that any
hypothetical `InToyR` witness for `codeP1`/`codeP2`/`codeP3` would force
(`codeP1_enter_required`, `codeP2_enter_required`, `codeP3_enter_required`).
Visibility-only: `pc_no_toyA_at_call` → `abbrev pub pc_no_toyA_at_call`
(count unchanged).

## Baseline vs final counts

| State | Modules | Declarations admitted | Rejected / holes |
|---|---:|---:|---:|
| Baseline (work-sw-p03 start) | 41 | 1887 | 0 / 0 |
| Final | 41 | 1900 | 0 / 0 |

Baseline re-check peak: 18,431.9 MB process / 18,431.9 MB job (task baseline
note says 18431.8). Final peak: **18,431.8 MB process / 18,431.8 MB job**
against the 18,432 MB cap. No `ResourceLimit` or allocation failure occurred on
the final tree.

## Changed/new files

- `logic/stack/src/P03Concrete.antt` — **only edited file** (34,053 → 40,449
  bytes; 910 LF lines; 0 CR; no BOM). Import lines changed:
  - `RattleStack.Toy` use line adds `node_tag, res_root, res_root_eq, codeP1,
    codeP2, codeP3, p3_next`.
  - adds `from RattleIntegers.Integer use pos`.
  - `RattleStack.ResJudge` use line adds `Res, d_reserve, d_choose, d_call`.
  - visibility-only: `abbrev pc_no_toyA_at_call` → `abbrev pub
    pc_no_toyA_at_call` (no count change).
- No new file. `logic/stack/src/Lib.antt` unchanged. No other `.antt` file was
  edited by this pass.

## New declarations (13) with full types

Top-level of `mod P03Concrete where`:

```antt
abbrev pub toyA_call_const :
    (Admitted : List Value → Type 0) {t : Tree (Op ⊕ Call) Value}
    (tc : ToyCodeA Admitted t)
    → (g : FunctionId) (args : List Value) (K : Value → Tree (Op ⊕ Call) Value)
    → root t ≡ op (inr (call (callee_of g) args u8c)) K
    → (v w : Value) → K v ≡ K w

abbrev pub codeP1_zero_shape :
    (args : List Value) → codeP1 zero args ≡ frame (call_tree 2 [] (λ _. ret0))

abbrev pub codeP2_zero_shape :
    (args : List Value) → codeP2 zero args ≡ frame (call_tree 3 args (λ _. ret0))

abbrev pub codeP2_base_shape :
    codeP2 3 [ Value.int u8 (pos zero) ] ≡ frame ret0

abbrev pub codeP2_rec_shape :
    (k : ℕ) → codeP2 3 [ Value.int u8 (pos (suc k)) ]
      ≡ frame (call_tree 3 [ Value.int u8 (pos k) ] (λ _. ret0))

abbrev pub codeP3_zero_shape :
    (args : List Value) → codeP3 zero args ≡ frame (node (choose (fin 1) p3_next))

abbrev pub codeP1_enter_required :
    {p : Program} {Admitted : List Value → Type 0}
    → InToyR p codeP1 Admitted → Admitted []
    → (f : Function) → p.functions zero ≡ some f
    → enter p (call (callee_of zero) [] u8c)
      ≡ wrap (builds_tables f) (frame (call_tree 2 [] (λ _. ret0)))

abbrev pub codeP2_enter_required :
    {p : Program} {Admitted : List Value → Type 0}
    → InToyR p codeP2 Admitted → Admitted []
    → (f : Function) → p.functions zero ≡ some f
    → enter p (call (callee_of zero) [] u8c)
      ≡ wrap (builds_tables f) (frame (call_tree 3 [] (λ _. ret0)))

abbrev pub codeP3_enter_required :
    {p : Program} {Admitted : List Value → Type 0}
    → InToyR p codeP3 Admitted → Admitted []
    → (f : Function) → p.functions zero ≡ some f
    → enter p (call (callee_of zero) [] u8c)
      ≡ wrap (builds_tables f) (frame (node (choose (fin 1) p3_next)))
```

Inside `mod _ ⦃R : Resources⦄ (T : Table ℕ) where` (section parameters `R`,
`T` as in the existing `pu*` section):

```antt
abbrev res_root_not_fault :
    {w : FunctionId → ℕ} {code : CodeTable} {g : FunctionId} {n : ℕ}
    {t : Tree (Op ⊕ Call) Value}
    → (r : Res T w code g n t) → res_root T r ≡ fault → ⊥

abbrev pub res_no_fault :
    {w : FunctionId → ℕ} {code : CodeTable} {g : FunctionId} {n : ℕ}
    → Res T w code g n (node fault) → ⊥

abbrev res_at_call_next :
    {w : FunctionId → ℕ} {code : CodeTable} {g : FunctionId} {n : ℕ}
    {t : Tree (Op ⊕ Call) Value}
    {callee : Callee} {args : List Value} {result : Concrete}
    {next : Value → Tree (Op ⊕ Call) Value}
    → (r : Res T w code g n t)
    → res_root T r ≡ op (inr (call callee args result)) next
    → (v : Value) → Res T w code g n (next v)

abbrev pub res_no_handled_call :
    {w : FunctionId → ℕ} {code : CodeTable} {n : ℕ}
    → Res T w code zero n
        (node (op (inr (call (callee_of (suc zero)) [] u8c)) (λ v. pc_Cfinal v)))
    → ⊥
```

## Per-module declared count changes

- `P03Concrete`: 83 → **96** (+13)
- All other 40 modules unchanged; total 1887 → **1900**; module count 41 → 41;
  `Lib` remains 0 declarations.

## Final check tail (exact)

Command:

```powershell
powershell -NoProfile -File D:\rq1-work\check-stack.ps1 -Tree D:\rq1-work\work-sw-p03
```

Tail (exit code 0):

```text
logic\stack\src\P03Concrete.antt: 96 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 41 module(s), 1900 declaration(s) admitted, 0 not, with 229 module(s) of its dependencies (229 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 4119 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 41 module(s), 1900 declaration(s) admitted, 0 not, in 41.85 s
antt-cap: peak process 18431.8 MB, peak job 18431.8 MB, cap 18.0 GB
EXIT=0
```

No warnings were emitted (zero `warning` lines in the final log). Hygiene: all
41 `.antt` files in `logic/stack/src` are LF-only, no BOM, zero CR.

## Failed / corrected intermediate batches (no memory failures)

All intermediate failures were scope/type errors, corrected in place; no
declaration was permanently reverted and no `ResourceLimit`/allocation failure
occurred.

1. Batch adding `res_root_not_fault`/`res_no_fault`: first check (peak 18431.8
   MB) rejected both:
   `logic\stack\src\P03Concrete.antt:818:23: Scope: in res_root_not_fault: d_reserve is applied to arguments in a pattern, but no constructor d_reserve is in scope...`
   Fixed by importing `d_reserve, d_choose, d_call` from `RattleStack.ResJudge`.
2. Same batch after import fix (peak 18431.6 MB) rejected:
   `logic\stack\src\P03Concrete.antt:817:45: TypeMismatch: expected type Table ℕ, but this has type Res T w code g n t (in res_root_not_fault)`
   (section-parameter `T` must be passed explicitly to `Toy.node_tag`, `Toy.res_root`,
   `Toy.res_root_eq`). Fixed with `node_tag T`, `res_root T`, `res_root_eq T`.
3. Batch adding `res_at_call_next`/`res_no_handled_call`: first check (peak
   18431.7 MB) rejected both:
   `logic\stack\src\P03Concrete.antt:843:25: Scope: in res_at_call_next: next is not in scope: ... bind it on the left of the clause, res_at_call_next {next = next} …`
   Fixed by binding `{next = next}` on the `d_call` clause.
4. No declaration batch was rejected by memory limits; no route was reverted.

## Structural limits / blockers (file and line evidence)

1. **Old `codeP0`–`codeP3` entries carry an extra `frame` layer.**
   - `Toy.antt:112-133`: every clause of `codeP0`..`codeP3` returns
     `frame (...)` (e.g. `codeP1 zero _ = frame (call_tree 2 [] λ _. ret0)`,
     `codeP2 zero args = frame (call_tree 3 args λ _. ret0)`,
     `codeP3 zero _ = frame (node (choose (fin 1) p3_next))`). Formalized by
     the new shape lemmas `codeP1_zero_shape`, `codeP2_zero_shape`,
     `codeP2_base_shape`, `codeP2_rec_shape`, `codeP3_zero_shape`.
   - `InToyFix.antt:58-60` `wrap false t = frame t`,
     `wrap true t = frame (tablesLayer t)`; `InToyFix.antt:139-157`
     `InToyR.enter_agree` requires
     `enter p (call (callee_of g) args u8c) ≡ wrap (builds_tables f) (code g args)`.
     Thus `code g args` already begins with `frame`; `wrap` adds another
     prologue `frame` (and optional `tablesLayer`).
   - `Denotation.antt:290-304`: MIR `denotation` adds exactly one prologue
     `frame` (`prologue f next = reserving true for_frame (reserving (builds_tables f) for_tables next)`).
     `Denotation.antt:218-246` only emits `reserve for_tables`, `for_scope`,
     `end_of_scope` inside function bodies; `for_frame` occurs only in the
     prologue (`Denotation.antt:291`) and in `Program.antt:37` for foreign
     calls. Hence a concrete MIR function cannot match an old `frame`-wrapped
     code table after cancelling the prologue frame. Formalized consequence:
     any hypothetical `InToyR` witness forces the exact entry equalities
     `codeP1_enter_required`, `codeP2_enter_required`,
     `codeP3_enter_required`.
   - P0 is already blocked formally: `P03Concrete.p0_not_intoy_nil` (and
     `p0_no_codeP0`) at `P03Concrete.antt` (pre-existing).

2. **Handled-call continuation blocks `ToyCodeA`/`ToyCodeW` for every MIR call.**
   - `Denotation.antt:193-199`: MIR `call` runs
     `trigger (inr (call callee values result)) >>= finish_with context types locals target`.
   - `Denotation.antt:171-173`: `finish_with` checks `write`, which uses
     `has_type context value ty`; for a `u8` destination and `bool true` this
     faults.
   - `P03Concrete.antt` pre-existing `pc_fin_bool`, `pc_Cfinal_bool`,
     `pc_Cfinal_ret0`, `pc_fault_ne_ret0`: the handled continuation takes
     `bool true` to `node fault` and `ret0v` to `ret0`; `node fault ≠ ret0`.
   - `InToyFix.antt:91-93` (`tw_call`) and `InToyFix.antt:120-123` (`ta_call`)
     only license call nodes with **constant** continuation `(λ _. t)`.
     New `toyA_call_const` proves this structural fact: any `ToyCodeA`-licensed
     call node has a constant continuation. Combined with the non-constant
     handled continuation, `pc_no_toyA_at_call` (now pub) excludes the MIR call
     root; `p0_not_intoy_nil` is the existing formal P0 instance.
   - P1 main (`Toy.antt:118`, `call_tree 2 []`), P2 main/recursive function
     (`Toy.antt:123`, `125-126`, `call_tree 3`), and P3 branch targets
     (`Toy.antt:103-108` via `call_tree 4`/`5`) all contain calls, so their
     `ToyCodeA`/`ToyCodeW` license at the MIR denotation is impossible.
   - P3 additionally requires root `choose (fin 1)` (`Toy.antt:130`); MIR
     `denotation` only emits `choose (fin 0)` from `iterate`/`loop`
     (`Tree.antt:55-61`) and `choose ω` from `choose_nans`
     (`Denotation.antt:88`); `cond`/`switch` pick a branch directly
     (`Denotation.antt:224-229`). `codeP3_zero_shape` pins the required shape.

3. **`Res` cannot derive a fault tree, so no MIR call-containing program has a
   `ResProof` row.**
   - New `res_no_fault : Res T w code g n (node fault) → ⊥` (via
     `res_root_not_fault` and `Toy.node_tag`/`Toy.res_root_eq`; `Res`
     constructors are `d_ret`, `d_reserve`, `d_choose`, `d_call` only,
     `ResJudge.antt:30-45`).
   - New `res_at_call_next` extracts the call continuation obligation
     `(v : Value) → Res ... (next v)` from a `Res` derivation.
   - New `res_no_handled_call : Res T w code zero n (node (op (inr (call
     (callee_of (suc zero)) [] u8c)) (λ v. pc_Cfinal v))) → ⊥` instantiates the
     handled continuation at `bool true` using `pc_Cfinal_bool`.
   - Therefore any concrete MIR function whose body contains a `u8` call has a
     tree with no `Res` derivation, independent of which `CodeTable` is chosen;
     P1/P2/P3 mains all need a call, so their threshold `ResProof`s can never
     apply to a concrete MIR program with that call tree.

4. **Threshold facts themselves already exist (idealised).**
   `Toy.P1` (`Toy.antt:241`, 112), `Toy.P2` (`Toy.antt:289`, per-`x`
   `64+(x+1)*32`), `Toy.P2_universal` (`Toy.antt:351`, 8256),
   `Toy.P3` (`Toy.antt:387`, 104) and `Term.rootfuel_P0..P3` already prove the
   threshold `ResProof`/fuel facts for `codeP0..codeP3`; `ResJudge.ResProof`
   (`ResJudge.antt:59-64`) does not mention a `Program`. The missing piece was
   only a concrete MIR `Program` with `InToyR pPi codePi Admitted`, which is
   blocked as above for every `codeP1`/`codeP2`/`codeP3` clause. No new
   threshold restatement was added because it would duplicate `Toy.P1`/
   `P2`/`P2_universal`/`P3` with no new hypothesis.
