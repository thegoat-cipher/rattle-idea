"""Test suite for the rq1-stack-cert/1 checker prototype.

Covers the design's 32-case attack table (A1-A32, section 2.11 of
certificate-checker-design-2026-12-23.md) plus positive controls and
additional rejection codes from section 2.10.

Run from D:\\rq1-work\\work-checker:
    python -m unittest discover -s tests
"""

import hashlib
import os
import struct
import sys
import unittest
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

import elfbuild
import fixtures
from elfbuild import build_elf, place_text
from fixtures import (
    MAIN, F, G, G2, F44, PTR_SLOT, RELA_VA, RODATA_LEN,
    hx, rel32, make_cert_bytes, rebind, cert_with_byte_rebind,
    base_cert_and_elf, build_base5_elf, base5_specs, base_rodata, base_dynamic,
    p_one_touch_elf, p_two_touch_elf, p_plain_drop_elf, p_jmp_to_touch_elf,
    make_room_elf, push_ret_elf, misaligned_call_elf, redzone_with_call_elf,
    redzone_no_call_elf, fp_unknown_elf, dynamic_site_elf, sub_rsp_reg_elf,
    access_above_entry_elf, memcall_elf, opt_main_variant_elf,
    f_with_leading_nop_elf, simple_one_func_elf,
)

from certcheck.analyzer import AnalyzerFailure, FuncSpec, analyze, _default_budget
from certcheck.canonical import (
    Budget, DynEntry, FuncCert, PcEntry, ProbeWitness, parse_cert, serialize_cert,
)
from certcheck.checker import (
    check, MAX_PHI, MAX_THRESHOLD, RESERVE, MAX_TARGETS,
)
from certcheck.elf import parse_elf

TEXT_OFF = elfbuild.TEXT_OFF


def ser(c):
    return serialize_cert(c)


def modify_func(cert, mid, fn):
    return replace(cert, functions=[fn(f) if f.mir_id == mid else f for f in cert.functions])


def pc_index(f, pc):
    for i, p in enumerate(f.pcs):
        if p.pc == pc:
            return i
    raise KeyError(hex(pc))


def set_pc(cert, mid, pc_addr, **kw):
    def fn(f):
        pcs = list(f.pcs)
        i = pc_index(f, pc_addr)
        pcs[i] = replace(pcs[i], **kw)
        return replace(f, pcs=pcs)
    return modify_func(cert, mid, fn)


def set_probes(cert, mid, probes):
    return modify_func(cert, mid, lambda f: replace(f, probes=probes))


def set_budget(cert, **kw):
    return replace(cert, budget=replace(cert.budget, **kw))


def patch(elf, off, data):
    b = bytearray(elf)
    b[off:off + len(data)] = data
    return bytes(b)


class Base(unittest.TestCase):
    def assertReject(self, v, code, msg=""):
        self.assertFalse(v.accepted, f"expected reject {code}, got ACCEPT {msg}")
        self.assertEqual(v.code, code, f"expected {code}, got {v.code} ({v.detail}) {msg}")

    def assertAccept(self, v, msg=""):
        self.assertTrue(v.accepted, f"expected ACCEPT, got {v.code}: {v.detail} {msg}")


# =========================================================================== positives

class TestPositives(Base):
    def test_P1_base_fixture_accepts(self):
        elf, cert, cb = base_cert_and_elf()
        v = check(elf, cb)
        self.assertAccept(v)
        self.assertEqual(v.meta["phi"], {0: 32, 1: 48, 2: 8, 3: 44})
        self.assertEqual(v.meta["w_max"], 48)
        self.assertEqual(v.meta["reserve"], 4112)

    def test_P2_worked_example_bytes_and_hand_calculation(self):
        """Design section 1.7: f is 38 bytes, entry 0x401100, phi(f)=48."""
        elf, cert, cb = base_cert_and_elf()
        f = [x for x in cert.functions if x.mir_id == 1][0]
        self.assertEqual((f.entry, f.size, f.frame_bound), (0x401100, 38, 48))
        self.assertEqual([p.pc for p in f.pcs],
                         [0x401100, 0x401101, 0x401104, 0x401108, 0x40110d, 0x401114,
                          0x401117, 0x40111e, 0x401120, 0x401124, 0x401125])
        self.assertEqual((f.pcs[7].lo, f.pcs[7].hi, f.pcs[7].targets), (40, 40, [2]))

    def test_P3_alias_two_ids_one_entry_accepts(self):
        """A12: ICF alias ids 2 and 4 at 0x401200; targets list both."""
        elf, cert, cb = base_cert_and_elf(include_alias=True)
        self.assertAccept(check(elf, cb))

    def test_P4_red_zone_without_call_accepts(self):
        """A22 half 2: red-zone store without a call is accepted when phi covers it."""
        elf, specs = redzone_no_call_elf()
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 32)
        self.assertAccept(check(elf, cb))

    def test_P5_probe_explicit_one_touch_accepts(self):
        elf, specs = p_one_touch_elf()
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        self.assertEqual(len(cert.functions[0].probes), 1)
        self.assertEqual(cert.functions[0].probes[0].ks, [4096])
        self.assertAccept(check(elf, cb, probe_policy="explicit"))

    def test_P6_probe_explicit_two_touches_accepts(self):
        elf, specs = p_two_touch_elf()
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        self.assertEqual(cert.functions[0].probes[0].ks, [2048, 4096])
        self.assertAccept(check(elf, cb, probe_policy="explicit"))

    def test_P7_plain_drop_accepted_under_claim_policy(self):
        """A24 positive half."""
        elf, specs = p_plain_drop_elf()
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 4096)
        self.assertEqual(cert.functions[0].probes, [])
        self.assertAccept(check(elf, cb, probe_policy="claim"))

    def test_P8_inserted_nop_reanalyzed_accepts(self):
        """A4 positive half: nop inserted at f entry, fresh certificate accepts."""
        elf, specs = f_with_leading_nop_elf()
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[1].size, 39)
        self.assertAccept(check(elf, cb))

    def test_P9_opt_variant_reanalyzed_accepts(self):
        """A32 positive half: -O3-style main reanalyzed accepts."""
        elf, specs = opt_main_variant_elf()
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb))

    def test_P10_memcall_pointer_slot_accepts(self):
        elf, specs = memcall_elf()
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 16)
        self.assertAccept(check(elf, cb))

    def test_P11_sections_ignored_accepts(self):
        """A13: garbage section header fields are ignored; symbols are never read."""
        elf, cert, cb = base_cert_and_elf()
        e2 = bytearray(elf)
        struct.pack_into("<Q", e2, 40, 0x200)   # e_shoff
        struct.pack_into("<H", e2, 58, 64)      # e_shentsize
        struct.pack_into("<H", e2, 60, 7)       # e_shnum
        struct.pack_into("<H", e2, 62, 1)       # e_shstrndx
        e2 = bytes(e2)
        self.assertAccept(check(e2, rebind(cert, e2)))

    def test_P12_budget_corrected_arithmetic_accepts(self):
        """E_rt >= 16 (not including reserve); threshold = B_root + E_rt + E_sig."""
        elf, cert, cb = base_cert_and_elf()
        B = 1 << 20
        for (ert, esig) in ((16, 0), (4128, 0), (16, 1000), (100, 7)):
            c = set_budget(cert, B_root=B, E_rt=ert, E_sig=esig, reserve=4112,
                           threshold=B + ert + esig)
            self.assertAccept(check(elf, ser(c)), f"E_rt={ert} E_sig={esig}")

    def test_P13_bracketed_rbp_tracking_and_pop_rbp(self):
        """A certificate with rbp_lo/rbp_hi claims and pop rbp -> Top is accepted."""
        elf, specs = simple_one_func_elf(hx("55 4889e5 488b4510 5d c3"))  # push; mov rbp,rsp; mov rax,[rbp+16]; pop rbp; ret
        # manually claim rbp: pc0 Top; pc1..(pc4) rbp [8,8] where rbp = rsp+? rbp equals rsp at depth 8 -> rbp depth 8
        body = hx("55 4889e5 488b4510 5d c3")
        # pcs: 0x401000(push), 1(mov rbp,rsp), 4(mov rax,[rbp+16]), 8(pop rbp), 9(ret)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=len(body), frame_bound=16, pcs=[
            dict(pc=MAIN, lo=0, hi=0),
            dict(pc=MAIN + 1, lo=8, hi=8),
            dict(pc=MAIN + 4, lo=8, hi=8, rbp_lo=8, rbp_hi=8),
            dict(pc=MAIN + 8, lo=8, hi=8, rbp_lo=8, rbp_hi=8),
            dict(pc=MAIN + 9, lo=0, hi=0),
        ])])
        # access at pc4: rbp depth 8, disp +16 -> hiD = 8-16 = -8; load, hiD+8 = 0 <= 16 -> ok (load above entry allowed)
        self.assertAccept(check(elf, cb))

    def test_P15_conditional_branch_intra_and_jump_table(self):
        """Jcc intra-function edges and an intra-function jump-table JmpInd target."""
        # Jcc: test rax,rax; je +1 -> pc6; nop at pc5; ret at pc6
        body = hx("4885c0") + hx("7401") + hx("90") + hx("c3")
        elf, specs = simple_one_func_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 8)
        self.assertAccept(check(elf, cb), "jcc")

        # jump-table: jmp qword [rip+slot] -> intra-function pc6; nop; ret
        jbody = hx("ff25") + rel32(MAIN, MAIN + 6, PTR_SLOT) + hx("90c3")
        rodata = bytearray(16)
        rodata[0:8] = struct.pack("<Q", MAIN + 6)
        jelf = build_elf(text=place_text(0x100, [(MAIN, jbody)]), rodata=bytes(rodata))
        cbj = make_cert_bytes(jelf, [dict(mir_id=0, entry=MAIN, size=len(jbody), frame_bound=8, pcs=[
            dict(pc=MAIN, lo=0, hi=0, targets=[0]),
            dict(pc=MAIN + 6, lo=0, hi=0),
            dict(pc=MAIN + 7, lo=0, hi=0)])])
        self.assertAccept(check(jelf, cbj), "jump table")
        # removing the containing function id from targets -> target_closure
        cbj2 = make_cert_bytes(jelf, [dict(mir_id=0, entry=MAIN, size=len(jbody), frame_bound=8, pcs=[
            dict(pc=MAIN, lo=0, hi=0, targets=[]),  # empty -> indirect_empty
            dict(pc=MAIN + 6, lo=0, hi=0),
            dict(pc=MAIN + 7, lo=0, hi=0)])])
        self.assertReject(check(jelf, cbj2), "indirect_empty")

    def test_P16_explicit_probe_witness_wrong_order_paths(self):
        elf, specs = p_two_touch_elf()
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        w = cert.functions[0].probes[0]
        # touch list non-consecutive -> probe_order
        bad = replace(w, touch_pcs=[MAIN, MAIN + 2], ks=[2048, 4096])
        self.assertReject(check(elf, ser(set_probes(cert, 0, [bad])), probe_policy="explicit"), "probe_order")
        # witness on a pc that is not a lowering (while the true drop stays covered) -> probe_unexpected
        bad2 = replace(w, drop_pc=MAIN)
        self.assertReject(check(elf, ser(set_probes(cert, 0, [bad2, w])), probe_policy="explicit"),
                          "probe_unexpected")
        # probes list not ascending -> probe_order
        c = set_probes(cert, 0, [w, replace(w, drop_pc=w.drop_pc - 1)])
        self.assertReject(check(elf, ser(c), probe_policy="explicit"), "probe_order")

    def test_P14_dynamic_scope_hull_accepts(self):
        """Stage-L1 dynamic site listed with a verifiable rodata_const witness."""
        elf, specs = dynamic_site_elf(word_value=1024)
        body_len = specs[0].size
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=body_len, frame_bound=4096,
            pcs=[dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=4096)],
            dynamic=[dict(pc=MAIN, kind="scope", max_delta=4096, witness="rodata_const", source=PTR_SLOT)])])
        self.assertAccept(check(elf, cb))


# =========================================================================== A1-A32

class TestAttackTable(Base):
    def setUp(self):
        self.elf, self.cert, self.cb = base_cert_and_elf()

    # ---- A1
    def test_A1_patch_sub_rsp_imm8(self):
        e2 = patch(self.elf, TEXT_OFF + 0x107, b"\x7f")  # sub rsp,0x20 -> sub rsp,0x7f in f
        self.assertReject(check(e2, self.cb), "hash_mismatch", "old cert")
        self.assertReject(check(e2, rebind(self.cert, e2)), "interval_inconsistent", "rehashed")

    def test_A1b_patch_sub_rsp_imm32_to_0x2000(self):
        body = hx("4881ec20000000") + hx("4883c420") + hx("c3")
        elf, specs = simple_one_func_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 32)
        e2 = patch(elf, TEXT_OFF + 3, struct.pack("<i", 0x2000))  # imm32 0x20 -> 0x2000
        self.assertReject(check(e2, cb), "hash_mismatch")
        self.assertReject(check(e2, rebind(cert, e2)), "interval_inconsistent")

    # ---- A2
    def test_A2_patch_direct_call_target(self):
        call_pc = MAIN + 13
        rel_off = TEXT_OFF + (call_pc - MAIN) + 1
        e2 = patch(self.elf, rel_off, struct.pack("<i", 0x401050 - (call_pc + 5)))
        self.assertReject(check(e2, self.cb), "hash_mismatch")
        self.assertReject(check(e2, rebind(self.cert, e2)), "target_unknown")

    # ---- A3
    def test_A3_explicit_probe_deleted(self):
        elf, specs = p_one_touch_elf()
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        drop_pc = MAIN + 8
        # remove witness -> probe_missing
        self.assertReject(check(elf, ser(set_probes(cert, 0, [])), probe_policy="explicit"), "probe_missing")
        # corrupt touch_pcs -> probe_order
        bad = replace(cert.functions[0].probes[0], touch_pcs=[drop_pc])
        self.assertReject(check(elf, ser(set_probes(cert, 0, [bad])), probe_policy="explicit"), "probe_order")
        # explicit certificate presented under claim policy -> probe_unexpected
        self.assertReject(check(elf, cb, probe_policy="claim"), "probe_unexpected")

    # ---- A4
    def test_A4_insert_nop_and_shift_pcs(self):
        # byte change old cert -> hash_mismatch (A4 pre-registered half)
        e2, specs2 = f_with_leading_nop_elf()
        self.assertReject(check(e2, self.cb), "hash_mismatch")
        # rehash only, pcs unchanged -> decoded pc missing at 0x401102
        self.assertReject(check(e2, rebind(self.cert, e2)), "missing_pc")
        # fresh certificate accepts (positive half in TestPositives)
        # cert-only pc shift (no byte change): move pcs[1] of main 0x401001 -> 0x401002
        c = set_pc(self.cert, 0, MAIN + 1, pc=MAIN + 2)
        self.assertReject(check(self.elf, ser(c)), "missing_pc")

    # ---- A5
    def test_A5_swap_frame_bounds(self):
        # ids 1 (phi 48) and 3 (phi 44); f under-approximated at 44 -> call slot 40+8
        c = replace(self.cert, functions=[
            replace(f, frame_bound=44) if f.mir_id == 1 else
            (replace(f, frame_bound=48) if f.mir_id == 3 else f)
            for f in self.cert.functions])
        v = check(self.elf, ser(c))
        self.assertReject(v, "frame_bound")
        # the unswapped certificate still accepts
        self.assertAccept(check(self.elf, self.cb))

    # ---- A6
    def test_A6_certificate_from_another_build(self):
        e2, _ = opt_main_variant_elf()
        self.assertReject(check(e2, self.cb), "hash_mismatch")

    # ---- A7
    def test_A7_truncated_elf(self):
        for frac in (0.5, 0.9):
            n = int(len(self.elf) * frac)
            e2 = self.elf[:n]
            cb2 = cert_with_byte_rebind(self.cb, e2)
            self.assertReject(check(e2, cb2), "elf_bounds", f"trunc {frac}")
            self.assertReject(check(e2, self.cb), "hash_mismatch", f"trunc old cert {frac}")

    # ---- A8
    def test_A8_jmp_into_middle_of_instruction(self):
        body = hx("4889e5") + hx("ebfc")   # mov rbp,rsp (len 3); jmp -4 -> target pc 1 (middle)
        elf, specs = simple_one_func_elf(body)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=5, frame_bound=8,
            pcs=[dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 3, lo=0, hi=0)])])
        self.assertReject(check(elf, cb), "decode_mid")

    # ---- A9
    def test_A9_irelative(self):
        e2 = build_base5_elf(rela_type=elfbuild.R_X86_64_IRELATIVE)
        self.assertReject(check(e2, rebind(self.cert, e2)), "ifunc")

    # ---- A10
    def test_A10_init_array(self):
        e2 = build_base5_elf(dynamic_extra=[(elfbuild.DT_INIT_ARRAY, PTR_SLOT),
                                            (elfbuild.DT_INIT_ARRAYSZ, 8)])
        self.assertReject(check(e2, rebind(self.cert, e2)), "init_code")

    # ---- A11
    def test_A11_writable_text(self):
        e2 = build_base5_elf(text_flags=elfbuild.PF_R | elfbuild.PF_W | elfbuild.PF_X)
        self.assertReject(check(e2, rebind(self.cert, e2)), "writable_text")
        e3 = build_base5_elf(dynamic_extra=[(elfbuild.DT_TEXTREL, 0)])
        self.assertReject(check(e3, rebind(self.cert, e3)), "writable_text")

    # ---- A12
    def test_A12_icf_alias(self):
        # positive: include alias ids 2 and 4 at one entry (0x401200); targets [2,4]
        elf, cert, cb = base_cert_and_elf(include_alias=True)
        self.assertAccept(check(elf, cb))
        # register-indirect call rax has no static slot closure in V: targets [2] is
        # well-formed and accepted; alias coverage is an L2.dyn/Cover obligation.
        c = set_pc(cert, 1, 0x40111E, targets=[2])
        self.assertAccept(check(elf, ser(c)))
        # memory-indirect closure with an alias is covered in A17 (memcall fixture)

    # ---- A13
    def test_A13_stripped_symbols(self):
        # fixture has no section headers / symbol table; garbage section fields ignored
        e2 = bytearray(self.elf)
        struct.pack_into("<Q", e2, 40, 0x200)
        struct.pack_into("<H", e2, 60, 3)
        e2 = bytes(e2)
        self.assertAccept(check(e2, rebind(self.cert, e2)))

    # ---- A14
    def test_A14_huge_targets_array_resource_limit(self):
        # over the 65536 targets-per-site cap; a 10^6-entry variant behaves identically
        # (caps are checked before canonical re-serialization/closure)
        huge = b'"targets":[' + b",".join(str(i).encode() for i in range(1, MAX_TARGETS + 2)) + b"]"
        cb2 = self.cb.replace(b'"targets":[2]', huge)
        self.assertReject(check(self.elf, cb2), "resource_limit")

    # ---- A15
    def test_A15_lo_plus_minus_one(self):
        # f pc 0x401108 claimed [40,40]; +1 lo -> predecessor containment fails
        c = set_pc(self.cert, 1, 0x401108, lo=41)
        self.assertReject(check(self.elf, ser(c)), "interval_inconsistent", "+1")
        # -1 lo, hi stays 40 -> pc at 0x401108 out [39,40] does not fit next [40,40]
        c = set_pc(self.cert, 1, 0x401108, lo=39)
        self.assertReject(check(self.elf, ser(c)), "interval_inconsistent", "-1")

    # ---- A16
    def test_A16_targets_empty(self):
        c = set_pc(self.cert, 1, 0x40111E, targets=[])
        self.assertReject(check(self.elf, ser(c)), "indirect_empty")
        # also missing targets field
        c2 = modify_func(self.cert, 1, lambda f: replace(f, pcs=[
            replace(p, targets=None) if p.pc == 0x40111E else p for p in f.pcs]))
        self.assertReject(check(self.elf, ser(c2)), "indirect_empty")

    # ---- A17
    def test_A17_target_omitted_closure(self):
        elf, specs = memcall_elf()
        cert, cb = analyze(elf, specs, 0, hints={MAIN + 1: [1, 2]})
        call_pc = MAIN + 1
        self.assertAccept(check(elf, cb))
        # remove the true target id 1 from targets while slot [0x402000] -> 0x401200 (id 1)
        c = set_pc(cert, 0, call_pc, targets=[2])
        self.assertReject(check(elf, ser(c)), "target_closure")
        # targets [1] alone accepted (slot resolves to id 1)
        c2 = set_pc(cert, 0, call_pc, targets=[1])
        self.assertAccept(check(elf, ser(c2)))

    # ---- A18
    def test_A18_frame_bound_47(self):
        c = modify_func(self.cert, 1, lambda f: replace(f, frame_bound=47))
        self.assertReject(check(self.elf, ser(c)), "frame_bound")

    # ---- A19
    def test_A19_add_rsp_over_restore(self):
        # add rsp,0x20 at 0x401012 -> add rsp,0x21 (imm byte at text offset 0x15)
        e2 = patch(self.elf, TEXT_OFF + 0x15, b"\x21")
        self.assertReject(check(e2, self.cb), "hash_mismatch")
        self.assertReject(check(e2, rebind(self.cert, e2)), "rsp_underflow")

    # ---- A20
    def test_A20_ret_at_depth_8(self):
        elf, specs = push_ret_elf()
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=2, frame_bound=16,
            pcs=[dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 1, lo=8, hi=8)])])
        self.assertReject(check(elf, cb), "ret_offset")

    # ---- A21
    def test_A21_misaligned_call_depth_32(self):
        elf, specs = misaligned_call_elf()
        cb = make_cert_bytes(elf, [
            dict(mir_id=0, entry=MAIN, size=14, frame_bound=40, pcs=[
                dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 4, lo=32, hi=32),
                dict(pc=MAIN + 9, lo=32, hi=32), dict(pc=MAIN + 13, lo=0, hi=0)]),
            dict(mir_id=1, entry=0x401100, size=1, frame_bound=8, pcs=[dict(pc=0x401100, lo=0, hi=0)]),
        ])
        self.assertReject(check(elf, cb), "align")

    # ---- A22
    def test_A22_red_zone_with_call(self):
        elf, specs = redzone_with_call_elf()
        cb = make_cert_bytes(elf, [
            dict(mir_id=0, entry=MAIN, size=13, frame_bound=32, pcs=[
                dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 1, lo=8, hi=8),
                dict(pc=MAIN + 6, lo=8, hi=8), dict(pc=MAIN + 11, lo=8, hi=8),
                dict(pc=MAIN + 12, lo=0, hi=0)]),
            dict(mir_id=1, entry=0x401100, size=1, frame_bound=8, pcs=[dict(pc=0x401100, lo=0, hi=0)]),
        ])
        self.assertReject(check(elf, cb), "red_zone_call")

    # ---- A23
    def test_A23_makeroom_window(self):
        elf, specs = make_room_elf()
        cert, cb = analyze(elf, specs, 0)
        v = check(elf, cb)
        self.assertReject(v, "window_exceeded")
        self.assertEqual(v.at, (0, MAIN))

    # ---- A24
    def test_A24_plain_drop_explicit_missing(self):
        elf, specs = p_plain_drop_elf()
        cert, cb = analyze(elf, specs, 0)
        self.assertAccept(check(elf, cb, probe_policy="claim"))
        self.assertReject(check(elf, cb, probe_policy="explicit"), "probe_missing")

    # ---- A25
    def test_A25_probe_non_monotone_and_gap(self):
        elf, specs = p_two_touch_elf()
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        w = cert.functions[0].probes[0]
        drop_pc = w.drop_pc
        bad1 = replace(w, ks=[4096, 4095])
        self.assertReject(check(elf, ser(set_probes(cert, 0, [bad1])), probe_policy="explicit"),
                          "probe_order")
        bad2 = replace(w, ks=[2048, 6200])
        self.assertReject(check(elf, ser(set_probes(cert, 0, [bad2])), probe_policy="explicit"),
                          "probe_gap")

    # ---- A26
    def test_A26_jmp_into_probe_sequence(self):
        elf, specs = p_jmp_to_touch_elf()
        cert, cb = analyze(elf, specs, 0, probe_policy="explicit")
        v = check(elf, cb, probe_policy="explicit")
        self.assertReject(v, "probe_predecessor")
        self.assertEqual(v.at, (0, MAIN + 12))

    # ---- A27
    def test_A27_budget_mutations(self):
        B = self.cert.budget.B_root
        for kw in (dict(reserve=0),
                   dict(threshold=self.cert.budget.threshold + 1),
                   dict(E_rt=15)):
            c = set_budget(self.cert, **kw)
            self.assertReject(check(self.elf, ser(c)), "budget_mismatch", str(kw))
        # overflow >= 2^63
        c = set_budget(self.cert, B_root=MAX_THRESHOLD, E_rt=16, E_sig=0,
                       threshold=MAX_THRESHOLD + 16)
        self.assertReject(check(self.elf, ser(c)), "budget_mismatch", "overflow")
        # B_root > MAX_B (2^40)
        c = set_budget(self.cert, B_root=(1 << 40) + 1, threshold=(1 << 40) + 1 + 16)
        self.assertReject(check(self.elf, ser(c)), "budget_mismatch", "B_root cap")

    # ---- A28
    def test_A28_rbp_unknown_after_pop(self):
        elf, specs = fp_unknown_elf()
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=10, frame_bound=16, pcs=[
            dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 1, lo=8, hi=8),
            dict(pc=MAIN + 4, lo=8, hi=8), dict(pc=MAIN + 5, lo=0, hi=0),
            dict(pc=MAIN + 9, lo=0, hi=0)])])
        v = check(elf, cb)
        self.assertReject(v, "fp_unknown")
        self.assertEqual(v.at, (0, MAIN + 5))

    # ---- A29
    def test_A29_sub_rsp_rax_no_dynamic(self):
        elf, specs = sub_rsp_reg_elf()
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=4, frame_bound=8,
            pcs=[dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 3, lo=0, hi=0)])])
        self.assertReject(check(elf, cb), "unsupported_rsp")

    # ---- A30
    def test_A30_noncanonical_json(self):
        # extra space
        b1 = self.cb.replace(b'"format":"rq1-stack-cert/1"', b'"format": "rq1-stack-cert/1"', 1)
        self.assertReject(check(self.elf, b1), "noncanonical", "space")
        # trailing newline
        self.assertReject(check(self.elf, self.cb + b"\n"), "noncanonical", "newline")
        # wrong key order inside image
        h = self.cert.image.sha256.encode()
        old = b'"image":{"sha256":"' + h + b'","size":16384}'
        new = b'"image":{"size":16384,"sha256":"' + h + b'"}'
        b2 = self.cb.replace(old, new, 1)
        self.assertNotEqual(b2, self.cb)
        self.assertReject(check(self.elf, b2), "noncanonical", "key order")
        # scientific number -> float -> malformed
        b3 = self.cb.replace(b'"size":16384', b'"size":1.6384e4', 1)
        self.assertReject(check(self.elf, b3), "malformed", "scientific number")
        # leading zero -> malformed
        b4 = self.cb.replace(b'"size":16384', b'"size":016384', 1)
        self.assertReject(check(self.elf, b4), "malformed", "leading zero")
        # duplicate key -> malformed
        b5 = self.cb.replace(b'"format":"rq1-stack-cert/1"',
                             b'"format":"rq1-stack-cert/1","format":"rq1-stack-cert/1"', 1)
        self.assertReject(check(self.elf, b5), "malformed", "duplicate key")
        # null / bool in int position
        b6 = self.cb.replace(b'"reserve":4112', b'"reserve":null', 1)
        self.assertReject(check(self.elf, b6), "malformed", "null")

    # ---- A31
    def test_A31_data_byte_changed_outside_code(self):
        # text segment gap byte at 0x401300 is outside all function regions
        e2 = patch(self.elf, TEXT_OFF + 0x300, b"\xab")
        self.assertEqual(len(e2), len(self.elf))
        self.assertReject(check(e2, self.cb), "hash_mismatch")

    # ---- A32
    def test_A32_old_cert_on_opt_image(self):
        e2, specs = opt_main_variant_elf()
        self.assertReject(check(e2, self.cb), "hash_mismatch", "old cert")
        v = check(e2, rebind(self.cert, e2))
        # old 24-byte region does not match the optimized body: pc/region mismatch
        self.assertIn(v.code, ("extra_pc", "missing_pc", "decode_overrun", "decode"),
                      "rehashed old cert: pc map mismatch")
        self.assertFalse(v.accepted)
        cert2, cb2 = analyze(e2, specs, 0)
        self.assertAccept(check(e2, cb2), "fresh cert")


# =========================================================================== extra rejection codes

class TestExtraRejects(Base):
    def setUp(self):
        self.elf, self.cert, self.cb = base_cert_and_elf()

    def _single_body_cert(self, body, size=None, pcs=None, phi=8, extra_funcs=None):
        elf, specs = simple_one_func_elf(body)
        size = len(body) if size is None else size
        pcs = pcs if pcs is not None else [dict(pc=MAIN, lo=0, hi=0)]
        funcs = [dict(mir_id=0, entry=MAIN, size=size, frame_bound=phi, pcs=pcs)]
        if extra_funcs:
            funcs.extend(extra_funcs)
        return elf, make_cert_bytes(elf, funcs)

    def test_R_malformed_schema(self):
        b = self.cb.replace(b'"analyzer":', b'"extra":0,"analyzer":', 1)
        self.assertReject(check(self.elf, b), "malformed", "unknown key")
        b = self.cb.replace(b',"probes":[],"dynamic":[]', b'"dynamic":[]', 1)
        self.assertReject(check(self.elf, b), "malformed", "missing key")
        b = self.cb.replace(b'"mir_id":0', b'"mir_id":true', 1)
        self.assertReject(check(self.elf, b), "malformed", "bool for int")
        # rbp_lo without rbp_hi
        b = self.cb.replace(b'{"pc":4198400,"lo":0,"hi":0}', b'{"pc":4198400,"lo":0,"hi":0,"rbp_lo":0}', 1)
        self.assertReject(check(self.elf, b), "malformed", "rbp pair")
        # BOM
        self.assertReject(check(self.elf, b"\xef\xbb\xbf" + self.cb), "malformed", "BOM")

    def test_R_version(self):
        c = replace(self.cert, format="rq1-stack-cert/2")
        self.assertReject(check(self.elf, ser(c)), "version")

    def test_R_duplicate_and_unsorted_ids(self):
        f2 = [f for f in self.cert.functions if f.mir_id == 2][0]
        dup = replace(self.cert, functions=list(self.cert.functions) + [f2])
        # keep canonical ordering? duplicate id 2 appended after 3 -> unsorted first actually
        # duplicate: replace last func with clone of id 2 placed right after id 2
        funcs = list(self.cert.functions)
        dup_list = [funcs[0], funcs[1], funcs[2], replace(funcs[2]), funcs[3]]
        self.assertReject(check(self.elf, ser(replace(self.cert, functions=dup_list))), "duplicate_id")
        unsorted = [funcs[1], funcs[0], funcs[2], funcs[3]]
        self.assertReject(check(self.elf, ser(replace(self.cert, functions=unsorted))), "unsorted_id")

    def test_R_entry_unknown(self):
        c = replace(self.cert, root=replace(self.cert.root, mir_id=9))
        self.assertReject(check(self.elf, ser(c)), "entry_unknown")
        c = replace(self.cert, root=replace(self.cert.root, entry=F))
        self.assertReject(check(self.elf, ser(c)), "entry_unknown")

    def test_R_target_set_and_unknown(self):
        c = set_pc(self.cert, 1, 0x40111E, targets=[2, 2])
        self.assertReject(check(self.elf, ser(c)), "target_set")
        c = set_pc(self.cert, 1, 0x40111E, targets=[3, 2])
        self.assertReject(check(self.elf, ser(c)), "target_set")
        c = set_pc(self.cert, 1, 0x40111E, targets=[9])
        self.assertReject(check(self.elf, ser(c)), "target_unknown")

    def test_R_targets_on_non_indirect(self):
        c = set_pc(self.cert, 1, 0x401108, targets=[2])
        self.assertReject(check(self.elf, ser(c)), "malformed")

    def test_R_missing_pc_and_extra_pc(self):
        c = modify_func(self.cert, 1, lambda f: replace(f, pcs=[p for p in f.pcs if p.pc != 0x401108]))
        self.assertReject(check(self.elf, ser(c)), "missing_pc")
        c = modify_func(self.cert, 1, lambda f: replace(f, pcs=f.pcs[:4] + [PcEntry(pc=0x401109, lo=40, hi=40)] + f.pcs[4:]))
        self.assertReject(check(self.elf, ser(c)), "extra_pc")

    def test_R_interval_domain(self):
        c = set_pc(self.cert, 0, MAIN, lo=2, hi=1)
        self.assertReject(check(self.elf, ser(c)), "interval_domain")
        c = set_pc(self.cert, 0, MAIN, lo=0, hi=49)  # phi(main)=32
        self.assertReject(check(self.elf, ser(c)), "interval_domain")

    def test_R_interval_overflow(self):
        body = hx("4883ec10") + hx("c3")
        elf = self.elf  # not used; build simple
        e2, specs = simple_one_func_elf(body)
        cb = make_cert_bytes(e2, [dict(mir_id=0, entry=MAIN, size=5, frame_bound=MAX_PHI, pcs=[
            dict(pc=MAIN, lo=0, hi=MAX_PHI), dict(pc=MAIN + 4, lo=0, hi=0)])])
        self.assertReject(check(e2, cb), "interval_overflow")

    def test_R_rsp_not_exact_call(self):
        c = set_pc(self.cert, 0, MAIN + 13, lo=24, hi=30)
        # predecessor at 0x401008 is neutral claimed [24,24] -> out fits [24,30]; call exact fails
        self.assertReject(check(self.elf, ser(c)), "rsp_not_exact")

    def test_R_access_above_entry(self):
        elf, cb = self._single_body_cert(hx("48897c2408") + hx("c3"),
                                         pcs=[dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 5, lo=0, hi=0)],
                                         phi=8)
        self.assertReject(check(elf, cb), "access_above_entry")

    def test_R_frame_bound_access(self):
        # f44's [rsp+4] access needs hiD + 8 = 44; lowering phi to 43 is rejected
        c = modify_func(self.cert, 3, lambda f: replace(f, frame_bound=43))
        self.assertReject(check(self.elf, ser(c)), "frame_bound")

    def test_R_frame_bound_below_8(self):
        c = modify_func(self.cert, 2, lambda f: replace(f, frame_bound=7))
        self.assertReject(check(self.elf, ser(c)), "frame_bound")

    def test_R_unsupported_operand(self):
        for body in (hx("89e0") + hx("c3"),              # mov eax,esp (32-bit truncation)
                     hx("488944c400") + hx("c3")):        # mov [rsp+rax*8],rax
            elf, cb = self._single_body_cert(body, pcs=[dict(pc=MAIN, lo=0, hi=0)])
            self.assertReject(check(elf, cb), "unsupported_operand")

    def test_R_unsupported_instr_and_decode(self):
        for body, code in ((hx("c8000000"), "unsupported_instr"),    # enter
                           (hx("c20800"), "unsupported_instr"),      # ret imm16
                           (hx("0f0b"), "unsupported_instr"),        # ud2
                           (hx("0f05"), "unsupported_instr"),        # syscall
                           (hx("cc"), "unsupported_instr"),          # int3
                           (hx("0f12c0"), "unsupported_instr"),      # SSE movhlps outside subset
                           (hx("06"), "decode"),                     # invalid in long mode
                           (hx("ffd8"), "decode")):                  # FF /3 invalid
            elf, cb = self._single_body_cert(body, pcs=[dict(pc=MAIN, lo=0, hi=0)])
            self.assertReject(check(elf, cb), code, body.hex())

    def test_R_decode_overrun(self):
        body = hx("4889e5")  # mov rbp,rsp (3 bytes)
        elf, specs = simple_one_func_elf(body)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=2, frame_bound=8,
            pcs=[dict(pc=MAIN, lo=0, hi=0)])])
        self.assertReject(check(elf, cb), "decode_overrun")

    def test_R_unsupported_rsp_forms(self):
        for body, pcs in ((hx("4889ec") + hx("c3"),
                           [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 3, lo=0, hi=0)]),
                          (hx("5c") + hx("c3"),
                           [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 1, lo=0, hi=0)])):
            elf, cb = self._single_body_cert(body, pcs=pcs)
            self.assertReject(check(elf, cb), "unsupported_rsp", body.hex())
        # sanity accept control: sub rsp,16; add rsp,16; ret
        body = hx("4883ec10") + hx("4883c410") + hx("c3")
        elf, cb = self._single_body_cert(body, pcs=[
            dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 4, lo=16, hi=16),
            dict(pc=MAIN + 8, lo=0, hi=0)], phi=16)
        self.assertAccept(check(elf, cb))

    def test_R_unsupported_instr_before_pc_mismatch(self):
        # decode errors take precedence over missing pcs
        elf, cb = self._single_body_cert(hx("c20800"), pcs=[dict(pc=MAIN, lo=0, hi=0)])
        self.assertReject(check(elf, cb), "unsupported_instr")

    def test_R_budget_math(self):
        B = 1 << 20
        for (ert, esig, reserve, thr, note) in (
            (16, 0, 4112, B + 16 + 0 + 1, "threshold +1"),
            (16, 0, 4111, B + 16, "reserve 4111"),
            (15, 0, 4112, B + 15, "E_rt 15"),
            (16, 0, 4112, B + 16 + 4112, "double-counted reserve in threshold"),
        ):
            c = set_budget(self.cert, B_root=B, E_rt=ert, E_sig=esig, reserve=reserve, threshold=thr)
            self.assertReject(check(self.elf, ser(c)), "budget_mismatch", note)

    def test_R_elf_header_variants(self):
        base_elf = self.elf
        variants = []
        # bad magic
        variants.append(patch(base_elf, 0, b"\x7fELG"))
        # class 32-bit
        e = bytearray(base_elf); e[4] = 1; variants.append(bytes(e))
        # big-endian data
        e = bytearray(base_elf); e[5] = 2; variants.append(bytes(e))
        # e_type = ET_EXEC (2)
        e = bytearray(base_elf); struct.pack_into("<H", e, 16, 2); variants.append(bytes(e))
        # e_machine = 3 (EM_386)
        e = bytearray(base_elf); struct.pack_into("<H", e, 18, 3); variants.append(bytes(e))
        for v in variants:
            cb = cert_with_byte_rebind(self.cb, v)
            self.assertReject(check(v, cb), "elf_header")

    def test_R_elf_bounds_variants(self):
        base_elf = self.elf
        # misaligned PT_LOAD: text p_vaddr +1 (p_vaddr at phdr offset 16; first phdr at 64)
        e = bytearray(base_elf)
        v = struct.unpack_from("<Q", e, 64 + 16)[0]
        struct.pack_into("<Q", e, 64 + 16, v + 1)
        e = bytes(e)
        self.assertReject(check(e, cert_with_byte_rebind(self.cb, e)), "elf_bounds")
        # e_phoff out of file
        e = bytearray(base_elf); struct.pack_into("<Q", e, 32, len(base_elf) + 8)
        e = bytes(e)
        self.assertReject(check(e, cert_with_byte_rebind(self.cb, e)), "elf_bounds")
        # unknown relocation type 99
        e = build_base5_elf(rela_type=99)
        self.assertReject(check(e, rebind(self.cert, e)), "elf_bounds")

    def test_R_interp(self):
        e = build_base5_elf(interp=True)
        self.assertReject(check(e, rebind(self.cert, e)), "interp")

    def test_R_dynamic_needed_and_init(self):
        e = build_base5_elf(dynamic_extra=[(elfbuild.DT_NEEDED, 1)])
        self.assertReject(check(e, rebind(self.cert, e)), "dynamic_needed")
        e = build_base5_elf(dynamic_extra=[(elfbuild.DT_INIT, 0x401000)])
        self.assertReject(check(e, rebind(self.cert, e)), "init_code")
        e = build_base5_elf(dynamic_extra=[(elfbuild.DT_FINI, 0x401000)])
        self.assertReject(check(e, rebind(self.cert, e)), "init_code")

    def test_R_dynamic_entries(self):
        elf, specs = dynamic_site_elf(word_value=2048)
        size = specs[0].size
        base_pcs = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=0)]
        # tls entry -> tls_charge
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=4096, pcs=base_pcs,
            dynamic=[dict(pc=MAIN, kind="tls", max_delta=1024, witness="rodata_const", source=PTR_SLOT)])])
        self.assertReject(check(elf, cb), "tls_charge")
        # rodata word 2048 > max_delta 1024 -> dynamic_witness
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=4096, pcs=base_pcs,
            dynamic=[dict(pc=MAIN, kind="scope", max_delta=1024, witness="rodata_const", source=PTR_SLOT)])])
        self.assertReject(check(elf, cb), "dynamic_witness", "word > max_delta")
        # wrong source address -> dynamic_witness
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=4096, pcs=base_pcs,
            dynamic=[dict(pc=MAIN, kind="scope", max_delta=4096, witness="rodata_const", source=PTR_SLOT + 2)])])
        self.assertReject(check(elf, cb), "dynamic_witness", "bad source")
        # literal witness on a mov rsp,[rip] -> dynamic_witness
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=4096, pcs=base_pcs,
            dynamic=[dict(pc=MAIN, kind="scope", max_delta=4096, witness="literal")])])
        self.assertReject(check(elf, cb), "dynamic_witness", "literal mismatch")
        # source in writable data (not rodata) -> dynamic_witness
        size = specs[0].size
        e2 = build_elf(text=place_text(0x100, [(MAIN, hx("488b25f90f0000") + hx("ebfe"))]),
                       rodata=b"\x00" * 16, data=struct.pack("<Q", 1024) + b"\x00" * 8)
        cb = make_cert_bytes(e2, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=4096, pcs=base_pcs,
            dynamic=[dict(pc=MAIN, kind="scope", max_delta=4096, witness="rodata_const", source=elfbuild.DATA_VA)])])
        self.assertReject(check(e2, cb), "dynamic_witness", "source writable")

    def test_R_unsorted_or_duplicate_dynamic(self):
        elf, specs = dynamic_site_elf(word_value=1024)
        size = specs[0].size
        pcs = [dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 7, lo=0, hi=4096)]
        d = dict(pc=MAIN, kind="scope", max_delta=4096, witness="rodata_const", source=PTR_SLOT)
        cb = make_cert_bytes(elf, [dict(mir_id=0, entry=MAIN, size=size, frame_bound=4096, pcs=pcs,
            dynamic=[d, d])])
        self.assertReject(check(elf, cb), "malformed")

    def test_R_sig_plus_wmax_exceeds_reserve(self):
        # make-room window already caps w_max <= reserve; here E_sig pushes E_sig + W_max over 4112
        elf, specs = make_room_elf()
        cert, cb = analyze(elf, specs, 0)
        # a certificate with a valid small W_max but large E_sig: base fixture has W_max = 48
        c = set_budget(self.cert, E_sig=RESERVE - 10, threshold=self.cert.budget.B_root + 16 + RESERVE - 10)
        self.assertReject(check(self.elf, ser(c)), "window_exceeded")

    def test_R_tail_call_and_rsp_not_exact(self):
        # push rbp; jmp g : tail jmp at depth 8 -> tail_call
        call_bytes = hx("55") + hx("e9") + rel32(MAIN + 1, MAIN + 6, 0x401100)
        elf, specs = simple_one_func_elf(call_bytes + hx("90") * 0, span=0x200)
        # extend ELF text with g at 0x401100
        text = elfbuild.place_text(0x200, [(MAIN, call_bytes), (0x401100, hx("c3"))])
        elf = elfbuild.build_elf(text=text, rodata=b"\x00" * 16)
        cb = make_cert_bytes(elf, [
            dict(mir_id=0, entry=MAIN, size=len(call_bytes), frame_bound=16, pcs=[
                dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 1, lo=8, hi=8)]),
            dict(mir_id=1, entry=0x401100, size=1, frame_bound=8, pcs=[dict(pc=0x401100, lo=0, hi=0)])])
        self.assertReject(check(elf, cb), "tail_call")
        # non-exact at tail jmp -> rsp_not_exact (claimed [8,10]); predecessor push out [8,8] fits
        cb2 = make_cert_bytes(elf, [
            dict(mir_id=0, entry=MAIN, size=len(call_bytes), frame_bound=16, pcs=[
                dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 1, lo=8, hi=10)]),
            dict(mir_id=1, entry=0x401100, size=1, frame_bound=8, pcs=[dict(pc=0x401100, lo=0, hi=0)])])
        self.assertReject(check(elf, cb2), "rsp_not_exact")
        # tail jmp to non-entry -> target_unknown
        bad = hx("55") + hx("e9") + rel32(MAIN + 1, MAIN + 6, 0x401050)
        text = elfbuild.place_text(0x200, [(MAIN, bad), (0x401100, hx("c3"))])
        e3 = elfbuild.build_elf(text=text, rodata=b"\x00" * 16)
        cb3 = make_cert_bytes(e3, [
            dict(mir_id=0, entry=MAIN, size=len(bad), frame_bound=16, pcs=[
                dict(pc=MAIN, lo=0, hi=0), dict(pc=MAIN + 1, lo=8, hi=8)]),
            dict(mir_id=1, entry=0x401100, size=1, frame_bound=8, pcs=[dict(pc=0x401100, lo=0, hi=0)])])
        self.assertReject(check(e3, cb3), "target_unknown")

    def test_R_overlap_function_region(self):
        # another function entry inside f's [0x401100, 0x401100+38)
        c = replace(self.cert, functions=list(self.cert.functions) + [
            FuncCert(mir_id=4, entry=0x401110, size=1, frame_bound=8,
                     pcs=[PcEntry(pc=0x401110, lo=0, hi=0)], probes=[], dynamic=[])])
        self.assertReject(check(self.elf, ser(c)), "decode_mid")

    def test_R_window_exceeded_via_guard_reset_small(self):
        # sub rsp,0x1000; cmp rsp,r15; jb trap(outside); add rsp,0x1000; ret -> within reserve, accepts
        body = (hx("4881ec00100000")      # sub rsp,0x1000  len 7
                + hx("4c39fc")            # cmp rsp,r15     len 3 -> pc10
                + hx("7208")              # jb +8 -> pc16+8=0x401018 outside (size 20? compute)
                + hx("4881c400100000")    # add rsp,0x1000  len 7 -> pc12..19
                + hx("c3"))               # pc19 ret, size 20 -> region [0x401000,0x401014)
        # layout: pc0 len7; pc7 cmp len3 -> pc10 jb len2 -> next pc12; target=12+8=20 >= 20 outside region ✓
        body = (hx("4881ec00100000") + hx("4c39fc") + hx("7208")
                + hx("4881c400100000") + hx("c3"))
        elf, specs = simple_one_func_elf(body)
        cert, cb = analyze(elf, specs, 0)
        self.assertEqual(cert.functions[0].frame_bound, 4096)
        self.assertAccept(check(elf, cb))

    def test_R_window_accumulates_without_guard(self):
        # sub rsp,0x1000 twice before any guard -> 8192 > 4112 -> window_exceeded
        body = (hx("4881ec00100000") + hx("4881ec00100000")
                + hx("4881c400100000") + hx("4881c400100000") + hx("c3"))
        elf, specs = simple_one_func_elf(body)
        cert, cb = analyze(elf, specs, 0)
        v = check(elf, cb)
        self.assertReject(v, "window_exceeded")


if __name__ == "__main__":
    unittest.main()
