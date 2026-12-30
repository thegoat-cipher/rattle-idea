"""Untrusted analyzer prototype for rq1-stack-cert/1.

Scope: emits certificates for small hand-built ELF fixtures (the section 1.7
worked example shape and the M2.0 three-function fixture).  It is a *reference
analyzer*, not a production one:

* forward worklist dataflow over the rsp interval domain plus an optional rbp
  depth interval (None = Top) with Bot for unreached PCs; a completion pass
  seeds unreached PCs with ([0,0], rbp Top) and enlarges claims to a
  post-fixpoint; after 64 state changes per PC the changing component is
  widened along a finite threshold ladder (WIDEN_AFTER / _WIDEN_THRESHOLDS,
  ending at MAX_PHI) instead of jumping straight to MAX_PHI, and rbp is
  widened component-wise ([next lower threshold, next higher threshold]).
  Widening is only an acceleration: the completion pass still requires the
  claimed map to be a post-fixpoint, so every emitted certificate is sound;
  a loop whose body keeps rsp depth bounded converges to an exact claim and
  is accepted, while a loop that actually changes depth each iteration
  escalates to MAX_PHI and is rejected at the call/ret exactness or interval
  checks;
* rbp intervals are tracked through mov rbp,rsp; lea rbp,[rsp+disp]; loads
  into rbp and other rbp writes reset rbp to Top exactly as the checker does;
* leave (C9) transfers rsp := rbp; pop rbp (new depth = rbp_depth - 8, rbp
  Top), using the rbp interval or the in-block rbp-rsp gap when rbp is Top;
* push/pop r/m64 memory operands are validated for stack-based sources/
  destinations (bounds, red zone, rbp-Top gap fallback); memory pop aborts
  spilled-slot/frame-restore matching;
* matched mov rsp,reg frame restores (lea reg,[rsp/rbp+disp] / mov copies,
  exact 64-bit self adjustments and reg-reg mov copies, spilled-slot
  origins, including constant-index folded slot stores/reloads resolved by
  the shared lea resolver; shared checker matcher) are typed like LeaRsp /
  LeaRspRbp without a DynEntry; unmatched NonConstRsp sites fail with
  ``unsupported_dynamic``;
* lea-derived stack accesses share the checker resolver, including exact
  64-bit add/sub/lea/inc/dec self adjustments and 64-bit reg-reg mov copies
  on provenance registers; when rbp is Top but an in-block rbp-rsp gap is
  known, rbp-based accesses/restores resolve through the gap like the checker;
* lea-derived stack pointer restrictions (shared resolver): indexed memory
  operands whose SIB base/index register carries LeaStackAddr provenance fail
  with ``indexed_stack_access`` unless the SIB base holds provenance and the
  index register is an exact in-block constant (full-width mov reg,imm plus
  sound propagation through 64/32-bit mov copies, xor/sub zero idioms,
  add/sub/inc/dec imm, shl/shr/sal/sar imm8/by-1, constant-address lea,
  movzx/movsx/movsxd from a register source, and (round 8) and/or/xor,
  not/neg and imul r,r/m[,imm], tracked intra-block; overflow, wrapped lea
  address sums, out-of-width shifts, sign-bit-set sar, neg min-int and
  signed-overflow imul drop to unknown; killed by any other write, branch
  target, call, jump, ret or leave):
  such constant-index accesses fold c*scale into the effective displacement
  and are checked like non-indexed provenance accesses (Neutral load/store,
  indexed push memory read, indexed pop memory write with post-pop rsp);
  a non-stack Neutral memory read after a stack-derived pointer was stored to
  non-stack memory in the same straight-line segment fails with
  ``stack_ptr_escape``;
* indirect targets: RIP-relative read-only pointer slots are read at link time;
  register-indirect sites use a linear last-write heuristic over
  ``mov reg, [rip+disp]`` loads plus optional explicit hints;
* intra-function jump-table CFG edges are synthesized for ``jmp [rip+slot]``
  when the read-only slot resolves to a decoded instruction start in the same
  function (matching checker edge rules); out-of-range/mid-instruction pointers
  fail with ``target_closure`` and unreadable slots remain
  ``unsupported_indirect``;
* explicit probe witnesses are synthesized from consecutive preceding stack
  stores for SubRspImm/LeaRsp drops >= 4096, matched mov rsp,reg frame
  restores whose matched delta ``-disp`` is >= 4096, and leave whose combined
  drop ``-(gap) - 8`` (or conservative interval drop) is >= 4096.

Diagnostics are ``AnalyzerFailure(class, detail, at)``; no partial certificate
is ever returned.
"""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .canonical import (
    Analyzer, Budget, DynEntry, FuncCert, Image, PcEntry, ProbeWitness, Root,
    StackCert, FORMAT_V1, serialize_cert,
)
from .checker import (
    MAX_PHI, RESERVE, _incoming_targets, _leave_drop_amount, _match_frame_restore,
    _match_rbp_lea_origin, _rbp_gap_map, _resolve_lea_accesses, _ro_pointer,
    _static_drop_amount, _store_access_ok, _written_gprs,
)
from .decode import Instr, decode_region
from .elf import ElfImage, parse_elf
from .errors import Reject


class AnalyzerFailure(Exception):
    def __init__(self, cls: str, detail: str, at=None):
        super().__init__(f"{cls}: {detail}")
        self.cls = cls
        self.detail = detail
        self.at = at


@dataclass(frozen=True)
class FuncSpec:
    mir_id: int
    entry: int
    size: int


def _default_budget(B_root: int = 1 << 20, E_rt: int = 16, E_sig: int = 0) -> Budget:
    return Budget(B_root=B_root, E_rt=E_rt, E_sig=E_sig, reserve=RESERVE,
                  threshold=B_root + E_rt + E_sig)


def _join_rsp(a: Tuple[int, int], b: Tuple[int, int]) -> Tuple[int, int]:
    return (min(a[0], b[0]), max(a[1], b[1]))


def _join_rbp(a, b):
    if a is None or b is None:
        return None
    return (min(a[0], b[0]), max(a[1], b[1]))


def _join_state(a, b):
    return (min(a[0], b[0]), max(a[1], b[1]), _join_rbp(a[2], b[2]))


# ---- bounded threshold widening --------------------------------------------
# After WIDEN_AFTER state changes at a successor pc, a growing component is
# snapped to the next ladder threshold (upward for hi, downward for lo)
# rather than straight to MAX_PHI.  The ladder is finite and strictly
# increasing, ends at MAX_PHI, and every snapped value is a sound
# over-approximation; the completion pass still verifies the post-fixpoint.
WIDEN_AFTER = 64
_WIDEN_THRESHOLDS = (64, 256, 1024, 4096, 16384, 65536,
                     1 << 20, 1 << 24, 1 << 32, MAX_PHI)


def _widen_up(v: int) -> int:
    for t in _WIDEN_THRESHOLDS:
        if t >= v:
            return t
    return MAX_PHI


def _widen_down(v: int) -> int:
    out = 0
    for t in _WIDEN_THRESHOLDS:
        if t <= v:
            out = t
        else:
            break
    return out


def _widen_state(cur, new):
    """Threshold-widen a joined state that has changed too many times.

    Only the component that moved is snapped: rsp hi upward; rbp lo downward
    only when lo decreased and rbp hi upward only when hi increased.  A
    component that already stabilized at its exact value keeps it (sound and
    strictly tighter than snapping both rbp endpoints on any change).
    """
    nlo, nhi, nr = new
    if nhi > cur[1]:
        nhi = _widen_up(nhi)
    if nr is not None and cur[2] is not None and nr != cur[2]:
        rlo, rhi = nr
        if rlo < cur[2][0]:
            rlo = _widen_down(rlo)
        if rhi > cur[2][1]:
            rhi = _widen_up(rhi)
        nr = (rlo, rhi)
    return (nlo, nhi, nr)


def _transfer_out(ins: Instr, state, restore=None, rbp_fallback=None, rbp_gap=None):
    """Unchecked state transfer for dataflow iteration (clamped, no errors).

    State is (rsp_lo, rsp_hi, rbp_interval_or_None).  rbp None is Top.
    rbp_fallback is the matched effective displacement for LeaRspRbp when rbp
    is Top and an in-block lea rbp,[rsp+d]/mov rbp,rsp origin exists.
    rbp_gap is the in-block rbp-rsp gap at this pc (rbp = rsp + gap), used to
    resolve rbp-based matched restores when rbp is Top.
    """
    lo, hi, rbp = state
    cls = ins.cls
    if cls == "Push":
        return (lo + 8, min(MAX_PHI, hi + 8), rbp)
    if cls == "Pop":
        out_rbp = None if ins.reg == "rbp" else rbp
        return (max(0, lo - 8), max(0, hi - 8), out_rbp)
    if cls == "Leave":
        # leave = mov rsp,rbp; pop rbp: new depth = rbp_depth - 8, rbp Top.
        if rbp is not None:
            nl, nh = rbp[0] - 8, rbp[1] - 8
            return (max(0, nl), min(MAX_PHI, nh), None)
        if rbp_gap is not None:
            nl, nh = lo - rbp_gap - 8, hi - rbp_gap - 8
            return (max(0, nl), min(MAX_PHI, nh), None)
        return (lo, hi, None)
    if cls == "SubRspImm":
        imm = ins.imm or 0
        return (lo + imm, min(MAX_PHI, hi + imm), rbp)
    if cls == "AddRspImm":
        imm = ins.imm or 0
        return (max(0, lo - imm), max(0, hi - imm), rbp)
    if cls == "LeaRsp":
        disp = ins.imm or 0
        if disp >= 0:                  # rsp rises, depth falls
            amt = disp
            return (max(0, lo - amt), max(0, hi - amt), rbp)
        amt = -disp                    # rsp lowers, depth grows
        return (lo + amt, min(MAX_PHI, hi + amt), rbp)
    if cls == "LeaRspRbp":
        disp = ins.imm or 0
        if rbp is None:
            if rbp_fallback is not None:
                nl, nh = lo - rbp_fallback, hi - rbp_fallback
                return (max(0, nl), min(MAX_PHI, nh), rbp)
            return (lo, hi, rbp)
        nl, nh = rbp[0] - disp, rbp[1] - disp
        return (max(0, nl), min(MAX_PHI, nh), rbp)
    if cls == "MovRbpRsp":
        return (lo, hi, (lo, hi))
    if cls == "LeaRbp":
        disp = ins.imm or 0
        nl, nh = lo - disp, hi - disp
        if nl < 0 or nh < 0:
            out_rbp = None
        elif nh > MAX_PHI:
            out_rbp = None
        else:
            out_rbp = (nl, nh)
        return (lo, hi, out_rbp)
    if cls == "OtherRbpWrite":
        return (lo, hi, None)
    if cls == "StackOp":
        return (lo, hi, None if ins.writes_rbp else rbp)
    if cls == "NonConstRsp":
        if restore is not None:
            base, disp, _lea_pc = restore
            if base == "rsp":
                nl, nh = lo - disp, hi - disp
                return (max(0, nl), min(MAX_PHI, nh), rbp)
            if rbp is None:
                if rbp_gap is not None:
                    eff = rbp_gap + disp
                    nl, nh = lo - eff, hi - eff
                    return (max(0, nl), min(MAX_PHI, nh), rbp)
                return (lo, hi, rbp)
            nl, nh = rbp[0] - disp, rbp[1] - disp
            return (max(0, nl), min(MAX_PHI, nh), rbp)
        return (lo, hi, rbp)
    return (lo, hi, rbp)


def _func_successors(ins: Instr, pc_index: int, ninstr: int, starts: List[int],
                     f: FuncSpec, instrs: List[Instr], elf: ElfImage,
                     entries_map: Dict[int, List[int]]) -> List[int]:
    """Intra-function CFG successors; validates direct targets (decode_mid).

    A resolved ``jmp [rip+slot]`` whose read-only slot value is a certified
    function entry is an external tail jump (checked in the validation pass, no
    intra-function edge); a value that is a decoded instruction start in this
    function is an intra-function jump-table edge to that pc.  Any other
    readable slot value fails ``target_closure`` (same as the checker).
    """
    nxt = [starts[pc_index + 1]] if pc_index + 1 < ninstr else []
    cls = ins.cls
    if cls == "JmpRel":
        target = ins.pc + ins.length + (ins.imm or 0)
        if f.entry <= target < f.entry + f.size:
            if target not in starts:
                raise AnalyzerFailure("decode_mid", f"jmp target {target:#x} mid-instruction", (f.mir_id, ins.pc))
            return [target]
        return []
    if cls == "Jcc":
        target = ins.pc + ins.length + (ins.imm or 0)
        out = list(nxt)
        if f.entry <= target < f.entry + f.size:
            if target not in starts:
                raise AnalyzerFailure("decode_mid", f"jcc target {target:#x} mid-instruction", (f.mir_id, ins.pc))
            out.append(target)
        else:
            # guard trap: predecessor must be Guard (cmp rsp,r15)
            if not (pc_index > 0 and instrs[pc_index - 1].cls == "Guard"
                    and instrs[pc_index - 1].end == ins.pc):
                raise AnalyzerFailure("decode_mid", f"jcc target {target:#x} leaves function", (f.mir_id, ins.pc))
        return out
    if cls == "Ret":
        return []
    if cls == "JmpInd":
        if ins.mem_kind == "mem_rip":
            slot = ins.pc + ins.length + (ins.rip_disp or 0)
            val = _ro_pointer(elf, slot)
            if val is None:
                return []              # unreadable slot: validation fails conservatively
            if val in entries_map:
                return []              # external tail jump (validated separately)
            if f.entry <= val < f.entry + f.size:
                if val in starts:
                    return [val]       # intra-function jump-table edge
                raise AnalyzerFailure("target_closure",
                                      f"jump-table pointer {val:#x} matches no instruction start",
                                      (f.mir_id, ins.pc))
            raise AnalyzerFailure("target_closure",
                                  f"jump-table pointer {val:#x} matches no certified entry or target",
                                  (f.mir_id, ins.pc))
        return []
    if cls in ("Push", "Pop", "SubRspImm", "AddRspImm", "LeaRsp", "LeaRspRbp", "MovRbpRsp",
               "LeaRbp", "LeaStackAddr", "OtherRbpWrite", "CallRel", "CallInd", "Guard",
               "StackOp", "Neutral", "NonConstRsp", "Leave"):
        return nxt
    return nxt


def analyze(elf_bytes: bytes, funcs: List[FuncSpec], root_id: int,
            budget: Optional[Budget] = None, hints: Optional[Dict[int, List[int]]] = None,
            probe_policy: str = "claim",
            analyzer_name: str = "certcheck-analyzer",
            analyzer_version: str = "0.1.0") -> Tuple[StackCert, bytes]:
    """Emit (StackCert, canonical bytes) for `elf_bytes`. Raises AnalyzerFailure."""
    try:
        elf = parse_elf(elf_bytes)
    except Reject as r:
        raise AnalyzerFailure("elf", f"{r.code}: {r.detail}", r.at)

    fmap: Dict[int, FuncSpec] = {}
    entries_map: Dict[int, List[int]] = {}
    for fs in funcs:
        fmap[fs.mir_id] = fs
        entries_map.setdefault(fs.entry, []).append(fs.mir_id)
    ids = sorted(fmap)
    if root_id not in fmap:
        raise AnalyzerFailure("root", "root_id not in functions")

    func_certs: List[FuncCert] = []
    for mid in ids:
        fs = fmap[mid]
        fc = _analyze_function(elf, fs, fmap, entries_map, hints or {}, probe_policy)
        func_certs.append(fc)

    if budget is None:
        budget = _default_budget()
    root_entry = fmap[root_id].entry
    src_path = os.path.abspath(__file__)
    try:
        with open(src_path, "rb") as fh:
            asha = hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        asha = "0" * 64
    cert = StackCert(
        format=FORMAT_V1,
        image=Image(sha256=hashlib.sha256(elf_bytes).hexdigest(), size=len(elf_bytes)),
        root=Root(mir_id=root_id, entry=root_entry),
        budget=budget,
        functions=func_certs,
        analyzer=Analyzer(name=analyzer_name, version=analyzer_version, sha256=asha),
    )
    return cert, serialize_cert(cert)


def _analyze_function(elf: ElfImage, fs: FuncSpec, fmap: Dict[int, FuncSpec],
                      entries_map: Dict[int, List[int]], hints: Dict[int, List[int]],
                      probe_policy: str) -> FuncCert:
    mid = fs.mir_id
    buf = elf.exec_bytes(fs.entry, fs.size)
    if buf is None:
        raise AnalyzerFailure("elf", "function region not in PF_X segment", (mid, fs.entry))
    instrs, derr = decode_region(fs.entry, buf)
    if derr is not None:
        raise AnalyzerFailure(derr.code, derr.detail, (mid, getattr(derr, "pc", fs.entry)))
    n = len(instrs)
    starts = [i.pc for i in instrs]
    idx_by_pc = {pc: k for k, pc in enumerate(starts)}
    by_pc = {i.pc: i for i in instrs}

    # CFG successors (validates decode_mid)
    succ: List[List[int]] = []
    for idx, ins in enumerate(instrs):
        succ.append(_func_successors(ins, idx, n, starts, fs, instrs, elf, entries_map))

    # matched mov rsp,reg frame restores (shared checker matcher)
    incoming = _incoming_targets(instrs, fs.entry, fs.size, elf)
    rbp_gaps = _rbp_gap_map(instrs, fs.entry, fs.size, incoming)
    lea_extra: Dict[str, set] = {}
    lea_accesses = _resolve_lea_accesses(instrs, incoming, lea_extra)
    indexed_stack = lea_extra.get("indexed", set())
    escaped_reads = lea_extra.get("escaped_reads", set())
    restores: Dict[int, Tuple[str, int, int]] = {}
    for idx, ins in enumerate(instrs):
        if ins.cls == "NonConstRsp" and ins.form == "mov_rsp_reg":
            m = _match_frame_restore(instrs, idx, fs.entry, fs.size, incoming, rbp_gaps,
                                     lea_accesses)
            if m is not None:
                restores[ins.pc] = m
    rbp_fallbacks: Dict[int, int] = {}
    for idx, ins in enumerate(instrs):
        if ins.cls == "LeaRspRbp":
            eff = _match_rbp_lea_origin(instrs, idx, fs.entry, fs.size, incoming)
            if eff is not None:
                rbp_fallbacks[ins.pc] = eff

    # ---- phase 1: reachable fixpoint from entry (Bot elsewhere) ----
    state = {}  # pc -> (rsp_lo, rsp_hi, rbp_interval_or_None)
    entry_pc = starts[0]
    state[entry_pc] = (0, 0, None)
    updates: Dict[int, int] = {}
    work = [entry_pc]
    inq = {entry_pc}
    step_budget = 20_000_000
    steps = 0
    while work:
        pc = work.pop()
        inq.discard(pc)
        steps += 1
        if steps > step_budget:
            raise AnalyzerFailure("resource_limit", "dataflow step budget", (mid, pc))
        idx = idx_by_pc[pc]
        out = _transfer_out(instrs[idx], state[pc], restores.get(pc),
                            rbp_fallbacks.get(pc), rbp_gaps[idx])
        for s in succ[idx]:
            cur = state.get(s)
            if cur is None:
                new = out
            else:
                new = _join_state(cur, out)
                if new != cur:
                    updates[s] = updates.get(s, 0) + 1
                    if updates[s] > WIDEN_AFTER:
                        new = _widen_state(cur, new)
                        updates[s] = 0
            if new != cur:
                state[s] = new
                if s not in inq:
                    work.append(s)
                    inq.add(s)

    # ---- phase 2: completion: every decoded pc gets a claim forming a post-fixpoint ----
    claimed = {pc: state.get(pc, (0, 0, None)) for pc in starts}
    for _round in range(20000):
        changed = False
        for idx, pc in enumerate(starts):
            out = _transfer_out(instrs[idx], claimed[pc], restores.get(pc),
                                rbp_fallbacks.get(pc), rbp_gaps[idx])
            for s in succ[idx]:
                cur = claimed[s]
                new = _join_state(cur, out)
                if new != cur:
                    claimed[s] = new
                    changed = True
        if not changed:
            break
    else:
        raise AnalyzerFailure("resource_limit", "completion pass did not converge", (mid, entry_pc))

    # ---- phase 3: validate preconditions, compute targets and phi ----
    has_call = any(i.cls in ("CallRel", "CallInd") for i in instrs)
    targets: Dict[int, List[int]] = {}
    req_bound = [8]  # frame_bound >= 8 always

    # simple linear provenance for register-indirect targets
    prov: Dict[str, List[int]] = {}
    pending_failure: Optional[AnalyzerFailure] = None

    for idx, ins in enumerate(instrs):
        pc = ins.pc
        lo, hi, rbp = claimed[pc]
        at = (mid, pc)

        # Any GPR write invalidates a previously recorded pointer provenance
        # for that register (the raw 64-bit mov load below re-establishes it).
        for r in _written_gprs(ins):
            prov.pop(r, None)

        if pc in indexed_stack:
            raise AnalyzerFailure("indexed_stack_access",
                                  "indexed memory operand through lea-derived stack address", at)
        if pc in escaped_reads:
            raise AnalyzerFailure("stack_ptr_escape",
                                  "memory read after stack-derived pointer stored to non-stack memory", at)

        if ins.cls == "Neutral":
            la = lea_accesses.get(pc)
            if la is not None:
                red_zone = False
                if la.base == "rbp":
                    if rbp is None:
                        gap = rbp_gaps[idx]
                        if gap is None:
                            raise AnalyzerFailure("fp_unknown",
                                                  "lea-derived rbp-based stack access while rbp Top", at)
                        eff = gap + la.disp
                        loD, hiD = lo - eff, hi - eff
                        red_zone = eff < 0
                    else:
                        loD, hiD = rbp[0] - la.disp, rbp[1] - la.disp
                else:
                    loD, hiD = lo - la.disp, hi - la.disp
                    red_zone = la.disp < 0
                if not _store_access_ok(la.is_write, la.is_read, la.width, loD, hiD,
                                        la.store_reg):
                    raise AnalyzerFailure("access_above_entry",
                                          "lea-derived stack store above entry_rsp", at)
                bound = hiD + la.width
                req_bound.append(max(0, bound))
                if red_zone and has_call:
                    raise AnalyzerFailure("red_zone_call",
                                          "lea-derived rsp access negative displacement with call", at)
            if (ins.raw_load and ins.width == 8 and ins.mem_kind == "mem_rip"
                    and ins.dest_reg and ins.rip_disp is not None):
                slot = pc + ins.length + ins.rip_disp
                val = _ro_pointer(elf, slot)
                if val is not None and val in entries_map:
                    prov[ins.dest_reg] = sorted(entries_map[val])
            continue

        if ins.cls == "OtherRbpWrite":
            la = lea_accesses.get(pc)
            red_zone = False
            has_access = False
            if la is not None:
                has_access = True
                if la.base == "rbp":
                    if rbp is None:
                        gap = rbp_gaps[idx]
                        if gap is None:
                            raise AnalyzerFailure("fp_unknown",
                                                  "lea-derived rbp-based stack access while rbp Top", at)
                        eff = gap + la.disp
                        loD, hiD = lo - eff, hi - eff
                        red_zone = eff < 0
                    else:
                        loD, hiD = rbp[0] - la.disp, rbp[1] - la.disp
                else:
                    loD, hiD = lo - la.disp, hi - la.disp
                    red_zone = la.disp < 0
                access_w, access_r = la.is_write, la.is_read
                access_wd, access_sr = la.width, la.store_reg
            elif (ins.base in ("rsp", "rbp") and ins.width > 0
                  and (ins.is_read or ins.is_write)):
                has_access = True
                if ins.base == "rbp":
                    if rbp is None:
                        gap = rbp_gaps[idx]
                        if gap is None:
                            raise AnalyzerFailure("fp_unknown", "rbp Top; rbp-based access unsupported", at)
                        eff = gap + ins.disp
                        loD, hiD = lo - eff, hi - eff
                        red_zone = eff < 0
                    else:
                        loD, hiD = rbp[0] - ins.disp, rbp[1] - ins.disp
                else:
                    loD, hiD = lo - ins.disp, hi - ins.disp
                    red_zone = ins.disp < 0
                access_w, access_r = ins.is_write, ins.is_read
                access_wd, access_sr = ins.width, ins.store_reg
            if has_access:
                if not _store_access_ok(access_w, access_r, access_wd, loD, hiD,
                                        access_sr):
                    raise AnalyzerFailure("access_above_entry",
                                          "OtherRbpWrite memory access above entry_rsp", at)
                req_bound.append(max(0, hiD + access_wd))
                if red_zone and has_call:
                    raise AnalyzerFailure("red_zone_call",
                                          "OtherRbpWrite memory access negative displacement with call", at)
            continue

        if ins.cls == "LeaStackAddr":
            continue

        if ins.cls == "NonConstRsp":
            rest = restores.get(pc)
            if rest is None:
                raise AnalyzerFailure("unsupported_dynamic",
                                      f"non-constant rsp write ({ins.form}) at {pc:#x}", at)
            base, disp, _lea_pc = rest
            if base == "rsp":
                if disp >= 0:
                    if disp > lo:
                        raise AnalyzerFailure("rsp_underflow", "matched mov rsp,reg raises above entry", at)
                else:
                    if hi + (-disp) > MAX_PHI:
                        raise AnalyzerFailure("interval", "matched mov rsp,reg overflow", at)
            else:
                if rbp is None:
                    gap = rbp_gaps[idx]
                    if gap is None:
                        raise AnalyzerFailure("fp_unknown", "matched mov rsp,reg uses rbp while rbp Top", at)
                    eff = gap + disp
                    nl, nh = lo - eff, hi - eff
                else:
                    nl, nh = rbp[0] - disp, rbp[1] - disp
                if nl < 0:
                    raise AnalyzerFailure("rsp_underflow", "matched mov rsp,reg from rbp raises above entry", at)
                if nh > MAX_PHI:
                    raise AnalyzerFailure("interval", "matched mov rsp,reg from rbp overflow", at)
            continue

        if ins.cls == "Guard":
            continue

        if ins.cls == "StackOp":
            red_zone = False
            if ins.base == "rbp":
                if rbp is None:
                    gap = rbp_gaps[idx]
                    if gap is None:
                        raise AnalyzerFailure("fp_unknown", "rbp Top; rbp-based access unsupported", at)
                    eff = gap + ins.disp
                    loD, hiD = lo - eff, hi - eff
                    red_zone = eff < 0
                else:
                    loD, hiD = rbp[0] - ins.disp, rbp[1] - ins.disp
            else:
                loD, hiD = lo - ins.disp, hi - ins.disp
                red_zone = ins.disp < 0
            if not _store_access_ok(ins.is_write, ins.is_read, ins.width, loD, hiD,
                                    ins.store_reg):
                raise AnalyzerFailure("access_above_entry", "store above entry_rsp", at)
            bound = hiD + ins.width
            req_bound.append(max(0, bound))
            if red_zone and has_call:
                raise AnalyzerFailure("red_zone_call", "rsp-relative negative displacement with call", at)
            continue

        if ins.cls == "Push":
            la = lea_accesses.get(pc)
            if la is not None:
                # constant-index folded [base+index*scale] memory source
                red_zone = False
                if la.base == "rbp":
                    if rbp is None:
                        gap = rbp_gaps[idx]
                        if gap is None:
                            raise AnalyzerFailure("fp_unknown",
                                                  "lea-derived rbp-based stack access while rbp Top", at)
                        eff = gap + la.disp
                        loD, hiD = lo - eff, hi - eff
                        red_zone = eff < 0
                    else:
                        loD, hiD = rbp[0] - la.disp, rbp[1] - la.disp
                else:
                    loD, hiD = lo - la.disp, hi - la.disp
                    red_zone = la.disp < 0
                if not _store_access_ok(la.is_write, la.is_read, la.width, loD, hiD,
                                        la.store_reg):
                    raise AnalyzerFailure("access_above_entry",
                                          "lea-derived stack store above entry_rsp", at)
                req_bound.append(max(0, hiD + la.width))
                if red_zone and has_call:
                    raise AnalyzerFailure("red_zone_call",
                                          "push memory read negative displacement with call", at)
            elif ins.is_read and ins.base in ("rsp", "rbp"):
                red_zone = False
                if ins.base == "rbp":
                    if rbp is None:
                        gap = rbp_gaps[idx]
                        if gap is None:
                            raise AnalyzerFailure("fp_unknown", "push [rbp+disp] while rbp Top", at)
                        eff = gap + ins.disp
                        loD, hiD = lo - eff, hi - eff
                        red_zone = eff < 0
                    else:
                        loD, hiD = rbp[0] - ins.disp, rbp[1] - ins.disp
                else:
                    loD, hiD = lo - ins.disp, hi - ins.disp
                    red_zone = ins.disp < 0
                req_bound.append(max(0, hiD + 8))
                if red_zone and has_call:
                    raise AnalyzerFailure("red_zone_call",
                                          "push memory read negative displacement with call", at)
            req_bound.append(hi + 16)
            continue
        if ins.cls == "Pop":
            if lo < 8:
                raise AnalyzerFailure("rsp_underflow", "pop at depth < 8", at)
            la = lea_accesses.get(pc)
            if la is not None:
                # lea-derived / constant-index folded memory destination:
                # pop computes the destination EA after rsp += 8.  Defer a
                # failure to the end of the pass so existing later restore /
                # dynamic failures keep precedence; it is still raised if the
                # function has no earlier failure.
                try:
                    red_zone = False
                    if la.base == "rsp":
                        disp = la.disp - 8
                        loD = (lo - 8) - disp
                        hiD = (hi - 8) - disp
                        red_zone = disp < 0
                    else:
                        if rbp is None:
                            gap = rbp_gaps[idx]
                            if gap is None:
                                raise AnalyzerFailure("fp_unknown",
                                                      "lea-derived rbp-based stack access while rbp Top", at)
                            eff = (gap - 8) + la.disp
                            loD, hiD = (lo - 8) - eff, (hi - 8) - eff
                            red_zone = eff < 0
                        else:
                            loD, hiD = rbp[0] - la.disp, rbp[1] - la.disp
                    if not _store_access_ok(la.is_write, la.is_read, la.width, loD, hiD,
                                            la.store_reg):
                        raise AnalyzerFailure("access_above_entry",
                                              "lea-derived stack store above entry_rsp", at)
                    req_bound.append(max(0, hiD + la.width))
                    if red_zone and has_call:
                        raise AnalyzerFailure("red_zone_call",
                                              "pop memory store negative displacement with call", at)
                except AnalyzerFailure as exc:
                    if la.base != "rbp":
                        raise
                    if pending_failure is None:
                        pending_failure = exc
            elif ins.base in ("rsp", "rbp"):
                red_zone = False
                if ins.base == "rsp":
                    loD = (lo - 8) - ins.disp
                    hiD = (hi - 8) - ins.disp
                    red_zone = ins.disp < 0
                else:
                    if rbp is None:
                        gap = rbp_gaps[idx]
                        if gap is None:
                            raise AnalyzerFailure("fp_unknown", "pop [rbp+disp] while rbp Top", at)
                        eff = gap + ins.disp
                        loD, hiD = lo - eff, hi - eff
                        red_zone = eff < 0
                    else:
                        loD, hiD = rbp[0] - ins.disp, rbp[1] - ins.disp
                if not _store_access_ok(True, False, 8, loD, hiD, None):
                    raise AnalyzerFailure("access_above_entry", "pop memory store above entry", at)
                req_bound.append(max(0, hiD + 8))
                if red_zone and has_call:
                    raise AnalyzerFailure("red_zone_call",
                                          "pop memory store negative displacement with call", at)
            req_bound.append(hi + 8)
            continue
        if ins.cls == "Leave":
            if rbp is None:
                gap = rbp_gaps[idx]
                if gap is None:
                    raise AnalyzerFailure("fp_unknown", "leave while rbp is Top", at)
                rbp_lo = lo - gap
                rbp_hi = hi - gap
            else:
                rbp_lo, rbp_hi = rbp
            if rbp_lo < 8:
                raise AnalyzerFailure("rsp_underflow", "leave pop rbp at depth < 8", at)
            if rbp_hi - 8 > MAX_PHI:
                raise AnalyzerFailure("interval", "leave depth > MAX_PHI", at)
            req_bound.append(rbp_hi + 8)
            continue
        if ins.cls == "SubRspImm":
            imm = ins.imm or 0
            if hi + imm > MAX_PHI:
                raise AnalyzerFailure("interval", "hi + imm > MAX_PHI", at)
            continue
        if ins.cls == "AddRspImm":
            imm = ins.imm or 0
            if imm > lo:
                raise AnalyzerFailure("rsp_underflow", "add rsp exceeds lo", at)
            continue
        if ins.cls == "LeaRsp":
            disp = ins.imm or 0
            if disp >= 0:
                if disp > lo:
                    raise AnalyzerFailure("rsp_underflow", "lea rsp raises above entry", at)
            else:
                if hi + (-disp) > MAX_PHI:
                    raise AnalyzerFailure("interval", "lea rsp overflow", at)
            continue
        if ins.cls == "LeaRspRbp":
            if rbp is None:
                eff = rbp_fallbacks.get(pc)
                if eff is None:
                    raise AnalyzerFailure("fp_unknown",
                                          "lea rsp,[rbp+disp] while rbp is Top", at)
                nl, nh = lo - eff, hi - eff
            else:
                disp = ins.imm or 0
                nl, nh = rbp[0] - disp, rbp[1] - disp
            if nl < 0:
                raise AnalyzerFailure("rsp_underflow", "lea rsp,[rbp+disp] raises above entry", at)
            if nh > MAX_PHI:
                raise AnalyzerFailure("interval", "lea rsp,[rbp+disp] overflow", at)
            continue
        if ins.cls == "LeaRbp":
            disp = ins.imm or 0
            nl, nh = lo - disp, hi - disp
            if (nl >= 0 and nh >= 0) and nh > MAX_PHI:
                raise AnalyzerFailure("interval", "rbp interval > MAX_PHI", at)
            continue
        if ins.cls in ("MovRbpRsp", "OtherRbpWrite"):
            continue

        if ins.cls == "CallRel":
            target = pc + ins.length + (ins.imm or 0)
            if target not in entries_map:
                raise AnalyzerFailure("target_unknown", f"call target {target:#x} not an entry", at)
            if lo != hi:
                raise AnalyzerFailure("rsp_not_exact", f"call at non-exact depth [{lo},{hi}]", at)
            if lo % 16 != 8:
                raise AnalyzerFailure("align", f"call depth {lo} not 8 mod 16", at)
            req_bound.append(lo + 8)
            continue

        if ins.cls in ("CallInd", "JmpInd"):
            tids = _resolve_indirect(elf, fs, ins, starts, entries_map, hints, prov, at)
            if not tids:
                raise AnalyzerFailure("unsupported_indirect", "cannot bound indirect target", at)
            targets[pc] = sorted(set(tids))
            if ins.cls == "CallInd":
                if ins.mem_kind == "mem_stack":
                    if ins.base == "rbp":
                        if rbp is None:
                            gap = rbp_gaps[idx]
                            if gap is None:
                                raise AnalyzerFailure("fp_unknown", "rbp Top", at)
                            eff = gap + ins.disp
                            loD, hiD = lo - eff, hi - eff
                        else:
                            loD, hiD = rbp[0] - ins.disp, rbp[1] - ins.disp
                    else:
                        loD, hiD = lo - ins.disp, hi - ins.disp
                    req_bound.append(max(0, hiD + 8))
                if lo != hi:
                    raise AnalyzerFailure("rsp_not_exact", f"indirect call at non-exact depth [{lo},{hi}]", at)
                if lo % 16 != 8:
                    raise AnalyzerFailure("align", f"indirect call depth {lo} not 8 mod 16", at)
                req_bound.append(lo + 8)
            else:
                # tail jump exactness if it targets another function; jump-table intra targets are not synthesized
                if ins.mem_kind in ("reg", "mem_other") or (ins.mem_kind == "mem_rip" and _indirect_is_external(elf, ins, entries_map)):
                    if lo != hi:
                        raise AnalyzerFailure("rsp_not_exact", "indirect tail jmp non-exact", at)
                    if lo != 0:
                        raise AnalyzerFailure("tail_call", f"indirect tail jmp at depth {lo}", at)
            continue

        if ins.cls == "JmpRel":
            target = pc + ins.length + (ins.imm or 0)
            if not (fs.entry <= target < fs.entry + fs.size):
                if target not in entries_map:
                    raise AnalyzerFailure("target_unknown", f"tail jmp target {target:#x} not an entry", at)
                if lo != hi:
                    raise AnalyzerFailure("rsp_not_exact", "tail jmp non-exact", at)
                if lo != 0:
                    raise AnalyzerFailure("tail_call", f"tail jmp at depth {lo}", at)
            continue

        if ins.cls == "Jcc":
            continue

        if ins.cls == "Ret":
            if lo != hi:
                raise AnalyzerFailure("rsp_not_exact", "ret non-exact", at)
            if lo != 0:
                raise AnalyzerFailure("ret_offset", f"ret at depth {lo}", at)
            continue

    if pending_failure is not None:
        raise pending_failure

    # frame bound: max of claimed rsp/rbp upper bounds and all requirements
    rbp_his = [claimed[pc][2][1] for pc in starts if claimed[pc][2] is not None]
    phi = max([8] + [claimed[pc][1] for pc in starts] + rbp_his + req_bound)
    if phi > MAX_PHI:
        raise AnalyzerFailure("interval", "phi exceeds MAX_PHI", (mid, fs.entry))

    pcs = []
    for idx, ins in enumerate(instrs):
        pc = ins.pc
        lo, hi, rbp = claimed[pc]
        t = targets.get(pc)
        if rbp is None:
            pcs.append(PcEntry(pc=pc, lo=lo, hi=hi, targets=t))
        else:
            pcs.append(PcEntry(pc=pc, lo=lo, hi=hi, rbp_lo=rbp[0], rbp_hi=rbp[1], targets=t))

    probes: List[ProbeWitness] = []
    if probe_policy == "explicit":
        for idx, ins in enumerate(instrs):
            lo, hi, rbp = claimed[ins.pc]
            if ins.cls == "Leave":
                drop_amt = _leave_drop_amount(
                    idx, rbp_gaps, lo, hi,
                    rbp[0] if rbp is not None else None,
                    rbp[1] if rbp is not None else None)
            else:
                drop_amt = _static_drop_amount(
                    ins, restores, None, rbp_gaps, idx, lo,
                    rbp[0] if rbp is not None else None,
                    rbp[1] if rbp is not None else None)
            if drop_amt < 4096:
                continue
            # collect maximal consecutive preceding rsp-based stores
            touch_pcs: List[int] = []
            ks: List[int] = []
            j = idx - 1
            while j >= 0:
                q = instrs[j]
                if q.cls != "StackOp" or not q.is_write or q.base != "rsp":
                    break
                qlo, qhi, _qrbp = claimed[q.pc]
                if qlo != qhi:
                    break
                k = qlo - q.disp
                if k <= 0:
                    break
                touch_pcs.append(q.pc)
                ks.append(k)
                j -= 1
            touch_pcs.reverse()
            ks.reverse()
            if not touch_pcs:
                raise AnalyzerFailure("probe", f"no probe stores before drop at {ins.pc:#x}", (mid, ins.pc))
            ok = ks[0] <= 4096 and all(0 < ks[i] - ks[i - 1] <= 4096 for i in range(1, len(ks))) \
                and drop_amt - ks[-1] <= 4096
            if not ok:
                raise AnalyzerFailure("probe", f"probe stores before {ins.pc:#x} do not satisfy gaps", (mid, ins.pc))
            probes.append(ProbeWitness(drop_pc=ins.pc, touch_pcs=touch_pcs, ks=ks))

    return FuncCert(mir_id=mid, entry=fs.entry, size=fs.size, frame_bound=phi,
                    pcs=pcs, probes=probes, dynamic=[])


def _indirect_is_external(elf: ElfImage, ins: Instr, entries_map: Dict[int, List[int]]) -> bool:
    if ins.mem_kind != "mem_rip":
        return False
    val = _ro_pointer(elf, ins.pc + ins.length + (ins.rip_disp or 0))
    return val in entries_map if val is not None else False


def _resolve_indirect(elf: ElfImage, fs: FuncSpec, ins: Instr, starts: List[int],
                      entries_map: Dict[int, List[int]], hints: Dict[int, List[int]],
                      prov: Dict[str, List[int]], at) -> List[int]:
    pc = ins.pc
    if pc in hints:
        return list(hints[pc])
    if ins.mem_kind == "mem_rip":
        val = _ro_pointer(elf, pc + ins.length + (ins.rip_disp or 0))
        if val is None:
            raise AnalyzerFailure("unsupported_indirect", "pointer slot not statically readable", at)
        if val in entries_map:
            return list(entries_map[val])
        if ins.cls == "JmpInd" and val in starts:
            return [fs.mir_id]
        raise AnalyzerFailure("target_closure",
                              f"indirect pointer {val:#x} matches no certified entry or target", at)
    if ins.mem_kind == "reg":
        reg = ins.reg or ""
        if reg in prov:
            return list(prov[reg])
        raise AnalyzerFailure("unsupported_indirect", f"register {reg} has no resolvable pointer provenance", at)
    raise AnalyzerFailure("unsupported_indirect", f"indirect operand kind {ins.mem_kind} not resolvable", at)
