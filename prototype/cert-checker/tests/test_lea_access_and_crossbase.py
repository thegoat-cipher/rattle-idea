"""Lea-derived stack accesses and cross-base / statically drifted spilled restores.

Covers:
  * decoder metadata for [reg+k] accesses (base_reg, disp, width, read/write,
    dest_reg) and GPR write tracking (dest_reg/extra_writes);
  * lea-derived rsp/rbp stack accesses: computed depth matches certificate,
    wrong depth / tampered claim rejects, static rsp drift between lea and
    access is tracked, reg overwrite and incoming branch end provenance,
    rbp Top rejects fp_unknown, rbp write ends rbp provenance;
  * spilled-slot restores across bases ([rbp+d] store / [rsp+d'] reload and
    reverse) with ins-block rbp-rsp relation (mov rbp,rsp / lea rbp,[rsp+k]),
    and static rsp drift between slot store and reload (same or cross base),
    plus rejections for wrong displacement, unknown rbp relation and
    intervening rbp writes.
"""

from __future__ import annotations

import os
import sys
import unittest
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from elfbuild import build_elf, place_text
from fixtures import MAIN, hx, make_cert_bytes, serialize_cert
from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze
from certcheck.checker import check
from certcheck.decode import decode_one, decode_region


def ser(c):
    return serialize_cert(c)


def single_elf(body: bytes, span: int = 0x200):
    elf = build_elf(text=place_text(span, [(MAIN, body)]), rodata=b"\x00" * 16)
    return elf, [FuncSpec(0, MAIN, len(body))]


def decoded(body: bytes):
    ins, err = decode_region(MAIN, body)
    assert err is None, err
    return ins


def manual_cert(elf: bytes, body: bytes, claims, phi=None) -> bytes:
    ins = decoded(body)
    assert len(ins) == len(claims), (len(ins), len(claims))
    pcs = []
    for i, c in zip(ins, claims):
        if isinstance(c, tuple):
            lo, hi = c
            pcs.append(dict(pc=i.pc, lo=lo, hi=hi))
        else:
            d = dict(c)
            d["pc"] = i.pc
            pcs.append(d)
    if phi is None:
        phi = max([8] + [p["hi"] for p in pcs])
    return make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body),
                                      frame_bound=phi, pcs=pcs)])


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")

    def assertAnalyzerReject(self, elf, body, cls, msg=""):
        with self.assertRaises(AnalyzerFailure, msg=msg) as cm:
            analyze(elf, [FuncSpec(0, MAIN, len(body))], 0)
        self.assertEqual(cm.exception.cls, cls, f"{msg} ({cm.exception.detail})")

    def dec(self, hexstr):
        b = bytes.fromhex(hexstr.replace(" ", ""))
        ins = decode_one(b, 0, 0x1000)
        self.assertEqual(ins.length, len(b), hexstr)
        return ins


LEA_VALID = (hx("4883ec20") + hx("488d442410") + hx("488938")
             + hx("4883c420") + hx("c3"))   # sub rsp,0x20; lea rax,[rsp+0x10]; mov [rax],rdi; add; ret


class TestLeaDecoderMetadata(Base):
    def test_lea_stack_addr_still_decodes(self):
        ins = self.dec("488d442420")
        self.assertEqual((ins.cls, ins.base, ins.imm, ins.dest_reg),
                         ("LeaStackAddr", "rsp", 32, "rax"))
        ins2 = self.dec("488d45f0")
        self.assertEqual((ins2.cls, ins2.base, ins2.imm, ins2.dest_reg),
                         ("LeaStackAddr", "rbp", -16, "rax"))

    def test_reg_memory_access_carries_base_and_read_write(self):
        st = self.dec("488938")       # mov [rax],rdi
        self.assertEqual((st.cls, st.base_reg, st.disp, st.width, st.is_read,
                          st.is_write, st.store_reg),
                         ("Neutral", "rax", 0, 8, False, True, "rdi"))
        ld = self.dec("488b4008")     # mov rax,[rax+8]
        self.assertEqual((ld.cls, ld.base_reg, ld.disp, ld.width, ld.is_read,
                          ld.is_write, ld.dest_reg),
                         ("Neutral", "rax", 8, 8, True, False, "rax"))
        idx = self.dec("488b0448")    # mov rax,[rax+rcx*2] (indexed: no base_reg)
        self.assertEqual((idx.cls, idx.base_reg, idx.dest_reg), ("Neutral", None, "rax"))

    def test_gpr_writes_recorded_for_provenance_invalidation(self):
        for h, dest in (("4889c8", "rax"), ("488b4008", "rax"),
                        ("4881c101000000", "rcx"), ("4883e101", "rcx")):
            ins = self.dec(h)
            self.assertEqual((ins.cls, ins.dest_reg), ("Neutral", dest), h)
        st = self.dec("48894208")    # mov [rdx+8],rax (store: no GPR destination)
        self.assertEqual((st.cls, st.base_reg, st.dest_reg), ("Neutral", "rdx", None))
        x = self.dec("4887c8")        # xchg rax,rcx
        self.assertEqual((x.cls, x.dest_reg, x.extra_writes), ("Neutral", "rax", ("rcx",)))


class TestLeaDerivedStackAccess(Base):
    def test_lea_rsp_store_accepts_with_computed_depth(self):
        elf, specs = single_elf(LEA_VALID)
        cert, cb = analyze(elf, specs, 0)
        pcs = cert.functions[0].pcs
        self.assertEqual([(p.lo, p.hi) for p in pcs],
                         [(0, 0), (32, 32), (32, 32), (32, 32), (0, 0)])
        self.assertEqual(cert.functions[0].frame_bound, 32)
        self.assertAccept(check(elf, cb))

    def test_lea_rsp_load_accepts(self):
        # sub rsp,0x20; lea rax,[rsp+0x20]; mov rax,[rax]; add rsp,0x20; ret
        body = (hx("4883ec20") + hx("488d442420") + hx("488b00")
                + hx("4883c420") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (32, 32), (32, 32), (32, 32), (0, 0)])
        self.assertAccept(check(elf, cb))

    def test_lea_rsp_depth_coordinate_rejects_above_entry(self):
        # sub rsp,0x20; lea rax,[rsp+0x20] (points at entry rsp); mov [rax],rdi
        body = (hx("4883ec20") + hx("488d442420") + hx("488938")
                + hx("4883c420") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "access_above_entry")
        cb = manual_cert(elf, body, [(0, 0), (32, 32), (32, 32), (32, 32), (0, 0)], phi=32)
        self.assertReject(check(elf, cb), "access_above_entry")

    def test_lea_rsp_tampered_depth_claim_rejects(self):
        elf, specs = single_elf(LEA_VALID)
        # claim [0,32] at the lea-derived store: contains predecessor [32,32]
        # but computes loD = 0 - 0x10 < 0 above-entry store.
        cb = manual_cert(elf, LEA_VALID, [(0, 0), (32, 32), (0, 32), (0, 32), (0, 0)], phi=32)
        self.assertReject(check(elf, cb), "access_above_entry")

    def test_lea_rsp_drift_between_lea_and_access_is_tracked(self):
        # sub rsp,0x20; lea rax,[rsp-0x10]; sub rsp,0x10; mov [rax],rdi;
        # add rsp,0x30; ret  -> effective disp 0 at access depth 48, bound 56
        body = (hx("4883ec20") + hx("488d4424f0") + hx("4883ec10")
                + hx("488938") + hx("4883c430") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 56)
        self.assertAccept(check(elf, cb))
        # a frame_bound of 48 is too small only if the drift was folded in
        cb_small = manual_cert(elf, body, [(0, 0), (32, 32), (32, 32), (48, 48),
                                            (48, 48), (0, 0)], phi=48)
        self.assertReject(check(elf, cb_small), "frame_bound")

    def test_lea_rsp_reg_overwrite_ends_provenance(self):
        # sub rsp,0x20; lea rax,[rsp+0x20]; mov rax,rcx; mov [rax],rdi; add; ret
        body = (hx("4883ec20") + hx("488d442420") + hx("4889c8")
                + hx("488938") + hx("4883c420") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 32)
        self.assertAccept(check(elf, cb))

    def test_lea_rsp_incoming_branch_ends_provenance(self):
        # sub rsp,0x20; lea rax,[rsp+0x20]; jz target; nop;nop;nop;
        # target: mov [rax],rdi; add; ret  (store is an incoming branch target)
        body = (hx("4883ec20") + hx("488d442420") + hx("7403")
                + hx("909090") + hx("488938") + hx("4883c420") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 32)
        self.assertAccept(check(elf, cb))

    def test_lea_rbp_unknown_rejects_fp_unknown(self):
        # lea rax,[rbp+0x10]; mov [rax],rdi; ret  (rbp is Top)
        body = hx("488d4510") + hx("488938") + hx("c3")
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "fp_unknown")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0)], phi=16)
        self.assertReject(check(elf, cb), "fp_unknown")

    def test_lea_rbp_known_accepts(self):
        # lea rbp,[rsp-8]; lea rax,[rbp-0x18]; mov [rax],rdi; mov rbp,[rbp]; ret
        body = (hx("488d6c24f8") + hx("488d45e8") + hx("488938")
                + hx("488b6d00") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 40)
        self.assertAccept(check(elf, cb))

    def test_lea_rbp_write_ends_provenance(self):
        # lea rbp,[rsp-8]; lea rax,[rbp+8] (would be depth 0 store);
        # mov rbp,rsp leaves rax holding the old rbp pointer: it becomes
        # pointer-tainted, so the store is rejected (not unchecked).
        body = (hx("488d6c24f8") + hx("488d4508") + hx("4889e5")
                + hx("488938") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "stack_ptr_escape")

    def test_memory_through_non_lea_gpr_is_not_stack(self):
        # mov rax,rcx; mov [rax],rdi; ret (rax has no lea-derived provenance)
        body = hx("4889c8") + hx("488938") + hx("c3")
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))


# cross-base: mov rbp,rsp; mov rax,rsp; sub rsp,0x28; mov [rbp-8],rax;
# mov rax,[rsp+0x20]; mov rsp,rax; ret
CROSS_RBP_STORE = (hx("4889e5") + hx("4889e0") + hx("4883ec28")
                   + hx("488945f8") + hx("488b442420") + hx("4889c4") + hx("c3"))
# reverse: mov rbp,rsp; sub rsp,0x28; mov rax,rsp; mov [rsp+0x20],rax;
# mov rax,[rbp-8]; mov rsp,rax; add rsp,0x28; ret
CROSS_RSP_STORE = (hx("4889e5") + hx("4883ec28") + hx("4889e0")
                   + hx("4889442420") + hx("488b45f8") + hx("4889c4")
                   + hx("4883c428") + hx("c3"))
# same-base drift: mov rax,rsp; mov [rsp-0x20],rax; sub rsp,8;
# mov rax,[rsp-0x18]; mov rsp,rax; ret
DRIFT_SAME = (hx("4889e0") + hx("48894424e0") + hx("4883ec08")
              + hx("488b4424e8") + hx("4889c4") + hx("c3"))
# cross-base + drift: mov rbp,rsp; sub rsp,0x28; mov rax,rsp; mov [rbp-8],rax;
# sub rsp,8; mov rax,[rsp+0x28]; mov rsp,rax; add rsp,0x28; ret
CROSS_DRIFT = (hx("4889e5") + hx("4883ec28") + hx("4889e0") + hx("488945f8")
               + hx("4883ec08") + hx("488b442428") + hx("4889c4")
               + hx("4883c428") + hx("c3"))


class TestCrossBaseAndDriftedSpilledRestore(Base):
    def test_rbp_store_rsp_reload_accepts(self):
        elf, specs = single_elf(CROSS_RBP_STORE)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (0, 0), (0, 0), (40, 40), (40, 40),
                          (40, 40), (0, 0)])
        self.assertEqual(cert.functions[0].frame_bound, 40)
        self.assertAccept(check(elf, cb))

    def test_rsp_store_rbp_reload_accepts(self):
        elf, specs = single_elf(CROSS_RSP_STORE)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertEqual(cert.functions[0].frame_bound, 40)
        self.assertAccept(check(elf, cb))

    def test_lea_rbp_relation_crossbase_store_accepts(self):
        # lea rbp,[rsp-8]; sub rsp,0x20; mov rax,rsp; mov [rbp-24],rax;
        # mov rax,[rsp]; mov rsp,rax; add rsp,0x20; ret
        body = (hx("488d6c24f8") + hx("4883ec20") + hx("4889e0")
                + hx("488945e8") + hx("488b0424") + hx("4889c4")
                + hx("4883c420") + hx("c3"))
        elf, specs = single_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertEqual(cert.functions[0].frame_bound, 40)
        self.assertAccept(check(elf, cb))

    def test_same_base_store_reload_with_static_rsp_drift_accepts(self):
        elf, specs = single_elf(DRIFT_SAME)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (0, 0), (0, 0), (8, 8), (8, 8), (0, 0)])
        self.assertEqual(cert.functions[0].frame_bound, 40)
        self.assertAccept(check(elf, cb))

    def test_cross_base_store_reload_with_static_rsp_drift_accepts(self):
        elf, specs = single_elf(CROSS_DRIFT)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].dynamic, [])
        self.assertEqual([(p.lo, p.hi) for p in cert.functions[0].pcs],
                         [(0, 0), (0, 0), (40, 40), (40, 40), (40, 40),
                          (48, 48), (48, 48), (40, 40), (0, 0)])
        self.assertEqual(cert.functions[0].frame_bound, 48)
        self.assertAccept(check(elf, cb))

    def test_crossbase_wrong_reload_disp_rejects(self):
        body = (hx("4889e5") + hx("4889e0") + hx("4883ec28")
                + hx("488945f8") + hx("488b442418") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [
            dict(lo=0, hi=0),
            dict(lo=0, hi=0, rbp_lo=0, rbp_hi=0),
            dict(lo=0, hi=0, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=0, rbp_hi=0),
            dict(lo=0, hi=0),
        ], phi=40)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_same_base_drift_wrong_reload_disp_rejects(self):
        body = (hx("4889e0") + hx("48894424e0") + hx("4883ec08")
                + hx("488b4424e0") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")
        cb = manual_cert(elf, body, [(0, 0), (0, 0), (0, 0), (8, 8), (8, 8), (0, 0)],
                         phi=48)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_crossbase_requires_static_rbp_relation(self):
        # mov rbp,rsp; mov rax,rsp; sub rsp,0x28; jz +0 (incoming target at
        # the store, resetting the static rbp-rsp gap); mov [rbp-8],rax;
        # mov rax,[rsp+0x20]; mov rsp,rax; ret.  The certificate claims rbp=0
        # at the store, but the gap was reset, so the matcher leaves it
        # unmatched (conservative cross-base rejection).
        body = (hx("4889e5") + hx("4889e0") + hx("4883ec28") + hx("7400")
                + hx("488945f8") + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        cb = manual_cert(elf, body, [
            dict(lo=0, hi=0),
            dict(lo=0, hi=0, rbp_lo=0, rbp_hi=0),
            dict(lo=0, hi=0, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=0, rbp_hi=0),
            dict(lo=40, hi=40, rbp_lo=0, rbp_hi=0),
            dict(lo=0, hi=0),
        ], phi=40)
        self.assertReject(check(elf, cb), "unsupported_rsp")

    def test_crossbase_rbp_write_between_store_and_reload_rejects(self):
        # mov rbp,rsp; mov rax,rsp; sub rsp,0x28; mov [rbp-8],rax;
        # mov rbp,rsp; mov rax,[rsp+0x20]; mov rsp,rax; ret
        body = (hx("4889e5") + hx("4889e0") + hx("4883ec28") + hx("488945f8")
                + hx("4889e5") + hx("488b442420") + hx("4889c4") + hx("c3"))
        elf, specs = single_elf(body)
        self.assertAnalyzerReject(elf, body, "unsupported_dynamic")


if __name__ == "__main__":
    unittest.main()
