"""x86-64 decoder subset for the rq1-stack-cert checker.

The subset is a concrete encoding of the instruction classes listed in
certificate-checker-design-2026-12-23.md section 2.3 (table "Classes the checker
understands"), extended toward the instruction forms emitted by the Rattle
baseline and optimizing backends (see compiler/backend/x86/assembler/src/encode.rt
and compiler/backend/x86/encode/src/table.rt):

    Push / Pop / SubRspImm / AddRspImm / LeaRsp / LeaRspRbp / MovRbpRsp /
    LeaRbp / OtherRbpWrite / CallRel / CallInd / JmpRel / JmpInd / Jcc / Ret /
    Leave / Guard / StackOp / Neutral / NonConstRsp (non-immediate rsp write;
    the checker maps it to unsupported_rsp, a DynEntry, or a matched frame
    restore).  LeaStackAddr covers lea GPR,[rsp/rbp+disp] stack-address
    computations (never a stack-pointer write by itself).  Leave (C9) is
    decoded explicitly as mov rsp,rbp; pop rbp.

Rejected as ``unsupported_instr``: enter, ret imm16, far ret, string
ops, xlat, syscall/int/ud2/hlt (runtime-only; excluded from the certified
user-code subset), pushfq/popfq, loop*, push/pop segment, x87, unknown
SSE/AVX forms, 0x67/segment prefixes,
LOCK on unsupported opcodes, and F2/F3/66 prefixes on forms outside the
extended table.  Rejected as ``decode``: byte sequences that are not valid
long-mode encodings in this table (unassigned opcodes, bad ModRM extension,
over-length).  ``decode_overrun`` means the instruction would extend past the
end of the caller-supplied buffer (the certified function region).
``unsupported_operand``: memory operand with a stack base (rsp/rbp) plus an
index register, or an instruction that copies rsp/rbp into another GPR/XMM via
mov/lea/alu/cmov/imul/shld/shrd/movbe/crc32 (a derived stack pointer the
interval domain cannot track; 64-bit mov GPR,rsp and mov GPR,rbp are the
accepted LeaStackAddr copy origins).  Non-stack GPR memory accesses carry
base_reg/disp/width/read/write metadata; RIP-relative and absolute non-branch
memory accesses carry mem_kind="mem_rip"/"abs" (base_reg=None) with the same
read/write/dest/store metadata.  Indexed memory operands keep base_reg=None
and mem_kind=None (frozen shape) and carry index_reg/scale/sib_base_reg so
the shared provenance resolver can reject stack-derived indexed accesses.
GPR-writing instructions carry dest_reg/extra_writes (plus src_reg for 64-bit
reg-reg mov copies and arith_op/arith_imm for exact 64-bit register self
adjustments) for lea-derived stack-access provenance.  Neutral integer codegen
forms record their GPR writes: 98 (cbw/cwde/cdqe) and 9F (lahf) write rax, 99
(cwd/cdq/cqo) writes rdx, 90+rd xchg writes both rax and the selected register
(or classifies rsp/rbp destinations as NonConstRsp/OtherRbpWrite); 9B wait and
flag-only forms write no GPR.  0F A4/A5/AC/AD shld/shrd (dest r/m read+write,
flags clobbered), 0F 38 F0/F1 movbe (pure move, no flags) and F2 0F 38 F0/F1
crc32 (dest GPR written, source read, flags untouched) are decoded with the
same stack/dest/store classes; enter (C8) and ret imm16 (C2) stay rejected.
0F AE E8/F0/F8 lfence/mfence/sfence are GPR-free Neutral barriers (no memory
operand); 0F AE /7 clflush m8 is a read-class memory operand (StackOp read
for rsp/rbp bases, metadata-carrying Neutral otherwise) and cannot write a
GPR or move the stack pointer; all other 0F AE forms stay unsupported_instr.
Round 8 adds bare 0F BC/BD bsf/bsr (32/64 and 66 16-bit partial-write kill),
0F BA /4-/7 bt/bts/btr/btc imm8 (read-only bt / dynamic-write dest kill),
accumulator-immediate ALU forms (04/05+grp etc.; adc/sbb and other groups
kill only), F3 0F 7E movq xmm,xmm/m64 and 66 0F D6 movq xmm/m64,xmm, and
reclassifies 0F 18 /0-/3 prefetch as a width-1 read-class memory operand
(register operand rejects).  cmovcc remains conditional: its destination
write is only a kill (never an unconditional copy); setcc writes kill the
full canonical GPR byte partial write.
Pure register immediate moves (B8+rd and C7 /0, mod=3) record the exact
64-bit value in const_imm when the write is full-width: REX.W B8+rd imm64 or
REX.W C7 /0 imm32 sign-extended, and 32-bit B8+rd / C7 /0 imm32 zero-extended
to 64 bits.  16-bit and 8-bit immediate moves, rsp/rbp destinations, and all
other forms leave const_imm=None; the shared resolver tracks these constants
only intra-block and folds constant-indexed stack-derived accesses.
Additional additive const_op metadata (const_src/const_width/const_arg, plus
const_index/const_scale for lea) marks exact constant-producing register
operations for the resolver's propagation: 64/32-bit reg-reg mov copies
(89/8B), xor/sub same-register zero idioms (31/29 and REX.W), add/sub
reg,imm8/imm32 (80/81/83 and accumulator 05/2D), inc/dec reg (FF /0 /1),
shl/shr/sal/sar reg,imm8 or by 1 (C1 /4 /5 /6 /7 and D1 /4 /5 /6 /7,
32/64-bit only), 64/32-bit lea reg,[base(+index*scale)+disp] over known GPR
base/index constants (8D), movzx/movsx from a register source (0F B6/B7/BE/BF)
and REX.W movsxd reg,reg (63).  The shift count must be < width and shl/sal
must not move bits out of the operand width; sar only propagates non-negative
values.  Round 8 adds bitwise/logical and imul constant ops (32/64-bit only,
pure register forms): and/or/xor reg,imm8/imm32 (81/83 /1 /4 /6) and
accumulator 0D/25/35 with const_op="and"/"or"/"xor", const_width 4/8 and
const_arg signed imm32/imm8; and/or/xor reg,reg (09/21/23/31/33, const_src);
not/neg reg (F7 /2 /3, const_op="not"/"neg"); imul r,r/m,imm (69/6B,
const_op="imul3", const_src, signed imm8/imm32 in const_arg) and imul
r,r/m (0F AF, const_op="imul2", const_src, reads dest and source).
16-bit 66-prefixed partial-write forms, 8-bit forms (including 80 bitwise),
rotate, shift-by-CL (D2/D3), xchg, F7 /4 /5 one-operand mul/imul, division
and all memory or other ALU forms leave const_op=None and only kill the
constant.  Opcode 0B (or r,r/m) remains outside the frozen one-byte table.
Round 9 extends the legacy (non-VEX) SSE table with XMM-only packed forms:
0F 58/59/5C/5E/51 bare (ps) and 66 (pd) are read-class width-16 memory
operands (register forms Neutral); 0F 5A bare cvtps2pd reads width 8 and
66 0F 5A cvtpd2ps reads width 16; 0F 54/55/56/57 (andps/andnps/orps/xorps,
66 = pd variants) and 66 0F DB/DF/EB/EF (pand/pandn/por/pxor) are read-class
width-16 memory operands or Neutral; bare 0F DB/DF/EB/EF stay rejected as
MMX.  0F 2F / 66 0F 2F comiss/comisd read width 4/8 like ucomiss/ucomisd.
F2/F3 0F 2D cvtsd2si/cvtss2si round the existing F2/F3 0F 2C path: GPR
destination kill (dest_reg, rsp -> NonConstRsp, rbp -> OtherRbpWrite) with
read-class width 8/4 memory metadata.  None of these new forms writes any
GPR except the explicit 0F 2C/2D destination; memory operands are read-only
and stack-relative operands use the normal StackOp read bounds.
Round 10 adds rol/ror (C0/C1/D0/D1/D2/D3 /0 /1, byte/16/32/64 incl. 66; 16-bit
66 shifts /4-/7 and rcl/rcr /2 /3 stay rejected), 32/64-bit register const
metadata for rol/ror (const_op="rol"/"ror" for C1/D1; const_cl for D3 by CL)
and 32/64-bit F7 /4-/7 one-operand mul/imul/div/idiv (dest_reg="rax",
extra_writes=("rdx",), const_op="mul1"/"imul1"/"div"/"idiv", const_src,
const_width; rsp/rbp operands rejected), plus packed integer SSE2
66 0F 60-6D/74-76 (read width 16) and 66 0F 71/72/73 imm8 shift groups
(XMM-only, mod=3, imm8 consumed).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

REGS = ["rax", "rcx", "rdx", "rbx", "rsp", "rbp", "rsi", "rdi",
        "r8", "r9", "r10", "r11", "r12", "r13", "r14", "r15"]


class DecodeError(Exception):
    def __init__(self, code: str, detail: str = ""):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


@dataclass(frozen=True)
class Instr:
    pc: int
    length: int
    cls: str
    imm: Optional[int] = None          # SubRspImm/AddRspImm amount, Lea disp, rel, mov_rsp_imm value
    disp: int = 0                      # memory displacement (signed) for StackOp / CallInd / JmpInd
    width: int = 0                     # memory access width in bytes
    base: Optional[str] = None         # "rsp" | "rbp" for StackOp / mem_stack call/jmp
    mem_kind: Optional[str] = None     # CallInd/JmpInd: "reg"|"mem_rip"|"mem_stack"|"mem_other"; Neutral/Push/Pop memory: "mem_rip"|"abs"|"mem_stack"|"mem_other"
    rip_disp: Optional[int] = None     # disp32 for RIP-relative memory forms
    is_write: bool = False             # StackOp writes stack memory
    is_read: bool = False              # StackOp reads stack memory
    reg: Optional[str] = None          # Pop register, indirect call/jmp register, Guard compared reg, mov_rsp_reg source
    form: Optional[str] = None         # NonConstRsp form tag
    writes_rbp: bool = False           # instruction also makes rbp Top (e.g. mov rbp,[rsp+d])
    dest_reg: Optional[str] = None     # GPR destination (RIP-relative load, stack load, LeaStackAddr, reg write)
    store_reg: Optional[str] = None    # GPR source of a stack-memory store
    base_reg: Optional[str] = None     # non-stack GPR address base for stack-address provenance
    extra_writes: Tuple[str, ...] = () # additional GPRs written (xchg/cmpxchg/xadd/mul/div/mulx)
    src_reg: Optional[str] = None      # pure 64-bit reg-reg mov source (provenance copy)
    arith_op: Optional[str] = None     # exact 64-bit self adjust: add/sub/inc/dec/lea
    arith_imm: int = 0                 # signed adjustment applied to dest_reg
    index_reg: Optional[str] = None    # SIB index GPR of an indexed memory operand
    scale: Optional[int] = None        # SIB scale factor (1/2/4/8) when indexed
    sib_base_reg: Optional[str] = None # base GPR of an indexed memory operand
                                       # (base_reg stays None for indexed forms)
    const_imm: Optional[int] = None    # exact 64-bit constant written to dest_reg by
                                       # mov reg64,imm64 / mov reg64,imm32 sign-extended
                                       # (C7 /0 REX.W) or mov r32,imm32 zero-extended
                                       # (B8+rd / C7 /0 without REX.W); None otherwise
    const_op: Optional[str] = None     # constant-propagation op updating dest_reg:
                                       # "mov" (reg copy), "zero" (xor/sub same reg),
                                       # "add"/"sub"/"inc"/"dec", "shl"/"shr"/
                                       # "sal"/"sar", "lea", "movzx"/"movsx",
                                       # "and"/"or"/"xor", "not"/"neg",
                                       # "imul2"/"imul3", "rol"/"ror",
                                       # "mul1"/"imul1"/"div"/"idiv" (implicit
                                       # rax/rdx results from F7 /4-/7)
    const_cl: Optional[str] = None     # by-CL rotate ("rol"/"ror") folding when
                                       # rcx holds a tracked constant; const_op
                                       # stays None for frozen by-CL metadata
    const_src: Optional[str] = None    # source GPR for const_op == "mov",
                                       # lea base GPR, movzx/movsx source,
                                       # bitwise reg source, imul source, or
                                       # operand of F7 /4-/7 one-operand ops
    const_width: int = 0               # result width in bytes (4 or 8) for const_op
    const_arg: int = 0                 # signed immediate / shift count / lea disp /
                                       # movzx-movsx source width in bits
    const_index: Optional[str] = None  # lea index GPR (None when not indexed)
    const_scale: int = 1               # lea index scale factor (1/2/4/8)
    raw_load: bool = False             # plain mov load: destination is raw memory qword
    raw_mov: bool = False              # plain mov 8-byte GPR/memory transfer (matcher-qualified)
    xchg_regs: Tuple[str, ...] = ()    # 64-bit reg-reg xchg pair (provenance swap)
    xchg_rbp: Optional[str] = None     # 64-bit xchg with rbp: GPR receiving old rbp
    taint_src: Optional[str] = None    # source GPR of an unmodeled arithmetic form
    xmm_gpr: Optional[str] = None      # GPR bitwise-transferred to/from XMM (movd/movq reg)
    cond_src: Optional[str] = None     # 64-bit cmovcc GPR source (conditional copy)

    @property
    def end(self) -> int:
        return self.pc + self.length


def _s8(b: int) -> int:
    return b - 0x100 if b >= 0x80 else b


def _s32(buf: bytes, pos: int) -> int:
    v = int.from_bytes(buf[pos:pos + 4], "little")
    return v - 0x100000000 if v >= 0x80000000 else v


class _Cur:
    """Bounded cursor over one function's bytes."""

    def __init__(self, buf: bytes, pos: int):
        self.buf = buf
        self.pos = pos
        self.start = pos

    def need(self, k: int) -> None:
        if self.pos + k > len(self.buf):
            raise DecodeError("decode_overrun", "instruction extends past function region")

    def u8(self) -> int:
        self.need(1)
        b = self.buf[self.pos]
        self.pos += 1
        return b

    def read(self, k: int) -> bytes:
        self.need(k)
        b = self.buf[self.pos:self.pos + k]
        self.pos += k
        return b

    def u16(self) -> int:
        return int.from_bytes(self.read(2), "little")

    def u32(self) -> int:
        return int.from_bytes(self.read(4), "little")

    def u64(self) -> int:
        return int.from_bytes(self.read(8), "little")

    def s32(self) -> int:
        v = self.u32()
        return v - 0x100000000 if v >= 0x80000000 else v


class _Rex:
    __slots__ = ("present", "W", "R", "X", "B")

    def __init__(self, byte: Optional[int]):
        self.present = byte is not None
        b = byte or 0
        self.W = bool(b & 8)
        self.R = bool(b & 4)
        self.X = bool(b & 2)
        self.B = bool(b & 1)


def _modrm(c: _Cur, rex: _Rex) -> dict:
    """Decode ModRM (+SIB +disp). Returns operand description."""
    m = c.u8()
    mod = (m >> 6) & 3
    reg = ((m >> 3) & 7) | (8 if rex.R else 0)
    rm_low = m & 7
    if mod == 3:
        rm = rm_low | (8 if rex.B else 0)
        return {"mod": mod, "reg": reg, "rm": rm, "is_mem": False}
    info = {"mod": mod, "reg": reg, "is_mem": True}
    if rm_low == 4:  # SIB
        sib = c.u8()
        scale = (sib >> 6) & 3
        index_low = (sib >> 3) & 7
        base_low = sib & 7
        index = index_low | (8 if rex.X else 0)
        base = base_low | (8 if rex.B else 0)
        has_index = index != 4
        base_name = None
        if base_low == 5 and mod == 0:
            # SIB base 5 mod 0: disp32 with no base when REX.B=0, or
            # [r13+disp32] when REX.B=1.
            disp = c.s32()
            base_name = "other" if rex.B else None
        else:
            if base == 4:
                base_name = "rsp"
            elif base == 5:
                base_name = "rbp"
            else:
                base_name = "other"
            disp = 0 if mod == 0 else (c.s32() if mod == 2 else _s8(c.u8()))
        if base_name in ("rsp", "rbp") and has_index:
            raise DecodeError("unsupported_operand", "stack base with index register")
        info["base"] = base_name if base_name in ("rsp", "rbp") else "other"
        info["disp"] = disp
        info["index"] = has_index
        info["scale"] = (1 << scale) if has_index else None
        info["index_reg"] = (REGS[index] if has_index else None)
        info["base_reg"] = (REGS[base] if (base_name == "other" and not has_index) else None)
        info["sib_base_reg"] = (REGS[base] if base_name == "other" else None)
        info["mem_kind"] = ("abs" if (base_name is None and not has_index) else None)
    elif rm_low == 5 and mod == 0 and not rex.B:
        disp = c.s32()
        info["base"] = "rip"
        info["disp"] = disp
        info["index"] = False
        info["base_reg"] = None
        info["mem_kind"] = "mem_rip"
    else:
        base = rm_low | (8 if rex.B else 0)
        if base == 5:
            base_name = "rbp"
        else:
            base_name = "other"
        if mod == 0 and rm_low == 5:
            disp = c.s32()          # REX.B=1, rm=5 mod=0: [r13+disp32]
        else:
            disp = 0 if mod == 0 else (c.s32() if mod == 2 else _s8(c.u8()))
        info["base"] = base_name
        info["disp"] = disp
        info["index"] = False
        info["base_reg"] = (REGS[base] if base_name == "other" else None)
        info["mem_kind"] = None
    return info


def _byte_reg_kind(idx: int, rex: _Rex) -> Optional[str]:
    """8-bit register writes: which of them touch rsp/rbp?"""
    if rex.present and idx == 4:
        return "rsp"   # spl
    if rex.present and idx == 5:
        return "rbp"   # bpl
    return None


def _mk(pc: int, cls: str, **kw) -> Instr:
    return Instr(pc=pc, length=0, cls=cls, **kw)


def _byte_canon(idx: int, rex: _Rex) -> str:
    """Canonical GPR name written by an 8-bit register index."""
    if rex.present:
        return REGS[idx]
    return REGS[idx] if idx < 4 else REGS[idx - 4]


def _index_kw(m: dict) -> dict:
    """Indexed-operand metadata (empty for non-indexed memory operands)."""
    if m.get("index_reg") is None:
        return {}
    return {"index_reg": m["index_reg"], "scale": m.get("scale"),
            "sib_base_reg": m.get("sib_base_reg")}


def _other_mem(pc: int, m: dict, width: int, *, is_read: bool, is_write: bool,
               dest_reg: Optional[str] = None, store_reg: Optional[str] = None,
               extra_writes: Tuple[str, ...] = (), raw_mov: bool = False,
               taint_src: Optional[str] = None) -> Instr:
    """Neutral memory access through a non-stack GPR (or other non-stack base).

    Carries the access metadata so checker/analyzer can resolve it to a stack
    access when the base register has an active LeaStackAddr provenance.
    Indexed operands keep base_reg=None (frozen decode shape) and carry
    index_reg/scale/sib_base_reg so provenance use of either GPR can be
    rejected conservatively.
    """
    kwr = dict(raw_mov=raw_mov) if raw_mov else {}
    if taint_src is not None:
        kwr["taint_src"] = taint_src
    breg = m.get("base_reg")
    if breg is not None:
        return _mk(pc, "Neutral", base_reg=breg, disp=m["disp"], width=width,
                   is_read=is_read, is_write=is_write, dest_reg=dest_reg,
                   store_reg=store_reg, extra_writes=tuple(extra_writes), **kwr)
    mk = m.get("mem_kind")
    if mk == "mem_rip":
        return _mk(pc, "Neutral", mem_kind="mem_rip", rip_disp=m["disp"],
                   disp=m["disp"], width=width, is_read=is_read, is_write=is_write,
                   dest_reg=dest_reg, store_reg=store_reg,
                   extra_writes=tuple(extra_writes), **kwr)
    if mk == "abs":
        return _mk(pc, "Neutral", mem_kind="abs", disp=m["disp"], width=width,
                   is_read=is_read, is_write=is_write, dest_reg=dest_reg,
                   store_reg=store_reg, extra_writes=tuple(extra_writes), **kwr)
    idx_kw = _index_kw(m)
    if idx_kw:
        return _mk(pc, "Neutral", base_reg=None, disp=m["disp"], width=width,
                   is_read=is_read, is_write=is_write, dest_reg=dest_reg,
                   store_reg=store_reg, extra_writes=tuple(extra_writes), **kwr,
                   **idx_kw)
    return _mk(pc, "Neutral", dest_reg=dest_reg, extra_writes=tuple(extra_writes),
               **kwr)


def _other_rbp_mem(pc: int, m: dict, width: int, *, is_read: bool,
                   is_write: bool, extra_writes: Tuple[str, ...] = (),
                   store_reg: Optional[str] = None,
                   raw_mov: bool = False,
                   taint_src: Optional[str] = None) -> Instr:
    """Non-stack memory access whose GPR destination is rbp (OtherRbpWrite).

    Carries the same access metadata as _other_mem so lea-provenance/indexed
    resolution and stack bounds still account for the memory operand even
    though rbp itself becomes unknown.
    """
    ins = _other_mem(pc, m, width, is_read=is_read, is_write=is_write,
                     store_reg=store_reg, extra_writes=extra_writes,
                     raw_mov=raw_mov, taint_src=taint_src)
    return Instr(**{**ins.__dict__, "cls": "OtherRbpWrite"})


def _gpr_write(pc: int, dest: str, form: str = "alu_rsp_reg", **kw) -> Instr:
    if dest == "rsp":
        return _mk(pc, "NonConstRsp", form=form, **kw)
    if dest == "rbp":
        return _mk(pc, "OtherRbpWrite", **kw)
    return _mk(pc, "Neutral", dest_reg=dest, **kw)


def _gpr_read_into(pc: int, dest: str, src: str, form: str = "alu_rsp_reg", **kw) -> Instr:
    if dest == "rsp":
        return _mk(pc, "NonConstRsp", form=form, **kw)
    if dest == "rbp":
        return _mk(pc, "OtherRbpWrite", **kw)
    if src in ("rsp", "rbp"):
        raise DecodeError("unsupported_operand", "stack pointer copied into another GPR")
    return _mk(pc, "Neutral", dest_reg=dest, **kw)


def _mem_load_to(pc: int, m: dict, width: int, dest: str, form: str = "mov_rsp_mem",
                 raw_load: bool = False, **kw) -> Instr:
    if m["base"] in ("rsp", "rbp"):
        if dest == "rsp":
            return _mk(pc, "NonConstRsp", form=form, base=m["base"], disp=m["disp"],
                       width=width, is_read=True, **kw)
        if dest == "rbp":
            return _mk(pc, "StackOp", base=m["base"], disp=m["disp"], width=width,
                       is_read=True, writes_rbp=True, **kw)
        return _mk(pc, "StackOp", base=m["base"], disp=m["disp"], width=width,
                   is_read=True, dest_reg=dest, raw_mov=raw_load, **kw)
    if dest == "rsp":
        if m["base"] == "rip":
            if raw_load and width in (4, 8):
                return _mk(pc, "NonConstRsp", form="mov_rsp_mem_rip", rip_disp=m["disp"],
                           width=width, **kw)
            return _mk(pc, "NonConstRsp", form="alu_rsp_reg", width=width, **kw)
        return _mk(pc, "NonConstRsp", form="mov_rsp_mem_other", width=width, **kw)
    if dest == "rbp":
        rbp_ins = _other_rbp_mem(pc, m, width, is_read=True, is_write=False,
                                 raw_mov=raw_load)
        if kw:
            rbp_ins = Instr(**{**rbp_ins.__dict__, **kw})
        return rbp_ins
    if m["base"] == "rip":
        return _mk(pc, "Neutral", dest_reg=dest, mem_kind="mem_rip",
                   rip_disp=m["disp"], disp=m["disp"], width=width,
                   is_read=True, is_write=False, raw_load=raw_load,
                   raw_mov=raw_load, **kw)
    if m.get("mem_kind") == "abs":
        return _mk(pc, "Neutral", dest_reg=dest, mem_kind="abs", disp=m["disp"],
                   width=width, is_read=True, is_write=False,
                   raw_mov=raw_load, **kw)
    if m.get("base_reg") is not None:
        return _mk(pc, "Neutral", base_reg=m["base_reg"], disp=m["disp"], width=width,
                   is_read=True, is_write=False, dest_reg=dest,
                   raw_mov=raw_load, **kw)
    idx_kw = _index_kw(m)
    if idx_kw:
        return _mk(pc, "Neutral", dest_reg=dest, base_reg=None, disp=m["disp"],
                   width=width, is_read=True, is_write=False, raw_mov=raw_load,
                   **kw, **idx_kw)
    return _mk(pc, "Neutral", dest_reg=dest, raw_mov=raw_load, **kw)


def _mem_store_from(pc: int, m: dict, width: int, src: str,
                    raw_mov: bool = False, **kw) -> Instr:
    if m["base"] in ("rsp", "rbp"):
        return _mk(pc, "StackOp", base=m["base"], disp=m["disp"], width=width,
                   is_write=True, store_reg=src, raw_mov=raw_mov, **kw)
    return _other_mem(pc, m, width, is_read=False, is_write=True, store_reg=src,
                      raw_mov=raw_mov)


def _nonconst_rsp(form: str, **kw) -> Instr:
    return Instr(pc=kw.pop("pc"), length=kw.pop("length"), cls="NonConstRsp", form=form, **kw)


_ALLOWED_66_ONE = {
    0x90, 0x91, 0x92, 0x93, 0x94, 0x95, 0x96, 0x97, 0x98, 0x99, 0x89, 0x8B,
    0x01, 0x03, 0x09, 0x0B, 0x21, 0x23, 0x29, 0x2B, 0x31, 0x33, 0x39, 0x3B,
    0x85, 0x81, 0x83, 0xC7, 0xF7, 0xFF, 0x86, 0x87,
    0xC0, 0xC1, 0xD0, 0xD1, 0xD2, 0xD3,
}


def decode_one(buf: bytes, pos: int, pc: int) -> Instr:
    """Decode one instruction at buf[pos:] whose virtual address is pc.

    Raises DecodeError(code in {decode, unsupported_instr, unsupported_operand,
    decode_overrun}).
    """
    c = _Cur(buf, pos)

    p66 = pF2 = pF3 = pF0 = False
    rex_byte = None
    while True:
        b = c.u8()
        if b == 0x66:
            if p66:
                raise DecodeError("unsupported_instr", "duplicate 0x66 prefix")
            p66 = True
            continue
        if b == 0xF2:
            if pF2:
                raise DecodeError("unsupported_instr", "duplicate 0xF2 prefix")
            pF2 = True
            continue
        if b == 0xF3:
            if pF3:
                raise DecodeError("unsupported_instr", "duplicate 0xF3 prefix")
            pF3 = True
            continue
        if b == 0xF0:
            if pF0:
                raise DecodeError("unsupported_instr", "duplicate 0xF0 prefix")
            pF0 = True
            continue
        if b in (0x67, 0x2E, 0x36, 0x3E, 0x26, 0x64, 0x65):
            raise DecodeError("unsupported_instr", f"legacy prefix {b:#x}")
        if 0x40 <= b <= 0x4F:
            rex_byte = b
            op = c.u8()
            break
        op = b
        break

    def fin(instr: Instr) -> Instr:
        ln = c.pos - pos
        if ln > 15:
            raise DecodeError("decode", "instruction longer than 15 bytes")
        return Instr(**{**instr.__dict__, "length": ln})

    def instr(cls: str, **kw) -> Instr:
        return Instr(pc=pc, length=0, cls=cls, **kw)

    # VEX prefixes are two/three-byte opcode prefixes, not legacy prefixes.
    if op in (0xC4, 0xC5):
        if p66 or pF2 or pF3 or pF0 or rex_byte is not None:
            raise DecodeError("unsupported_instr", "VEX prefix with legacy/REX prefix")
        return _vex(c, pc, pos, fin, instr, op)

    if op in (0x66, 0xF2, 0xF3, 0xF0, 0x67, 0x2E, 0x36, 0x3E, 0x26, 0x64, 0x65):
        raise DecodeError("unsupported_instr", f"legacy prefix {op:#x} after REX")

    if pF0 and (pF2 or pF3):
        raise DecodeError("unsupported_instr", "LOCK with F2/F3 prefix")
    if p66 and (pF2 or pF3):
        # 66 F2 0F 38 F1 (crc32 r32, r/m16) is handled in _two_byte; every
        # other 66 with F2/F3 stays outside the subset.
        if not (op == 0x0F and pF2 and not pF3):
            raise DecodeError("unsupported_instr", "66 with F2/F3 prefix")
    if pF2 and pF3:
        raise DecodeError("unsupported_instr", "F2 with F3 prefix")

    rex = _Rex(rex_byte)
    size = 8 if rex.W else 4

    if op == 0x0F:
        return _two_byte(c, pc, rex, pos, fin, instr, p66, pF2, pF3, pF0)

    # ---- one-byte prefix gates -------------------------------------------
    if pF0 and op not in (0x86, 0x87):
        raise DecodeError("unsupported_instr", f"LOCK prefix on opcode {op:#x} not in subset")
    if pF2 or pF3:
        if pF3 and not p66 and not pF0 and op == 0x90 and rex_byte is None:
            return fin(instr("Neutral"))  # pause (bare F3 90 only)
        raise DecodeError("unsupported_instr", "F2/F3 prefix on opcode not in subset")
    if p66 and op not in _ALLOWED_66_ONE:
        raise DecodeError("unsupported_instr", f"66 prefix on opcode {op:#x} not in subset")

    # ---- one-byte opcodes ------------------------------------------------

    if op <= 0x3D and (op & 0x07) in (0x04, 0x05) and (op & 0x38) in (
            0x00, 0x08, 0x10, 0x18, 0x20, 0x28, 0x30, 0x38):
        # ALU accumulator-immediate forms: al, imm8 (0x04+grp) and
        # ax/eax/rax, imm16/imm32 (0x05+grp).  Only add/sub keep the existing
        # additive const metadata, and or/and/xor carry bitwise const metadata;
        # all other groups just kill the canonical rax write (cmp writes
        # nothing).  16-bit forms are partial writes.
        grp = op & 0x38
        byte = (op & 0x07) == 0x04
        is_cmp = grp == 0x38
        if byte:
            imm = c.u8()
            if is_cmp:
                return fin(instr("Neutral"))
            return fin(instr("Neutral", dest_reg="rax"))
        if p66 and not rex.W:
            imm = c.u16()
            if is_cmp:
                return fin(instr("Neutral"))
            return fin(instr("Neutral", dest_reg="rax"))
        imm = c.s32()
        if is_cmp:
            return fin(instr("Neutral"))
        if grp in (0x00, 0x28):
            cop = "add" if grp == 0x00 else "sub"
            if rex.W:
                return fin(instr("Neutral", dest_reg="rax",
                                 arith_op=cop,
                                 arith_imm=(imm if grp == 0x00 else -imm),
                                 const_op=cop, const_width=8, const_arg=imm))
            return fin(instr("Neutral", dest_reg="rax",
                             const_op=cop, const_width=4, const_arg=imm))
        if grp in (0x08, 0x20, 0x30):
            bop = {0x08: "or", 0x20: "and", 0x30: "xor"}[grp]
            return fin(instr("Neutral", dest_reg="rax",
                             const_op=bop, const_width=(8 if rex.W else 4),
                             const_arg=imm))
        return fin(instr("Neutral", dest_reg="rax"))

    if 0x90 <= op <= 0x97:
        # xchg eax/rax, r32/r64 (90+rd); 90 without REX.B is nop, F3 90 pause
        # was handled above.  Both operands are written; 32/16-bit forms
        # zero-/partial-extend the canonical GPRs.
        rd = (op - 0x90) | (8 if rex.B else 0)
        if rd == 0:
            return fin(instr("Neutral"))
        other = REGS[rd]
        if other == "rsp":
            return fin(instr("NonConstRsp", form="xchg_rsp", extra_writes=("rax",)))
        if other == "rbp":
            return fin(instr("OtherRbpWrite", extra_writes=("rax",),
                             xchg_rbp=("rax" if rex.W else None)))
        xp = ("rax", other) if (rex.W and other != "rax") else ()
        return fin(instr("Neutral", dest_reg="rax", extra_writes=(other,),
                         xchg_regs=xp))

    if 0x50 <= op <= 0x57:
        rd = (op - 0x50) | (8 if rex.B else 0)
        return fin(instr("Push", reg=REGS[rd]))
    if 0x58 <= op <= 0x5F:
        rd = (op - 0x58) | (8 if rex.B else 0)
        if rd == 4:
            return fin(instr("NonConstRsp", form="pop_rsp"))
        return fin(instr("Pop", reg=REGS[rd]))
    if op == 0x68:
        c.read(4)
        return fin(instr("Push"))
    if op == 0x6A:
        c.read(1)
        return fin(instr("Push"))
    if op == 0x8F:
        # pop r/m64 (8F /0)
        m = _modrm(c, rex)
        if m["reg"] != 0:
            raise DecodeError("decode", "8F extension not /0")
        if m["mod"] == 3:
            dest = REGS[m["rm"]]
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="pop_rsp"))
            return fin(instr("Pop", reg=dest))
        base = m["base"]
        if base in ("rsp", "rbp"):
            return fin(instr("Pop", base=base, disp=m["disp"], width=8,
                             is_write=True, mem_kind="mem_stack"))
        if base == "rip":
            return fin(instr("Pop", mem_kind="mem_rip", rip_disp=m["disp"],
                             disp=m["disp"], width=8, is_write=True))
        if m.get("mem_kind") == "abs":
            return fin(instr("Pop", mem_kind="abs", disp=m["disp"], width=8,
                             is_write=True))
        return fin(instr("Pop", mem_kind="mem_other", base_reg=m.get("base_reg"),
                         disp=m["disp"], width=8, is_write=True, **_index_kw(m)))

    if op == 0xE8:
        rel = c.s32()
        return fin(instr("CallRel", imm=rel))
    if op == 0xE9:
        rel = c.s32()
        return fin(instr("JmpRel", imm=rel))
    if op == 0xEB:
        rel = _s8(c.u8())
        return fin(instr("JmpRel", imm=rel))
    if 0x70 <= op <= 0x7F:
        rel = _s8(c.u8())
        return fin(instr("Jcc", imm=rel))

    if op == 0xC3:
        return fin(instr("Ret"))
    if op == 0xC9:
        # leave = mov rsp,rbp; pop rbp (explicit class; checker/analyzer
        # transfer uses the rbp interval or in-block rbp-rsp gap)
        return fin(instr("Leave"))
    if op in (0xC2, 0xC8, 0xCA, 0xCB):
        raise DecodeError("unsupported_instr", f"opcode {op:#x} not in subset")
    if op in (0xCC, 0xCD, 0xF4, 0xD7, 0xA4, 0xA5, 0xA6, 0xA7, 0xAA, 0xAB, 0xAC, 0xAD, 0xAE, 0xAF):
        raise DecodeError("unsupported_instr", f"opcode {op:#x} not in subset")
    if op in (0x9C, 0x9D, 0xFA, 0xFB, 0xE0, 0xE1, 0xE2, 0xE3, 0x8C, 0x8E):
        raise DecodeError("unsupported_instr", f"opcode {op:#x} not in subset")
    if op in (0x0B, 0x06, 0x07, 0x0E, 0x16, 0x17, 0x1E, 0x1F, 0x27, 0x2F, 0x37, 0x3F,
              0x60, 0x61, 0x62, 0x82, 0x9A, 0xCE, 0xD4, 0xD5, 0xD6, 0xEA, 0xF1):
        raise DecodeError("decode", f"invalid long-mode opcode {op:#x}")
    if op == 0x98:
        # cbw/cwde/cdqe: writes ax/eax/rax (canonical rax)
        return fin(instr("Neutral", dest_reg="rax"))
    if op == 0x99:
        # cwd/cdq/cqo: writes dx/edx/rdx (canonical rdx); rax is read only
        return fin(instr("Neutral", dest_reg="rdx"))
    if op == 0x9F:
        # lahf writes ah (canonical rax)
        return fin(instr("Neutral", dest_reg="rax"))
    if op in (0x9B, 0x9E, 0xF5, 0xF8, 0xF9, 0xFC, 0xFD):
        # wait/fwait, sahf, cmc, clc, stc, cld, std: no GPR write
        return fin(instr("Neutral"))

    # ---- xchg r/m, r (86/87; optional LOCK) ------------------------------

    if op in (0x86, 0x87):
        byte = op == 0x86
        w = 1 if byte else (2 if (p66 and not rex.W) else size)
        m = _modrm(c, rex)
        if pF0 and m["mod"] == 3:
            raise DecodeError("decode", "LOCK with register operand")
        if m["mod"] == 3:
            rm_i, reg_i = m["rm"], m["reg"]
            rm_n, reg_n = REGS[rm_i], REGS[reg_i]
            if byte:
                cr, cg = _byte_canon(rm_i, rex), _byte_canon(reg_i, rex)
                if _byte_reg_kind(rm_i, rex) == "rsp" or _byte_reg_kind(reg_i, rex) == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if _byte_reg_kind(rm_i, rex) == "rbp" or _byte_reg_kind(reg_i, rex) == "rbp":
                    return fin(instr("OtherRbpWrite", extra_writes=(cr, cg)))
                return fin(instr("Neutral", dest_reg=cr,
                                 extra_writes=(cg,) if cg != cr else ()))
            if "rsp" in (rm_n, reg_n):
                other = reg_n if rm_n == "rsp" else rm_n
                return fin(instr("NonConstRsp", form="xchg_rsp",
                                 extra_writes=(other,) if other != "rsp" else ()))
            if "rbp" in (rm_n, reg_n):
                other = reg_n if rm_n == "rbp" else rm_n
                if other == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("OtherRbpWrite",
                                 extra_writes=(other,),
                                 xchg_rbp=(other if w == 8 else None)))
            xp = (rm_n, reg_n) if (w == 8 and rm_n != reg_n) else ()
            return fin(instr("Neutral", dest_reg=rm_n,
                             extra_writes=(reg_n,) if reg_n != rm_n else (),
                             xchg_regs=xp))
        reg_n = REGS[m["reg"]]
        if m["base"] in ("rsp", "rbp"):
            if reg_n in ("rsp", "rbp"):
                raise DecodeError("unsupported_operand",
                                  "xchg stack memory with stack pointer register")
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                             is_read=True, is_write=True, extra_writes=(reg_n,)))
        if reg_n == "rsp":
            return fin(instr("NonConstRsp", form="xchg_rsp"))
        if reg_n == "rbp":
            return fin(_other_rbp_mem(pc, m, w, is_read=True, is_write=True,
                                      store_reg=("rbp" if w == 8 else None)))
        return fin(_other_mem(pc, m, w, is_read=True, is_write=True,
                              extra_writes=(reg_n,)))

    # ---- mov -------------------------------------------------------------

    if op in (0x89, 0x8B, 0x88, 0x8A):
        mov_rm_dest = op in (0x89, 0x88)   # dest is r/m, src is reg
        byte = op in (0x88, 0x8A)
        w = 1 if byte else (2 if (p66 and not rex.W) else size)
        m = _modrm(c, rex)
        if m["mod"] == 3:
            rm_i, reg_i = m["rm"], m["reg"]
            rm_n, reg_n = REGS[rm_i], REGS[reg_i]
            if mov_rm_dest:
                dest, src = rm_n, reg_n
            else:
                dest, src = reg_n, rm_n
            if byte:
                dk = _byte_reg_kind(rm_i if mov_rm_dest else reg_i, rex)
                if dk == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dk == "rbp":
                    return fin(instr("OtherRbpWrite"))
                if mov_rm_dest:
                    sk = _byte_reg_kind(reg_i, rex)
                    if sk in ("rsp", "rbp"):
                        raise DecodeError("unsupported_operand", "8-bit copy of spl/bpl into another register")
                    return fin(instr("Neutral", dest_reg=_byte_canon(rm_i, rex)))
                return fin(instr("Neutral", dest_reg=_byte_canon(reg_i, rex)))
            if w == 2:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                if src in ("rsp", "rbp"):
                    raise DecodeError("unsupported_operand", "stack pointer copied into another GPR")
                return fin(instr("Neutral", dest_reg=dest))
            # 64/32-bit register-register
            if mov_rm_dest:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="mov_rsp_reg", reg=src))
                if dest == "rbp":
                    if src == "rsp":
                        return fin(instr("MovRbpRsp"))
                    return fin(instr("OtherRbpWrite"))
                if src == "rsp":
                    if w == 8:
                        # mov reg,rsp is a full-width copy origin equivalent to
                        # lea reg,[rsp+0] for matched frame-restore provenance.
                        return fin(instr("LeaStackAddr", imm=0, base="rsp", dest_reg=dest))
                    raise DecodeError("unsupported_operand", "32-bit copy of esp into another GPR")
                if src == "rbp":
                    if w == 8:
                        return fin(instr("LeaStackAddr", imm=0, base="rbp", dest_reg=dest))
                    raise DecodeError("unsupported_operand", "32-bit copy of ebp into another GPR")
                return fin(instr("Neutral", dest_reg=dest,
                                 src_reg=(src if w == 8 else None),
                                 const_op="mov", const_src=src, const_width=w))
            else:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="mov_rsp_reg", reg=src))
                if dest == "rbp":
                    if src == "rsp":
                        return fin(instr("MovRbpRsp"))
                    return fin(instr("OtherRbpWrite"))
                if src == "rsp":
                    if w == 8:
                        return fin(instr("LeaStackAddr", imm=0, base="rsp", dest_reg=dest))
                    raise DecodeError("unsupported_operand", "32-bit copy of esp into another GPR")
                if src == "rbp":
                    if w == 8:
                        return fin(instr("LeaStackAddr", imm=0, base="rbp", dest_reg=dest))
                    raise DecodeError("unsupported_operand", "32-bit copy of ebp into another GPR")
                return fin(instr("Neutral", dest_reg=dest,
                                 src_reg=(src if w == 8 else None),
                                 const_op="mov", const_src=src, const_width=w))
        # memory form
        if mov_rm_dest:
            # store reg -> [mem]
            src_name = (_byte_canon(m["reg"], rex) if byte else REGS[m["reg"]])
            return fin(_mem_store_from(pc, m, w, src_name, raw_mov=True))
        else:
            # load [mem] -> reg
            dest = REGS[m["reg"]]
            if byte:
                dest_i = m["reg"]
                dk = _byte_reg_kind(dest_i, rex)
                if dk == "rsp":
                    raise DecodeError("unsupported_instr", "partial spl load not modeled")
                if dk == "rbp":
                    if m["base"] in ("rsp", "rbp"):
                        return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=1,
                                         is_read=True, writes_rbp=True))
                    return fin(_other_rbp_mem(pc, m, 1, is_read=True, is_write=False))
                canon = _byte_canon(dest_i, rex)
                if m["base"] in ("rsp", "rbp"):
                    return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=1,
                                     is_read=True, dest_reg=canon))
                return fin(_other_mem(pc, m, 1, is_read=True, is_write=False,
                                      dest_reg=canon))
            return fin(_mem_load_to(pc, m, w, dest, raw_load=True))

    if op in (0xC6, 0xC7):
        byte = op == 0xC6
        w = 1 if byte else (2 if (p66 and not rex.W) else size)
        m = _modrm(c, rex)
        if m["reg"] != 0:
            raise DecodeError("decode", "C6/C7 extension not /0")
        if byte:
            imm = c.u8()
        elif w == 2:
            imm = c.u16()
        else:
            raw = c.u32()
            imm = raw - 0x100000000 if (rex.W and raw >= 0x80000000) else raw
        if m["mod"] == 3:
            dest_i = m["rm"]
            dest = REGS[dest_i]
            if byte:
                dk = _byte_reg_kind(dest_i, rex)
                if dk == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dk == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=_byte_canon(dest_i, rex)))
            if w == 2:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=dest))
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="mov_rsp_imm", imm=imm))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            if w == 8:
                # REX.W C7 /0: imm32 sign-extended to 64 bits
                return fin(instr("Neutral", dest_reg=dest,
                                 const_imm=imm & 0xFFFFFFFFFFFFFFFF))
            # 32-bit C7 /0: imm32 zero-extended to 64 bits (w == 2 returned above)
            return fin(instr("Neutral", dest_reg=dest, const_imm=imm))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_write=True))
        return fin(_other_mem(pc, m, w, is_read=False, is_write=True))

    if 0xB0 <= op <= 0xB7:
        imm = c.u8()
        reg = (op - 0xB0) | (8 if rex.B else 0)
        rk = _byte_reg_kind(reg, rex)
        if rk == "rsp":
            return fin(instr("NonConstRsp", form="partial_rsp"))
        if rk == "rbp":
            return fin(instr("OtherRbpWrite"))
        return fin(instr("Neutral", dest_reg=_byte_canon(reg, rex)))
    if 0xB8 <= op <= 0xBF:
        reg = (op - 0xB8) | (8 if rex.B else 0)
        if rex.W:
            imm = c.u64()
        else:
            imm = c.u32()
        if reg == 4:
            return fin(instr("NonConstRsp", form="mov_rsp_imm", imm=imm))
        if reg == 5:
            return fin(instr("OtherRbpWrite"))
        # REX.W B8+rd: imm64; without REX.W: imm32 zero-extended to 64 bits
        return fin(instr("Neutral", dest_reg=REGS[reg], const_imm=imm))

    # ---- lea -------------------------------------------------------------

    if op == 0x8D:
        m = _modrm(c, rex)
        if m["mod"] == 3:
            raise DecodeError("decode", "lea with register operand")
        dest = REGS[m["reg"]]
        base = m["base"]
        disp = m["disp"]
        if base in ("rsp", "rbp"):
            if not rex.W:
                # 32-bit operand-size lea with a stack base computes the 64-bit
                # EA then truncates to 32 bits and zero-extends: it is neither
                # a valid stack pointer nor a stack-derived address.
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="lea_rsp_base"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=dest))
            if dest == "rsp":
                if base == "rsp":
                    return fin(instr("LeaRsp", imm=disp))
                return fin(instr("LeaRspRbp", imm=disp))
            if dest == "rbp":
                if base == "rsp":
                    return fin(instr("LeaRbp", imm=disp))
                return fin(instr("OtherRbpWrite"))
            return fin(instr("LeaStackAddr", imm=disp, base=base, dest_reg=dest))
        # non-stack base (rip or other)
        if dest == "rsp":
            return fin(instr("NonConstRsp", form="lea_rsp_base"))
        if dest == "rbp":
            return fin(instr("OtherRbpWrite"))
        w = 8 if rex.W else 4
        kw = {}
        base_src = m.get("base_reg")
        index_src = m.get("index_reg")
        if base_src is None and index_src is not None:
            base_src = m.get("sib_base_reg")
        if base_src is not None or index_src is not None:
            # Constant-address lea forms (non-stack GPR base and/or SIB index);
            # RIP-relative/absolute lea forms carry no GPR sources and are not
            # folded here.
            kw = dict(const_op="lea", const_width=w,
                      const_src=base_src, const_arg=disp,
                      const_index=index_src,
                      const_scale=(m.get("scale") or 1))
        if rex.W and m.get("base_reg") == dest:
            # 64-bit lea reg,[reg+k]: exact additive self adjustment (flags untouched).
            return fin(instr("Neutral", dest_reg=dest, arith_op="lea",
                             arith_imm=disp, **kw))
        return fin(instr("Neutral", dest_reg=dest, **kw))

    # ---- imul r, r/m, imm (one-byte 69 / 6B) ----------------------------

    if op in (0x69, 0x6B):
        m = _modrm(c, rex)
        if op == 0x69:
            imm_val = c.s32()
        else:
            imm_val = _s8(c.u8())
        dest = REGS[m["reg"]]
        w = 2 if (p66 and not rex.W) else size
        if m["mod"] == 3:
            src = REGS[m["rm"]]
            if (w in (4, 8) and dest not in ("rsp", "rbp")
                    and src not in ("rsp", "rbp")):
                return fin(instr("Neutral", dest_reg=dest,
                                 const_op="imul3", const_src=src,
                                 const_width=w, const_arg=imm_val))
            return fin(_gpr_read_into(pc, dest, src, form="alu_rsp_reg"))
        if m["base"] in ("rsp", "rbp"):
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg", base=m["base"],
                                 disp=m["disp"], width=size, is_read=True))
            if dest == "rbp":
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=size,
                                 is_read=True, writes_rbp=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=size,
                             is_read=True, dest_reg=dest))
        if dest == "rsp":
            return fin(instr("NonConstRsp", form="alu_rsp_reg"))
        if dest == "rbp":
            return fin(_other_rbp_mem(pc, m, size, is_read=True, is_write=False))
        return fin(_other_mem(pc, m, size, is_read=True, is_write=False, dest_reg=dest))

    # ---- ALU immediate groups 80 / 81 / 83 -------------------------------

    if op in (0x80, 0x81, 0x83):
        byte = op == 0x80
        w = 1 if byte else (2 if (p66 and not rex.W) else size)
        m = _modrm(c, rex)
        ext = m["reg"]
        if ext > 7:
            raise DecodeError("decode", "group-1 extension out of range")
        if byte:
            imm = c.u8()
        elif w == 2:
            imm = c.u16() if op == 0x81 else _s8(c.u8())
        elif op == 0x83:
            imm = _s8(c.u8())
        else:
            imm = c.s32()
        is_cmp = ext == 7
        if m["mod"] == 3:
            dest_i = m["rm"]
            dest = REGS[dest_i]
            if byte:
                dk = _byte_reg_kind(dest_i, rex)
                if is_cmp:
                    return fin(instr("Neutral"))
                if dk == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dk == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=_byte_canon(dest_i, rex)))
            if w == 2:
                if is_cmp:
                    return fin(instr("Neutral"))
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=dest))
            if dest == "rsp":
                if rex.W and ext in (0, 5):
                    if ext == 5:  # sub rsp, imm
                        if imm >= 0:
                            return fin(instr("SubRspImm", imm=imm))
                        return fin(instr("AddRspImm", imm=-imm))
                    else:         # add rsp, imm
                        if imm >= 0:
                            return fin(instr("AddRspImm", imm=imm))
                        return fin(instr("SubRspImm", imm=-imm))
                if is_cmp:
                    return fin(instr("Neutral"))
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                if is_cmp:
                    return fin(instr("Neutral"))
                return fin(instr("OtherRbpWrite"))
            if is_cmp:
                return fin(instr("Neutral"))
            cop = "add" if ext == 0 else "sub"
            if w == 8 and ext in (0, 5):
                return fin(instr("Neutral", dest_reg=dest,
                                 arith_op=cop,
                                 arith_imm=(imm if ext == 0 else -imm),
                                 const_op=cop, const_width=8, const_arg=imm))
            if ext in (0, 5):
                return fin(instr("Neutral", dest_reg=dest,
                                 const_op=cop, const_width=w, const_arg=imm))
            if ext in (1, 4, 6):
                bop = {1: "or", 4: "and", 6: "xor"}[ext]
                return fin(instr("Neutral", dest_reg=dest,
                                 const_op=bop, const_width=w,
                                 const_arg=imm))
            return fin(instr("Neutral", dest_reg=dest))
        # memory destination
        if m["base"] in ("rsp", "rbp"):
            if is_cmp:
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_read=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                             is_read=True, is_write=True))
        return fin(_other_mem(pc, m, w, is_read=True, is_write=not is_cmp))

    # ---- ALU binary 00..3B + test 84/85 ----------------------------------

    alu_binary = ((op <= 0x3B) and ((op & 7) in (0, 1, 2, 3)) and ((op & 0x38) in
                  (0x00, 0x08, 0x10, 0x18, 0x20, 0x28, 0x30, 0x38)))
    if alu_binary or op in (0x84, 0x85):
        if op in (0x84, 0x85):
            low, grp = (4 if op == 0x84 else 5), None
        else:
            low = op & 7
            grp = op & 0x38
        byte = low in (0, 2, 4)
        w = 1 if byte else (2 if (p66 and not rex.W) else size)
        m = _modrm(c, rex)
        if low in (4, 5):  # test: read only
            if m["mod"] == 3:
                return fin(instr("Neutral"))
            if m["base"] in ("rsp", "rbp"):
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_read=True))
            return fin(_other_mem(pc, m, w, is_read=True, is_write=False))
        is_cmp = grp == 0x38
        rm_dest = low in (0, 1)
        if m["mod"] == 3:
            if rm_dest:
                dest_i, src_i = m["rm"], m["reg"]
            else:
                dest_i, src_i = m["reg"], m["rm"]
            dest, src = REGS[dest_i], REGS[src_i]
            if is_cmp:
                if (not byte) and rex.W and dest != src and (dest == "r15" or src == "r15"):
                    other = src if dest == "r15" else dest
                    return fin(instr("Guard", reg=other))
                return fin(instr("Neutral"))
            if byte:
                dk = _byte_reg_kind(dest_i, rex)
                if dk == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dk == "rbp":
                    return fin(instr("OtherRbpWrite"))
                if rm_dest:
                    sk = _byte_reg_kind(src_i, rex)
                    if sk in ("rsp", "rbp"):
                        raise DecodeError("unsupported_operand",
                                          "byte ALU reads spl/bpl into another register")
                return fin(instr("Neutral", dest_reg=_byte_canon(dest_i, rex)))
            if w == 2:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                if src in ("rsp", "rbp"):
                    raise DecodeError("unsupported_operand",
                                      "stack pointer used in GPR ALU into another register")
                return fin(instr("Neutral", dest_reg=dest))
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            if src in ("rsp", "rbp"):
                raise DecodeError("unsupported_operand",
                                  "stack pointer used in GPR ALU into another register")
            if grp in (0x28, 0x30) and dest_i == src_i and w in (4, 8):
                # sub/xor reg,reg zero idiom: result 0, 32-bit zero-extended
                return fin(instr("Neutral", dest_reg=dest,
                                 const_op="zero", const_width=w))
            if grp in (0x08, 0x20, 0x30) and w in (4, 8):
                bop = {0x08: "or", 0x20: "and", 0x30: "xor"}[grp]
                return fin(instr("Neutral", dest_reg=dest,
                                 const_op=bop, const_src=src,
                                 const_width=w))
            if grp in (0x00, 0x28, 0x10, 0x18) and w in (4, 8):
                return fin(instr("Neutral", dest_reg=dest,
                                 taint_src=src, const_width=w))
            return fin(instr("Neutral", dest_reg=dest))
        # memory operand
        stack = m["base"] in ("rsp", "rbp")
        if rm_dest:
            rm_src = REGS[m["reg"]] if (not byte and w == 8) else None
            if stack:
                if is_cmp:
                    return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_read=True))
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                                 is_read=True, is_write=True, store_reg=rm_src))
            return fin(_other_mem(pc, m, w, is_read=True, is_write=not is_cmp,
                                  store_reg=rm_src))
        else:
            dest = _byte_canon(m["reg"], rex) if byte else REGS[m["reg"]]
            if stack:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="alu_rsp_reg", base=m["base"],
                                     disp=m["disp"], width=w, is_read=True))
                if dest == "rbp":
                    return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                                     is_read=True, writes_rbp=True))
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                                 is_read=True, dest_reg=dest))
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(_other_rbp_mem(pc, m, w, is_read=True, is_write=False))
            return fin(_other_mem(pc, m, w, is_read=True, is_write=False, dest_reg=dest))

    # ---- group 3: F6 / F7 ------------------------------------------------

    if op in (0xF6, 0xF7):
        byte = op == 0xF6
        w = 1 if byte else (2 if (p66 and not rex.W) else size)
        m = _modrm(c, rex)
        ext = m["reg"]
        if ext > 7:
            raise DecodeError("decode", "group-3 extension out of range")
        imm = None
        if ext in (0, 1):
            if byte:
                imm = c.u8()
            elif w == 2:
                imm = c.u16()
            else:
                imm = c.s32() if rex.W else c.u32()
        if m["mod"] == 3:
            dest_i = m["rm"]
            dest = REGS[dest_i]
            if ext in (0, 1, 4, 5, 6, 7):
                if (not byte) and ext in (4, 5, 6, 7) and dest in ("rsp", "rbp"):
                    raise DecodeError("unsupported_operand",
                                      "stack pointer used as one-operand mul/div source")
                if (byte and ext in (4, 5, 6, 7) and rex.present
                        and m["rm"] in (4, 5)):
                    raise DecodeError("unsupported_operand",
                                      "spl/bpl used as one-operand mul/div source")
                if (not byte) and w in (4, 8) and ext in (4, 5, 6, 7):
                    cop = {4: "mul1", 5: "imul1", 6: "div", 7: "idiv"}[ext]
                    return fin(instr("Neutral", dest_reg="rax",
                                     extra_writes=("rdx",),
                                     const_op=cop, const_src=dest,
                                     const_width=w))
                ex = ("rax", "rdx") if ext in (4, 5, 6, 7) else ()
                return fin(instr("Neutral", extra_writes=ex))
            if byte:
                dk = _byte_reg_kind(dest_i, rex)
                if dk == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dk == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=_byte_canon(dest_i, rex)))
            if w == 2:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=dest))
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            if ext in (2, 3):
                return fin(instr("Neutral", dest_reg=dest,
                                 const_op=("not" if ext == 2 else "neg"),
                                 const_width=w))
            return fin(instr("Neutral", dest_reg=dest))
        ex = ("rax", "rdx") if ext in (4, 5, 6, 7) else ()
        stack = m["base"] in ("rsp", "rbp")
        if not stack:
            return fin(_other_mem(pc, m, w, is_read=True, is_write=ext in (2, 3),
                                  extra_writes=ex))
        if ext in (0, 1, 4, 5, 6, 7):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                             is_read=True, extra_writes=ex))
        return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                         is_read=True, is_write=True))

    # ---- group 4/5: FE / FF ----------------------------------------------

    if op in (0xFE, 0xFF):
        byte = op == 0xFE
        w = 1 if byte else (2 if (p66 and not rex.W) else size)
        m = _modrm(c, rex)
        ext = m["reg"]
        is_mem = m["mod"] != 3
        if op == 0xFE:
            if ext not in (0, 1):
                raise DecodeError("decode", "FE extension not /0 or /1")
            if m["mod"] == 3:
                dest = m["rm"]
                dk = _byte_reg_kind(dest, rex)
                if dk == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dk == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=_byte_canon(dest, rex)))
            if m["base"] in ("rsp", "rbp"):
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=1,
                                 is_read=True, is_write=True))
            return fin(_other_mem(pc, m, 1, is_read=True, is_write=True))
        # FF
        if p66 and ext in (2, 4, 6):
            raise DecodeError("unsupported_instr", "66 FF call/jmp/push not in subset")
        if ext in (0, 1, 2, 4, 6):
            if ext == 6:
                if is_mem:
                    base = m["base"]
                    if base in ("rsp", "rbp"):
                        return fin(instr("Push", base=base, disp=m["disp"], width=8,
                                         is_read=True, mem_kind="mem_stack"))
                    if base == "rip":
                        return fin(instr("Push", mem_kind="mem_rip", rip_disp=m["disp"],
                                         disp=m["disp"], width=8, is_read=True))
                    if m.get("mem_kind") == "abs":
                        return fin(instr("Push", mem_kind="abs", disp=m["disp"],
                                         width=8, is_read=True))
                    return fin(instr("Push", mem_kind="mem_other",
                                     base_reg=m.get("base_reg"), disp=m["disp"],
                                     width=8, is_read=True, **_index_kw(m)))
                return fin(instr("Push", reg=REGS[m["rm"]]))
            if ext in (2, 4):
                cls = "CallInd" if ext == 2 else "JmpInd"
                if not is_mem:
                    return fin(instr(cls, mem_kind="reg", reg=REGS[m["rm"]]))
                base = m["base"]
                disp = m["disp"]
                if base in ("rsp", "rbp"):
                    return fin(instr(cls, mem_kind="mem_stack", base=base, disp=disp,
                                      width=8, is_read=True))
                if base == "rip":
                    return fin(instr(cls, mem_kind="mem_rip", rip_disp=disp))
                return fin(instr(cls, mem_kind="mem_other"))
            # ext 0/1: inc/dec
            if not is_mem:
                dest = REGS[m["rm"]]
                if w == 2:
                    if dest == "rsp":
                        return fin(instr("NonConstRsp", form="partial_rsp"))
                    if dest == "rbp":
                        return fin(instr("OtherRbpWrite"))
                    return fin(instr("Neutral", dest_reg=dest))
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="alu_rsp_reg"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                cop = "inc" if ext == 0 else "dec"
                if w == 8:
                    return fin(instr("Neutral", dest_reg=dest,
                                     arith_op=cop,
                                     arith_imm=(1 if ext == 0 else -1),
                                     const_op=cop, const_width=8, const_arg=1))
                return fin(instr("Neutral", dest_reg=dest,
                                 const_op=cop, const_width=w, const_arg=1))
            if m["base"] in ("rsp", "rbp"):
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                                 is_read=True, is_write=True))
            return fin(_other_mem(pc, m, w, is_read=True, is_write=True))
        if ext in (3, 5, 7):
            raise DecodeError("decode", f"FF extension /{ext} is invalid")
        raise DecodeError("decode", "bad FF extension")

    # ---- shifts C0/C1/D0-D3 ----------------------------------------------

    if op in (0xC0, 0xC1, 0xD0, 0xD1, 0xD2, 0xD3):
        byte = op in (0xC0, 0xD0, 0xD2)
        w = 1 if byte else (2 if (p66 and not rex.W) else size)
        m = _modrm(c, rex)
        ext = m["reg"]
        if ext in (2, 3):
            raise DecodeError("unsupported_instr", "rcl/rcr rotate not in subset")
        if ext not in (0, 1, 4, 5, 6, 7):
            raise DecodeError("decode", "rotate/shift extension out of range")
        if (not byte) and w == 2 and ext in (4, 5, 6, 7):
            raise DecodeError("unsupported_instr", "16-bit 66 shift not in subset")
        shift_imm = None
        if op in (0xC0, 0xC1):
            shift_imm = c.u8()
        if m["mod"] == 3:
            dest_i = m["rm"]
            dest = REGS[dest_i]
            if byte:
                dk = _byte_reg_kind(dest_i, rex)
                if dk == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dk == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=_byte_canon(dest_i, rex)))
            if w == 2:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=dest))
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            if ext in (0, 1):
                cop = "rol" if ext == 0 else "ror"
                if op in (0xC1, 0xD1):
                    return fin(instr("Neutral", dest_reg=dest,
                                     const_op=cop, const_width=w,
                                     const_arg=(shift_imm if op == 0xC1 else 1)))
                if op == 0xD3:
                    return fin(instr("Neutral", dest_reg=dest,
                                     const_cl=cop, const_width=w))
                return fin(instr("Neutral", dest_reg=dest))
            if op in (0xC1, 0xD1) and ext in (4, 5, 6, 7) and w in (4, 8):
                # shl/shr/sal/sar reg, imm8 / 1: exact width-aware shift
                cop = {4: "shl", 5: "shr", 6: "sal", 7: "sar"}[ext]
                return fin(instr("Neutral", dest_reg=dest,
                                 const_op=cop,
                                 const_width=w,
                                 const_arg=(shift_imm if op == 0xC1 else 1)))
            return fin(instr("Neutral", dest_reg=dest))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                             is_read=True, is_write=True))
        return fin(_other_mem(pc, m, w, is_read=True, is_write=True))

    # ---- movsxd 63 -------------------------------------------------------

    if op == 0x63:
        m = _modrm(c, rex)
        dest = REGS[m["reg"]]
        if m["mod"] == 3:
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            src = REGS[m["rm"]]
            if rex.W and src not in ("rsp", "rbp"):
                # REX.W movsxd r64, r/m32: sign-extend low 32 bits
                return fin(instr("Neutral", dest_reg=dest,
                                 const_op="movsx", const_src=src,
                                 const_width=8, const_arg=32))
            return fin(instr("Neutral", dest_reg=dest))
        if m["base"] in ("rsp", "rbp"):
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg", base=m["base"],
                                 disp=m["disp"], width=4, is_read=True))
            if dest == "rbp":
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=4,
                                 is_read=True, writes_rbp=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=4,
                             is_read=True, dest_reg=dest))
        if dest == "rsp":
            return fin(instr("NonConstRsp", form="alu_rsp_reg"))
        if dest == "rbp":
            return fin(_other_rbp_mem(pc, m, 4, is_read=True, is_write=False))
        return fin(_other_mem(pc, m, 4, is_read=True, is_write=False, dest_reg=dest))

    # ---- everything else: invalid / not-in-subset ------------------------

    raise DecodeError("decode", f"opcode {op:#x} not decoded by subset")


def _vex(c: _Cur, pc: int, pos: int, fin, instr, op: int) -> Instr:
    """Decode the VEX-encoded subset emitted by the Rattle backends."""
    if op == 0xC5:
        b1 = c.u8()
        opcode = c.u8()
        map_sel = 1
        pp = b1 & 3
        L = (b1 >> 2) & 1
        vvvv = (~(b1 >> 3)) & 0xF
        W = 0
        r_ext = 0 if (b1 & 0x80) else 8
        x_ext = 0
        b_ext = 0
    else:
        b1 = c.u8()
        b2 = c.u8()
        opcode = c.u8()
        map_sel = b1 & 0x1F
        pp = b2 & 3
        L = (b2 >> 2) & 1
        vvvv = (~(b2 >> 3)) & 0xF
        W = (b2 >> 7) & 1
        r_ext = 0 if (b1 & 0x80) else 8
        x_ext = 0 if (b1 & 0x40) else 8
        b_ext = 0 if (b1 & 0x20) else 8
    if map_sel not in (1, 2, 3):
        raise DecodeError("decode", f"bad VEX map {map_sel}")
    rex = _Rex(0x40 | (8 if W else 0) | (4 if r_ext else 0) |
               (2 if x_ext else 0) | (1 if b_ext else 0))
    size = 8 if W else 4

    def vex_instr(cls: str, **kw) -> Instr:
        return instr(cls, **kw)

    # vzeroupper / vzeroall
    if map_sel == 1 and opcode == 0x77:
        if pp != 0:
            raise DecodeError("unsupported_instr", "VEX 77 with prefix")
        return fin(vex_instr("Neutral"))

    # vmovups/vmovupd/vmovss/vmovsd (10/11)
    if map_sel == 1 and opcode in (0x10, 0x11):
        if pp == 3:
            width = 4
        elif pp == 2:
            width = 8
        else:
            width = 32 if L else 16
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(vex_instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=(opcode == 0x10), is_write=(opcode == 0x11)))
        return fin(_other_mem(pc, m, width, is_read=(opcode == 0x10), is_write=(opcode == 0x11)))

    # vmovaps/vmovapd (28/29)
    if map_sel == 1 and opcode in (0x28, 0x29):
        width = 32 if L else 16
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(vex_instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=(opcode == 0x28), is_write=(opcode == 0x29)))
        return fin(_other_mem(pc, m, width, is_read=(opcode == 0x28), is_write=(opcode == 0x29)))

    # vmovdqa/vmovdqu (6F/7F)
    if map_sel == 1 and opcode in (0x6F, 0x7F):
        if pp not in (1, 3):
            raise DecodeError("unsupported_instr", "VEX 6F/7F prefix not in subset")
        width = 32 if L else 16
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(vex_instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=(opcode == 0x6F), is_write=(opcode == 0x7F)))
        return fin(_other_mem(pc, m, width, is_read=(opcode == 0x6F), is_write=(opcode == 0x7F)))

    # vmovq xmm, r/m64 (6E) and vmovq r/m64, xmm (7E), pp=66
    if map_sel == 1 and opcode in (0x6E, 0x7E) and pp == 1:
        width = 8 if W else 4
        m = _modrm(c, rex)
        if opcode == 0x6E:
            if m["mod"] == 3:
                src = REGS[m["rm"]]
                if src in ("rsp", "rbp"):
                    raise DecodeError("unsupported_operand", "stack pointer copied into xmm")
                return fin(vex_instr("Neutral", xmm_gpr=src))
            if m["base"] in ("rsp", "rbp"):
                return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                     is_read=True))
            return fin(_other_mem(pc, m, width, is_read=True, is_write=False))
        else:
            if m["mod"] == 3:
                dest = REGS[m["rm"]]
                return fin(_gpr_write(pc, dest, form="mov_rsp_reg", xmm_gpr=dest))
            if m["base"] in ("rsp", "rbp"):
                return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                     is_write=True))
            return fin(_other_mem(pc, m, width, is_read=False, is_write=True))

    # packed/scalar float arithmetic and conversions (58/59/5C/5E/51/5A)
    if map_sel == 1 and opcode in (0x58, 0x59, 0x5C, 0x5E, 0x51, 0x5A):
        if pp == 3:
            width = 4
        elif pp == 2:
            width = 8
        else:
            width = 32 if L else 16
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(vex_instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=True))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False))

    # vucomiss/vucomisd (2E)
    if map_sel == 1 and opcode == 0x2E:
        if pp not in (0, 1):
            raise DecodeError("unsupported_instr", "VEX 2E prefix not in subset")
        width = 8 if pp == 1 else 4
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(vex_instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=True))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False))

    # vcvtsi2ss/vcvtsi2sd (2A): GPR/mem -> xmm
    if map_sel == 1 and opcode == 0x2A:
        if pp not in (2, 3):
            raise DecodeError("unsupported_instr", "VEX 2A prefix not in subset")
        width = 8 if W else 4
        m = _modrm(c, rex)
        if m["mod"] == 3:
            src = REGS[m["rm"]]
            if src in ("rsp", "rbp"):
                raise DecodeError("unsupported_operand", "stack pointer copied into xmm")
            return fin(vex_instr("Neutral", xmm_gpr=src))
        if m["base"] in ("rsp", "rbp"):
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=True))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False))

    # vcvttss2si/vcvttsd2si (2C): xmm/mem -> GPR
    if map_sel == 1 and opcode == 0x2C:
        if pp == 3:
            width = 4
        elif pp == 2:
            width = 8
        else:
            raise DecodeError("unsupported_instr", "VEX 2C prefix not in subset")
        m = _modrm(c, rex)
        dest = REGS[m["reg"]]
        if m["mod"] == 3:
            return fin(_gpr_write(pc, dest, form="alu_rsp_reg"))
        if m["base"] in ("rsp", "rbp"):
            if dest == "rsp":
                return fin(vex_instr("NonConstRsp", form="alu_rsp_reg", base=m["base"],
                                     disp=m["disp"], width=width, is_read=True))
            if dest == "rbp":
                return fin(vex_instr("OtherRbpWrite", base=m["base"], disp=m["disp"],
                                     width=width, is_read=True))
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=True, dest_reg=dest))
        if dest == "rsp":
            return fin(vex_instr("NonConstRsp", form="alu_rsp_reg"))
        if dest == "rbp":
            return fin(_other_rbp_mem(pc, m, width, is_read=True, is_write=False))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False, dest_reg=dest))

    # vpmovmskb/vmovmskps/vmovmskpd (50): xmm -> GPR
    if map_sel == 1 and opcode == 0x50:
        m = _modrm(c, rex)
        if m["mod"] != 3:
            raise DecodeError("unsupported_instr", "VEX 50 memory operand not in subset")
        dest = REGS[m["reg"]]
        return fin(_gpr_write(pc, dest, form="alu_rsp_reg"))

    # vpcmpeqq (0F38 29)
    if map_sel == 2 and opcode == 0x29:
        width = 32 if L else 16
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(vex_instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=True))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False))

    # vfmadd* (0F38 B9)
    if map_sel == 2 and opcode == 0xB9:
        width = 32 if L else 16
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(vex_instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=True))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False))

    # vpbroadcastq/d (0F38 59)
    if map_sel == 2 and opcode == 0x59:
        width = 8 if pp == 1 else 4
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(vex_instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=True))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False))

    # rorx (0F3A F0)
    if map_sel == 3 and opcode == 0xF0:
        width = 8 if W else 4
        m = _modrm(c, rex)
        c.u8()  # imm8 count
        dest = REGS[m["reg"]]
        if m["mod"] == 3:
            src = REGS[m["rm"]]
            return fin(_gpr_read_into(pc, dest, src, form="alu_rsp_reg",
                                      taint_src=src))
        if m["base"] in ("rsp", "rbp"):
            if dest == "rsp":
                return fin(vex_instr("NonConstRsp", form="alu_rsp_reg", base=m["base"],
                                     disp=m["disp"], width=width, is_read=True))
            if dest == "rbp":
                return fin(vex_instr("OtherRbpWrite", base=m["base"], disp=m["disp"],
                                     width=width, is_read=True))
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=True, dest_reg=dest))
        if dest == "rsp":
            return fin(vex_instr("NonConstRsp", form="alu_rsp_reg"))
        if dest == "rbp":
            return fin(_other_rbp_mem(pc, m, width, is_read=True, is_write=False))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False, dest_reg=dest))

    # mulx (VEX.F2.0F38 F6): rdx * src -> high:low
    if map_sel == 2 and opcode == 0xF6 and pp == 3:
        width = 8 if W else 4
        m = _modrm(c, rex)
        high = REGS[m["reg"]]
        low = REGS[vvvv]
        if m["mod"] == 3:
            src = REGS[m["rm"]]
            if high == "rsp" or low == "rsp":
                return fin(vex_instr("NonConstRsp", form="alu_rsp_reg",
                                     extra_writes=(high, low),
                                     taint_src=src, const_src="rdx"))
            if high == "rbp" or low == "rbp":
                return fin(vex_instr("OtherRbpWrite", extra_writes=(high, low),
                                     taint_src=src, const_src="rdx"))
            if src in ("rsp", "rbp"):
                raise DecodeError("unsupported_operand", "stack pointer used in mulx into another GPR")
            return fin(vex_instr("Neutral", extra_writes=(high, low),
                                 taint_src=src, const_src="rdx"))
        if m["base"] in ("rsp", "rbp"):
            if high == "rsp" or low == "rsp":
                return fin(vex_instr("NonConstRsp", form="alu_rsp_reg", base=m["base"],
                                     disp=m["disp"], width=width, is_read=True,
                                     extra_writes=(high, low), taint_src="rdx"))
            if high == "rbp" or low == "rbp":
                return fin(vex_instr("OtherRbpWrite", base=m["base"], disp=m["disp"],
                                     width=width, is_read=True, extra_writes=(high, low),
                                     taint_src="rdx"))
            return fin(vex_instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=True, extra_writes=(high, low), taint_src="rdx",
                                 writes_rbp=("rbp" in (high, low))))
        if high == "rsp" or low == "rsp":
            return fin(vex_instr("NonConstRsp", form="alu_rsp_reg",
                                 extra_writes=(high, low), taint_src="rdx"))
        if high == "rbp" or low == "rbp":
            return fin(_other_rbp_mem(pc, m, width, is_read=True, is_write=False,
                                      extra_writes=(high, low), taint_src="rdx"))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False,
                              extra_writes=(high, low), taint_src="rdx"))

    raise DecodeError("unsupported_instr", f"VEX map {map_sel} opcode {opcode:#x} not in subset")


def _two_byte(c: _Cur, pc: int, rex: _Rex, pos: int, fin, instr,
              p66: bool, pF2: bool, pF3: bool, pF0: bool) -> Instr:
    op2 = c.u8()
    size = 8 if rex.W else 4

    # endbr64 (F3 0F 1E FA)
    if pF3 and not (p66 or pF2 or pF0) and op2 == 0x1E:
        b = c.u8()
        if b == 0xFA:
            return fin(instr("Neutral"))
        raise DecodeError("unsupported_instr", "F3 0F 1E is not endbr64")

    # ud2 / syscall: runtime-only instructions, excluded from the certified
    # user-code subset (never decoded as Neutral).
    if op2 in (0x0B, 0x05):
        raise DecodeError("unsupported_instr", "runtime-only instruction excluded from user-code subset")

    if pF0 and (pF2 or pF3):
        raise DecodeError("unsupported_instr", "LOCK with F2/F3 prefix")
    if p66 and (pF2 or pF3):
        # 66 F2 0F 38 F1 is crc32 r32, r/m16 (16-bit source); every other
        # 66 with F2/F3 stays outside the subset.
        if not (op2 == 0x38 and pF2 and not pF3):
            raise DecodeError("unsupported_instr", "66 with F2/F3 prefix")
    if pF2 and pF3:
        raise DecodeError("unsupported_instr", "F2 with F3 prefix")

    # ---- Jcc rel32 -------------------------------------------------------
    if 0x80 <= op2 <= 0x8F:
        if p66 or pF2 or pF3 or pF0:
            raise DecodeError("unsupported_instr", "prefix on 0F 8x jcc")
        rel = c.s32()
        return fin(instr("Jcc", imm=rel))

    # ---- multi-byte nop 0F 1F /0 ----------------------------------------
    if op2 == 0x1F:
        if pF2 or pF3 or pF0:
            raise DecodeError("unsupported_instr", "prefix on 0F 1F nop")
        m = _modrm(c, rex)
        if m["reg"] != 0:
            raise DecodeError("decode", "0F 1F extension not /0")
        return fin(instr("Neutral"))

    # ---- movzx/movsx 0F B6/B7/BE/BF -------------------------------------
    if op2 in (0xB6, 0xB7, 0xBE, 0xBF):
        if p66 or pF2 or pF3 or pF0:
            raise DecodeError("unsupported_instr", "prefix on movzx/movsx not in subset")
        w = 1 if op2 in (0xB6, 0xBE) else 2
        m = _modrm(c, rex)
        dest = REGS[m["reg"]]
        if m["mod"] == 3:
            dest = REGS[m["reg"]]
            if dest in ("rsp", "rbp"):
                return fin(_gpr_write(pc, dest, form="movzx_rsp"))
            meta = {}
            if op2 in (0xB6, 0xBE):
                rm_i = m["rm"]
                # Without REX, rm 4..7 selects ah/ch/dh/bh (high byte), which
                # has no canonical-GPR constant model.
                if rex.present or (rm_i & 7) < 4:
                    src = REGS[rm_i]
                    if src not in ("rsp", "rbp"):
                        meta = dict(const_op=("movzx" if op2 == 0xB6 else "movsx"),
                                    const_src=src, const_width=size, const_arg=8)
            else:
                src = REGS[m["rm"]]
                if src not in ("rsp", "rbp"):
                    meta = dict(const_op=("movzx" if op2 == 0xB7 else "movsx"),
                                const_src=src, const_width=size, const_arg=16)
            return fin(_gpr_write(pc, dest, form="movzx_rsp", **meta))
        if m["base"] in ("rsp", "rbp"):
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="movzx_rsp", base=m["base"],
                                 disp=m["disp"], width=w, is_read=True))
            if dest == "rbp":
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                                 is_read=True, writes_rbp=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                             is_read=True, dest_reg=dest))
        if dest == "rsp":
            return fin(_gpr_write(pc, dest, form="movzx_rsp"))
        if dest == "rbp":
            return fin(_other_rbp_mem(pc, m, w, is_read=True, is_write=False))
        return fin(_other_mem(pc, m, w, is_read=True, is_write=False, dest_reg=dest))

    # ---- imul r, r/m (0F AF) --------------------------------------------
    if op2 == 0xAF:
        if p66 or pF2 or pF3 or pF0:
            raise DecodeError("unsupported_instr", "prefix on 0F AF imul not in subset")
        m = _modrm(c, rex)
        dest = REGS[m["reg"]]
        if m["mod"] == 3:
            src = REGS[m["rm"]]
            if (size in (4, 8) and dest not in ("rsp", "rbp")
                    and src not in ("rsp", "rbp")):
                return fin(instr("Neutral", dest_reg=dest,
                                 const_op="imul2", const_src=src,
                                 const_width=size))
            return fin(_gpr_read_into(pc, dest, src, form="alu_rsp_reg"))
        if m["base"] in ("rsp", "rbp"):
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg", base=m["base"],
                                 disp=m["disp"], width=size, is_read=True))
            if dest == "rbp":
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=size,
                                 is_read=True, writes_rbp=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=size,
                             is_read=True, dest_reg=dest))
        if dest == "rsp":
            return fin(_gpr_write(pc, dest, form="alu_rsp_reg"))
        if dest == "rbp":
            return fin(_other_rbp_mem(pc, m, size, is_read=True, is_write=False))
        return fin(_other_mem(pc, m, size, is_read=True, is_write=False, dest_reg=dest))

    # ---- cmovcc r, r/m (0F 40-4F) ---------------------------------------
    if 0x40 <= op2 <= 0x4F:
        if p66 or pF2 or pF3 or pF0:
            raise DecodeError("unsupported_instr", "prefix on cmov not in subset")
        m = _modrm(c, rex)
        dest = REGS[m["reg"]]
        if m["mod"] == 3:
            src = REGS[m["rm"]]
            kwc = dict(cond_src=src) if (size == 8 and src not in ("rsp", "rbp")) else {}
            return fin(_gpr_read_into(pc, dest, src, form="alu_rsp_reg", **kwc))
        if m["base"] in ("rsp", "rbp"):
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg", base=m["base"],
                                 disp=m["disp"], width=size, is_read=True))
            if dest == "rbp":
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=size,
                                 is_read=True, writes_rbp=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=size,
                             is_read=True, dest_reg=dest))
        if dest == "rsp":
            return fin(_gpr_write(pc, dest, form="alu_rsp_reg"))
        if dest == "rbp":
            return fin(_other_rbp_mem(pc, m, size, is_read=True, is_write=False))
        return fin(_other_mem(pc, m, size, is_read=True, is_write=False, dest_reg=dest))

    # ---- setcc r/m8 (0F 90-9F) ------------------------------------------
    if 0x90 <= op2 <= 0x9F:
        if p66 or pF2 or pF3 or pF0:
            raise DecodeError("unsupported_instr", "prefix on setcc not in subset")
        m = _modrm(c, rex)
        if m["mod"] == 3:
            dest_i = m["rm"]
            dk = _byte_reg_kind(dest_i, rex)
            if dk == "rsp":
                return fin(instr("NonConstRsp", form="partial_rsp"))
            if dk == "rbp":
                return fin(instr("OtherRbpWrite"))
            return fin(instr("Neutral", dest_reg=_byte_canon(dest_i, rex)))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=1, is_write=True))
        return fin(_other_mem(pc, m, 1, is_read=False, is_write=True))

    # ---- bswap r32/r64 (0F C8-CF) ---------------------------------------
    if 0xC8 <= op2 <= 0xCF:
        if p66 or pF2 or pF3 or pF0:
            raise DecodeError("unsupported_instr", "prefix on bswap not in subset")
        reg = (op2 - 0xC8) | (8 if rex.B else 0)
        return fin(_gpr_write(pc, REGS[reg], form="alu_rsp_reg",
                              taint_src=REGS[reg]))

    # ---- fences (0F AE E8/F0/F8) and clflush (0F AE /7) -----------------
    # Fences are pure memory-ordering barriers: no GPR writes, no memory
    # operand.  clflush reads/flushes the addressed cache line (no GPR write);
    # a stack-based operand is bounds-checked like a read, a non-stack operand
    # carries the usual memory metadata so lea-provenance and indexed rules
    # apply.  Only the exact fence encodings and clflush m8 (mod != 3, /7) are
    # decoded; every other 0F AE form (fxsave/xsave/ldmxcsr/...) rejects.
    if op2 == 0xAE:
        if p66 or pF2 or pF3 or pF0:
            raise DecodeError("unsupported_instr", "prefix on 0F AE fence/clflush not in subset")
        m = _modrm(c, rex)
        if m["mod"] == 3:
            if rex.present or m["rm"] != 0 or m["reg"] not in (5, 6, 7):
                raise DecodeError("unsupported_instr", "0F AE ModRM form not in subset")
            return fin(instr("Neutral"))
        if m["reg"] != 7 or rex.W:
            raise DecodeError("unsupported_instr", "0F AE ModRM form not in subset")
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=1,
                             is_read=True))
        return fin(_other_mem(pc, m, 1, is_read=True, is_write=False))

    # ---- prefetch (0F 18 /0-/3) -----------------------------------------
    # Read-class memory operand (like clflush): stack-based operands are
    # bound-accounted width 1; non-stack operands carry memory metadata so
    # lea-provenance/indexed rules apply; never writes a GPR or the stack
    # pointer.  A register operand (mod=3) is not a valid prefetch form.
    if op2 == 0x18:
        if p66 or pF2 or pF3 or pF0:
            raise DecodeError("unsupported_instr", "prefix on prefetch not in subset")
        m = _modrm(c, rex)
        if m["reg"] not in (0, 1, 2, 3):
            raise DecodeError("unsupported_instr", "0F 18 extension not in subset")
        if m["mod"] == 3:
            raise DecodeError("unsupported_instr", "prefetch with register operand")
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=1,
                             is_read=True))
        return fin(_other_mem(pc, m, 1, is_read=True, is_write=False))

    # ---- bit test/set/flip (0F A3/AB/BB and 0F BA /4-/7 imm8) ------------
    if op2 in (0xA3, 0xAB, 0xBB):
        if pF2 or pF3 or pF0:
            raise DecodeError("unsupported_instr", "prefix on bit op not in subset")
        w = 2 if (p66 and not rex.W) else size
        m = _modrm(c, rex)
        writes = op2 in (0xAB, 0xBB)
        if m["mod"] == 3:
            dest = REGS[m["rm"]]
            if not writes:
                return fin(instr("Neutral"))
            if w == 2:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=dest))
            return fin(_gpr_write(pc, dest, form="alu_rsp_reg"))
        # BT/BTS/BTC with a register bit offset and a memory operand: the
        # effective address is base + (bit_offset / operand_bits) * width
        # (signed, unbounded), which the fixed [base+disp] access model does
        # not bound.  Reject memory forms; the register and imm8 (0F BA)
        # forms wrap the offset modulo the operand width and stay modeled.
        raise DecodeError("unsupported_operand",
                          "bit test with register bit offset and memory operand not modeled")

    if op2 == 0xBA:
        if pF2 or pF3 or pF0:
            raise DecodeError("unsupported_instr", "prefix on bit op not in subset")
        w = 2 if (p66 and not rex.W) else size
        m = _modrm(c, rex)
        ext = m["reg"]
        if ext not in (4, 5, 6, 7):
            raise DecodeError("decode", "0F BA extension not /4-/7")
        c.u8()  # imm8 bit index
        writes = ext in (5, 6, 7)
        if m["mod"] == 3:
            dest = REGS[m["rm"]]
            if not writes:
                return fin(instr("Neutral"))
            if w == 2:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=dest))
            return fin(_gpr_write(pc, dest, form="alu_rsp_reg"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                             is_read=True, is_write=writes))
        return fin(_other_mem(pc, m, w, is_read=True, is_write=writes))

    # ---- shld/shrd (0F A4/A5/AC/AD) --------------------------------------
    # Double-precision shifts: dest r/m is read+written, source reg is read
    # only, flags are clobbered.  No exact stack-pointer effect (dest rsp/rbp
    # becomes NonConstRsp/OtherRbpWrite); stack-pointer source registers are
    # rejected (value mixed into another GPR).
    if op2 in (0xA4, 0xA5, 0xAC, 0xAD):
        if pF0 or pF2 or pF3:
            raise DecodeError("unsupported_instr", "prefix on shld/shrd not in subset")
        w = 2 if (p66 and not rex.W) else size
        m = _modrm(c, rex)
        if op2 in (0xA4, 0xAC):
            c.u8()
        src = REGS[m["reg"]]
        if src in ("rsp", "rbp"):
            raise DecodeError("unsupported_operand", "stack pointer used in shld/shrd source")
        if m["mod"] == 3:
            dest = REGS[m["rm"]]
            if w == 2:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=dest))
            return fin(_gpr_write(pc, dest, form="alu_rsp_reg",
                                  taint_src=(src if w in (4, 8) else None)))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                             is_read=True, is_write=True,
                             store_reg=(src if w in (4, 8) else None)))
        return fin(_other_mem(pc, m, w, is_read=True, is_write=True,
                              store_reg=(src if w in (4, 8) else None)))

    # ---- cmpxchg (0F B0/B1) and xadd (0F C0/C1), optional LOCK --------
    if op2 in (0xB0, 0xB1, 0xC0, 0xC1):
        if pF2 or pF3:
            raise DecodeError("unsupported_instr", "F2/F3 prefix on atomic op")
        byte = op2 in (0xB0, 0xC0)
        w = 1 if byte else (2 if (p66 and not rex.W) else size)
        m = _modrm(c, rex)
        if pF0 and m["mod"] == 3:
            raise DecodeError("decode", "LOCK with register operand")
        if m["mod"] == 3:
            rm_i, reg_i = m["rm"], m["reg"]
            rm_n, reg_n = REGS[rm_i], REGS[reg_i]
            is_xadd = op2 in (0xC0, 0xC1)
            if byte:
                crm, creg = _byte_canon(rm_i, rex), _byte_canon(reg_i, rex)
                ex = (creg,) if is_xadd else ("rax",)
                if _byte_reg_kind(rm_i, rex) == "rsp" or (is_xadd and _byte_reg_kind(reg_i, rex) == "rsp"):
                    return fin(instr("NonConstRsp", form="partial_rsp", extra_writes=ex))
                if _byte_reg_kind(rm_i, rex) == "rbp" or (is_xadd and _byte_reg_kind(reg_i, rex) == "rbp"):
                    return fin(instr("OtherRbpWrite", extra_writes=ex))
                return fin(instr("Neutral", dest_reg=crm, extra_writes=ex))
            if w == 2:
                ex = (reg_n,) if is_xadd else ("rax",)
                if rm_n == "rsp" or (is_xadd and reg_n == "rsp"):
                    return fin(instr("NonConstRsp", form="partial_rsp", extra_writes=ex))
                if rm_n == "rbp" or (is_xadd and reg_n == "rbp"):
                    return fin(instr("OtherRbpWrite", extra_writes=ex))
                return fin(instr("Neutral", dest_reg=rm_n, extra_writes=ex))
            ex = (reg_n,) if is_xadd else ("rax",)
            if rm_n == "rsp" or (is_xadd and reg_n == "rsp"):
                return fin(instr("NonConstRsp", form="alu_rsp_reg", extra_writes=ex))
            if rm_n == "rbp" or (is_xadd and reg_n == "rbp"):
                return fin(instr("OtherRbpWrite",
                                 dest_reg=(rm_n if rm_n != "rbp" else None),
                                 extra_writes=ex, taint_src="rbp"))
            return fin(instr("Neutral", dest_reg=rm_n, extra_writes=ex,
                             taint_src=reg_n))
        reg_n = REGS[m["reg"]]
        is_xadd = op2 in (0xC0, 0xC1)
        src_canon = _byte_canon(m["reg"], rex) if byte else reg_n
        ex = (src_canon,) if is_xadd else ("rax",)
        cm_store = (src_canon if (not is_xadd and w == 8) else None)
        if m["base"] in ("rsp", "rbp"):
            if is_xadd and reg_n in ("rsp", "rbp"):
                raise DecodeError("unsupported_operand",
                                  "xadd stack memory with stack pointer register")
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                             is_read=True, is_write=True, extra_writes=ex,
                             store_reg=cm_store))
        if is_xadd and reg_n == "rsp":
            return fin(instr("NonConstRsp", form="alu_rsp_reg"))
        if is_xadd and reg_n == "rbp":
            return fin(_other_rbp_mem(pc, m, w, is_read=True, is_write=True,
                                      store_reg=("rbp" if w == 8 else None)))
        return fin(_other_mem(pc, m, w, is_read=True, is_write=True,
                              extra_writes=ex, store_reg=cm_store))

    # ---- SSE/SSE2 moves and scalar float ops ----------------------------

    # movups/movupd/movss/movsd (0F 10/11)
    if op2 in (0x10, 0x11):
        if pF0:
            raise DecodeError("unsupported_instr", "LOCK on SSE move")
        if pF3:
            width = 4
        elif pF2:
            width = 8
        elif p66:
            width = 16
        else:
            width = 16
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                             is_read=(op2 == 0x10), is_write=(op2 == 0x11)))
        return fin(_other_mem(pc, m, width, is_read=(op2 == 0x10), is_write=(op2 == 0x11)))

    # movdqa/movdqu (66/F3 0F 6F/7F)
    if op2 in (0x6F, 0x7F):
        if pF0 or pF2 or (not p66 and not pF3):
            raise DecodeError("unsupported_instr", "0F 6F/7F prefix not in subset")
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=16,
                             is_read=(op2 == 0x6F), is_write=(op2 == 0x7F)))
        return fin(_other_mem(pc, m, 16, is_read=(op2 == 0x6F), is_write=(op2 == 0x7F)))

    # movd/movq xmm, r/m (66 0F 6E), r/m, xmm (66 0F 7E),
    # F3 0F 7E movq xmm, xmm/m64 load, 66 0F D6 movq xmm/m64, xmm store
    if op2 in (0x6E, 0x7E, 0xD6):
        if op2 == 0x6E:
            if not p66 or pF0 or pF2 or pF3:
                raise DecodeError("unsupported_instr", "0F 6E prefix not in subset")
            width = 8 if rex.W else 4
            m = _modrm(c, rex)
            if m["mod"] == 3:
                src = REGS[m["rm"]]
                if src in ("rsp", "rbp"):
                    raise DecodeError("unsupported_operand", "stack pointer copied into xmm")
                return fin(instr("Neutral", xmm_gpr=src))
            if m["base"] in ("rsp", "rbp"):
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_read=True))
            return fin(_other_mem(pc, m, width, is_read=True, is_write=False))
        if op2 == 0x7E and pF3 and not p66 and not pF2 and not pF0:
            # F3 0F 7E: movq xmm, xmm/m64 (load into xmm)
            m = _modrm(c, rex)
            if m["mod"] == 3:
                return fin(instr("Neutral"))
            if m["base"] in ("rsp", "rbp"):
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=8,
                                 is_read=True))
            return fin(_other_mem(pc, m, 8, is_read=True, is_write=False))
        if op2 == 0x7E and p66 and not pF2 and not pF3 and not pF0:
            width = 8 if rex.W else 4
            m = _modrm(c, rex)
            if m["mod"] == 3:
                dest = REGS[m["rm"]]
                return fin(_gpr_write(pc, dest, form="mov_rsp_reg", xmm_gpr=dest))
            if m["base"] in ("rsp", "rbp"):
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                                 is_write=True))
            return fin(_other_mem(pc, m, width, is_read=False, is_write=True))
        if op2 == 0xD6 and p66 and not pF2 and not pF3 and not pF0:
            # 66 0F D6: movq xmm/m64, xmm (store)
            m = _modrm(c, rex)
            if m["mod"] == 3:
                return fin(instr("Neutral"))
            if m["base"] in ("rsp", "rbp"):
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=8,
                                 is_write=True))
            return fin(_other_mem(pc, m, 8, is_read=False, is_write=True))
        raise DecodeError("unsupported_instr", "0F 6E/7E/D6 prefix not in subset")

    # ucomiss/ucomisd (0F 2E / 66 0F 2E) and comiss/comisd (0F 2F / 66 0F 2F)
    if op2 in (0x2E, 0x2F):
        if pF0 or pF2 or pF3:
            raise DecodeError("unsupported_instr", "0F 2E/2F prefix not in subset")
        width = 8 if p66 else 4
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=width, is_read=True))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False))

    # float arithmetic/converts (0F 58/59/5C/5E/51/5A):
    #   F2/F3 -> scalar sd/ss (mem width 8/4); 66 -> packed pd (16);
    #   no prefix -> packed ps (16), except 0F 5A cvtps2pd reads m64 (8);
    #   66 0F 5A cvtpd2ps reads m128 (16).  All write only an XMM destination.
    if op2 in (0x58, 0x59, 0x5C, 0x5E, 0x51, 0x5A):
        if pF0:
            raise DecodeError("unsupported_instr", "LOCK on 0F 5x")
        if p66 and (pF2 or pF3):
            raise DecodeError("unsupported_instr", "66 with F2/F3 on 0F 5x")
        if pF3:
            width = 4
        elif pF2:
            width = 8
        elif op2 == 0x5A and not p66:
            width = 8
        else:
            width = 16
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=width, is_read=True))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False))

    # packed single/double bitwise logical (0F 54/55/56/57, optional 66;
    # 66 0F DB/DF/EB/EF = pand/pandn/por/pxor).  Bare DB/DF/EB/EF are MMX
    # pand/pandn/por/pxor and stay outside the subset.
    if op2 in (0x54, 0x55, 0x56, 0x57) or op2 in (0xDB, 0xDF, 0xEB, 0xEF):
        if op2 in (0x54, 0x55, 0x56, 0x57):
            if pF0 or pF2 or pF3:
                raise DecodeError("unsupported_instr", "0F 54-57 prefix not in subset")
        else:
            if not p66 or pF0 or pF2 or pF3:
                raise DecodeError("unsupported_instr", "0F DB/DF/EB/EF requires 66 prefix")
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=16, is_read=True))
        return fin(_other_mem(pc, m, 16, is_read=True, is_write=False))

    # int->float (F2/F3 0F 2A): GPR/mem -> xmm
    if op2 == 0x2A:
        if pF0 or p66 or (not pF2 and not pF3):
            raise DecodeError("unsupported_instr", "0F 2A prefix not in subset")
        width = 8 if rex.W else 4
        m = _modrm(c, rex)
        if m["mod"] == 3:
            src = REGS[m["rm"]]
            if src in ("rsp", "rbp"):
                raise DecodeError("unsupported_operand", "stack pointer copied into xmm")
            return fin(instr("Neutral", xmm_gpr=src))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=width, is_read=True))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False))

    # float->int (F2/F3 0F 2C truncating, F2/F3 0F 2D rounded): xmm/mem -> GPR
    if op2 in (0x2C, 0x2D):
        if pF0 or p66 or (not pF2 and not pF3):
            raise DecodeError("unsupported_instr", "0F 2C/2D prefix not in subset")
        width = 4 if pF3 else 8
        m = _modrm(c, rex)
        dest = REGS[m["reg"]]
        if m["mod"] == 3:
            return fin(_gpr_write(pc, dest, form="alu_rsp_reg"))
        if m["base"] in ("rsp", "rbp"):
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg", base=m["base"],
                                 disp=m["disp"], width=width, is_read=True))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite", base=m["base"], disp=m["disp"],
                                 width=width, is_read=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=width,
                             is_read=True, dest_reg=dest))
        if dest == "rsp":
            return fin(instr("NonConstRsp", form="alu_rsp_reg"))
        if dest == "rbp":
            return fin(_other_rbp_mem(pc, m, width, is_read=True, is_write=False))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False, dest_reg=dest))

    # popcnt/lzcnt/tzcnt (F3 0F B8/BC/BD) and bare bsf/bsr (0F BC/BD)
    if op2 in (0xB8, 0xBC, 0xBD):
        if pF3:
            if p66 or pF2 or pF0:
                raise DecodeError("unsupported_instr", "0F B8/BC/BD prefix not in subset")
            kind = "count"
        else:
            if op2 == 0xB8:
                raise DecodeError("unsupported_instr", "0F B8 requires F3 prefix")
            if pF2 or pF0:
                raise DecodeError("unsupported_instr", "0F B8/BC/BD prefix not in subset")
            kind = "bit"
        w = size if kind == "count" else (2 if (p66 and not rex.W) else size)
        m = _modrm(c, rex)
        dest = REGS[m["reg"]]
        if m["mod"] == 3:
            src = REGS[m["rm"]]
            if kind == "count":
                return fin(_gpr_read_into(pc, dest, src, form="alu_rsp_reg"))
            if src in ("rsp", "rbp"):
                raise DecodeError("unsupported_operand",
                                  "stack pointer used as bsf/bsr source")
            if w == 2:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral", dest_reg=dest))
            return fin(_gpr_write(pc, dest, form="alu_rsp_reg"))
        if m["base"] in ("rsp", "rbp"):
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg", base=m["base"],
                                 disp=m["disp"], width=w, is_read=True))
            if dest == "rbp":
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                                 is_read=True, writes_rbp=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                             is_read=True, dest_reg=dest))
        if dest == "rsp":
            return fin(instr("NonConstRsp", form="alu_rsp_reg"))
        if dest == "rbp":
            return fin(_other_rbp_mem(pc, m, w, is_read=True, is_write=False))
        return fin(_other_mem(pc, m, w, is_read=True, is_write=False, dest_reg=dest))

    # pshufd (66 0F 70 /r ib)
    if op2 == 0x70:
        if not p66 or pF0 or pF2 or pF3:
            raise DecodeError("unsupported_instr", "0F 70 prefix not in subset")
        m = _modrm(c, rex)
        c.u8()
        if m["mod"] == 3:
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=16, is_read=True))
        return fin(_other_mem(pc, m, 16, is_read=True, is_write=False))

    # packed integer SSE2 (66 0F 60-6D punpck/pack/pcmpgt, 74-76 pcmpeq)
    if op2 in (0x60, 0x61, 0x62, 0x63, 0x64, 0x65, 0x66, 0x67,
               0x68, 0x69, 0x6A, 0x6B, 0x6C, 0x6D, 0x74, 0x75, 0x76):
        if not p66 or pF0 or pF2 or pF3 or rex.W:
            raise DecodeError("unsupported_instr", "packed integer 0F op requires 66 prefix (no REX.W)")
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=16, is_read=True))
        return fin(_other_mem(pc, m, 16, is_read=True, is_write=False))

    # packed integer shifts by imm8 (66 0F 71/72/73)
    if op2 in (0x71, 0x72, 0x73):
        if not p66 or pF0 or pF2 or pF3 or rex.W:
            raise DecodeError("unsupported_instr", "packed shift group requires 66 prefix (no REX.W)")
        allowed = {0x71: (2, 4, 6), 0x72: (2, 4, 6), 0x73: (2, 3, 6, 7)}[op2]
        m = _modrm(c, rex)
        if m["reg"] not in allowed:
            raise DecodeError("decode", "packed shift group extension invalid")
        if m["mod"] != 3:
            raise DecodeError("decode", "packed shift group requires register operand")
        c.u8()
        return fin(instr("Neutral"))

    # roundss/roundsd (66 0F 3A 0A/0B /r ib)
    if op2 == 0x3A:
        if not p66 or pF0 or pF2 or pF3:
            raise DecodeError("unsupported_instr", "0F 3A prefix not in subset")
        op3 = c.u8()
        if op3 not in (0x0A, 0x0B):
            raise DecodeError("unsupported_instr", f"0F 3A {op3:#x} not in subset")
        width = 4 if op3 == 0x0A else 8
        m = _modrm(c, rex)
        c.u8()
        if m["mod"] == 3:
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=width, is_read=True))
        return fin(_other_mem(pc, m, width, is_read=True, is_write=False))

    # ---- 0F 38 non-VEX: movbe (F0/F1) and crc32 (F2 F0/F1) --------------
    # movbe is a pure byte-swapping move (no flags): same GPR/memory shape as
    # mov.  crc32 writes its destination GPR (invalidate provenance / rsp/rbp
    # write classes) and reads its source; flags are unaffected.
    if op2 == 0x38:
        if pF3 or pF0:
            raise DecodeError("unsupported_instr", "0F 38 non-VEX form not in subset")
        if pF2:
            op3 = c.u8()
            if op3 not in (0xF0, 0xF1):
                raise DecodeError("unsupported_instr", f"0F 38 {op3:#x} not in subset")
            if p66 and op3 == 0xF0:
                raise DecodeError("unsupported_instr", "66 with F2 prefix")
            sw = 1 if op3 == 0xF0 else (2 if (p66 and not rex.W) else (8 if rex.W else 4))
            m = _modrm(c, rex)
            dest = REGS[m["reg"]]
            if m["mod"] == 3:
                if REGS[m["rm"]] in ("rsp", "rbp"):
                    raise DecodeError("unsupported_operand",
                                      "stack pointer used as crc32 source")
                return fin(_gpr_write(pc, dest, form="alu_rsp_reg"))
            return fin(_mem_load_to(pc, m, sw, dest))
        op3 = c.u8()
        if op3 not in (0xF0, 0xF1):
            raise DecodeError("unsupported_instr", f"0F 38 {op3:#x} not in subset")
        w = 2 if (p66 and not rex.W) else size
        m = _modrm(c, rex)
        if op3 == 0xF0:                       # movbe reg, r/m (load)
            dest = REGS[m["reg"]]
            if m["mod"] == 3:
                if REGS[m["rm"]] in ("rsp", "rbp"):
                    raise DecodeError("unsupported_operand",
                                      "stack pointer used in movbe GPR source")
                return fin(_gpr_write(pc, dest, form="alu_rsp_reg",
                                      taint_src=REGS[m["rm"]]))
            return fin(_mem_load_to(pc, m, w, dest))
        if m["mod"] == 3:                     # movbe reg, reg (store form)
            return fin(_gpr_write(pc, REGS[m["rm"]], form="alu_rsp_reg",
                                  taint_src=REGS[m["reg"]]))
        return fin(_mem_store_from(pc, m, w, REGS[m["reg"]]))

    # non-VEX movaps/movapd (0F 28/29, optional 66)
    if op2 in (0x28, 0x29):
        if pF0:
            raise DecodeError("unsupported_instr", "LOCK on SSE move")
        if pF2 or pF3:
            raise DecodeError("unsupported_instr", "0F 28/29 prefix not in subset")
        m = _modrm(c, rex)
        if m["mod"] == 3:
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=16,
                             is_read=(op2 == 0x28), is_write=(op2 == 0x29)))
        return fin(_other_mem(pc, m, 16, is_read=(op2 == 0x28), is_write=(op2 == 0x29)))

    if p66 or pF2 or pF3 or pF0:
        raise DecodeError("unsupported_instr", f"prefixed 0F {op2:#x} not in subset")
    raise DecodeError("unsupported_instr", f"0F {op2:#x} not in subset")


# Public helper: decode a region sequentially; returns list[Instr] or raises
# DecodeError with the pc attached via the caller.
def decode_region(entry: int, buf: bytes):
    """Decode every byte of `buf` (certified region) starting at `entry`.

    Returns (instrs, error) where error is None or a DecodeError with
    `.pc` set to the offending instruction address.
    """
    instrs = []
    pos = 0
    n = len(buf)
    while pos < n:
        pc = entry + pos
        try:
            ins = decode_one(buf, pos, pc)
        except DecodeError as e:
            e.pc = pc  # type: ignore[attr-defined]
            return instrs, e
        if ins.length <= 0:
            e = DecodeError("decode", "zero-length instruction")
            e.pc = pc  # type: ignore[attr-defined]
            return instrs, e
        instrs.append(ins)
        pos += ins.length
    return instrs, None
