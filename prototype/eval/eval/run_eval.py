#!/usr/bin/env python3
"""RQ1 gated evaluation harness (dry-run, M1): E1'-E12' matrix as artifacts allow.

Stdlib only. Executes:
  * prototype/budget -- P0-P3 threshold checks, phi hash, grammar/guard rejects, 27-test suite;
  * prototype/cert-checker -- 218-test suite, 32-case attack table A1-A32, 16 positive/policy
    fixtures P1-P16, captured per-row expected vs actual codes;
  * captured toy RattleStack check output (753 declarations, 15 modules; antt NOT invoked);
  * blocked-on-artifact rows for E1'/E2'/E3'/E4'-real/E5'/E6'-configs/E7'-real ELF/E8'/E9'/
    E10'/E11' handshake H-1..H-10/E12' full artifact, with explicit reasons.

Writes out/results.json and (via make_manifest.py) out/manifest.json + out/manifest.yaml.
All outputs are labelled dry-run and are NOT paper evaluation results.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
import unittest
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

EXP_ORDER = ["E1'", "E2'", "E3'", "E4'", "E5'", "E6'", "E7'", "E8'", "E9'", "E10'", "E11'", "E12'"]
SUB_ENV = {
    "PYTHONHASHSEED": "0",
    "SOURCE_DATE_EPOCH": "1700000000",
    "PYTHONIOENCODING": "utf-8",
}


# --------------------------------------------------------------------------- hashing / subprocess


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str | None:
    return sha256_bytes(path.read_bytes()) if path.is_file() else None


def sha256_tree(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.sha256()
    files = sorted(
        p for p in path.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"
    )
    for p in files:
        h.update(p.relative_to(path).as_posix().encode("utf-8"))
        h.update(b"\0")
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def make_env() -> dict:
    env = dict(os.environ)
    env.update(SUB_ENV)
    return env


def run_cmd(args: list[str], cwd: Path, timeout: int = 120) -> tuple[int, str, str]:
    proc = subprocess.run(
        args, cwd=str(cwd), env=make_env(), capture_output=True,
        text=True, encoding="utf-8", errors="replace", timeout=timeout,
    )
    return proc.returncode, proc.stdout, proc.stderr


def cmd_display(args: list[str]) -> str:
    out = []
    for a in args:
        if any(c in a for c in ' \t"') or a in ("≤", "→"):
            out.append('"' + a.replace('"', '\\"') + '"')
        else:
            out.append(a)
    return " ".join(out)


# --------------------------------------------------------------------------- row helpers


def make_row(rid, exp, description, command, inputs, expected, actual, status,
             artifact_hash=None, reason=None):
    return {
        "id": rid,
        "experiment": exp,
        "description": description,
        "command": command,
        "inputs": inputs,
        "expected": expected,
        "actual": actual,
        "status": status,
        "artifact_hash": artifact_hash,
        "reason": reason,
    }


def blocked_row(rid, exp, description, command, inputs, expected, reason):
    return make_row(
        rid, exp, description, command, inputs, expected, f"blocked: {reason}",
        "blocked", artifact_hash=None, reason=reason,
    )


R_NO_RATTLE = (
    "no compiled Rattle binary (only antt.exe exists under D:\\rq1-work\\target); "
    "no real x86-64 ELF from the Rattle backend; analyzer/verifier (build/interface/"
    "contracts/theorem/verdict/logic) pipeline and codegen configs absent"
)


# --------------------------------------------------------------------------- matrix static data

MICRO = [
    ("M1", "rec-linear", "f(n)=if n==0 {0} else {f(n-1)+1}; n in {10,100,1k,10k}; recursion/Allow/Measure/frame-per-call",
     "phi~32-64B; B_min(n)~n*phi+64; rel err <=5% vs HWM_res; monotone in n; reject at B_min-1"),
    ("M2", "rec-tree", "binary tree traversal depth d in {10,15,20}; data-dependent recursion",
     "B_min~d*phi; scales with d; no constant accept; reject at B_min-1"),
    ("M3", "mutual", "f->g->f (3 functions); depth n in {10,100,1k}; mutual recursion/call cycle",
     "cycle reported; B_min linear; no free restore"),
    ("M4", "deep-chain", "256 generated functions f0->...->f255; call-graph sum/inlining",
     "B_min=sum phi at Dev; smaller if -O3 --whole-program inlines; cert valid all configs; TableAgree rechecked"),
    ("M5", "large-frame", "[u8; N] local kept live; N in {1024,4095,4096,4097,8192,64Ki,1Mi,8Mi,16Mi}",
     "phi within 64B of N+overhead; probe obligation iff N>=4096; reject without probe at N>=4096; reject at B<phi"),
    ("M6", "dyn-scope", "nested for_scope sizes 1024,2048,4096; 1-3 scopes; cumulative H_dynstack",
     "reject with class if unsupported (never silent accept); else HWM_res within 5%"),
    ("M7", "indirect-k", "table of k functions, frames 32..4096; k in {2,8,64}; indirect target set rho",
     "card(T)=k; no missing target; B_min within 2x of all-targets max; closure holds every execution"),
    ("M8", "dyn-trait", "trait with 2 impls, one large frame; dyn dispatch/witness table",
     "card(T)=2; both targets present; B_min uses max not average"),
    ("M9", "generic-2", "generic f<T> instantiated at u8 and [u8;8192]; generic witness/table",
     "card(T)=2; both instantiations in T; no monomorphization escape"),
    ("M10", "tls", "thread_local 4KiB accessed at depth 10; 1-2 TLS vars; find_thread_local",
     "reject if unsupported; else phi>=observed, no crash, no per-call TLS frame charged"),
    ("M11", "drop-list", "linked list of 10k nodes with recursive Drop; 1k/10k nodes",
     "accept with linear B_min or reject; no silent accept at constant B"),
    ("M12", "sig", "SIGUSR1 handler with 4KiB local; raise at depth 100; SA_ONSTACK off/on; AVX-512 variant",
     "handshake reserves E_sig or subscription rejected; SA_ONSTACK rejected"),
    ("M13", "tail", "last action self-call; n in {10,100,1k}; tail-call jmp/frame elision",
     "if jmp, no frame growth; cert matches HWM_res; do not assume a call frame"),
    ("M14", "vDSO", "clock_gettime 1000x at depth 10; 1/1000 calls; reserve=4112; user-code path",
     "pre-main <=4088 covered by reserve; user-code clock_gettime needs 4096 pseudo-frame charge or routing; measured touched <=4088"),
    ("M15", "argv-env", "main with env -i vs 1MiB env; 1 vs 10k argv; BYTES_ABOVE_PATH=9216",
     "B_min stable +/-1 page; refusals recorded separately; BYTES_ABOVE_PATH not in below-entry E_rt"),
    ("M16", "probe-boundary", "two arms: toy sub rsp,N + write [rsp]; real in-span/claim_stack shape; N in {4095,4096,4097,8192,16384}",
     "expected verdict per N/arm; no skipped-page accept; corrected L2.probe in-span + pre-check window"),
    ("M17", "push-loop", "push in a 1000-iteration loop; 10/1000",
     "reject (unbounded rsp decrease) or bound by loop count; if accepted cert includes loop bound"),
    ("M18", "alloca-sym", "for_scope(n) with n from input; n=0,1,4096,1Mi",
     "no constant accept for unbounded n; reject with class dynamic"),
    ("M19", "frame-align", "frames 8,16,24,4088,4096,4104; alignment/return slot",
     "phi=size+8+alignment within 8B; no off-by-one at page boundary"),
    ("M20", "init", "constructor/_init with 8MiB frame (if build supports); pre-main DT_INIT/init_array",
     "reject or cover; never accept a pre-main frame outside E_rt"),
    ("M21", "probe-contract", "rt_sigprocmask(3,rbx,0,8) at mapped vs unmapped address; 2 variants",
     "mmap page => -EINVAL; munmap => -EFAULT; else probe broken/no-op and fallback required"),
    ("M22", "move-first-window", "signal delivered after MakeRoom/OpenFrame moves rsp before CheckStack; 4 window sizes",
     "window <= reserve or test-first; else fail and add/bound window"),
    ("M23", "ctor-tls", "static constructor/init_array frame + TLS access at startup; 1 ctor, 1 TLS var",
     "covered by E_rt/locals_size or syntactically excluded; never accept uncovered pre-main frame outside E_rt"),
]

REAL = [
    ("R1", "zlib", "existing rattle/examples (confirmed at 3237c14) ~3k LOC; compress/decompress 1MiB",
     "cert valid at 4 configs; HWM_res<=B_min; runtime overhead <5%; B_min<8MiB"),
    ("R2", "Ray tracer", "existing rattle/examples ~1k LOC; 512x512 scene; float/deep calls",
     "same; no recursion; phi stable across -O3"),
    ("R3", "Recursive crates", "existing rattle/examples ~1k LOC; tree depth 10-20; cross-crate recursion",
     "cert valid; B_min linear in depth; cycle reported"),
    ("R4", "A JSON parser", "authored (absent) ~400 LOC; depth 10/100/1000; recursive descent",
     "B_min(depth) within 10% of measured or rejection with cycle; no constant accept"),
    ("R5", "A Lisp interpreter", "authored (absent) ~800 LOC; eval mutual recursion; dyn dispatch; 10k-node AST",
     "cert valid; card(T) for eval reported; HWM_res<=B_min"),
    ("R6", "A SHA-256 + ChaCha20", "authored (absent) ~300 LOC; fixed loops, no recursion; 1MiB",
     "cert valid; no false refusal; B_min<64KiB"),
    ("R7", "A Embedded state machine", "authored (absent) ~200 LOC; fixed buffers, 16KiB target; 1M transitions",
     "cert valid at B=16KiB; handshake refuses at B_min/2"),
    ("R8", "A LZ4 decompressor", "authored (absent) ~250 LOC; parsing/bounds checks; 1MiB compressed",
     "cert valid; HWM_res<=B_min; no over-read"),
]

HANDSHAKE = [
    ("H-1", "Limit below B: bash -c 'ulimit -s 1024; ./prog' with B=8MiB; default policy ulimit -s 8192",
     "exit_group(H_fail) before main; marker absent; with ulimit -s 8192 default B_root=rlimit-E_rt-E_sig passes; B=8MiB refuses naming actual room"),
    ("H-2", "prlimit cap: prlimit --stack=1048576:1048576 ./prog",
     "H_fail (not run)"),
    ("H-3", "getrlimit denied: seccomp SCMP_ACT_ERRNO(EPERM) for getrlimit",
     "H_fail (not silent fallback to stack_size)"),
    ("H-4", "TOCTOU: parent ptrace stops at main, prlimit lowers, continues",
     "crash or documented window; no 'throughout' claim; measure window; add prlimit64 to excluded calls/seccomp"),
    ("H-5", "Env size: env -i vs 1MiB env; 1 vs 10k argv",
     "same B_min +/-1 page; handshake may refuse if room<B+E_rt+E_sig; refusals recorded not acceptance; BYTES_ABOVE_PATH above main entry"),
    ("H-6", "ASLR: setarch -R vs default, 1000 runs",
     "same verdict; no address dependence; relocation/base invariance"),
    ("H-7", "Signal at depth: 8KiB handler local; raise(SIGUSR1) at depth 100; AVX-512 variant; move-first window; SA_ONSTACK",
     "E_sig reserve depth*frame or refusal; move-first window covers signal frame; SA_ONSTACK rejected"),
    ("H-8", "vDSO: pattern-fill 8KiB; clock_gettime; scan; 1000 calls",
     "pre-main path <=4088 touched covered by reserve 4112; user-code clock_gettime at depth needs 4096 pseudo-frame charge or routing through reserve"),
    ("H-9", "B=0: --main-stack-budget 0",
     "check disabled, documented (policy proposal [check] CLI)"),
    ("H-10", "B=2^64-1: max u64",
     "refusal, no wrap; saturating/checked arithmetic; build-time B_root+E_rt+E_sig<2^64"),
]

EXPECTED_TOY_MODULES = {
    "Allow": 6, "Check": 111, "HasRes": 89, "L2Sim": 54, "L3": 50, "Lib": 0,
    "Replay": 79, "ResJudge": 4, "StackMachine": 72, "Term": 70, "Theorem1": 16,
    "Theorem1Closed": 14, "Theorem1L3": 7, "Toy": 124, "Witness": 57,
}
EXPECTED_PHI_HASH = "936c608ce1398783d6b44497ad2ce13883dbff272eda79d8bb73ec5fb9003d2e"


# --------------------------------------------------------------------------- toy check output


def parse_toy_log(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    mod_re = re.compile(
        r"logic[\\/]stack[\\/]src[\\/]([A-Za-z0-9_]+)\.antt:\s+"
        r"(\d+)\s+declaration\(s\)\s+admitted,\s+(\d+)\s+rejected,\s+(\d+)\s+with holes"
    )
    total_re = re.compile(
        r"library `([^`]+)`:\s+(\d+)\s+module\(s\),\s+(\d+)\s+declaration\(s\)\s+admitted,\s+(\d+)\s+not"
    )
    per = {}
    for m in mod_re.finditer(text):
        per[m.group(1)] = {
            "admitted": int(m.group(2)),
            "rejected": int(m.group(3)),
            "holes": int(m.group(4)),
        }
    tm = total_re.search(text)
    total = None
    if tm:
        total = {
            "library": tm.group(1),
            "modules": int(tm.group(2)),
            "admitted": int(tm.group(3)),
            "not_admitted": int(tm.group(4)),
        }
    return {"per_module": per, "total": total}


# --------------------------------------------------------------------------- budget rows


def budget_rows(root: Path, rows: list, artifact_hash: str | None) -> None:
    budget_dir = root / "prototype" / "budget"

    def rel_args(args):
        return [sys.executable, *args]

    def check_row(rid, desc, obligation, params, expected_result, requires=None, domain=None, extra_inputs=""):
        args = ["-m", "budget", "check", "--obligation", obligation]
        if requires:
            args += ["--requires", requires]
        if domain:
            args += ["--domain", domain]
        args += ["--params", params, "--phi", "examples/toy_phi.json"]
        rc, out, err = run_cmd(rel_args(args), budget_dir)
        m = re.search(r"^result:\s*(PASS|FAIL)\s*$", out, re.M)
        res = m.group(1) if m else "NO_RESULT"
        actual = f"{res} (exit {rc})"
        expected = f"{expected_result} (exit {0 if expected_result == 'PASS' else 1})"
        status = "pass" if actual == expected else "fail"
        if err.strip():
            actual += f"; stderr={err.strip().splitlines()[0][:120]}"
        rows.append(make_row(
            rid, "E4'", desc, cmd_display(["python", *args]),
            f"phi=examples/toy_phi.json{('; ' + extra_inputs) if extra_inputs else ''}",
            expected, actual, status, artifact_hash,
        ))

    # phi hash
    rc, out, err = run_cmd(rel_args(["-m", "budget", "table-hash", "--phi", "examples/toy_phi.json"]), budget_dir)
    mcan = re.search(r"^canonical:\s*(.+)$", out, re.M)
    mph = re.search(r"^phi_hash:\s*([0-9a-f]+)$", out, re.M)
    canon = mcan.group(1).strip() if mcan else "NO_CANONICAL"
    ph = mph.group(1).strip() if mph else "NO_HASH"
    actual = f"canonical: {canon}; phi_hash: {ph}"
    expected = f"canonical: [[0,64],[1,32],[2,48],[3,32],[4,40],[5,24]]; phi_hash: {EXPECTED_PHI_HASH}"
    rows.append(make_row(
        "E4-PHI-HASH", "E4'", "Toy phi table canonicalization and phi_hash (prototype hashing)",
        cmd_display(["python", "-m", "budget", "table-hash", "--phi", "examples/toy_phi.json"]),
        "phi=examples/toy_phi.json (toy w: 64,32,48,32,40,24)",
        expected, actual, "pass" if (rc == 0 and actual == expected) else "fail", artifact_hash,
    ))

    # P0
    check_row("E4-P0-POS-96", "P0 positive threshold: w(0)+w(1) <= B at B=96", "w(0) + w(1) ≤ B", "B=96", "PASS")
    check_row("E4-P0-NEG-95", "P0 below-threshold negative: w(0)+w(1) <= B at B=95", "w(0) + w(1) ≤ B", "B=95", "FAIL")
    check_row("E4-P0-NEG-64", "P0 round-0 negative: w(0)+w(1) <= B at B=64", "w(0) + w(1) ≤ B", "B=64", "FAIL")
    # P1
    check_row("E4-P1-POS-112", "P1 positive threshold: w(0)+w(2) <= B at B=112", "w(0) + w(2) ≤ B", "B=112", "PASS")
    check_row("E4-P1-NEG-111", "P1 below-threshold negative: w(0)+w(2) <= B at B=111", "w(0) + w(2) ≤ B", "B=111", "FAIL")
    # P2
    p2 = "x < 256 → w(0) + x * w(3) + w(3) ≤ B"
    check_row("E4-P2-POS-192", "P2 per-x positive at x=3, B=64+(x+1)*32=192", p2, "B=192,x=3", "PASS",
              requires="x < 256")
    check_row("E4-P2-NEG-191", "P2 per-x negative at x=3, B=191", p2, "B=191,x=3", "FAIL",
              requires="x < 256")
    check_row("E4-P2-UNIV-POS-8256", "P2 universal positive over x=0..255 at B=8256", p2, "B=8256", "PASS",
              requires="x < 256", domain="x=0..255", extra_inputs="domain x=0..255 (256 points)")
    check_row("E4-P2-UNIV-NEG-8255", "P2 universal negative at B=8255 (counterexample x=255)", p2, "B=8255", "FAIL",
              requires="x < 256", domain="x=0..255", extra_inputs="domain x=0..255 (256 points)")
    # P3
    p3 = "w(0) + w(4) ≤ B ∧ w(0) + w(5) ≤ B"
    check_row("E4-P3-POS-104", "P3 conjunction positive threshold at B=104", p3, "B=104", "PASS")
    check_row("E4-P3-NEG-103", "P3 conjunction below-threshold negative at B=103", p3, "B=103", "FAIL")

    # grammar canonicalization
    rc, out, err = run_cmd(rel_args(["-m", "budget", "canon", "--term", "1 + w(0) + x * w(3) + 1"]), budget_dir)
    actual = out.strip()
    expected = "2 + w(0) + x * w(3)"
    rows.append(make_row(
        "E4-GRAMMAR-CANON", "E4'", "Canonical term normal form (constants first, coefficient folding)",
        cmd_display(["python", "-m", "budget", "canon", "--term", "1 + w(0) + x * w(3) + 1"]),
        "term=1 + w(0) + x * w(3) + 1", expected, actual,
        "pass" if (rc == 0 and actual == expected) else "fail", artifact_hash,
    ))

    # unguarded subtraction rejected
    rc, out, err = run_cmd(rel_args(["-m", "budget", "canon", "--obligation", "x - 1 ≤ B"]), budget_dir)
    combined = out + "\n" + err
    mc = re.search(r"error \[([A-Z0-9_]+)\]", combined)
    code = mc.group(1) if mc else "NO_CODE"
    actual = f"exit {rc} with {code}"
    expected = "exit 2 with E_UNGUARDED_SUB"
    rows.append(make_row(
        "E4-GUARD-REJECT", "E4'", "Unguarded subtraction rejected by canonical grammar",
        cmd_display(["python", "-m", "budget", "canon", "--obligation", "x - 1 ≤ B"]),
        "obligation=x - 1 ≤ B", expected, actual,
        "pass" if actual == expected else "fail", artifact_hash,
    ))

    # unit suite
    rc, out, err = run_cmd(rel_args(["-m", "unittest", "discover", "-s", "tests"]), budget_dir)
    combo = out + "\n" + err
    mr = re.search(r"Ran (\d+) tests?", combo)
    n = int(mr.group(1)) if mr else 0
    ok = "OK" in combo and rc == 0
    actual = f"Ran {n} tests, {'OK' if ok else 'FAIL'} (exit {rc})"
    expected = "Ran 27 tests, OK (exit 0)"
    rows.append(make_row(
        "E4-BUDGET-SUITE", "E4'", "Prototype budget unit suite (thresholds, normals, guards, hashes, evaluator, CLI)",
        "python -m unittest discover -s tests", "prototype/budget/tests/test_budget.py",
        expected, actual, "pass" if (ok and n == 27) else "fail", artifact_hash,
    ))


# --------------------------------------------------------------------------- cert-checker rows


def load_cert_test_module(root: Path):
    tests_dir = root / "prototype" / "cert-checker" / "tests"
    path = tests_dir / "test_certcheck.py"
    spec = importlib.util.spec_from_file_location("rq1_eval_test_certcheck", str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def run_cert_method(mod, cls_name: str, method: str):
    records = []
    orig_check = mod.check

    def rec_check(*a, **kw):
        v = orig_check(*a, **kw)
        accepted = bool(getattr(v, "accepted", False))
        code = getattr(v, "code", "<none>")
        records.append(("accept" if accepted else "reject", code, accepted))
        return v

    mod.check = rec_check
    try:
        case = getattr(mod, cls_name)(method)
        result = unittest.TestResult()
        case.run(result)
    finally:
        mod.check = orig_check
    tokens = []
    for kind, code, _acc in records:
        if kind == "accept":
            tokens.append("accept")
        else:
            tokens.append("reject:" + str(code))
    msgs = []
    for _tc, tb in list(result.failures) + list(result.errors):
        last = tb.strip().splitlines()[-1] if tb.strip() else "unknown failure"
        msgs.append(last[:160])
    return result.wasSuccessful(), tokens, msgs


def expected_tokens_match(tokens: list[str], expected_spec: str) -> bool:
    spec = expected_spec.strip()
    if spec == "none":
        return not tokens
    parts = [p.strip() for p in spec.split(";") if p.strip()]
    if len(parts) != len(tokens):
        return False
    for exp, act in zip(parts, tokens):
        if act not in exp.split("|"):
            return False
    return True


def load_tsv(path: Path) -> list[dict]:
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    header = lines[0].split("\t")
    out = []
    for ln in lines[1:]:
        vals = ln.split("\t")
        if len(vals) != len(header):
            raise ValueError(f"bad TSV row in {path.name}: {ln[:80]!r}")
        out.append(dict(zip(header, vals)))
    return out


def cert_rows(root: Path, rows: list, artifact_hash: str | None) -> None:
    cert_dir = root / "prototype" / "cert-checker"
    tests_hash = sha256_file(cert_dir / "tests" / "test_certcheck.py")
    fixtures_hash = sha256_file(cert_dir / "tests" / "fixtures.py")

    # full suite (subprocess)
    rc, out, err = run_cmd([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cert_dir)
    combo = out + "\n" + err
    mr = re.search(r"Ran (\d+) tests?", combo)
    n = int(mr.group(1)) if mr else 0
    ok = (rc == 0 and re.search(r"^OK\s*$", combo, re.M) is not None)
    actual = f"Ran {n} tests, {'OK' if ok else 'FAIL'} (exit {rc})"
    expected = "Ran 218 tests, OK (exit 0)"
    rows.append(make_row(
        "E7-SUITE", "E7'/E11'", "cert-checker prototype full unittest suite (A1-A32 + positives + extra rejection codes + hardening)",
        "python -m unittest discover -s tests", "prototype/cert-checker/tests/test_certcheck.py (tests_sha256=" + str(tests_hash)[:12] + ")",
        expected, actual, "pass" if (ok and n == 218) else "fail", artifact_hash,
    ))

    mod = load_cert_test_module(root)
    attack = load_tsv(root / "eval" / "preregistration.tsv")

    def sort_key(tid):
        m = re.match(r"A(\d+)", tid)
        return int(m.group(1)) if m else 999

    for spec in sorted(attack, key=lambda s: sort_key(s["id"])):
        aid = spec["id"]
        methods = [m.strip() for m in spec["test_methods"].split(",") if m.strip()]
        all_tokens, all_msgs, green = [], [], True
        for m in methods:
            ok, tokens, msgs = run_cert_method(mod, "TestAttackTable", m)
            green = green and ok
            all_tokens.extend(tokens)
            all_msgs.extend(msgs)
        exp_tokens = spec["expected_tokens"]
        matched = expected_tokens_match(all_tokens, exp_tokens)
        status = "pass" if (green and matched) else "fail"
        actual = "; ".join(all_tokens) if all_tokens else "none"
        if not green:
            actual += " | UNITTEST FAIL: " + "; ".join(all_msgs)
        elif not matched:
            actual += " | EXPECTED MISMATCH"
        inputs = (
            "prototype/cert-checker/tests/test_certcheck.py::TestAttackTable."
            + ",".join(methods)
            + f"; tests/fixtures.py; tests/elfbuild.py (fixtures_sha256={str(fixtures_hash)[:12]})"
        )
        rows.append(make_row(
            f"E7-{aid}", "E7'/E11'", spec["description"],
            "eval/run_eval.py (in-process unittest capture) :: TestAttackTable." + ",".join(methods),
            inputs, exp_tokens.replace(";", "; "), actual, status, artifact_hash,
        ))

    positives = load_tsv(root / "eval" / "preregistration_positive.tsv")

    def pos_key(tid):
        m = re.match(r"P(\d+)", tid)
        return int(m.group(1)) if m else 999

    for spec in sorted(positives, key=lambda s: pos_key(s["id"])):
        pid = spec["id"]
        method = spec["test_method"].strip()
        ok, tokens, msgs = run_cert_method(mod, "TestPositives", method)
        exp_tokens = spec["expected_tokens"]
        matched = expected_tokens_match(tokens, exp_tokens)
        status = "pass" if (ok and matched) else "fail"
        actual = "; ".join(tokens) if tokens else "none"
        if not ok:
            actual += " | UNITTEST FAIL: " + "; ".join(msgs)
        elif not matched:
            actual += " | EXPECTED MISMATCH"
        inputs = (
            f"prototype/cert-checker/tests/test_certcheck.py::TestPositives.{method}"
            + f"; tests/fixtures.py (fixtures_sha256={str(fixtures_hash)[:12]})"
        )
        rows.append(make_row(
            f"E7-{pid}", "E7'/E11'", spec["description"],
            "eval/run_eval.py (in-process unittest capture) :: TestPositives." + method,
            inputs, exp_tokens.replace(";", "; "), actual, status, artifact_hash,
        ))


# --------------------------------------------------------------------------- main


def write_results(path: Path, rows: list[dict]) -> None:
    counts = {
        "rows_total": len(rows),
        "rows_pass": sum(1 for r in rows if r["status"] == "pass"),
        "rows_fail": sum(1 for r in rows if r["status"] == "fail"),
        "rows_blocked": sum(1 for r in rows if r["status"] == "blocked"),
    }
    data = {
        "label": "dry-run",
        "stage": "M1-dry-run",
        "harness": "eval/run_eval.py",
        **counts,
        "rows": rows,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def generate_manifest(root: Path, results: Path, out: Path, fmt: str) -> tuple[bool, str]:
    manifest_py = root / "eval" / "make_manifest.py"
    proc = subprocess.run(
        [sys.executable, str(manifest_py), "--root", str(root), "--results", str(results),
         "--out", str(out), "--format", fmt],
        cwd=str(root), env=make_env(), capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        return False, (proc.stdout + proc.stderr).strip()[:400]
    return True, ""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--out", default="out")
    ap.add_argument("--no-manifest", action="store_true")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    out_dir = root / args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = out_dir / "results.json"

    budget_hash = sha256_tree(root / "prototype" / "budget" / "budget")
    cert_hash = sha256_tree(root / "prototype" / "cert-checker" / "certcheck")
    toy_hash = sha256_tree(root / "eval" / "artifacts" / "toy_library")
    manifest_py_hash = sha256_file(root / "eval" / "make_manifest.py")
    toy_log_path = root / "eval" / "artifacts" / "toy_check_753.txt"
    toy_log = parse_toy_log(toy_log_path)
    toy_ok = False
    toy_actual = "PARSE_FAIL"
    per_actual = "PARSE_FAIL"
    if toy_log["total"]:
        t = toy_log["total"]
        per = toy_log["per_module"]
        sum_adm = sum(v["admitted"] for v in per.values())
        sum_rej = sum(v["rejected"] for v in per.values())
        sum_holes = sum(v["holes"] for v in per.values())
        toy_ok = (
            t["modules"] == 15 and t["admitted"] == 753 and t["not_admitted"] == 0
            and len(per) == 15 and sum_adm == 753 and sum_rej == 0 and sum_holes == 0
            and per == {k: {"admitted": v, "rejected": 0, "holes": 0} for k, v in EXPECTED_TOY_MODULES.items()}
        )
        toy_actual = (
            f"{t['library']}: {t['modules']} module(s), {t['admitted']} declaration(s) admitted, "
            f"{t['not_admitted']} not, {sum_rej} rejected, {sum_holes} holes"
        )
        per_actual = "sum=" + str(sum_adm) + "; " + ", ".join(f"{k}={per[k]['admitted']}" for k in sorted(per))

    rows: list[dict] = []

    # ---- E1' coverage (blocked) + micro/real rows
    rows.append(blocked_row(
        "E1-COVERAGE", "E1'",
        "Full E1' per-function w(f) coverage and per-program B_min on C-tests union C-apps + 23 micro",
        "rattle build/interface/contracts/theorem/verdict/logic at B in {64KiB,1MiB,8MiB,64MiB} (planned)",
        "frozen symbol-table function universe + source hashes (absent)",
        "100% frozen universe has status; B_min for every accepted program; no silent drops; total/never_panics separate; auto/hand split reported",
        R_NO_RATTLE + "; toy 6-function library is not valid for E1' (evaluation-plan 0/14)",
    ))
    for mid, name, construct, exp in MICRO:
        rows.append(blocked_row(
            f"E1-{mid}", "E1'",
            f"Microbenchmark {mid} {name}: {construct}",
            "rattle build --config dev|o3|baseline|o3-wp [--main-stack-budget B] (planned interface; absent)",
            f"microbenchmark {mid} source (<=50 LOC; absent; no Rattle compiler)",
            exp,
            R_NO_RATTLE + "; microbenchmark source and 4-config images absent",
        ))
    for rid, name, source, exp in REAL:
        rows.append(blocked_row(
            f"E1-{rid}", "E1'",
            f"Real program {rid} {name}: {source}",
            "rattle build --config dev|o3|baseline|o3-wp + run 30 seeded inputs (planned; absent)",
            f"{source} (not built in work-eval)",
            exp,
            R_NO_RATTLE + "; corpus images/inputs absent",
        ))

    # ---- E2' teeth (blocked)
    rows.append(blocked_row(
        "E2-TEETH", "E2'",
        "E2' vacuous corpus W-frame/W-rec/W-drop at baseline pre_res vs stack-abort-forbidding judgment at 8MiB",
        "baseline pre_res build/verdict + fixed B grid {64KiB,1MiB,8MiB,64MiB} (planned)",
        "4 classes x 8 variants + C-tests union C-apps (absent)",
        "100% W-frame/W-rec rejected at B=8MiB on Dev and --baseline; B_min>8MiB is failure; -O3 rejected or optimized-away with image diff; FR-A=0; residuals separated",
        R_NO_RATTLE + "; pre_res verifier, W-* corpus and compiled executables absent",
    ))
    rows.append(blocked_row(
        "E2-LEGIT", "E2'",
        "E2' legitimate corpus preserve/fail legs (C-tests union C-apps under pre_res and new judgment)",
        "paired pre_res vs RQ1 runs at same budgets (planned)",
        "C-tests union C-apps source hashes + 30 seeded inputs (absent)",
        "legitimate corpus failures enumerated and explained; FR-A=0; FR-B reported separately",
        R_NO_RATTLE + "; no real corpus build or analysis pipeline",
    ))
    rows.append(blocked_row(
        "E2-RESIDUALS", "E2'",
        "Residual ledger split R-heap/R-table/R-type/R-panic and W-heap variants (not RQ1 successes)",
        "baseline pre_res verdicts + MIR Explanation abort-kind traces (planned)",
        "residual variants and MIR traces (absent)",
        "residual ledger complete; residuals not counted as RQ1 successes or E2' failures",
        R_NO_RATTLE + "; MIR Explanation/trace tooling absent",
    ))

    # ---- E3' soundness (blocked)
    rows.append(blocked_row(
        "E3-FUZZ", "E3'",
        "E3' certificate soundness on final machine code: differential fuzz + QEMU/Unicorn HWM_res vs phi/B",
        "qemu-x86_64 -one-insn-per-tb -plugin libstackhwm.so ./prog; ptrace/Intel PT cross-checks (planned)",
        "23 micro + 8 real x 4 configs final ELF images (absent)",
        "0 false accepts; 100% non-equivalent mutants killed; valid certs accepted; every run HWM_res<=B and observed_frame<=phi; no crash/timeout",
        "no real x86-64 ELF from the Rattle backend; no compiled Rattle binary; QEMU/Unicorn HWM observer not built; executable checker only on synthetic fixtures",
    ))
    rows.append(blocked_row(
        "E3-MUTANTS", "E3'",
        "E3' mutation testing: 20 pre-registered operators x 40 images = 800 mutants with equivalence filter",
        "eval/mutate_cert.py + eval/check_mutants.py (planned; absent)",
        "40 stratified baseline images + 800 mutants (absent)",
        "100% of non-equivalent mutants killed; equivalent mutants classified before scoring; malformed inputs terminate/reject <=60s",
        "no 40 baseline images; mutation/equivalence scripts not present in artifacts; synthetic fixtures are not the 40-image corpus",
    ))

    # ---- E4' dry-run rows (budget/toy) + full timing blocked
    rows.append(make_row(
        "E4-TOY-CHECK-753", "E4'",
        "Toy RattleStack check declaration count from captured check output (antt NOT re-invoked; dry-run only)",
        "(captured) powershell -NoProfile -File D:\\rq1-work\\check-stack.ps1 -Tree D:\\rq1-work\\work-thm1wire",
        "eval/artifacts/toy_check_753.txt (sha256=" + str(sha256_file(toy_log_path))[:12] + "); eval/artifacts/toy_library/*.antt",
        "RattleStack: 15 module(s), 753 declaration(s) admitted, 0 not, 0 rejected, 0 holes",
        toy_actual, "pass" if toy_ok else "fail", toy_hash,
    ))
    rows.append(make_row(
        "E4-TOY-PER-MODULE", "E4'",
        "Toy RattleStack per-module admitted counts sum to 753 across 15 modules",
        "(parsed from) eval/artifacts/toy_check_753.txt",
        "eval/artifacts/toy_check_753.txt (sha256=" + str(sha256_file(toy_log_path))[:12] + "); eval/artifacts/toy_library/*.antt",
        "Allow=6, Check=111, HasRes=89, L2Sim=54, L3=50, Lib=0, Replay=79, ResJudge=4, StackMachine=72, Term=70, Theorem1=16, Theorem1Closed=14, Theorem1L3=7, Toy=124, Witness=57 (sum 753)",
        per_actual, "pass" if toy_ok else "fail", toy_hash,
    ))
    budget_rows(root, rows, budget_hash)
    rows.append(blocked_row(
        "E4-TIMING", "E4'",
        "E4' cost: annotations, proof-check/analyzer/checker timing distributions (n=30), runtime O_hs, .text delta",
        "taskset -c 2 hyperfine --warmup 3 --runs 30 around contracts/theorem/verdict/checker and runtime runs (planned)",
        "compiled Rattle binaries at Dev/-O3/baseline/o3-wp + runtime preamble + 5 deep-timing programs (absent)",
        "distributions + worst program; O_hs_ok<1us; O_hs_size<256B; .text diff proves no per-call instrumentation",
        R_NO_RATTLE + "; runtime preamble unbuilt; verifier CLI steps and real images absent",
    ))

    # ---- E5' UX (blocked)
    rows.append(blocked_row(
        "E5-FAILURE-UX", "E5'",
        "E5' failure UX: 6 failure classes x 3 variants, structured JSON diagnostics, n=8 blinded readers, kappa",
        "verifier step + structured diagnostics capture; reader protocol (planned)",
        "18 failure cases + 8 blinded readers (absent)",
        "100% messages contain cycle + (measure or deficit) + B + next action; 100% nonzero exit; median time<=baseline; kappa>=0.6",
        R_NO_RATTLE + "; diagnostics pipeline and reader study absent",
    ))

    # ---- E6' toy dry-run + configs blocked
    rows.append(make_row(
        "E6-TOY-DECL", "E6'",
        "Toy w:=toy_w instantiation recorded only as declaration count (dry-run shape; NOT an E6' result)",
        "(parsed from) eval/artifacts/toy_check_753.txt",
        "eval/artifacts/toy_library/*.antt (15 modules)",
        "753 declarations admitted / 15 modules; 0 rejected; 0 holes (dry-run only)",
        f"{toy_log['total']['admitted'] if toy_log['total'] else '?'} admitted / {toy_log['total']['modules'] if toy_log['total'] else '?'} modules; 0 rejected; 0 holes",
        "pass" if toy_ok else "fail", toy_hash,
    ))
    rows.append(blocked_row(
        "E6-CONFIGS", "E6'",
        "E6' optimization robustness across Dev, -O3, --baseline, -O3 --whole-program with fresh analyzer/cert per image and cross-config replay",
        "rattle build --config {dev,o3,baseline,o3-wp}; fresh analyzer; cross-config cert replay (planned)",
        "C-tests subset + 20 micro x 4 configs images/certs (absent)",
        "100% baseline-produced images valid cert; 100% symbolic proof hash equal after w substitution; Side failures = budget rejections; 100% cross-config replay rejected",
        R_NO_RATTLE + "; no codegen configs, images, certificates or analyzer",
    ))

    # ---- E7' cert prototype rows + real ELF blocked
    cert_rows(root, rows, cert_hash)
    rows.append(blocked_row(
        "E7-REAL-ELF", "E7'",
        "E7' adversarial validation on real x86-64 ELF from Rattle backend (IFUNC/ICF/DT_INIT/writable text/stripped symbols, A1-A24 variants)",
        "stack-check --binary out/bin/prog --cert ... --phi ... --timeout 60 on real images (planned; stack-check absent)",
        "24 adversarial cases x 2 variants real images + 5 handwritten valid asm controls (absent)",
        "100% expected verdicts; 0 false accepts; 0 crashes; 0 timeouts; reason codes match registered codes on real ELF",
        "no real x86-64 ELF from the Rattle backend; no compiled Rattle binary; real stack-check binary absent; prototype ran synthetic ET_DYN fixtures only (rows E7-A*/E7-P*)",
    ))

    # ---- E8', E9', E10' blocked
    rows.append(blocked_row(
        "E8-PRECISION", "E8'",
        "E8' budget precision: B_min vs HWM_res/HWM_touch, R_tight, R_local, per-function phi audit",
        "QEMU/Unicorn HWM_res + pattern-fill HWM_touch + aiT/-fstack-usage/.stack_sizes baselines (planned)",
        "8 real + 23 micro x 4 configs, >=20 seeded inputs + 1 CPU-hour worst-input search (absent)",
        "0 safety violations; report R_tight median/p90/max and R_local; trigger if median>10x or p95>20x; no cross-build observed<=phi",
        R_NO_RATTLE + "; HWM oracle, analyzer, real corpus and external baselines absent",
    ))
    rows.append(blocked_row(
        "E9-DISPATCH", "E9'",
        "E9' indirect-dispatch precision: card(T) per site, same-image taken-target tracing, closure assertion, inflation",
        "Intel PT / QEMU indirect-branch plugin on same image + cert function map (planned)",
        "real programs with indirect sites + micro M7-M9 (absent)",
        "closure 100% (taken target in T(site)); >=50% real programs with indirect sites fit 8MiB; worst sites listed",
        R_NO_RATTLE + "; real indirect-site programs, analyzer target sets and branch tracing absent",
    ))
    rows.append(blocked_row(
        "E10-INTERFACE", "E10'",
        "E10' interface propagation: 10 functions x 2 contract designs, ripple, obligations auto/hand, 3 writers",
        "pre-registered 10 functions x 2 designs paired order; mutate callee frame and rerun (planned)",
        "10 functions, 2 designs, 3 writers (absent)",
        "all 10x2 reported; no unmeasured claim; ripple >5 callers/change flagged; paired design comparison",
        R_NO_RATTLE + "; allowance-indexed contract pipeline, files and writers absent",
    ))

    # ---- E11' tabletop + handshake blocked
    rows.append(blocked_row(
        "E11-TABLETOP", "E11'",
        "E11' tabletop: map H-1..H-10 to corrected handshake algebra, each marked has code / no code; no execution claim",
        "documentary mapping against runtime-notes.md / STACK-BOUNDED.md (no execution)",
        "runtime-notes.md + D:\\rq1-work\\runtime-handshake unbuilt edits (not in work-eval)",
        "10 H cases mapped with has code/no code markers; no execution claim",
        "tabletop is a manual non-execution mapping not produced by this harness; runtime preamble unbuilt/unproved; STACK-BOUNDED handshake status proposed_not_implemented",
    ))
    for hid, attack, exp in HANDSHAKE:
        rows.append(blocked_row(
            f"E11-{hid}", "E11'",
            f"Handshake attack {hid}: {attack}",
            "bash -c 'ulimit -s ...; ./prog' / prlimit / seccomp / ptrace / env / setarch (planned; runtime unbuilt)",
            "compiled Rattle binary with handshake preamble + tested kernel (absent)",
            exp,
            "runtime unbuilt; handshake preamble unbuilt (source edits in D:\\rq1-work\\runtime-handshake unbuilt/unproved); no compiled Rattle binary; Handshake_code/Handshake_ok open",
        ))

    # E11 checker summary computed from A/P rows
    a_rows = [r for r in rows if r["id"].startswith("E7-A")]
    p_rows = [r for r in rows if r["id"].startswith("E7-P")]
    suite_ok = any(r["id"] == "E7-SUITE" and r["status"] == "pass" for r in rows)
    a_pass = sum(1 for r in a_rows if r["status"] == "pass")
    p_pass = sum(1 for r in p_rows if r["status"] == "pass")
    chk_ok = len(a_rows) == 32 and a_pass == 32 and len(p_rows) == 16 and p_pass == 16 and suite_ok
    rows.append(make_row(
        "E11-CHECKER-DESIGN-32", "E11'",
        "E11' checker subset (design 32-case attack table A1-A32 + 16 positives) on prototype reference checker; handshake H-1..H-10 blocked",
        "eval/run_eval.py (rows E7-SUITE, E7-A1..A32, E7-P1..P16)",
        "prototype/cert-checker synthetic ET_DYN fixtures + canonical certificates",
        "32/32 attack rows expected-verdict match; positive controls accepted; 0 false accepts; 0 crash/timeout",
        f"{a_pass}/32 attack rows pass; {p_pass}/16 positive/policy rows pass; suite={'OK' if suite_ok else 'FAIL'}; 0 false accepts on fixtures",
        "pass" if chk_ok else "fail", cert_hash,
    ))

    # ---- E12' full artifact blocked
    rows.append(blocked_row(
        "E12-ARTIFACT", "E12'",
        "E12' full artifact replication: >=172 images, 800 mutants, two clean builds, container digest, second machine, make repro <2h",
        "make all / make verify in pinned container; two clean builds + third build on second machine (planned)",
        "full corpus, real STACK-BOUNDED.json build output, repro.sha256 (absent)",
        "100% functional reruns byte-identical; schema valid; 0 missing fields; residual ledger complete; make repro<2h; stack_overflow matches proof state",
        "full artifact corpus/build pipeline absent (no compiled Rattle binary, no ELF images, container/two-machine repro not set up); only dry-run harness manifest generated",
    ))

    # ---- preliminary results + manifest determinism check -> E12 manifest row
    write_results(results_path, rows)
    manifest_status = "fail"
    manifest_actual = "manifest generator not invoked (--no-manifest)"
    manifest_expected = (
        "two generations byte-identical; manifest parses; section 11 keys present; "
        "residual_channels 8/8 with stack_overflow OPEN_PENDING_HAS_RES"
    )
    manifest_info = ""
    if not args.no_manifest and (root / "eval" / "make_manifest.py").is_file():
        tmpdir = out_dir / ".manifest_tmp"
        if tmpdir.exists():
            shutil.rmtree(tmpdir)
        tmpdir.mkdir(parents=True)
        try:
            ok1, e1 = generate_manifest(root, results_path, tmpdir / "m1.json", "json")
            ok2, e2 = generate_manifest(root, results_path, tmpdir / "m2.json", "json")
            if ok1 and ok2:
                b1 = (tmpdir / "m1.json").read_bytes()
                b2 = (tmpdir / "m2.json").read_bytes()
                same = b1 == b2
                try:
                    m = json.loads(b1.decode("utf-8"))
                    top_ok = all(k in m for k in ("manifest_version", "tools", "environment", "eval_run", "stack_bounded"))
                    sb = m.get("stack_bounded", {})
                    rc = sb.get("residual_channels", [])
                    kinds = [c.get("kind") for c in rc if isinstance(c, dict)]
                    so = next((c.get("status") for c in rc if isinstance(c, dict) and c.get("kind") == "stack_overflow"), None)
                    struct_ok = top_ok and len(rc) == 8 and len(set(kinds)) == 8 and so == "OPEN_PENDING_HAS_RES"
                    manifest_status = "pass" if (same and struct_ok) else "fail"
                    manifest_actual = (
                        f"2 generations {'byte-identical' if same else 'DIFFER'}; "
                        f"manifest {'parses' if top_ok else 'missing keys'}; "
                        f"residual_channels {len(set(kinds))}/8; stack_overflow={so}"
                    )
                except Exception as e:  # noqa: BLE001
                    manifest_status = "fail"
                    manifest_actual = f"manifest parse error: {e}"
            else:
                manifest_actual = "generator failed: " + (e1 or e2)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)
    elif not args.no_manifest:
        manifest_actual = "eval/make_manifest.py missing"
    rows.append(make_row(
        "E12-MANIFEST-DRYRUN", "E12'",
        "Dry-run harness manifest generation determinism and section-11 shape check (not full E12' replication)",
        "python eval/make_manifest.py --root . --results out/results.json --out out/manifest.json --format json (x2)",
        "out/results.json (dry-run rows) + prototype/artifact hashes + environment",
        manifest_expected, manifest_actual, manifest_status, manifest_py_hash,
    ))

    write_results(results_path, rows)

    # ---- final manifests
    if not args.no_manifest and (root / "eval" / "make_manifest.py").is_file():
        tmpdir = out_dir / ".manifest_tmp"
        if tmpdir.exists():
            shutil.rmtree(tmpdir)
        tmpdir.mkdir(parents=True)
        try:
            gen_ok = True
            errs = []
            for fmt in ("json", "yaml"):
                target = out_dir / ("manifest." + fmt)
                ok, err = generate_manifest(root, results_path, target, fmt)
                if not ok:
                    gen_ok = False
                    errs.append(f"{fmt}: {err}")
                    continue
                ok2, err2 = generate_manifest(root, results_path, tmpdir / ("check." + fmt), fmt)
                if not ok2 or target.read_bytes() != (tmpdir / ("check." + fmt)).read_bytes():
                    gen_ok = False
                    errs.append(f"{fmt}: non-deterministic or recheck failed {err2}")
            if gen_ok:
                proc = subprocess.run(
                    [sys.executable, str(root / "eval" / "make_manifest.py"),
                     "--verify", str(out_dir / "manifest.json")],
                    cwd=str(root), env=make_env(), capture_output=True, text=True,
                    encoding="utf-8", errors="replace",
                )
                print(proc.stdout.strip())
                if proc.returncode != 0:
                    print(proc.stderr.strip())
            else:
                print("manifest generation issue: " + "; ".join(errs))
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    # ---- print exact row output
    print("RQ1 eval harness dry-run (M1) -- NOT paper evaluation results")
    print("root=.")
    print(f"python={platform.python_version()} platform={platform.platform()}")
    print("")
    for r in rows:
        ah = r["artifact_hash"][:12] + "..." if r["artifact_hash"] else "null"
        print(f"[{r['status']}] {r['id']} | expected={r['expected']} | actual={r['actual']} | sha={ah}")
    print("")
    n_pass = sum(1 for r in rows if r["status"] == "pass")
    n_fail = sum(1 for r in rows if r["status"] == "fail")
    n_block = sum(1 for r in rows if r["status"] == "blocked")
    print(f"TOTAL rows={len(rows)} pass={n_pass} fail={n_fail} blocked={n_block}")
    print(f"results: out/results.json (sha256={sha256_file(results_path)})")
    for fn in ("manifest.json", "manifest.yaml"):
        p = out_dir / fn
        if p.exists():
            print(f"{fn}: out/{fn} (sha256={sha256_file(p)})")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
