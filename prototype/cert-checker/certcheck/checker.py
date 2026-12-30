"""Checker V(E, C) for the rq1-stack-cert/1 prototype.

Design reference: certificate-checker-design-2026-12-23.md section 2, with the
corrected budget arithmetic of esig-probing-memo-2026-12-23.md section 3/4 and
runtime-handshake-impl-2026-12-23.md:

    reserve == 4112
    E_rt >= 16                       (E_rt^A = 16 + X_rt; reserve NOT included)
    threshold == B_root + E_rt + E_sig  (checked, <= 2^63 - 1)
    main entry rsp = S0 - 8          (L3 Handshake_code concern, not V)

probe_policy: "claim" (default; P1 + P2 move-first window, probes must be [])
              "explicit" (P1 + P2 + P3 page-probe witnesses)
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

from .canonical import (
    DynEntry, FuncCert, PcEntry, ProbeWitness, StackCert, FORMAT_V1,
    parse_cert, serialize_cert,
)
from .decode import Instr, decode_region
from .elf import ElfImage, parse_elf
from .errors import At, Reject, Verdict, accept, reject

# ---- resource bounds (section 2.8, frozen for this prototype) ----------------

MAX_IMAGE_BYTES = 1 << 30
MAX_CERT_BYTES = 64 << 20
MAX_FUNCTIONS = 1 << 20
MAX_INSTR_FUNC = 1 << 20
MAX_INSTR_TOTAL = 1 << 26
MAX_FUNC_BYTES = 64 << 20
MAX_PHI = 1 << 40
MAX_ADDR = 1 << 40
MAX_TARGETS = 65536
MAX_PROBES = 65536
MAX_TOUCH = 4096
MAX_DYN = 65536
MAX_B = 1 << 40
MAX_THRESHOLD = (1 << 63) - 1

RESERVE = 4112
MIN_E_RT = 16

# Callee-saved GPRs whose 8-byte pure store is accepted as an above-entry
# frame save (Rattle prologue shape mov [rsp+8],rbp and siblings).
FRAME_SAVE_REGS = frozenset(("rbp", "rbx", "r12", "r13", "r14", "r15"))
FRAME_RESTORE_LOOKBACK = 64


@dataclass(frozen=True)
class LeaAccess:
    """Resolved stack access through a lea-derived (or mov-copied) GPR base."""
    base: str
    disp: int
    width: int
    is_write: bool
    is_read: bool
    dest_reg: Optional[str] = None
    store_reg: Optional[str] = None


@dataclass
class _FuncState:
    cert: FuncCert
    instrs: List[Instr]
    by_pc: Dict[int, Instr]
    idx_by_pc: Dict[int, int]
    dyn_map: Dict[int, DynEntry]
    has_call: bool
    restores: Dict[int, Tuple[str, int, int]] = field(default_factory=dict)
    rbp_fallback: Dict[int, int] = field(default_factory=dict)
    lea_accesses: Dict[int, LeaAccess] = field(default_factory=dict)
    rbp_gaps: List[Optional[int]] = field(default_factory=list)
    w_max: int = 0


@dataclass
class _Ctx:
    elf: ElfImage
    funcs_by_id: Dict[int, FuncCert]
    entries_map: Dict[int, List[int]]       # entry vaddr -> [mir_id...]
    branch_map: Dict[int, List[Tuple[int, int]]] = field(default_factory=dict)

    def add_branch_target(self, target_addr: int, mir_id: int, pc: int) -> None:
        self.branch_map.setdefault(target_addr, []).append((mir_id, pc))


# ---- small helpers -----------------------------------------------------------

def _rbp_of(p: PcEntry) -> Optional[Tuple[int, int]]:
    if p.rbp_lo is None:
        return None
    return (p.rbp_lo, p.rbp_hi)


def _contains(claim: PcEntry, out_lo: int, out_hi: int, out_rbp: Optional[Tuple[int, int]]) -> bool:
    """claimed state contains the transferred state (interval subset; rbp Top rules)."""
    if claim.lo > out_lo or out_hi > claim.hi:
        return False
    cr = _rbp_of(claim)
    if out_rbp is None:
        # Top (unknown rbp) is contained only by a claimed Top (absent fields)
        return cr is None
    if cr is None:
        # a concrete rbp interval is contained by claimed Top
        return True
    return cr[0] <= out_rbp[0] and out_rbp[1] <= cr[1]


def _child_instrs_next_exists(idx: int, n: int) -> bool:
    return idx + 1 < n


def _store_access_ok(is_write: bool, is_read: bool, width: int, loD: int,
                     hiD: int, store_reg: Optional[str]) -> bool:
    """Return True iff a stack store stays outside the caller return slot.

    Access interval is the checker's abstract depth interval [D, D+width) with
    D in [loD, hiD] over the claimed rsp interval.  A store is admissible when:
      * it is a single 8-byte pure store of a callee-saved GPR and the whole
        interval lies strictly above depth 0 (hiD + width <= 0): the Rattle
        above-entry frame save (mov [rsp+8],rbp); or
      * loD >= 8: entirely below the entry return-address slot [0, 8).
    Stores that touch depths 0..7 (the return-address slot) or above-entry
    non-save stores are rejected as access_above_entry.
    """
    if not is_write:
        return True
    if hiD + width <= 0:
        return (not is_read and width == 8 and store_reg in FRAME_SAVE_REGS)
    return loD >= 8


def _incoming_targets(instrs: List[Instr], entry: int, size: int,
                      elf: Optional[ElfImage] = None) -> Set[int]:
    """Intra-function branch targets (direct and resolved jump-table slots)."""
    inc: Set[int] = set()
    end = entry + size
    for ins in instrs:
        if ins.cls in ("Jcc", "JmpRel"):
            t = ins.pc + ins.length + (ins.imm or 0)
            if entry <= t < end:
                inc.add(t)
        elif ins.cls == "JmpInd" and ins.mem_kind == "mem_rip" and elf is not None:
            slot = ins.pc + ins.length + (ins.rip_disp or 0)
            val = _ro_pointer(elf, slot)
            if val is not None and entry <= val < end:
                inc.add(val)
    return inc


def _store_hits_slot(q: Instr, base: str, disp: int, width: int) -> Optional[bool]:
    """For a pure stack store q, test overlap with slot [base+disp, +width).

    True = overlaps, False = provably disjoint (same base), None = base differs
    (cannot decide conservatively).
    """
    if q.base != base:
        return None
    qlo, qhi = q.disp, q.disp + max(q.width, 1)
    slo, shi = disp, disp + width
    return not (qhi <= slo or shi <= qlo)


def _written_gprs(ins: Instr) -> Tuple[str, ...]:
    """GPRs possibly written by ins (for LeaStackAddr provenance invalidation)."""
    out: List[str] = []
    if ins.cls == "Pop" and ins.reg:
        out.append(ins.reg)
    if ins.cls in ("MovRbpRsp", "LeaRbp", "OtherRbpWrite"):
        out.append("rbp")
    if ins.cls == "NonConstRsp":
        out.append("rsp")
    if ins.cls == "Leave":
        out.extend(("rsp", "rbp"))
    if ins.dest_reg:
        out.append(ins.dest_reg)
    if ins.writes_rbp and ins.dest_reg != "rbp":
        out.append("rbp")
    out.extend(ins.extra_writes)
    return tuple(out)


def _provenance_adjustment(ins: Instr) -> Optional[Tuple[str, int]]:
    """(reg, signed delta) for an exact 64-bit self adjustment preserving provenance.

    Only pure register forms decoded as Neutral with arith metadata qualify:
    add/sub reg,imm32/imm8, lea reg,[reg+k], inc/dec reg (64-bit only).
    Exact 64-bit identity operations (and -, or/xor 0, shift/rotate by a
    masked-zero count, imul r,r,1) are zero adjustments as well.
    """
    if (ins.cls == "Neutral" and ins.arith_op in ("add", "sub", "inc", "dec", "lea")
            and ins.dest_reg and ins.dest_reg not in ("rsp", "rbp")
            and not ins.extra_writes and not ins.is_read and not ins.is_write
            and ins.base_reg is None):
        return ins.dest_reg, ins.arith_imm
    if (ins.cls == "Neutral" and ins.dest_reg
            and ins.dest_reg not in ("rsp", "rbp")
            and not ins.extra_writes and not ins.is_read and not ins.is_write
            and ins.base_reg is None and ins.const_width == 8
            and ins.const_src is None):
        op = ins.const_op
        if op in ("or", "xor") and ins.const_arg == 0:
            return ins.dest_reg, 0
        if op == "and" and ins.const_arg == -1:
            return ins.dest_reg, 0
        if op in ("shl", "shr", "sal", "sar", "rol", "ror") \
                and ins.const_arg is not None and (ins.const_arg & 0x3F) == 0:
            return ins.dest_reg, 0
    if (ins.cls == "Neutral" and ins.const_op == "imul3"
            and ins.dest_reg and ins.dest_reg not in ("rsp", "rbp")
            and not ins.extra_writes and not ins.is_read and not ins.is_write
            and ins.base_reg is None and ins.const_width == 8
            and ins.const_src == ins.dest_reg and ins.const_arg == 1):
        return ins.dest_reg, 0
    return None


def _provenance_copy(ins: Instr) -> Optional[Tuple[str, str]]:
    """(dest, src) for a pure 64-bit reg-reg mov copying provenance."""
    if (ins.cls == "Neutral" and ins.src_reg and ins.dest_reg
            and ins.dest_reg not in ("rsp", "rbp")
            and not ins.extra_writes and not ins.is_read and not ins.is_write
            and ins.base_reg is None and ins.arith_op is None):
        return ins.dest_reg, ins.src_reg
    return None


def _rbp_gap_map(instrs: List[Instr], entry: int, size: int,
                 incoming: Set[int]) -> List[Optional[int]]:
    """Track rbp - rsp (address gap) on straight-line fall-through segments.

    Known after in-block mov rbp,rsp / lea rbp,[rsp+d] and through exact rsp
    depth changes (push/pop/sub/add/lea rsp, lea rsp,[rbp+d]).  Reset to None
    at incoming intra-function branch targets, rbp writes without a statically
    known gap, unknown rsp writes, calls and control-transfer terminators.
    """
    gaps: List[Optional[int]] = []
    gap: Optional[int] = None
    for ins in instrs:
        if ins.pc == entry or ins.pc in incoming:
            gap = None
        gaps.append(gap)
        cls = ins.cls
        if cls == "MovRbpRsp":
            gap = 0
        elif cls == "LeaRbp":
            gap = ins.imm or 0
        elif cls == "LeaRspRbp":
            gap = -(ins.imm or 0)
        elif cls in ("OtherRbpWrite", "CallRel", "CallInd", "Ret", "JmpRel", "JmpInd",
                     "Leave"):
            gap = None
        elif cls == "NonConstRsp":
            gap = None
        elif cls == "StackOp":
            if ins.writes_rbp:
                gap = None
        elif cls == "Pop":
            if ins.reg in ("rbp", "rsp"):
                gap = None
            elif gap is not None:
                gap -= 8
        elif cls == "Push":
            if gap is not None:
                gap += 8
        elif cls == "SubRspImm":
            if gap is not None:
                gap += ins.imm or 0
        elif cls == "AddRspImm":
            if gap is not None:
                gap -= ins.imm or 0
        elif cls == "LeaRsp":
            if gap is not None:
                gap -= ins.imm or 0
    return gaps


def _s64(v: int) -> int:
    """Signed 64-bit two's-complement representative of an address offset.

    x86-64 effective-address arithmetic is modulo 2^64; reducing a folded
    displacement to its signed 64-bit representative keeps the depth
    arithmetic exact relative to the base (large magnitudes still fall outside
    frame_bound or above entry and are rejected / treated as reads above entry
    exactly like the same offset encoded directly).
    """
    v &= (1 << 64) - 1
    return v - (1 << 64) if v >= (1 << 63) else v


def _const_result(ins: Instr, consts: Dict[str, int]) -> Optional[int]:
    """Exact unsigned 64-bit value produced by a tracked const_op, or None.

    Conservative: arithmetic overflowing/underflowing the operand width and
    shifts moving bits out of the width are dropped (unknown), as are copies
    from non-constant sources.  32-bit results are zero-extended.  Round 8:
    and/or/xor work on the low operand-width bits of both tracked operands
    (immediate const_arg masked to width); not is the exact width-wise
    complement; neg is exact modulo width except min-int (signed overflow),
    which drops to unknown; imul2/imul3 compute the signed product and keep
    it only when it fits the signed operand width (overflow/wrap drops), then
    mask/zero-extend.
    """
    op = ins.const_op
    if op is None or ins.cls != "Neutral":
        return None
    if (ins.extra_writes or ins.is_read or ins.is_write
            or ins.base_reg is not None):
        return None
    dest = ins.dest_reg
    if dest in (None, "rsp", "rbp"):
        return None
    w = ins.const_width
    if w not in (4, 8):
        return None
    mask = (1 << (8 * w)) - 1
    if op == "mov":
        if ins.const_src is None or ins.const_src in ("rsp", "rbp"):
            return None
        if ins.const_src not in consts:
            return None
        return consts[ins.const_src] & mask
    if op == "zero":
        return 0
    if op in ("add", "sub", "inc", "dec"):
        if dest not in consts:
            return None
        a = consts[dest]
        if a > mask:
            return None
        if op in ("add", "inc"):
            res = a + ins.const_arg
        else:
            res = a - ins.const_arg
        if 0 <= res <= mask:
            return res
        return None
    if op in ("and", "or", "xor"):
        a = consts[dest] & mask if dest in consts else None
        if a is None:
            return None
        if ins.const_src is not None:
            if ins.const_src in ("rsp", "rbp") or ins.const_src not in consts:
                return None
            b = consts[ins.const_src] & mask
        else:
            b = ins.const_arg & mask
        if op == "and":
            return a & b
        if op == "or":
            return a | b
        return a ^ b
    if op == "not":
        if dest not in consts:
            return None
        return (~consts[dest]) & mask
    if op == "neg":
        if dest not in consts:
            return None
        a = consts[dest] & mask
        if a == (1 << (8 * w - 1)):
            return None
        return (-a) & mask
    if op in ("imul2", "imul3"):
        bits = 8 * w
        if op == "imul2":
            if (ins.const_src is None or ins.const_src in ("rsp", "rbp")
                    or ins.const_src not in consts or dest not in consts):
                return None
            x = consts[dest] & mask
            y = consts[ins.const_src] & mask
            if y >= (1 << (bits - 1)):
                y -= 1 << bits
        else:
            if (ins.const_src is None or ins.const_src in ("rsp", "rbp")
                    or ins.const_src not in consts):
                return None
            x = consts[ins.const_src] & mask
            y = ins.const_arg
        if x >= (1 << (bits - 1)):
            x -= 1 << bits
        prod = x * y
        if prod < -(1 << (bits - 1)) or prod > (1 << (bits - 1)) - 1:
            return None
        return prod & mask
    if op in ("shl", "shr", "sal", "sar"):
        if dest not in consts:
            return None
        a = consts[dest]
        if a > mask:
            return None
        count = ins.const_arg
        if count < 0 or count >= 8 * w:
            return None
        if op in ("shl", "sal"):
            res = a << count
            return res if 0 <= res <= mask else None
        if op == "shr":
            return a >> count
        # sar: keep only explicitly non-negative bit patterns (sign bit clear)
        if a >= (1 << (8 * w - 1)):
            return None
        return a >> count
    if op in ("rol", "ror"):
        if dest not in consts:
            return None
        a = consts[dest]
        if a > mask:
            return None
        bits = 8 * w
        count = int(ins.const_arg) & (0x3F if w == 8 else 0x1F)
        c = count % bits
        if c == 0:
            return a
        if op == "rol":
            return ((a << c) | (a >> (bits - c))) & mask
        return ((a >> c) | (a << (bits - c))) & mask
    if op in ("movzx", "movsx"):
        if ins.const_src is None or ins.const_src in ("rsp", "rbp"):
            return None
        if ins.const_src not in consts:
            return None
        bits = ins.const_arg
        if bits not in (8, 16, 32) or bits > 8 * w:
            return None
        x = consts[ins.const_src] & ((1 << bits) - 1)
        if op == "movsx" and x >= (1 << (bits - 1)):
            x -= 1 << bits
        return x & mask
    if op == "lea":
        if (ins.const_src is None and ins.const_index is None):
            return None
        total = ins.const_arg
        if ins.const_src is not None:
            if ins.const_src in ("rsp", "rbp") or ins.const_src not in consts:
                return None
            b = consts[ins.const_src]
            if b > mask:
                return None
            total += b
        if ins.const_index is not None:
            if ins.const_index in ("rsp", "rbp") or ins.const_index not in consts:
                return None
            c = consts[ins.const_index]
            if c > mask:
                return None
            prod = c * ins.const_scale
            if prod < 0 or prod > mask:
                return None
            total += prod
        if 0 <= total <= mask:
            return total
        return None
    return None


def _const_cl_updates(ins: Instr, consts: Dict[str, int]) -> Dict[str, int]:
    """Exact result of a tracked 32/64-bit rotate by CL when CL is constant.

    The rotate count is the low byte of rcx (cl) masked per operand width
    (0x1F for 32-bit, 0x3F for 64-bit) and reduced modulo the operand bits;
    a zero count leaves the value unchanged.  Unknown cl/dest kill only.
    """
    op = ins.const_cl
    if op not in ("rol", "ror") or ins.const_op is not None:
        return {}
    if (ins.cls != "Neutral" or ins.extra_writes or ins.is_read or ins.is_write
            or ins.base_reg is not None):
        return {}
    dest = ins.dest_reg
    if dest in (None, "rsp", "rbp") or dest not in consts or "rcx" not in consts:
        return {}
    w = ins.const_width
    if w not in (4, 8):
        return {}
    mask = (1 << (8 * w)) - 1
    a = consts[dest]
    if a > mask:
        return {}
    bits = 8 * w
    count = (consts["rcx"] & 0xFF) & (0x3F if w == 8 else 0x1F)
    c = count % bits
    if c == 0:
        return {dest: a}
    if op == "rol":
        return {dest: ((a << c) | (a >> (bits - c))) & mask}
    return {dest: ((a >> c) | (a << (bits - c))) & mask}


def _const_muldiv_updates(ins: Instr, consts: Dict[str, int]) -> Dict[str, int]:
    """Exact rax/rdx results of 32/64-bit F7 /4-/7 one-operand mul/div ops.

    mul/imul compute the full double-width product (low half -> rax, high half
    -> rdx); 32-bit halves zero-extend each canonical GPR.  div/idiv require a
    nonzero known divisor, divide the exact rdx:rax double-width dividend, drop
    quotient overflow (fits-unchecked / #DE) to unknown, and keep the exact
    quotient/remainder.  All inputs are only read at the operand width (32-bit
    uses the low half of each tracked canonical constant).
    """
    op = ins.const_op
    if op not in ("mul1", "imul1", "div", "idiv"):
        return {}
    if (ins.cls != "Neutral" or ins.is_read or ins.is_write
            or ins.base_reg is not None or ins.dest_reg != "rax"
            or ins.extra_writes != ("rdx",)):
        return {}
    src = ins.const_src
    if src in (None, "rsp", "rbp") or src not in consts:
        return {}
    w = ins.const_width
    if w not in (4, 8) or "rax" not in consts:
        return {}
    bits = 8 * w
    mask = (1 << bits) - 1
    a = consts["rax"] & mask
    b = consts[src] & mask
    if op == "mul1":
        prod = a * b
        return {"rax": prod & mask, "rdx": (prod >> bits) & mask}
    if op == "imul1":
        sa = a - (1 << bits) if a >= (1 << (bits - 1)) else a
        sb = b - (1 << bits) if b >= (1 << (bits - 1)) else b
        prod = sa * sb
        return {"rax": prod & mask, "rdx": (prod >> bits) & mask}
    if "rdx" not in consts:
        return {}
    hi = consts["rdx"] & mask
    if op == "div":
        if b == 0:
            return {}
        dividend = (hi << bits) | a
        q, r = divmod(dividend, b)
        if q > mask:
            return {}
        return {"rax": q, "rdx": r}
    if b == 0:
        return {}
    total = (hi << bits) | a
    two_bits = 2 * bits
    if total >= (1 << (two_bits - 1)):
        total -= 1 << two_bits
    sb = b - (1 << bits) if b >= (1 << (bits - 1)) else b
    q = abs(total) // abs(sb)
    if (total < 0) != (sb < 0):
        q = -q
    r = total - q * sb
    half = 1 << (bits - 1)
    if q < -half or q > half - 1:
        return {}
    return {"rax": q & mask, "rdx": r & mask}


def _const_updates(ins: Instr, consts: Dict[str, int]) -> Dict[str, int]:
    """GPR constant updates produced by ins (computed on pre-write consts)."""
    if ins.cls != "Neutral":
        return {}
    if ins.const_cl is not None:
        return _const_cl_updates(ins, consts)
    if ins.const_op in ("mul1", "imul1", "div", "idiv"):
        return _const_muldiv_updates(ins, consts)
    val = _const_result(ins, consts)
    if val is not None and ins.dest_reg not in (None, "rsp", "rbp"):
        return {ins.dest_reg: val}
    return {}


def _resolve_lea_accesses(instrs: List[Instr],
                          incoming: Set[int],
                          extra: Optional[Dict[str, Set[int]]] = None) -> Dict[int, LeaAccess]:
    """Resolve Neutral [reg+k] accesses through active LeaStackAddr provenance.

    Provenance starts at lea reg,[rsp/rbp+disp] / 64-bit mov reg,rsp / mov
    reg,rbp and survives on the straight-line fall-through segment until reg is
    written by anything other than an exact 64-bit self adjustment (add/sub
    reg,imm, lea reg,[reg+k], inc/dec reg) or a 64-bit reg-reg mov copy; an
    rbp write (for rbp-based provenance) or unknown rsp write (for rsp-based
    provenance), an incoming branch target, a call, or a control-transfer
    terminator.  Exact rsp depth changes are tracked; the resolved access
    displacement is relative to rsp at the access pc (rsp-based) or rbp at the
    access pc (rbp-based).  Flags are not provenance state: jcc/guard keep
    fall-through provenance and only their incoming target clears it.

    Intra-block constant tracking: a GPR known to hold an exact unsigned
    64-bit constant from a full-width mov reg,imm (decoder const_imm: imm64
    or sign-extended imm32 for 64-bit moves, zero-extended imm32 for 32-bit
    moves) is tracked on the same straight-line segment, and propagated
    through decoder const_op operations: 64/32-bit reg-reg mov copies, xor/sub
    same-register zero idioms, add/sub/inc/dec reg with imm8/imm32,
    shl/shr/sal/sar reg,imm8 / D1 by-1 (sar only on non-negative bit patterns),
    constant-address lea over known GPR base/index constants, and
    movzx/movsx/movsxd from a register source (32-bit results zero-extend;
    sign extension preserves the exact canonical width).  Round 8 adds
    and/or/xor reg,imm and reg,reg, not/neg reg, and imul r,r/m,imm / imul
    r,r/m (signed overflow and neg min-int drop to unknown).  Arithmetic that
    overflows/underflows the operand width, lea address sums outside the
    operand width, and shifts that move bits out of the width or mask the
    count (count >= width) are conservatively dropped to unknown.  The
    constant state is cleared at incoming branch targets, calls/jumps/rets
    and leave; any other write to the register (including partial-width
    writes, which write the canonical GPR) kills it; constants are never
    tracked through memory or multi-register arithmetic.  Round 10 adds
    rol/ror by imm8/1/CL (CL filters through low byte and width mask) and
    F7 /4-/7 one-operand 32/64-bit mul/imul/div/idiv rax/rdx results computed
    from pre-write constants; quotient overflow and divide-by-zero drop.

    An indexed memory operand (index_reg/scale/sib_base_reg metadata,
    base_reg=None) whose SIB base register holds active provenance and whose
    index register holds a tracked constant c folds c*scale into the effective
    displacement (exact 64-bit signed offset) and resolves to a LeaAccess like
    a non-indexed provenance access (Neutral, Push read, or Pop write); the
    checker and analyzer apply all frame-bound / above-entry / red-zone rules.
    A non-constant index, a provenance index register, or a constant base with
    no provenance keeps the conservative extra["indexed"] rejection below.
    No-base SIB operands [index*scale+disp] (sib_base_reg is None) are not
    folded: a constant index with no provenance base is already an ordinary
    non-stack access, and marking it resolved would suppress the escaped-store/
    escaped-read tracking that must stay armed for non-stack accesses; a
    provenance index register there still adds extra["indexed"].

    When `extra` is supplied, two conservative rejection sets are collected:
      * extra["indexed"]: pcs of indexed memory operands ([base+index*scale]
        or [index*scale+disp], decoded with index_reg/sib_base_reg metadata)
        where the sib base or index GPR holds active LeaStackAddr provenance
        and the access was not resolved by constant-index folding (the offset
        is dynamic, so the access cannot be bounded);
      * extra["escaped_reads"]: pcs of non-stack Neutral memory reads after a
        stack-derived pointer (active provenance present) was stored to
        non-stack memory in the same straight-line segment (the escaped
        pointer could be reloaded into any register).
    """
    lea_map: Dict[int, LeaAccess] = {}
    active: Dict[str, Tuple[str, int, int]] = {}   # reg -> (kind, disp0, rsp_delta)
    consts: Dict[str, int] = {}                    # reg -> exact unsigned 64-bit value
    escaped = False
    rbp_sp = False                                 # rbp statically points into the stack
    stack_tainted = False                          # stack memory may hold a stack pointer
    depth: Optional[int] = 0                       # static rsp depth relative to entry (straight-line)
    rbp_depth: Optional[int] = None                # static stack depth rbp points into (when rbp_sp)
    slot_ranges: List[Tuple[int, int]] = []        # stack depth ranges possibly holding a pointer
    tainted_regs: Set[str] = set()                 # GPRs loaded from possibly pointer-holding stack memory

    def drop_kind(kind: str) -> None:
        for r in [r for r, v in active.items() if v[0] == kind]:
            del active[r]
            if kind in ("rbp", "rsp") and r not in ("rsp", "rbp"):
                tainted_regs.add(r)

    def known_sp(reg: Optional[str]) -> bool:
        if reg is None:
            return False
        if reg == "rsp":
            return True
        if reg == "rbp":
            return rbp_sp
        return reg in active

    def store_value_regs(q: Instr, la: Optional[LeaAccess] = None) -> Tuple[str, ...]:
        regs: List[str] = []
        if la is not None:
            if la.store_reg:
                regs.append(la.store_reg)
        elif q.store_reg:
            regs.append(q.store_reg)
        regs.extend(q.extra_writes)
        return tuple(regs)

    def store_carries_sp(q: Instr, la: Optional[LeaAccess] = None) -> bool:
        return any(known_sp(r) for r in store_value_regs(q, la))

    for ins in instrs:
        if ins.pc in incoming:
            active.clear()
            consts.clear()
            escaped = False
            rbp_sp = False
            stack_tainted = False
            depth = None
            rbp_depth = None
            slot_ranges.clear()
            tainted_regs.clear()
        cls = ins.cls
        resolved = False
        if (cls in ("Neutral", "OtherRbpWrite", "Push", "Pop")
                and ins.base_reg in active
                and ins.width > 0 and (ins.is_read or ins.is_write)):
            kind, disp0, delta = active[ins.base_reg]
            if kind == "rsp":
                lea_map[ins.pc] = LeaAccess("rsp", disp0 + delta + ins.disp,
                                            ins.width, ins.is_write, ins.is_read,
                                            ins.dest_reg, ins.store_reg)
            else:
                lea_map[ins.pc] = LeaAccess("rbp", disp0 + ins.disp,
                                            ins.width, ins.is_write, ins.is_read,
                                            ins.dest_reg, ins.store_reg)
            resolved = True
        elif (cls in ("Neutral", "OtherRbpWrite", "Push", "Pop")
              and ins.index_reg is not None and ins.sib_base_reg is not None
              and ins.base_reg is None and ins.width > 0
              and (ins.is_read or ins.is_write)
              and ins.scale in (1, 2, 4, 8)
              and ins.sib_base_reg != ins.index_reg
              and ins.sib_base_reg in active
              and ins.index_reg in consts and ins.index_reg not in active):
            c = consts[ins.index_reg]
            if 0 <= c < (1 << 64):
                kind, disp0, delta = active[ins.sib_base_reg]
                off = (disp0 + (delta if kind == "rsp" else 0)
                       + ins.disp + c * ins.scale)
                lea_map[ins.pc] = LeaAccess(kind, _s64(off), ins.width,
                                            ins.is_write, ins.is_read,
                                            ins.dest_reg, ins.store_reg)
                resolved = True
        la_here = lea_map.get(ins.pc) if resolved else None
        new_tainted: Set[str] = set()
        if depth is not None:
            def _slot_depths(lo: int, hi: int) -> bool:
                return any(lo < h2 and l2 < hi for (l2, h2) in slot_ranges)

            def _slot_read(lo: int, hi: int, dest: Optional[str]) -> None:
                if dest and dest not in ("rsp", "rbp") and _slot_depths(lo, hi):
                    new_tainted.add(dest)

            def _slot_written(lo: int, hi: int, regs: Tuple[str, ...]) -> None:
                if any(r == "rbp" or known_sp(r) or r in tainted_regs for r in regs):
                    slot_ranges.append((lo, hi))

            if cls == "Push":
                d_after = depth + 8
                if not ins.is_read and ins.reg and (
                        ins.reg == "rbp" or ins.reg in tainted_regs
                        or known_sp(ins.reg)):
                    slot_ranges.append((d_after, d_after + 8))
                elif ins.is_read and ins.base == "rsp":
                    lo = depth - ins.disp
                    if _slot_depths(lo, lo + max(ins.width or 8, 1)):
                        slot_ranges.append((d_after, d_after + 8))
                elif (ins.is_read and ins.base == "rbp" and rbp_sp
                      and rbp_depth is not None):
                    lo = rbp_depth - ins.disp
                    if _slot_depths(lo, lo + max(ins.width or 8, 1)):
                        slot_ranges.append((d_after, d_after + 8))
            elif cls == "Pop":
                popped_tainted = _slot_depths(depth, depth + 8)
                if ins.reg and ins.reg not in ("rbp", "rsp") and not ins.base:
                    if popped_tainted:
                        new_tainted.add(ins.reg)
                elif ins.is_write and ins.base is not None:
                    if popped_tainted:
                        if ins.base == "rsp":
                            d_after = depth - 8
                            lo2 = d_after - ins.disp
                            slot_ranges.append((lo2, lo2 + max(ins.width or 8, 1)))
                        elif ins.base == "rbp":
                            stack_tainted = True
                        else:
                            escaped = True
                elif ins.is_write and ins.base is None and popped_tainted:
                    if ins.mem_kind == "mem_stack":
                        stack_tainted = True
                    else:
                        escaped = True
            if cls == "StackOp" and ins.base == "rsp":
                lo = depth - ins.disp
                hi = lo + max(ins.width, 1)
                if ins.is_write:
                    _slot_written(lo, hi, store_value_regs(ins))
                if ins.is_read:
                    if ins.dest_reg:
                        _slot_read(lo, hi, ins.dest_reg)
                    elif _slot_depths(lo, hi):
                        stack_tainted = True
            elif cls == "StackOp" and ins.base == "rbp":
                if rbp_sp and rbp_depth is not None:
                    lo = rbp_depth - ins.disp
                    hi = lo + max(ins.width, 1)
                    if ins.is_write:
                        _slot_written(lo, hi, store_value_regs(ins))
                    if ins.is_read:
                        if ins.dest_reg:
                            _slot_read(lo, hi, ins.dest_reg)
                        elif _slot_depths(lo, hi):
                            stack_tainted = True
                elif ins.is_write and any(r == "rbp" or known_sp(r)
                                          or r in tainted_regs
                                          for r in store_value_regs(ins)):
                    stack_tainted = True
            elif resolved and la_here is not None and la_here.base == "rsp":
                lo = depth - la_here.disp
                hi = lo + max(la_here.width, 1)
                if la_here.is_write:
                    _slot_written(lo, hi, store_value_regs(ins, la_here))
                if la_here.is_read:
                    if la_here.dest_reg:
                        _slot_read(lo, hi, la_here.dest_reg)
                    elif _slot_depths(lo, hi):
                        stack_tainted = True
            elif resolved and la_here is not None and la_here.base == "rbp":
                if rbp_sp and rbp_depth is not None:
                    lo = rbp_depth - la_here.disp
                    hi = lo + max(la_here.width, 1)
                    if la_here.is_write:
                        _slot_written(lo, hi, store_value_regs(ins, la_here))
                    if la_here.is_read:
                        if la_here.dest_reg:
                            _slot_read(lo, hi, la_here.dest_reg)
                        elif _slot_depths(lo, hi):
                            stack_tainted = True
                elif la_here.is_write and any(
                        r == "rbp" or known_sp(r) or r in tainted_regs
                        for r in store_value_regs(ins, la_here)):
                    stack_tainted = True
        if depth is None and rbp_sp and rbp_depth is not None:
            tracked_rbp = None
            if cls == "StackOp" and ins.base == "rbp":
                tracked_rbp = (ins.disp, max(ins.width, 1), ins.is_read,
                               ins.is_write, ins.dest_reg,
                               store_value_regs(ins))
            elif resolved and la_here is not None and la_here.base == "rbp":
                tracked_rbp = (la_here.disp, max(la_here.width, 1),
                               la_here.is_read, la_here.is_write,
                               la_here.dest_reg,
                               store_value_regs(ins, la_here))
            elif cls == "Push" and ins.is_read and ins.base == "rbp":
                lo = rbp_depth - ins.disp
                hi = lo + max(ins.width or 8, 1)
                if any(lo < h2 and l2 < hi for (l2, h2) in slot_ranges):
                    stack_tainted = True
            if tracked_rbp is not None:
                disp, width, is_read, is_write, dest, regs = tracked_rbp
                lo = rbp_depth - disp
                hi = lo + width
                if is_write and any(r == "rbp" or known_sp(r)
                                    or r in tainted_regs for r in regs):
                    slot_ranges.append((lo, hi))
                if is_read:
                    if (dest and dest not in ("rsp", "rbp")
                            and any(lo < h2 and l2 < hi
                                    for (l2, h2) in slot_ranges)):
                        new_tainted.add(dest)
                    elif (not dest and any(lo < h2 and l2 < hi
                                           for (l2, h2) in slot_ranges)):
                        stack_tainted = True
        if cls == "Push" and not resolved and not ins.is_read and ins.reg:
            if known_sp(ins.reg):
                stack_tainted = True
        if resolved and la_here is not None and la_here.is_write:
            if store_carries_sp(ins, la_here):
                stack_tainted = True
        elif cls == "StackOp" and ins.is_write:
            if store_carries_sp(ins):
                stack_tainted = True
        if extra is not None:
            ptr_regs = [r for r in (ins.sib_base_reg, ins.index_reg, ins.base_reg) if r]
            if ptr_regs and not resolved and any(r in active for r in ptr_regs):
                extra.setdefault("indexed", set()).add(ins.pc)
            if (cls in ("Neutral", "OtherRbpWrite", "Push", "Pop")
                    and ins.width > 0 and not resolved and ptr_regs
                    and (stack_tainted
                         or any(r in tainted_regs for r in ptr_regs)
                         or any(r in ("rbp", "rsp") for r in ptr_regs))):
                extra.setdefault("escaped_reads", set()).add(ins.pc)
            if cls in ("Neutral", "OtherRbpWrite") and ins.width > 0 and not resolved:
                if ins.is_read and escaped:
                    extra.setdefault("escaped_reads", set()).add(ins.pc)
                if ins.is_write and (active or store_carries_sp(ins)
                                     or (cls == "OtherRbpWrite" and rbp_sp)
                                     or "rbp" in store_value_regs(ins)
                                     or any(r in tainted_regs
                                            for r in store_value_regs(ins))):
                    escaped = True
            elif (cls == "Push" and ins.is_read and not resolved
                  and ins.mem_kind in ("mem_rip", "abs", "mem_other") and escaped):
                extra.setdefault("escaped_reads", set()).add(ins.pc)
            elif (cls == "Pop" and ins.is_write and not resolved
                  and ins.mem_kind in ("mem_rip", "abs", "mem_other")
                  and (active or rbp_sp)):
                escaped = True
        if cls in ("Ret", "JmpRel", "JmpInd", "CallRel", "CallInd"):
            active.clear()
            consts.clear()
            escaped = False
            rbp_sp = False
            stack_tainted = False
            depth = None
            rbp_depth = None
            slot_ranges.clear()
            tainted_regs.clear()
            continue
        if cls == "Leave":
            # leave rewrites rsp from rbp and pops rbp: both bases lose
            # provenance, but registers still holding pre-leave stack addresses
            # stay pointer-tainted.
            for r in list(active):
                if r not in ("rsp", "rbp"):
                    tainted_regs.add(r)
            active.clear()
            consts.clear()
            escaped = False
            rbp_sp = False
            stack_tainted = False
            depth = None
            rbp_depth = None
            slot_ranges.clear()
            continue
        if cls == "Push":
            for r, (k, d0, dl) in list(active.items()):
                if k == "rsp":
                    active[r] = (k, d0, dl + 8)
            if depth is not None:
                depth += 8
        elif cls == "Pop":
            for r, (k, d0, dl) in list(active.items()):
                if k == "rsp":
                    active[r] = (k, d0, dl - 8)
            if depth is not None:
                depth -= 8
        elif cls == "SubRspImm":
            for r, (k, d0, dl) in list(active.items()):
                if k == "rsp":
                    active[r] = (k, d0, dl + (ins.imm or 0))
            if depth is not None:
                depth += ins.imm or 0
        elif cls == "AddRspImm":
            for r, (k, d0, dl) in list(active.items()):
                if k == "rsp":
                    active[r] = (k, d0, dl - (ins.imm or 0))
            if depth is not None:
                depth -= ins.imm or 0
        elif cls == "LeaRsp":
            for r, (k, d0, dl) in list(active.items()):
                if k == "rsp":
                    active[r] = (k, d0, dl - (ins.imm or 0))
            if depth is not None:
                depth -= ins.imm or 0
        elif cls == "LeaRspRbp":
            drop_kind("rsp")
            depth = (rbp_depth - (ins.imm or 0)
                     if rbp_sp and rbp_depth is not None else None)
        elif cls == "NonConstRsp":
            restored = None
            if ins.form == "mov_rsp_reg" and ins.reg:
                if ins.reg in active:
                    k, d0, dl = active[ins.reg]
                    if k == "rsp":
                        if depth is not None:
                            restored = depth - (d0 + dl)
                    elif rbp_sp and rbp_depth is not None:
                        restored = rbp_depth - d0
                elif ins.reg == "rbp":
                    if rbp_sp and rbp_depth is not None:
                        restored = rbp_depth
                elif ins.reg == "rsp":
                    restored = depth
            drop_kind("rsp")
            depth = restored
        if cls in ("MovRbpRsp", "LeaRbp", "OtherRbpWrite"):
            drop_kind("rbp")
        if cls == "StackOp" and ins.writes_rbp:
            drop_kind("rbp")
        handled: Set[str] = set()
        adj = _provenance_adjustment(ins)
        if adj is not None:
            reg, delta = adj
            if reg in active:
                kind, disp0, rdelta = active[reg]
                active[reg] = (kind, disp0 + delta, rdelta)
            if reg in tainted_regs:
                new_tainted.add(reg)
            handled.add(reg)
        cp = _provenance_copy(ins)
        if cp is not None:
            dest, src = cp
            if dest != src:
                if src in active:
                    active[dest] = active[src]
                else:
                    active.pop(dest, None)
            if src in tainted_regs:
                new_tainted.add(dest)
            handled.add(dest)
        if cls == "Neutral" and ins.xchg_regs:
            xa, xb = ins.xchg_regs[0], ins.xchg_regs[1]
            va, vb = active.get(xa), active.get(xb)
            if vb is not None:
                active[xa] = vb
            else:
                active.pop(xa, None)
            if va is not None:
                active[xb] = va
            else:
                active.pop(xb, None)
            ta, tb = xa in tainted_regs, xb in tainted_regs
            tainted_regs.discard(xa)
            tainted_regs.discard(xb)
            if tb:
                new_tainted.add(xa)
            if ta:
                new_tainted.add(xb)
            handled.add(xa)
            handled.add(xb)
        if (cls == "Neutral" and ins.const_op == "lea" and ins.const_width == 8
                and ins.dest_reg
                and any(r in tainted_regs or r in ("rbp", "rsp")
                        for r in (ins.const_src, ins.const_index) if r)):
            new_tainted.add(ins.dest_reg)
        if (cls == "Neutral" and ins.cond_src is not None
                and (ins.cond_src in tainted_regs or ins.cond_src in active
                     or ins.dest_reg in tainted_regs or ins.dest_reg in active)
                and ins.dest_reg):
            new_tainted.add(ins.dest_reg)
        if (cls == "Neutral" and ins.const_op == "lea" and ins.const_width == 8
                and ins.arith_op != "lea" and ins.dest_reg
                and ins.dest_reg not in ("rsp", "rbp")):
            src_act = ins.const_src in active
            idx_act = ins.const_index in active
            if src_act or idx_act:
                if src_act and ins.const_index is None:
                    kind, d0, dl = active[ins.const_src]
                    active[ins.dest_reg] = (kind, d0 + ins.const_arg, dl)
                    handled.add(ins.dest_reg)
                elif (src_act and ins.const_index is not None
                      and ins.const_index in consts
                      and ins.const_index not in active
                      and ins.const_scale in (1, 2, 4, 8)
                      and 0 <= consts[ins.const_index] < (1 << 64)):
                    c = consts[ins.const_index]
                    kind, d0, dl = active[ins.const_src]
                    active[ins.dest_reg] = (kind, d0 + ins.const_arg + c * ins.const_scale, dl)
                    handled.add(ins.dest_reg)
                else:
                    if extra is not None:
                        extra.setdefault("indexed", set()).add(ins.pc)
                    active.pop(ins.dest_reg, None)
        new_consts = _const_updates(ins, consts)
        written = _written_gprs(ins)
        if not ins.xchg_regs and not ins.xchg_rbp:
            arith_ops = ("add", "sub", "inc", "dec", "and", "or", "xor",
                         "not", "neg", "imul2", "imul3", "mul1", "imul1",
                         "div", "idiv", "rol", "ror", "shl", "shr",
                         "sal", "sar")
            arithmetic = (
                ((ins.cls in ("Neutral", "OtherRbpWrite") and (
                    (ins.const_op in arith_ops and ins.const_width in (4, 8))
                    or ins.taint_src is not None
                    or ins.const_cl in ("rol", "ror")
                    or bool(ins.extra_writes))))
                or (ins.cls == "StackOp" and bool(ins.extra_writes)))
            if arithmetic:
                src_tainted = any(
                    r in tainted_regs or r in ("rbp", "rsp")
                    or (r in active and not (
                        r == ins.dest_reg
                        and ins.const_op in ("imul2", "imul3")))
                    for r in (ins.const_src, ins.const_index, ins.taint_src)
                    if r)
                cand = [r for r in ([ins.dest_reg] if ins.dest_reg else [])
                        + list(ins.extra_writes) if r not in ("rsp", "rbp")]
                if src_tainted or any(r in tainted_regs for r in cand):
                    for r in cand:
                        if r not in new_consts:
                            new_tainted.add(r)
            for r in written:
                if r in ("rsp", "rbp") or r not in tainted_regs:
                    continue
                if (ins.const_imm is not None
                        or ins.const_op in ("zero", "mov", "lea", "movzx", "movsx")
                        or (ins.is_read and ins.dest_reg == r)
                        or (ins.cls == "Pop" and ins.reg == r)
                        or ins.xmm_gpr == r
                        or r in new_consts):
                    continue
                new_tainted.add(r)
        for r in written:
            consts.pop(r, None)
            if r == "rbp":
                drop_kind("rbp")
            elif r != "rsp":
                if r in handled:
                    continue
                active.pop(r, None)
        tainted_regs.difference_update(written)
        tainted_regs.update(new_tainted)
        if ins.xchg_rbp and ins.xchg_rbp not in ("rsp", "rbp"):
            active[ins.xchg_rbp] = ("rbp", 0, 0)
        if ins.xmm_gpr and (ins.xmm_gpr in tainted_regs
                            or ins.xmm_gpr in active):
            stack_tainted = True
        if cls == "LeaStackAddr" and ins.dest_reg and ins.dest_reg not in ("rsp", "rbp"):
            active[ins.dest_reg] = (ins.base, ins.imm or 0, 0)
        if (cls == "Neutral" and ins.const_imm is not None and ins.dest_reg
                and ins.dest_reg not in ("rsp", "rbp") and not ins.extra_writes
                and 0 <= ins.const_imm < (1 << 64)):
            consts[ins.dest_reg] = ins.const_imm
        else:
            for r in sorted(new_consts):
                if r not in ("rsp", "rbp") and 0 <= new_consts[r] < (1 << 64):
                    consts[r] = new_consts[r]
        if cls == "MovRbpRsp":
            rbp_sp = True
            rbp_depth = depth
        elif cls == "LeaRbp":
            rbp_sp = True
            rbp_depth = None if depth is None else depth - (ins.imm or 0)
        elif "rbp" in _written_gprs(ins):
            rbp_sp = False
            rbp_depth = None
    return lea_map


def _slot_eff_disp(base: Optional[str], disp: int, gap: Optional[int]) -> Optional[int]:
    """rsp-relative displacement of a slot access at its pc, or None if unknown."""
    if base == "rsp":
        return disp
    if base == "rbp":
        if gap is None:
            return None
        return gap + disp
    return None


def _slot_overlaps(a_disp: int, a_width: int, b_disp: int, b_width: int) -> bool:
    return not (a_disp + max(a_width, 1) <= b_disp or b_disp + max(b_width, 1) <= a_disp)


def _folded_slot_access(ins: Instr, lea_accesses: Optional[Dict[int, LeaAccess]]
                        ) -> Optional[Tuple[str, int, int, bool, bool, Optional[str], Optional[str]]]:
    """(base, disp, width, is_write, is_read, dest_reg, store_reg) for a folded access.

    Only constant-index folded Neutral stack accesses (resolved by the shared
    lea resolver) qualify; their base is rsp/rbp and disp is exact relative to
    that base at the access pc, exactly like a StackOp slot displacement.
    """
    if ins.cls != "Neutral" or lea_accesses is None:
        return None
    la = lea_accesses.get(ins.pc)
    if la is None or la.base not in ("rsp", "rbp"):
        return None
    return la.base, la.disp, la.width, la.is_write, la.is_read, la.dest_reg, la.store_reg


def _neutral_skippable(q: Instr, protected: Tuple[str, ...]) -> bool:
    """True for a pure register Neutral that touches no memory and no protected GPR."""
    if q.cls != "Neutral":
        return False
    if (q.is_read or q.is_write or q.base_reg is not None or q.index_reg is not None
            or q.mem_kind is not None or q.width != 0):
        return False
    written = _written_gprs(q)
    return not any(r in written for r in protected)


def _match_slot_origin(instrs: List[Instr], store_idx: int, mov_idx: int, reg: str,
                       entry: int, end: int, incoming: Set[int],
                       rbp_written: bool, remaining: int,
                       extra_delta: int = 0,
                       lea_accesses: Optional[Dict[int, LeaAccess]] = None
                       ) -> Optional[Tuple[str, int, int]]:
    """Find the stack-pointer origin of the value spilled to the slot at store_idx.

    Scanning backward allows only straight-line instructions that preserve the
    value chain (pure stack stores, guards, other-register stack-address
    computations, rbp writes when reg is not rbp, exact 64-bit self
    adjustments on the tracked register, pure 64-bit reg-reg mov copies) and
    statically known rsp depth changes, whose net depth delta from the origin
    to the store plus the register's static adjustment delta are folded into
    the effective displacement.
    """
    c = store_idx - 1
    delta = 0
    steps = 0
    cur_reg = reg
    reg_adj = 0
    while c >= 0 and steps < remaining:
        q = instrs[c]
        adj = _provenance_adjustment(q)
        if adj is not None:
            if adj[0] == cur_reg:
                reg_adj += adj[1]
            steps += 1
            c -= 1
            continue
        cp = _provenance_copy(q)
        if cp is not None:
            if cp[0] == cur_reg:
                cur_reg = cp[1]
            steps += 1
            c -= 1
            continue
        if q.cls == "LeaStackAddr" and q.dest_reg == cur_reg:
            if q.base == "rbp":
                if rbp_written:
                    return None
                out = ("rbp", (q.imm or 0) + reg_adj, q.pc)
            elif q.base == "rsp":
                out = ("rsp", (q.imm or 0) + reg_adj + delta + extra_delta, q.pc)
            else:
                return None
            for k in range(c + 1, mov_idx + 1):
                if instrs[k].pc in incoming:
                    return None
            return out
        if q.cls == "LeaStackAddr":
            # dest_reg != cur_reg: must not overwrite the tracked value
            steps += 1
            c -= 1
            continue
        if q.cls == "Guard":
            steps += 1
            c -= 1
            continue
        if q.cls == "Jcc":
            tgt = q.pc + q.length + (q.imm or 0)
            prev = instrs[c - 1] if c > 0 else None
            if entry <= tgt < end:
                return None
            if not (prev is not None and prev.cls == "Guard" and prev.end == q.pc):
                return None
            steps += 1
            c -= 1
            continue
        if q.cls == "Neutral" and _folded_slot_access(q, lea_accesses) is None \
                and _neutral_skippable(q, (cur_reg, reg, "rsp", "rbp")):
            steps += 1
            c -= 1
            continue
        if q.cls == "StackOp":
            if not (q.is_write and not q.is_read):
                return None
            steps += 1
            c -= 1
            continue
        if q.cls in ("LeaRbp", "MovRbpRsp", "OtherRbpWrite"):
            if reg == "rbp" or cur_reg == "rbp":
                return None
            if cur_reg in _written_gprs(q):
                return None
            rbp_written = True
            steps += 1
            c -= 1
            continue
        if q.cls == "Push":
            delta += 8
            steps += 1
            c -= 1
            continue
        if q.cls == "Pop":
            if q.reg is None:
                return None
            if q.reg in (reg, cur_reg):
                return None
            if q.reg == "rbp":
                rbp_written = True
            delta -= 8
            steps += 1
            c -= 1
            continue
        if q.cls == "SubRspImm":
            delta += q.imm or 0
            steps += 1
            c -= 1
            continue
        if q.cls == "AddRspImm":
            delta -= q.imm or 0
            steps += 1
            c -= 1
            continue
        if q.cls == "LeaRsp":
            delta -= q.imm or 0
            steps += 1
            c -= 1
            continue
        return None
    return None


def _match_spilled_origin(instrs: List[Instr], mov_idx: int, load_idx: int, reg: str,
                          entry: int, end: int, incoming: Set[int],
                          rbp_written: bool, remaining: int,
                          rbp_gaps: List[Optional[int]],
                          lea_accesses: Optional[Dict[int, LeaAccess]] = None
                          ) -> Optional[Tuple[str, int, int]]:
    """Match a stack-slot reload (load_idx) that feeds mov rsp,reg at mov_idx.

    The slot store and reload may use rsp or rbp independently: each slot
    access is canonicalized to an rsp-relative displacement at the reload pc
    using the tracked in-block rbp-rsp gap and exact static rsp drift between
    store and reload; the canonical displacements and width (8) must agree.
    The store must be pure width 8 with store_reg == reg and no rsp/rbp
    modification (except exact static rsp depth changes), overwrite of reg,
    overlapping slot store, call, branch or incoming target in between.  The
    store source must have a stack-pointer origin.  extra_delta (store->reload
    rsp drift) is folded into the rsp-based restore displacement.

    Slot stores and reloads may be constant-index folded accesses (Neutral
    instructions resolved to a concrete rsp/rbp slot by the shared lea
    resolver); their effective displacement is the folded displacement exactly
    as for a StackOp slot.  Pure register Neutral instructions that touch no
    memory and write none of {reg, cur_reg, rsp, rbp} may sit between the
    store and the reload (e.g. the constant-index setup), since they cannot
    alter the slot or the spilled value.
    """
    ld = instrs[load_idx]
    ldf = _folded_slot_access(ld, lea_accesses)
    if ldf is not None:
        if ld.cls == "Neutral" and ld.raw_mov and ldf[0] in ("rsp", "rbp") \
                and ldf[2] == 8 and ldf[3] is False and ldf[4] is True \
                and ldf[5] == reg:
            slot_base, ld_disp, ld_width = ldf[0], ldf[1], ldf[2]
        else:
            return None
    elif ld.cls == "StackOp":
        slot_base = ld.base
        if slot_base not in ("rsp", "rbp") or ld.width != 8 \
                or not ld.raw_mov \
                or ld.is_write or not ld.is_read or ld.dest_reg != reg:
            return None
        ld_disp, ld_width = ld.disp, ld.width
    else:
        return None
    gap_load = rbp_gaps[load_idx] if slot_base == "rbp" else None
    eff_load = _slot_eff_disp(slot_base, ld_disp, gap_load)
    if eff_load is None:
        return None
    if slot_base == "rbp" and rbp_written:
        return None
    # no store overlapping the canonical slot between load and mov
    for k in range(load_idx + 1, mov_idx):
        q = instrs[k]
        if q.cls == "Pop" and q.reg is None:
            return None
        if q.cls == "StackOp" and q.is_write:
            gap_q = rbp_gaps[k] if q.base == "rbp" else None
            eff_q = _slot_eff_disp(q.base, q.disp, gap_q)
            if eff_q is None:
                return None
            if _slot_overlaps(eff_q, q.width, eff_load, ld_width):
                return None
        elif q.cls == "Neutral":
            fq = _folded_slot_access(q, lea_accesses)
            if fq is None:
                if not _neutral_skippable(q, (reg, "rsp", "rbp")):
                    return None
                continue
            if fq[3] and not fq[4] and fq[0] in ("rsp", "rbp"):
                gap_q = rbp_gaps[k] if fq[0] == "rbp" else None
                eff_q = _slot_eff_disp(fq[0], fq[1], gap_q)
                if eff_q is None:
                    return None
                if _slot_overlaps(eff_q, fq[2], eff_load, ld_width):
                    return None
            if q.dest_reg == reg or "rbp" in _written_gprs(q) or "rsp" in _written_gprs(q):
                return None
    c = load_idx - 1
    steps = 0
    drift_after = 0          # depth_load - depth_after_current_instruction
    while c >= 0 and steps < remaining:
        q = instrs[c]
        fq = _folded_slot_access(q, lea_accesses)
        if q.cls == "StackOp" or fq is not None:
            if fq is not None:
                f_base, f_disp, f_width, f_write, f_read, f_dest, f_store = fq
                if f_base not in ("rsp", "rbp") or f_read or not f_write \
                        or not q.raw_mov:
                    return None
            else:
                f_base, f_disp, f_width = q.base, q.disp, q.width
                f_write, f_read, f_store = q.is_write, q.is_read, q.store_reg
                if f_read or not f_write or not q.raw_mov:
                    return None
            gap_q = rbp_gaps[c] if f_base == "rbp" else None
            eff_q = _slot_eff_disp(f_base, f_disp, gap_q)
            if eff_q is None:
                return None
            addr_q = drift_after + eff_q
            if _slot_overlaps(addr_q, f_width, eff_load, ld_width):
                if addr_q != eff_load or f_width != ld_width or f_width != 8:
                    return None
                if f_store != reg:
                    return None
                if (slot_base == "rbp" or f_base == "rbp") and rbp_written:
                    return None
                return _match_slot_origin(
                    instrs, c, mov_idx, reg, entry, end, incoming,
                    rbp_written, remaining - steps, drift_after, lea_accesses)
            steps += 1
            c -= 1
            continue
        if q.cls == "Guard":
            steps += 1
            c -= 1
            continue
        if q.cls == "Jcc":
            tgt = q.pc + q.length + (q.imm or 0)
            prev = instrs[c - 1] if c > 0 else None
            if entry <= tgt < end:
                return None
            if not (prev is not None and prev.cls == "Guard" and prev.end == q.pc):
                return None
            steps += 1
            c -= 1
            continue
        if q.cls in ("LeaRbp", "MovRbpRsp", "OtherRbpWrite"):
            if reg == "rbp" or slot_base == "rbp":
                return None
            rbp_written = True
            steps += 1
            c -= 1
            continue
        if q.cls == "LeaStackAddr":
            if q.dest_reg == reg:
                return None
            steps += 1
            c -= 1
            continue
        if q.cls == "Neutral" and _neutral_skippable(q, (reg, "rsp", "rbp")):
            steps += 1
            c -= 1
            continue
        # exact static rsp drift between slot store and reload
        if q.cls == "Push":
            drift_after += 8
            steps += 1
            c -= 1
            continue
        if q.cls == "Pop":
            if q.reg is None:
                return None
            if q.reg == reg:
                return None
            if q.reg == "rbp":
                if reg == "rbp" or slot_base == "rbp":
                    return None
                rbp_written = True
            drift_after -= 8
            steps += 1
            c -= 1
            continue
        if q.cls == "SubRspImm":
            drift_after += q.imm or 0
            steps += 1
            c -= 1
            continue
        if q.cls == "AddRspImm":
            drift_after -= q.imm or 0
            steps += 1
            c -= 1
            continue
        if q.cls == "LeaRsp":
            drift_after -= q.imm or 0
            steps += 1
            c -= 1
            continue
        return None
    return None


def _match_frame_restore(instrs: List[Instr], idx: int, entry: int, size: int,
                         incoming: Set[int],
                         rbp_gaps: Optional[List[Optional[int]]] = None,
                         lea_accesses: Optional[Dict[int, LeaAccess]] = None
                         ) -> Optional[Tuple[str, int, int]]:
    """Match a mov rsp,reg to an earlier lea/copy of that reg from rsp/rbp,
    or to a stack-slot reload of a previously spilled stack-pointer value.

    Returns (base, disp, origin_pc) when the register is defined on the same
    straight-line fall-through segment by:
      * lea reg,[base+disp] / 64-bit mov reg,rsp / mov reg,rbp (LeaStackAddr
        base rsp/rbp; mov copies use disp 0);
      * such an origin followed by exact 64-bit self adjustments on the
        tracked register (add/sub reg,imm, lea reg,[reg+k], inc/dec reg) and/or
        pure 64-bit reg-reg mov copies, folded into disp;
      * lea rbp,[rsp+disp] or mov rbp,rsp for reg == rbp;
      * mov reg,[slot] (width 8, pure read) where the canonical slot was last
        written width 8 pure by mov [slot],reg and reg's value at that store
        was a stack-pointer origin (LeaStackAddr forms, with the same exact
        register adjustments/copies) with statically known rsp drift from
        origin to store and from store to reload, no rbp writes when either
        slot base is rbp, and no unknown rsp write from store through the mov.
        Slot bases rsp and rbp are interchangeable when the canonical
        rsp-relative displacement agrees.  From round 7 the slot load/store
        may also be a constant-index folded Neutral access resolved by the
        shared lea resolver to an exact rsp/rbp slot (same width/register/
        provenance rules), with pure register Neutrals that touch no memory
        and write neither the tracked registers nor rsp/rbp allowed between
        store and reload.

    Conservative: unknown Neutral instructions and all other classes abort the
    match, lookback is bounded to 64 instructions, and any incoming
    intra-function branch target in (origin, mov] aborts the match.
    """
    if idx <= 0 or idx >= len(instrs):
        return None
    ins = instrs[idx]
    if ins.cls != "NonConstRsp" or ins.form != "mov_rsp_reg" or not ins.reg:
        return None
    reg = ins.reg
    if reg == "rsp":
        return None
    end = entry + size
    if rbp_gaps is None:
        rbp_gaps = _rbp_gap_map(instrs, entry, size, incoming)
    c = idx - 1
    steps = 0
    rbp_written = False
    cur_reg = reg
    reg_adj = 0
    while c >= 0 and steps < FRAME_RESTORE_LOOKBACK:
        q = instrs[c]
        adj = _provenance_adjustment(q)
        if adj is not None:
            if adj[0] == cur_reg:
                reg_adj += adj[1]
            steps += 1
            c -= 1
            continue
        cp = _provenance_copy(q)
        if cp is not None:
            if cp[0] == cur_reg:
                cur_reg = cp[1]
            steps += 1
            c -= 1
            continue
        if q.cls == "LeaStackAddr" and q.dest_reg == cur_reg and q.base in ("rsp", "rbp"):
            if q.base == "rbp" and rbp_written:
                return None
            for k in range(c + 1, idx + 1):
                if instrs[k].pc in incoming:
                    return None
            return (q.base, (q.imm or 0) + reg_adj, q.pc)
        if cur_reg == "rbp" and q.cls == "LeaRbp":
            for k in range(c + 1, idx + 1):
                if instrs[k].pc in incoming:
                    return None
            return ("rsp", (q.imm or 0) + reg_adj, q.pc)
        if cur_reg == "rbp" and q.cls == "MovRbpRsp":
            for k in range(c + 1, idx + 1):
                if instrs[k].pc in incoming:
                    return None
            return ("rsp", reg_adj, q.pc)
        fq = _folded_slot_access(q, lea_accesses)
        if q.cls == "StackOp":
            if (q.is_read and not q.is_write and q.width == 8 and q.raw_mov
                    and q.dest_reg == cur_reg and q.base in ("rsp", "rbp")):
                rem = FRAME_RESTORE_LOOKBACK - steps - 1
                if rem <= 0:
                    return None
                m = _match_spilled_origin(
                    instrs, idx, c, cur_reg, entry, end, incoming, rbp_written, rem,
                    rbp_gaps, lea_accesses)
                if m is None:
                    return None
                return (m[0], m[1] + reg_adj, m[2])
            if not (q.is_write and not q.is_read):
                return None
            steps += 1
            c -= 1
            continue
        if fq is not None:
            # constant-index folded Neutral slot load feeding the restore
            if (q.raw_mov and fq[0] in ("rsp", "rbp") and fq[2] == 8
                    and fq[3] is False and fq[4] is True and fq[5] == cur_reg):
                rem = FRAME_RESTORE_LOOKBACK - steps - 1
                if rem <= 0:
                    return None
                m = _match_spilled_origin(
                    instrs, idx, c, cur_reg, entry, end, incoming, rbp_written, rem,
                    rbp_gaps, lea_accesses)
                if m is None:
                    return None
                return (m[0], m[1] + reg_adj, m[2])
            return None
        if q.cls == "Neutral" and _neutral_skippable(q, (cur_reg, "rsp", "rbp")):
            steps += 1
            c -= 1
            continue
        if q.cls == "Guard":
            steps += 1
            c -= 1
            continue
        if q.cls == "Jcc":
            tgt = q.pc + q.length + (q.imm or 0)
            prev = instrs[c - 1] if c > 0 else None
            if entry <= tgt < end:
                return None
            if not (prev is not None and prev.cls == "Guard" and prev.end == q.pc):
                return None
            steps += 1
            c -= 1
            continue
        if q.cls in ("LeaRbp", "MovRbpRsp", "OtherRbpWrite"):
            if reg == "rbp" or cur_reg == "rbp":
                return None
            if cur_reg in _written_gprs(q):
                return None
            rbp_written = True
            steps += 1
            c -= 1
            continue
        if q.cls == "LeaStackAddr":
            # dest_reg != cur_reg here (candidate case handled above)
            steps += 1
            c -= 1
            continue
        return None
    return None


def _match_rbp_lea_origin(instrs: List[Instr], idx: int, entry: int, size: int,
                          incoming: Set[int]) -> Optional[int]:
    """Effective rsp displacement for lea rsp,[rbp+disp] with an in-block rbp origin.

    Matches a preceding lea rbp,[rsp+d] or mov rbp,rsp on the same straight-line
    segment (no rsp/rbp writes, calls, reads, or incoming branch targets in
    between).  Returns d + disp such that new depth = current depth - (d+disp),
    or None if no conservative match exists.
    """
    if idx <= 0 or idx >= len(instrs):
        return None
    ins = instrs[idx]
    if ins.cls != "LeaRspRbp":
        return None
    end = entry + size
    disp = ins.imm or 0
    c = idx - 1
    steps = 0
    while c >= 0 and steps < FRAME_RESTORE_LOOKBACK:
        q = instrs[c]
        if q.cls == "LeaRbp":
            for k in range(c + 1, idx + 1):
                if instrs[k].pc in incoming:
                    return None
            return (q.imm or 0) + disp
        if q.cls == "MovRbpRsp":
            for k in range(c + 1, idx + 1):
                if instrs[k].pc in incoming:
                    return None
            return disp
        if q.cls == "Guard":
            steps += 1
            c -= 1
            continue
        if q.cls == "Jcc":
            tgt = q.pc + q.length + (q.imm or 0)
            prev = instrs[c - 1] if c > 0 else None
            if entry <= tgt < end:
                return None
            if not (prev is not None and prev.cls == "Guard" and prev.end == q.pc):
                return None
            steps += 1
            c -= 1
            continue
        if q.cls == "StackOp":
            if not (q.is_write and not q.is_read):
                return None
            steps += 1
            c -= 1
            continue
        if q.cls == "LeaStackAddr":
            steps += 1
            c -= 1
            continue
        return None
    return None


def _ro_pointer(elf: ElfImage, slot_addr: int) -> Optional[int]:
    """Read an 8-byte pointer slot at link time from a read-only location.

    Accepted sources: a PF_W-clear PT_LOAD, or a validated RELRO section
    (``.data.rel.ro`` / ``.data.rel.ro.local``: SHF_ALLOC|SHF_WRITE, not
    executable, fully PT_GNU_RELRO-covered, PF_W PT_LOAD file bytes).
    R_X86_64_RELATIVE addend is used when it covers the slot; otherwise raw
    bytes. None if the slot is not statically readable.
    """
    return elf.pointer_slot(slot_addr)


# ---- main entry --------------------------------------------------------------

def check(E: bytes, C: bytes, probe_policy: str = "claim") -> Verdict:
    """V(E, C). Deterministic, total within the section 2.8 bounds."""
    if probe_policy not in ("claim", "explicit"):
        raise ValueError(f"unknown probe policy {probe_policy!r}")
    try:
        meta = _check(E, C, probe_policy)
        return accept(**meta)
    except Reject as r:
        return reject(r.code, r.detail, r.at)


def _check(E: bytes, C: bytes, probe_policy: str) -> dict:
    # 1. certificate size, JSON parse, typed record, version
    if len(C) > MAX_CERT_BYTES:
        raise Reject("resource_limit", "certificate exceeds MAX_CERT_BYTES")
    cert = parse_cert(C)
    if cert.format != FORMAT_V1:
        raise Reject("version", f"format {cert.format!r} is not {FORMAT_V1!r}")

    # 2. schema caps (resource limits)
    _check_caps(cert)

    # 3. canonicality: re-serialize and require byte equality
    if serialize_cert(cert) != C:
        raise Reject("noncanonical", "certificate bytes differ from canonical re-serialization")

    # 4. image binding
    if len(E) > MAX_IMAGE_BYTES:
        raise Reject("resource_limit", "image exceeds MAX_IMAGE_BYTES")
    if len(E) != cert.image.size or hashlib.sha256(E).hexdigest() != cert.image.sha256:
        raise Reject("hash_mismatch", "image sha256/size differs from certificate")

    # 5. budget arithmetic (corrected: reserve excluded from E_rt)
    _check_budget(cert)

    # 6. ELF parse / validation
    elf = parse_elf(E)

    # 7. function map ordering, region overlap, root binding
    funcs = cert.functions
    prev = -1
    for f in funcs:
        if f.mir_id == prev:
            raise Reject("duplicate_id", f"mir_id {f.mir_id} repeated", at=(f.mir_id, f.entry))
        if f.mir_id < prev:
            raise Reject("unsorted_id", f"mir_id {f.mir_id} after {prev}", at=(f.mir_id, f.entry))
        prev = f.mir_id

    _check_region_overlap(funcs)

    funcs_by_id = {f.mir_id: f for f in funcs}
    entries_map: Dict[int, List[int]] = {}
    for f in funcs:
        entries_map.setdefault(f.entry, []).append(f.mir_id)

    root_f = funcs_by_id.get(cert.root.mir_id)
    if root_f is None or root_f.entry != cert.root.entry:
        raise Reject("entry_unknown", "root.entry/root.mir_id does not match a FuncCert entry")
    if elf.exec_bytes(cert.root.entry, 1) is None:
        raise Reject("entry_unknown", "root.entry is not inside a PF_X PT_LOAD")

    ctx = _Ctx(elf=elf, funcs_by_id=funcs_by_id, entries_map=entries_map)

    # 8. Stage B: per-function decode + interval post-fixpoint + targets + window
    states: Dict[int, _FuncState] = {}
    total_instr = 0
    for f in funcs:
        st = _check_function(f, cert, ctx)
        total_instr += len(st.instrs)
        if total_instr > MAX_INSTR_TOTAL:
            raise Reject("resource_limit", "total instructions exceed 2^26", at=(f.mir_id, f.entry))
        states[f.mir_id] = st

    # 9. Stage C: probe policy
    _check_probes(cert, ctx, states, probe_policy)

    # 10. signals envelope vs window hull (verdict metadata; reject if violated)
    w_max = max((st.w_max for st in states.values()), default=0)
    if cert.budget.E_sig + w_max > RESERVE:
        raise Reject("window_exceeded", f"E_sig({cert.budget.E_sig}) + W_max({w_max}) > reserve 4112")

    phi = {f.mir_id: f.frame_bound for f in funcs}
    return {"phi": phi, "w_max": w_max, "E_sig": cert.budget.E_sig,
            "threshold": cert.budget.threshold, "reserve": RESERVE}


def _check_caps(cert: StackCert) -> None:
    for a in (cert.root.entry,):
        if a > MAX_ADDR:
            raise Reject("resource_limit", "address above MAX_ADDR")
    if len(cert.functions) > MAX_FUNCTIONS:
        raise Reject("resource_limit", "too many functions")
    for f in cert.functions:
        if f.size > MAX_FUNC_BYTES:
            raise Reject("resource_limit", "function size exceeds MAX_FUNC_BYTES", at=(f.mir_id, f.entry))
        if f.frame_bound > MAX_PHI:
            raise Reject("resource_limit", "frame_bound exceeds MAX_PHI", at=(f.mir_id, f.entry))
        if f.entry > MAX_ADDR:
            raise Reject("resource_limit", "function entry above MAX_ADDR", at=(f.mir_id, f.entry))
        if len(f.pcs) > MAX_INSTR_FUNC:
            raise Reject("resource_limit", "too many pcs in function", at=(f.mir_id, f.entry))
        if len(f.probes) > MAX_PROBES:
            raise Reject("resource_limit", "too many probes", at=(f.mir_id, f.entry))
        for w in f.probes:
            if len(w.touch_pcs) > MAX_TOUCH or len(w.ks) > MAX_TOUCH:
                raise Reject("resource_limit", "probe touch list exceeds 4096", at=(f.mir_id, w.drop_pc))
            if w.drop_pc > MAX_ADDR or any(t > MAX_ADDR for t in w.touch_pcs):
                raise Reject("resource_limit", "probe address above MAX_ADDR", at=(f.mir_id, w.drop_pc))
        if len(f.dynamic) > MAX_DYN:
            raise Reject("resource_limit", "too many dynamic entries", at=(f.mir_id, f.entry))
        for e in f.dynamic:
            if e.pc > MAX_ADDR or (e.source is not None and e.source > MAX_ADDR):
                raise Reject("resource_limit", "dynamic address above MAX_ADDR", at=(f.mir_id, e.pc))
        for p in f.pcs:
            if p.pc > MAX_ADDR:
                raise Reject("resource_limit", "pc above MAX_ADDR", at=(f.mir_id, p.pc))
            if p.targets is not None and len(p.targets) > MAX_TARGETS:
                raise Reject("resource_limit", "targets list exceeds 65536", at=(f.mir_id, p.pc))


def _check_budget(cert: StackCert) -> None:
    b = cert.budget
    if b.reserve != RESERVE:
        raise Reject("budget_mismatch", f"reserve {b.reserve} != {RESERVE}")
    if b.E_rt < MIN_E_RT:
        raise Reject("budget_mismatch", f"E_rt {b.E_rt} < 16")
    if b.B_root > MAX_B:
        raise Reject("budget_mismatch", f"B_root {b.B_root} > MAX_B")
    if b.B_root + b.E_rt + b.E_sig > MAX_THRESHOLD:
        raise Reject("budget_mismatch", "threshold arithmetic overflows 2^63-1")
    total = b.B_root + b.E_rt + b.E_sig
    if b.threshold != total:
        raise Reject("budget_mismatch", f"threshold {b.threshold} != B_root+E_rt+E_sig ({total})")


def _check_region_overlap(funcs: List[FuncCert]) -> None:
    """No distinct function entry may lie strictly inside another function region."""
    if not funcs:
        return
    ordered = sorted(funcs, key=lambda f: (f.entry, f.mir_id))
    active_end = -1
    i = 0
    n = len(ordered)
    while i < n:
        entry = ordered[i].entry
        j = i
        group_end = entry
        while j < n and ordered[j].entry == entry:
            group_end = max(group_end, ordered[j].entry + ordered[j].size)
            j += 1
        if active_end > entry:  # entry strictly inside an earlier region
            raise Reject("decode_mid", f"function entry {entry:#x} lies inside another function region",
                         at=(ordered[i].mir_id, entry))
        if group_end > active_end:
            active_end = group_end
        i = j


# ---- per-function checking ---------------------------------------------------

def _check_function(f: FuncCert, cert: StackCert, ctx: _Ctx) -> _FuncState:
    elf = ctx.elf
    mid = f.mir_id

    # region inside a PF_X segment; frame_bound >= 8 (includes the entry return slot)
    if f.frame_bound < 8:
        raise Reject("frame_bound", f"frame_bound {f.frame_bound} < 8", at=(mid, f.entry))
    if f.size == 0:
        raise Reject("decode_overrun", "function size is 0", at=(mid, f.entry))
    buf = elf.exec_bytes(f.entry, f.size)
    if buf is None:
        raise Reject("elf_bounds", "function region not inside one PF_X PT_LOAD file range", at=(mid, f.entry))

    # linear decode exactly `size` bytes
    instrs, derr = decode_region(f.entry, buf)
    if derr is not None:
        raise Reject(derr.code, derr.detail, at=(mid, getattr(derr, "pc", f.entry)))
    starts = [i.pc for i in instrs]
    start_set = set(starts)
    idx_by_pc = {pc: k for k, pc in enumerate(starts)}
    by_pc = {i.pc: i for i in instrs}

    # pcs must be exactly the decoded instruction starts, ascending
    _check_pc_alignment(f, starts)

    # dynamic entries: structural ordering before use
    dyn_map: Dict[int, DynEntry] = {}
    prev_pc = -1
    for e in f.dynamic:
        if e.pc <= prev_pc:
            raise Reject("malformed", "dynamic entries not strictly ascending/unique", at=(mid, e.pc))
        prev_pc = e.pc
        dyn_map[e.pc] = e
    for e in f.dynamic:
        if e.pc not in start_set:
            raise Reject("dynamic_uncovered", "DynEntry.pc is not a decoded instruction start", at=(mid, e.pc))
        if by_pc[e.pc].cls != "NonConstRsp":
            raise Reject("dynamic_witness", "DynEntry listed on a non-dynamic instruction", at=(mid, e.pc))

    has_call = any(i.cls in ("CallRel", "CallInd") for i in instrs)

    incoming = _incoming_targets(instrs, f.entry, f.size, elf)
    rbp_gaps = _rbp_gap_map(instrs, f.entry, f.size, incoming)
    lea_extra: Dict[str, Set[int]] = {}
    lea_accesses = _resolve_lea_accesses(instrs, incoming, lea_extra)
    indexed_stack = lea_extra.get("indexed", set())
    escaped_reads = lea_extra.get("escaped_reads", set())
    restores: Dict[int, Tuple[str, int, int]] = {}
    for idx, i in enumerate(instrs):
        if i.cls == "NonConstRsp" and i.form == "mov_rsp_reg":
            m = _match_frame_restore(instrs, idx, f.entry, f.size, incoming, rbp_gaps,
                                     lea_accesses)
            if m is not None:
                restores[i.pc] = m
    rbp_fallback: Dict[int, int] = {}
    for idx, i in enumerate(instrs):
        if i.cls == "LeaRspRbp":
            eff = _match_rbp_lea_origin(instrs, idx, f.entry, f.size, incoming)
            if eff is not None:
                rbp_fallback[i.pc] = eff

    st = _FuncState(cert=f, instrs=instrs, by_pc=by_pc, idx_by_pc=idx_by_pc,
                    dyn_map=dyn_map, has_call=has_call, restores=restores,
                    rbp_fallback=rbp_fallback, lea_accesses=lea_accesses,
                    rbp_gaps=rbp_gaps)

    # ---- per-PC ascending: domain, targets, transfer, edge containment ----
    pending_reject: Optional[Reject] = None
    for idx, (p, ins) in enumerate(zip(f.pcs, instrs)):
        pc = ins.pc
        at = (mid, pc)

        # conservative rejections from the shared lea-provenance resolver
        if pc in indexed_stack:
            raise Reject("indexed_stack_access",
                         "indexed memory operand through a lea-derived stack address", at=at)
        if pc in escaped_reads:
            raise Reject("stack_ptr_escape",
                         "memory read after a stack-derived pointer was stored to non-stack memory", at=at)

        # interval domain for the claimed state
        if p.lo > p.hi:
            raise Reject("interval_domain", "lo > hi", at=at)
        if p.hi > f.frame_bound:
            raise Reject("interval_domain", "hi > frame_bound", at=at)
        if p.lo > MAX_PHI:
            raise Reject("interval_domain", "lo > MAX_PHI", at=at)
        if p.rbp_lo is not None:
            if p.rbp_lo > p.rbp_hi:
                raise Reject("interval_domain", "rbp_lo > rbp_hi", at=at)
            if p.rbp_hi > f.frame_bound or p.rbp_hi > MAX_PHI:
                raise Reject("interval_domain", "rbp interval exceeds frame_bound", at=at)

        # entry invariant: [0,0] contained and rbp Top
        if idx == 0:
            if p.lo != 0:
                raise Reject("interval_inconsistent", "entry [0,0] not contained (lo != 0)", at=at)
            if p.rbp_lo is not None:
                raise Reject("interval_inconsistent", "entry rbp must be Top (rbp fields absent)", at=at)

        cls = ins.cls
        is_ind = cls in ("CallInd", "JmpInd")

        # targets well-formedness
        tlist: Optional[List[int]] = None
        if is_ind:
            if p.targets is None or len(p.targets) == 0:
                raise Reject("indirect_empty", "indirect call/jmp has no targets", at=at)
            for k in range(1, len(p.targets)):
                if p.targets[k] <= p.targets[k - 1]:
                    raise Reject("target_set", "targets not strictly ascending/unique", at=at)
            for t in p.targets:
                if t not in ctx.funcs_by_id:
                    raise Reject("target_unknown", f"target id {t} not in functions", at=at)
            tlist = p.targets
        else:
            if p.targets is not None:
                raise Reject("malformed", "targets present on a non-indirect instruction", at=at)

        lo, hi = p.lo, p.hi
        rbp = _rbp_of(p)
        out_lo, out_hi, out_rbp = lo, hi, rbp
        edges: List[int] = []
        exit_ctrl = False

        # ---- transfer table (section 2.4) ----
        if cls == "Push":
            if hi + 8 > f.frame_bound or hi + 16 > f.frame_bound:
                raise Reject("frame_bound", "push return/value slot exceeds frame_bound", at=at)
            la = st.lea_accesses.get(pc)
            if la is not None:
                # constant-index folded [base+index*scale] memory source
                _check_access(f, p, rbp, la.base, la.disp, la.width, la.is_write,
                              la.is_read, False, has_call, at, store_reg=la.store_reg,
                              rbp_gap=rbp_gaps[idx])
            elif ins.is_read and ins.base in ("rsp", "rbp"):
                _check_access(f, p, rbp, ins.base, ins.disp, ins.width or 8,
                              False, True, False, has_call, at,
                              rbp_gap=rbp_gaps[idx])
            out_lo, out_hi = lo + 8, hi + 8
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "push falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "Pop":
            if lo < 8:
                raise Reject("rsp_underflow", "pop with depth < 8 would raise rsp above entry", at=at)
            if hi + 8 > f.frame_bound:
                raise Reject("frame_bound", "pop read exceeds frame_bound", at=at)
            out_lo, out_hi = lo - 8, hi - 8
            if ins.reg == "rbp":
                out_rbp = None
            if ins.base in ("rsp", "rbp"):
                # pop r/m64 memory destination: effective address uses the
                # incremented rsp for rsp-based operands; rbp is unchanged.
                if ins.base == "rsp":
                    loD = (lo - 8) - ins.disp
                    hiD = (hi - 8) - ins.disp
                    red_zone = ins.disp < 0
                else:
                    if rbp is None:
                        gap = rbp_gaps[idx]
                        if gap is None:
                            raise Reject("fp_unknown", "pop [rbp+disp] while rbp is Top", at=at)
                        eff = gap + ins.disp
                        loD, hiD = lo - eff, hi - eff
                        red_zone = eff < 0
                    else:
                        loD, hiD = rbp[0] - ins.disp, rbp[1] - ins.disp
                        red_zone = False
                if not _store_access_ok(True, False, 8, loD, hiD, None):
                    if hiD + 8 <= 0:
                        raise Reject("access_above_entry",
                                     "pop memory store above entry is not an 8-byte callee-saved frame save", at=at)
                    raise Reject("access_above_entry",
                                 "pop memory store overlaps entry return-address slot or lies above entry_rsp", at=at)
                bound = hiD + 8
                if (bound if bound > 0 else 0) > f.frame_bound:
                    raise Reject("frame_bound", f"pop memory store bound {bound} exceeds frame_bound", at=at)
                if red_zone and has_call:
                    raise Reject("red_zone_call",
                                 "pop memory store rsp-relative negative displacement in a function with a call", at=at)
            la = st.lea_accesses.get(pc)
            if la is not None:
                # lea-derived / constant-index folded memory destination:
                # pop computes the destination EA after rsp += 8, so check
                # against the post-pop depth (-8) and the post-pop displacement.
                # Defer a failure so the existing later restore/error precedence
                # is preserved; it is raised after the per-pc pass if nothing
                # else rejects the function first.
                try:
                    if la.base == "rsp":
                        _check_access(f, p, rbp, "rsp", la.disp - 8, la.width,
                                      la.is_write, la.is_read, False, has_call, at,
                                      store_reg=la.store_reg, depth_shift=-8)
                    else:
                        gap = rbp_gaps[idx]
                        _check_access(f, p, rbp, "rbp", la.disp, la.width,
                                      la.is_write, la.is_read, False, has_call, at,
                                      store_reg=la.store_reg,
                                      rbp_gap=(gap - 8 if gap is not None else None),
                                      depth_shift=-8)
                except Reject as r:
                    if la.base != "rbp":
                        raise
                    if pending_reject is None:
                        pending_reject = r
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "pop falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "Leave":
            # leave = mov rsp,rbp; pop rbp.  Under the depth convention
            # (entry_rsp - rsp; push +8, pop -8): rsp := rbp gives depth
            # rbp_depth, pop rbp raises rsp by 8 so new depth = rbp_depth - 8
            # and rsp = rbp + 8 (the return address is at rbp + 8).  rbp
            # becomes Top.  The saved-rbp read at [rbp] needs rbp_depth >= 8
            # and rbp_hi + 8 <= frame_bound.
            if rbp is None:
                gap = rbp_gaps[idx]
                if gap is None:
                    raise Reject("fp_unknown", "leave while rbp is Top", at=at)
                rbp_lo = lo - gap
                rbp_hi = hi - gap
                why = "leave (in-block rbp gap)"
            else:
                rbp_lo, rbp_hi = rbp
                why = "leave"
            if rbp_lo < 8:
                raise Reject("rsp_underflow", f"{why} pop rbp at depth {rbp_lo} < 8", at=at)
            if rbp_hi + 8 > f.frame_bound:
                raise Reject("frame_bound", f"{why} saved-rbp read exceeds frame_bound", at=at)
            if rbp_hi - 8 > MAX_PHI:
                raise Reject("interval_overflow", f"{why} depth > MAX_PHI", at=at)
            out_lo, out_hi = rbp_lo - 8, rbp_hi - 8
            out_rbp = None
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "leave falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "SubRspImm":
            imm = ins.imm or 0
            if hi + imm > MAX_PHI:
                raise Reject("interval_overflow", "hi + imm > MAX_PHI", at=at)
            out_lo, out_hi = lo + imm, hi + imm
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "sub falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "AddRspImm":
            imm = ins.imm or 0
            if imm > lo:
                raise Reject("rsp_underflow", "add rsp, imm with imm > lo", at=at)
            out_lo, out_hi = lo - imm, hi - imm
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "add falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "LeaRsp":
            disp = ins.imm or 0          # lea rsp,[rsp+disp]: new rsp = rsp + disp
            if disp >= 0:                # rsp rises: depth decreases (guarded like add rsp)
                amt = disp
                if amt > lo:
                    raise Reject("rsp_underflow", "lea rsp,[rsp+amt] with amt > lo", at=at)
                out_lo, out_hi = lo - amt, hi - amt
            else:                        # rsp lowers: depth increases (like sub rsp)
                amt = -disp
                if hi + amt > MAX_PHI:
                    raise Reject("interval_overflow", "hi + (-disp) > MAX_PHI", at=at)
                out_lo, out_hi = lo + amt, hi + amt
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "lea rsp falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "LeaRspRbp":
            # lea rsp,[rbp+disp]: new rsp = rbp + disp, so new depth = rbp_depth - disp.
            disp = ins.imm or 0
            if rbp is None:
                eff = st.rbp_fallback.get(pc)
                if eff is None:
                    raise Reject("fp_unknown", "lea rsp,[rbp+disp] while rbp is Top", at=at)
                nl, nh = lo - eff, hi - eff
            else:
                nl, nh = rbp[0] - disp, rbp[1] - disp
            if nl < 0:
                raise Reject("rsp_underflow", "lea rsp,[rbp+disp] raises rsp above entry", at=at)
            if nh > MAX_PHI:
                raise Reject("interval_overflow", "lea rsp,[rbp+disp] depth > MAX_PHI", at=at)
            out_lo, out_hi = nl, nh
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "lea rsp,[rbp+disp] falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "MovRbpRsp":
            out_rbp = (lo, hi)
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "LeaRbp":
            disp = ins.imm or 0
            nl, nh = lo - disp, hi - disp
            if nl < 0 or nh < 0:
                out_rbp = None
            elif nh > MAX_PHI:
                raise Reject("interval_overflow", "rbp interval > MAX_PHI", at=at)
            else:
                out_rbp = (nl, nh)
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "OtherRbpWrite":
            la = st.lea_accesses.get(pc)
            if la is not None:
                _check_access(f, p, rbp, la.base, la.disp, la.width, la.is_write,
                              la.is_read, False, has_call, at, store_reg=la.store_reg,
                              rbp_gap=rbp_gaps[idx])
            elif (ins.base in ("rsp", "rbp") and ins.width > 0
                  and (ins.is_read or ins.is_write)):
                _check_access(f, p, rbp, ins.base, ins.disp, ins.width, ins.is_write,
                              ins.is_read, False, has_call, at,
                              store_reg=ins.store_reg, rbp_gap=rbp_gaps[idx])
            out_rbp = None
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "CallRel":
            target = pc + ins.length + (ins.imm or 0)
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "call falls off end of region", at=at)
            if target not in ctx.entries_map:
                raise Reject("target_unknown", f"call target {target:#x} is not a certified entry", at=at)
            if lo != hi:
                raise Reject("rsp_not_exact", "call depth not exact", at=at)
            if lo % 16 != 8:
                raise Reject("align", f"call depth {lo} not ≡ 8 (mod 16)", at=at)
            if lo + 8 > f.frame_bound:
                raise Reject("frame_bound", "call return slot depth + 8 exceeds frame_bound", at=at)
            ctx.add_branch_target(target, mid, pc)
            edges.append(starts[idx + 1])

        elif cls == "CallInd":
            # static closure for RIP-relative read-only pointer slots
            if ins.mem_kind == "mem_rip":
                slot = pc + ins.length + (ins.rip_disp or 0)
                val = _ro_pointer(elf, slot)
                if val is not None:
                    _check_indirect_closure(val, tlist, ctx, at)
                    ctx.add_branch_target(val, mid, pc)
            elif ins.mem_kind == "mem_stack":
                _check_access(f, p, rbp, ins.base, ins.disp, 8, False, False, False, has_call, at,
                              rbp_gap=rbp_gaps[idx])
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "call falls off end of region", at=at)
            if lo != hi:
                raise Reject("rsp_not_exact", "indirect call depth not exact", at=at)
            if lo % 16 != 8:
                raise Reject("align", f"call depth {lo} not ≡ 8 (mod 16)", at=at)
            if lo + 8 > f.frame_bound:
                raise Reject("frame_bound", "call return slot depth + 8 exceeds frame_bound", at=at)
            edges.append(starts[idx + 1])

        elif cls == "JmpRel":
            target = pc + ins.length + (ins.imm or 0)
            if f.entry <= target < f.entry + f.size:
                if target not in start_set:
                    raise Reject("decode_mid", f"jmp target {target:#x} is not an instruction start", at=at)
                ctx.add_branch_target(target, mid, pc)
                edges.append(target)
            else:
                if target not in ctx.entries_map:
                    raise Reject("target_unknown", f"jmp target {target:#x} is not a certified entry", at=at)
                ctx.add_branch_target(target, mid, pc)
                if lo != hi:
                    raise Reject("rsp_not_exact", "tail jmp depth not exact", at=at)
                if lo != 0:
                    raise Reject("tail_call", f"tail jmp at depth {lo} != 0", at=at)
                exit_ctrl = True

        elif cls == "Jcc":
            target = pc + ins.length + (ins.imm or 0)
            prev_guard = instrs[idx - 1] if (idx > 0 and instrs[idx - 1].cls == "Guard"
                                             and instrs[idx - 1].end == pc) else None
            trap_guard = (prev_guard is not None
                          and not (f.entry <= target < f.entry + f.size))
            if trap_guard and prev_guard.reg not in (None, "rsp"):
                # Test-first LowerStack shape: cmp reg,r15; jcc overflow; mov rsp,reg.
                # Also allow the Rattle prologue interleaving (frame save/lea rbp
                # between the guard branch and mov rsp,reg) when mov rsp,reg is
                # justified by a matched lea reg,[rsp/rbp+disp] before the guard.
                nxt = instrs[idx + 1] if idx + 1 < len(instrs) else None
                legacy = (nxt is not None and nxt.pc == ins.end and nxt.cls == "NonConstRsp"
                          and nxt.form == "mov_rsp_reg" and nxt.reg == prev_guard.reg)
                matched = any(
                    k > idx and q.cls == "NonConstRsp" and q.pc in restores
                    and q.reg == prev_guard.reg and restores[q.pc][2] < prev_guard.pc
                    for k, q in enumerate(instrs[idx + 1:], start=idx + 1))
                if not (legacy or matched):
                    trap_guard = False
            if f.entry <= target < f.entry + f.size:
                if target not in start_set:
                    raise Reject("decode_mid", f"jcc target {target:#x} is not an instruction start", at=at)
                edges.append(target)
                ctx.add_branch_target(target, mid, pc)
            elif trap_guard:
                # trap/overflow branch of a Guard leaves the function (exit)
                ctx.add_branch_target(target, mid, pc)
            else:
                raise Reject("decode_mid", f"jcc target {target:#x} outside function region", at=at)
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "jcc falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "JmpInd":
            kind = ins.mem_kind
            if kind == "mem_rip":
                slot = pc + ins.length + (ins.rip_disp or 0)
                val = _ro_pointer(elf, slot)
                if val is not None:
                    if val in ctx.entries_map:
                        _check_indirect_closure(val, tlist, ctx, at)
                        ctx.add_branch_target(val, mid, pc)
                        if lo != hi:
                            raise Reject("rsp_not_exact", "indirect tail jmp depth not exact", at=at)
                        if lo != 0:
                            raise Reject("tail_call", "indirect tail jmp at depth != 0", at=at)
                        exit_ctrl = True
                    elif val in start_set:
                        # jump table into the same function
                        if mid not in tlist:
                            raise Reject("target_closure", "jump-table target function id not listed", at=at)
                        ctx.add_branch_target(val, mid, pc)
                        edges.append(val)
                    else:
                        raise Reject("target_closure", f"indirect jmp pointer {val:#x} matches no target", at=at)
                # else: writable/unreadable slot: targets well-formedness only
            elif kind == "mem_stack":
                _check_access(f, p, rbp, ins.base, ins.disp, 8, False, False, False, has_call, at,
                              rbp_gap=rbp_gaps[idx])
                if lo != hi:
                    raise Reject("rsp_not_exact", "indirect tail jmp depth not exact", at=at)
                if lo != 0:
                    raise Reject("tail_call", "indirect tail jmp at depth != 0", at=at)
                exit_ctrl = True
            else:  # register or other-memory indirect jmp: indirect tail jump
                for t in tlist:
                    ctx.add_branch_target(ctx.funcs_by_id[t].entry, mid, pc)
                if lo != hi:
                    raise Reject("rsp_not_exact", "indirect tail jmp depth not exact", at=at)
                if lo != 0:
                    raise Reject("tail_call", f"indirect tail jmp at depth {lo} != 0", at=at)
                exit_ctrl = True

        elif cls == "Ret":
            if lo != hi:
                raise Reject("rsp_not_exact", "ret depth not exact", at=at)
            if lo != 0:
                raise Reject("ret_offset", f"ret at depth {lo} != 0", at=at)
            exit_ctrl = True

        elif cls == "Guard":
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "guard falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "StackOp":
            _check_access(f, p, rbp, ins.base, ins.disp, ins.width, ins.is_write, ins.is_read,
                          ins.writes_rbp, has_call, at, store_reg=ins.store_reg,
                          rbp_gap=rbp_gaps[idx])
            if ins.writes_rbp:
                out_rbp = None
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "stack op falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls in ("Neutral", "LeaStackAddr"):
            la = st.lea_accesses.get(pc)
            if la is not None:
                _check_access(f, p, rbp, la.base, la.disp, la.width, la.is_write,
                              la.is_read, False, has_call, at, store_reg=la.store_reg,
                              rbp_gap=rbp_gaps[idx])
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "falls off end of region", at=at)
            edges.append(starts[idx + 1])

        elif cls == "NonConstRsp":
            dyn = dyn_map.get(pc)
            rest = restores.get(pc)
            if dyn is not None:
                if dyn.kind == "tls":
                    raise Reject("tls_charge", "tls DynEntry is not admissible in this backend", at=at)
                _verify_dyn_witness(elf, ins, pc, dyn, at)
                if hi + dyn.max_delta > MAX_PHI:
                    raise Reject("interval_overflow", "dynamic hull exceeds MAX_PHI", at=at)
                out_lo, out_hi = lo, hi + dyn.max_delta
            elif rest is not None:
                base, disp, _lea_pc = rest
                if base == "rsp":
                    nl, nh = lo - disp, hi - disp
                    why = "matched mov rsp,reg"
                else:
                    if rbp is None:
                        gap = rbp_gaps[idx]
                        if gap is None:
                            raise Reject("fp_unknown", "matched mov rsp,reg uses rbp while rbp is Top", at=at)
                        eff = gap + disp
                        nl, nh = lo - eff, hi - eff
                        why = "matched mov rsp,reg from rbp (in-block gap)"
                    else:
                        nl, nh = rbp[0] - disp, rbp[1] - disp
                        why = "matched mov rsp,reg from rbp"
                if nl < 0:
                    raise Reject("rsp_underflow", f"{why} raises rsp above entry", at=at)
                if nh > MAX_PHI:
                    raise Reject("interval_overflow", f"{why} depth > MAX_PHI", at=at)
                out_lo, out_hi = nl, nh
            else:
                raise Reject("unsupported_rsp", f"non-constant rsp write ({ins.form}) without DynEntry or matched frame setup", at=at)
            if not _child_instrs_next_exists(idx, len(instrs)):
                raise Reject("decode_overrun", "dynamic site falls off end of region", at=at)
            edges.append(starts[idx + 1])

        else:
            raise Reject("unsupported_instr", f"unclassified instruction {cls}", at=at)

        # ---- edge containment (post-fixpoint) ----
        for tgt in edges:
            j = idx_by_pc.get(tgt)
            if j is None:
                raise Reject("missing_pc_invariant", f"no PcEntry for target {tgt:#x}", at=at)
            claim = f.pcs[j]
            if not _contains(claim, out_lo, out_hi, out_rbp):
                raise Reject("interval_inconsistent",
                             f"out state not contained at {tgt:#x}", at=at)

    # ---- move-first window (P2) pass ----
    if pending_reject is not None:
        raise pending_reject
    st.w_max = _check_window(f, st, ctx)
    return st


def _check_pc_alignment(f: FuncCert, starts: List[int]) -> None:
    mid = f.mir_id
    i = j = 0
    np, ns = len(f.pcs), len(starts)
    while i < np or j < ns:
        if i < np and j < ns and f.pcs[i].pc == starts[j]:
            i += 1
            j += 1
        elif j >= ns:
            raise Reject("extra_pc", f"pcs has extra entry {f.pcs[i].pc:#x}", at=(mid, f.pcs[i].pc))
        elif i >= np:
            raise Reject("missing_pc", f"decoded pc {starts[j]:#x} not in pcs", at=(mid, starts[j]))
        elif f.pcs[i].pc < starts[j]:
            raise Reject("extra_pc", f"pcs entry {f.pcs[i].pc:#x} is not an instruction start",
                         at=(mid, f.pcs[i].pc))
        else:
            raise Reject("missing_pc", f"decoded pc {starts[j]:#x} missing from pcs", at=(mid, starts[j]))


def _check_access(f: FuncCert, p: PcEntry, rbp: Optional[Tuple[int, int]], base: Optional[str],
                  disp: int, width: int, is_write: bool, is_read: bool, writes_rbp: bool,
                  has_call: bool, at: At, store_reg: Optional[str] = None,
                  rbp_gap: Optional[int] = None, depth_shift: int = 0) -> None:
    """Section 2.4 access bounds for an [rsp+disp]/[rbp+disp] operand.

    When rbp is Top but an in-block rbp-rsp gap is known at this pc, an
    rbp-based access is resolved to its rsp-relative effective displacement
    gap + disp and checked like an rsp-based access.  depth_shift shifts the
    claimed rsp depth interval for accesses whose effective address is
    evaluated against a post-instruction rsp (folded pop [base+index*scale],
    where pop increments rsp before the destination EA and the passed
    displacement is relative to that post-pop rsp).
    """
    red_zone = False
    if base == "rsp":
        loD = (p.lo + depth_shift) - disp
        hiD = (p.hi + depth_shift) - disp
        red_zone = disp < 0
    elif base == "rbp":
        if rbp is None:
            if rbp_gap is None:
                raise Reject("fp_unknown", "[rbp+disp] access while rbp is Top", at=at)
            eff = rbp_gap + disp
            loD = (p.lo + depth_shift) - eff
            hiD = (p.hi + depth_shift) - eff
            red_zone = eff < 0
        else:
            loD = rbp[0] - disp
            hiD = rbp[1] - disp
    else:
        return  # non-stack memory operand: ignored for the stack bound
    if is_write and not _store_access_ok(is_write, is_read, width, loD, hiD, store_reg):
        if hiD + width <= 0:
            raise Reject("access_above_entry",
                         "above-entry store is not an 8-byte callee-saved frame save", at=at)
        raise Reject("access_above_entry",
                     "store overlaps entry return-address slot or lies above entry_rsp", at=at)
    bound = hiD + width
    if (bound if bound > 0 else 0) > f.frame_bound:
        raise Reject("frame_bound", f"stack access bound {bound} exceeds frame_bound", at=at)
    if red_zone and has_call:
        raise Reject("red_zone_call", "rsp-relative negative displacement (red zone) in a function with a call",
                     at=at)
    # loD + width is bounded by hiD + width; Python ints never wrap.


def _check_indirect_closure(val: int, targets: List[int], ctx: _Ctx, at: At) -> None:
    ids_at = ctx.entries_map.get(val)
    if not ids_at:
        raise Reject("target_closure", f"pointer slot value {val:#x} is not a certified entry", at=at)
    tset = set(targets)
    for g in ids_at:
        if g not in tset:
            raise Reject("target_closure", f"target id {g} at entry {val:#x} not listed in targets", at=at)


def _verify_dyn_witness(elf: ElfImage, ins: Instr, pc: int, dyn: DynEntry, at: At) -> None:
    """Stage-L1 DynEntry witness check (prototype interpretation, see report)."""
    if dyn.witness == "literal":
        if ins.form == "mov_rsp_imm" and ins.imm is not None:
            if ins.imm < 0 or ins.imm > dyn.max_delta:
                raise Reject("dynamic_witness",
                             f"immediate size {ins.imm} not in [0, max_delta {dyn.max_delta}]", at=at)
            return
        raise Reject("dynamic_witness", "literal witness requires an immediate size operand (mov rsp, imm)", at=at)
    # rodata_const
    if ins.form == "mov_rsp_mem_rip" and ins.rip_disp is not None:
        eff = pc + ins.length + ins.rip_disp
        if dyn.source != eff:
            raise Reject("dynamic_witness", f"source {dyn.source:#x} != effective address {eff:#x}", at=at)
        width = ins.width if ins.width in (4, 8) else 8
        raw = elf.ro_bytes(dyn.source, width)
        if raw is None:
            raise Reject("dynamic_witness", "size source not in a PF_W-clear PT_LOAD", at=at)
        word = int.from_bytes(raw, "little")
        if word > dyn.max_delta:
            raise Reject("dynamic_witness", f"rodata const {word} > max_delta {dyn.max_delta}", at=at)
        return
    raise Reject("dynamic_witness", "rodata_const witness requires a RIP-relative load into rsp", at=at)


def _cfg_successors(st: _FuncState, idx: int, f: FuncCert, ctx: _Ctx) -> List[int]:
    """Successor instruction addresses for the window pass (intra-function edges)."""
    ins = st.instrs[idx]
    n = len(st.instrs)
    nxt = [st.instrs[idx + 1].pc] if idx + 1 < n else []
    cls = ins.cls
    if cls in ("Push", "Pop", "SubRspImm", "AddRspImm", "LeaRsp", "LeaRspRbp", "MovRbpRsp",
               "LeaRbp", "LeaStackAddr", "OtherRbpWrite", "CallRel", "CallInd", "Guard",
               "StackOp", "Neutral", "NonConstRsp", "Leave"):
        return nxt
    if cls == "Jcc":
        target = ins.pc + ins.length + (ins.imm or 0)
        out = list(nxt)
        if f.entry <= target < f.entry + f.size and target in st.by_pc:
            out.append(target)
        return out
    if cls == "JmpRel":
        target = ins.pc + ins.length + (ins.imm or 0)
        if f.entry <= target < f.entry + f.size and target in st.by_pc:
            return [target]
        return []
    if cls == "JmpInd":
        if ins.mem_kind == "mem_rip":
            slot = ins.pc + ins.length + (ins.rip_disp or 0)
            val = _ro_pointer(ctx.elf, slot)
            if val is not None and f.entry <= val < f.entry + f.size and val in st.by_pc:
                return [val]
        return []
    if cls == "Ret":
        return []
    return nxt


def _check_window(f: FuncCert, st: _FuncState, ctx: _Ctx) -> int:
    """Flow-sensitive hull of rsp lowering since the last successful rsp/r15 guard.

    P2 applies under both probe policies (`claim` and `explicit`): the explicit
    policy adds P3 page-probe witnesses on top of P1+P2, it does not replace P2.

    s(pc) = max over paths of cumulative net lowering since last guard reset,
    clamped at 0.  A Guard is `cmp rsp,r15` (or test-first `cmp reg,r15`)
    immediately followed (fall-through) by a Jcc whose target leaves the
    function (trap).  For `cmp rsp,r15` the fall-through edge resets s := 0; for
    test-first `cmp reg,r15; jcc; mov rsp,reg` the checked `mov rsp,reg` resets
    s := 0.  Any out_s > reserve rejects window_exceeded.

    Call* is a transient dip, not a permanent lowering: the call pushes its
    return slot at rsp-8 and the callee returns to the same rsp, and the callee
    accounts for its own body from its own entry/window.  So the call site
    checks and records the peak s + 8 (reserve and w_max), but propagates s
    unchanged to the fall-through.  Loops containing a call at stable depth
    therefore converge instead of accumulating +8 per lap; loops whose own
    push/sub/lea depth grows each lap still grow and reject.
    """
    instrs = st.instrs
    n = len(instrs)
    guard_reset_at: Set[int] = set()       # pcs whose execution resets s to 0
    for idx, ins in enumerate(instrs):
        if ins.cls == "Guard" and idx + 1 < n and instrs[idx + 1].cls == "Jcc":
            jc = instrs[idx + 1]
            if jc.pc != ins.end:
                continue
            target = jc.pc + jc.length + (jc.imm or 0)
            if not (f.entry <= target < f.entry + f.size):
                if ins.reg in (None, "rsp"):
                    guard_reset_at.add(jc.pc)
                else:
                    if idx + 2 < n:
                        mv = instrs[idx + 2]
                        if (mv.pc == jc.end and mv.cls == "NonConstRsp"
                                and mv.form == "mov_rsp_reg" and mv.reg == ins.reg):
                            guard_reset_at.add(mv.pc)
                    for k in range(idx + 2, n):
                        mv = instrs[k]
                        rest = st.restores.get(mv.pc)
                        if (mv.cls == "NonConstRsp" and rest is not None
                                and mv.reg == ins.reg and rest[2] < ins.pc):
                            guard_reset_at.add(mv.pc)
                            break
    entry_pc = st.instrs[0].pc
    s_in: Dict[int, int] = {entry_pc: 0}
    w_max = 0
    pending = [entry_pc]
    in_queue = set(pending)
    idx_by_pc = st.idx_by_pc
    steps = 0
    while pending:
        pc = pending.pop()
        in_queue.discard(pc)
        idx = idx_by_pc[pc]
        ins = instrs[idx]
        s = s_in[pc]
        call_peak = None
        if pc in guard_reset_at:
            out_s = 0
        else:
            delta = 0
            if ins.cls == "Push":
                delta = 8
            elif ins.cls == "SubRspImm":
                delta = ins.imm or 0
            elif ins.cls == "LeaRsp":
                delta = -(ins.imm or 0)   # depth change: disp<0 lowers rsp -> depth grows
            elif ins.cls == "LeaRspRbp":
                if pc in st.rbp_fallback:
                    delta = -st.rbp_fallback[pc]
                else:
                    p = f.pcs[idx]
                    if p.rbp_lo is not None:
                        delta = (p.rbp_hi - (ins.imm or 0)) - p.lo
                    else:
                        delta = -(ins.imm or 0)
            elif ins.cls in ("CallRel", "CallInd"):
                # transient return-slot push: peak only, no post-call lowering
                call_peak = s + 8
                delta = 0
            elif ins.cls == "Pop":
                delta = -8
            elif ins.cls == "AddRspImm":
                delta = -(ins.imm or 0)
            elif ins.cls == "NonConstRsp":
                dyn = st.dyn_map.get(pc)
                if dyn is not None:
                    delta = dyn.max_delta
                else:
                    rest = st.restores.get(pc)
                    if rest is None:
                        delta = 0
                    elif rest[0] == "rsp":
                        delta = -(rest[1])
                    else:
                        gap = st.rbp_gaps[idx] if idx < len(st.rbp_gaps) else None
                        if gap is not None:
                            delta = -(gap + rest[1])
                        else:
                            p = f.pcs[idx]
                            if p.rbp_lo is not None:
                                delta = (p.rbp_hi - rest[1]) - p.lo
                            else:
                                delta = 0
            elif ins.cls == "Leave":
                gap = st.rbp_gaps[idx] if idx < len(st.rbp_gaps) else None
                if gap is not None:
                    delta = -(gap) - 8
                else:
                    p = f.pcs[idx]
                    if p.rbp_lo is not None:
                        delta = (p.rbp_hi - 8) - p.lo
                    else:
                        delta = 0
            out_s = s + delta
            if out_s < 0:
                out_s = 0
        peak = out_s if call_peak is None else max(out_s, call_peak)
        if peak > RESERVE:
            raise Reject("window_exceeded", f"since-check lowering {peak} exceeds reserve {RESERVE}",
                         at=(f.mir_id, pc))
        if s > w_max:
            w_max = s
        if call_peak is not None and call_peak > w_max:
            w_max = call_peak
        if out_s > w_max:
            w_max = out_s
        steps += 1
        if steps > 2000000:
            raise Reject("resource_limit", "window fixpoint step budget exceeded", at=(f.mir_id, pc))
        for succ in _cfg_successors(st, idx, f, ctx):
            cur = s_in.get(succ)
            if cur is None or out_s > cur:
                s_in[succ] = out_s
                if succ not in in_queue:
                    pending.append(succ)
                    in_queue.add(succ)
    return w_max


# ---- Stage C: probe policy ---------------------------------------------------

def _leave_drop_amount(idx: int, rbp_gaps: List[Optional[int]],
                       lo: int, hi: int,
                       rbp_lo: Optional[int], rbp_hi: Optional[int]) -> int:
    """Static rsp-lowering amount of leave for P2/P3 accounting.

    leave sets rsp = rbp + 8, so the depth change is -(gap) - 8 where
    gap = rbp - rsp at the leave pc.  When the gap is unknown but the claimed
    rbp interval is known, the conservative maximum lowering is
    (rbp_hi - 8) - lo.  Returns 0 when neither is known (leave rejects
    fp_unknown in that case).
    """
    gap = rbp_gaps[idx] if idx < len(rbp_gaps) else None
    if gap is not None:
        return -(gap) - 8
    if rbp_lo is not None and rbp_hi is not None:
        return (rbp_hi - 8) - lo
    return 0


def _restore_drop_amount(rest: Tuple[str, int, int], idx: Optional[int],
                         rbp_gaps: Optional[List[Optional[int]]],
                         lo: Optional[int], rbp_lo: Optional[int],
                         rbp_hi: Optional[int]) -> int:
    base, disp, _lea_pc = rest
    old = -disp
    if base == "rsp":
        return old
    if old >= 4096:
        return old
    gap = (rbp_gaps[idx] if (rbp_gaps is not None and idx is not None
                             and idx < len(rbp_gaps)) else None)
    actual = None
    if gap is not None:
        actual = -(gap + disp)
    elif lo is not None and rbp_lo is not None and rbp_hi is not None:
        actual = (rbp_hi - disp) - lo
    if actual is not None and old < 4096 <= actual:
        return actual
    return old


def _static_drop_amount(ins: Instr, restores: Dict[int, Tuple[str, int, int]],
                        dyn_map: Optional[Dict[int, DynEntry]] = None,
                        rbp_gaps: Optional[List[Optional[int]]] = None,
                        idx: Optional[int] = None,
                        lo: Optional[int] = None,
                        rbp_lo: Optional[int] = None,
                        rbp_hi: Optional[int] = None) -> int:
    """Static rsp-lowering amount of an instruction for P3 probe rules.

    SubRspImm: imm; LeaRsp: -imm; matched mov rsp,reg frame restore: effective
    lowering (-disp for rsp-based; -(gap+disp) or claimed-rbp-interval bound
    for rbp-based; the same accounting as the P2 window pass).  A DynEntry on
    the pc takes precedence over a matched restore (dynamic lowering, not
    static).  Leave is handled separately by _leave_drop_amount.
    """
    if ins.cls == "SubRspImm":
        return ins.imm or 0
    if ins.cls == "LeaRsp":
        return -(ins.imm or 0)
    if ins.cls == "LeaRspRbp":
        disp = ins.imm or 0
        gap = (rbp_gaps[idx] if (rbp_gaps is not None and idx is not None
                                 and idx < len(rbp_gaps)) else None)
        if gap is not None:
            return -(gap + disp)
        if lo is not None and rbp_lo is not None and rbp_hi is not None:
            return (rbp_hi - disp) - lo
        return -(disp)
    if ins.cls == "NonConstRsp":
        if dyn_map is not None and ins.pc in dyn_map:
            return 0
        rest = restores.get(ins.pc)
        if rest is not None:
            return _restore_drop_amount(rest, idx, rbp_gaps, lo, rbp_lo, rbp_hi)
    return 0


def _check_probes(cert: StackCert, ctx: _Ctx, states: Dict[int, _FuncState], policy: str) -> None:
    if policy == "claim":
        for f in cert.functions:
            if f.probes:
                raise Reject("probe_unexpected", "probes present under claim policy",
                             at=(f.mir_id, f.probes[0].drop_pc))
        return

    # explicit policy
    for f in cert.functions:
        st = states[f.mir_id]
        mid = f.mir_id
        # ordering: ascending drop_pc, unique
        prev = -1
        for w in f.probes:
            if w.drop_pc <= prev:
                raise Reject("probe_order", "probes not ascending/unique by drop_pc", at=(mid, w.drop_pc))
            prev = w.drop_pc
        wmap = {w.drop_pc: w for w in f.probes}

        # every large static lowering must have a witness (including matched
        # mov rsp,reg frame restores whose matched delta -disp >= 4096 and
        # leave whose combined rbp+8 drop is >= 4096)
        for idx, ins in enumerate(st.instrs):
            if ins.cls == "Leave":
                p = f.pcs[idx]
                drop = _leave_drop_amount(idx, st.rbp_gaps, p.lo, p.hi,
                                          p.rbp_lo, p.rbp_hi)
            else:
                p = f.pcs[idx]
                drop = _static_drop_amount(ins, st.restores, st.dyn_map,
                                           st.rbp_gaps, idx, p.lo, p.rbp_lo, p.rbp_hi)
            if drop >= 4096 and ins.pc not in wmap:
                raise Reject("probe_missing", f"no ProbeWitness for drop at {ins.pc:#x}",
                             at=(mid, ins.pc))

        for w in f.probes:
            _check_probe_witness(f, st, w, ctx, mid)


def _check_probe_witness(f: FuncCert, st: _FuncState, w: ProbeWitness, ctx: _Ctx, mid: int) -> None:
    at = (mid, w.drop_pc)
    drop_idx = st.idx_by_pc.get(w.drop_pc)
    if drop_idx is None:
        raise Reject("probe_unexpected", "drop_pc is not a decoded instruction start", at=at)
    ins = st.instrs[drop_idx]
    p = f.pcs[drop_idx]
    if ins.cls in ("SubRspImm", "LeaRsp", "LeaRspRbp"):
        drop_amt = _static_drop_amount(ins, st.restores, st.dyn_map,
                                       st.rbp_gaps, drop_idx, p.lo,
                                       p.rbp_lo, p.rbp_hi)
    elif ins.cls == "Leave":
        drop_amt = _leave_drop_amount(drop_idx, st.rbp_gaps, p.lo, p.hi,
                                      p.rbp_lo, p.rbp_hi)
    elif ins.cls == "NonConstRsp":
        rest = st.restores.get(w.drop_pc)
        if rest is None or w.drop_pc in st.dyn_map:
            raise Reject("probe_unexpected",
                         "drop_pc is not a SubRspImm/LeaRsp/lea rsp,[rbp]/leave/matched-restore lowering", at=at)
        drop_amt = _restore_drop_amount(rest, drop_idx, st.rbp_gaps,
                                        p.lo, p.rbp_lo, p.rbp_hi)
    else:
        raise Reject("probe_unexpected",
                     "drop_pc is not a SubRspImm/LeaRsp/lea rsp,[rbp]/leave/matched-restore lowering", at=at)
    if drop_amt <= 0:
        raise Reject("probe_unexpected", "drop_pc is not a positive lowering", at=at)

    m = len(w.touch_pcs)
    if m == 0 or len(w.ks) != m:
        raise Reject("probe_order", "touch_pcs/ks empty or length mismatch", at=at)

    # touch_pcs must be the consecutively preceding instructions of drop_pc
    if drop_idx < m:
        raise Reject("probe_order", "not enough preceding instructions for touch_pcs", at=at)
    for i in range(m):
        expected = st.instrs[drop_idx - m + i].pc
        if w.touch_pcs[i] != expected:
            raise Reject("probe_order",
                         f"touch_pcs[{i}]={w.touch_pcs[i]:#x} is not the consecutive predecessor {expected:#x}",
                         at=at)

    # ks ordering and gap bounds (checked before touch-depth matching)
    ks = w.ks
    if ks[0] > 4096:
        raise Reject("probe_gap", "k_1 > 4096", at=at)
    for i in range(1, m):
        if ks[i] <= ks[i - 1]:
            raise Reject("probe_order", f"ks not strictly increasing at {i}", at=at)
        if ks[i] - ks[i - 1] > 4096:
            raise Reject("probe_gap", f"k_{i+1} - k_i = {ks[i] - ks[i - 1]} > 4096", at=at)
    if drop_amt - ks[-1] > 4096:
        raise Reject("probe_gap", f"drop - k_m = {drop_amt - ks[-1]} > 4096", at=at)

    # each q_i must be a stack store to depth k_i relative to entry
    for i, q in enumerate(w.touch_pcs):
        qins = st.by_pc.get(q)
        if qins is None:
            raise Reject("probe_order", f"touch pc {q:#x} is not a decoded instruction", at=at)
        if qins.cls != "StackOp" or not qins.is_write:
            raise Reject("probe_order", f"touch pc {q:#x} is not a stack store", at=at)
        qp = f.pcs[st.idx_by_pc[q]]
        k = ks[i]
        if qins.base == "rsp":
            loD, hiD = qp.lo - qins.disp, qp.hi - qins.disp
            if not (loD <= k <= hiD):
                raise Reject("probe_order", f"touch depth k={k} not implied by [lo,hi] at {q:#x}", at=at)
        elif qins.base == "rbp":
            if qp.rbp_lo is None:
                qidx = st.idx_by_pc[q]
                gap = st.rbp_gaps[qidx] if qidx < len(st.rbp_gaps) else None
                if gap is None:
                    raise Reject("probe_order", f"rbp Top at touch pc {q:#x}", at=at)
                eff = gap + qins.disp
                loD, hiD = qp.lo - eff, qp.hi - eff
            else:
                loD, hiD = qp.rbp_lo - qins.disp, qp.rbp_hi - qins.disp
            if not (loD <= k <= hiD):
                raise Reject("probe_order", f"touch depth k={k} not implied by rbp interval at {q:#x}", at=at)
        else:
            raise Reject("probe_order", f"touch pc {q:#x} is not rsp/rbp-based", at=at)

    # predecessor avoidance: no branch/jump/call from outside the sequence into it
    forbidden = set(w.touch_pcs) | {w.drop_pc}
    for addr in forbidden:
        for (src_mid, src_pc) in ctx.branch_map.get(addr, []):
            if src_pc not in w.touch_pcs and src_pc != w.drop_pc:
                raise Reject("probe_predecessor",
                             f"control transfer at ({src_mid},{src_pc:#x}) targets probe pc {addr:#x}", at=at)
