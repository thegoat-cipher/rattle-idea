# M1 toy library — `RattleStack` (AnTT)

Status: **partial M1 kill-gate artifact; M1 is not green.** This directory holds the AnTT
toy library that typechecks under the Rattle tree at commit `3237c14` (2026-12-20). It is a
new library only: nothing under `logic/semantics`, `logic/triples`, `logic/guarantees` or
`logic/sep` is edited, and no `axiom` or trusted primitive is added. Definitions are
toy/proposed; see [`../m1-status.md`](../m1-status.md) for item-by-item kill-gate status and
[`../STACK-BOUNDED.md`](../STACK-BOUNDED.md) for the checked-versus-assumed manifest.

## Contents

The layout mirrors Rattle's `rattle/logic/stack/`:

| Path | Content (toy/proposed M1 vocabulary) |
|---|---|
| `rattle/logic/stack/antt-project.json` | `RattleStack` project file; mounts `../assertions`, `../semantics/...`, `../triples`, `../../antt/...` |
| `rattle/logic/stack/src/Lib.antt` | re-exports `Allow`, `Check`, `ResJudge`, `StackMachine`, `Toy` |
| `rattle/logic/stack/src/StackMachine.antt` | `ActiveFrame`, `frame_sum`, `StackThread` (`thread`, `frames`, `used`), `used_eq`, `stack_new`, `StackState` (`live`, `halted`, `stack_fault`), `StackStep` (`chooses`, `reserves`, `calls`, `calls_fault`, `returns`, `halts`, `table_exhausts`; each with an `awake : is_asleep world 0 ≡ false` premise), `erase`, option-injectivity helpers (`some_is`, `none_is`, `some_inj`, `no_none_some`), `transport`, and the proved `project_step`; also `StepB` (`actual`/`stutter`), `IsMove`, `RunB`, `Live`, `FairB`, `Starts_B`, `Runs_B`, `NoStackFault`, `NoStackAbort`, `Ends`, `RequiresToy`, `Keep_B`; projection layer `erased_some`, `erased_same`, `ErasedAt`, `stepB_erased` (actual clause via `project_step`, stutter clause via `Step.pauses` transported across `erased_same`), `ErasedRun {state, step}`, and the proved `project_run` / `project_run_of_runs : ... → NoStackFault r → ErasedRun p` (local `Step`-run shape only; no fairness/goal transfer into `Keep_B` or `RattleMachine.Fairness.Run`) |
| `rattle/logic/stack/src/Allow.antt` | `Allow T n = variable T 0 whole n`, section-parameterized over `{R : Resources}` and `(T : Table ℕ)`; `allow_spend : w ≤ m → Allow T m ⊢ upd (Allow T (m - w))` built from `change`; no restore entailment |
| `rattle/logic/stack/src/ResJudge.antt` | `CodeTable = (g : FunctionId) → List Value → Tree (Op ⊕ Call) Value`; `Res w code g n t` with `d_ret`, `d_reserve`, `d_choose`, `d_call` (`le : w callee.id ≤ n`, explicit `spend`, inline `callee_ok`, `then_ok`); `ResRow` (`need : ℕ`, `body : (n) → need ≤ n → Res ...`); `ResProof` (`args`, `row0`, `entry_le`, `entry_need`) |
| `rattle/logic/stack/src/Toy.antt` | weight table `toy_w` (0 main 64, 1 f 32, 2 loop 48, 3 rec 32, 4 g1 40, 5 g2 24, others 0), `K_toy`, code tables `codeP0`–`codeP3`, explicit trees and derivations; proved thresholds `P0 : 96 ≤ B`, `P1 : 112 ≤ B`, `P2 : x < 256 → 64 + (x + 1) * 32 ≤ B`, `P3 : 104 ≤ B`; `rec_need`, `rec_need_eq : rec_need x ≡ 32 * x`, `rec_body`, `rec_row`, `rowP2`, `p3_branch_res`, `rowP3`; tree-root observation helpers `res_root`, `res_root_eq`, `node_tag`, `reserve_child`, `call_obs_id`; inversion helpers `Res_at_reserve`, `Res_at_call`, `Res_at_call_full`, `arity_tag`, `choose_zero_child`, `Res_at_choose_zero`; threshold-necessity theorems `P0_need : ... → 32 ≤ n`, `P0_threshold : ResProof ... B → 96 ≤ B`, `P1_need`/`P1_threshold` (48 / 112), `P3_need`/`P3_threshold` (40 / 104); P2 necessities `P2_need : ... → 32 * x ≤ n` and conditional `P2_threshold_args : ... → p.args ≡ [ Value.int u8 (pos x) ] → 64 + (x + 1) * 32 ≤ B`; **an unconditional `P2_threshold` over arbitrary `ResProof.args` is a `[check]`/design limitation** (`ResProof.args` is arbitrary and `codeP2 0 args` always starts with `call_tree 3 args`) |
| `rattle/logic/stack/src/Check.antt` | `Instr` (`nop`, `push`, `pop`, `sub`, `add`, `touch`, `call_direct`, `call_indirect`, `jmp`, `jcc`, `ret`), `Cert` (`φ`, `δ`, `probes`, `targets`), `In`, `TouchSeq`, `GapsOK`, `Avoids`/`AvoidsOne`, `ProbeWitness`, `ProbeOK`, `StepOK`, `FrameOK`, `Valid`; proved `N1_rejected`, `target_closure`, `not_in_5_4`, `drop_rejected`, `jump_probe_rejected_d`, `jump_probe_rejected` (at `ProbeWitness` level), and Valid-level branch-jump rejection `jump_valid_rejected : Valid codeJump [] cert → cert.δ 6 2 ≡ some d → ⊥`, `jump_valid_rejected_all : Valid codeJump [] cert → ⊥`; positive probed-`sub` fixture `fixtDelta`, `fixtProbes`, `fixtCert`, `codePosFixt` (`[ touch 4096, sub 8192, add 8192, ret ]`), `FixtCheck`, `fixt_probe_witness`, `fixtCheck4`/`3`/`2`/`1`, `fixtCheck`, `fixtValid : Valid codePosFixt [] fixtCert`; toy L2 machine `ToyCaller`, `ToyState` (`toy_live`/`toy_fault`), `ToyLive`/`ToyFaulted`, `toy_fn`/`toy_pc`/`toy_depth`/`toy_used`, `caller_of`, `ToyStep` (14 constructors), `ToyMove` (`toy_move`/`toy_stop`), `ToyRun`, `toy_start`, `resolves_at`, `NoCallFault`, `CallerGood`/`CallersGood`/`StateGood`; proof chain `good_init`, `step_good`, `good_step`, `good_at`, `step_at`, `offset_le`, `live_not_fault`, `state_delta`, `state_used`, `move_depth`, `valid_depth`, `valid_used`, `step_targets`, `move_targets`, `valid_targets`, **`valid_sound`** (live-state `δ`/depth bound, `used ≤ B`, indirect-target containment for every `ToyRun`) |

Not in this directory yet: a stored N2/below-threshold negative fixture (the ad hoc probe is
recorded in [`../m1-status.md`](../m1-status.md)), an unconditional `P2_threshold` over
arbitrary `ResProof.args` (a `ResProof.args` design limitation; only `P2_need` and
conditional `P2_threshold_args` are proved), `has_res`, `InToy`/concrete toy `Program`, and the
restricted Theorem 1 statement. `Keep_B` is defined in `StackMachine.antt` but nothing yet
derives it from `ResProof`; `valid_sound` does not yet connect to `Keep_B`; `project_run`
produces a local `ErasedRun` (state/step shape) with no fairness or goal transfer into
`Keep_B`/`RattleMachine.Fairness.Run`.

## Dropping into a Rattle tree

Copy the `rattle/` subtree of this directory into a Rattle checkout at commit `3237c14`:

```text
copy m1\rattle\logic\stack  ->  <rattle>\logic\stack
```

so the sibling mount paths in `antt-project.json` (`../assertions`, `../semantics/denotation`,
`../semantics/machine`, `../../antt/port/collections`, ...) resolve. Do not merge anything
into `logic/semantics` or `logic/triples`. Keep every `.antt` file LF: CRLF is rejected by
AnTT. The copied files are byte-identical to the verified library (LF, no CR bytes).

## Check

Fresh no-cache check on the build machine (exit 0):

```powershell
Set-Location D:\rq1-work\rattle-src\rattle
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 --memory-limit 32GiB --no-cache -j 1 logic\stack\src
```

Expected output summary:

```text
RattleStack: 6 modules, 180 declarations admitted, 0 rejected, 0 holes; 137 dependency modules elaborated
```

Per-module admitted declarations: `Allow` 2, `Check` 80, `Lib` 0, `ResJudge` 4,
`StackMachine` 33, `Toy` 61.

Cached run on the same machine (after the cache exists):

```powershell
$env:ANTT_CACHE_DIR = "D:\rq1-work\antt-cache2"
D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 -j 1 logic\stack\src
```

Substitute the AnTT binary path for your checkout. `--arena-nodes 33554432` and
`--memory-limit 32GiB` are machine workarounds, not properties of the library.
`--arena-nodes 16777216` worked on an earlier check but intermittently failed to open a
session on this machine during the fresh check, so use `33554432`.

## Environment note

- AnTT source was extracted from the `antt/` directory of Rattle @ `3237c14`'s git store.
  The `antt` binary was built with stable Rust 1.100.1 on Windows GNU with local source
  patches for Windows (e.g. `mmap` → `VirtualAlloc`). The build tree, patches and binary are
  environment-only and are not part of this repository.
- AnTT requires LF line endings; CRLF `.antt` files are rejected. The files under
  `m1/rattle/logic/stack/` preserve the verified bytes and LF.
- The default AnTT arena size failed on this machine, so checks pass
  `--arena-nodes 33554432` (earlier checks used `--arena-nodes 16777216`, which intermittently
  failed to open a session on this machine); a fresh no-cache full check also needs
  `--memory-limit 32GiB`. Cached checks use `--arena-nodes 33554432 -j 1` with `ANTT_CACHE_DIR`.
- Everything under `logic/stack/src` is toy/proposed M1 vocabulary for the kill-gate, not
  the final RQ1 stack logic, checker, or runtime. Remaining obligations and `[check]` items
  are listed in [`../m1-status.md`](../m1-status.md).
