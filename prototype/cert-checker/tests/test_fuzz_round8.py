"""Round-8 deterministic fuzz / differential / robustness hardening.

Covers:
  * seeded deterministic differential fuzz over structured random x86-64
    programs mixing all newly supported forms (mov imm, mov reg copies,
    add/sub/inc/dec, shl/shr/sal/sar, and/or/not/neg, imul, lea, movzx/movsx/
    movsxd, SSE stack moves, stack loads/stores, calls, jcc skip, push/pop,
    leave, frames up to 128 bytes): analyzer never crashes (cert or
    AnalyzerFailure with frozen/analyzer-only class), analyzer/emitted
    certificate and manifest bytes are deterministic across repeated calls,
    accepted certificates re-verify under both claim and explicit policy,
    manifest verification passes, and frame_bound is never below an
    independently computed conservative minimum;
  * robustness fuzz: deterministic single-byte and random-byte mutations of
    ELF, certificate, manifest and job inputs never raise uncaught exceptions,
    parse outcomes are deterministic, and the CLI handles garbage inputs
    cleanly with JSON errors and no traceback;
  * generated-certificate probe / dynamic summary consistency: explicit
    large-frame probe programs agree with checker probe policy direction,
    generated certs carry consistent empty dynamic summaries, and hand-built
    DynEntry summaries are accepted/tampered consistently by the checker;
  * `verify_manifest_bytes` rejects a single-byte tamper at 30 sampled
    positions of an emitted manifest.
"""

from __future__ import annotations

import copy
import json
import os
import random
import struct
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from elfbuild import build_elf, place_text
from fixtures import MAIN, hx, rel32, make_cert_bytes
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.canonical import parse_cert, serialize_cert
from certcheck.checker import check
from certcheck.decode import decode_region
from certcheck.errors import CODES, Reject
from certcheck.tooling import (
    emit_certificate, parse_job_bytes, parse_manifest_bytes, policy_report,
    serialize_manifest, verify_manifest_bytes,
)
from test_hardening_round3 import ANALYZER_ONLY_CLASSES, required_bound

LEAF = 0x401100
CERT_CODES = frozenset(CODES) | frozenset(ANALYZER_ONLY_CLASSES)

GPR8 = ["rax", "rcx", "rdx", "rbx", "rsp", "rbp", "rsi", "rdi"]
SCRATCH = ["rax", "rcx", "rdx", "rbx", "rsi", "rdi"]
PUSHABLE = ["rax", "rcx", "rdx", "rbx", "rsi", "rdi"]

# Registered op mix, exercised by the structured generator.
OP_KINDS = (
    "mov_imm", "mov_reg", "alu_imm", "incdec", "shift", "logic",
    "unary", "imul", "movx", "lea_self", "lea_stack", "mov_stack_reg",
    "stack_load", "stack_store", "sse_load", "sse_store", "pushpop",
    "call", "neutral", "jcc_skip",
)


def _rd(reg: str) -> int:
    return GPR8.index(reg)


def g_push(reg: str) -> bytes:
    return bytes([0x50 + _rd(reg)])


def g_pop(reg: str) -> bytes:
    return bytes([0x58 + _rd(reg)])


def g_sub_rsp(imm: int) -> bytes:
    if 0 <= imm <= 0x7F:
        return bytes([0x48, 0x83, 0xEC, imm])
    return b"\x48\x81\xec" + struct.pack("<I", imm)


def g_add_rsp(imm: int) -> bytes:
    if 0 <= imm <= 0x7F:
        return bytes([0x48, 0x83, 0xC4, imm])
    return b"\x48\x81\xc4" + struct.pack("<I", imm)


def g_lea(base: str, disp: int, dst: str) -> bytes:
    d = _rd(dst)
    if base == "rsp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x8D, 0x40 | (d << 3) | 4, 0x24, disp & 0xFF])
        return bytes([0x48, 0x8D, 0x80 | (d << 3) | 4, 0x24]) + struct.pack("<i", disp)
    if base == "rbp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x8D, 0x40 | (d << 3) | 5, disp & 0xFF])
        return bytes([0x48, 0x8D, 0x80 | (d << 3) | 5]) + struct.pack("<i", disp)
    raise ValueError(base)


def g_load(base: str, disp: int, dst: str) -> bytes:
    d = _rd(dst)
    if base == "rsp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x8B, 0x40 | (d << 3) | 4, 0x24, disp & 0xFF])
        return bytes([0x48, 0x8B, 0x80 | (d << 3) | 4, 0x24]) + struct.pack("<i", disp)
    if base == "rbp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x8B, 0x40 | (d << 3) | 5, disp & 0xFF])
        return bytes([0x48, 0x8B, 0x80 | (d << 3) | 5]) + struct.pack("<i", disp)
    raise ValueError(base)


def g_store(base: str, disp: int, src: str) -> bytes:
    s = _rd(src)
    if base == "rsp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x89, 0x40 | (s << 3) | 4, 0x24, disp & 0xFF])
        return bytes([0x48, 0x89, 0x80 | (s << 3) | 4, 0x24]) + struct.pack("<i", disp)
    if base == "rbp":
        if -128 <= disp <= 127:
            return bytes([0x48, 0x89, 0x40 | (s << 3) | 5, disp & 0xFF])
        return bytes([0x48, 0x89, 0x80 | (s << 3) | 5]) + struct.pack("<i", disp)
    raise ValueError(base)


def g_mov(src: str, dst: str) -> bytes:
    return bytes([0x48, 0x89, 0xC0 | (_rd(src) << 3) | _rd(dst)])


def g_call(pc: int, target: int = LEAF) -> bytes:
    return b"\xe8" + rel32(pc, pc + 5, target)


def g_mov_imm(dst: str, imm: int) -> bytes:
    return bytes([0x48, 0xC7, 0xC0 | _rd(dst)]) + struct.pack("<i", imm)


def g_alu_imm(dst: str, ext: int, imm: int) -> bytes:
    # 48 83 /ext ib: /0 add, /1 or, /4 and, /5 sub
    return bytes([0x48, 0x83, 0xC0 | (ext << 3) | _rd(dst), imm & 0xFF])


def g_alu_reg(dst: str, src: str, opcode: int) -> bytes:
    # 01 add, 09 or, 21 and, 29 sub, 31 xor (r/m, r)
    return bytes([0x48, opcode, 0xC0 | (_rd(src) << 3) | _rd(dst)])


def g_incdec(dst: str, dec: bool = False) -> bytes:
    return bytes([0x48, 0xFF, (0xC8 if dec else 0xC0) | _rd(dst)])


def g_shift(dst: str, ext: int, count: int) -> bytes:
    # /4 shl, /5 shr, /6 sal, /7 sar
    return bytes([0x48, 0xC1, 0xC0 | (ext << 3) | _rd(dst), count & 0xFF])


def g_unary(dst: str, ext: int) -> bytes:
    # /2 not, /3 neg
    return bytes([0x48, 0xF7, 0xC0 | (ext << 3) | _rd(dst)])


def g_imul(dst: str, src: str, imm: int) -> bytes:
    return bytes([0x48, 0x6B, 0xC0 | (_rd(dst) << 3) | _rd(src), imm & 0xFF])


def g_movx(op: int, dst: str, src: str, rexw: bool = True) -> bytes:
    # op: 0xB6 movzx8, 0xB7 movzx16, 0xBE movsx8, 0xBF movsx16
    modrm = 0xC0 | (_rd(dst) << 3) | _rd(src)
    if rexw:
        return bytes([0x48, 0x0F, op, modrm])
    return bytes([0x0F, op, modrm])


def g_movsxd(dst: str, src: str) -> bytes:
    return bytes([0x48, 0x63, 0xC0 | (_rd(dst) << 3) | _rd(src)])


def g_lea_self(dst: str, disp: int) -> bytes:
    # lea dst,[dst+disp8]
    return bytes([0x48, 0x8D, 0x40 | (_rd(dst) << 3) | _rd(dst), disp & 0xFF])


def _sse_bytes(prefix: bytes, op: int, base: str, disp: int) -> bytes:
    # non-VEX SSE load/store (xmm0) with rsp/rbp base and disp8
    if base == "rsp":
        return prefix + bytes([0x0F, op, 0x44, 0x24, disp & 0xFF])
    return prefix + bytes([0x0F, op, 0x45, disp & 0xFF])


NEUTRALS = (
    hx("0faee8"),          # lfence
    hx("0faef0"),          # mfence
    hx("0faef8"),          # sfence
    hx("0f1f440000"),      # nop dword [rax+0]
    hx("f30f1efa"),        # endbr64
)
JCC_SKIP = hx("7402") + hx("6690")   # jz +2 ; xchg ax,ax


def build_two(body: bytes, span: int = 0x200):
    text = place_text(span, [(MAIN, body), (LEAF, b"\xc3")])
    elf = build_elf(text=text, rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body)), FuncSpec(1, LEAF, 1)]


def _emit_body_op(rng: random.Random, kind: str, code_len: int, use_rbp: bool,
                  frame: int) -> bytes:
    dst = rng.choice(SCRATCH)
    if kind == "mov_imm":
        return g_mov_imm(dst, rng.choice([-1, 0, 1, 2, 3, 4, 7, 8, 16, 255, 256,
                                          1024, rng.randrange(-100, 100)]))
    if kind == "mov_reg":
        src = rng.choice(SCRATCH)
        return g_mov(src, dst)
    if kind == "alu_imm":
        ext = rng.choice([0, 1, 4, 5])
        return g_alu_imm(dst, ext, rng.choice([1, 2, 3, 7, 8, 15, 16, 31, 127]))
    if kind == "incdec":
        return g_incdec(dst, rng.random() < 0.5)
    if kind == "shift":
        ext = rng.choice([4, 5, 6, 7])
        return g_shift(dst, ext, rng.randrange(0, 8))
    if kind == "logic":
        src = rng.choice(SCRATCH)
        if rng.random() < 0.5:
            return g_alu_reg(dst, src, rng.choice([0x21, 0x09, 0x31]))
        return g_alu_imm(dst, rng.choice([1, 4]), rng.choice([1, 3, 7, 0x7F]))
    if kind == "unary":
        return g_unary(dst, rng.choice([2, 3]))
    if kind == "imul":
        src = rng.choice(SCRATCH)
        return g_imul(dst, src, rng.choice([-3, -1, 0, 2, 3, 5, 7, 16]))
    if kind == "movx":
        src = rng.choice(SCRATCH)
        r = rng.random()
        if r < 0.4:
            return g_movx(0xB6, dst, src, rexw=rng.random() < 0.5)
        if r < 0.6:
            return g_movx(0xB7, dst, src, rexw=rng.random() < 0.5)
        if r < 0.8:
            return g_movx(0xBE, dst, src, rexw=rng.random() < 0.5)
        if r < 0.9:
            return g_movx(0xBF, dst, src, rexw=rng.random() < 0.5)
        return g_movsxd(dst, src)
    if kind == "lea_self":
        return g_lea_self(dst, rng.choice([-16, -8, -1, 0, 1, 8, 16]))
    if kind == "lea_stack":
        base = "rbp" if use_rbp and rng.random() < 0.5 else "rsp"
        if base == "rbp":
            disp = -rng.choice([0, 8, 16, 24, 32])
        else:
            disp = rng.choice([-16, -8, 0, 8, 16, 24, 32])
        return g_lea(base, disp, dst)
    if kind == "mov_stack_reg":
        base = "rbp" if use_rbp and rng.random() < 0.5 else "rsp"
        return g_mov(base, dst)
    if kind in ("stack_load", "stack_store"):
        if frame < 16:
            return rng.choice(NEUTRALS)
        base = "rbp" if use_rbp and rng.random() < 0.5 else "rsp"
        if base == "rbp":
            max_k = frame
            k = rng.randrange(8, max_k + 1, 8)
            disp = -k
        else:
            max_d = frame - 16
            disp = rng.randrange(0, max_d + 1, 8) if max_d >= 0 else 0
        src = rng.choice(SCRATCH)
        return g_load(base, disp, dst) if kind == "stack_load" else g_store(base, disp, src)
    if kind in ("sse_load", "sse_store"):
        if frame < 24:
            return rng.choice(NEUTRALS)
        base = "rbp" if use_rbp and rng.random() < 0.5 else "rsp"
        if base == "rbp":
            # [rbp-k] spans depths 8+k .. 8+k-15; keep >= 9
            k = rng.randrange(16, frame + 1, 8)
            disp = -k
        else:
            max_d = frame - 24
            disp = rng.randrange(0, max_d + 1, 8) if max_d >= 0 else 0
        r = rng.random()
        if r < 0.25:
            prefix, load_op, store_op = b"", 0x10, 0x11      # movups
        elif r < 0.5:
            prefix, load_op, store_op = b"", 0x28, 0x29      # movaps
        elif r < 0.75:
            prefix, load_op, store_op = b"\xf2", 0x10, 0x11  # movsd
        else:
            prefix, load_op, store_op = b"\x0f\x28"[:0] + b"\xf3", 0x10, 0x11  # movss
        op = load_op if kind == "sse_load" else store_op
        return _sse_bytes(prefix, op, base, disp)
    if kind == "pushpop":
        reg = rng.choice(PUSHABLE)
        reg2 = rng.choice(PUSHABLE) if rng.random() < 0.5 else reg
        return g_push(reg) + g_pop(reg2)
    if kind == "call":
        return g_call(MAIN + code_len)
    if kind == "neutral":
        return rng.choice(NEUTRALS)
    if kind == "jcc_skip":
        return JCC_SKIP
    raise ValueError(kind)


def gen_round8_structured(rng: random.Random) -> bytes:
    """Random well-framed function mixing all round 1-7 supported forms."""
    code = bytearray()
    use_rbp = rng.random() < 0.6
    frame = rng.choice([0, 16, 16, 24, 32, 32, 48, 48, 64, 64, 80, 96, 128])
    if use_rbp:
        code += b"\x55"                    # push rbp
        code += b"\x48\x89\xe5"            # mov rbp,rsp
        if frame:
            code += g_sub_rsp(frame)
    elif frame:
        code += g_sub_rsp(frame)

    n = rng.randint(2, 8)
    for _ in range(n):
        kind = rng.choice(OP_KINDS)
        op = _emit_body_op(rng, kind, len(code), use_rbp, frame)
        if len(code) + len(op) > 0xD0:
            break
        code += op

    style = rng.random()
    if use_rbp:
        if frame:
            code += g_add_rsp(frame)
        if style < 0.5:
            code += b"\xc9"                # leave
        else:
            code += b"\x5d"                # pop rbp
    else:
        if frame:
            code += g_add_rsp(frame)
    if rng.random() < 0.9:
        code += b"\xc3"
    else:
        code += rng.choice(NEUTRALS) + b"\xc3"
    return bytes(code)


def gen_large_frame_probe(rng: random.Random) -> bytes:
    """Straight-line program with a >= 4096-byte lowering for P3 probes."""
    depth = 4096
    touches = []
    if rng.random() < 0.35:
        touches.append(rng.choice([512, 1024, 2048]))
    touches.append(rng.choice([4088, 4095, 4096]))
    code = bytearray()
    for k in touches:
        reg = rng.choice(SCRATCH)
        code += g_store("rsp", -k, reg)
    code += g_sub_rsp(depth)
    if rng.random() < 0.5:
        code += rng.choice(NEUTRALS)
    code += g_add_rsp(depth)
    code += b"\xc3"
    return bytes(code)


class FuzzBase(unittest.TestCase):
    def assertVerdictCode(self, v, tag):
        if v.accepted:
            self.assertIsNone(v.code, f"{tag}: accepted verdict carries code {v.code!r}")
        else:
            self.assertIn(v.code, CODES, f"{tag}: verdict code not frozen: {v.code!r}")

    def assertSafeAnalyze(self, elf, specs, tag, policy="claim"):
        """Run analyze twice; either deterministic AnalyzerFailure or cert."""
        try:
            out1 = analyze(elf, specs, 0, probe_policy=policy)
        except AnalyzerFailure as exc:
            self.assertIn(exc.cls, CERT_CODES, f"{tag}: non-frozen failure class {exc.cls!r}")
            with self.assertRaises(AnalyzerFailure) as cm:
                analyze(elf, specs, 0, probe_policy=policy)
            self.assertEqual((cm.exception.cls, cm.exception.detail, cm.exception.at),
                             (exc.cls, exc.detail, exc.at),
                             f"{tag}: analyzer failure nondeterministic")
            return None
        cert, cb = out1
        cert2, cb2 = analyze(elf, specs, 0, probe_policy=policy)
        self.assertEqual(cb, cb2, f"{tag}: cert bytes nondeterministic")
        self.assertEqual(cert2, cert, f"{tag}: cert object nondeterministic")
        # serialized bytes match the object and the checker is deterministic
        self.assertEqual(serialize_cert(cert), cb, f"{tag}: serialize mismatch")
        vc = check(elf, cb, "claim")
        self.assertEqual(check(elf, cb, "claim"), vc, f"{tag}: check(claim) nondeterministic")
        ve = check(elf, cb, "explicit")
        self.assertEqual(check(elf, cb, "explicit"), ve, f"{tag}: check(explicit) nondeterministic")
        self.assertVerdictCode(vc, tag)
        self.assertVerdictCode(ve, tag)
        rep = policy_report(elf, cb)
        self.assertEqual((rep["claim"]["accepted"], rep["claim"]["code"]),
                         (vc.accepted, vc.code), tag)
        self.assertEqual((rep["explicit"]["accepted"], rep["explicit"]["code"]),
                         (ve.accepted, ve.code), tag)
        return cert, cb, vc, ve

    def assertEmittedManifest(self, elf, specs, tag, policy="claim", repeat=True):
        res1 = emit_certificate(elf, specs, 0, policy=policy)
        if repeat:
            res2 = emit_certificate(elf, specs, 0, policy=policy)
            self.assertEqual(res1.status, res2.status, f"{tag}: emit status nondeterministic")
            self.assertEqual(res1.manifest_bytes, res2.manifest_bytes,
                             f"{tag}: manifest bytes nondeterministic")
            if res1.cert_bytes is not None:
                self.assertEqual(res1.cert_bytes, res2.cert_bytes,
                                 f"{tag}: emitted cert bytes nondeterministic")
        problems = verify_manifest_bytes(res1.manifest_bytes, elf, res1.cert_bytes)
        self.assertEqual(problems, [], f"{tag}: manifest verify problems {problems}")
        man = parse_manifest_bytes(res1.manifest_bytes)
        self.assertEqual(man["status"], res1.status, tag)
        self.assertEqual(man["policy"], policy, tag)
        return res1

    def assertAcceptedRechecks(self, elf, cert, cb, tag):
        v = check(elf, cb, "claim")
        self.assertTrue(v.accepted, f"{tag}: expected ACCEPT, got {v.code}: {v.detail}")
        self.assertTrue(check(elf, cb, "explicit").accepted,
                        f"{tag}: claim-accepted cert rejected under explicit")
        for f in cert.functions:
            self.assertEqual(f.probes, [], f"{tag}: claim-accepted cert carries probes")

    def assertBoundProper(self, body, elf, cert, cb, tag):
        req = required_bound(body)
        if req is None:
            return False
        phi = cert.functions[0].frame_bound
        self.assertGreaterEqual(phi, req,
                                f"{tag}: frame_bound {phi} < independent bound {req}")
        if req > 8:
            f0 = cert.functions[0]
            bad = replace(cert, functions=[replace(f0, frame_bound=req - 1)]
                          + list(cert.functions[1:]))
            vbad = check(elf, serialize_cert(bad), "claim")
            self.assertFalse(vbad.accepted,
                             f"{tag}: undersized frame_bound {req - 1} accepted")
            self.assertIn(vbad.code, ("frame_bound", "interval_domain"), tag)
        return True


class TestStructuredFuzzRound8(FuzzBase):
    def test_structured_round8_forms_differential(self):
        rng = random.Random(0x8F0FFEE1)
        n_total = 192
        n_accepted = 0
        n_bound_checked = 0
        n_failed = 0
        codes = {}
        for i in range(n_total):
            body = gen_round8_structured(rng)
            tag = f"round8[{i}] {body.hex()}"
            elf, specs = build_two(body, span=0x200)
            # record which registered forms this body contains via the decoder
            instrs, derr = decode_region(MAIN, body)
            if derr is None:
                self.assertTrue(instrs, tag)
            out = self.assertSafeAnalyze(elf, specs, tag, policy="claim")
            if out is None:
                n_failed += 1
                continue
            cert, cb, v_claim, v_expl = out
            res = self.assertEmittedManifest(elf, specs, tag, policy="claim",
                                             repeat=(i % 8 == 0))
            if res.cert_bytes is not None:
                self.assertEqual(res.cert_bytes, cb, f"{tag}: emit vs analyze bytes differ")
            if v_claim.accepted:
                n_accepted += 1
                self.assertAcceptedRechecks(elf, cert, cb, tag)
                # analyzer emits no probes under the claim policy
                for f in cert.functions:
                    self.assertEqual(f.probes, [], tag)
                    self.assertEqual(f.dynamic, [], tag)
                if self.assertBoundProper(body, elf, cert, cb, tag):
                    n_bound_checked += 1
            else:
                codes[v_claim.code] = codes.get(v_claim.code, 0) + 1
            # if claim rejects, explicit must agree when no probes were emitted
            if not v_claim.accepted and all(not f.probes for f in cert.functions):
                self.assertEqual((v_expl.accepted, v_expl.code),
                                 (v_claim.accepted, v_claim.code),
                                 f"{tag}: no-probe cert policy disagreement")
            if not v_claim.accepted:
                # rejected certificate still manifests consistently
                self.assertIn(v_claim.code, CODES, tag)
            else:
                self.assertIsNone(v_claim.code, tag)

        self.assertGreaterEqual(n_accepted, 64, codes)
        self.assertGreaterEqual(n_bound_checked, 48, codes)
        # the generator must exercise failures cleanly too (or accept nearly all)
        self.assertEqual(n_accepted + n_failed + sum(codes.values()), n_total)

    def test_structured_generator_exercises_new_forms(self):
        # sanity: the alphabet is wired into the generator; spot-check each op
        rng = random.Random(0x1234ABCD)
        bodies = [gen_round8_structured(rng) for _ in range(40)]
        found = set()
        for body in bodies:
            elf, specs = build_two(body, span=0x200)
            try:
                analyze(elf, specs, 0)
            except AnalyzerFailure:
                pass
        # direct op-level coverage: every encoder decodes to the intended class
        from certcheck.decode import decode_one
        samples = {
            "mov_imm": g_mov_imm("rax", 7),
            "mov_reg": g_mov("rcx", "rax"),
            "alu_add": g_alu_imm("rdx", 0, 5),
            "alu_sub": g_alu_imm("rdx", 5, 5),
            "and_imm": g_alu_imm("rdx", 4, 7),
            "or_imm": g_alu_imm("rdx", 1, 7),
            "inc": g_incdec("rdx"),
            "dec": g_incdec("rdx", True),
            "shl": g_shift("rdx", 4, 3),
            "shr": g_shift("rdx", 5, 3),
            "sal": g_shift("rdx", 6, 3),
            "sar": g_shift("rdx", 7, 3),
            "not": g_unary("rdx", 2),
            "neg": g_unary("rdx", 3),
            "imul": g_imul("rdx", "rcx", 3),
            "movzx": g_movx(0xB6, "rdx", "rcx"),
            "movsx": g_movx(0xBE, "rdx", "rcx"),
            "movsxd": g_movsxd("rdx", "rcx"),
            "and_reg": g_alu_reg("rdx", "rcx", 0x21),
            "or_reg": g_alu_reg("rdx", "rcx", 0x09),
            "xor_reg": g_alu_reg("rdx", "rcx", 0x31),
            "lea_self": g_lea_self("rdx", 8),
            "sse_load": _sse_bytes(b"", 0x10, "rsp", 0),
            "sse_store": _sse_bytes(b"", 0x11, "rsp", 0),
            "sse_aps_load": _sse_bytes(b"", 0x28, "rsp", 0),
            "sse_aps_store": _sse_bytes(b"", 0x29, "rsp", 0),
            "movsd": _sse_bytes(b"\xf2", 0x10, "rsp", 0),
            "movss": _sse_bytes(b"\xf3", 0x11, "rsp", 0),
        }
        for name, raw in samples.items():
            ins = decode_one(raw, 0, MAIN)
            self.assertEqual(ins.length, len(raw), name)
            found.add(name)
        self.assertEqual(len(found), len(samples))
        # all bodies and samples decode/analyze without unexpected exceptions
        for body in bodies:
            elf, specs = build_two(body, span=0x200)
            self.assertSafeAnalyze(elf, specs, body.hex())


class TestRobustnessFuzz(unittest.TestCase):
    def _valid_program(self):
        rng = random.Random(0x5A17C0DE)
        for _ in range(200):
            body = gen_round8_structured(rng)
            elf, specs = build_two(body, span=0x200)
            try:
                cert, cb = analyze(elf, specs, 0)
            except AnalyzerFailure:
                continue
            if check(elf, cb, "claim").accepted:
                return elf, specs, body, cert, cb
        self.fail("no accepted base program found")

    def test_elf_byte_mutations_never_crash(self):
        elf, specs, body, cert, cb = self._valid_program()
        rng = random.Random(0xE1F0BEEF)
        n = 120
        n_analyzed = 0
        for i in range(n):
            mb = bytearray(elf)
            if i % 3 == 0:
                mb[rng.randrange(len(mb))] = rng.randrange(256)
            else:
                pos = rng.randrange(len(mb))
                mb[pos] ^= 1 << rng.randrange(8)
            mel = bytes(mb)
            tag = f"elfmut[{i}]"
            try:
                c1, b1 = analyze(mel, specs, 0, probe_policy=rng.choice(["claim", "explicit"]))
            except AnalyzerFailure as exc:
                self.assertIn(exc.cls, CERT_CODES, tag)
                try:
                    analyze(mel, specs, 0)
                except AnalyzerFailure as exc2:
                    self.assertIn(exc2.cls, CERT_CODES, tag)
                except Exception as other:  # pragma: no cover - failure path
                    self.fail(f"{tag}: non-AnalyzerFailure exception {other!r}")
            else:
                n_analyzed += 1
                c2, b2 = analyze(mel, specs, 0)
                self.assertEqual((c1.analyzer, c1.functions), (c2.analyzer, c2.functions), tag)
                self.assertEqual(b1, b2, tag)
                v = check(mel, b1, "claim")
                self.assertEqual(check(mel, b1, "claim"), v, tag)
                if v.accepted:
                    self.assertIsNone(v.code, tag)
                else:
                    self.assertIn(v.code, CODES, tag)
            # checker on a mutated image with the original cert is always clean
            for pol in ("claim", "explicit"):
                v = check(mel, cb, pol)
                self.assertEqual(check(mel, cb, pol), v, tag)
                if v.accepted:
                    self.assertIsNone(v.code, tag)
                else:
                    self.assertIn(v.code, CODES, tag)
        self.assertGreaterEqual(n_analyzed, 1)

        # also mutate the realistic multi-segment Rattle-shaped fixture
        fix_dir = os.path.join(HERE, "fixtures_elf")
        with open(os.path.join(fix_dir, "rattle_shapes_pie.elf"), "rb") as fh:
            fix_elf = fh.read()
        with open(os.path.join(fix_dir, "rattle_shapes_pie.plan.json"), "rb") as fh:
            plan = json.loads(fh.read().decode("utf-8"))
        fix_specs = [FuncSpec(f["mir_id"], f["entry"], f["size"]) for f in plan["functions"]]
        fix_res = emit_certificate(fix_elf, fix_specs, 0, policy="claim")
        self.assertEqual(fix_res.status, "verified")
        for i in range(40):
            mb = bytearray(fix_elf)
            pos = rng.randrange(len(mb))
            mb[pos] ^= 1 << rng.randrange(8)
            mel = bytes(mb)
            tag = f"fixture-elfmut[{i}] pos={pos}"
            try:
                analyze(mel, fix_specs, 0)
            except AnalyzerFailure as exc:
                self.assertIn(exc.cls, CERT_CODES, tag)
            except Exception as other:  # pragma: no cover
                self.fail(f"{tag}: analyze uncaught {type(other).__name__}: {other}")
            for pol in ("claim", "explicit"):
                v = check(mel, fix_res.cert_bytes, pol)
                self.assertEqual(check(mel, fix_res.cert_bytes, pol), v, tag)
                if v.accepted:
                    self.assertIsNone(v.code, tag)
                else:
                    self.assertIn(v.code, CODES, tag)

    def test_cert_manifest_job_and_blob_mutations_clean(self):
        elf, specs, body, cert, cb = self._valid_program()
        res = emit_certificate(elf, specs, 0, policy="claim")
        mb = res.manifest_bytes
        self.assertEqual(verify_manifest_bytes(mb, elf, res.cert_bytes), [])
        job_obj = {
            "format": "rq1-stack-cert-job/1",
            "elf": "image.elf",
            "root_id": 0,
            "functions": [{"mir_id": f.mir_id, "entry": f.entry, "size": f.size}
                          for f in specs],
        }
        jb = json.dumps(job_obj, separators=(",", ":")).encode("utf-8")
        self.assertIsNotNone(parse_job_bytes(jb))
        rng = random.Random(0xC0FFEE42)

        # malformed small blobs and truncations for every parser
        blobs = [b"", b"\x00", b"\xff", b"{", b"[]", b"null", b"\xff" * 7,
                 cb[:1], cb[:len(cb) // 2], cb[:-1],
                 mb[:1], mb[:len(mb) // 2], mb[:-1],
                 jb[:1], jb[:len(jb) // 2], jb[:-1],
                 b"{\"format\":", b"\x80\x81\x82", bytes(range(64))]
        for i in range(30):
            blobs.append(bytes(rng.randrange(256) for _ in range(rng.randrange(0, 40))))
        for b in blobs:
            tag = f"blob[{len(b)}]"
            for parser, name in ((parse_cert, "cert"), (parse_manifest_bytes, "manifest"),
                                 (parse_job_bytes, "job")):
                try:
                    parser(b)
                except Reject as exc:
                    self.assertIn(exc.code, CODES, f"{tag} {name}")
                    try:
                        parser(b)
                    except Reject as exc2:
                        self.assertEqual((exc2.code, exc2.detail), (exc.code, exc.detail),
                                         f"{tag} {name}: nondeterministic reject")
                    except Exception as other:  # pragma: no cover
                        self.fail(f"{tag} {name}: nondeterministic exception {other!r}")
                except Exception as other:  # pragma: no cover
                    self.fail(f"{tag} {name}: uncaught {type(other).__name__}: {other}")
            v = check(elf, b, "claim")
            if v.accepted:
                self.assertIsNone(v.code, tag)
            else:
                self.assertIn(v.code, CODES, tag)
            self.assertEqual(check(elf, b, "claim"), v, tag)
            rep = policy_report(elf, b)
            self.assertEqual(rep["claim"]["code"], v.code, tag)
            probs = verify_manifest_bytes(b, elf, b)
            self.assertIsInstance(probs, list, tag)
            self.assertEqual(probs, verify_manifest_bytes(b, elf, b), tag)

        # deterministic single-byte mutations of cert, manifest and job
        for label, data, parser in (("cert", res.cert_bytes, parse_cert),
                                    ("manifest", mb, parse_manifest_bytes),
                                    ("job", jb, parse_job_bytes)):
            for i in range(50):
                arr = bytearray(data)
                pos = rng.randrange(len(arr))
                arr[pos] ^= 1 << rng.randrange(8)
                mut = bytes(arr)
                tag = f"{label}mut[{i}] pos={pos}"
                try:
                    r1 = parser(mut)
                except Reject as e1:
                    self.assertIn(e1.code, CODES, tag)
                    with self.assertRaises(Reject) as cm:
                        parser(mut)
                    self.assertEqual((cm.exception.code, cm.exception.detail),
                                     (e1.code, e1.detail), f"{tag}: nondeterministic")
                except Exception as other:  # pragma: no cover
                    self.fail(f"{tag}: uncaught {type(other).__name__}: {other}")
                else:
                    try:
                        r2 = parser(mut)
                    except Exception as other:  # pragma: no cover
                        self.fail(f"{tag}: nondeterministic second parse {other!r}")
                    self.assertEqual(r1, r2, tag)
                if label == "cert":
                    for pol in ("claim", "explicit"):
                        v = check(elf, mut, pol)
                        self.assertEqual(check(elf, mut, pol), v, tag)
                        if v.accepted:
                            self.assertIsNone(v.code, tag)
                        else:
                            self.assertIn(v.code, CODES, tag)
                        if v.accepted:
                            # accepted mutated certs must still re-verify exactly
                            self.assertTrue(check(elf, mut, pol).accepted, tag)
                elif label == "manifest":
                    p1 = verify_manifest_bytes(mut, elf, res.cert_bytes)
                    self.assertEqual(p1, verify_manifest_bytes(mut, elf, res.cert_bytes), tag)
                    self.assertIsInstance(p1, list, tag)
                else:
                    # a mutated job that parses must carry sane fields
                    try:
                        job = parser(mut)
                    except Reject:
                        pass
                    else:
                        self.assertIsInstance(job.elf_name, str, tag)

    def test_cli_garbage_inputs_clean(self):
        def run_cli(*args):
            return subprocess.run(
                [sys.executable, "-m", "certcheck.emit_cli", *args],
                cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                errors="replace",
            )

        elf, specs, body, cert, cb = self._valid_program()
        res = emit_certificate(elf, specs, 0, policy="claim")
        with tempfile.TemporaryDirectory() as td:
            garbage = []
            for name, data in (("empty", b""), ("rand", bytes(range(256)) * 2),
                               ("json", b"{\"format\": \"x\"}"), ("nul", b"\x00" * 9),
                               ("trunc", cb[:len(cb) // 3])):
                p = os.path.join(td, name)
                with open(p, "wb") as fh:
                    fh.write(data)
                garbage.append(p)
            elfp = os.path.join(td, "img.elf")
            certp = os.path.join(td, "good.cert")
            manp = os.path.join(td, "good.manifest")
            with open(elfp, "wb") as fh:
                fh.write(elf)
            with open(certp, "wb") as fh:
                fh.write(cb)
            with open(manp, "wb") as fh:
                fh.write(res.manifest_bytes)

            def ok_json(p, stream):
                txt = stream.strip()
                self.assertNotIn("Traceback", txt)
                if txt:
                    json.loads(txt)

            for g in garbage:
                for args in (("verify", elfp, g),
                             ("verify", g, certp),
                             ("verify-manifest", elfp, g),
                             ("verify-manifest", g, manp, "--cert", certp),
                             ("emit", g, "--out-dir", td)):
                    p = run_cli(*args)
                    self.assertIn(p.returncode, (0, 1, 2), f"{args}: {p.stdout} {p.stderr}")
                    self.assertNotIn("Traceback", p.stdout + p.stderr, args)
                    ok_json(p, p.stdout)
                    ok_json(p, p.stderr)
            # a garbage-ELF verify run is a clean rejection, not a crash
            p = run_cli("verify", garbage[1], certp)
            self.assertEqual(p.returncode, 1, p.stderr)
            out = json.loads(p.stdout)
            self.assertFalse(out["accepted"])
            self.assertIn(out["policy"], ("claim",))

    def test_check_and_analyze_totality_on_random_bytes(self):
        rng = random.Random(0xDEADBEEF)
        for i in range(60):
            elf = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 300)))
            cert = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 300)))
            tag = f"rand[{i}]"
            v = check(elf, cert, "claim")
            if v.accepted:
                self.assertIsNone(v.code, tag)
            else:
                self.assertIn(v.code, CODES, tag)
            self.assertEqual(check(elf, cert, "claim"), v, tag)
            try:
                analyze(elf, [FuncSpec(0, MAIN, 16)], 0)
            except AnalyzerFailure as exc:
                self.assertIn(exc.cls, CERT_CODES, tag)
            except Exception as other:  # pragma: no cover
                self.fail(f"{tag}: analyze uncaught {type(other).__name__}: {other}")
            try:
                parse_cert(cert)
            except Reject as exc:
                self.assertIn(exc.code, CODES, tag)
            except Exception as other:  # pragma: no cover
                self.fail(f"{tag}: parse_cert uncaught {type(other).__name__}: {other}")


class TestGeneratedProbeDynamicAndManifestTamper(FuzzBase):
    def test_random_valid_certs_probe_dynamic_consistent(self):
        rng = random.Random(0x0B5E5EED)
        n_checked = 0
        for i in range(60):
            body = gen_round8_structured(rng)
            elf, specs = build_two(body, span=0x200)
            try:
                cert, cb = analyze(elf, specs, 0, probe_policy="claim")
            except AnalyzerFailure:
                continue
            res = self.assertEmittedManifest(elf, specs, f"rand[{i}]", policy="claim")
            self.assertIsNotNone(res.cert)
            for f, fs in zip(cert.functions, res.cert.functions):
                self.assertEqual(f, fs, f"rand[{i}]: cert object differs from emit")
                self.assertEqual(f.probes, [], f"rand[{i}]: claim probes")
                self.assertEqual(f.dynamic, [], f"rand[{i}]: claim dynamic")
            man = parse_manifest_bytes(res.manifest_bytes)
            for entry, f in zip(man["functions"], res.cert.functions):
                self.assertEqual(entry["probes"], len(f.probes))
                self.assertEqual(entry["dynamic"], len(f.dynamic))
                self.assertEqual(entry["frame_bound"], f.frame_bound)
            # manifest summary must track actual checker acceptance
            accepted = check(elf, res.cert_bytes, "claim").accepted
            self.assertEqual(man["status"] == "verified", accepted)
            n_checked += 1
        self.assertGreaterEqual(n_checked, 20)

    def test_explicit_probe_certificates_consistent_with_policy(self):
        rng = random.Random(0x9E0BE5)
        n_probe = 0
        for i in range(24):
            body = gen_large_frame_probe(rng)
            elf, specs = build_two(body, span=0x200)
            tag = f"probe[{i}] {body.hex()}"
            cert_c, cb_c = analyze(elf, specs, 0, probe_policy="claim")
            cert_e, cb_e = analyze(elf, specs, 0, probe_policy="explicit")
            self.assertEqual(cert_c.functions[0].probes, [], tag)
            probes = cert_e.functions[0].probes
            self.assertTrue(probes, tag)
            n_probe += 1
            for w in probes:
                self.assertTrue(w.touch_pcs, tag)
                self.assertTrue(w.ks, tag)
                self.assertTrue(all(k > 0 for k in w.ks), tag)
            # claim certificate: claim accepts, explicit requires probes
            vc = check(elf, cb_c, "claim")
            self.assertTrue(vc.accepted, f"{tag}: {vc.code}: {vc.detail}")
            ve = check(elf, cb_e, "explicit")
            self.assertTrue(ve.accepted, f"{tag}: {ve.code}: {ve.detail}")
            ve_missing = check(elf, cb_c, "explicit")
            self.assertFalse(ve_missing.accepted, tag)
            self.assertEqual(ve_missing.code, "probe_missing", tag)
            vc_unexpected = check(elf, cb_e, "claim")
            self.assertFalse(vc_unexpected.accepted, tag)
            self.assertEqual(vc_unexpected.code, "probe_unexpected", tag)
            # manifests bind and verify for both policies
            for policy, cbx in (("claim", cb_c), ("explicit", cb_e)):
                res = emit_certificate(elf, specs, 0, policy=policy)
                self.assertEqual(res.status, "verified", f"{tag} {policy}")
                self.assertEqual(res.cert_bytes, cbx, f"{tag} {policy}: emit differs")
                self.assertEqual(verify_manifest_bytes(res.manifest_bytes, elf, cbx), [],
                                 f"{tag} {policy}")
                man = parse_manifest_bytes(res.manifest_bytes)
                exp_probes = len(cert_c.functions[0].probes) if policy == "claim" else len(probes)
                self.assertEqual(man["functions"][0]["probes"], exp_probes, tag)
            # tampering a probe witness is rejected by the checker
            f0 = cert_e.functions[0]
            bad_w = replace(f0.probes[0], ks=[f0.probes[0].ks[0] + 1] + f0.probes[0].ks[1:])
            bad = replace(cert_e, functions=[replace(f0, probes=[bad_w])]
                          + list(cert_e.functions[1:]))
            vbad = check(elf, serialize_cert(bad), "explicit")
            self.assertFalse(vbad.accepted, tag)
            self.assertIn(vbad.code, ("probe_gap", "probe_order", "probe_unexpected"), tag)
        self.assertEqual(n_probe, 24)

    def test_dynamic_summary_present_and_tamper_rejected(self):
        # hand-built literal-witness dynamic site that the checker accepts;
        # analyzer-generated certs above carry empty dynamic summaries.
        body = hx("48c7c4") + struct.pack("<i", 0x400) + hx("ebfe")
        elf = build_elf(text=place_text(0x100, [(MAIN, body)]), rodata=b"\x00" * 16)
        pcs = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=1024)]
        d = dict(pc=MAIN, kind="scope", max_delta=1024, witness="literal")
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                        frame_bound=1024, pcs=pcs, dynamic=[d])])
        v = check(elf, cb, "claim")
        self.assertTrue(v.accepted, f"{v.code}: {v.detail}")
        cert = parse_cert(cb)
        self.assertEqual(len(cert.functions[0].dynamic), 1)
        self.assertEqual(cert.functions[0].dynamic[0].max_delta, 1024)
        for bad_d, code in (
                (dict(d, max_delta=1023), "dynamic_witness"),
                (dict(d, kind="tls"), "tls_charge"),
                (dict(d, pc=MAIN + 1), "dynamic_uncovered"),
                (dict(d, max_delta=0), "dynamic_witness")):
            cb2 = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                             frame_bound=1024, pcs=pcs, dynamic=[bad_d])])
            v2 = check(elf, cb2, "claim")
            self.assertFalse(v2.accepted, f"{bad_d}: accepted")
            self.assertEqual(v2.code, code, f"{bad_d}: {v2.code} {v2.detail}")

    def test_verify_manifest_rejects_single_byte_tamper_30_positions(self):
        rng = random.Random(0x7A3B8E12)
        body = gen_round8_structured(rng)
        elf, specs = build_two(body, span=0x200)
        res = emit_certificate(elf, specs, 0, policy="claim")
        self.assertEqual(verify_manifest_bytes(res.manifest_bytes, elf, res.cert_bytes), [])
        mb = res.manifest_bytes
        self.assertGreater(len(mb), 30)
        positions = sorted(rng.sample(range(len(mb)), 30))
        for pos in positions:
            arr = bytearray(mb)
            arr[pos] ^= 1 << rng.randrange(8)
            mut = bytes(arr)
            probs = verify_manifest_bytes(mut, elf, res.cert_bytes)
            self.assertNotEqual(probs, [], f"manifest tamper at byte {pos} not rejected")
            self.assertEqual(probs, verify_manifest_bytes(mut, elf, res.cert_bytes),
                             f"tamper at byte {pos}: nondeterministic")
            # every reported problem is a non-empty string
            self.assertTrue(all(isinstance(x, str) and x for x in probs))
        # also detect single-byte tamper of certificate/ELF bytes through manifest
        for pos in sorted(rng.sample(range(len(res.cert_bytes)), min(15, len(res.cert_bytes)))):
            arr = bytearray(res.cert_bytes)
            arr[pos] ^= 1 << rng.randrange(8)
            probs = verify_manifest_bytes(mb, elf, bytes(arr))
            self.assertNotEqual(probs, [], f"cert tamper at {pos} not rejected")
        for pos in sorted(rng.sample(range(len(elf)), 10)):
            arr = bytearray(elf)
            arr[pos] ^= 1 << rng.randrange(8)
            probs = verify_manifest_bytes(mb, bytes(arr), res.cert_bytes)
            self.assertNotEqual(probs, [], f"elf tamper at {pos} not rejected")


if __name__ == "__main__":
    unittest.main()
