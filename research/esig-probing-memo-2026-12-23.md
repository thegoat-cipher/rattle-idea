# `E_sig` and stack-probing design memo — RQ1

**Status:** design memo, 2026-12-23. Document only; no repository code changed. This file settles the
`E_sig` accounting and the revised `L2.probe` design against the corrected runtime facts
(`runtime-notes.md`, `research/rattle-source-verification-2026-12-22.md` D3/D15,
`research/certificate-checker-design-2026-12-23.md` P1/P2/P3). Nothing here is a proof;
`[unverified]` marks numbers or assumptions not checked against a primary source or host, `[check]`
marks an open obligation. Paths without a prefix are in the Rattle checkout at `3237c14` with the
`rattle/` prefix stripped.

**External source read date:** 2026-12-23, Linux `torvalds/linux` master (pin to `v6.18` in the
artifact as `[check]`). Primary sources are listed in §6.

---

## 0. Notation and the two corrected facts

```text
L        = probed lowest stack page = rbp - round_down(r12)     (launch::probe, launch.rt:185-190)
C        = rbx after claim_stack     = L + 4096                 (r13 on success; launch.rt:190, :173)
reserve  = 4112 (verified Starter::Linux; Reserve.antt / reserve.rt:12; hosted may be larger)
r15      = C + reserve                (thread.rt:153-154)
S0       = rsp at the handshake point, after claim_stack and before run_main's emitted code
S_main   = rsp at verified main entry = S0 - 8                  (main_thunk.rt:37-44; see §4.2)
ENTRY_BYTES = 16  (Call main return slot 8 + thunk Sub rsp,8 scratch 8; peak entry scratch)
ENTRY_MAX   = peak entry/scratch excursion below S0 before verified main (16 plus startup items)
E_rt^A   = above-r15 runtime/entry overhead counted from S0 (>= 16; ENTRY_BYTES + X_rt)
E_sig    = worst-case user-stack bytes written/used by signal delivery + handler (0 if none)
B_root   = compiled budget for verified main's active call chain (runtime theorem-side budget)
```

Two source facts drive this memo:

1. **The probe maps the whole claimed span, not one page.** `claim_stack` probes at `L` with
   `rt_sigprocmask(how=3, set=L, oldset=0, sigsetsize=8)`; the kernel's `copy_from_user` faults the
   lowest page and `expand_downwards` grows the stack VMA to `L` (the model's `extendStack` gains
   the whole gap, `X86User/Linux/Mm/Stack.antt:108-113`). On success every page of `[L, top]`,
   including `[r15, entry_rsp]` and the reserve below `r15`, is inside the stack VMA. The earlier
   "page-touch gap skip" concern inside the claimed span is therefore **not** a residual.
2. **A signal frame is written by the kernel on the interrupted thread's current stack below
   `rsp`, not on the kernel stack.** This is the only asynchronous consumer of user stack outside
   the certified call chain. Its exact size is `E_sig` (§1).

---

## 1. `E_sig` accounting

### 1.1 x86-64 Linux signal-frame layout (primary source)

For a 64-bit (not ia32/x32) signal delivery, `get_sigframe()` in
`arch/x86/kernel/signal.c` does, in order:

1. `sp = regs->sp; if (!ia32_frame) sp -= 128;` — **128-byte red-zone gap** below the interrupted
   `rsp` is subtracted even if the code never used the red zone. (`signal.c:get_sigframe`;
   x86-64 psABI §3.2.2/§3.2.3 defines the 128-byte red zone below `%rsp`.)
2. Optional `SA_ONSTACK`: if `sas_ss_flags(sp)==0`, `sp = sas_ss_sp + sas_ss_size` and
   `entering_altstack=true` (switch to alternate stack; §1.5 excludes this).
3. `sp = fpu__alloc_mathframe(sp, ia32_frame=0, &buf_fx, &math_size)` in
   `arch/x86/kernel/fpu/signal.c`:
   - `frame_size = xstate_sigframe_size(fpstate)` = `fpstate->user_size` (+ `FP_XSTATE_MAGIC2_SIZE
     = 4` if `use_xsave()`);
   - `buf_fx = round_down(sp - frame_size, 64)`; so the xstate area starts 64-byte aligned and
     accounts for up to **63 bytes** of alignment padding;
   - `*fpstate = buf_fx`.
4. `sp -= frame_size_struct` where `frame_size_struct = sizeof(struct rt_sigframe) = 440` (verified
   by glibc's `sysdeps/unix/sysv/linux/x86/dl-minsigstacksize.h`: "`sizeof(struct rt_sigframe)` +
   8-byte return address" = `440 + 8`; our field count below agrees).
5. `sp = round_down(sp, 16) - 8` (`FRAME_ALIGNMENT = 16` in `signal.c`). The `-8` makes the handler
   entry `rsp ≡ 8 (mod 16)`, matching the psABI post-`call` convention and leaving the return slot
   (restorer address) at `[rsp]`.
6. `x64_setup_rt_frame` writes: `frame->pretcode` (restorer address at `[frame]`), `ucontext`
   (`uc_flags`, `uc_link`, `uc_stack`, `uc_mcontext = sigcontext_64`), `uc_sigmask`, and
   `siginfo` if `SA_SIGINFO`; `regs->sp = frame`, `regs->ip = sa_handler`,
   `regs->di = sig`, `regs->si = &frame->info`, `regs->dx = &frame->uc`. `copy_fpstate_to_sigframe`
   writes the xstate area at `buf_fx` (including the 4-byte `FP_XSTATE_MAGIC2` trailer).
   (`arch/x86/kernel/signal_64.c: x64_setup_rt_frame`; `arch/x86/kernel/fpu/signal.c`.)

**Runtime frame composition in bytes (x86-64):**

| Part | Bytes | Source / derivation |
|---|---:|---|
| `struct rt_sigframe`: `pretcode` | 8 | `arch/x86/include/asm/sigframe.h` |
| `struct ucontext`: `uc_flags` (8) + `uc_link` (8) + `stack_t` (24: sp 8, flags 4+pad 4, size 8) + `sigcontext_64` (256) + `sigset_t` (8) | 304 | `include/uapi/asm-generic/ucontext.h`; `uapi/asm/sigcontext.h` (`sigcontext_64` is 17×8 + flags/err/trapno/oldmask/cr2/fpstate + `reserved1[8]` = 256) |
| `siginfo_t info` | 128 | `signal_64.c` `static_assert(sizeof(siginfo_t)==128)`; present in `rt_sigframe` even without `SA_SIGINFO` |
| **`sizeof(struct rt_sigframe)`** | **440** | 8 + 304 + 128; confirmed by glibc `dl-minsigstacksize.h` |
| xstate area (`P = fpstate->user_size`) | `P` | `_fpstate_64` legacy 512 + XSAVE header 64 + enabled extended states; §1.2 |
| XSAVE magic2 trailer (`M`) | 4 if `use_xsave()`, else 0 | `FP_XSTATE_MAGIC2_SIZE = sizeof(FP_XSTATE_MAGIC2)`; `fpu/signal.c:xstate_sigframe_size` |
| 64-byte xstate alignment | 0..63 | `fpu__alloc_mathframe`: `round_down(sp - frame_size, 64)` |
| 16-byte frame alignment + `-8` | 16 for `F=440` and 64-aligned `buf_fx`; ≤23 generically | `signal.c:get_sigframe`; derivation below |
| red-zone gap | 128 | `signal.c:get_sigframe`; psABI 128-byte red zone |

**Exact frame-start derivation for current kernel (x86-64 path):**

```text
sp1      = S - 128
buf_fx   = round_down(sp1 - (P + M), 64)
pad64    = (sp1 - (P + M)) - buf_fx          in [0, 63]
sp2      = buf_fx - 440
frame    = round_down(sp2, 16) - 8
```

Because `buf_fx` is 64-aligned (hence 0 mod 16) and `440 ≡ 8 (mod 16)`, `sp2 ≡ 8 (mod 16)`,
`round_down(sp2,16) = sp2 - 8`, and `frame = buf_fx - 456`. Hence

```text
D_kernel(S,P,M) = S - frame = 128 + pad64 + (P + M) + 456
D_kernel_max    = 128 + 63 + (P + M) + 456 = P + M + 647        (M=4 -> P + 651)
```

This is the **maximum depth below the interrupted `rsp` occupied by the kernel-written
signal frame (red-zone gap + frame + fpstate + alignment)**. It excludes the handler body; the
handler executes with entry `rsp = frame`, i.e. `D_kernel` below the interrupted `rsp`.

### 1.2 XSAVE user area sizes (`P`)

Linux does not hard-code the extended sizes; `arch/x86/kernel/fpu/xstate.c` reads
`CPUID.(EAX=0DH,ECX=0).EBX` (`get_xsave_size_user`) and component offsets/sizes from `CPUID 0DH`,
stores them in `xstate_offsets[]`/`xstate_sizes[]`, and `fpu_user_cfg.default_size =
xstate_calculate_size(default_features,false)`. `fpstate->user_size` starts at
`fpu_user_cfg.default_size` (`arch/x86/kernel/fpu/core.c`), and `default_features` excludes only
dynamic features (`XFEATURE_MASK_USER_DYNAMIC = XTILE_DATA`) and guest-supervisor states
(`xstate.h: host_default_mask`). Up to AVX-512 and PKRU are enabled automatically when the CPU
supports them (`Documentation/arch/x86/xstate.rst`).

Standard uncompacted CPUID layout (verify on target host with `CPUID 0DH`; exact offsets/sizes
are **`[unverified]` here except as standard SDM/QEMU/Bochs table values**, and Linux reads them
from CPUID rather than hard-coding):

| State | Offset | Size | Cumulative end (`P`) |
|---|---:|---:|---:|
| FXSAVE legacy (FP + SSE) | 0 | 512 | 512 |
| XSAVE header | 512 | 64 | 576 |
| YMM (AVX) | 576 | 256 | 832 |
| AVX-512 opmask `k0..k7` | 1088 | 64 | 1152 |
| AVX-512 `ZMM_Hi256` | 1152 | 512 | 1664 |
| AVX-512 `Hi16_ZMM` | 1664 | 1024 | 2688 |
| PKRU | 2688 | 8 | 2696 |
| AMX `XTILE_CFG` / `XTILE_DATA` (dynamic) | — / — | 64 / large | not automatic; `ARCH_REQ_XCOMP_PERM` |
| CET user / APX / LBR | later | — | host/kernel dependent; out of the model unless enabled |

**Caveats that matter for `E_sig`:**

- `uses_avx512` is **not** a sufficient description of `P`. If the host/kernel enables PKRU,
  `P` reaches 2696 even when no AVX-512 state component is enabled (fixed uncompacted offsets;
  kernel default includes PKRU when `OSPKE` is supported) `[unverified: derive with CPUID on
  target host]`. Other default-enabled states (e.g. CET user) or dynamically enabled AMX/CET/APX
  states change `P` further. AMX `XTILE_DATA` and other dynamic states require
  `arch_prctl(ARCH_REQ_XCOMP_PERM)` and are checked against sigaltstack size by the kernel
  (`xstate.rst`); this memo excludes them from the verified fragment.
- Safer runtime source of truth: the kernel publishes `AT_MINSIGSTKSZ` in the auxiliary vector
  (`get_sigframe_size()` / `init_sigframe_size`, kernel commit `1c33bb0`, `x86/elf` auxv), and
  glibc's `dl-minsigstacksize.h` uses `440 + 8` plus the xstate size. A future runtime can read
  `AT_MINSIGSTKSZ` (`record_clock` already walks auxv) instead of trusting a static table
  `[check]`/runtime change. Note `get_sigframe_size()` uses `MAX_FRAME_SIGINFO_UCTXT_SIZE`, which
  is the larger ia32 frame when `CONFIG_IA32_EMULATION` is enabled, so it is conservative.

**Numeric examples (illustrative; P values are `[unverified]` until CPUID-checked):**

| Host configuration | `P` | `M` | `D_kernel_max = P+M+647` |
|---|---:|---:|---:|
| Legacy FXSAVE (no XSAVE) | 512 | 0 | 1159 |
| XSAVE FP/SSE only | 576? (see note) | 4 | 1227 |
| XSAVE + YMM (AVX2 baseline, no PKRU) | 832 | 4 | **1483** |
| XSAVE + AVX-512, no PKRU | 2688 | 4 | **3339** |
| XSAVE + AVX-512 + PKRU (typical AVX-512 host) | 2696 | 4 | **3347** |
| PKRU enabled without AVX-512 bits | 2696? | 4 | 3347? (verify) |
| Dynamic AMX / CET / APX enabled | >2696 | 4 | not covered; use `AT_MINSIGSTKSZ` or reject |

(Note: if XSAVE is used but only FP+SSE bits are enabled, `xstate_calculate_size` returns
`sizeof(struct xregs_state) = 576`; the exact value is `[check]`. The `P=832` baseline assumes
AVX2/YMM is enabled, which is required by x86-64-v3; if the OS has XSAVE but not YMM, the larger
XSAVE header/area applies. The "PKRU without AVX-512" row is the fixed-offset consequence above
and is labelled `[unverified]`.)

### 1.3 Handler body and `E_sig` formula

A handler entered at `frame` is ordinary user code as far as its stack is concerned; the kernel
sets `rsp = frame`, `rip = handler`, `[rsp] = restorer`. The handler's own prologue/epilogue and
all calls it makes use stack below `frame` exactly as a function called at that `rsp`.

Let:

- `D_kernel^max = P + M + 647` (above, per delivery, one kernel-written frame + red-zone gap);
- `H_h` = worst-case stack bytes consumed below handler entry by a subscribed handler `h` and its
  callees (if `h` is a certified MIR function, use its certified active-chain sum: `φ(h)` plus
  callees; counting the return slot is conservative by ≤8 bytes);
- `N_max` = maximum number of nested deliveries that can be active simultaneously on a thread
  while handlers run.

Then

```text
E_sig = 0                                  if no signal has a user handler (SIG_IGN/default only)
E_sig = N_max * (D_kernel_max + H_max)    if handlers are permitted
```

with:

- **`E_sig = 0` case (recommended default for M1).** `SIGPIPE` is set to `SIG_IGN` by
  `ignore_broken_pipes` (`thread.rt:167-177`); default actions are ignore/terminate/stop, none of
  which writes a user frame. Fatal default signals (`is_fatal`/core-dumping signals) terminate as
  killed runs (E19); stop/continue write no user stack; `SIGKILL`/`SIGSTOP` cannot be caught
  (`signal(7)`). Thus no user-stack frame is written and no handler body runs.
- **Single delivery (`N_max = 1`).** E.g. one subscribed handler whose `sa_mask` blocks **all**
  catchable signals and `SA_NODEFER` is clear, and whose code does not unblock signals or change
  masks. `E_sig = D_kernel_max + H_max`. Note that the kernel blocks the delivered signal itself
  during its handler unless `SA_NODEFER` (`signal(7)`, "Execution of signal handlers" step 1.4).
- **No full-mask policy (`N_max > 1`).** Standard signals block their own number during the
  handler (unless `SA_NODEFER`), so the same signal does not nest; distinct unblocked catchable
  signals can nest. With default `sa_mask` only the delivered signal is blocked, so
  `N_max ≤` number of distinct subscribed catchable signals (≤62; `signal(7)` lists standard and
  RT signals; SIGKILL/SIGSTOP uncatchable) **provided handlers do not alter the mask or use
  `SA_NODEFER`**. Real-time signals queue subject to `RLIMIT_SIGPENDING`; while a given RT
  signal's handler runs, that signal number is blocked, so queued instances wait, but they can
  cause repeated sequential deliveries (same `E_sig` per delivery, not nesting) and can interleave
  with other signals.
- **`SA_NODEFER` / unbounded nesting.** If the same signal is allowed to interrupt its own
  handler (`SA_NODEFER`), or handler code unblocks signals, nesting depth is limited only by the
  user stack: no finite `E_sig` exists unless code is constrained. `signal(7)` explicitly: "The
  depth to which nested signal handlers may be invoked is thus limited only by the user-space
  stack (and sensible software design!)." A recursive signal handler eventually tries to write a
  frame below mapped stack and is killed/faults. **Do not set `SA_NODEFER` in an accepted
  profile; reject it rather than reserve an unbounded multiple.**
- **Synchronous vs asynchronous signals.** Synchronous signals (`SIGSEGV`, `SIGBUS`, `SIGFPE`,
  `SIGILL`, `SIGTRAP`; `signal(7)` "BUGS") are generated by the thread's own faulting instruction
  and delivered on return to user mode; if a handler returns, the faulting instruction retries
  (unless handler modified context). In the verified fragment a hardware fault is already outside
  the theorem (`faulted = ⊥`, `MayEndAs _ faulted _ = Lift ⊥`), and the runtime's intentional
  traps (`_overflow = [0xcc,0x0f,0x0b]` → SIGTRAP; `_panic = ud2` → SIGILL) are termination
  paths. A user handler for SIGTRAP/SIGILL can intercept `_overflow`/`_panic`; worse,
  `_overflow` is entered after a failed `r15` check when `rsp` may already be **below `r15`**, so
  a handler frame there can fall outside the reserve. **Consequence: subscribe no synchronous
  signal handlers in the accepted regime; especially reject SIGTRAP/SIGILL.** Asynchronous
  signals (`kill`, timers, devices) can arrive at any instruction, including the move-first window
  and entry preamble; they are covered only by `E_sig` when the handshake reserves it.
- **Handler code may call functions.** `H_h` must cover the handler's entire active chain to the
  same standard as `B_root` (certified `φ` sum with a bounded budget), not just its own frame.
  If the handler is not in the certified image, no finite `H_h` is proved; exclude it.

### 1.4 Recommended conservative policy

1. **M1/paper default: no subscribed user handlers.** `E_sig = 0`. The accepted signal regime is
   dispositions ∈ {default, `SIG_IGN`}, with runtime allowed `SIG_IGN` on `SIGPIPE`; no
   `rt_sigaction` handler installation by the program; no `sigaltstack`. This makes the move-first
   window (when `E_sig=0`) harmless because no kernel-written frame exists, and avoids the
   `SA_NODEFER`/nesting/altstack/trap-handler holes. State this in ledger E11, E19 and the
   manifest (`signal_profile: "no_user_handlers"`, `E_sig: 0`).
2. **Optional single-level handler profile (future, `[check]`)**: if the paper wants one handler
   level, require (a) `H_h` certified for every handler in the image; (b) `sa_mask` blocks all
   catchable signals, `SA_NODEFER` clear, handlers/callees never call `rt_sigprocmask`/`sigprocmask`
   to unblock; (c) no `SA_ONSTACK`/`sigaltstack`; (d) no synchronous-signal handlers
   (SIGSEGV/SIGBUS/SIGFPE/SIGILL/SIGTRAP); (e) `E_sig = D_kernel_max + H_max`, with `D_kernel_max`
   derived from the actual host xstate configuration or `AT_MINSIGSTKSZ` (conservatively use
   AVX-512+PKRU 3347 if the host may have it; baseline AVX2 1483 if not; `[unverified]` numeric
   table). Check `E_sig + B_root + E_rt` in checked `ℕ`/`u64` and enforce `E_sig + W_max ≤ reserve`
   only as a redundant fallback if the per-PC invariant is weakened (§3).
3. **Never** accept `SA_ONSTACK`/`sigaltstack` in the current model: alternate stacks are separate
   mappings, not grown by `claim_stack`, not in `reserve`, and not covered by `E_sig` (the kernel
   returns `-ENOMEM` if a requested altstack is smaller than the real frame size when strict
   checking applies, and altstack overflow returns `-1`/SIGSEGV; `signal.c:sigaltstack_size_valid`,
   `sigaltstack(2)`). `sigaltstack(2)` has `SS_AUTODISARM`/`SS_ONSTACK`/`SS_DISABLE`, Linux does
   not grow the altstack, and a handler can switch stacks; all out of scope. Reject `SA_ONSTACK`
   flags and `sigaltstack` calls in the ledger (see `proof-obligations.md` E11; reviewer R3-11).
4. **Handler stack overflow is unchecked in the base model.** `CLAIM.md` L12 (line 261) explicitly
   says handler stacks are not checked strictly; `E_sig` is the new premise filling that gap.

### 1.5 `L2.sig` lemma statement (proposed)

```text
L2.sig:
  Under the signal regime (no SA_ONSTACK; accepted handlers as in §1.4; no SA_NODEFER; E_sig as
  defined; unsubscribed signals are ignored/default/killed per is_fatal), for every delivery to a
  thread at a reachable certified point with rsp = r0:
    (i)  kernel writes at most D_kernel_max bytes below r0 and leaves handler rsp = r0 - D_kernel;
    (ii) handler + callees use at most H_max below that frame;
    (iii) the lowest address touched is >= r0 - (D_kernel_max + H_max) per delivery;
    (iv) if r0 >= r15 + E_sig (per delivery count N_max) then every signal write and handler
         access lies >= r15 and inside the mapped claimed VMA [L, top].
  For the default regime (no user handlers) E_sig = 0 and no user-frame write occurs; only
  killed-run (SIGKILL/default-fatal) and no-frame dispositions remain.
```

`L2.sig` also carries the **child-unmap/no-handler** obligation: `thread.rt:314-338` `end_child`
unmaps the child stack and exits relying on "No signal has a handler" (lines 314-315). Under the
default no-handler regime this is sound (no frame write; fatal signals kill without user frame);
under a handler regime the child must block/ignore all handlers before unmapping, or the window is
a residual (and `spawn` is excluded by E25 anyway; see §2.3).

---

## 2. Probe semantics reinterpreted

### 2.1 What `claim_stack` actually proves

`launch.rt:178-201` (probe) in register order:

```text
rsi = round_down(r12)            ; lowest address asked for
rbx = rbp - rsi                  ; address of that page relative to stack top rbp
rsi = rbx                        ; probe address L
rbx = rbx + 4096                 ; C := L + 4096 (r13 on success, launch.rt:173)
rcx = rbx + reserve + 16
if rcx > rsp -> failed           ; require S0 >= C + reserve + 16 = r15 + 16
rdi = 3 (NO_SUCH_OPERATION); rdx = 0; r10 = 8
rt_sigprocmask(how=3, set=rsi=L, oldset=0, sigsetsize=8)
on return: if rax == -EINVAL -> claimed (r13 = rbx); else halve r12 and retry
```

Kernel side (`kernel/signal.c: SYSCALL_DEFINE4(rt_sigprocmask)`): first checks `sigsetsize ==
sizeof(sigset_t)` (8), then if `nset != NULL` does `copy_from_user(&new_set, nset, 8)`. The copy
from `L` faults; the fault path expands the stack VMA (`expand_downwards`) if the address is within
`RLIMIT_STACK` and allowed by `stack_guard_gap`; after the copy succeeds, `sigprocmask(how=3,...)`
returns `-EINVAL` because `how=3` is invalid. `copy_from_user` failure returns `-EFAULT`, which the
runtime does not treat as claimed. (Ordering `copy_from_user` before `how` validation is an
undocumented kernel implementation detail; this is the `ProbeContract` assumption R3-04 `[check]`.)

Because `expand_downwards` sets the VMA start to `L` (rounded to page), after a successful probe
**all pages in `[L, top]` are in the stack VMA**, not just one page. `L = C - 4096`; `r15 =
C + reserve = L + 4096 + 4112 = L + 8208`. The map covers at least 8208 bytes below `r15`
(`[L, r15)`), in addition to `[r15, S0]`. No later access inside `[L, top]` triggers another
stack expansion, so `stack_guard_gap` is not consulted for accesses inside the claimed span.

### 2.2 Does codegen need page-spaced touches before large `sub rsp`?

**No — not for the claimed span, under the corrected design.** A `sub rsp, imm` or `lea rsp,
[rsp-disp]` only moves `rsp`; the first access after it is what would fault. Since `claim_stack`
probed `L` and the handshake guarantees `S0 - r15 >= B_root + E_rt^A + E_sig`, certified code with
active-chain stack budget ≤ `B_root` never takes `rsp` below `r15` (indeed below `r15 + E_sig`; §3),
so every access is inside `[L, top]`, a mapped VMA. Page-spaced touches before a large frame
descent (`sub rsp, N; write [rsp]`) are **not required**; requiring them literally would reject
the current normal prologue `prologue.rt:87-90`, `storage.rt:181-188`, `prologue.rt:288-291`,
`pools.rt:287-289` (source verification D3). Page-probing is at best an optional defence-in-depth
policy if the runtime claim (`claim_stack`) is removed, and then every frame > 4096 (including
dynamic sites) must emit probes — a backend change, not a current requirement.

**The runtime check `cmp rsp, r15` is not what supplies `E_sig` slack.** It only ensures user code
does not run below `r15`; the extra `E_sig` room above `r15` comes from the handshake
`S0 - r15 >= B_root + E_rt^A + E_sig` plus the certificate theorem `depth ≤ Σφ ≤ B_root`. A
program that only passes the `r15` check but has no certificate could sit at `rsp = r15` and a
signal frame would descend into `reserve` or below it.

### 2.3 Residual-risk classification

Let `in-span` = `[r15, S0]` (mapped, budgeted, evidence above); `below r15` = `[L, r15)` (`reserve`
+ probed page, mapped but outside `B_root`); `residual` = needs an assumption/code change outside
the two.

| Site / mechanism | Where | Classification | Reason / required condition |
|---|---|---|---|
| Normal prologue / fixed frame / `sub rsp, imm` / large local `[u8; N]` | `rsp` within `[r15+E_sig, entry_rsp]` | **in-span (covered)** | `claim_stack` mapped `L..top`; certificate bounds depth ≤ `φ ≤ B_root`; no page probes needed. Checker P1 must enforce `hi(pc) ≤ φ`. |
| Test-first dynamic lowering (`LowerStack`: `cmp r, r15; mov rsp,r`; `storage.rt:181-188`, `prologue.rt:288-291`, `pools.rt:287-289`) | rsp moves only after check | **in-span if `DynEntry` bounds amount**, otherwise `residual` | No move-before-check window; but checker needs a `DynEntry` (`max_delta`) to know final depth ≤ φ. `H_dynstack`/dynamic sites outside M2-first fragment. If max_delta uncertified → residual. |
| Move-first `MakeRoom` (`call.rt:202-204`, `Call.antt:42-48`): `Lea rsp,[rsp-16(count-3)]; CheckStack` | post-`Lea` pre-`Cmp` state | **in-span (covered) under per-PC P1 + handshake E_sig**; otherwise `residual` (window) | `count` is a compile-time constant; `V` sees the `Lea` and its post-state at the `Cmp` PC. If accepted, `depth ≤ φ` at that PC, so with `Σφ ≤ B` and handshake `rsp ≥ r15 + E_sig` (assuming main entry anchor, §4) even before the check; a signal frame/handler ≤ `E_sig` stays ≥ `r15`. The source verification D3 "window s ≤ reserve" matters only for a weaker invariant that ignores pre-check states, or for runtime/check-only protection with no certificate. See §3.2 P2. |
| Move-first thunk `OpenFrame` (`thunks.rt:250-252`, `Prologue.antt:149-155`): `Lea rsp,bottom; Cmp rsp,r15` | post-`Lea` pre-`Cmp` state | **in-span (covered) under per-PC P1 + handshake E_sig**; otherwise `residual` | Same as `MakeRoom`; `fixed_size = 80 + 32*nparams` is static and must be in `φ(thunk)`. If the thunk is not in the certified function map, it is an uncertified residual and must be covered separately by `E_rt`. `StoreWord [rsp-8]` before lowering is an access at depth ≤φ and covered by P1. |
| Kernel stack expansion / `stack_guard_gap` at probe | expansion only at `claim_stack` | **environment residual (E5/E20)**, not in-span | `expand_downwards` enforces `stack_guard_gap` (default 256 pages, `mm/vma.c` / `stack_guard_gap` sysctl) against adjacent mappings. If refused, probe returns `-EFAULT`, runtime halves; if a pre-existing **readable** mapping (e.g. `MAP_FIXED`) sits at `L`, `copy_from_user` succeeds without growing the stack → false claim (`-EINVAL` from invalid `how`), and later accesses in `[r15, ...]` can hit a guard page. Exclude pre-existing mappings/`MAP_FIXED` below the stack and unexpected `vm.legacy_va_layout`/`ADDR_COMPAT_LAYOUT` (L13, E20); optionally `mincore`/maps check or `stack_guard_gap` value check `[check]`. `stack_guard_gap` is not a runtime rule after a successful probe for pages inside the span. |
| Probe ABI (`rt_sigprocmask(3,L,0,8)` ordering, `-EFAULT` vs `-EINVAL`) | kernel `copy_from_user` before `how` validation | **residual assumption `ProbeContract`** | Verified in current `kernel/signal.c`; not a documented ABI (R3-04). Model's `Mapping/Claim` assumes probe grows/refuses. Add model/runtime test: mapped page at `L` should yield `-EINVAL` without growth; unmapped page within limit should grow; both paths. Pin kernel version or assume `ProbeContract`. |
| `claim_stack` failure path | failed probe branch jumps `Runtime::Overflow` (`thread.rt:126-127`) | **residual code change (D2/H1)** | Redirect to `exit_group(H_fail)` before `main`; do not let refusal become a SIGTRAP/`overflowed` stack abort. |
| `trap_for` (`statement.rt:654-662`): all non-user MIR aborts (`stack_overflow`, `heap_overflow`, `table_overflow`, `type_overflow`) emit the same `Runtime::Overflow` breakpoint `[0xcc,0x0f,0x0b]` | `_overflow`/`_panic` entry, `rsp` may be below `r15` after a failed check | **residual attribution obligation + no-handler requirement** | Not a memory access of certified code; the abort kind cannot be recovered from the trap/wait status (`SIGTRAP`/`SIGILL`); classify by the MIR `Explanation`/`has_cause`, never by trap. If a user handler for SIGTRAP/SIGILL is installed, the trap enters a handler at `rsp` possibly below `r15` (from failed `MakeRoom`/`LowerStack`), writing a frame outside `reserve`; forbid sync-signal handlers (default policy). |
| `end_child` (`thread.rt:314-338`): unmaps its own stack, then `exit(0)`, assumes no signal has a handler | after `unmap`, before `SYS_EXIT=60` | **residual for threads; not reachable in sequential E25** | Under no-handler policy, no user frame is written; fatal/unsubscribed signals kill without a user frame; `SIGKILL` cannot be caught. If handlers are allowed, a signal delivered in the window forces the kernel to write a frame at unmapped `rsp` (or altstack), causing a fault/kill; must block all handlers before unmap or keep stack mapped. `spawn` excluded by E25; record obligation for future multithreaded extension. |
| Runtime helpers / preamble frames | below `r15` | **reserve (`[L, r15)`)** | `reserve = 4112` covers 16-byte helper slots (`report.rt:27-31`, `futex.rt:71-73`) and pre-main vDSO `record_clock` path `8+8+8+4088 = 4112` (`Reserve.antt:18-22`); below `r15`. Do not add 4088 again. `StartAll`/`make_tables`/`fill_in_pointers` frames are above-r15 or below; measure/add `X_rt` to `E_rt^A` (§4.3), not to `E_sig`. |
| User-code `clock_gettime` (vDSO `try_clock`) | caller's stack above `r15` | **residual (R3-02), not `E_sig`** | A user call consumes ≤4088 caller bytes below user `rsp`; `reserve` below `r15` does not cover it. Charge a 4096-byte pseudo-frame at every user `clock_gettime` call site or route it through reserve; do not confuse with `E_sig` (signal handler frames are a separate channel). |
| Signal frame + handler on an interrupted certified point | below interrupted `rsp` by `D_kernel + H` | **in-span if `E_sig` reserved and P1 per-PC; else residual** | Handshake `S0 − r15 ≥ B + E_rt^A + E_sig`; with depth ≤ B, `rsp ≥ r15 + E_sig` at the interrupted PC (assuming main-entry anchor; §4), so frame+handler ≤ E_sig stays ≥ `r15`. This is exactly the move-first window case too. If `E_sig=0`, no frame. If handler nesting/SA_NODEFER/altstack allowed, residual. |
| `SA_ONSTACK` / `sigaltstack` | separate mapping | **residual / rejected policy** | Not mapped by claim_stack; not in reserve; kernel altstack size checks only MINSIGSTKSZ/frame; handler frames on altstack unchecked (L12). Reject. |
| User handler subscribed after handshake via `rt_sigaction` | dynamic action | **residual policy/ledger** | Handshake's static `E_sig` must match actual subscription; forbid runtime handler installation or declare static subscription set in config/certificate. `rt_sigaction` is in `IsAlwaysNeeded` for runtime's SIGPIPE ignore; program calls must be restricted. |

---

## 3. Revised probe rule

### 3.1 Minimal sound obligation for codegen and checker

For the default policy (`claim`), the sound obligation is **not** a page-probe sequence. It is:

```text
(P1) In-span / per-PC rsp bound:
  For every function f in the certificate and every decoded instruction pc in f, the
  certificate interval [lo(pc), hi(pc)] (rsp depth below f's entry_rsp, before pc) satisfies
    0 <= lo(pc) <= hi(pc) <= φ(f),
  is closed under every CFG transfer (including every rsp-lowering instruction: SubRspImm,
  LeaRsp, Push, Call return-slot push, Pop/AddRsp/Ret, and test-first Mov rsp,reg whose target
  is bounded by a DynEntry max_delta), contains [0,0] at entry, and each memory access's
  [depth, depth+width) lies within [0, φ(f)] (writes not above entry; accesses below
  entry_rsp incl. red zone counted).  At a call site depth is exact, depth ≡ 8 (mod 16), and
  depth + 8 <= φ(f).
```

Consequences, given `L2.abi`/`L2.rsp` and the logic's active-chain invariant
`Σ φ(active) ≤ B_root` and the handshake `S0 − r15 ≥ B_root + E_rt^A + E_sig`:

```text
for every executed certified instruction:   depth from verified main entry <= Σ φ <= B_root
                                            => rsp >= r15 + E_sig      (using entry_rsp anchor; §4)
all accessed bytes and all in-span signal frames of size <= E_sig lie in [r15, entry_rsp] (mapped)
```

**No condition on `sub rsp, imm ≥ 4096` or on access order inside a mapped span is required.**
The only `sub rsp`-related requirements are: (a) every static lowering must be visible as a
post-state at the next PC and satisfy `hi ≤ φ`; (b) any non-immediate `rsp` lowering must be
test-first (`cmp target, r15; jcc; mov rsp, target`) and accompanied by a `DynEntry` witness
bounding `max_delta` so the post-`mov` state satisfies `hi ≤ φ`; (c) an uncertified function or
thunk cannot lower `rsp`. `MakeRoom` and `OpenFrame` satisfy (a) when the checker checks the
`Lea`'s successor PC; `LowerStack` sites satisfy (b) once `DynEntry` exists.

### 3.2 What happens to P1/P2/P3 and the move-first window

Mapping from the certificate-checker design (`certificate-checker-design-2026-12-23.md` §2.6):

- **P1 (mandatory).** Per-PC in-span interval/access/frame bound above, plus `L2.abi` call/return
  exactness and alignment. This is exactly the interval post-fixpoint of §2.4 and the
  `Valid.frame`/`L2.rsp` obligation; it is **not** an extra certificate field. `L2.probe`'s
  in-span part is a corollary of P1 + `L2.abi` + handshake, not a separate check.
- **P2 (reclassified: fallback only, not needed under P1).**
  The earlier P2 "cumulative `rsp` decrease since last `cmp rsp,r15` is ≤ `reserve`" was formulated
  to protect the move-first window when the checker did not bound the pre-check state. With P1
  per-PC, the state immediately after `Lea rsp, ...` *is* a decoded PC state and is bounded by
  `φ`; the handshake adds `E_sig` above `r15`, so even if a signal arrives between `Lea` and
  `Cmp`, the frame+handler fits above `r15`. Therefore:
  - For the certified theorem, `E_sig + W_max ≤ reserve` is **not necessary** and can reject
    valid large-`MakeRoom`/`OpenFrame` code whose post-`Lea` state is inside `φ` and `B_root`.
  - P2 remains a useful sufficient runtime check **only** for a checker/invariant that does not
    cover pre-check PCs, or for uncertified/check-only code. The checker design's `s` definition
    must also recognize test-first `LowerStack` (`cmp r, r15; jcc; mov rsp, r`, resetting the
    window after the check) — otherwise it falsely flags the normal prologue (`cmp rsp,r15` alone
    is not the only safe guard; `cmp rax,r15` followed by `mov rsp,rax` is equally safe).
  - If the paper keeps P2 as a conservative belt-and-suspenders, make it a policy flag
    (`probe_policy = "claim+p2"`) and document the extra rejections; do not claim P2 is required
    to defend against a residual hole in P1. Better: replace P2 by the already-checked P1
    condition `hi(post-Lea) ≤ φ` and delete `W_max` from the default `Valid` result.
- **P3 (optional explicit page-probe policy).** Keep the old `ProbeWitness` only under an explicit
  policy `probe_policy = "explicit"` (defence-in-depth / no-claim_stack experiment):
  for every static `SubRspImm/LeaRsp` lowering with `drop ≥ 4096`, require a witness with
  `drop_pc == pc`, preceding consecutive `touch_pcs`, strictly increasing `ks`, `k1 ≤ 4096`,
  `k_{i+1} − k_i ≤ 4096`, `drop − k_m ≤ 4096`, and no outside branch into the sequence. In the
  default `claim` policy, `probes[]` must be empty and no page probes are needed. If P3 is ever
  the default, the backend must emit probes for all large frames (a codegen change).

### 3.3 What `L2.probe` becomes

```text
L2.probe (revised):
  Let E be accepted under V with φ and per-PC intervals, and let a run reach a state with active
  certified chain g0=main,...,gk and current instruction pc in gk.
  (1) If V's P1 holds and Σ_i φ(gi) <= B_root, then depth_t <= Σφ and every stack access is at
      depth < φ(gk) below entry_rsp(gk) (or above it for reads); all such addresses lie in
      [r15, entry_rsp(main)] after the handshake.
  (2) Every rsp-lowering before its r15 check is either a post-state pc at which P1 gives
      `hi <= φ` (so it is in [r15+E_sig, entry_rsp] by (1)) or is test-first with target checked
      against r15.  If the invariant is weakened to bound only checked states, additionally
      require cumulative pre-check lowering `s <= reserve − E_sig` (or `s <= reserve` when
      E_sig=0) — the P2 fallback.
  (3) Because claim_stack's probe maps [L, top] (L = C−4096) and handshake gives
      S0−r15 >= B_root + E_rt^A + E_sig, accesses in [r15, entry_rsp] and one-level signal
      writes/handler frames of total <= E_sig below an interrupted rsp >= r15+E_sig stay inside
      the mapped VMA.
```

This replaces the 2026-12-20 "any straight-line `rsp` decrease ≥ 4096 must be decomposed into
page-spaced touches before any other stack access" rule. **The old rule is not a theorem of the
current backend and is withdrawn**; it survives only as optional P3.

### 3.4 Mapping to the toy checker and `Valid` fields

| Toy item (`m1/rattle/logic/stack/src/Check.antt`) | Revised real counterpart |
|---|---|
| `touch k` in `FrameOK`: `d + k + 8 ≤ φ(f)` | Access bound in P1: `[hiD, hiD+w]` / red-zone depth ≤ φ; `touch k` is an abstract access at depth k, **not** a page-probe event. |
| `Valid.frame` (`δ`/offset ≤ φ) | P1 per-PC interval bound `hi(pc) ≤ φ(f)`, including the state after `Lea`/`Sub rsp`; `lo`/`hi` hull at joins. |
| `Valid.probe` / `ProbeOK` / `ProbeWitness` / `GapsOK` / `Avoids` | Becomes the optional P3 `explicit` policy only. Under default `claim`, `ProbeOK := true` for well-formed certs with `probes=[]` (or remove `probe` from the default `Valid`); `ProbeWitness` is retained as the explicit-policy schema with `drop_pc`, consecutive `touch_pcs`, monotone `ks`, and predecessor avoidance. |
| `Valid.targets` / `In g table` | Unchanged; P1 does not replace `L2.dyn`. |
| `valid_sound` (live-state invariant) | Must be extended to consume P1 (`frame` + access bounds) and compose with `Allow`/`Σφ ≤ B`; `L2.probe` no longer needs a page-probe field. |

Recommended concrete changes to the certificate design (document-level, no code):
`probe_policy` default `"claim"`; `ProbeWitness` optional only in `"explicit"` policy; default
`probes: []`; `Valid` accepts `Lea`/`Sub` post-state inside φ without any `probes`; remove the
default `window_exceeded` rejection based on global `W_max` (or gate it behind policy). Keep
`window` metadata in the verdict as informational only.

---

## 4. Handshake implications

### 4.1 Corrected room inequality with `E_sig` and the entry nuance

With symbols from §0:

```text
Option A (above r15):
    S0 - r15 >= B_root + E_rt^A + E_sig
Option B (from C, claimed bottom page + 4096):
    S0 - C  >= B_root + reserve + E_rt^A + E_sig
where E_rt^A = ENTRY_BYTES + X_rt,  ENTRY_BYTES = 16, X_rt >= 0 is other above-r15
runtime/startup stack use (measure; §4.3); reserve = 4112, E_sig per §1.
```

Equivalence: `S0 - C = (S0 - r15) + reserve`; Option B is Option A with `reserve` moved to the
right and counted once. Never put `reserve` in `E_rt^A` in Option A; do not add vDSO 4088 again
(pre-main vDSO is inside `reserve`).

**Entry nuance (`entry_rsp`).** Source `main_thunk.rt:37-44` is
`Sub rsp,8; Cmp rsp,r15; ...; Add rsp,8; Jump main`. Therefore:

```text
peak thunk/entry scratch below S0 = 16  (Call main's return address 8 + thunk Sub rsp,8 8)
verified main entry rsp S_main    = S0 - 8   (thunk adds its 8 back before tail-jumping to main)
```

The docs' `S0 - 16` is **not** the verified `main` entry `rsp`; it is the peak of the entry
sequence (and the `StartAll` staging `rsp`). `ENTRY_BYTES = 16` is a sound conservative peak
overhead: using it in Option A gives
`S_main - r15 = (S0 - 8) - r15 >= B_root + E_sig + 8 + X_rt`, i.e. at least 8 bytes of additional
slack beyond the required `B_root + E_sig`. If `B_root` is anchored at verified `main` entry
(`entry_rsp := S_main = S0 - 8`), the tight form would be `S0 - r15 >= B_root + 8 + E_sig + X_rt`;
keeping `ENTRY_BYTES = 16` is recommended (covers `StartAll` scratch and avoids an 8-byte
off-by-one). Correct the wording in `runtime-notes.md`/`proof-obligations.md` to distinguish
`entry_rsp = S0 - 8` from the 16-byte peak; do not tighten below 16 unless `X_rt`/`StartAll` are
proved to use nothing.

### 4.2 Where the check sits

- In `runtime/src/thread.rt` emitted `run_program`, **after `claim_stack` returns success**
  (with `C = r13 = rbx`, `S0 = rsp`, `reserve` immediate) and **before the emitted `run_main`
  block** (`fill_in_pointers`/`r15` setup/`make_tables`/`ignore_broken_pipes`/`Call main`).
  `run_main` is emitted inline, not a call frame; no extra return address.
- Compute in registers only (no pushes/calls): `room = S0 - (C + reserve)` (or `S0 - C`, then
  compare against `B_root + reserve + E_rt^A + E_sig`); arithmetic checked: `threshold` is a
  build-time u64 with `B_root + E_rt^A + E_sig` checked (no overflow; recommend `< 2^63`);
  `probe` already guarantees `C + reserve + 16 <= S0`, so `S0 - r15 >= 16` and the subtraction
  is safe after that check. Do not clobber `r13`, `r12`, `r14`, `rbp` (needed by `record_settings`
  / `run_main`); `rax/rcx/rdx/rsi/rdi/r10/r11` are temporaries; `exit_group` clobbers `rcx/r11`.
- On failure: `Mov rdi, Imm(H_fail); exit_group` (no stack, before `main`). Redirect
  `claim_stack`'s `failed` branch (`thread.rt:126-127`) from `Runtime::Overflow` to the same
  `H_fail` exit. `H_fail` is not a reserved numeric status (`main` returns any `u8`); H1 makes
  this a pre-main launch-failure outcome outside `MeetsClaim_φ` (design D2; ledger E15/E18).
- All syscalls involved (`sysinfo`, `getrlimit`, `rt_sigprocmask` arg0=3, `rt_sigaction`,
  `exit_group`) are already in `IsAlwaysNeeded` (`Executable.antt:116-127`, `DETAILS.md:66`);
  no new syscall permission. The check itself uses no stack.
- `Handshake_code(E,B)`: code relation that the preamble emits this compare/exit and the
  `claim_stack` failure path; `Handshake_ok launch host world B`: run/world premise evaluated at
  the actual handshake point from effective claimed room (depends on `sysinfo` memory/swap,
  `pick_most`, `getrlimit`, `pick_sizes`, probe refusal/halving — not raw `RLIMIT_STACK`, not a
  launch-only predicate). Do not encode refusal via `ensures` (H2 rejected).

### 4.3 `E_rt` accounting update

| Item | Value / treatment | Placement |
|---|---:|---|
| `ENTRY_BYTES` | 16 (Call main return 8 + thunk `Sub rsp,8` 8; peak; verified main entry is `S0−8`) | In `E_rt^A` (count once) |
| `X_rt` | measured max extra depth above `r15` used after handshake and before verified main entry: `fill_in_pointers`, `fills.make_tables`, `StartAll` runtime `Table(routine::START)` calls (constructor/TLS init), any other startup frames above `r15` | Add to `E_rt^A` (`E_rt^A = 16 + X_rt`); default 0 only if measured/proved zero. `[check]` R3-03/R3-14 |
| `reserve` | 4112 (`Starter::Linux`; `hosted_reserve` larger with `--foreign-stack`); covers `report`/`futex` 16-byte helpers and pre-main vDSO path `8+8+8+4088=4112` | Below `r15`. Omit from Option A; include once in Option B; never in `E_rt^A`; do not add 4088 separately for pre-main |
| `BYTES_ABOVE_PATH` | 9216; initial argv/env/auxv layout slack above the top/entry (`launch.rt:40,69`) | **Exclude from below-entry threshold and from `E_rt`**; it is not below `S0`/entry. `find_top` uses it to set rbp/top; actual `S0` reflects it. Do not list it in `E_rt^A` |
| `entry_rsp` | `S0 − 8` verified main entry (tight); `S0 − 16` peak thunk/StartAll scratch | Anchor `B_root` at `entry_rsp = S0−8`; keep 16 in threshold as conservative peak |
| `E_sig` | 0 (no handlers) or formula §1 | Add once to threshold; no double count with `reserve`; if `E_sig=0` no handler frame |
| vDSO user `clock_gettime` | 4088 caller bytes above `r15` | Residual R3-02: charge 4096 pseudo-frame at user call site or route through reserve; not covered by `reserve` and not part of `E_sig` |
| default `B_root` | not 8 MiB when `RLIMIT_STACK=8 MiB`: handshake needs `B + E_rt^A + E_sig ≤ room ≤ rlimit − overhead` | Policy: default `B_root = rlimit − E_rt^A − E_sig − margin` (e.g., 8 MiB − 64 KiB) or record refusal; `[check]` as in paper §5 |

**Runtime-spec lemma obligations `[check]` (L3.handshake / U2):**

1. Model `run_program` emitted code's `S0`, `C`, `r13`, `r12`, `r15` agree with the model's
   `launch`/`claim_stack` outputs; `S0` is captured after `claim_stack`/`record_settings` and
   unchanged by the handshake.
2. `claim_stack` probe contract: `rt_sigprocmask(3,L,0,8)` reads `L` before validating `how`;
   success (`-EINVAL`) iff the page at `L` is readable after stack growth; `-EFAULT` on refusal;
   `L..top` VMA membership; `stack_guard_gap`/pre-existing mapping exclusion (E5/E20/R3-12).
3. `Handshake_ok launch host world B` matches the effective claimed room after `claim_stack`,
   including `pick_most`/`pick_sizes` caps and halving; raw `RLIMIT_STACK` is not used.
4. Preamble/handshake stack use is zero; any `X_rt` startup frames are bounded by `E_rt^A`;
   `reserve` fits runtime helpers; `BYTES_ABOVE_PATH` excluded.
5. `Handshake_code` code check on immediate threshold and branch; failure path `exit_group(H_fail)`;
   no new syscalls; `H_fail` outside `MeetsClaim_φ` (H1).
6. Signal regime theorem (`E_sig`) and `L2.probe` P1 are available as premises for the
   `S0−r15` consequence; `E_sig=0` under no-user-handler policy.

### 4.4 Certificate/config fields

Certificate `budget` (`certificate-checker-design` §1.2) carries
`{B_root, E_rt, E_sig, reserve, threshold}` with:

```text
reserve == 4112
threshold == B_root + E_rt + E_sig        (checked ℕ arithmetic; no overflow)
E_rt >= 16
E_sig >= 0; E_sig == 0 under no-handler policy; otherwise E_sig >= D_kernel_max + H_max
Option A comparison in preamble:  room = S0 - (C + reserve);  require room >= threshold
Option B comparison in preamble:  room = S0 - C;              require room >= reserve + threshold
```

(Here `E_rt` is the above-`r15` figure `E_rt^A`; Option B's right side has `reserve` once.) The
manifest should record `E_sig`, `E_sig_basis` (`no_user_handlers` or `xstate P, M, H_max, N_max`),
`reserve`, `ENTRY_BYTES`, `X_rt`, `BYTES_ABOVE_PATH` (marked above-entry), `E_rt`, `threshold`,
and `signal_profile`; `uses_avx512` alone is not an `E_sig` certificate unless PKRU/other xstates
are excluded (verify CPUID/`AT_MINSIGSTKSZ`). The checker checks only arithmetic and schema; the
runtime/ledger owns the values and the preamble bytes.

---

## 5. Open risks and falsifying experiments

Short list; each is a concrete way to make the above accounting fail. All expected outcomes are
pre-registered as pass/fail predicates; any accepted run that exceeds the envelope is
stop-the-line for the corresponding claim.

| ID | Test | Construction | Expected outcome if design is right | If it fails |
|---|---|---|---|---|
| **X1 signal storm** | Many signals at max depth; one-level vs nested | Program at verified depth `B` (or `B_min`) with `E_sig` reserved; install one handler with full `sa_mask`, no `SA_NODEFER`, handler frame `H`; flood distinct signals; measure `HWM_res`/touched bytes and run `handshake` with `E_sig` low vs correct | With `E_sig=0` (default policy) no user handler accepted or no user frame written. With single-level profile and `E_sig = D_kernel+H`, `HWM_res <= B+E_sig`; lower `E_sig` causes handshake refusal or (if forced) overflow in handler. Two distinct unblocked handlers without full mask show nested depth `> B+E_sig` — must be rejected by policy, not accepted. | `E_sig` too small, nesting policy unenforced, or handler resolved outside certified map. |
| **X2 altstack** | `sigaltstack` + `SA_ONSTACK` handler | Program calls `sigaltstack` with small/large altstack and installs `SA_ONSTACK` SIGUSR1 handler; trigger at depth; run certificate/ledger | Reject policy (`SA_ONSTACK`/`sigaltstack`); if accidentally accepted, handler runs on separate mapping and main-stack envelope does not account for altstack overflow (may corrupt/fault) — demonstrates why reject. | Accepted `sigaltstack`/`SA_ONSTACK` or `E_sig` counted as covering altstack. |
| **X3 AVX-512** | xstate-dependent frame size | Same handler with known `H`; run on host without AVX-512 (P=832 baseline) and host with AVX-512 (+PKRU P=2696), trigger at max depth | Measured frame size difference ≈ `2696−832 = 1864` bytes (D increases 1483→3347 wrapper; verify with CPUID/AT_MINSIGSTKSZ). With `E_sig` chosen using `uses_avx512=false` on an AVX-512/PKRU host, low-headroom run overflows/refuses; with host-derived `E_sig` it passes. | Fixed baseline `E_sig` accepted on AVX-512/PKRU host, or PKRU-only host treated as 832. |
| **X4 prlimit** | Limit lowered before vs after handshake | Before: parent `prlimit --stack=...` / `ulimit -s` below `B` → handshake must `exit_group(H_fail)` before `main`; `getrlimit` denied/fallback, `prlimit64` after handshake (ptrace stop at main) | Before: no `main` marker, `H_fail` outcome, no claim. After handshake: `E6` premise violated (environment changes stack limit; `prlimit64` not in excluded calls); no claim; document TOCTOU. `B = 8 MiB` with `RLIMIT_STACK=8 MiB` refuses because room above `r15` < `B+E_rt+E_sig`. | Main runs with effective room `< B`, or handshake checks raw `RLIMIT_STACK`/`B` not effective claimed room, or refusal mistaken for `ensures`. |
| **X5 move-first window** | `MakeRoom`/`OpenFrame` shape under signal storm | (a) Certified function with large static `Lea rsp` then `Cmp rsp,r15` (MakeRoom count large) at depth near `B`; send async signal in the window (timing/instrumented variant); (b) same with post-`Lea` PC omitted from φ / old weak checker; (c) large-frame `sub rsp, 8192` with no page touches | (a) Accepted only if `hi(post-Lea) ≤ φ`; with handshake `B+E_rt+E_sig`, `rsp ≥ r15+E_sig` in window, no guard hit, no overflow; signal frame+handler stays ≥ r15. (b) Reject `interval_inconsistent`/`frame_bound` (or if accepted under weak rule, window `s > reserve−E_sig` overflows) — proves why P1 per-PC is required. (c) Large frame accepted without probes, no crash; old page-touch rule rejects it (demonstrates withdrawal). | Move-first code accepted while post-Lea state > φ, or signal in window touches below `L`/`r15`; or accepted large frame crashes because probe did not map span. |
| **X6 probe trick / guard gap** (optional) | Pre-existing mapping at probe page | `mmap(MAP_FIXED)` a readable page at the predicted `L` below stack (or lower `stack_guard_gap`), run | Probe `rt_sigprocmask` sees readable page → `-EINVAL`, runtime claims `[L,top]` without stack VMA; later touch in claimed span faults. Expected: environment premise E5/E20/R3-12 catches; otherwise `mincore`/maps/stack-start check needed. | Claimed span accepted with foreign mapping at `L`; probe treated as stack proof without excluding it. |
| **X7 trap/`trap_for` + handler** (optional) | SIGTRAP/SIGILL handler intercepting `_overflow`/`_panic` | Install SIGTRAP handler; force `Runtime::Overflow` (e.g., `MakeRoom` beyond `r15` or explicit `abort heap_overflow`/`stack_overflow`); measure `rsp` at handler entry | Default no-handler policy rejects handler; if handler installed, its frame is written below `r15` (possibly below `L`), changing outcome and violating classification. Must reject sync handlers; abort kind from MIR `Explanation`, not trap. | Accepted handler on SIGTRAP/SIGILL, or stack/heap/table abort attributed from wait status. |

(`X1`–`X5` are the five requested; `X6`/`X7` are cheap additions. `end_child` is covered by the
no-handler policy until threads are in scope.)

---

## 6. Sources

**Primary (external; read 2026-12-23 from `torvalds/linux` master; pin `v6.18` `[check]`):**

- `arch/x86/kernel/signal.c` — `get_sigframe`, `init_sigframe_size`, `handle_signal`,
  `sigaltstack_size_valid`, `FRAME_ALIGNMENT=16`, red-zone `sp -= 128`, `round_down(sp,16)-8`,
  `MAX_XSAVE_PADDING=63`. https://raw.githubusercontent.com/torvalds/linux/master/arch/x86/kernel/signal.c
- `arch/x86/kernel/signal_64.c` — `x64_setup_rt_frame` (`get_sigframe(... sizeof(struct
  rt_sigframe) ...)`), `rt_sigreturn`, `sizeof(siginfo_t)==128`.
  https://raw.githubusercontent.com/torvalds/linux/master/arch/x86/kernel/signal_64.c
- `arch/x86/kernel/fpu/signal.c` — `xstate_sigframe_size` (`user_size + FP_XSTATE_MAGIC2_SIZE`),
  `fpu__alloc_mathframe` (`round_down(sp - frame_size, 64)`), `copy_fpstate_to_sigframe`.
  https://raw.githubusercontent.com/torvalds/linux/master/arch/x86/kernel/fpu/signal.c
- `arch/x86/include/asm/sigframe.h` — `struct rt_sigframe { pretcode; ucontext uc; siginfo info; }`.
  https://raw.githubusercontent.com/torvalds/linux/master/arch/x86/include/asm/sigframe.h
- `arch/x86/include/uapi/asm/sigcontext.h` — `sigcontext_64`, `_fpstate_64`, `_fpx_sw_bytes`,
  `FP_XSTATE_MAGIC1/2`; `include/uapi/asm-generic/ucontext.h` (`struct ucontext`).
- `arch/x86/kernel/fpu/xstate.c` — CPUID 0DH enumeration, `xstate_offsets[]`/`xstate_sizes[]`,
  `xstate_calculate_size`, `get_xsave_size_user`, `fpu_user_cfg` sizing.
  https://raw.githubusercontent.com/torvalds/linux/master/arch/x86/kernel/fpu/xstate.c
- `arch/x86/include/asm/fpu/xstate.h`, `arch/x86/include/asm/fpu/types.h` — `XSAVE_HDR_SIZE=64`,
  `XSAVE_YMM_SIZE=256`, `XSAVE_YMM_OFFSET=576`, `XFEATURE_MASK_*`, `struct avx_512_*`, `pkru_state`,
  `xtile_*`, `apx_state`, `struct fpstate.user_size`.
- `Documentation/arch/x86/xstate.rst` — signal-frame portability, dynamic XSTATE features
  (`ARCH_REQ_XCOMP_PERM`), sigaltstack size checks.
  https://raw.githubusercontent.com/torvalds/linux/master/Documentation/arch/x86/xstate.rst
- `kernel/signal.c: SYSCALL_DEFINE4(rt_sigprocmask)` — `sigsetsize` check, `copy_from_user(nset)`
  before `sigprocmask(how)`, `-EFAULT` vs `-EINVAL`.
- `mm/vma.c: expand_downwards` (and `stack_guard_gap`, default 256 pages in `mm/mmap.c`/`mm/vma.c`)
  — guard gap enforced at expansion; `stack_guard_gap` sysctl.
- x86-64 psABI, *System V Application Binary Interface, AMD64 Architecture Processor Supplement*,
  §3.2.2/§3.2.3 (stack alignment 16 before call, 128-byte red zone "shall not be modified by
  signal or interrupt handlers"). https://refspecs.linuxfoundation.org/elf/x86_64-SysV-psABI.pdf
- `signal(7)` man-pages 6.20 — signal dispositions, handler execution, `SA_NODEFER`, `sa_mask`,
  "depth ... limited only by the user-space stack", synchronous signal list (BUGS).
  https://man7.org/linux/man-pages/man7/signal.7.html
- `sigaltstack(2)` man-pages 6.20 — `stack_t`, `SS_AUTODISARM`, `SS_ONSTACK`, `SS_DISABLE`, system
  does not automatically extend altstack. https://man7.org/linux/man-pages/man2/sigaltstack.2.html
- glibc `sysdeps/unix/sysv/linux/x86/dl-minsigstacksize.h` — `sigframe_size = 440 + 8` for
  x86-64 (`sizeof(struct rt_sigframe)` + 8-byte return address). Kernel commit `1c33bb0`
  (`AT_MINSIGSTKSZ` auxv).
- Numeric AVX-512 offsets cross-check: Linux `xstate.c` reads CPUID; QEMU/Bochs/Gramine tables
  show 1088/64, 1152/512, 1664/1024, PKRU 2688/8 (values marked `[unverified]` until CPUID on
  the target host).

**Repository documents and source anchors:**

- `runtime-notes.md` §1–§2, §4; `research/rattle-source-verification-2026-12-22.md` D1–D3,
  D15–D16, §d; `research/certificate-checker-design-2026-12-23.md` §1.2, §2.6, §2.7, §4;
  `proof-obligations.md` §3(d)(e), E5/E6/E9/E10/E11/E14/E15/E18/E19/E25;
  `design-decisions.md` D2/D3; `evaluation-expansion-2026-12-22.md` threat rows 24, H-1..H-10,
  C-1..C-14.
- Rattle `compiler/backend/runtime/src/launch.rt:178-201` (probe), `thread.rt:126-127,143-177,
  314-338`; `codegen/baseline/src/statics/main_thunk.rt:37-44`; `.../call.rt:198-206`;
  `.../thunks.rt:226-253`; `.../statement.rt:654-662`; `.../statement/storage.rt:169-192`;
  `.../prologue.rt:282-292`; `.../generic/pools.rt:271-291`; `Specs/Internal/Call.antt:42-48`;
  `Specs/Internal/Prologue.antt:149-155`; `Specs/Internal/Codegen.antt:57-67`;
  `abi/tables/assembly/src/Reserve.antt:12-22`; `abi/tables/src/reserve.rt:9-13`;
  `runtime/src/lib.rt:7-8,66-92,135-175`; `runtime/src/config.rt:16-99`.
  (Line numbers from the 2026-12-22 verification; recheck against the pinned checkout when editing.)
