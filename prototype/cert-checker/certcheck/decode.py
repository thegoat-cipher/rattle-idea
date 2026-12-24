"""x86-64 decoder subset for the rq1-stack-cert checker.

The subset is a concrete encoding of the instruction classes listed in
certificate-checker-design-2026-12-23.md section 2.3 (table "Classes the checker
understands").  It is deliberately small and total on bounded input:

    Push / Pop / SubRspImm / AddRspImm / LeaRsp / MovRbpRsp / LeaRbp /
    OtherRbpWrite / CallRel / CallInd / JmpRel / JmpInd / Jcc / Ret / Guard /
    StackOp / Neutral / NonConstRsp (non-immediate rsp write; the checker maps
    it to unsupported_rsp or to a DynEntry, section 1.4).

Rejected as ``unsupported_instr``: enter, leave, ret imm16, far ret, string
ops, xlat, syscall/int/ud2/hlt, pushfq/popfq, loop*, xchg, push/pop segment,
all SSE/AVX/x87, 0x66/0x67/segment/LOCK prefixes (except endbr64).
Rejected as ``decode``: byte sequences that are not valid long-mode encodings
in this table (unassigned opcodes, bad ModRM extension, over-length).
``decode_overrun`` means the instruction would extend past the end of the
caller-supplied buffer (the certified function region).
``unsupported_operand``: memory operand with a stack base (rsp/rbp) plus an
index register, or an instruction that copies rsp/rbp into another GPR via
mov/lea/alu (a derived stack pointer the interval domain cannot track).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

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
    mem_kind: Optional[str] = None     # CallInd/JmpInd: "reg"|"mem_rip"|"mem_stack"|"mem_other"
    rip_disp: Optional[int] = None     # disp32 for RIP-relative memory forms
    is_write: bool = False             # StackOp writes stack memory
    is_read: bool = False              # StackOp reads stack memory
    reg: Optional[str] = None          # Pop register, or indirect call/jmp register operand
    form: Optional[str] = None         # NonConstRsp form tag
    writes_rbp: bool = False           # instruction also makes rbp Top (e.g. mov rbp,[rsp+d])
    dest_reg: Optional[str] = None     # GPR destination of a RIP-relative pointer load (neutral mov/lea)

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
        if base_low == 5 and mod == 0:
            base_name = None  # no base, disp32 only
            disp = c.s32()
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
        info["scale"] = scale
    elif rm_low == 5 and mod == 0:
        disp = c.s32()
        info["base"] = "rip"
        info["disp"] = disp
        info["index"] = False
    else:
        base = rm_low | (8 if rex.B else 0)
        if base == 5:
            base_name = "rbp"
        else:
            base_name = "other"
        disp = 0 if mod == 0 else (c.s32() if mod == 2 else _s8(c.u8()))
        info["base"] = base_name
        info["disp"] = disp
        info["index"] = False
    return info


def _byte_reg_kind(idx: int, rex: _Rex) -> Optional[str]:
    """8-bit register writes: which of them touch rsp/rbp?"""
    if rex.present and idx == 4:
        return "rsp"   # spl
    if rex.present and idx == 5:
        return "rbp"   # bpl
    return None


def _nonconst_rsp(form: str, **kw) -> Instr:
    return Instr(pc=kw.pop("pc"), length=kw.pop("length"), cls="NonConstRsp", form=form, **kw)


def decode_one(buf: bytes, pos: int, pc: int) -> Instr:
    """Decode one instruction at buf[pos:] whose virtual address is pc.

    Raises DecodeError(code in {decode, unsupported_instr, unsupported_operand,
    decode_overrun}).
    """
    c = _Cur(buf, pos)
    op = c.u8()

    # endbr64 (F3 0F 1E FA) is a CET landing pad, treated as neutral.
    if op == 0xF3:
        if c.pos + 3 <= len(buf) and buf[c.pos:c.pos + 3] == b"\x0f\x1e\xfa":
            c.pos += 3
            return Instr(pc=pc, length=c.pos - pos, cls="Neutral")
        raise DecodeError("unsupported_instr", "F3 prefix without endbr64")

    # single REX prefix
    rex_byte = None
    if 0x40 <= op <= 0x4F:
        rex_byte = op
        op = c.u8()
        # endbr64 does not take a REX prefix; a second REX is not decoded
    rex = _Rex(rex_byte)
    size = 8 if rex.W else 4

    # unsupported legacy prefixes / lock
    if op in (0x66, 0x67, 0x2E, 0x36, 0x3E, 0x26, 0x64, 0x65, 0xF0, 0xF2):
        raise DecodeError("unsupported_instr", f"legacy prefix {op:#x}")

    def fin(instr: Instr) -> Instr:
        ln = c.pos - pos
        if ln > 15:
            raise DecodeError("decode", "instruction longer than 15 bytes")
        # rebuild with true length (Instr is frozen)
        return Instr(**{**instr.__dict__, "length": ln})

    def instr(cls: str, **kw) -> Instr:
        return Instr(pc=pc, length=0, cls=cls, **kw)

    # ---- one-byte opcodes ------------------------------------------------

    if op == 0x90:
        return fin(instr("Neutral"))

    if 0x50 <= op <= 0x57:
        return fin(instr("Push"))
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
    if op in (0xC2, 0xC8, 0xC9, 0xCA, 0xCB):
        raise DecodeError("unsupported_instr", f"opcode {op:#x} not in subset")
    if op in (0x0F, ):
        return _two_byte(c, pc, rex, pos, fin, instr)
    if op in (0xCC, 0xCD, 0xF4, 0xD7, 0xA4, 0xA5, 0xA6, 0xA7, 0xAA, 0xAB, 0xAC, 0xAD, 0xAE, 0xAF):
        raise DecodeError("unsupported_instr", f"opcode {op:#x} not in subset")
    if op in (0x9C, 0x9D, 0xFA, 0xFB, 0xE0, 0xE1, 0xE2, 0xE3, 0x8F, 0x8C, 0x8E):
        raise DecodeError("unsupported_instr", f"opcode {op:#x} not in subset")
    if op in (0x0B, 0x06, 0x07, 0x0E, 0x16, 0x17, 0x1E, 0x1F, 0x27, 0x2F, 0x37, 0x3F,
              0x60, 0x61, 0x62, 0x82, 0x9A, 0xCE, 0xD4, 0xD5, 0xD6, 0xEA, 0xF1):
        raise DecodeError("decode", f"invalid long-mode opcode {op:#x}")
    if op in (0x98, 0x99, 0x9E, 0x9F, 0xF5, 0xF8, 0xF9, 0xFC, 0xFD):
        return fin(instr("Neutral"))

    # ---- mov -------------------------------------------------------------

    if op in (0x89, 0x8B, 0x88, 0x8A):
        mov_rm_dest = op in (0x89, 0x88)   # dest is r/m, src is reg
        byte = op in (0x88, 0x8A)
        w = 1 if byte else size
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
                return fin(instr("Neutral"))
            # 64/32-bit register-register
            if mov_rm_dest:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="mov_rsp_reg"))
                if dest == "rbp":
                    if src == "rsp":
                        return fin(instr("MovRbpRsp"))
                    return fin(instr("OtherRbpWrite"))
                if src in ("rsp", "rbp"):
                    raise DecodeError("unsupported_operand", "stack pointer copied into another GPR")
                return fin(instr("Neutral"))
            else:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="mov_rsp_reg"))
                if dest == "rbp":
                    if src == "rsp":
                        return fin(instr("MovRbpRsp"))
                    return fin(instr("OtherRbpWrite"))
                if src in ("rsp", "rbp"):
                    raise DecodeError("unsupported_operand", "stack pointer copied into another GPR")
                return fin(instr("Neutral"))
        # memory form
        base = m["base"]
        disp = m["disp"]
        stack = base in ("rsp", "rbp")
        if mov_rm_dest:
            # store reg -> [mem]
            if stack:
                return fin(instr("StackOp", base=base, disp=disp, width=w, is_write=True))
            return fin(instr("Neutral"))
        else:
            # load [mem] -> reg
            dest = REGS[m["reg"]]
            if byte:
                dest_i = m["reg"]
                dk = _byte_reg_kind(dest_i, rex)
                if dk == "rsp":
                    raise DecodeError("unsupported_instr", "partial spl load not modeled")
                if dk == "rbp":
                    if stack:
                        return fin(instr("StackOp", base=base, disp=disp, width=1, is_read=True, writes_rbp=True))
                    return fin(instr("OtherRbpWrite"))
                if stack:
                    return fin(instr("StackOp", base=base, disp=disp, width=1, is_read=True))
                return fin(instr("Neutral"))
            if stack:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="mov_rsp_mem",
                                              base=base, disp=disp, width=w, is_read=True))
                if dest == "rbp":
                    return fin(instr("StackOp", base=base, disp=disp, width=w, is_read=True,
                                              writes_rbp=True))
                return fin(instr("StackOp", base=base, disp=disp, width=w, is_read=True))
            if dest == "rsp":
                if base == "rip":
                    return fin(instr("NonConstRsp", form="mov_rsp_mem_rip", rip_disp=disp))
                return fin(instr("NonConstRsp", form="mov_rsp_mem_other"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            if base == "rip":
                return fin(instr("Neutral", dest_reg=dest, rip_disp=disp))
            return fin(instr("Neutral"))

    if op in (0xC6, 0xC7):
        byte = op == 0xC6
        w = 1 if byte else size
        m = _modrm(c, rex)
        if m["reg"] != 0:
            raise DecodeError("decode", "C6/C7 extension not /0")
        if byte:
            imm = c.u8()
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
                return fin(instr("Neutral"))
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="mov_rsp_imm", imm=imm))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_write=True))
        return fin(instr("Neutral"))

    if 0xB0 <= op <= 0xB7:
        imm = c.u8()
        reg = (op - 0xB0) | (8 if rex.B else 0)
        rk = _byte_reg_kind(reg, rex)
        if rk == "rsp":
            return fin(instr("NonConstRsp", form="partial_rsp"))
        if rk == "rbp":
            return fin(instr("OtherRbpWrite"))
        return fin(instr("Neutral"))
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
        return fin(instr("Neutral"))

    # ---- lea -------------------------------------------------------------

    if op == 0x8D:
        m = _modrm(c, rex)
        if m["mod"] == 3:
            raise DecodeError("decode", "lea with register operand")
        dest = REGS[m["reg"]]
        base = m["base"]
        disp = m["disp"]
        if base in ("rsp", "rbp"):
            if dest == "rsp":
                if base == "rsp":
                    return fin(instr("LeaRsp", imm=disp))
                return fin(instr("NonConstRsp", form="lea_rsp_base"))
            if dest == "rbp":
                if base == "rsp":
                    return fin(instr("LeaRbp", imm=disp))
                return fin(instr("OtherRbpWrite"))
            raise DecodeError("unsupported_operand", "lea of stack address into another GPR")
        # non-stack base (rip or other)
        if dest == "rsp":
            return fin(instr("NonConstRsp", form="lea_rsp_base"))
        if dest == "rbp":
            return fin(instr("OtherRbpWrite"))
        return fin(instr("Neutral"))

    # ---- ALU immediate groups 80 / 81 / 83 -------------------------------

    if op in (0x80, 0x81, 0x83):
        byte = op == 0x80
        w = 1 if byte else size
        m = _modrm(c, rex)
        ext = m["reg"]
        if ext > 7:
            raise DecodeError("decode", "group-1 extension out of range")
        if byte:
            imm = c.u8()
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
                return fin(instr("Neutral"))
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
            return fin(instr("Neutral"))
        # memory destination
        if m["base"] in ("rsp", "rbp"):
            if is_cmp:
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_read=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                              is_read=True, is_write=True))
        return fin(instr("Neutral"))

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
        w = 1 if byte else size
        m = _modrm(c, rex)
        if low in (4, 5):  # test: read only
            if m["mod"] == 3:
                return fin(instr("Neutral"))
            if m["base"] in ("rsp", "rbp"):
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_read=True))
            return fin(instr("Neutral"))
        is_cmp = grp == 0x38
        rm_dest = low in (0, 1)
        if m["mod"] == 3:
            if rm_dest:
                dest_i, src_i = m["rm"], m["reg"]
            else:
                dest_i, src_i = m["reg"], m["rm"]
            dest, src = REGS[dest_i], REGS[src_i]
            if is_cmp:
                if (not byte) and rex.W and {dest, src} == {"rsp", "r15"}:
                    return fin(instr("Guard"))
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
                return fin(instr("Neutral"))
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            if src in ("rsp", "rbp"):
                raise DecodeError("unsupported_operand",
                                  "stack pointer used in GPR ALU into another register")
            return fin(instr("Neutral"))
        # memory operand
        stack = m["base"] in ("rsp", "rbp")
        if rm_dest:
            if stack:
                if is_cmp:
                    return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_read=True))
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                                  is_read=True, is_write=True))
            return fin(instr("Neutral"))
        else:
            dest = REGS[m["reg"]]
            if stack:
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="alu_rsp_reg"))
                if dest == "rbp":
                    return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                                      is_read=True, writes_rbp=True))
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_read=True))
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            return fin(instr("Neutral"))

    # ---- group 3: F6 / F7 ------------------------------------------------

    if op in (0xF6, 0xF7):
        byte = op == 0xF6
        w = 1 if byte else size
        m = _modrm(c, rex)
        ext = m["reg"]
        if ext > 7:
            raise DecodeError("decode", "group-3 extension out of range")
        imm = None
        if ext in (0, 1):
            if byte:
                imm = c.u8()
            else:
                imm = c.s32() if rex.W else c.u32()
        if m["mod"] == 3:
            dest_i = m["rm"]
            dest = REGS[dest_i]
            if ext in (0, 1, 4, 5, 6, 7):
                return fin(instr("Neutral"))
            if byte:
                dk = _byte_reg_kind(dest_i, rex)
                if dk == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dk == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral"))
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            return fin(instr("Neutral"))
        stack = m["base"] in ("rsp", "rbp")
        if not stack:
            return fin(instr("Neutral"))
        if ext in (0, 1, 4, 5, 6, 7):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_read=True))
        return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_read=True, is_write=True))

    # ---- group 4/5: FE / FF ----------------------------------------------

    if op in (0xFE, 0xFF):
        byte = op == 0xFE
        w = 1 if byte else size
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
                return fin(instr("Neutral"))
            if m["base"] in ("rsp", "rbp"):
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=1,
                                  is_read=True, is_write=True))
            return fin(instr("Neutral"))
        # FF
        if ext in (0, 1, 2, 4, 6):
            if ext == 6:
                if is_mem:
                    raise DecodeError("unsupported_instr", "push r/m64 not in subset")
                return fin(instr("Push"))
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
                if dest == "rsp":
                    return fin(instr("NonConstRsp", form="alu_rsp_reg"))
                if dest == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral"))
            if m["base"] in ("rsp", "rbp"):
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                                  is_read=True, is_write=True))
            return fin(instr("Neutral"))
        if ext in (3, 5, 7):
            raise DecodeError("decode", f"FF extension /{ext} is invalid")
        raise DecodeError("decode", "bad FF extension")

    # ---- shifts C0/C1/D0-D3 ----------------------------------------------

    if op in (0xC0, 0xC1, 0xD0, 0xD1, 0xD2, 0xD3):
        byte = op in (0xC0, 0xD0, 0xD2)
        w = 1 if byte else size
        m = _modrm(c, rex)
        ext = m["reg"]
        if ext not in (4, 5, 6, 7):
            if ext in (0, 1, 2, 3):
                raise DecodeError("unsupported_instr", "rotate/shift by ext not in subset")
            raise DecodeError("decode", "shift extension out of range")
        if op in (0xC0, 0xC1):
            c.u8()
        if m["mod"] == 3:
            dest_i = m["rm"]
            dest = REGS[dest_i]
            if byte:
                dk = _byte_reg_kind(dest_i, rex)
                if dk == "rsp":
                    return fin(instr("NonConstRsp", form="partial_rsp"))
                if dk == "rbp":
                    return fin(instr("OtherRbpWrite"))
                return fin(instr("Neutral"))
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                              is_read=True, is_write=True))
        return fin(instr("Neutral"))

    # ---- movsxd 63 -------------------------------------------------------

    if op == 0x63:
        m = _modrm(c, rex)
        dest = REGS[m["reg"]]
        if m["mod"] == 3:
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            return fin(instr("Neutral"))
        if m["base"] in ("rsp", "rbp"):
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=4,
                                  is_read=True, writes_rbp=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=4, is_read=True))
        if dest == "rsp":
            return fin(instr("NonConstRsp", form="alu_rsp_reg"))
        if dest == "rbp":
            return fin(instr("OtherRbpWrite"))
        return fin(instr("Neutral"))

    # ---- everything else: invalid / not-in-subset ------------------------

    raise DecodeError("decode", f"opcode {op:#x} not decoded by subset")


def _two_byte(c: _Cur, pc: int, rex: _Rex, pos: int, fin, instr) -> Instr:
    op2 = c.u8()
    size = 8 if rex.W else 4
    if 0x80 <= op2 <= 0x8F:
        rel = c.s32()
        return fin(instr("Jcc", imm=rel))
    if op2 == 0x1F:
        m = _modrm(c, rex)
        if m["reg"] != 0:
            raise DecodeError("decode", "0F 1F extension not /0")
        return fin(instr("Neutral"))
    if op2 in (0xB6, 0xB7, 0xBE, 0xBF):
        w = 1 if op2 in (0xB6, 0xBE) else 2
        m = _modrm(c, rex)
        dest = REGS[m["reg"]]
        if m["mod"] == 3:
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="movzx_rsp"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            return fin(instr("Neutral"))
        stack = m["base"] in ("rsp", "rbp")
        if stack:
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="movzx_rsp"))
            if dest == "rbp":
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w,
                                  is_read=True, writes_rbp=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=w, is_read=True))
        if dest == "rsp":
            return fin(instr("NonConstRsp", form="movzx_rsp"))
        if dest == "rbp":
            return fin(instr("OtherRbpWrite"))
        return fin(instr("Neutral"))
    if op2 == 0xAF:
        m = _modrm(c, rex)
        dest = REGS[m["reg"]]
        if m["mod"] == 3:
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("OtherRbpWrite"))
            return fin(instr("Neutral"))
        stack = m["base"] in ("rsp", "rbp")
        if stack:
            if dest == "rsp":
                return fin(instr("NonConstRsp", form="alu_rsp_reg"))
            if dest == "rbp":
                return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=size,
                                  is_read=True, writes_rbp=True))
            return fin(instr("StackOp", base=m["base"], disp=m["disp"], width=size, is_read=True))
        if dest == "rsp":
            return fin(instr("NonConstRsp", form="alu_rsp_reg"))
        if dest == "rbp":
            return fin(instr("OtherRbpWrite"))
        return fin(instr("Neutral"))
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
