# Restricted Theorem 1 and the first-actions §2 witness — draft (2026-12-23)

Isolated copy: `D:\rq1-work\draft-thm1` (copy of `D:\rq1-work\rattle-src\rattle`).
Shared checker tree `D:\rq1-work\rattle-src\rattle` and the main repo library were **not** modified.
Draft files delivered: `research\drafts\Witness.antt` (57 declarations) and
`research\drafts\Theorem1.antt` (13 declarations), byte-identical to the copy's
`logic\stack\src\{Witness,Theorem1}.antt`. LF-only, no BOM, zero CR bytes; no
`axiom`/`postulate`/`opaque`/`sorry`/`admit` was added.

## (a) Verdict

**Green in the isolated copy at 349 declarations, 0 rejected, 0 holes**
(baseline 279 + `Witness.antt` 57 + `Theorem1.antt` 13). Per-module: Allow 2,
Check 81, Lib 0, ResJudge 4, StackMachine 72, Theorem1 13, Toy 120, Witness 57.

- **(A) Witness — mechanized inside the toy vocabulary.** With `codeW` = every toy id
  is `frame ret0` (`reserve for_frame; ret 0`), root weight `F = toy_w 0 = 64`:
  - (i) from any `Starts_B p mainInv (live st world)` root state and `B < 64`, the
    root step is a `calls_fault` `StackStep` to `stack_fault (faultThread ...)`; a
    fair `RunB` (`witness_run`) has `Runs_B`, reaches `stack_fault` at time 1, and
    refutes `Keep_B p toy_w K B` for every `K` (`witness_fails_keep_B`);
  - (ii) at `B < 64` no `ResProof T toy_w code K ToyArgs B` exists for any `K`/`code`
    (`witness_no_resproof`, from `ResProof.entry_le`); at `B ≥ 64`, `codeW` has a
    `ResProof` (`codeW_resproof`), so the threshold is exactly `F = 64`
    (`codeW_resproof_iff`); and `T1Hyp → B < w 0 → ⊥` (`T1Hyp_no_res_below`);
  - (iii) explicit `abort stack_overflow` analogue: `abortTree` states a `halts`
    step to `StackState.halted (aborted stack_overflow) world.trace`, a two-step
    root run (`calls` then abort) satisfies `Runs_B` and defeats `NoStackAbort` and
    `Keep_B`; no `Res` starts at an abort node and `codeAbort` has no `ResProof`.
  - The witness is conditional on `Starts_B` (and for (iii) on
    `henter : enter p mainInv ≡ abortTree`) because the library still has no
    concrete toy `Program` / `InToy` inhabitant; this is the existing library gap,
    not a missing lemma in the witness.
- **(B) Restricted Theorem 1 statement — checked.** `Theorem1.antt` defines the
  hypothesis record `T1Hyp`, the L2/L3 model-lemma parameters `L2Model`/`L3Model`,
  the top-level guarantee shape `T1Guarantee`, and proves
  `theorem1_restricted : (L2 : L2Model) (L3 : L3Model) → Theorem1Statement`.
  Executable-side predicates (`IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`,
  `Handshake_ok`, `Side`, `NoResidualAbort`, `SequentialSubset`, `Requires`,
  `EnvLedger`, `FairNonKilled`, `RunOf`) are section parameters; `HasRes` remains a
  hypothesis (O2/O5/O6/O7 open), while the no-fault/no-abort conjuncts come from
  the checked `has_res_no_faults`.
- **(C) Design note** (step repertoire + projection direction) is in §(d); the
  corrected MIR→decorated simulation statement is stated there.

## (b) Witness definitions and theorems

The full checked text is `research\drafts\Witness.antt`. Main declarations (all in
`mod Witness {𝓁}`; `Res`/`ResProof` parts inside `mod _ ⦃R : Resources⦄ (T : Table ℕ)`):

```antt
abbrev toyResult : Concrete
toyResult = scalar (Ty.int u8)

abbrev mainCallee : Callee
mainCallee = record { id = zero; generic_args = [] }

abbrev mainInv : Invocation
mainInv = call mainCallee [] toyResult

abbrev mainInv_toy : RequiresToy mainInv
mainInv_toy = (refl, refl, tt, refl)

-- The witness code table: main (and every toy id) is `reserve for_frame; ret 0`.
abbrev codeW : CodeTable
codeW _ _ = frame ret0

abbrev codeW_toy : (g : FunctionId) (args : List Value) → ToyId g → ToyCode (codeW g args)
codeW_toy g args _ = tc_frame tc_ret
```

`codeW` is in the toy grammar (`ToyCode`), so the failure at `B < 64` is purely
budget-versus-root-frame (not a grammar exit). `F = toy_w 0 = 64`.

### (i) `calls_fault` and the `stack_fault` run

```antt
abbrev faultThread :
    (p : Program) (w : FunctionId → ℕ) (st : StackThread)
    (callee : Callee) (args : List Value) (result : Concrete) → StackThread
faultThread p w st callee args result = record {
  thread = at_node (root (enter p (call callee args result))) (pure ∷ []);
  frames = (callee.id, w callee.id) ∷ st.frames;
  used = st.used + w callee.id;
}

abbrev root_fault_step :
    {p : Program} {w : FunctionId → ℕ} {B : ℕ}
    {callee : Callee} {args : List Value} {result : Concrete}
    {st : StackThread} {world : World}
    (hthread : st.thread ≡ new_thread (call callee args result))
    (hused : st.used ≡ zero)
    (hover : B < w callee.id)
    (hawake : is_asleep world zero ≡ false)
    → StackStep p w B (live st world)
        (stack_fault (faultThread p w st callee args result))

abbrev root_fault_of_starts :
    {p : Program} {B : ℕ} {st : StackThread} {world : World}
    (hs : Starts_B p mainInv (live st world))
    (hB : B < 64)
    → StackStep p toy_w B (live st world)
        (stack_fault (faultThread p toy_w st mainCallee [] toyResult))

abbrev witness_step : ... := root_fault_of_starts hs hB
abbrev witness_run  : {p} {B} {st} {world} → Starts_B p mainInv (live st world)
    → B < 64 → RunB p toy_w B mainInv
abbrev witness_run_runs : ... → Runs_B p toy_w B mainInv (witness_run hs hB)
abbrev witness_reaches_fault : ...
    → (witness_run hs hB).state (suc zero)
        ≡ stack_fault (faultThread p toy_w st mainCallee [] toyResult)
abbrev witness_fails_keep_B :
    ... → (hs : Starts_B p mainInv (live st world)) → B < 64
    → (K : Claim {0, 0}) → Keep_B p toy_w K B → ⊥
```

Supporting run layer: `faultState` (time 0 = root live, time ≥ 1 = `stack_fault s'`),
`faultStepB` (actual fault at 0, `stutter` after), `faultRun`, `faultFair`
(`to_thread` at 0 is the fault move; later states are not `Live`, so no obligation),
`faultRun_runs`, `faultRun_faults` (`state 1 ≡ stack_fault s'`),
`faultRun_no_stack_fault_impossible`, `not_keep_B_of_fault_run`. Local helpers
`start_thread_eq` and `start_awake` derive `st.thread ≡ new_thread inv` and
`is_asleep world 0 ≡ false` from `Starts_B` (the `done memory` case computes
`is_asleep` at the empty-sleeper initial world; `undefined`/`impossible` are
contradictions). `record_eta : record {thread=st.thread; frames=st.frames;
used=st.used} ≡ st` is `refl`.

### (ii) No `ResProof` below 64; exact threshold

```antt
-- generic, any w/code/K/Admitted:
abbrev no_resproof_of_lt :
    {w : FunctionId → ℕ} {code : CodeTable} {K : Claim {0, 0}}
    {Admitted : List Value → Type 0} {B : ℕ}
    → B < w zero → ResProof T w code K Admitted B → ⊥
no_resproof_of_lt {w = w} lt rp = omega (lt, rp.entry_le)

-- instantiated at toy_w (B < 64), any code and K:
abbrev witness_no_resproof :
    {B : ℕ} → B < 64
    → (K : Claim {0, 0}) (code : CodeTable)
    → ResProof T toy_w code K ToyArgs B → ⊥

-- codeW has a derivation at every B >= 64:
abbrev codeW_resproof :
    (K : Claim {0, 0}) (B : ℕ) → 64 ≤ B
    → ResProof T toy_w codeW K ToyArgs B
  -- row = { need = 0; body = λ n h. d_reserve for_frame (d_ret n ret0vW) }

abbrev codeW_resproof_iff :
    (K : Claim {0, 0}) (B : ℕ)
    → (64 ≤ B → ResProof T toy_w codeW K ToyArgs B)
      × (ResProof T toy_w codeW K ToyArgs B → 64 ≤ B)
```

And in `Theorem1.antt`:

```antt
abbrev T1Hyp_no_res_below : T1Hyp → B < w zero → ⊥
T1Hyp_no_res_below H lt = omega (lt, H.resproof.entry_le)
```

So at `B < 64` no `ResProof` exists even for `codeW`, and the restricted
theorem's hypothesis record `T1Hyp` is uninhabited; at `B ≥ 64` a `ResProof`
exists (`Keep_B` then genuinely has content — the first-actions §2.3 statement).

### (iii) Explicit `aborted stack_overflow` analogue

```antt
abbrev abortTree : Tree (Op ⊕ Call) Value
abortTree = node (op (inl (abort stack_overflow)) λ _. ret0)

abbrev codeAbort : CodeTable
codeAbort _ _ = abortTree

-- from any live state whose thread is at the abort node:
abbrev abort_step :
    {p} {w} {B} {st : StackThread} {world : World}
    {next : ⊥ → Computation} {callers : List Caller}
    (hthread : st.thread ≡ at_node (op (inl (abort stack_overflow)) next) callers)
    (hawake : is_asleep world zero ≡ false)
    → StackStep p w B (live st world)
        (StackState.halted (aborted stack_overflow) world.trace)

abbrev abortRun / abortFair / abortRun_runs / abortRun_aborts
abbrev witness_abort_run :
    {p : Program} {B : ℕ} {st : StackThread} {world : World}
    (hs : Starts_B p mainInv (live st world))
    (hB : 64 ≤ B)
    (henter : enter p mainInv ≡ abortTree)
    → RunB p toy_w B mainInv
abbrev witness_abort_runs : ... → Runs_B p toy_w B mainInv (witness_abort_run hs hB henter)
abbrev witness_abort_reaches : ...
    → (witness_abort_run hs hB henter).state (suc (suc zero))
        ≡ StackState.halted (aborted stack_overflow) world.trace
abbrev witness_abort_fails_no_stack_abort : ... → NoStackAbort (witness_abort_run ...) → ⊥
abbrev witness_abort_fails_keep_B : ... → (K : Claim {0,0}) → Keep_B p toy_w K B → ⊥

-- inside the Res section:
abbrev res_root_not_abort_imp : (r : Res T w code g n t)
    → res_root T r ≡ op (inl (abort kind)) next → ⊥
abbrev res_root_not_abort :
    (r : Res T w code g n (node (op (inl (abort kind)) next))) → ⊥
abbrev no_resproof_abort :
    (K : Claim {0, 0}) (B : ℕ) → ResProof T toy_w codeAbort K ToyArgs B → ⊥
```

`abortRun` has state 0 = root live, state 1 = live after `calls` into `main`,
state ≥ 2 = `halted (aborted stack_overflow) world.trace`; `FairB` at now = 0/1
uses the actual steps, later states are not live. `res_root_not_abort_imp` uses
`node_tag` (ret/choose/op tags) and `builtin_tag` (abort = 0, reserve = 2) to
discriminate `d_ret`/`d_reserve`/`d_choose`/`d_call`; `res_root_not_abort`
composes `sym (res_root_eq T r) ∙ root-node ...`. `codeAbort` is outside `ToyCode`
(which has no abort constructor), so `InToy p codeAbort` is uninhabitable; the
analogue shows explicitly why `NoStackAbort` and the `InToy`/`ToyCode` restriction
are needed (`RequiresToy` alone admits the invocation and `NoStackFault` alone
would accept the halted state).

## (c) Restricted Theorem 1 AnTT statement (verbatim)

The complete `research\drafts\Theorem1.antt`:

```antt
-- Copyright 2026 Anthropic PBC
-- SPDX-License-Identifier: Apache-2.0

-- RQ1 M1 restricted Theorem 1 statement (kill-gate item 5).
--
-- The executable-side predicates and the L2/L3 model lemmas are NAMED PARAMETERS
-- (section variables); nothing here pretends to prove them.  `T1Hyp` is the
-- hypothesis record; `T1Guarantee` is the top-level guarantee shape; the theorem
-- `theorem1_restricted` composes them.
--
-- Assumed (section parameters / T1Hyp fields):
--   InToy p code, ResProof T w code K ToyArgs B, HasRes p w code K B
--   (the last two encode the open O2/O5/O6/O7 content of `has_res`),
--   IsBuiltFrom_φ, TableAgree, Handshake_code, Handshake_ok, Side,
--   NoResidualAbort, SequentialSubset, Requires, EnvLedger, FairNonKilled,
--   RunOf, and the two named model lemmas L2Model and L3Model.
-- Derived inside `theorem1_restricted`:
--   the matching decorated run `r` and `Runs_B` (via L3_replay),
--   `NoStackFault r × NoStackAbort r` (via the checked `has_res_no_faults`),
--   `MayEndAs`/`not aborted stack_overflow` for the executable run and the total
--   ending witness (via `Keep_B` from the `HasRes` hypothesis + `Explains`).

mod Theorem1 {𝓁} where
from Prim.Native.Nat use suc, zero, ℕ, ◌≤◌, ◌<◌, ◌+◌, ◌-◌
from RattleAssertions.Assertion {𝓁} use Resources
from RattleAssertions.Ghost {𝓁} use Table
from RattleDenotation.Operations use Call, Invocation, call
from RattleDenotation.Platform use Event
from RattleDenotation.Program use Program
from RattleGuarantees.Guarantee use Claim, Assumptions, MayEndAs
from RattleLanguage.Syntax use FunctionId, stack_overflow
from RattleLanguage.Value use Value
from RattleMachine.Machine use Outcome, aborted
from RattleStack.ResJudge {𝓁} use CodeTable, ResProof, ResRow
from RattleStack.StackMachine use
    Ends, Keep_B, NoStackAbort, NoStackFault, RequiresToy, RunB, Runs_B, ToyArgs
from RattleStack.Toy {𝓁} use InToy, HasRes, HasResNoFaults, has_res_no_faults
from std.List use List
from std.Option use Option, none, some
from std.Path use ◌≡◌, sym, subst, ◌∙◌

-- The carrier of one executable-side run: input, outcome, trace.  Fairness and
-- non-killedness are named predicates over it.
pub record ExecRun (Inputs : Type 0) : Type 0 where
  pub input : Inputs
  pub outcome : Outcome
  pub trace : List Event

mod _ ⦃R : Resources⦄ (T : Table ℕ)
    (Inputs : Type 0) (Exec : Type 0)
    (p : Program) (w : FunctionId → ℕ) (code : CodeTable) (K : Claim {0, 0}) (B : ℕ)
    (φ : FunctionId → ℕ) (A : Assumptions)
    (IsBuiltFrom_φ : Program → Exec → (FunctionId → ℕ) → (FunctionId → ℕ) → ℕ → Type 0)
    (TableAgree : (FunctionId → ℕ) → (FunctionId → ℕ) → Program → Type 0)
    (Handshake_code : Exec → ℕ → Type 0)
    (Handshake_ok : ExecRun Inputs → ℕ → Type 0)
    (Side : (FunctionId → ℕ) → ℕ → Inputs → Type 0)
    (NoResidualAbort : Claim {0, 0} → Program → Type 0)
    (SequentialSubset : Program → Type 0)
    (Requires : Inputs → Type 0)
    (EnvLedger : ExecRun Inputs → Exec → ℕ → Type 0)
    (FairNonKilled : ExecRun Inputs → Type 0)
    (RunOf : Exec → Inputs → ExecRun Inputs → Type 0)
    where

  -- The L3 explanation relation: the executable run has the same ending as `r`.
  record Explains (erun : ExecRun Inputs) (inv : Invocation) (r : RunB p w B inv)
      : Type 0 where
    pub same_ending :
        (o : Outcome) (tr : List Event)
        → Ends r o tr → (erun.outcome ≡ o) × (erun.trace ≡ tr)

  -- L2 model lemma, named parameter: the certificate/agreement bridge turns the
  -- symbolic side condition and the built image into the concrete side condition.
  abbrev L2Model : Type 0
  L2Model =
      (exec : Exec) (x : Inputs)
      → Requires x
      → IsBuiltFrom_φ p exec w φ B
      → TableAgree φ w p
      → Handshake_code exec B
      → Side w B x
      → Side φ B x

  -- The matching decorated run with its root precondition and explanation.
  record L3Witness (erun : ExecRun Inputs) : Type 0 where
    pub inv : Invocation
    pub hinv : RequiresToy inv
    pub run : RunB p w B inv
    pub runs : Runs_B p w B inv run
    pub explains : Explains erun inv run

  -- L3 model lemma, named parameter (the missing MIR -> decorated replay plus the
  -- executable/MIR correspondence): every fair non-killed executable run is
  -- explained by a decorated `Runs_B` run of the root invocation.
  abbrev L3Model : Type 0
  L3Model =
      (x : Inputs) (exec : Exec) (erun : ExecRun Inputs)
      → Requires x
      → RunOf exec x erun
      → FairNonKilled erun
      → Handshake_ok erun B
      → EnvLedger erun exec B
      → IsBuiltFrom_φ p exec w φ B
      → TableAgree φ w p
      → Handshake_code exec B
      → Side w B x
      → Side φ B x
      → SequentialSubset p
      → L3Witness erun

  -- The hypothesis record of the restricted theorem.
  record T1Hyp : Type (𝓁 + 3) where
    pub in_toy : InToy p code
    pub resproof : ResProof T w code K ToyArgs B
    pub has_res : HasRes T p w code K B
    pub is_built : (exec : Exec) → IsBuiltFrom_φ p exec w φ B
    pub table_agree : TableAgree φ w p
    pub handshake_code : (exec : Exec) → Handshake_code exec B
    pub sequential : SequentialSubset p
    pub total : K.total ≡ some A
    pub no_residual : NoResidualAbort K p
    pub side_w : (x : Inputs) → Requires x → Side w B x

  -- No hypothesis record exists below the root frame weight: `ResProof.entry_le`.
  abbrev T1Hyp_no_res_below : T1Hyp → B < w zero → ⊥
  T1Hyp_no_res_below H lt = omega (lt, H.resproof.entry_le)

  -- Derived from the hypotheses by the checked `has_res_no_faults` (O4):
  abbrev T1Hyp_no_faults : T1Hyp → HasResNoFaults T p w code K B
  T1Hyp_no_faults H = λ hin rp inv hinv r runs.
    has_res_no_faults T hin rp inv hinv r runs

  -- The top-level guarantee shape for one executable run and its matching
  -- decorated run.
  abbrev T1Guarantee : (exec : Exec) (erun : ExecRun Inputs)
      (inv : Invocation) (r : RunB p w B inv) → Type 0
  T1Guarantee exec erun inv r =
      SequentialSubset p
    × (K.total ≡ some A)
    × NoResidualAbort K p
    × Handshake_ok erun B
    × EnvLedger erun exec B
    × RequiresToy inv
    × Runs_B p w B inv r
    × Explains erun inv r
    × NoStackFault r
    × NoStackAbort r
    × (¬ (erun.outcome ≡ aborted stack_overflow))
    × ∥ MayEndAs K erun.outcome erun.trace ∥₁
    × ((o : Outcome) × (tr : List Event) × Ends r o tr
        × (¬ (o ≡ aborted stack_overflow)) × ∥ MayEndAs K o tr ∥₁)

  -- The final package: the matching decorated run and its guarantee.
  record T1Conclusion (exec : Exec) (erun : ExecRun Inputs) : Type 0 where
    pub inv : Invocation
    pub run : RunB p w B inv
    pub guarantee : T1Guarantee exec erun inv run

  -- The restricted Theorem 1 statement (type).
  abbrev Theorem1Statement : Type (𝓁 + 3)
  Theorem1Statement =
      (H : T1Hyp)
      → (x : Inputs) (exec : Exec) (erun : ExecRun Inputs)
      → Requires x
      → RunOf exec x erun
      → FairNonKilled erun
      → Handshake_ok erun B
      → EnvLedger erun exec B
      → T1Conclusion exec erun

  -- The theorem, with the model lemmas as parameters.
  abbrev theorem1_restricted :
      (L2 : L2Model) (L3 : L3Model) → Theorem1Statement
  theorem1_restricted L2 L3 H x exec erun hreq hrun hfair hok hledger =
    let hin : InToy p code = H.in_toy in
    let rp : ResProof T w code K ToyArgs B = H.resproof in
    let hbuilt : IsBuiltFrom_φ p exec w φ B = H.is_built exec in
    let hcode : Handshake_code exec B = H.handshake_code exec in
    let hagree : TableAgree φ w p = H.table_agree in
    let hseq : SequentialSubset p = H.sequential in
    let hsidew : Side w B x = H.side_w x hreq in
    let hsidep : Side φ B x = L2 exec x hreq hbuilt hagree hcode hsidew in
    let hr : L3Witness erun =
      L3 x exec erun hreq hrun hfair hok hledger hbuilt hagree hcode hsidew hsidep hseq in
    let inv : Invocation = hr.inv in
    let hinv : RequiresToy inv = hr.hinv in
    let r : RunB p w B inv = hr.run in
    let runs : Runs_B p w B inv r = hr.runs in
    let expl : Explains erun inv r = hr.explains in
    let nfp : NoStackFault r × NoStackAbort r =
      has_res_no_faults T hin rp inv hinv r runs in
    let keep : Keep_B p w K B = H.has_res hin rp in
    let kapp = keep inv hinv r runs in
    let tot : (o : Outcome) × (tr : List Event) × Ends r o tr
        × (¬ (o ≡ aborted stack_overflow)) × ∥ MayEndAs K o tr ∥₁ =
      kapp.3 A H.total in
    let o : Outcome = tot.0 in
    let tr : List Event = tot.1 in
    let ends : Ends r o tr = tot.2 in
    let ne : ¬ (o ≡ aborted stack_overflow) = tot.3 in
    let may : ∥ MayEndAs K o tr ∥₁ = tot.4 in
    let same : (erun.outcome ≡ o) × (erun.trace ≡ tr) =
      expl.same_ending o tr ends in
    let erun_ne : ¬ (erun.outcome ≡ aborted stack_overflow) =
      λ eq. ne ((sym same.0) ∙ eq) in
    let erun_may : ∥ MayEndAs K erun.outcome erun.trace ∥₁ =
      subst (λ t. ∥ MayEndAs K erun.outcome t ∥₁) (sym same.1)
        (subst (λ out. ∥ MayEndAs K out tr ∥₁) (sym same.0) may) in
    record {
      inv = inv;
      run = r;
      guarantee = (hseq, H.total, H.no_residual, hok, hledger, hinv, runs, expl,
                   nfp.0, nfp.1, erun_ne, erun_may, (o, tr, ends, ne, may));
    }

  -- A corollary isolating the checked no-fault/no-abort derivation:
  -- `T1Hyp` yields the `has_res_no_faults` conclusion without using `HasRes`.
  abbrev theorem1_no_faults :
      (H : T1Hyp)
      → (inv : Invocation) → (hinv : RequiresToy inv)
      → (r : RunB p w B inv) → (runs : Runs_B p w B inv r)
      → NoStackFault r × NoStackAbort r
  theorem1_no_faults H inv hinv r runs =
    has_res_no_faults T H.in_toy H.resproof inv hinv r runs
```

### Assumptions vs derivations

| Thing | Status |
|---|---|
| `IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`, `Handshake_ok`, `Side`, `NoResidualAbort`, `SequentialSubset`, `Requires`, `EnvLedger`, `FairNonKilled`, `RunOf` | **Assumed** section parameters (named abstract predicates) |
| `L2Model` (`Side w B x → Side φ B x` given image/agreement/certificate) | **Assumed** named model lemma (L2 certificate soundness / instantiation) |
| `L3Model` (executable fair non-killed run → `L3Witness`: matching `Runs_B` run + `Explains`) | **Assumed** named model lemma (the missing MIR→decorated replay + `Explanation` correspondence) |
| `Explains.same_ending` | **Assumed** as the field of the L3 witness (ending/trace agreement) |
| `T1Hyp.in_toy : InToy p code` | Assumed hypothesis (no concrete `Program` constructed) |
| `T1Hyp.resproof : ResProof T w code K ToyArgs B` | Assumed hypothesis (the `⊢_res^w p : K@B` derivation) |
| `T1Hyp.has_res : HasRes T p w code K B` | Assumed hypothesis; O2/O5/O6/O7 open (the ending/`MayEndAs`/total clauses) |
| `T1Hyp.is_built`, `T1Hyp.handshake_code`, `T1Hyp.total`, `T1Hyp.no_residual`, `T1Hyp.side_w`, `T1Hyp.sequential` | Assumed hypothesis fields (`K.total ≡ some A`, `NoResidualAbort K p`, ...) |
| Per-run premises `Requires x`, `RunOf exec x erun`, `FairNonKilled erun`, `Handshake_ok erun B`, `EnvLedger erun exec B` | Assumed premises of the theorem |
| `hsidep : Side φ B x` | **Derived** by applying `L2` |
| `L3Witness` (`inv`, `hinv`, `r`, `runs`, `expl`) | **Derived** by applying `L3` |
| `NoStackFault r × NoStackAbort r` | **Derived** from `InToy` + `ResProof` via the checked `has_res_no_faults` (O4) |
| `Keep_B p w K B` and its ending/total clauses (`kapp.3 A H.total`) | **Derived** by applying the `HasRes` hypothesis to `in_toy`/`resproof` (O7 is what is assumed here) |
| `¬ (erun.outcome ≡ aborted stack_overflow)` and `∥ MayEndAs K erun.outcome erun.trace ∥₁` | **Derived** from `Keep_B`'s total clause and `Explains.same_ending` by transport |
| `T1Hyp_no_faults : T1Hyp → HasResNoFaults ...` | **Derived** (checked lemma, `has_res_no_faults`) |
| `T1Hyp_no_res_below : T1Hyp → B < w zero → ⊥` | **Derived** from `ResProof.entry_le` |

Note: "completed run" (existence of a `returned` outcome) is **not** derived:
the conclusion carries `K.total ≡ some A`, `NoResidualAbort K p`,
`¬ aborted stack_overflow`, `MayEndAs K o tr` and the total ending witness, but
there is no formal elimination from `NoResidualAbort` + `MayEndAs` + non-stack-abort
to `o ≡ returned v` (definition of `NoResidualAbort` / outcome classification is
still a named parameter, see §(e)).

## (d) Design note — what must change before the real Theorem 1

### d.1 `Keep_B` step repertoire

`StackStep` (`StackMachine.antt:61–131`) has seven constructors: `chooses`,
`reserves`, `calls`, `calls_fault`, `returns`, `halts`, `table_exhausts`.
Trusted `StepBy` (`Machine.antt:79–150`) has, in addition, the following cases with
**no** decorated constructor:

| `StepBy` constructor | what it does | decorated handling today | required change |
|---|---|---|---|
| `performs` (`on_world request`, answer, `after`) | any `on_world` request: memory ops, atomics, futex, `allocate_stack` (inside `plain`), `find_thread_local`, `remap_pages`, `await_reply`; world may change, thread moves to `root (next answer)` | **missing** — no `StackStep` step; a decorated run is stuck and `FairB` fails, so `Keep_B` is vacuous for any program whose fair run needs it | inert constructor `performs`: frames/used unchanged, world `after`, target `live (record st {thread = at_node (root (next answer)) callers}) after` |
| `violates` | `perform ... ≡ undefined` → `halted faulted world.trace` | **missing** | inert constructor to `halted faulted world.trace` |
| `calls_platform` | `system_call name operands` via `start_call ... ≡ done (it, after)`; if `it.row.exits` → `halted stopped after.trace`, else running at `at_node (op (inl (on_world (await_reply it))) next) callers` in `after` | **missing** — clause 1 ("same system calls") is unstatable; a program with a `system_call` has no decorated run | inert constructor(s) with frames/used unchanged: live target with `after` (or two constructors for the `exits` branch); optionally an event tag recording `name`/`operands` for `Effects` |
| `misuses_platform` | `start_call ... ≡ undefined` → `halted faulted world.trace` | **missing** | inert constructor to `halted faulted world.trace` |
| `cleans_up` | `at_node (ret value) []` with a thread-local binding → running at `at_node (op (inl (on_memory o)) λ _. pure value) []` (same world) | **missing** (single-thread main with thread locals has no step; `InToy` has no thread-local field) | inert constructor (frames/used unchanged) **or** add `no_thread_locals` to the fragment predicate and exclude |
| `exhausts` at the four stack sites (`for_frame`, `for_scope`, `allocate_stack`, `find_thread_local`) | `Machine.runs_out` gives `stack_overflow` statically; `halts (aborted stack_overflow)` | **disabled** in `StackStep`: `reserves` accepts any room with no capacity check (so `for_scope` normal step exists, `for_frame` too); `allocate_stack`/`find_thread_local` have no step at all (they are `performs`) | keep disabled only under the cumulative obligation: `for_scope`/`allocate_stack` room ≤ the active frame's weight (`H_dynstack`), TLS (`find_thread_local`) charged at thread start/`locals_size` (D2, not per-call); otherwise add a charged/exhaust constructor. `reserve for_tables` keeps `table_exhausts` but note `reserves` also accepts `for_tables` (M1 audit) |
| `spawns`, `spawn_fails` | extra thread / `spawn_refused` | **excluded** (no constructor; sequential subset) | keep excluded, but state it syntactically on `p` and `K.limit` (no `spawn` reachable; R3-06 process-creating system calls forbidden) |

Also: `Step.wakes_up` (`Machine.antt:160–163`) is a real MIR step that changes
only `world.sleepers` (`running threads world → running threads (awaken id world)`);
decorated `StepB` has only `actual StackStep` or `stutter : a → a` (equal state), so
a MIR `wakes_up` step cannot be matched by a stutter (world differs). The real
decorated machine needs an inert world-only (`wakes_up`) constructor or a rule that
such steps are irrelevant/stuttering at a coarser world abstraction.

Consequences for `Keep_B` (already noted in the audits): either extend `StackStep`
with the inert constructors above, prove `lift_step` for every non-stack-exhaust
`StepBy` case, and add a P4 with `system_call`; **or** explicitly restrict the
paper's `p` grammar to the seven constructor fragment (no `on_world`,
`system_call`, `cleans_up`, `allocate_stack`, `find_thread_local`, `wakes_up`) and
remove/limit clause 1. Today `Keep_B` does not cover MIR; `InToy`/`ToyCode`/`InToy.no_system_calls`
give the toy-only restriction, but `Keep_B` itself is not stated with the
restriction in its type.

### d.2 Projection direction: `project_step` runs decorated → MIR; L3 needs MIR → decorated

Current lemmas (`StackMachine.antt:163–222`, `:672–702`):
`project_step : StackStep p w B s s' → erase s ≡ some a → erase s' ≡ some b → Step p a b`
and `project_run : RunB → NoStackFault → ErasedRun`. The reverse is **false in
general** for four separate reasons:

1. **Stack exhaust branches.** A MIR run can use `StepBy.exhausts` at `for_frame`
   / `for_scope` / `allocate_stack` / `find_thread_local`; the decorated machine
   has no such step (deliberately disabled). `erase (stack_fault _) = none`, so the
   fault branch has no MIR state either.
2. **Call guard.** MIR `StepBy.moves (ThreadStep.calls inv ...)` always moves;
   the decorated `calls` requires `st.used + w callee.id ≤ B` and otherwise the
   decorated transition is `calls_fault` (erasing to `none`). A MIR call over the
   weight does not replay.
3. **Missing repertoire** (d.1): `performs`, `violates`, `calls_platform`,
   `misuses_platform`, `cleans_up`; `Step.wakes_up` world-only change; `spawns`
   excluded only by hypothesis.
4. **No frame mirror invariant.** `StackStep.returns` accepts any `fr` in `frames`
   (`StackMachine.antt:106–121`), so a decorated state does not by itself tie
   `frames` to the active caller chain or `used` to `frame_sum frames`; replay must
   carry `FramesMirror w st` (caller chain mirrored by `frames`, `used = frame_sum
   frames`, `used ≤ B` on live states) along the run. `used_eq` exists on paper
   (`StackMachine.antt:47–48`, `used_eq_*`, `stack_good`) but is not part of
   `Keep_B`/`StackState`.

### d.3 Corrected simulation statement (precise wording)

Define at the `Step`/`StepBy` level:

```antt
-- Stack-exhaust at a stack site: `exhausts` with kind stack_overflow.
abbrev StackExhaustStep : {p : Program} {a b : State} → Step p a b → Type 0
-- = Unit {0} for `schedules ... (StepBy.exhausts {kind = stack_overflow} th h)`
-- = ⊥ otherwise (for_tables exhaust, type_overflow endings, ... are not stack exhausts)

-- Call guard along the step: every call taken by the step fits in the budget.
abbrev CallFits (w : FunctionId → ℕ) (B : ℕ) (st : StackThread)
    : {p : Program} {a b : State} → Step p a b → Type 0
-- at `schedules [st.thread] world 0 st.thread refl awake
--        (StepBy.moves (ThreadStep.calls inv next callers))` with inv = call callee args result:
--     st.used + w callee.id ≤ B
-- otherwise Unit {0}

-- Frame mirror: frames are the caller chain's (id, weight) list and used = its sum.
abbrev FramesMirror (w : FunctionId → ℕ) (st : StackThread) : Type 0
-- st.used ≡ frame_sum st.frames  ∧  (list of active call ids/weights of st.thread = st.frames)
```

**Step-level replay (the inverse of `project_step` up to erasure):**

```antt
abbrev replay_step :
    {p : Program} {w : FunctionId → ℕ} {B : ℕ}
    {s : StackState} {a b : State}
    → (erase s ≡ some a)
    → (step : Step p a b)
    → NotStackExhaustStep step          -- no `exhausts` at the four stack sites
    → CallFits w B st step              -- st is the StackThread of the live state `erase s = running [st.thread] world`
    → (s' : StackState) × (erase s' ≡ some b)
        × StepB p w B s s'
        × (IsMove (replay-transport (replay-step)) → ¬ (step is Step.pauses))
        × FramesMirror w (thread-of s')
```

where the construction is by cases on `step`:
`Step.pauses` ↦ `stutter` (`s' = s`); `Step.schedules` with
`ThreadStep.chooses/reserves/returns` ↦ `actual (chooses/reserves/returns)`;
`ThreadStep.calls` ↦ `actual (calls ...)` using `CallFits`;
`StepBy.halts` ↦ `actual (halts ...)`; `StepBy.exhausts {kind = table_overflow}` ↦
`actual table_exhausts`; `StepBy.exhausts {kind = stack_overflow}` ↦ excluded;
`StepBy.performs/violates/calls_platform/misuses_platform/cleans_up` ↦ the new
inert constructors (frames/used unchanged, world from the `StepBy` premise);
`Step.wakes_up` ↦ new inert world-only constructor; `spawns`/`spawn_fails` ↦
excluded by the sequential-subset premise. Every produced `StackState` is `live` or
`halted` (never `stack_fault`) under the guard.

**Run-level replay:**

```antt
abbrev MIRRun (p : Program) (inv : Invocation) : Type 0
-- record { state : ℕ → State; step : (t : ℕ) → Step p (state t) (state (suc t));
--          starts : state 0 ≡ running [ new_thread inv ] world0 }  (initial world of Starts_B)

abbrev replay_run :
    {p : Program} {w : FunctionId → ℕ} {B : ℕ} {inv : Invocation}
    {r : MIRRun p inv}
    → Starts_B p inv (live st0 world0)          -- with erase (live st0 world0) ≡ some (r.state 0)
    → ((t : ℕ) → NotStackExhaustStep (r.step t))
    → ((t : ℕ) → CallFits w B (st-of (r.state t)) (r.step t))
    → (rB : RunB p w B inv) × (Runs_B p w B inv rB)
        × ((t : ℕ) → erase (rB.state t) ≡ some (r.state t))
        × ((t : ℕ) → ¬ IsPause (r.step t) → IsMove (rB.step t))
        × (Fair r → FairB rB)
```

The last conjunct is the fairness transfer (`FairB` is the toy weak progress
record, not `RattleMachine.Fairness.IsFair`; the real statement must relate
`IsFair`'s `to_threads`/`to_writes` to `FairB` and stuttering preservation). The
real L3 composition then takes the executable's `Explanation` MIR run, discharges
`NotStackExhaustStep` from the L2 certificate (`L2.rsp`/`L2.abi`: every access in
the frame; the static `runs_out` stack-exhaust branch never taken because the
code is bounded) and `CallFits` from `L2` + `TableAgree` + the handshake budget,
and feeds `replay_run` into `Keep_B`. Acceptance tests: a P0 MIR run replays; a run
taking `exhausts` at `for_frame` is rejected (no replay inhabitant); a run with a
call whose `used + w g > B` is rejected.

## (e) Remaining gaps

- **`has_res` (O7)** is still not proved; `T1Hyp.has_res` is a hypothesis. The
  checked part is `has_res_no_faults` (O4), used by `theorem1_restricted` and
  `T1Hyp_no_faults`.
- **O2 (K content / return value)**: `Res` allows `d_ret n v` for any `v`;
  no `ToyRes` predicate; `MayEndAs K_toy (returned ret0v)` witness only for
  `ret0v`, not for the value the run actually returns.
- **O5 (termination/fuel)**: `FairB` is progress, not termination. The termination
  draft's `FDeriv`/`RootFuel` layer is not imported here; the restricted theorem
  does not claim a halting run exists. `T1Guarantee`'s total clause is a witness
  from `Keep_B` (hence from the assumed `HasRes`), not a proof of termination.
- **O6 (ending/`MayEndAs`)**: the ending classification (`returned ret0v` or
  `aborted table_overflow` only) is not mechanized; `NoResidualAbort` is a named
  parameter with no elimination rule to `returned v`/completed run; `Effects`/
  `Allowed(K)` and the partial-claim `ensures` clause are absent from `Keep_B`
  (R2-04). `T1Guarantee` carries `NoResidualAbort` and `MayEndAs` but does not
  derive "at least one completed run" or "every run returns".
- **Concrete `Program`/`InToy`**: no toy `Program` is constructed; `InToy p code` is
  a hypothesis and the witness is conditional on `Starts_B`/`henter`. `InToy` is
  parametric in ids/trees; its `no_system_calls` field does not cover
  `on_world`/thread-locals/`allocate_stack` beyond `ToyCode`'s grammar.
- **Executable side (L2/L3)**: `IsBuiltFrom_φ`, `TableAgree`, `Handshake_code`,
  `Handshake_ok`, `Side`, `NoResidualAbort`, `EnvLedger`, `Requires`, `FairNonKilled`,
  `RunOf`, `L2Model`, `L3Model`, `Explains` are all named parameters; `V` is a
  toy relation, not a decoder/checker; `Explanation` → instruction-stream
  correspondence and `IsFair`/`Terminates` are future work.
- **`Allow`/H1**: `allow_spend` is `change` with an unused guard; `d_call.spend`
  is not consumed. `Keep_B`'s fairness is `FairB`, not `IsFair`.
- **Step repertoire / projection direction**: §(d) — missing `StepBy` cases and
  `Step.wakes_up`; no `replay_step`/`replay_run` proved; `FramesMirror` not
  carried as an invariant. Until then the real Theorem 1 cannot be stated
  non-vacuously for running programs.

## (f) Copy edits, integrity, and failed/reverted attempts

Copy-only edits outside the two new modules:
- `logic\stack\src\Lib.antt`: added `pub mod Theorem1` and `pub mod Witness`.
- `logic\stack\src\Toy.antt`: visibility-only `pub` additions (no type/body change):
  top-level `ret0`, `frame`, `toy_w`, `K_toy`; inner `res_root`, `res_root_eq`,
  `node_tag`, `HasRes`, `HasResNoFaults`, `has_res_no_faults`, `ResMatch`, `ResCtx`,
  `LiveMatch` (the last three are needed by the scope checker because the public
  `has_res_no_faults` body mentions them).
- `Allow.antt`, `Check.antt`, `ResJudge.antt`, `StackMachine.antt` are byte-identical
  to the repo copies. All `.antt` files in the copy's `logic\stack\src` are LF-only,
  zero CR bytes, no BOM. No `axiom`/`postulate`/`opaque`/`sorry`/`admit` in
  `Witness.antt`/`Theorem1.antt`.

Failed/reverted attempts (all in the copy):
1. A PowerShell `Get-Content -Raw`/`Set-Content` edit read UTF-8 as ANSI and
   rewrote `Witness.antt` with a BOM and mojibake; the file was rewritten via the
   editor and the BOM stripped with `[IO.File]::WriteAllBytes`. Checker `Parse:
   byte-order mark (U+FEFF)` was the symptom; final files have no BOM.
2. `res_root`, `res_root_eq`, `node_tag` imported from `Toy`'s inner section need
   `T` explicit from outside (`res_root T r`, `node_tag T h`), as in the Term draft.
3. `subst` direction in `root_fault_step`/`root_calls_step`: needed `sym hthread`
   (source had `new_thread`, motive expected `st.thread`); record eta
   `record_eta = refl` supplies the `StackThread` source equality.
4. `faultStepB`/`faultFair`/`abortStepB`/`abortFair`: `faultState ... (suc t)`
   is stuck on variable `t`; clauses split into `zero`, `suc zero`, `suc (suc n)`.
5. `start_awake`/`start_thread_eq`: `_` placeholders in type annotations left
   metavariables undetermined; clauses now bind `{th = th} {world = world}` and
   annotate `running (th ∷ []) world`; `is_asleep` at the initial world computes
   to `false` (`any _ []`).
6. Dependent sigma with a proof component `(inv) × (hinv : RequiresToy inv) × ...`
   mis-projected because `×` is flat-projected (`.0`, `.1`, `.2`, ...) and
   `RequiresToy` is itself a product. Replaced with records `L3Witness`,
   `T1Conclusion`, `T1Guarantee`; product projections in `Keep_B` total clause use
   `kapp.3` and `tot.0..tot.4` (flat).
7. `L2Model`/`L3Model` universe annotations corrected to `Type 0`; `InToy` takes
   0 level arguments (`InToy p code`); added `std.Option` (`some`) and
   `d_choose`/`d_call` imports; qualified `StackState.halted` (vs
   `RattleMachine.Machine.halted`).

## (g) Exact final check

Command (180 s budget, 8 GiB max, no cache):

```powershell
Set-Location D:\rq1-work\draft-thm1
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 8GiB --no-cache -j 1 logic\stack\src
```

Exit code: 0. Exact output:

```text
logic\stack\src\Allow.antt: 2 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Check.antt: 81 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Lib.antt: 0 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt: 4 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\ResJudge.antt:10:26: warning: 13 names that this file's `use` lines bring in are used by nothing in it: `suc`, `zero`, `◌+◌` and 10 more: take them off those lines (`antt check logic\stack\src\ResJudge.antt` says where)
logic\stack\src\StackMachine.antt:8:29: warning: 15 names that this file's `use` lines bring in are used by nothing in it: `String`, `for_frame`, `for_scope` and 12 more: take them off those lines (`antt check logic\stack\src\StackMachine.antt` says where)
logic\stack\src\StackMachine.antt: 72 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Toy.antt:23:55: warning: 4 names that this file's `use` lines bring in are used by nothing in it: `is_asleep`, `Live`, `Bool` and 1 more: take them off those lines (`antt check logic\stack\src\Toy.antt` says where)
logic\stack\src\Toy.antt: 120 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Theorem1.antt:24:26: warning: 10 names that this file's `use` lines bring in are used by nothing in it: `suc`, `◌≤◌`, `◌+◌` and 7 more: take them off those lines (`antt check logic\stack\src\Theorem1.antt` says where)
logic\stack\src\Theorem1.antt: 13 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\src\Witness.antt:14:55: warning: 14 names that this file's `use` lines bring in are used by nothing in it: `◌-◌`, `Event`, `Outcome` and 11 more: take them off those lines (`antt check logic\stack\src\Witness.antt` says where)
logic\stack\src\Witness.antt: 57 declaration(s) admitted, 0 rejected, 0 with holes
logic\stack\antt-project.json: library `RattleStack`: 8 module(s), 349 declaration(s) admitted, 0 not, with 137 module(s) of its dependencies (137 elaborated); native code enabled (nat, char, string: "native-extensions" in the project file): it answered in the checks of 1362 kernel item(s) of this library or of what it reaches
logic\stack\antt-project.json: 1 library checked together: 8 module(s), 349 declaration(s) admitted, 0 not, in 7.36 s
```

Per-module admitted: Allow 2, Check 81, Lib 0, ResJudge 4, StackMachine 72,
Theorem1 13, Toy 120, Witness 57 (sum 349). Warnings are unused imports only.
