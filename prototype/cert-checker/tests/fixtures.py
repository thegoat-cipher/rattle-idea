"""Fixture builders for the certcheck test suite (synthetic ELFs + certificates)."""

from __future__ import annotations

import struct
from dataclasses import replace
from typing import Dict, List, Optional, Sequence, Tuple

from certcheck.analyzer import FuncSpec, analyze, _default_budget
from certcheck.canonical import (
    Analyzer, Budget, DynEntry, FuncCert, Image, PcEntry, ProbeWitness, Root,
    StackCert, FORMAT_V1, serialize_cert,
)
from certcheck.elf import parse_elf
from certcheck.checker import RESERVE

from elfbuild import (
    build_elf, place_text, rela, TEXT_VA, RODATA_VA, DYN_VA,
    DT_RELA, DT_RELASZ, DT_RELAENT, DT_NEEDED, DT_INIT_ARRAY, DT_INIT_ARRAYSZ,
    DT_TEXTREL, R_X86_64_RELATIVE, R_X86_64_IRELATIVE,
)

MAIN = 0x401000
F = 0x401100
G = 0x401200
G2 = 0x401300
F44 = 0x401400
PTR_SLOT = 0x402000
RELA_VA = 0x402100
RODATA_LEN = 0x118


def hx(s: str) -> bytes:
    return bytes.fromhex(s.replace(" ", ""))


def rel32(from_pc: int, next_pc: int, target: int) -> bytes:
    return struct.pack("<i", target - next_pc)


# --------------------------------------------------------------------------- base fixture

def base_main_bytes() -> bytes:
    call_pc = MAIN + 13
    return (hx("55") + hx("4889e5") + hx("4883ec10") + hx("48897c2400")
            + hx("e8") + rel32(call_pc, call_pc + 5, F)
            + hx("4883c410") + hx("5d") + hx("c3"))


def base_f_bytes() -> bytes:
    # 38-byte section 1.7 worked example (slot displacement adjusted to 0x402000)
    return (hx("55") + hx("4889e5") + hx("4883ec20") + hx("48897c2410")
            + hx("488d0500000000") + hx("4889c7") + hx("488b05e20e0000")
            + hx("ffd0") + hx("4883c420") + hx("5d") + hx("c3"))


def base_rodata(rela_type: int = R_X86_64_RELATIVE, slot_value: int = G,
                extra: bytes = b"") -> bytes:
    buf = bytearray(RODATA_LEN)
    buf[0x100:0x118] = rela(PTR_SLOT, rela_type, slot_value)
    if extra:
        buf[0:len(extra)] = extra
    return bytes(buf)


def base_dynamic(extra: Sequence[Tuple[int, int]] = ()) -> List[Tuple[int, int]]:
    d = [(DT_RELA, RELA_VA), (DT_RELASZ, 24), (DT_RELAENT, 24)]
    d.extend(extra)
    return d


def build_base5_elf(rela_type: int = R_X86_64_RELATIVE, slot_value: int = G,
                    dynamic_extra: Sequence[Tuple[int, int]] = (),
                    text_flags: int = 5, rodata: Optional[bytes] = None,
                    dynamic: Optional[Sequence[Tuple[int, int]]] = None,
                    **kw) -> bytes:
    """Five-function fixture: main(0), f(1), g(2), f44(3)."""
    f44 = (hx("55") + hx("4883ec20") + hx("488b442404")
           + hx("4883c420") + hx("5d") + hx("c3"))
    text = place_text(0x500, [(MAIN, base_main_bytes()), (F, base_f_bytes()),
                              (G, hx("c3")), (F44, f44)])
    if rodata is None:
        rodata = base_rodata(rela_type=rela_type, slot_value=slot_value)
    if dynamic is None:
        dynamic = base_dynamic(dynamic_extra)
    return build_elf(text=text, rodata=rodata, dynamic=dynamic, text_flags=text_flags, **kw)


def base5_specs(include_alias: bool = False) -> List[FuncSpec]:
    specs = [FuncSpec(0, MAIN, 24), FuncSpec(1, F, 38), FuncSpec(2, G, 1), FuncSpec(3, F44, 16)]
    if include_alias:
        specs.append(FuncSpec(4, G, 1))
    return specs


def base5_elf_and_specs(include_alias: bool = False):
    return build_base5_elf(), base5_specs(include_alias)


def base_cert_and_elf(include_alias: bool = False):
    """Analyze the base ELF and return (elf_bytes, cert, cert_bytes)."""
    elf, specs = base5_elf_and_specs(include_alias=include_alias)
    hints = {}
    if include_alias:
        hints = {0x40111E: [2, 4]}
    cert, cb = analyze(elf, specs, 0, hints=hints)
    return elf, cert, cb


# --------------------------------------------------------------------------- manual certificate

def make_cert_bytes(elf_bytes: bytes, funcs: List[dict], root_id: int = 0,
                    root_entry: int = MAIN, budget: Optional[Budget] = None,
                    analyzer_name: str = "manual") -> bytes:
    """Hand-build a canonical certificate from dicts."""
    elf = parse_elf(elf_bytes)
    if budget is None:
        budget = _default_budget()
    out_funcs = []
    for fd in funcs:
        pcs = []
        for pd in fd.get("pcs", []):
            if isinstance(pd, dict):
                pcs.append(PcEntry(**pd))
            else:
                pc, lo, hi = pd[0], pd[1], pd[2]
                d = {"pc": pc, "lo": lo, "hi": hi}
                if len(pd) >= 4 and pd[3] is not None:
                    d["rbp_lo"], d["rbp_hi"] = pd[3]
                if len(pd) >= 5 and pd[4] is not None:
                    d["targets"] = list(pd[4])
                pcs.append(PcEntry(**d))
        probes = [ProbeWitness(drop_pc=w["drop_pc"], touch_pcs=list(w["touch_pcs"]), ks=list(w["ks"]))
                  for w in fd.get("probes", [])]
        dyn = [DynEntry(pc=e["pc"], kind=e["kind"], max_delta=e["max_delta"],
                        witness=e["witness"], source=e.get("source")) for e in fd.get("dynamic", [])]
        out_funcs.append(FuncCert(mir_id=fd["mir_id"], entry=fd["entry"], size=fd["size"],
                                  frame_bound=fd["frame_bound"], pcs=pcs, probes=probes, dynamic=dyn))
    cert = StackCert(
        format=FORMAT_V1,
        image=Image(sha256=__import__("hashlib").sha256(elf_bytes).hexdigest(), size=len(elf_bytes)),
        root=Root(mir_id=root_id, entry=root_entry),
        budget=budget,
        functions=out_funcs,
        analyzer=Analyzer(name=analyzer_name, version="0.1.0", sha256="0" * 64),
    )
    return serialize_cert(cert)


def rebind(cert: StackCert, elf_bytes: bytes) -> bytes:
    """Update image sha256/size to another ELF and return canonical bytes."""
    import hashlib
    c = replace(cert, image=Image(sha256=hashlib.sha256(elf_bytes).hexdigest(), size=len(elf_bytes)))
    return serialize_cert(c)


def cert_with_byte_rebind(cert_bytes: bytes, elf_bytes: bytes) -> bytes:
    """Parse a canonical certificate, replace its image binding, re-serialize."""
    import hashlib
    from certcheck.canonical import parse_cert
    cert = parse_cert(cert_bytes)
    return rebind(cert, elf_bytes)


# --------------------------------------------------------------------------- explicit probe fixtures

def p_one_touch_elf():
    """touch at depth 4096 then sub rsp,4096; add rsp,4096; ret (size 23)."""
    body = hx("4889bc2400f0ffff") + hx("4881ec00100000") + hx("4881c400100000") + hx("c3")
    elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


def p_two_touch_elf():
    """touch at 2048, touch at 4096, sub rsp,4096, add rsp,4096, ret (size 31)."""
    body = (hx("4889bc2400f8ffff") + hx("4889bc2400f0ffff")
            + hx("4881ec00100000") + hx("4881c400100000") + hx("c3"))
    elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


def p_plain_drop_elf():
    """sub rsp,4096; add rsp,4096; ret (size 15, no probe touches)."""
    body = hx("4881ec00100000") + hx("4881c400100000") + hx("c3")
    elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


def p_jmp_to_touch_elf():
    """pc0 jmp +2 -> touch at pc4; nops at pc2,3; touch; drop; restore; ret (size 27)."""
    body = (hx("eb02") + hx("90") + hx("90") + hx("4889bc2400f0ffff")
            + hx("4881ec00100000") + hx("4881c400100000") + hx("c3"))
    elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


# --------------------------------------------------------------------------- make-room fixture

def make_room_elf():
    """lea rsp,[rsp-0x2000]; cmp rsp,r15; jb trap(outside); add rsp,0x2000; ret."""
    body = bytes.fromhex(
        "488da42400e0ffff"   # lea rsp,[rsp-0x2000]   pc0  len 8
        "4c39fc"             # cmp rsp,r15            pc8  len 3
        "7210"               # jb +0x10 -> 0x40101d   pc11 len 2
        "4881c400200000"     # add rsp,0x2000         pc13 len 7
        "c3"                 # ret                    pc20 len 1
    )
    elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


# --------------------------------------------------------------------------- other fixtures

def push_ret_elf():
    body = hx("55 c3")
    elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, 2)]


def misaligned_call_elf():
    body = (hx("4883ec20") + hx("e8") + rel32(MAIN + 4, MAIN + 9, 0x401100)
            + hx("4883c420") + hx("c3"))
    text = place_text(0x200, [(MAIN, body), (0x401100, hx("c3"))])
    elf = build_elf(text=text, rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body)), FuncSpec(1, 0x401100, 1)]


def redzone_with_call_elf():
    body = (hx("55") + hx("48894424f0") + hx("e8") + rel32(MAIN + 6, MAIN + 11, 0x401100)
            + hx("5d c3"))
    text = place_text(0x200, [(MAIN, body), (0x401100, hx("c3"))])
    elf = build_elf(text=text, rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body)), FuncSpec(1, 0x401100, 1)]


def redzone_no_call_elf():
    body = hx("55") + hx("48894424f0") + hx("5d c3")
    elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


def fp_unknown_elf():
    body = hx("55") + hx("4889e5") + hx("5d") + hx("488b4510") + hx("c3")
    elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


def dynamic_site_elf(word_value: int = 2048, instr: Optional[bytes] = None):
    """mov rsp,[rip+0x402000]; jmp self (EB FE)."""
    if instr is None:
        instr = hx("488b25f90f0000")  # mov rsp,[rip+0xff9] -> 0x401000+7+0xff9 = 0x402000
    body = instr + hx("ebfe")
    rodata = bytearray(16)
    rodata[0:8] = struct.pack("<Q", word_value)
    elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=bytes(rodata))
    return elf, [FuncSpec(0, MAIN, len(body))]


def sub_rsp_reg_elf():
    body = hx("4829c4") + hx("c3")   # sub rsp,rax; ret
    elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


def access_above_entry_elf():
    body = hx("48897c2408") + hx("c3")  # mov [rsp+8],rdi; ret
    elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


def memcall_elf():
    """h (mir 1? -> id 0): push rbp; call [rip+slot]; pop rbp; ret ; g (id 1) ret ; g2 (id 2) ret."""
    hbody = (hx("55") + hx("ff15") + rel32(MAIN + 1, MAIN + 7, PTR_SLOT)
             + hx("5d c3"))
    text = place_text(0x400, [(MAIN, hbody), (G, hx("c3")), (G2, hx("c3"))])
    rodata = bytearray(RODATA_LEN)
    rodata[0x100:0x118] = rela(PTR_SLOT, R_X86_64_RELATIVE, G)
    elf = build_elf(text=text, rodata=bytes(rodata),
                    dynamic=[(DT_RELA, RELA_VA), (DT_RELASZ, 24), (DT_RELAENT, 24)])
    specs = [FuncSpec(0, MAIN, len(hbody)), FuncSpec(1, G, 1), FuncSpec(2, G2, 1)]
    return elf, specs


def opt_main_variant_elf():
    """-O3-like frame-pointer-less main: sub rsp,0x18; mov [rsp+8],rdi; call f; add rsp,0x18; ret."""
    call_pc = MAIN + 9
    body = (hx("4883ec18") + hx("48897c2408") + hx("e8") + rel32(call_pc, call_pc + 5, F)
            + hx("4883c418") + hx("c3"))
    text = place_text(0x400, [(MAIN, body), (F, base_f_bytes()), (G, hx("c3"))])
    elf = build_elf(text=text, rodata=base_rodata(), dynamic=base_dynamic())
    return elf, [FuncSpec(0, MAIN, len(body)), FuncSpec(1, F, 38), FuncSpec(2, G, 1)]


def f_with_leading_nop_elf():
    """Base fixture with a nop inserted at f's entry (shifts f body +1, size 39)."""
    fbody = (hx("90") + hx("55") + hx("4889e5") + hx("4883ec20") + hx("48897c2410")
             + hx("488d0500000000") + hx("4889c7")
             + hx("488b05e10e0000")      # at 0x401118 next 0x40111f + 0xee1 = 0x402000
             + hx("ffd0") + hx("4883c420") + hx("5d") + hx("c3"))
    assert len(fbody) == 39
    text = place_text(0x400, [(MAIN, base_main_bytes()), (F, fbody), (G, hx("c3"))])
    elf = build_elf(text=text, rodata=base_rodata(), dynamic=base_dynamic())
    return elf, [FuncSpec(0, MAIN, 24), FuncSpec(1, F, 39), FuncSpec(2, G, 1)]


def simple_one_func_elf(body: bytes, span: int = 0x100, rodata: bytes = b"\x00" * 16):
    elf = build_elf(text=place_text(span, [(MAIN, body)]), rodata=rodata)
    return elf, [FuncSpec(0, MAIN, len(body))]
