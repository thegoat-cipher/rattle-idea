# L2 probe/page coverage and the `valid_sound → Keep_B` bridge (2026-12-23)

Work tree: isolated copy `D:\rq1-work\draft-l2` (copied once from
`D:\rq1-work\rattle-src\rattle`; only that copy was edited). Checker:
`D:\rq1-work\target\debug\antt.exe`. Baseline: 279 declarations (Allow 2, Check 81,
Lib 0, ResJudge 4, StackMachine 72, Toy 120). Final: **313 declarations**, 0 rejected,
0 holes (Allow 2, Check 111, Lib 0, ResJudge 4, StackMachine 72, Toy 124).

Only `logic/stack/src/Check.antt` and `logic/stack/src/Toy.antt` changed in the
isolated copy. The main repo library was not touched; this report is the only artifact
written outside the copy.

---

## 0. Verdict

1. **Page coverage.** The toy probe gaps now have a proved coverage theorem:
   `pages_covered` (and `probe_pages_covered` for a `ProbeWitness`) shows every offset
   in `[4096, imm)` lies in a 4096-byte frame-relative block `[k, k + 4096)` of some
   touch `k` in `ks`, for any `GapsOK imm zero ks`. The exact semantic boundary is
   recorded: the current `GapsOK` is an offset-gap rule relative to the function entry,
   not an absolute-page rule. In absolute page coordinates (`floor(x / 4096)`) the
   current rule is insufficient: `GapsOK 8193 zero [4096, 4097]` is admitted (checked as
   `Gaps_boundary_at_8193`), and `d = 100, imm = 8192, ks = [4096]` is admitted while
   absolute page 2 is never touched. The exact fix (page-anchored gaps, or restricting
   to page-aligned `d`) is stated in §1.3.
2. **P1/P2/P3.** Under the corrected runtime model (certificate-checker design §2.6,
   `esig-probing-memo` §3), the default (`claim`) toy `Valid.probe`/`ProbeOK` should be
   `Unit`: in-span accesses (`P1`) are `Valid.offsets` + `Valid.frame`, the move-first
   window (`P2`) is the per-PC successor offset check (in the toy every `sub` post-state
   is the next PC, and `offsets` bounds every listed PC), and `ProbeWitness` is the
   optional `explicit` policy (`P3`) only. Details and a concrete minimal change are in
   §1.4.
3. **`valid_sound` consumption.** Added and proved companion theorems that consume
   `Valid.frame` and `Valid.probe`:
   - `valid_frame_at`: every live state has its `(fn, pc)` instruction and `FrameOK` for
     it at that state's depth;
   - `valid_touch_frame`: for every executed `touch k`, `depth + k + 8 ≤ φ(fn)`;
   - `valid_probe_at` / `valid_probe_pages_at`: every live state at a large `sub imm`
     (`4096 ≤ imm`) carries a `ProbeWitness` and its `ks` covers `[4096, imm)`;
   - `valid_sound_strong`: bundles the original `valid_sound` conjuncts with the frame
     and probe/coverage clauses for every time `t` of the run.
   Because `t_touch` is a no-op, these are state/path-level obligations ("every executed
   large `sub` is at a state whose probe witness is justified"), not a proof that the
   touching writes happened before the `sub`; that refinement is listed as open in §3.
4. **`valid_sound → Keep_B`.** `valid_sound` alone does **not** imply `NoCallFault` (nor
   `NoStackFault`/`NoStackAbort`): checked counterexample `valid_sound_faulted_run`
   gives a `Valid` certificate, `codeFault`/`certFault`, a `ToyRun` that faults at step 1
   (`B = 32 < φ(1) = 64`), `ToyFaulted (faultRun.state 1)`, and
   `¬ NoCallFault faultRun`. The fault conjuncts of `Keep_B` are instead supplied by
   `ResProof` + `InToy` through the already-checked `keep_no_faults` /
   `has_res_no_faults` (`Toy.antt`). New interface lemmas:
   `keep_B_no_stack_fault`, `keep_B_no_stack_abort`, `keep_no_faults_with_valid`,
   `keep_faults_of_res_and_valid` (the `Valid` premise is carried and unused). The
   full `Keep_B` remains open on O2/O5/O6/O7, and the flat-to-tree simulation needed to
   make `valid_sound` load-bearing for `NoStackFault` is open; exact bridge lemma types
   are in §3.3.

---

## 1. Page-touch semantics and `pages_covered`

### 1.1 Toy semantics added in `Check.antt`

A `touch k` at depth `d` is at the byte depth `d + k` below the function entry
(`TouchSeq` already fixes `cert.δ f start = some d` along the consecutive touch PCs).
For the coverage theorem, `touch k` is read as covering the 4096-byte frame-relative
block `[k, k + 4096)`; the entry block `[0, 4096)` is the page already mapped by the
call into the function. This is the exact semantics under which the current
`GapsOK` conditions (`k₁ ≤ 4096`, strict increase, gap `≤ 4096`, `imm ≤ k_m + 4096`)
are complete.

```antt
-- Check.antt
abbrev OffsetCovered : List ℕ → ℕ → Type 0
OffsetCovered ks x = (k : ℕ) × In k ks × (k ≤ x) × (x < k + 4096)

abbrev gaps_cover_from :
    (imm prev : ℕ) (ks : List ℕ) → GapsOK imm prev ks
    → (x : ℕ) → prev + 4096 ≤ x → x < imm
    → (k : ℕ) × In k ks × (k ≤ x) × (x < k + 4096)
gaps_cover_from imm prev [] h x hxlt hximm = absurd (omega (h, hxlt, hximm))
gaps_cover_from imm prev (k ∷ rest) h x hxlt hximm =
  elim (dec_le (suc x) (k + 4096)) [
  | yes hlt ↦
      (k, here refl, omega (h.1, hxlt), hlt)
  | no hnle ↦
      let r = gaps_cover_from imm k rest h.2 x (omega (lt_of_not-le hnle)) hximm in
      (r.0, there r.1, r.2, r.3)
  ]

abbrev pages_covered :
    (imm : ℕ) (ks : List ℕ) → GapsOK imm zero ks
    → (x : ℕ) → 4096 ≤ x → x < imm → OffsetCovered ks x
pages_covered imm ks h x hlo hx = gaps_cover_from imm zero ks h x (omega (hlo)) hx

abbrev probe_pages_covered :
    {cert : Cert} {f : FunctionId} {pc imm d : ℕ} {code : List Instr}
    → (w : ProbeWitness cert f pc imm d code)
    → (x : ℕ) → 4096 ≤ x → x < imm → OffsetCovered w.ks x
probe_pages_covered {imm = imm} w x hlo hx = pages_covered imm w.ks w.gaps x hlo hx

-- Boundary witness for absolute pages (see §1.3).
abbrev Gaps_boundary_at_8193 : GapsOK 8193 zero [ 4096, 4097 ]
Gaps_boundary_at_8193 = (omega, omega, (omega, omega, omega))
```

`Gaps_boundary_at_8193` is checked: the gap list `[4096, 4097]` passes the strict
`GapsOK` for `imm = 8193` because `8193 ≤ 4097 + 4096`. The proof of `pages_covered`
is a single induction on `ks`, generalizing `prev`; it uses `native.Decide.dec_le`
and `native.Nat.lt_of_not-le` (new imports in `Check.antt`). No division or page
index is needed because the theorem is stated in offset-block form.

### 1.2 What this theorem says and does not say

- It proves: for every `x` with `4096 ≤ x < imm`, there is a touch `k ∈ ks` with
  `k ≤ x < k + 4096`. The entry block `[0, 4096)` is deliberately outside the range
  (it is the caller's already-mapped page). Together with `TouchSeq` (consecutive
  `touch k` instructions at the same depth `d`, ending at `sub imm` at `pc`) and
  `ProbeWitness.avoids`, this is the page-coverage statement the audit asked for,
  relative to the toy's frame-entry coordinate.
- It does **not** prove absolute hardware-page coverage when the function-entry depth
  `d` is not 4096-aligned. The toy abstracts addresses to depths; the real checker
  tracks absolute addresses (memo §3.2–3.4). In absolute coordinates `touch k` at
  entry depth `d` touches page `floor((d+k)/4096)`, and the current `GapsOK` is not
  page-anchored.

### 1.3 Exact needed change for absolute pages

Use page indices (`PageOf x = x / 4096`; `native.Nat` has `◌/◌` and lemmas such as
`div-lt_iff_lt-mul`, `mul-div-le`, `lt-div-mul-add`, `add-div_right`). Replace
`GapsOK` on raw offsets by a predicate on the entry depth `d` (which `TouchSeq` and
`ProbeWitness` already have):

```text
-- proposed, not mechanized here (omega does not reason about division)
abbrev PageGapsOK (d imm : ℕ) (ks : List ℕ) : Type 0
-- nonempty ks = k₁ ∷ … ∷ k_m:
--   PageOf (d + k₁) ≤ PageOf d + 1
--   PageOf (d + k_{i+1}) ≤ PageOf (d + k_i) + 1     (and k_i < k_{i+1})
--   PageOf (d + imm) ≤ PageOf (d + k_m)             -- or PageOf (d + imm - 1) if
                                                     -- the span is half-open
-- then:
pages_covered_abs :
  (d imm : ℕ) (ks : List ℕ) → PageGapsOK d imm ks
  → (x : ℕ) → d < x → x ≤ d + imm
  → PageOf d < PageOf x → PageOf x ≤ PageOf (d + k_m)
  → (k : ℕ) × In k ks × PageOf (d + k) ≡ PageOf x
```

Concrete failures of the current `GapsOK` as an absolute-page rule:

- `d = 0, imm = 8193, ks = [4096, 4097]` (checked admitted by
  `Gaps_boundary_at_8193`): both touches are in absolute page 1; absolute page 2
  (`8192..12287`, reached by the last byte of the span) is never touched.
- `d = 100, imm = 8192, ks = [4096]`: `GapsOK 8192 zero [4096]` holds, but the touch
  is at `d + k = 4196` (page 1) while the span reaches depth `8292` (page 2).

Either page-anchored gaps are added (recommended for the real checker; the cert
design P3 already states `k_{i+1} > k_i`, `k_{i+1} − k_i ≤ 4096`, `imm − k_m ≤ 4096`
on absolute `touch_pcs`, which should be restated as the `PageGapsOK` conditions
above), or `d` must be constrained page-aligned (not true for x86-64 `rsp`). The
frame-relative theorem `pages_covered` is what the current toy `GapsOK` actually
proves; this report does not overclaim it as absolute-page coverage.

### 1.4 What `Valid.probe` / `ProbeOK` should become (P1/P2/P3)

Recall the corrected model (`certificate-checker-design` §2.6, `esig-probing-memo`
§3; both 2026-12-23):

- **P1 — in-span accesses / per-PC `rsp` bound (mandatory).** Every stack access
  depth is in `[0, φ(f)]`, every decoded PC has an interval closed under all transfers
  (including the post-`Sub rsp imm` / post-`Lea rsp` state), and call/ret depths are
  exact. In the toy this is `Valid.offsets` (δ at every listed PC is `≤ φ`) plus
  `Valid.frame` (`touch k` at depth `d` gives `d + k + 8 ≤ φ f`), and `valid_sound`'s
  depth bound. No page-probe field is needed: `claim_stack`'s probe maps the whole
  span `[L, top]` once the handshake succeeds.
- **P2 — move-first window (fallback / suffices under P1).** The backend lowers `rsp`
  before `cmp rsp, r15` in `MakeRoom`/`OpenFrame`. With per-PC P1 the post-`Lea` state
  is a decoded PC with `hi ≤ φ`, so the window is in-span; the handshake adds `E_sig`
  above `r15`. In the toy, `StepOK (sub imm)` sets the successor PC's offset to
  `d + imm` and `Valid.offsets` requires `d + imm ≤ φ` at that successor whenever it
  is listed; this is the `hi(post-sub) ≤ φ` form of P1. A toy `window` field
  (`since_check ≤ reserve`) is only needed if one wants the belt-and-suspenders P2
  check; under the default `E_sig = 0` policy it is vacuous. No `sub ≥ 4096` rule.
- **P3 — optional explicit probe policy (`probes[]`).** `ProbeWitness` /
  `GapsOK` / `Avoids` is the toy form of P3, not a P1/P2 requirement. It should be
  selected by a policy flag only.

Concrete toy change (minimal, if the toy is aligned with the corrected model):

```antt
-- proposed: policy flag in Cert (or a separate policy parameter of Valid)
data ProbePolicy : Type 0 where
  claim : ProbePolicy        -- default: runtime claim_stack maps the span
  explicit : ProbePolicy     -- defence-in-depth / no-claim_stack experiment

-- ProbeOK under policy:
ProbeOK policy code cert f pc d (sub imm) =
  (policy ≡ explicit) → (4096 ≤ imm) → ProbeWitness cand ...   -- explicit only
ProbeOK policy code cert f pc d _ = Unit {0}

-- Valid gains: first, offsets, local, frame, probe(policy), targets, and under `claim`
-- a side condition `cert.probes = λ _ _. none` (so a cert cannot carry stray probes).
-- P2 (when kept as a separate check): a `window` obligation `hi(pc) ≤ reserve`,
-- optional under `claim` with E_sig = 0.
```

Under the current `Cert` record (no policy field), the minimal change is:
`ProbeOK` becomes `Unit` for every instruction (remove the `sub imm ≥ 4096` demand),
`Valid.probe` is dropped or kept as an optional `explicit` field, and `N1` is retained
only as an `explicit` policy rejection (or `probe_unexpected` under `claim`). Keep
`Valid.frame` and `Valid.offsets` mandatory and consume them; the companion theorems
of §2 already do that for the current shape, so the integration can be done either
before or after the policy split. The old rule "`sub ≥ 4096` needs preceding page
touches" is not a theorem of the corrected runtime (`esig-probing-memo` §2.2, §3.3)
and should not be the default; it survives only as optional P3.

---

## 2. Consumption of `Valid.frame` and `Valid.probe` by `valid_sound`

All new declarations are in `Check.antt` after `valid_sound`. The existing
`valid_sound` was left unchanged so existing callers do not break; the companions
strengthen it:

```antt
-- Check.antt
abbrev move_live_step :
    {code : FunctionId → List Instr} {table : List FunctionId}
    {cert : Cert} {B : ℕ} {res : Option FunctionId} {s s' : ToyState}
    → ToyMove code table cert B res s s' → ToyLive s
    → (i : Instr) × (get_elem? (code (toy_fn s)) (toy_pc s) ≡ some i)
move_live_step (toy_move st) live = step_at st
move_live_step (toy_stop hf) live = absurd (live_not_fault live hf)

abbrev step_of_live :
    {code : FunctionId → List Instr} {table : List FunctionId}
    {cert : Cert} {B : ℕ}
    → (r : ToyRun code table cert B) → (t : ℕ) → ToyLive (r.state t)
    → (i : Instr) × (get_elem? (code (toy_fn (r.state t))) (toy_pc (r.state t)) ≡ some i)
step_of_live r t live = move_live_step (r.step t) live

abbrev valid_frame_at :
    {code : FunctionId → List Instr} {table : List FunctionId}
    {cert : Cert} {B : ℕ}
    → Valid code table cert → (r : ToyRun code table cert B)
    → (t : ℕ) → ToyLive (r.state t)
    → (i : Instr) × (get_elem? (code (toy_fn (r.state t))) (toy_pc (r.state t)) ≡ some i)
      × FrameOK cert (toy_fn (r.state t)) (toy_pc (r.state t)) (toy_depth (r.state t)) i

abbrev valid_touch_frame :
    {code : FunctionId → List Instr} {table : List FunctionId}
    {cert : Cert} {B : ℕ}
    → Valid code table cert → (r : ToyRun code table cert B)
    → (t : ℕ) → ToyLive (r.state t) → (k : ℕ)
    → get_elem? (code (toy_fn (r.state t))) (toy_pc (r.state t)) ≡ some (touch k)
    → toy_depth (r.state t) + k + 8 ≤ cert.φ (toy_fn (r.state t))

abbrev valid_probe_at :
    {code : FunctionId → List Instr} {table : List FunctionId}
    {cert : Cert} {B : ℕ}
    → Valid code table cert → (r : ToyRun code table cert B)
    → (t : ℕ) → ToyLive (r.state t) → (imm : ℕ)
    → get_elem? (code (toy_fn (r.state t))) (toy_pc (r.state t)) ≡ some (sub imm)
    → 4096 ≤ imm
    → ProbeWitness cert (toy_fn (r.state t)) (toy_pc (r.state t)) imm
        (toy_depth (r.state t)) (code (toy_fn (r.state t)))

abbrev valid_probe_pages_at :
    {code : FunctionId → List Instr} {table : List FunctionId}
    {cert : Cert} {B : ℕ}
    → Valid code table cert → (r : ToyRun code table cert B)
    → (t : ℕ) → ToyLive (r.state t) → (imm x : ℕ)
    → get_elem? (code (toy_fn (r.state t))) (toy_pc (r.state t)) ≡ some (sub imm)
    → 4096 ≤ imm → 4096 ≤ x → x < imm
    → (w : ProbeWitness cert (toy_fn (r.state t)) (toy_pc (r.state t)) imm
        (toy_depth (r.state t)) (code (toy_fn (r.state t))))
      × OffsetCovered w.ks x
```

`valid_sound_strong` returns the five-way conjunction:

1. the original live `δ`/`depth ≤ φ` clause (`valid_depth`);
2. `valid_frame_at` at every live time (`FrameOK` at the executed instruction);
3. `valid_probe_at` + `probe_pages_covered` for every live time with a large `sub`
   (`(w : ProbeWitness ...) × ((x) → 4096 ≤ x → x < imm → OffsetCovered w.ks x)`);
4. the original live `used ≤ B` clause (`valid_used`);
5. the original target-containment clause (`valid_targets`).

Proof notes: `move_live_step` is `step_at` on the move, and `toy_stop` is eliminated
by `live_not_fault`; `valid_frame_at` is `v.frame` at `step_at` with `state_delta`;
`valid_touch_frame` rewrites the instruction with `some_inj` and reduces
`FrameOK ... (touch k)` to `d + k + 8 ≤ φ`; `valid_probe_at` is `v.probe ... himm`
after `state_delta`; `valid_probe_pages_at` composes with `probe_pages_covered`.
Every declaration is admitted with no holes.

---

## 3. Bridge `valid_sound → Keep_B`

### 3.1 What is proved

- **Faults from `ResProof` + `InToy`** (pre-existing, round 2): `keep_no_faults` and
  `has_res_no_faults` in `Toy.antt` give
  `NoStackFault r × NoStackAbort r` from `InToy p code`, `ResProof T w code K ToyArgs B`,
  `RequiresToy inv`, `r : RunB p w B inv`, `Runs_B p w B inv r`.
- **New bridge interface lemmas** (`Toy.antt`, +4 declarations):
  - `keep_B_no_stack_fault : Keep_B p w K B → (inv) → RequiresToy inv → (r) → Runs_B ... → NoStackFault r`
  - `keep_B_no_stack_abort : ... → NoStackAbort r`
  - `keep_no_faults_with_valid : Valid codeL table cert → InToy p code → ResProof T w code K ToyArgs B → (inv) → RequiresToy inv → (r) → Runs_B ... → NoStackFault r × NoStackAbort r`
  - `keep_faults_of_res_and_valid : same with both premises` (the `Valid` premise is
    carried for the bridge interface and is unused; faults are discharged by
    `keep_no_faults`).
  Thus, for the toy machine, the fault half of `Keep_B` is already a theorem from
  `ResProof` + `InToy`; `Valid` adds nothing to fault-freedom.

### 3.2 What is not proved (and is false without extra premises)

`valid_sound` does not imply `NoCallFault`. Checked counterexample in `Check.antt`:

```antt
data codeFault : FunctionId → List Instr
codeFault _ = [ call_direct (suc zero), ret ]
certFault = record { φ = λ _. 64; δ = λ _ _. some zero;
                     probes = λ _ _. none; targets = λ _ _. []; }
validFault : Valid codeFault [] certFault        -- checked
faultRun : ToyRun codeFault [] certFault 32      -- state 0 = toy_start; state (suc t) = toy_fault 1 0 0 64 [...]
faultRun_not_no_call_fault : ¬ NoCallFault faultRun   -- h 1 tt
valid_sound_faulted_run :
  Valid codeFault [] certFault × (r : ToyRun codeFault [] certFault 32) × ¬ NoCallFault r
```

`faultRun` takes `t_call_direct_fault` at time 0 because `32 < 0 + φ(1) = 64`, and
`toy_stop` at all later times; `valid_sound` holds for it (the live clauses are
vacuous after time 0), while `NoCallFault` fails. Therefore no theorem
`Valid + ToyRun → NoCallFault` (or `→ NoStackFault`) exists; the bridge must carry
either the tree-level credit (`ResProof` + `InToy`, as above) or a separate
`NoCallFault`/simulation hypothesis.

### 3.3 Precise bridge lemmas still needed for a genuinely `valid_sound`-consuming bridge

The following are stated as types for the separate M2/refinement work; they are not
mechanized and no proof is claimed. `codeL : FunctionId → List Instr` is the flat L2
code, `cert : Cert`, `w : FunctionId → ℕ`, `B : ℕ`.

```text
-- (B1) Table agreement / φ correspondence between the L2 certificate and the logic.
abbrev PhiAgree (w : FunctionId → ℕ) (cert : Cert) : Type 0
-- = (g : FunctionId) → cert.φ g ≡ w g   (for every reachable/toy id g)

-- (B2) Flat/tree step simulation (the missing refinement). A relation R between
--      StackState and Check.ToyState, preserved by the run:
abbrev L2Sim (p : Program) (w : FunctionId → ℕ) (B : ℕ) (inv : Invocation)
    (codeL : FunctionId → List Instr) (table : List FunctionId) (cert : Cert)
    (rB : RunB p w B inv) (rT : ToyRun codeL table cert B) : Type 0
-- fields:
--   R      : (t : ℕ) → StackState → ToyState → Type 0
--   start  : R 0 (rB.state 0) (rT.state 0)
--   at     : (t : ℕ) → R t (rB.state t) (rT.state t)
--   live   : (t) (s) (st) → R t s st → Live s → ToyLive st
--   fault  : (t) (st) (ts) → R t st ts → ToyFaulted ts → ∃ s. st ≡ stack_fault s
--   abort  : (t) (trace) (ts) → R t (halted (aborted stack_overflow) trace) ts → ⊥
--   depth  : (t) (s) (st) (ts) → R t s st → Live s → ToyLive ts →
--              (s ≡ live ... ) × (toy_depth ts ≤ cert.φ (toy_fn ts))  -- P1 transfer

-- (B3) Toy no-fault from the L2 side, with the missing premise explicit.
abbrev ValidNoCallFault (codeL : FunctionId → List Instr) (table : List FunctionId)
    (cert : Cert) (B : ℕ) (r : ToyRun codeL table cert B) : Type 0
-- = NoCallFault r  (not implied by Valid: valid_sound_faulted_run)

-- (B4) Transfer theorem (open):
valid_sound_to_no_stack_fault :
  (p : Program) (w : FunctionId → ℕ) (code : CodeTable)
  (codeL : FunctionId → List Instr) (table : List FunctionId) (cert : Cert)
  (K : Claim {0, 0}) (B : ℕ) →
  Valid codeL table cert →
  PhiAgree w cert →
  InToy p code →
  ResProof T w code K ToyArgs B →
  (inv : Invocation) → RequiresToy inv →
  (rB : RunB p w B inv) → (rT : ToyRun codeL table cert B) →
  Runs_B p w B inv rB →
  L2Sim p w B inv codeL table cert rB rT →
  (NoCallFault rT → NoStackFault rB) ×
  (NoStackFault rB × NoStackAbort rB)   -- second component already via keep_no_faults

-- (B5) Path-level probe execution (open): the companion theorems give the witness at
-- every live state executing a large sub; to show the preceding touch instructions
-- actually ran on the path one needs the straight-line predecessor chain (and an
-- exclusion of call/ret entry into the sequence, stronger than Avoids, which only
-- bans jmp/jcc targets). Proposed:
abbrev ProbeSequenceRun (code : FunctionId → List Instr) (table : List FunctionId)
    (cert : Cert) (B : ℕ) (r : ToyRun code table cert B) : Type 0
-- = (t f pc imm d w) → ToyLive (r.state t) →
--     get_elem? (code f) pc ≡ some (sub imm) → 4096 ≤ imm →
--     (cert.δ f pc ≡ some d) →
--     (w : ProbeWitness cert f pc imm d (code f)) →
--     (i : ℕ) × (i < length w.ks) × ... -- state at t - length w.ks + i executes touch (w.ks i)
--     and the states are live with the same depth d; needs a predecessor lemma
--     `probe_prev_touch` and `touch_step_deterministic`.
```

Also still open on the tree side: the full `Keep_B` assembly (O2 `K_toy` content /
`ToyRes` returns `ret0v`; O5 finite fuel/termination; O6 ending/`MayEndAs`; O7
assembly) as recorded in `Toy.antt` (`HasRes`), plus the `Allow` guard issue (audit
H1). `keep_faults_of_res_and_valid` closes only the first two conjuncts of `Keep_B`
(which `has_res_no_faults` already did).

---

## 4. New declarations (all checked)

Per-module admitted counts: Allow 2, **Check 111** (was 81, +30), Lib 0, ResJudge 4,
StackMachine 72, **Toy 124** (was 120, +4). Total 313.

`Check.antt` (+30):

| Name | Type / role |
|---|---|
| `OffsetCovered` | `List ℕ → ℕ → Type 0`; `(k : ℕ) × In k ks × (k ≤ x) × (x < k + 4096)` |
| `gaps_cover_from` | generalized `GapsOK` coverage induction (see §1.1) |
| `pages_covered` | `GapsOK imm zero ks → 4096 ≤ x → x < imm → OffsetCovered ks x` |
| `Gaps_boundary_at_8193` | `GapsOK 8193 zero [4096, 4097]` (absolute-page boundary witness) |
| `probe_pages_covered` | `ProbeWitness ... → 4096 ≤ x → x < imm → OffsetCovered w.ks x` |
| `move_live_step` | `ToyMove ... res s s' → ToyLive s → (i) × get_elem? ... ≡ some i` |
| `step_of_live` | same at `(r.state t)` for live `t` |
| `valid_frame_at` | live state instruction + `FrameOK` at its depth |
| `valid_touch_frame` | executed `touch k` ⇒ `toy_depth + k + 8 ≤ cert.φ (toy_fn ...)` |
| `valid_probe_at` | executed `sub imm`, `4096 ≤ imm` ⇒ `ProbeWitness` for that state |
| `valid_probe_pages_at` | witness + `OffsetCovered` for every offset `x` in `[4096, imm)` |
| `valid_sound_strong` | original `valid_sound` conjuncts + frame clause + probe/coverage clause |
| `IsCallDirect`, `IsRetInstr` | instruction discriminators used by the fault fixture |
| `codeFault`, `certFault` | `[ call_direct 1, ret ]` everywhere; `φ = 64`, `δ = some 0` |
| `codeFault_pc0` | `get_elem? (codeFault zero) zero ≡ some (call_direct 1)` |
| `validFault_local`, `validFault_frame`, `validFault_probe`, `validFault_targets`, `validFault` | `Valid codeFault [] certFault` |
| `faultTarget`, `faultStateAt`, `faultResolved`, `faultStep`, `faultRun` | faulting `ToyRun ... 32` (call-fault then `toy_stop`) |
| `faultRun_faulted_at_one`, `faultRun_not_no_call_fault` | `ToyFaulted (state 1)`, `¬ NoCallFault faultRun` |
| `valid_sound_faulted_run` | `Valid codeFault [] certFault × (r : ToyRun ...) × ¬ NoCallFault r` |

`Toy.antt` (+4): `keep_B_no_stack_fault`, `keep_B_no_stack_abort`,
`keep_no_faults_with_valid`, `keep_faults_of_res_and_valid` (see §3.1). The only
other file edits are import lines: `Check.antt` adds
`from native.Nat use ... lt_of_not-le` and `from native.Decide use dec_le`;
`Toy.antt` adds `from RattleStack.Check use Cert, Instr, Valid`.

---

## 5. Exact check output

Command (exit code 0):

```powershell
Set-Location D:\rq1-work\draft-l2
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src
```

Output:

```text
logic\stack\src\Allow.antt: 2 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Check.antt: 111 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt:10:26: warning: 13 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 10 more: take them off those lines (`antt check logic\stack\src\ResJudge.antt` says where)
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\StackMachine.antt:8:29: warning: 15 names that this file's `use` lines bring in are used by nothing in it: `String`, `for_frame`, `for_scope` and 12 more: take them off those lines (`antt check logic\stack\src\StackMachine.antt` says where)
logic\stack\src\StackMachine.antt: 72 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt:23:55: warning: 4 names that this file's `use` lines bring in are used by nothing in it: `is_asleep`, `Live`, `Bool` and 1 more: take them off those lines (`antt check logic\stack\src\Toy.antt` says where)
logic\stack\src\Toy.antt: 124 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 6 module(s), 313 declaration(s) admitted, 0 not, with 137 module(s) of its dependencies (137 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 1334 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 6 module(s), 313 declaration(s) admitted, 0 not, in 7.18 s
```

Hygiene: all six `.antt` files in the copy are LF-only, zero CR bytes, no BOM; no
`axiom`/`postulate`/`opaque`/`sorry`/`admit` token occurs in any of them. No shared
checker-tree file outside `D:\rq1-work\draft-l2` was modified. Warnings are the
pre-existing unused-import warnings only; `Check.antt` has no warnings.

---

## 6. Proved vs open

| Item | Status | Where |
|---|---|---|
| `pages_covered` / `probe_pages_covered` for the current `GapsOK` (frame-relative block semantics) | **Proved** | `Check.antt` |
| `Gaps_boundary_at_8193` (absolute-page insufficiency witness) | **Proved** | `Check.antt` |
| Absolute-page `PageGapsOK` + `pages_covered_abs` | Open (exact type in §1.3; not mechanized; current `GapsOK` insufficient) | — |
| `valid_sound` consumes `Valid.frame` via `valid_frame_at`, `valid_touch_frame` | **Proved** | `Check.antt` |
| `valid_sound` consumes `Valid.probe` via `valid_probe_at`, `valid_probe_pages_at`, `valid_sound_strong` | **Proved** (state-level; no touch-history proof) | `Check.antt` |
| `Valid.probe`/`ProbeOK` policy split (claim default Unit, explicit P3 witness; P2 window) | Recommended (design in §1.4); existing shape still accepted | — |
| `Valid` + `ToyRun` ⇒ `NoCallFault`/`NoStackFault` | **False** (counterexample `valid_sound_faulted_run`) | `Check.antt` |
| `ResProof` + `InToy` ⇒ `NoStackFault × NoStackAbort` | **Proved** (pre-existing) + new Valid-carrying interface | `Toy.antt` |
| Full `Keep_B` (`MayEndAs` + total clause; O2/O5/O6/O7) | Open | `Toy.antt` `HasRes` |
| `L2Sim`, `ValidNoCallFault`, `valid_sound_to_no_stack_fault`, `ProbeSequenceRun` | Open; exact types in §3.3 | — |

---

## 7. Integration notes and attempts log

- To port into `D:\rq1-work\rattle-src\rattle` (not done here): copy the modified
  `Check.antt` and `Toy.antt` from `D:\rq1-work\draft-l2\logic\stack\src\`, or apply
  the same edits (`Check.antt` new imports + blocks after `no_gaps_desc` / after
  `ProbeOK` / after `valid_sound` / at EOF; `Toy.antt` one import line + four
  declarations after `has_res_no_faults`). No `.antt-project.json` or `Lib.antt`
  change is needed.
- Attempted and reverted/corrected in the copy (not left in the final tree):
  1. Imported `std.Nat.dec_le` first: it is for `std.Nat`'s `ℕ`, not
     `Prim.Native.Nat.ℕ`; switched to `native.Decide.dec_le`.
  2. Tried `native.Nat.le_total`: its result is the squashed disjunction
     `∣◌∣₁`/`Prim.squash₁`, not eliminable into `inl`/`inr`; switched to
     `native.Decide.dec_le` with `elim ... [ | yes ... | no ... ]`.
  3. Defined `boundary_8192_uncovered : ¬ OffsetCovered [4096, 4097] 8192`; it is
     false under the block semantics (`[4097, 8193)` covers 8192), so it was removed
     and replaced by the true frame-relative theorem plus `Gaps_boundary_at_8193`.
  4. Inline `elim pc` in the `Valid codeFault` proofs generalized `pc` before
     reducing `get_elem?`; replaced by clause-defined helpers
     `validFault_local/frame/probe/targets`.
  5. `elim (r.step t)` needed no custom motive once `move_live_step` was defined by
     clauses; the indexed-motive attempt was discarded.
  6. Bound `{p = p}` / `{code = code}` on clause left-hand sides where signatures'
     implicit names did not reach the bodies (same convention as round 2).
- Final check was run with the exact command in §5 after the last edit; there are no
  uncommitted failed experiments in the copy.
