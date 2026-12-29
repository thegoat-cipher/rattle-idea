"""Adversarial round-9 regression suite (static ET_EXEC + SSE decoder).

Hand-built adversarial encodings and ELFs; deterministic, no external tools.
"""

from __future__ import annotations

import json
import os
import struct
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from elfbuild import build_elf, place_text, TEXT_VA, RODATA_VA
from fixtures import MAIN, G, hx
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import check
from certcheck.decode import DecodeError, decode_one
from certcheck.elf import (
    PF_R, PF_W, PF_X, PT_DYNAMIC, PT_GNU_RELRO, PT_INTERP, PT_LOAD,
    parse_elf,
)
from certcheck.errors import Reject
from certcheck.tooling import (
    JOB_FORMAT, discover_functions, emit_job, parse_job_bytes,
    verify_manifest_bytes,
)
from test_elf_exec_static import (
    BASE_VA, DATA_OFF, DATA_VA, RODATA_OFF, RODATA_VA as EXEC_RODATA_VA,
    SLOT_VA, TEXT_OFF, TEXT_VA as EXEC_TEXT_VA, build_exec_elf,
    build_positive_exec,
)

SHT_NULL = 0
SHT_PROGBITS = 1
SHT_SYMTAB = 2
SHT_STRTAB = 3
SHF_WRITE = 0x1
SHF_ALLOC = 0x2
SHF_EXECINSTR = 0x4
STT_FUNC = 2
STB_GLOBAL = 1
ET_EXEC = 2
EM_X86_64 = 62


def _shdr(name, typ, flags, addr, off, size, link=0, info=0, align=1, entsize=0):
    return struct.pack("<IIQQQQIIQQ", name, typ, flags, addr, off, size,
                       link, info, align, entsize)


def _patch_text_load(elf: bytes, *, filesz=None, memsz=None, entry=None,
                     flags=None, vaddr=None) -> bytes:
    """Patch the first PF_X PT_LOAD and/or e_entry of an ELF image."""
    b = bytearray(elf)
    if entry is not None:
        struct.pack_into("<Q", b, 24, entry)
    e_phoff = struct.unpack_from("<Q", b, 32)[0]
    e_phnum = struct.unpack_from("<H", b, 56)[0]
    for i in range(e_phnum):
        off = e_phoff + i * 56
        pt, fl, po, pv, pp, pf, pm, pa = struct.unpack_from("<IIQQQQQQ", b, off)
        if pt == PT_LOAD and (fl & PF_X):
            if filesz is not None:
                struct.pack_into("<Q", b, off + 32, filesz)
            if memsz is not None:
                struct.pack_into("<Q", b, off + 40, memsz)
            if flags is not None:
                struct.pack_into("<I", b, off + 4, flags)
            if vaddr is not None:
                struct.pack_into("<Q", b, off + 16, vaddr)
                struct.pack_into("<Q", b, off + 24, vaddr)
            break
    return bytes(b)


def _add_symtab_sections(elf: bytes, *, text_va: int, text_off: int,
                         text_len: int, funcs, bad_symbol=None) -> bytes:
    """Append .text/.symtab/.strtab/.shstrtab sections to a no-sections ELF."""
    names = [b"", b".text", b".symtab", b".strtab", b".shstrtab"]
    shstr = bytearray()
    name_off = {}
    for n in names:
        name_off[n] = len(shstr)
        shstr += n + b"\x00"
    strtab = bytearray(b"\x00")
    sym_off = {}
    for nm, _va, _sz in funcs:
        sym_off[nm] = len(strtab)
        strtab += nm.encode() + b"\x00"

    # section indices: 0 null, 1 .text, 2 .symtab, 3 .strtab, 4 .shstrtab
    syms = bytearray()
    syms += b"\x00" * 24                       # STN_UNDEF local symbol
    for nm, va, sz in funcs:
        shndx = 1
        if bad_symbol == "out_of_section":
            va = text_va + text_len + 0x10
        elif bad_symbol == "data_section":
            shndx = 5
        st_info = (STB_GLOBAL << 4) | STT_FUNC
        syms += struct.pack("<IBBHQQ", sym_off[nm], st_info, 0, shndx, va, sz)

    b = bytearray(elf)
    shstr_off = len(b)
    b += shstr
    while len(b) % 8:
        b += b"\x00"
    symtab_off = len(b)
    b += syms
    strtab_off = len(b)
    b += strtab
    while len(b) % 8:
        b += b"\x00"
    shoff = len(b)
    shdrs = [
        _shdr(0, SHT_NULL, 0, 0, 0, 0),
        _shdr(name_off[b".text"], SHT_PROGBITS, SHF_ALLOC | SHF_EXECINSTR,
              text_va, text_off, text_len, 0, 0, 16, 0),
        _shdr(name_off[b".symtab"], SHT_SYMTAB, 0, 0, symtab_off, len(syms),
              3, 1, 8, 24),
        _shdr(name_off[b".strtab"], SHT_STRTAB, 0, 0, strtab_off, len(strtab),
              0, 0, 1, 0),
        _shdr(name_off[b".shstrtab"], SHT_STRTAB, 0, 0, shstr_off, len(shstr),
              0, 0, 1, 0),
    ]
    if bad_symbol == "data_section":
        # a non-executable PROGBITS section at DATA_VA for the symbol to point at
        data_sec = _shdr(name_off[b".shstrtab"], SHT_PROGBITS, SHF_ALLOC,
                         DATA_VA, DATA_OFF, 0x10, 0, 0, 8, 0)
        shdrs.append(data_sec)
    for sh in shdrs:
        b += sh
    struct.pack_into("<Q", b, 40, shoff)
    struct.pack_into("<H", b, 60, len(shdrs))
    struct.pack_into("<H", b, 62, 4)
    return bytes(b)


def _single_elf(body: bytes, *, rodata: bytes = b"", funcs=None, span: int = 0x200):
    fl = funcs if funcs is not None else [(MAIN, body)]
    text = place_text(span, fl)
    elf = build_elf(text=text, rodata=rodata)
    specs = [FuncSpec(i, va, len(bb)) for i, (va, bb) in enumerate(fl)]
    return elf, specs


class Base(unittest.TestCase):
    def assertRejectCode(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def dec(self, b: bytes):
        return decode_one(b, 0, 0x1000)

    def assertDecodeError(self, b: bytes, codes=("unsupported_instr", "decode", "unsupported_operand", "decode_overrun")):
        with self.assertRaises(DecodeError, msg=b.hex()) as cm:
            decode_one(b, 0, 0x1000)
        self.assertIn(cm.exception.code, codes, b.hex())

    def assertParseReject(self, elf: bytes, code: str, msg=""):
        with self.assertRaises(Reject, msg=msg) as cm:
            parse_elf(elf)
        self.assertEqual(cm.exception.code, code, f"{cm.exception.detail} {msg}")


# ---- adversarial SSE decoder forms -----------------------------------------

ROUND9_OPS = (0x58, 0x59, 0x5C, 0x5E, 0x51, 0x5A,
              0x54, 0x55, 0x56, 0x57, 0xDB, 0xDF, 0xEB, 0xEF,
              0x2E, 0x2F, 0x2C, 0x2D)
VALID_PREFIX = [b"", b"\x66", b"\xf2", b"\xf3", b"\x48", b"\x66\x48",
                b"\xf2\x48", b"\xf3\x48"]


class TestRound9PrefixAndTruncation(Base):
    def test_all_truncations_are_decode_errors(self):
        for op in ROUND9_OPS:
            for pre in VALID_PREFIX:
                full = pre + bytes([0x0F, op]) + hx("442410")
                for cut in range(len(full)):
                    self.assertDecodeError(full[:cut])

    def test_bad_prefix_combinations_rejected(self):
        # LOCK with every new opcode/prefix form
        for op in ROUND9_OPS:
            for pre in (b"\xf0", b"\xf0\x66", b"\x66\xf0"):
                self.assertDecodeError(pre + bytes([0x0F, op]) + b"\xc1")
        # 66 with F2/F3 on packed/logical/converts
        for op in (0x58, 0x59, 0x5C, 0x5E, 0x51, 0x5A, 0x54, 0x55, 0x56,
                   0x57, 0xDB, 0xDF, 0xEB, 0xEF, 0x2E, 0x2F, 0x2C, 0x2D):
            for pre in (b"\x66\xf2", b"\xf2\x66", b"\x66\xf3", b"\xf3\x66"):
                self.assertDecodeError(pre + bytes([0x0F, op]) + b"\xc1")
        # legacy prefix after REX and duplicate legacy prefixes
        for h in ("48660f58c1", "48f20f58c1", "48f30f58c1", "66660f58c1",
                  "f2f20f58c1", "f3f30f58c1", "f0f00f57c1", "66480f66c1"):
            self.assertDecodeError(bytes.fromhex(h))
        # REX after 66 is valid and decodes
        self.assertEqual(self.dec(bytes.fromhex("66480f58c1")).cls, "Neutral")

    def test_mmx_and_unprefixed_legacy_rejections(self):
        for op in (0xDB, 0xDF, 0xEB, 0xEF):
            self.assertDecodeError(bytes([0x0F, op, 0xC1]), ("unsupported_instr",))
        for h in ("0f2cc1", "0f2dc1", "660f2cc1", "660f2dc1",
                  "f20f2ec1", "f30f2fc1", "0fdbc1", "0fefc1"):
            self.assertDecodeError(bytes.fromhex(h), ("unsupported_instr",))

    def test_5a_and_arithmetic_width_matrix(self):
        expected = {
            (0x58, b""): 16, (0x58, b"\x66"): 16, (0x58, b"\xf2"): 8, (0x58, b"\xf3"): 4,
            (0x59, b""): 16, (0x59, b"\x66"): 16, (0x59, b"\xf2"): 8, (0x59, b"\xf2"): 8,
            (0x5A, b""): 8, (0x5A, b"\x66"): 16, (0x5A, b"\xf2"): 8, (0x5A, b"\xf3"): 4,
            (0x51, b""): 16, (0x51, b"\x66"): 16, (0x51, b"\xf2"): 8, (0x51, b"\xf3"): 4,
            (0x2E, b""): 4, (0x2E, b"\x66"): 8, (0x2F, b""): 4, (0x2F, b"\x66"): 8,
            (0x2C, b"\xf2"): 8, (0x2C, b"\xf3"): 4, (0x2D, b"\xf2"): 8, (0x2D, b"\xf3"): 4,
        }
        for (op, pre), w in expected.items():
            ins = self.dec(pre + bytes([0x0F, op]) + hx("442410"))
            self.assertEqual((ins.cls, ins.base, ins.disp, ins.width,
                              ins.is_read, ins.is_write),
                             ("StackOp", "rsp", 0x10, w, True, False),
                             f"{pre.hex()} 0F {op:02x}")

    def test_modrm_corners_and_metadata(self):
        # stack base + index rejected for valid new memory forms
        cases = []
        for op in (0x58, 0x59, 0x5A, 0x51):
            for pre in (b"", b"\x66", b"\xf2", b"\xf3"):
                cases.append(pre + bytes([0x0F, op]))
        for op in (0x54, 0x55, 0x56, 0x57):
            for pre in (b"", b"\x66"):
                cases.append(pre + bytes([0x0F, op]))
        for op in (0xDB, 0xDF, 0xEB, 0xEF):
            cases.append(b"\x66" + bytes([0x0F, op]))
        for op in (0x2E, 0x2F):
            for pre in (b"", b"\x66"):
                cases.append(pre + bytes([0x0F, op]))
        for op in (0x2C, 0x2D):
            for pre in (b"\xf2", b"\xf3"):
                cases.append(pre + bytes([0x0F, op]))
        for head in cases:
            self.assertDecodeError(head + hx("0c14"), ("unsupported_operand",))
        # REX.B / REX.X / REX.R extensions on memory and register forms
        ins = self.dec(hx("664f0f580c14"))   # [r12+r10*1] indexed, stack-index rejected? base r12
        self.assertEqual((ins.base_reg, ins.sib_base_reg, ins.index_reg, ins.scale),
                         (None, "r12", "r10", 1))
        # abs SIB and RIP-relative metadata retained
        absm = self.dec(hx("660fef042500200000"))
        self.assertEqual((absm.cls, absm.mem_kind, absm.disp, absm.width,
                          absm.is_read, absm.is_write),
                         ("Neutral", "abs", 0x2000, 16, True, False))
        rip = self.dec(hx("f2480f2d0510000000"))
        self.assertEqual((rip.cls, rip.mem_kind, rip.rip_disp, rip.disp,
                          rip.width, rip.is_read, rip.is_write, rip.dest_reg),
                         ("Neutral", "mem_rip", 0x10, 0x10, 8, True, False, "rax"))
        # indexed no-base form: [r10*4+0x40] carries index metadata, not base_reg
        idx = self.dec(hx("66420fdb149540000000"))
        self.assertEqual((idx.base_reg, idx.sib_base_reg, idx.index_reg, idx.scale,
                          idx.disp, idx.width, idx.is_read),
                         (None, None, "r10", 4, 0x40, 16, True))

    def test_cvtsi_destination_classes_and_rex_r(self):
        # F2 44 0F 2D C0 -> cvtsd2si r8d, xmm0 (REX.R dest)
        i = self.dec(hx("f2440f2dc0"))
        self.assertEqual((i.cls, i.dest_reg), ("Neutral", "r8"))
        i64 = self.dec(hx("f24c0f2dc0"))
        self.assertEqual((i64.cls, i64.dest_reg), ("Neutral", "r8"))
        # rsp/rbp destinations keep their classes on register and stack memory
        self.assertEqual(self.dec(hx("f20f2de0")).cls, "NonConstRsp")
        self.assertEqual(self.dec(hx("f20f2de8")).cls, "OtherRbpWrite")
        sm = self.dec(hx("f20f2d642410"))
        self.assertEqual((sm.cls, sm.base, sm.disp, sm.width, sm.is_read),
                         ("NonConstRsp", "rsp", 0x10, 8, True))
        mm = self.dec(hx("f30f2d6c2410"))
        self.assertEqual((mm.cls, mm.base, mm.disp, mm.width, mm.is_read),
                         ("OtherRbpWrite", "rsp", 0x10, 4, True))
        # memory forms never report is_write
        for h in ("f20f2d20", "f30f2d20", "f20f2c20", "f30f2c20",
                  "f20f2d4424f0", "f30f2d4424f0"):
            self.assertFalse(self.dec(bytes.fromhex(h)).is_write, h)


# ---- round-9 pointer provenance soundness regressions ----------------------

def _rip_body(op_bytes: bytes, main: int, slot: int) -> bytes:
    # op_bytes = prefix through ModRM rip form (opcode + modrm 05), no disp yet
    return op_bytes + struct.pack("<i", slot - (main + len(op_bytes) + 4)) + b"\xff\xe0"


class TestRound9ProvenanceSoundness(Base):
    def test_cvtsi_rip_load_is_not_raw_pointer_provenance(self):
        # F2 48 0F 2D 05 disp32 (cvtsd2si rax, [rip+slot]); jmp rax
        body = _rip_body(hx("f2480f2d05"), MAIN, RODATA_VA)
        elf, specs = _single_elf(body, rodata=struct.pack("<Q", G),
                                 funcs=[(MAIN, body), (G, b"\xc3")], span=0x400)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, "unsupported_indirect")
        self.assertEqual(cm.exception.at, (0, MAIN + 9))

    def test_cvtssi_and_truncating_rip_loads_not_provenance(self):
        for opbytes in (
            hx("f3480f2d05"),        # cvtss2si rax,[rip] (F3 0F 2D, REX.W)
            hx("f2480f2c05"),        # cvttsd2si rax,[rip] (existing F2 0F 2C)
            hx("f30f2d05"),          # cvtss2si eax,[rip]
        ):
            body = _rip_body(opbytes, MAIN, RODATA_VA) + b"\xff\xe0"
            elf, specs = _single_elf(
                body, rodata=struct.pack("<Q", G),
                funcs=[(MAIN, body), (G, b"\xc3")], span=0x400)
            with self.assertRaises(AnalyzerFailure, msg=opbytes.hex()) as cm:
                analyze(elf, specs, 0)
            self.assertEqual(cm.exception.cls, "unsupported_indirect", opbytes.hex())

    def test_stale_pointer_provenance_killed_by_cvtsi_dest(self):
        # mov rax,[rip+slot] (raw pointer load) then cvtsd2si rax,xmm0 kills rax
        mov = hx("488b05") + struct.pack("<i", RODATA_VA - (MAIN + 7))
        kill = hx("f2480f2dc0")    # cvtsd2si rax, xmm0
        body = mov + kill + b"\xff\xe0"
        elf, specs = _single_elf(body, rodata=struct.pack("<Q", G),
                                 funcs=[(MAIN, body), (G, b"\xc3")], span=0x400)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, specs, 0)
        self.assertEqual(cm.exception.cls, "unsupported_indirect")
        self.assertEqual(cm.exception.at, (0, MAIN + len(mov) + len(kill)))

    def test_plain_mov_rip_load_provenance_still_works(self):
        mov = hx("488b05") + struct.pack("<i", RODATA_VA - (MAIN + 7))
        body = mov + b"\xff\xe0"
        elf, specs = _single_elf(body, rodata=struct.pack("<Q", G),
                                 funcs=[(MAIN, body), (G, b"\xc3")], span=0x400)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].pcs[-1].targets, [1])
        v = check(elf, cb, "claim")
        self.assertTrue(v.accepted, f"{v.code}: {v.detail}")

    def test_exec_cvtsi_exploit_rejected(self):
        # ET_EXEC variant: absolute link-time vaddrs + raw RELRO slot.
        text_va = EXEC_TEXT_VA
        g_va = text_va + 0x100
        body = _rip_body(hx("f2480f2d05"), text_va, EXEC_RODATA_VA)
        text = bytearray(0x200)
        text[0:len(body)] = body
        text[0x100:0x101] = b"\xc3"
        elf = build_exec_elf(text=bytes(text), text_va=text_va, slot=g_va,
                             relro=False, include_sections=False)
        with self.assertRaises(AnalyzerFailure) as cm:
            analyze(elf, [FuncSpec(0, text_va, len(body)),
                          FuncSpec(1, g_va, 1)], 0)
        self.assertEqual(cm.exception.cls, "unsupported_indirect")


# ---- adversarial static ET_EXEC policy -------------------------------------

class TestRound9ExecAdversarial(Base):
    def _text(self):
        return build_positive_exec()[0][TEXT_OFF:TEXT_OFF + 0x1000]

    def test_entry_boundaries_and_bss_entry(self):
        text = self._text()
        # last file byte of the exec PT_LOAD is accepted by the parser policy
        e_last = build_exec_elf(text=text, entry=EXEC_TEXT_VA + 0xFFF,
                                slot=EXEC_TEXT_VA + 6, include_sections=False)
        parse_elf(e_last)
        # one past filesz (BSS / segment end) is rejected
        for ent in (EXEC_TEXT_VA + 0x1000, EXEC_TEXT_VA + 0x1001):
            self.assertParseReject(
                build_exec_elf(text=text, entry=ent, slot=EXEC_TEXT_VA + 6,
                               include_sections=False),
                "elf_header", hex(ent))
        # entry inside executable BSS (memsz > filesz) is rejected
        base = build_exec_elf(text=text, slot=EXEC_TEXT_VA + 6,
                              include_sections=False)
        patched = _patch_text_load(base, filesz=0x100, memsz=0x1000,
                                   entry=EXEC_TEXT_VA + 0x800)
        self.assertParseReject(patched, "elf_header", "exec bss entry")
        # non-exec / header entry and zero entry
        for ent in (BASE_VA, DATA_VA, EXEC_RODATA_VA, 0):
            self.assertParseReject(
                build_exec_elf(text=text, entry=ent, slot=EXEC_TEXT_VA + 6,
                               include_sections=False),
                "elf_header", hex(ent))

    def test_dynamic_interp_and_machine_policy(self):
        text = self._text()
        self.assertParseReject(
            build_exec_elf(text=text, slot=EXEC_TEXT_VA + 6, interp=True),
            "interp")
        for entries in (
            [(0x7, 0x402000), (0x8, 24), (0x9, 24), (0, 0)],  # PT_DYNAMIC RELA
            [(0, 0)],
            [(1, 1), (0, 0)],
        ):
            e = build_exec_elf(text=text, slot=EXEC_TEXT_VA + 6,
                               dynamic_entries=entries)
            self.assertParseReject(e, "elf_header", str(entries))
        for machine in (3, 183, 0):
            self.assertParseReject(
                build_exec_elf(text=text, slot=EXEC_TEXT_VA + 6, machine=machine),
                "elf_header", f"machine {machine}")

    def test_writable_exec_and_alignment_overlap(self):
        text = self._text()
        self.assertParseReject(
            build_exec_elf(text=text, slot=EXEC_TEXT_VA + 6,
                           text_flags=PF_R | PF_W | PF_X, include_sections=False),
            "writable_text")
        # executable PT_LOAD aligned differently from file offset (0x1001 vs 0x1000)
        self.assertParseReject(
            build_exec_elf(text=text, slot=EXEC_TEXT_VA + 6, text_off=0x1001,
                           include_sections=False),
            "elf_bounds")
        # overlapping load at page granularity (different flags)
        ov = (PT_LOAD, PF_R | PF_W, 0x1200, 0x401200, 0x10, 0x10, 0x1000)
        self.assertParseReject(
            build_exec_elf(text=text, slot=EXEC_TEXT_VA + 6,
                           extra_loads=[ov], include_sections=False),
            "elf_bounds")
        # duplicate exec mapping overlapping exactly page-wise
        ov2 = (PT_LOAD, PF_R | PF_X, 0x1000, 0x401000, 0x100, 0x100, 0x1000)
        self.assertParseReject(
            build_exec_elf(text=text, slot=EXEC_TEXT_VA + 6,
                           extra_loads=[ov2], include_sections=False),
            "elf_bounds")

    def test_alternate_base_absolute_relro_jump_table(self):
        text_va = 0x601000
        slot_va = DATA_VA
        body = hx("ff25") + struct.pack("<i", slot_va - (text_va + 6)) + hx("90c3")
        text = bytearray(0x1000)
        text[0:len(body)] = body
        elf = build_exec_elf(text=bytes(text), text_va=text_va,
                             slot=text_va + 6, include_sections=True)
        img = parse_elf(elf)
        self.assertEqual(img.pointer_slot(slot_va), text_va + 6)
        cert, cb = analyze(elf, [FuncSpec(0, text_va, len(body))], 0)
        self.assertEqual(cert.functions[0].pcs[0].targets, [0])
        v = check(elf, cb, "claim")
        self.assertTrue(v.accepted, f"{v.code}: {v.detail}")

    def test_exec_relro_requires_section_and_relro(self):
        elf = build_exec_elf(text=self._text(), slot=EXEC_TEXT_VA + 6,
                             relro=False, include_sections=True)
        img = parse_elf(elf)
        self.assertIsNone(img.pointer_slot(SLOT_VA))

    def test_exec_symbol_discovery_and_job_emit(self):
        main_body = hx("4889f8c3")  # mov rax,rdi; ret
        g_body = hx("c3")
        text = bytearray(0x200)
        text[0:len(main_body)] = main_body
        text[0x100:0x101] = g_body
        base = build_exec_elf(text=bytes(text), text_va=EXEC_TEXT_VA,
                              slot=0x401006, include_sections=False)
        elf = _add_symtab_sections(base, text_va=EXEC_TEXT_VA,
                                   text_off=TEXT_OFF, text_len=0x200,
                                   funcs=[("main", EXEC_TEXT_VA, len(main_body)),
                                          ("g", EXEC_TEXT_VA + 0x100, 1)])
        specs, names = discover_functions(elf, "auto")
        self.assertEqual([(s.mir_id, s.entry, s.size) for s in specs],
                         [(0, EXEC_TEXT_VA, len(main_body)),
                          (1, EXEC_TEXT_VA + 0x100, 1)])
        self.assertEqual(names, {0: "main", 1: "g"})
        job_obj = {
            "format": JOB_FORMAT, "elf": "exec-sym.elf", "root_id": 0,
            "symbols": {"source": "auto"}, "policy": "claim",
        }
        job = parse_job_bytes(json.dumps(job_obj).encode())
        r = emit_job(job, elf)
        self.assertEqual(r.status, "verified", r.failure)
        self.assertEqual(verify_manifest_bytes(r.manifest_bytes, elf,
                                               r.cert_bytes), [])

    def test_exec_symbol_discovery_rejects_out_of_section_symbols(self):
        text = bytearray(0x200)
        text[0:4] = hx("4889f8c3")
        base = build_exec_elf(text=bytes(text), text_va=EXEC_TEXT_VA,
                              slot=0x401006, include_sections=False)
        bad = _add_symtab_sections(base, text_va=EXEC_TEXT_VA,
                                   text_off=TEXT_OFF, text_len=0x200,
                                   funcs=[("main", EXEC_TEXT_VA, 4)],
                                   bad_symbol="out_of_section")
        with self.assertRaises(Reject) as cm:
            discover_functions(bad, "auto")
        self.assertEqual(cm.exception.code, "elf_bounds")
        # symbol pointing into a non-executable PROGBITS section
        bad2 = _add_symtab_sections(base, text_va=EXEC_TEXT_VA,
                                    text_off=TEXT_OFF, text_len=0x200,
                                    funcs=[("main", EXEC_TEXT_VA, 4)],
                                    bad_symbol="data_section")
        with self.assertRaises(Reject) as cm:
            discover_functions(bad2, "auto")
        self.assertEqual(cm.exception.code, "elf_bounds")
        self.assertIn("not in an executable", cm.exception.detail)


if __name__ == "__main__":
    unittest.main()
