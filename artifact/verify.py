#!/usr/bin/env python3
"""RQ1 artifact skeleton verifier (Python 3 stdlib only; NEVER runs antt).

Runs the non-AnTT checks from the RQ1 working repository:
  * static toy-library scan (41 modules, 1915 declarations, LF/no BOM/no forbidden keywords)
  * prototype/budget unittest suite (expected 27/27)
  * prototype/cert-checker unittest suite (expected 838/838; round 10 + red-team round 10 + 10b + 10c + 10d + round 7 + E7 prep +
    red-team fixes + round 8 + red-team round 8 + static ET_EXEC/E7 script + round 9
    decoder + red-team round 9 + round 10 decoder/constprop + red-team round 10 fixes + red-team round 10b fixes + red-team round 10c fixes + red-team round 10d fixes)

Library state: 41 modules / 1915 declarations (H1Link 39, H1StepSound 6, L2SimBridge 8;
sw-lemmas + sw-lemmas2 + sw-lemmas3, 2026-12-30). Artifact stage: M1-toy-partial-1915.
  * prototype/eval dry-run harness in a temporary staging tree (expected 125 rows:
    69 pass, 0 fail, 56 blocked) + make_manifest.py --verify
  * prototype/manifest/gen_manifest.py (expected exit 0; source scan)

Hashes the toy library, prototypes, eval harness and key reports, and writes:
  <artifact>/manifest.json     (§11-shaped fields, tools, hashes, row verdicts, gaps)
  <artifact>/checksums.sha256  (sha256sum -c compatible, repo-relative paths)

The AnTT check of the current 41-module / 1915-declaration library is printed for
manual execution and is NOT run by this script.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EXPECTED_MODULES = {
    "Allow": 6,
    "Check": 111,
    "ConcreteT1": 87,
    "H1Link": 39,
    "H1StepMatch": 9,
    "H1StepSound": 6,
    "HasRes": 90,
    "InToyFix": 62,
    "KeepBE": 89,
    "L2Sim": 54,
    "L2SimBridge": 8,
    "L2SimBudget": 2,
    "L2SimHalting": 17,
    "L2SimInhabit": 47,
    "L2SimValidR": 1,
    "L2SimValidRLeaf": 1,
    "L3": 50,
    "L3Closure": 54,
    "LeafClose": 80,
    "LeafK": 26,
    "Lib": 0,
    "P03Concrete": 96,
    "PortR": 171,
    "PortR2": 124,
    "Replay": 85,
    "ResJudge": 4,
    "ResK": 43,
    "ResKLeaf": 1,
    "ResKModel": 14,
    "ResKReplay": 5,
    "ResourcesInst": 25,
    "StackMachine": 72,
    "TableWitness": 18,
    "Term": 75,
    "Theorem1": 16,
    "Theorem1Closed": 12,
    "Theorem1L3": 7,
    "Toy": 124,
    "ToyProgram": 35,
    "Vacuity": 92,
    "Witness": 57,
}
EXPECTED_MODULE_COUNT = 41
EXPECTED_DECL_TOTAL = 1915
EXPECTED_BUDGET_TESTS = 27
EXPECTED_CERT_TESTS = 838
EXPECTED_EVAL_ROWS = (125, 69, 0, 56)

DECL_KW = re.compile(
    r"^\s*(?:pub\s+)?(?:abbrev\s+(?:pub\s+)?|data\s+(?:pub\s+)?|record\s+(?:pub\s+)?|"
    r"theorem\s+(?:pub\s+)?|pub\s+abbrev\s+|pub\s+data\s+|pub\s+record\s+|pub\s+theorem\s+)"
    r"[A-Za-z_\u03c6]"
)
DECL_BARE = re.compile(r"^(?:pub\s+)?[A-Za-z_\u03c6][^\s:()]*(\s+[^:=]*)?\s*:")
DECL_BAD = re.compile(
    r"^(from|use|mod|import|open|namespace|variable|section|end|let|if|then|else|match|with|where)\b"
)
FORBIDDEN_RE = re.compile(
    r"^\s*(?:pub\s+)?(?:abbrev\s+)?(?:data\s+|record\s+)?(?:pub\s+)?"
    r"(axiom|postulate|opaque|sorry|admit)\b"
)
ANSI_CMD = (
    r"Set-Location D:\rq1-work\rattle-src\rattle; "
    r"D:\rq1-work\target\debug\antt.exe check --arena-nodes 33554432 "
    r"--memory-limit 8GiB --no-cache -j 1 logic\stack\src"
)
WRAPPER_CMD = (
    r"powershell -NoProfile -File D:\rq1-work\check-stack.ps1 "
    r"-Tree D:\rq1-work\rattle-src\rattle"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd, cwd: Path, timeout: int = 300, env_extra: dict | None = None):
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    if env_extra:
        env.update(env_extra)
    p = subprocess.run(
        cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout, env=env,
    )
    return p.returncode, p.stdout or "", p.stderr or ""


def count_declarations_file(path: Path) -> int:
    """Static declaration scan calibrated against the reported per-module AnTT counts.

    Not a typechecker: counts declaration headers (keyword form, top-level bare `name :`,
    members of `abbrev mutual`, and bare declarations inside a `mod _ ... where` block).
    """
    n = 0
    inmut = False
    inmod = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("--"):
            continue
        s = line.strip()
        ind = len(line) - len(line.lstrip(" "))
        if re.match(r"^mod\s+_\b.*\bwhere\b", s):
            inmod = True
            continue
        if re.match(r"^(?:abbrev|pub)\s+mutual\b", s):
            inmut = True
            continue
        if inmut and ind == 0:
            inmut = False
        if DECL_KW.match(line):
            n += 1
            inmut = False
            continue
        if inmut and ind == 2 and DECL_BARE.match(s) and not DECL_BAD.match(s):
            n += 1
            continue
        if (ind == 0 or (inmod and ind == 2)) and DECL_BARE.match(s) and not DECL_BAD.match(s):
            n += 1
    return n


def scan_library(repo: Path, tree: Path | None):
    src = repo / "m1" / "rattle" / "logic" / "stack" / "src"
    files = sorted(src.glob("*.antt"))
    per_module = {p.stem: count_declarations_file(p) for p in files}
    lib_text = (src / "Lib.antt").read_text(encoding="utf-8")
    exported = re.findall(r"^\s*pub\s+mod\s+([A-Za-z0-9_]+)\s*$", lib_text, re.M)
    expected_exported = sorted(m for m in EXPECTED_MODULES if m != "Lib")

    bad_bytes = []
    forbidden = []
    for p in files:
        data = p.read_bytes()
        if data.startswith(b"\xef\xbb\xbf"):
            bad_bytes.append(f"{p.name}: BOM")
        if b"\r" in data:
            bad_bytes.append(f"{p.name}: CR")
        for lineno, line in enumerate(data.decode("utf-8").splitlines(), 1):
            m = FORBIDDEN_RE.match(line)
            if m:
                forbidden.append(f"{p.name}:{lineno}:{m.group(1)}")

    mismatch = {
        m: {"static": per_module.get(m), "expected": n}
        for m, n in sorted(EXPECTED_MODULES.items())
        if per_module.get(m) != n
    }
    extra_files = sorted(set(per_module) - set(EXPECTED_MODULES))
    total = sum(per_module.values())
    static_ok = (
        len(files) == EXPECTED_MODULE_COUNT
        and total == EXPECTED_DECL_TOTAL
        and not mismatch
        and not extra_files
        and exported == expected_exported
    )

    tree_info = {"tree": str(tree) if tree else None, "available": False, "identical": None,
                 "mismatched": [], "missing_in_tree": []}
    if tree and (tree / "logic" / "stack" / "src").is_dir():
        tsrc = tree / "logic" / "stack" / "src"
        tree_info["available"] = True
        tf = {p.name for p in tsrc.glob("*.antt")}
        mf = {p.name for p in files}
        tree_info["missing_in_tree"] = sorted(mf - tf)
        tree_info["extra_in_tree"] = sorted(tf - mf)
        mism = []
        for p in files:
            q = tsrc / p.name
            if q.exists() and sha256_file(p) != sha256_file(q):
                mism.append(p.name)
        tree_info["mismatched"] = mism
        tree_info["identical"] = (not mism and not tree_info["missing_in_tree"]
                                  and not tree_info["extra_in_tree"])

    return {
        "source_dir": "m1/rattle/logic/stack/src",
        "module_count": len(files),
        "lib_exported_modules": len(exported),
        "lib_exported": exported,
        "lib_exports_match": exported == expected_exported,
        "per_module_static": dict(sorted(per_module.items())),
        "per_module_expected": dict(sorted(EXPECTED_MODULES.items())),
        "declarations_static_total": total,
        "expected_declarations_total": EXPECTED_DECL_TOTAL,
        "mismatch": mismatch,
        "extra_files": extra_files,
        "static_ok": static_ok,
        "hygiene": {
            "lf_only": not bad_bytes,
            "bad_bytes": bad_bytes,
            "forbidden_hits": forbidden,
            "no_forbidden_keywords": not forbidden,
        },
        "rattle_tree": tree_info,
    }


def collect_hashes(repo: Path):
    cats: dict[str, list[str]] = {}

    def add(cat: str, p: Path):
        if p.is_file():
            cats.setdefault(cat, []).append(p.relative_to(repo).as_posix())

    src = repo / "m1" / "rattle" / "logic" / "stack"
    for p in sorted((src / "src").glob("*.antt")):
        add("toy_library", p)
    add("toy_library", src / "antt-project.json")

    def walk(cat: str, base: Path, rel_base: Path, skip_dirs=()):
        if not base.exists():
            return
        for p in sorted(base.rglob("*")):
            if not p.is_file():
                continue
            parts = set(p.relative_to(base).parts)
            if parts & set(skip_dirs):
                continue
            if p.suffix == ".pyc" or "__pycache__" in p.parts:
                continue
            add(cat, p)

    walk("prototypes", repo / "prototype" / "budget", repo)
    walk("prototypes", repo / "prototype" / "cert-checker", repo)
    walk("prototypes", repo / "prototype" / "manifest", repo)
    walk("eval_harness", repo / "prototype" / "eval" / "eval", repo, skip_dirs=("out",))
    for name in ("results.json", "manifest.json", "manifest.yaml", "run_eval.log"):
        add("eval_sample_outputs", repo / "prototype" / "eval" / "out" / name)

    for name in ("README.md", "STACK-BOUNDED.md", "evaluation-plan.md", "m1-status.md",
                 "m1-killgate.md", "p0-budget-interface.md", "proof-obligations.md",
                 "first-actions.md", "design-decisions.md", "runtime-notes.md",
                 "witness-notes.md", "paper-outline.md"):
        add("reports", repo / name)
    for p in sorted((repo / "research").glob("*.md")):
        if p.name in ("artifact-2026-12-24.md", "artifact-refresh-2026-12-24.md",
                      "artifact-refresh-1545-2026-12-25.md",
                      "artifact-refresh-1611-2026-12-25.md",
                      "artifact-refresh-1701-2026-12-25.md",
                      "artifact-refresh-1734-2026-12-25.md"):
            continue  # self-reports: excluded to avoid circular checksums on the reports
        add("reports", p)
    add("reports", repo / "research" / "README.md")

    flat = {}
    for cat in sorted(cats):
        seen = set()
        for rel in sorted(cats[cat]):
            if rel in seen:
                continue
            seen.add(rel)
            p = repo / rel
            flat[rel] = {"category": cat, "sha256": sha256_file(p), "bytes": p.stat().st_size}
    return flat


def parse_ran(output: str):
    m = re.search(r"Ran (\d+) tests?", output)
    ok = bool(re.search(r"^OK\b", output, re.M))
    return (int(m.group(1)) if m else None), ok


def main() -> int:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=os.environ.get(
        "RQ1_REPO", r"C:\Users\Avi\Documents\Default Project"))
    ap.add_argument("--tree", default=os.environ.get(
        "RQ1_TREE", r"D:\rq1-work\rattle-src\rattle"))
    ap.add_argument("--artifact", default=str(here))
    ap.add_argument("--antt", default=os.environ.get(
        "RQ1_ANTT", r"D:\rq1-work\target\debug\antt.exe"))
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    tree = Path(args.tree) if args.tree and Path(args.tree).exists() else None
    artifact = Path(args.artifact).resolve()
    artifact.mkdir(parents=True, exist_ok=True)
    antt_path = Path(args.antt) if args.antt else None

    checks = []
    lines = []

    def record(cid, ok, expected, actual, detail="", info=False):
        status = "info" if info else ("pass" if ok else "fail")
        rec = {"id": cid, "status": status, "expected": expected, "actual": actual}
        if detail:
            rec["detail"] = detail
        checks.append(rec)
        tag = "INFO" if info else ("PASS" if ok else "FAIL")
        lines.append(f"[{tag}] {cid}: {actual}" + (f" | {detail}" if detail else ""))

    # ---- static toy library -------------------------------------------------
    lib = scan_library(repo, tree)
    record("library-static", lib["static_ok"],
           f"{EXPECTED_MODULE_COUNT} modules, {EXPECTED_DECL_TOTAL} declarations (static scan matches reported per-module counts)",
           f"{lib['module_count']} modules, {lib['declarations_static_total']} declarations",
           f"Lib exports {lib['lib_exported_modules']} modules; mismatches={lib['mismatch'] or 'none'}")
    hyg = lib["hygiene"]
    record("library-hygiene", hyg["lf_only"] and hyg["no_forbidden_keywords"],
           "LF-only/no BOM, zero forbidden keywords in m1/rattle/logic/stack/src",
           f"bad_bytes={len(hyg['bad_bytes'])}, forbidden={len(hyg['forbidden_hits'])}",
           "m1 tree bytes only; external rattle-src comparison is recorded separately (INFO)")
    tree_ok = lib["rattle_tree"]["identical"]
    record("rattle-tree-compare", bool(tree_ok),
           "m1/rattle/logic/stack/src byte-identical to D:\\rq1-work\\rattle-src\\rattle\\logic\\stack\\src when present",
           f"identical={tree_ok}, mismatched={lib['rattle_tree']['mismatched']}, "
           f"extra_in_tree={lib['rattle_tree'].get('extra_in_tree', [])}",
           "INFO only: external rattle-src may advance concurrently; repo m1 tree remains the artifact source",
           info=True)

    # ---- budget prototype tests --------------------------------------------
    rc, out, err = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                       repo / "prototype" / "budget")
    n, ok = parse_ran(out + "\n" + err)
    budget_ok = rc == 0 and ok and n == EXPECTED_BUDGET_TESTS
    record("budget-prototype-tests", budget_ok, f"{EXPECTED_BUDGET_TESTS}/{EXPECTED_BUDGET_TESTS} OK",
           f"{n}/{EXPECTED_BUDGET_TESTS} tests, exit {rc}", "python -m unittest discover -s tests (cwd prototype/budget)")

    # ---- cert-checker prototype tests --------------------------------------
    rc, out, err = run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                       repo / "prototype" / "cert-checker")
    n, ok = parse_ran(out + "\n" + err)
    cert_ok = rc == 0 and ok and n == EXPECTED_CERT_TESTS
    record("cert-checker-prototype-tests", cert_ok, f"{EXPECTED_CERT_TESTS}/{EXPECTED_CERT_TESTS} OK",
           f"{n}/{EXPECTED_CERT_TESTS} tests, exit {rc}", "python -m unittest discover -s tests (cwd prototype/cert-checker)")

    # ---- manifest generator ------------------------------------------------
    tmp = Path(tempfile.mkdtemp(prefix="rq1-artifact-verify-"))
    gen_info = {"command": "python prototype/manifest/gen_manifest.py --tree m1/rattle --log <nonexistent> --out <tmp>",
                "exit_code": None, "log_used": None, "modules_declared": None,
                "stage": None, "gen_source_declarations_sum": None,
                "note": "generator regex undercounts Allow/Check/StackMachine; static scan above is calibrated"}
    try:
        gm_out = tmp / "gen_manifest.yaml"
        cmd = [sys.executable, str(repo / "prototype" / "manifest" / "gen_manifest.py"),
               "--tree", str(repo / "m1" / "rattle"),
               "--log", str(tmp / "no-such-check.log"), "--out", str(gm_out)]
        rc, out, err = run(cmd, repo)
        gen_info["exit_code"] = rc
        gm_text = gm_out.read_text(encoding="utf-8") if gm_out.exists() else ""
        m = re.search(r"^\s*stage:\s*(\S+)", gm_text, re.M)
        if m:
            gen_info["stage"] = m.group(1)
        m = re.search(r"^\s*log_used:\s*(\S+)", gm_text, re.M)
        if m:
            gen_info["log_used"] = m.group(1) == "True"
        m = re.search(r"^\s*modules_declared:\s*(\d+)", gm_text, re.M)
        if m:
            gen_info["modules_declared"] = int(m.group(1))
        vals = [int(x) for x in re.findall(r"^\s+source_declarations:\s+(\d+)", gm_text, re.M)]
        gen_info["gen_source_declarations_sum"] = sum(vals)
        gen_info["residual_channels_present"] = "residual_channels:" in gm_text
        gen_info["stack_overflow_status"] = (
            "OPEN_PENDING_HAS_RES" if "status: OPEN_PENDING_HAS_RES" in gm_text else None)
        gen_ok = (rc == 0 and gen_info["modules_declared"] == 40
                  and gen_info["log_used"] is False
                  and gen_info["residual_channels_present"])
        record("manifest-generator", gen_ok,
               "exit 0; modules_declared 40 (+Lib = 41); log_used False; residual_channels present",
               f"exit {rc}; modules_declared={gen_info['modules_declared']}; log_used={gen_info['log_used']}; "
               f"source_scan_sum={gen_info['gen_source_declarations_sum']} (heuristic; calibrated scan={lib['declarations_static_total']})",
               f"stage label={gen_info['stage']} (stale 'M1-toy-L3' label from generator); stack_overflow={gen_info['stack_overflow_status']}")

        # ---- eval harness in staging tree ---------------------------------
        stage = tmp / "eval-stage"
        ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "out")
        shutil.copytree(repo / "prototype" / "eval" / "eval", stage / "eval", ignore=ignore)
        shutil.copytree(repo / "prototype" / "budget", stage / "prototype" / "budget",
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copytree(repo / "prototype" / "cert-checker", stage / "prototype" / "cert-checker",
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        rc, out, err = run([sys.executable, "eval/run_eval.py", "--root", "."], stage)
        eval_results_path = stage / "out" / "results.json"
        eval_manifest_path = stage / "out" / "manifest.json"
        eval_info = {"exit_code": rc, "summary": None, "per_experiment": {}, "rows": [],
                     "results_sha256": None, "manifest_sha256": None,
                     "matches_repo_sample_results": None, "verify_line": None}
        eval_ok = False
        if rc == 0 and eval_results_path.exists():
            res = json.loads(eval_results_path.read_text(encoding="utf-8"))
            rows = res.get("rows", [])
            npass = sum(1 for r in rows if r.get("status") == "pass")
            nfail = sum(1 for r in rows if r.get("status") == "fail")
            nblocked = sum(1 for r in rows if r.get("status") == "blocked")
            eval_info["summary"] = {"rows_total": len(rows), "pass": npass, "fail": nfail, "blocked": nblocked}
            per = {}
            for r in rows:
                exp = r.get("experiment", "?")
                per.setdefault(exp, {"pass": 0, "fail": 0, "blocked": 0})
                per[exp][r.get("status", "?")] = per[exp].get(r.get("status", "?"), 0) + 1
            eval_info["per_experiment"] = dict(sorted(per.items()))
            eval_info["rows"] = [
                {"id": r.get("id"), "experiment": r.get("experiment"),
                 "status": r.get("status"), "actual": r.get("actual")}
                for r in rows
            ]
            eval_info["results_sha256"] = sha256_file(eval_results_path)
            if eval_manifest_path.exists():
                eval_info["manifest_sha256"] = sha256_file(eval_manifest_path)
            repo_res = repo / "prototype" / "eval" / "out" / "results.json"
            if repo_res.exists():
                eval_info["matches_repo_sample_results"] = (
                    sha256_file(repo_res) == eval_info["results_sha256"])
            rc2, out2, err2 = run([sys.executable, "eval/make_manifest.py", "--verify", "out/manifest.json"], stage)
            vline = (out2 + err2).strip().splitlines()
            eval_info["verify_line"] = vline[-1] if vline else ""
            eval_ok = (rc == 0 and rc2 == 0
                       and eval_info["summary"] == {"rows_total": 125, "pass": 69, "fail": 0, "blocked": 56}
                       and "manifest OK" in eval_info["verify_line"])
            eval_detail = (f"staged from prototype/eval/eval + prototype/budget + prototype/cert-checker; "
                           f"results matches repo sample={eval_info['matches_repo_sample_results']}; "
                           f"manifest_verify={eval_info['verify_line']}")
        else:
            eval_detail = f"run_eval exit {rc}; stderr tail={err.strip()[-300:]}"
        record("eval-harness-dry-run", eval_ok,
               "125 rows (69 pass, 0 fail, 56 blocked); manifest verify OK",
               (f"{eval_info['summary']['rows_total']} rows ({eval_info['summary']['pass']} pass, "
                f"{eval_info['summary']['fail']} fail, {eval_info['summary']['blocked']} blocked)"
                if eval_info["summary"] else f"no results (exit {rc})"),
               eval_detail)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # ---- hashes / checksums ------------------------------------------------
    files = collect_hashes(repo)
    checksums_lines = [f"{meta['sha256']}  {rel}" for rel, meta in sorted(files.items())]
    checksums_path = artifact / "checksums.sha256"
    checksums_path.write_text("\n".join(checksums_lines) + "\n", encoding="utf-8", newline="\n")

    # ---- antt info (NEVER executed) ---------------------------------------
    antt_info = {"path": str(antt_path) if antt_path else None, "exists": False,
                 "sha256": None, "bytes": None, "invoked": False}
    if antt_path and antt_path.exists():
        antt_info.update({"exists": True, "sha256": sha256_file(antt_path),
                          "bytes": antt_path.stat().st_size})
    record("antt-check", False,
           "manual only: 41 modules, 1915 declarations admitted, 0 rejected, 0 holes, zero warnings, peak 18431.2 MB at 18.0 GB cap (expected; NOT run here)",
           "NOT RUN by verify.py (antt never invoked)",
           f"manual wrapper: {WRAPPER_CMD}", info=True)
    record("antt-binary", antt_info["exists"],
           "D:\\rq1-work\\target\\debug\\antt.exe present (hashed, not executed)",
           f"exists={antt_info['exists']}, sha256={str(antt_info['sha256'])[:16]}...", info=True)

    # ---- section 11 shaped fields -----------------------------------------
    residual_channels = [
        {"kind": "stack_overflow", "status": "OPEN_PENDING_HAS_RES", "blocks_progress": "pending_has_res",
         "note": ("Keep_B forbids StackFault and aborted stack_overflow. PortR proves has_res over "
                  "inhabited InToyR for K_toy; PortR2 ports replay/Keep_BR/fairness/Theorem1R and "
                  "proves the concrete leaf theorem1_leaf_toy_R_core and leaf Keep_BR for 64 <= B; "
                  "LeafClose closes NoResidualAbort K_toy leafProgram (lcLeafNoResidual), constructs "
                  "concrete leaf MIRRun/FairMIR/IsFair/Starts_B (lcMirRun/lcFairMIR/lcFairRun/"
                  "lcStartsB) and lcLeafReplay, proves the fully closed theorem1_leaf_toy_R_closed / "
                  "theorem1_leaf_toy_R_closed_keep, and refutes universal is_built/handshake_code "
                  "(lcNotUniversalBuilt/lcNotUniversalHandshake); ResourcesInst constructs concrete "
                  "modelR/modelT from build_model (a_table ℕ zero) and grounds P0_model/"
                  "leaf_keep_R_model/has_res_model plus P1_model/P2_model/P3_model and "
                  "rowP0_model-rowP3_model over modelR/modelT (P2_model is the per-x form; "
                  "P2_universal_model covers 8256); "
                  "L3Closure refutes universal HypToyL3R/HypL3R/L3ModelL3R/SequentialSubset at the "
                  "leaf, inhabits pointed LeafHypPointed/T1CoreR, MeetsClaim_φ and SequentialSubset "
                  "leaf, and inhabits L3ModelL3R restricted to returned leaf runs; legacy InToy is "
                  "uninhabited (ToyProgram.intoy_uninhabited) so legacy-InToy theorems are vacuous; "
                  "Vacuity proves T1Hyp/T1Hyp_toy empty; ResK (43) proves the K-agnostic ResProof map "
                  "resproof_ignore_K, arbitrary-K has_res_K/HasResR_K/has_res_HasRes_K under KZeroOK, "
                  "and refutes unrestricted arbitrary-K HasResR at the leaf (hasresR_leaf_K_bad_false); "
                  "arbitrary-K HasRes without K-side ensures is refuted; "
                  "arbitrary-program L3ModelL3R and unrestricted legacy L3ModelL3 remain open; "
                  "P03Concrete defines concrete p0Program with exact denotation and proves "
                  "p0_not_intoy_nil (visibility-only pub from proof6), blocks old codeP0-codeP3 (handled-call continuation; P3 "
                  "choose (fin 1) not MIR-producible), and supplies a new non-empty-argument "
                  "InToyR inhabitant puInToy with puRequires/puResProof/pu_keep_R for all B/"
                  "puHasRes (P0-P3 threshold realizations still not achieved); legacy KeepBE/"
                  "Theorem1/Theorem1Closed/Theorem1L3 still use legacy InToy; H1StepMatch (9) proves "
                  "the all-constructor StepMatchPossible wrapper and StepBMatchPossible (actual + stutter); "
                  "H1StepSound (6) threads model-level AllowSoundSt through every live-to-live "
                  "StepMatchPossible/StepBMatchPossible step (stepMatch_AllowSoundSt/stepBMatch_AllowSoundSt) projects the post-step credit equation (stepMatch_AllowSoundSt_credit/stepBMatch_AllowSoundSt_credit; sw-lemmas2 2026-12-30), and derives post-step used <= B (stepMatch_used_le/stepBMatch_used_le; sw-lemmas3 2026-12-30); "
                  "L2SimHalting (17) adds the "
                  "non-degenerate halting l2simHalting over leafRun/callRun, l2simHaltingNoStackFault, "
                  "root-call valid_phi_leaf_call_fits and haltingClosure; "
                  "ResKModel (14) adds K_unit/k_unit_KZeroOK/leaf_keep_tables_R_model/has_res_K_model/"
                  "HasResR_unit_model/leaf_keep_unit_model/leaf_keep_tables_unit_model/has_resR_toy_model/"
                  "pu_keep_R_model/puHasRes_model and the four modelT threshold negatives; ResKReplay (5) adds "
                  "Keep_BE_R_old/has_res_old_BE_K/has_res_K_old_BE/replay_has_res_K_R/replay_has_res_fair_K_R; "
                  "ResKLeaf (1) adds lcLeafReplay_unit for K_unit; L2SimBridge (8) adds FlatCallBudget/"
                  "FlatCallBudgetIndirect/brMirCallsStep/flat_run_call_fits/flat_run_indirect_call_fits plus "
                  "callFitsState_calls/callFitsState_calls_of_le (canonical direct call-step CallFitsState iff credit guard); "
                  "L2SimValidR (1) adds valid_sound_to_no_stack_fault_R and L2SimValidRLeaf (1) adds "
                  "leaf_valid_sound_to_no_stack_fault_R; LeafK (26) proves the closed leaf theorem for "
                  "arbitrary K under KZeroOK K and K.total ≡ some A (theorem1_leaf_K_closed via leafCoreK/"
                  "leafWitnessRK/theorem1_leaf_K_core and generic leafNoResidualK), instantiates K_unit/K_toy "
                  "(theorem1_leaf_unit_R_core/theorem1_leaf_toy_K_core), embeds TableWitness twRun into the "
                  "extended machine (twRunBE/twRunsBE/twEndsBE) and derives twEndClauses_K/tw_table_ends_K/"
                  "tw_table_total_K/tw_table_overflow_clause/twRun_keep_K for arbitrary K; misc2 at f529373 adds "
                  "Term 70->75 (p2_fuel/p2_rec_fd/rootfuel_P2/run_terminates_P2/ends_exists_P2, P2 root fuel at "
                  "8256 via P2_universal, completing the P0-P3 RootFuel family), L3Closure 49->52 (abbrev pub "
                  "l3cMeetsClaim_gen general MeetsClaim_phi constructor + l3cMeetsClaim_no_residual/l3cMeetsClaim_ends "
                  "projections), H1Link 33->34 (abbrev pub AllowSoundSt_used; AllowSoundSt_of_credit reverted at "
                  "18431.7-18431.9 MB allocation failure). Status stays "
                  "OPEN_PENDING_HAS_RES.")},
        {"kind": "heap_overflow", "status": "OPEN", "blocks_progress": True,
         "note": "P3.2; no real-program relation mechanised."},
        {"kind": "table_overflow", "status": "OPEN", "blocks_progress": True,
         "note": "P3.2; generic/witness tables; table_exhausts classified as aborted table_overflow; TableWitness (18) gives a concrete table_exhausts step (twStep2) and concrete twRun/twRuns/twEnds at leafProgramT plus twEndClause for any K; LeafK (26) exposes twStarts/twFair/twRun/twRuns/twEnds and ResK.may_end_as_tableK/ending_clause_tableK (visibility only), embeds twRun into RunBE (twRunBE/twRunsBE/twEndsBE) and proves twEndClauses_K/tw_table_ends_K/tw_table_total_K/tw_table_overflow_clause/twRun_keep_K for arbitrary K under KZeroOK."},
        {"kind": "type_overflow", "status": "OPEN", "blocks_progress": True,
         "note": "P3.2; layout/type depth remains."},
        {"kind": "user_abort", "status": "OPEN_WHEN_MAY_PANIC", "blocks_progress": "depends_on_claim",
         "note": "K_toy.may_panic = false; NoResidualAbort leaf instance open."},
        {"kind": "external_fatal_signal", "status": "MEETSCLAIM_ONLY", "blocks_progress": False,
         "note": "outside toy; MeetsClaim-only on the real side."},
        {"kind": "thread_spawn", "status": "OUT_OF_SCOPE", "blocks_progress": "if reachable",
         "note": "P3.4; no spawn constructor in toy; SequentialSubset scanner only."},
        {"kind": "foreign_code", "status": "OUT_OF_SCOPE", "blocks_progress": "if reachable",
         "note": "P3.3; out of scope."},
    ]

    assumed = [
        {"id": "Theorem1.L2Model", "note": "section parameter: certificate/agreement bridge; not a closed model."},
        {"id": "Theorem1.L3Model", "note": "section parameter: fair non-killed run -> L3Witness (MIR replay + Explains)."},
        {"id": "Theorem1.T1Hyp", "note": "record includes legacy InToy p code; Vacuity proves T1Hyp and T1Hyp_toy uninhabited."},
        {"id": "Theorem1.T1Hyp.has_res", "note": "HasRes for arbitrary Claim K is a hypothesis; K_toy is closed, ResK proves has_res_K/HasResR_K/HasResR under KZeroOK and refutes unrestricted arbitrary-K HasResR at the leaf (hasresR_leaf_K_bad_false); ResKModel adds modelT instances for K_unit/K_toy and ResKReplay adds old-step Keep_BE_R_old and arbitrary-K replay_has_res_K_R/replay_has_res_fair_K_R (ResKLeaf instantiates the leaf replay at K_unit; LeafK proves the closed leaf theorem for arbitrary K under KZeroOK K and K.total ≡ some A: theorem1_leaf_K_closed/leafNoResidualK, with theorem1_leaf_unit_R_core and theorem1_leaf_toy_K_core instances; misc2 at f529373 adds Term 75 P2 root fuel rootfuel_P2/p2_fuel/p2_rec_fd/run_terminates_P2/ends_exists_P2 at 8256 via P2_universal, L3Closure 52 l3cMeetsClaim_gen/l3cMeetsClaim_no_residual/l3cMeetsClaim_ends, H1Link 34 AllowSoundSt_used)."},
        {"id": "Theorem1.T1Hyp.is_built/table_agree/handshake_code/sequential/total/no_residual/side_w", "note": "named premises; only leaf instances in ConcreteT1, universal forms not proved; LeafClose refutes universal is_built/handshake_code at the leaf (lcNotUniversalBuilt/lcNotUniversalHandshake) and proves IsBuiltFrom_phi -> Handshake_code (lcIsBuiltToHandshake); L3Closure refutes universal HypToyL3R/HypL3R at the leaf (l3cNotHypToyL3R/l3cNotHypL3R) and inhabits pointed LeafHypPointed/T1CoreR."},
        {"id": "InToyR port scope", "note": "PortR proves toy match/HasRes/Keep_BR for K_toy over InToyR; PortR2 ports replay/Keep_BR/fairness/Theorem1R over InToyR (table exhaust replayed as old table_exhausts); LeafClose adds the closed leaf theorem and concrete leaf MIRRun/FairMIR/IsFair/Starts_B/replay; ResourcesInst constructs concrete modelR/modelT and grounds P0_model/leaf_keep_R_model/has_res_model plus P1_model/P2_model/P3_model and rowP0_model-rowP3_model over modelR/modelT (P2_model per-x; P2_universal_model at 8256); ResK proves KZeroOK/generic has_res_K plus the leaf arbitrary-K refutation; ResKModel adds K_unit/K_toy modelT instances and the four modelT threshold negatives; ResKReplay adds Keep_BE_R_old, has_res_old_BE_K, has_res_K_old_BE, replay_has_res_K_R and replay_has_res_fair_K_R; ResKLeaf adds lcLeafReplay_unit for K_unit; L2SimBridge adds FlatCallBudget/FlatCallBudgetIndirect and flat_run_call_fits/flat_run_indirect_call_fits; L2SimValidR ports B4 to InToyR (valid_sound_to_no_stack_fault_R) and L2SimValidRLeaf instantiates it at the leaf; L3Closure refutes universal HypToyL3R/L3ModelL3R/SequentialSubset at the leaf and inhabits pointed variants, MeetsClaim_φ and SequentialSubset leaf; P03Concrete defines concrete p0Program with exact denotation, proves p0_not_intoy_nil (visibility-only pub from proof6), blocks old codeP0-codeP3 (handled-call continuation; P3 choose (fin 1) not MIR-producible), and supplies a new non-empty-argument InToyR inhabitant puInToy with puRequires/puResProof/pu_keep_R (all B)/puHasRes (P0-P3 threshold realizations not achieved); legacy KeepBE/Theorem1/Theorem1Closed/Theorem1L3 still take legacy (empty) InToy; leaf and puProgram are the concrete InToyR inhabitants; old codeP0-codeP3 have no InToyR inhabitants."},
        {"id": "ConcreteT1.leaf_toy", "note": "theorem1_leaf_toy (legacy) and theorem1_leaf_toy_R_core (PortR2, InToyR) hold for the concrete leaf instance; LeafClose closes the remaining hypothesis NoResidualAbort K_toy leafProgram (lcLeafNoResidual) and proves fully closed theorem1_leaf_toy_R_closed / theorem1_leaf_toy_R_closed_keep (no remaining hypotheses beyond R, T, it); theorem1_leaf_toy_R universal-field route is not closed (universals refuted); L3Closure refutes universal T1HypR_toy/HypToyL3R/L3ModelL3R at the leaf, inhabits pointed LeafHypPointed/T1CoreR, MeetsClaim_φ and SequentialSubset leaf, and inhabits L3ModelL3R restricted to returned leaf runs; arbitrary-program L3ModelL3R and unrestricted legacy L3ModelL3 remain open; LeafK lifts the closed leaf theorem to arbitrary K under KZeroOK K and K.total ≡ some A (theorem1_leaf_K_closed, generic leafNoResidualK) and instantiates K_unit/K_toy (theorem1_leaf_unit_R_core/theorem1_leaf_toy_K_core), plus arbitrary-K table-ending corollaries (twEndClauses_K/tw_table_overflow_clause)."},
        {"id": "Vacuity", "note": "Keep_BE leaf false for all K,B; Keep_B leaf empty at B=0; Keep_B leaf at B>=64 open; T1Hyp/HypToyL3 empty."},
        {"id": "L2Sim", "note": "L2SimInhabit.l2simCall is the degenerate inhabitant; L2SimHalting (17) adds the non-degenerate halting l2simHalting over concrete leafRun/callRun with a phase-changing simEqR relation, Runs_B, all 8 L2Sim fields, l2simHaltingNoStackFault, root-call valid_phi_leaf_call_fits (Valid+PhiAgree -> CallFitsState + NotStackExhaustStep on the root call), and the 8-tuple haltingClosure; L2SimBridge (8) proves generic all-step flat_run_call_fits/flat_run_indirect_call_fits under the explicit FlatCallBudget/FlatCallBudgetIndirect guards, plus callFitsState_calls/callFitsState_calls_of_le (canonical direct call-step CallFitsState iff the stack-credit guard, sw-lemmas 2026-12-30) (canonical brMirCallsStep, side premises st.used == used and callee.id == g; guard derivation from a run hit the 18 GiB cap and was reverted); L2SimValidR (1) proves valid_sound_to_no_stack_fault_R (InToyR B4 port) and L2SimValidRLeaf (1) its concrete leaf instance; remaining: actual-RunB step correspondence, all-time CallFitsRun, replay discharge, compiled flat/tree correspondence and legacy InToy B4 vacuity; L2SimBudget (2) adds callFitsState_brMirCallsStep (brMirCallsStep satisfies CallFitsState × NotStackExhaustStep under the w-budget) and runB_step_match (single-step RunB MatchPossible -> StepBMatchPossible); L2SimBridge.brMirCallsStep is now pub; guard derivation / flatCallBudget routes and CallFitsRun remain blocked at the 18 GiB cap (misc2 merged after the l2sim3 snapshot: 41 modules / 1915 declarations)."},
        {"id": "Allow model", "note": "ResourcesInst constructs concrete modelR/modelT from build_model (a_table ℕ zero) and grounds P0_model/leaf_keep_R_model/has_res_model plus P1_model/P2_model/P3_model, rowP0_model-rowP3_model and P2_universal_model over modelR/modelT (P2_model is the per-x form); ResK adds KZeroOK/generic has_res_K and the leaf arbitrary-K refutation; ResKModel (14) adds K_unit/K_toy modelT instances, leaf_keep_tables_R_model, pu_keep_R_model/puHasRes_model and the four modelT threshold negatives; ResKReplay (5) adds Keep_BE_R_old/has_res_old_BE_K/has_res_K_old_BE/replay_has_res_K_R/replay_has_res_fair_K_R; ResKLeaf (1) adds lcLeafReplay_unit for K_unit; H1Link (39 declarations) proves the concrete Allow carrier semantics AllowHolds/AllowPossible, the carrier-level moves AllowHolds_drop/rejoin/split_upd/spend_upd, the credit link AllowCredit/AllowSound/AllowSoundSt/model_live_sound/AllowSoundSt_zero/AllowSoundSt_calls, the match-context split/rejoin invariant Saved/CtxPossible/CtxPossible_nil/call/return/allow/model_ctx_nil, and AllowPossible_drop/AllowPossible_drop_model, plus AllowSoundSt_credit (projects (n : N) x (st.used + n === B), sw-lemmas 2026-12-30); H1StepMatch (9) proves the all-constructor StepMatchPossible wrapper (seven constructor lemmas + dispatcher preserving MatchPossible under step_match_enter) and adds StepBMatchPossible (actual dispatches to StepMatchPossible; stutter returns hp, via stepB_match_enter); H1StepSound (6) proves model-level AllowSoundSt threading through every live-to-live StepMatchPossible/StepBMatchPossible step (stepMatch_AllowSoundSt, stepBMatch_AllowSoundSt), plus stepMatch_AllowSoundSt_credit/stepBMatch_AllowSoundSt_credit (sw-lemmas2) and stepMatch_used_le/stepBMatch_used_le (sw-lemmas3); H1Link also adds AllowSoundSt_calls_credit (38 -> 39, sw-lemmas3); remaining open are the cell-level iff/countermodel and trusted Model API gap (RattleSep.Proofs.Model exports only pub build_model; carrier Both/Cells/Key/Index/holds/from_scale/table_at are private), keeping concrete-state AllowSound (a specific carrier state g) unthreaded through step_match_enter (needs a relational carrier-state invariant / trusted model state API)."},
        {"id": "cert-checker", "note": "rq1-stack-cert/1 Python reference model only (synthesized ET_DYN fixtures plus strict static non-PIE ET_EXEC, 838 tests; red-team round 10d integrated (2026-12-30): 8 finding groups fixed (ADC/SBB/XADD/CMPXCHG taint + rbp operands; RORX/MOVBE/BSWAP/SHLD/SHRD/MULX/F7-memory taint; GPR<->XMM/float-convert laundering; matched mov rsp,reg restore depth; dropped rbp/rsp copies taint; LEAVE taint retention; literal rbp SIB/LEA index; identity ALU/rotate/bswap on active provenance), 32 tests in tests/test_redteam_round10d.py (3 stale expectations updated), report research/redteam-round10d-2026-12-30.md; red-team round 10c integrated (2026-12-30): 4 soundness bug classes fixed (xchg r64 with rbp provenance; rbp-relative slot taint incl. resolved rbp-provenance and push [rbp+disp]; lea rsp,[rbp+disp] depth preservation for slot tracking; tainted-pointer arithmetic/cmov-dest taint preservation), 18 tests in tests/test_redteam_round10c.py, report research/redteam-round10c-2026-12-30.md; red-team round 10b integrated (2026-12-30): 4 soundness bug classes fixed (xchg r64 provenance swap; transformed slot loads/stores not raw pointer spills via raw_mov; P3 probe drop on lea rsp,[rbp+disp]; rbp spill/push-pop/XMM/cmov laundering taint), 15 tests in tests/test_redteam_round10b.py, report research/redteam-round10b-2026-12-30.md; red-team round 10 integrated (2026-12-30): 9 soundness bug classes fixed (RT10-1..RT10-9: REX.B mod=0 rm=5 r13 memory, push/pop lea-derived bases, lea provenance propagation/dynamic-index reject, OtherRbpWrite extra_writes in restore/spill matchers, direct/RMW stack_ptr_escape stores, stack spill/reload + push/pop pointer taint, DynEntry rodata witness only plain mov rsp/esp RIP loads, P2 rbp window interval fallback, P3 probe drop on rbp restore), 22 tests in tests/test_redteam_round10.py, reports research/redteam-round10-2026-12-30.md and research/integrate4-round10-2026-12-30.md; round 10 integrated (2026-12-30): rol/ror constprop (imm8/by-1/by-CL masked counts), F7 /4-/7 32/64-bit one-operand mul/imul/div/idiv exact rax/rdx folding with overflow/divide-zero drops, packed integer SSE2 66 0F 60-6D/74-76 read-only decode and 66 0F 71-73 imm8 shift groups, 43 tests in tests/test_round10_decoder.py, report research/checker-round10-2026-12-30.md; round 7 integrated: constprop lea/movx/sal/sar, real-ELF RELRO/dynamic/symbol shapes, folded restore/widening/manifest hardening, E7 prep; red-team fixes: 32-bit stack-base lea, high-byte dest canonicalization, page-granular multi-RELRO and overlapping PT_LOAD rejection; round 8: bitwise/not/neg/imul constprop, cmov/setcc/bsf/bsr/bt/prefetch/movq decoder forms, deterministic fuzz suite; red-team round 8: register-offset memory BT/BTS/BTC rejected unsupported_operand, imm8 0F BA CPU-verified sound, OtherRbpWrite memory metadata preserved in decoder/checker/analyzer, VEX mulx rbp/rsp extra_writes; static ET_EXEC + E7 script: certcheck/elf.py accepts strict static non-PIE ET_EXEC only (no PT_INTERP, no PT_DYNAMIC, e_entry inside file-backed executable PT_LOAD bytes; ET_DYN policy unchanged), scripts/e7_real_elf_prepare.sh static-only policy (static-pie preferred, -fno-pie -no-pie -static fallback, else exit 2; static-tested only, no Linux host), tests/test_elf_exec_static.py 12 tests; round 9 decoder: legacy non-VEX read-class/XMM-only packed float arithmetic 0F 58/59/5C/5E/51 bare/66 width16, converts 0F 5A bare width8/66 width16, packed logical 0F 54/55/56/57 bare/66 and 66 0F DB/DF/EB/EF (bare MMX rejected), comiss/comisd 0F 2F/66 0F 2F width4/8, F2/F3 0F 2D merged with 0F 2C (GPR dest kill, rsp NonConstRsp, rbp OtherRbpWrite; no XMM state tracking, no packed-int/shuffles/movlps/movhps/streaming stores, MMX/x87 rejected), tests/test_round9_decoder.py 19 tests; red-team round 9: Instr.raw_load restricts RIP-relative pointer provenance to plain 64-bit mov loads (transformed RIP loads F2/F3 0F 2C/2D, popcnt family, crc32, movbe, narrower kill provenance), analyzer prov popped via shared _written_gprs every instruction (GPR writes kill stale provenance), tests/test_redteam_round9.py 18 tests; open notes: checker-side register-indirect targets remain an L2 obligation (hand-written cert can claim target lists; baseline contract), section-header SHT_RELA/IRELATIVE on ET_EXEC unparsed/documented residual, ET_EXEC entry unaligned/last-byte policy allowed but analysis requires decodable regions, script untested on Linux; combined fixture 15 certified mir 0..14 + 9 probes mir 15..23, rattle_shapes_pie.elf sha256 ba79a5bf... / plan 23e5cce3..., backend_forms_pie.elf sha256 78adf329... / plan 997f1ff1...; fixture hashes unchanged; 2026-12-29 docs reconciliation round 9 in research/docs-1906-round9-2026-12-29.md, earlier research/docs-1906-2026-12-29.md); not the proved x86 checker; hardened 2026-12-26 with Rattle frame shape (LeaStackAddr lea GPR,[rsp/rbp+disp], non-VEX movaps/movapd, above-entry callee-saved frame-save rule protecting return slot [0,8), matched mov rsp,reg restore typing without DynEntry, analyzer rbp intervals), analyzer intra-function jump-table CFG edges for resolved jmp [rip+slot] read-only slots, explicit probe witnesses for matched restores with drops >= 4096, 64-bit mov reg,rsp copy origins, spilled stack-pointer restore provenance (mov [slot],reg -> mov reg,[same slot] -> mov rsp,reg with exact static rsp drift and strict rejects), targeted rbp fallbacks (mov rsp,rbp from mov rbp,rsp; lea rsp,[rbp+disp] from in-block lea rbp/mov rbp,rsp when rbp Top, checker+analyzer), cross-base spilled slots canonicalized via tracked in-block rbp-rsp gap with exact static rsp drift between store and reload, and LeaStackAddr-derived memory access resolution ([reg+k] accesses mapped to stack depth with rsp drift tracking; overwrite/branch/call/rbp-write ends provenance, rbp Top rejects fp_unknown), 64-bit mov GPR,rbp copy origins, and provenance-preserving pointer arithmetic (exact 64-bit add/sub reg,imm including accumulator forms, lea reg,[reg+k], inc/dec reg, mov reg2,reg copies) feeding accesses, matched restores and spilled-slot origins, rbp-Top gap fallback via tracked in-block rbp-rsp gap for rbp-based LeaStackAddr accesses/direct rbp StackOps/call-jmp [rbp+disp]/probe touches/matched restores/rbp-slot spilled origins (checker+analyzer; unmatched rbp Top still fp_unknown), and decoder neutral codegen forms (xchg accumulator 90-97 with REX.B/66/REX.W, cbw/cwde/cdqe 98, cwd/cdq/cqo 99, lahf 9F, wait 9B, endbr64, multi-byte nop), explicit Leave (C9: rsp := rbp, pop rbp; rbp-Top gap fallback, interval bounds, P2 window drop accounting, P3 explicit probe synthesis), RIP-relative/absolute non-branch memory metadata (Neutral; not stack accesses), and push/pop r/m64 memory forms (stack bounds, red-zone, fp_unknown gap fallback; memory pops abort spilled-restore matching; enter/ret imm16 and privileged/runtime forms still rejected); ud2/syscall remain explicit runtime-only rejections; indexed forms, non-exact/unknown pointer arithmetic, drift through unknown writes, crude widening and a proved x86 checker remain open; 2026-12-27 tooling round adds certcheck/tooling.py (strict rq1-stack-cert-job/1 parser, P2/P3 policy wiring, analyzer emit driver, canonical rq1-stack-cert-manifest/1 sidecar with verification), certcheck/emit_cli.py (emit/verify/verify-manifest), 20 tests (tests/test_tooling.py) and tests/fixtures_elf/ deterministic byte-built ET_DYN static PIE fixture covering Rattle prologue/lea accesses/leave/matched restore/spilled slot/push-pop r/m64/raw+RELA jump tables/P3 probe drop (268 tests total; report research/checker-tooling-elf-2026-12-27.md); 2026-12-27 widening/forms round replaces crude rsp_hi->MAX_PHI/unstable-rbp widening with bounded threshold widening (WIDEN_AFTER 64, ladder to MAX_PHI, per-component snapping, phase-2 post-fixpoint unchanged), adds decoder forms shld/shrd (0F A4/A5/AC/AD), movbe (0F 38 F0/F1), crc32 (F2 0F 38 F0/F1), carries indexed operand metadata (index_reg/scale/sib_base_reg) with conservative indexed_stack_access and stack_ptr_escape reject codes in the shared resolver, adds 45 tests in tests/test_widen_and_forms.py (Rattle end-to-end leave/lea, spilled restore + push/pop r/m, jump table + leave, matched mov rsp,reg restore), keeps enter/ret imm16 rejected with documented reasons (313 tests; report research/checker-widen-forms-2026-12-27.md); 2026-12-27 round 2 adds P2 window transient call dip (CallRel/CallInd peak s+8 checked against reserve and included in W_max, s propagated unchanged: stable-depth loops with call accept, straight-line consecutive calls no longer accumulate, growing loops still reject), decoder 0F AE E8/F0/F8 lfence/mfence/sfence (exact bare encodings, GPR-free Neutral) and 0F AE /7 clflush m8 (read-class StackOp/metadata Neutral; provenance/indexed/red-zone/rbp rules apply; other 0F AE forms reject), expanded deterministic ELF fixture to 11 certified functions mir 0..10 (8 shld_shrd_forms phi 40, 9 movbe_crc32_forms phi 40 incl bswap/popcnt/lzcnt/tzcnt/fences/clflush, 10 call_loop phi 32) + probes mir 11..16 (15 indexed_stack_access_probe, 16 stack_ptr_escape_probe, text span 0x800), 22 tests in tests/test_forms_round2.py (335 tests; report research/checker-forms-round2-2026-12-27.md); 2026-12-27 round 3 hardening adds 13 tests in tests/test_hardening_round3.py (fixed-seed deterministic differential: structured 160 + unstructured 100 + 20 single-bit mutants with no crashes, analyzer/cert/check determinism, claim/explicit policy_report agreement, accepted certs re-verify, independent conservative frame bound and frame_bound = req-1 rejects, targeted out-of-frame cases, 30 random large negative-disp samples, above-entry store and red-zone-with-call rejects; CODES audit 52/52 frozen codes with literal raise sites, 0 dead/reserved; CLI/manifest byte determinism and single-byte tamper detection for cert/manifest/ELF; certcheck/ untouched, no bugs found; 348 tests; report research/checker-hardening-round3-2026-12-27.md); 2026-12-27 round 4 constant-index folding adds Instr.const_imm for full-width B8/C7 reg-immediate moves (decode.py), intra-block consts tracking in _resolve_lea_accesses with kill/clear rules (checker.py) folding constant index*scale into exact stack displacement via _check_access(depth_shift=...) and folded Push/Pop bounds, folded Push/Pop phase-3 validation in analyzer.py with pop post-pop rsp semantics, 36 tests in tests/test_index_constfold.py (const index accepted with exact bounds, negative/large constants, out-of-frame/red-zone still rejected, constant killed by write/branch/call -> indexed_stack_access, non-constant index still rejected, end-to-end analyzer+checker; remaining limits: only full-width mov imm tracked, no copy/arith/xor-zero propagation, no-base SIB not folded, folded spilled-slot restores unsupported_dynamic; 384 tests; report research/checker-index-constfold-2026-12-27.md); 2026-12-27 round 5 adds 8 tests (7 in tests/test_index_constfold.py, 1 in tests/test_tooling.py) covering 32-bit B8+rd / C7 /0 zero-extended and REX.W C7 /0 sign-extended constant-index folding (decode.py already tracked these), no-base SIB kept non-stack when constant/no provenance (provenance index still indexed_stack_access; docstring note in checker.py), and expands the deterministic ELF fixture to 12 certified functions mir 0..11 (new mir 11 const_index_fold @0x1640, frame_bound 80, exercises mov edx,2 + folded indexed stack read) + extras mir 12..17 + new probe 18 killed_const_index_probe @0x1740 (indexed_stack_access at 0x1750); fixture elf sha256 48819adfc4f1f268581d98e8407b5b5571491f8ca457bb02380e82442ef11f0c, plan sha256 bc978e60a4c5d200c402e09e1eaedabc23ccbbabfd5a4a776ffd2a5ee3818ea0; certcheck/checker.py docstring only; 392 tests; report research/checker-const-index-2026-12-27.md); 2026-12-27 round 6 adds sound intra-block constant propagation: additive Instr metadata const_op/const_src/const_width/const_arg in decode.py for mov reg,reg copies (89/8B w=4/8), xor/sub self zero idiom (28/29/30/31 mod=3 dest==src), add/sub imm8/imm32 (81/83, accumulator 05/2D w=4/8), inc/dec reg (FF /0 /1), shl/shr imm8 and D1 by-1 (C1 /4 /5, D1 /4 /5 w=4/8); checker.py _const_result shared helper applied before the _written_gprs kill loop in _resolve_lea_accesses (64-bit exact, 32-bit zero-extend, overflow/underflow/wrap and out-of-width shifts drop to unknown; partial/unknown writes, branch targets, calls/jmps/rets/leave clear); analyzer.py docstring only; 32 new tests in tests/test_index_constprop.py (decode metadata, copy chains, zero idiom, arithmetic propagation, shifts, kills/partial writes, loops/control flow, Rattle-framed end-to-end) and 3 stale no-propagation kill expectations in tests/test_index_constfold.py updated to non-propagated killers; no fixture changes; 424 tests total; report research/checker-const-prop-2026-12-27.md)."},
        {"id": "runtime handshake", "note": "RuntimeConfig fields and preamble check exist only as unbuilt source edits in D:\\rq1-work\\runtime-handshake, D:\\rq1-work\\work-runtime and fresh D:\\rq1-work\\work-runtime2 (full 33-file patch + 5 comment markers; missing exit-125 Prepares case and TheConstants listing copy; report runtime-integration-2026-12-26.md); not built, re-proved or merged; do not merge yet."},
        {"id": "evaluation harness", "note": "dry-run harness only; parses a stale captured 753/15 log; 56 rows blocked; not paper results."},
        {"id": "status docs", "note": "status docs fully reconciled to the 41 modules / 1915 declarations state (zero warnings, peak 18431.2 MB at the 18.0 GB cap) and cert-checker 838/838 at HEAD e54370b (round 10 + red-team round 10 + round 10b + round 10c + round 10d integrated) (2026-12-30 twentieth docs pass, research/docs-1909-2026-12-30.md (cert-checker 708, artifact 265 checksums); 2026-12-30 twenty-first docs pass research/docs-773-2026-12-30.md (cert-checker 773, eval 773, artifact 272 checksums; library advanced to 1915 by sw-lemmas2-2026-12-30.md); 2026-12-30 twenty-second docs pass research/docs-1912-2026-12-30.md (final reconciliation: library 1915/41, cert-checker 773, eval 773, artifact M1-toy-partial-1915 272 checksums now / 273 after docs-1912); 2026-12-30 twenty-third docs pass research/docs-788-2026-12-30.md (cert-checker 788/788 = round 10 + red-team round 10 + red-team round 10b, eval 788, artifact M1-toy-partial-1915 275 checksums now / 276 after docs-788); 2026-12-30 twenty-fourth docs pass research/docs-806-2026-12-30.md (cert-checker 806/806 = round 10 + red-team round 10 + round 10b + round 10c, eval 806, artifact M1-toy-partial-1915 280 checksums now / 280 after docs-806); 2026-12-30 twenty-fifth docs pass research/docs-838-2026-12-30.md (library 1915/41 with H1Link 39, H1StepSound 6, L2SimBridge 8 and sw-lemmas3; cert-checker 838/838 = round 10 + red-team round 10 + round 10b + round 10c + round 10d, eval 838 results/manifest/manifest.yaml d95fe4ed/8bbe22e8/3930022e, artifact M1-toy-partial-1915 282 checksums now including docs-806, sw-lemmas3 and redteam-round10d / 283 after docs-838); reports research/sw-lemmas-2026-12-30.md, research/sw-lemmas2-2026-12-30.md, research/sw-lemmas3-2026-12-30.md, research/redteam-round10d-2026-12-30.md, research/docs-838-2026-12-30.md, research/checker-round10-2026-12-30.md, research/redteam-round10-2026-12-30.md, research/integrate4-round10-2026-12-30.md, research/redteam-round10b-2026-12-30.md, research/docs-788-2026-12-30.md, research/docs-1909-2026-12-30.md, research/docs-1906-round9-2026-12-29.md; reports research/redteam-round8-2026-12-29.md, research/checker-elf-exec-2026-12-29.md, research/checker-round9-2026-12-29.md, research/checker-round9-decoder-2026-12-29.md, research/redteam-round9-2026-12-29.md, research/docs-1906-2026-12-29.md, research/proof6-2026-12-29.md, research/checker-round7-2026-12-29.md, research/redteam-constprop-2026-12-29.md, research/redteam-elf-2026-12-29.md, research/checker-round8-2026-12-29.md, research/checker-e7-prep-2026-12-29.md, research/leafk2-2026-12-29.md, research/h1link2-2026-12-29.md, research/aux-p2-2026-12-29.md, research/p03-realizability-2026-12-29.md, research/l2sim4-2026-12-29.md and earlier 2026-12-27 reports research/checker-const-prop-2026-12-27.md, research/docs-424-2026-12-27.md, research/checker-const-index-2026-12-27.md, research/docs-392-2026-12-27.md, research/trim-imports-2026-12-27.md, research/checker-index-constfold-2026-12-27.md, research/docs-384-2026-12-27.md, research/l2sim3-2026-12-27.md, research/checker-hardening-round3-2026-12-27.md, research/docs-1906-2026-12-27.md, research/misc2-2026-12-27.md, research/checker-forms-round2-2026-12-27.md, research/docs-1885-2026-12-27.md, research/docs-1876-2026-12-27.md, research/leafk-2026-12-27.md and research/checker-widen-forms-2026-12-27.md; earlier docs 392 at 4b4db4f docs-392, 384 at 01c2527 docs-384, 348 at aa661f6 docs-1906, 335 at 518c805 docs-1885, 313 at 522bc86 docs-1876, 268 at 1737bfa docs-268, 248 at 66ca182 docs-248, 218 at 25465b6 docs-218); library: 41 modules / 1915 declarations (H1Link 39: AllowSoundSt_calls_used from proof6 + AllowSoundSt_of_credit from h1link2 + AllowSoundSt_credit from sw-lemmas 2026-12-30 + AllowSoundSt_used_credit from sw-lemmas2 2026-12-30; H1StepSound 6: stepMatch_AllowSoundSt/stepBMatch_AllowSoundSt + stepMatch_AllowSoundSt_credit/stepBMatch_AllowSoundSt_credit from sw-lemmas2 2026-12-30; L2SimBridge 8: flatCallBudget_of_succ + callFitsState_calls/callFitsState_calls_of_le from sw-lemmas 2026-12-30; P03Concrete 96 with visibility-only pub p0_not_intoy_nil; L3Closure 54; LeafK 26; Term 75 pub rootfuel_P2/run_terminates_P2/ends_exists_P2; L2SimBudget 2 callFitsState_brMirCallsStep/runB_step_match; Lib.antt adds pub mod L2SimBudget between pub mod L2SimBridge and pub mod L2SimHalting, 40 pub mod exports + Lib = 41 modules; H1StepMatch 9; all other per-module counts unchanged from 40/1885); unused-import trim at 2f972ab removes 890 wrapper-reported unused import names across 29 logic/stack/src/*.antt files (header use lines only, 0 declaration changes, Lib.antt untouched); canonical wrapper check on rattle-src exit 0, 41 modules / 1915 declarations admitted, 0 rejected, 0 holes, 229 dependency modules, zero warnings, peak process/job 18431.2 MB at the 18.0 GB cap; no memory headroom recovered so the cap-blocked L2Sim call-budget route stays blocked: flatCallBudget_callRun (22528 B at 18431.6 MB), flatCallBudget_of_succ with Check pub marks (22528 B at 18431.7 MB), cdStepLeLive (1408 B at 18432.0 MB), cdStepLe/cdMoveLe and the 8-declaration helper subset (45056 B at 18431.7 MB), L2SimBudget.project_calls_callFits reverted at 4718592 B / 18429.4 MB; general FlatCallBudget/FlatCallBudgetIndirect derivation, CallFitsRun at RunB level remain open (StackMachine.project_step pub mark done); cert-checker 838 tests at HEAD e54370b (round 10 + red-team round 10 + round 10b + round 10c + round 10d + 2026-12-29 round 7 + red-team + round 8 + E7 prep + red-team round 8 + ET_EXEC/E7 script + round 9 decoder + red-team round 9: 708 base + 43 round 10 + 22 red-team round 10 = 773; + 15 red-team round 10b = 788; + 18 red-team round 10c = 806; + 32 red-team round 10d = 838; 424 baseline + 9 E7 + 32 constprop round 7 + 38 real-ELF shapes + 30 hardening round 7 = 533; + 19 red-team constprop + 29 red-team ELF = 581; + 22 constprop round 8 + 21 decoder round 8 + 10 fuzz round 8 = 634; + 25 red-team round 8 = 659; + 12 ET_EXEC + 19 decoder round 9 = 690; + 18 red-team round 9 = 708; red-team fixes: 32-bit stack-base lea, high-byte reg canonicalization, page-granular multi-RELRO and overlapping PT_LOAD rejection; round 8: bitwise/not/neg/imul constprop, cmov/setcc/bsf/bsr/bt/prefetch/movq decoder forms, deterministic fuzz; combined fixture 15 certified mir 0..14 + 9 probes mir 15..23, rattle_shapes_pie.elf sha256 ba79a5bfb0ef703c637351cb36f24274d92d14252838296665ade42e17a243f8, plan sha256 23e5cce3602afc9e82218a5e415d0ee0d6521354b4ceb05b45d2cb002857ca7d; tests/test_certcheck.py sha256 1EA045D8B83CD208F405EE6C63D8CB1E26F129481FCCB3108FD19E7BEB486035 unchanged); eval refresh 838 (125 rows = 69 pass / 0 fail / 56 blocked, E7-SUITE expects Ran 838 tests, OK (exit 0), n == 838, tests_sha256=309f881f86bc, results.json sha256 d95fe4ed16faeb1fc413c5bcd16074358d53936b16b6517d74812d8a4b1cf12c, manifest.json sha256 8bbe22e86bce45bbbb1486a6eb186d5e73a656b631b007ef600b70bd08f573f8, manifest.yaml sha256 3930022ecb907be27738c7a0cf0bf954aab64d6c034264aa25312fdd56651456); artifact stage M1-toy-partial-1915 with 282 checksum files now (including research/docs-806-2026-12-30.md, research/sw-lemmas3-2026-12-30.md and research/redteam-round10d-2026-12-30.md; 283 after research/docs-838-2026-12-30.md); gen_manifest.py modules_declared=40 (+Lib=41); reproduce.ps1 expected line 41 modules / 1915 declarations, zero warnings, peak 18431.2 MB, 838/838 cert tests, 282 checksums now including docs-806, sw-lemmas3 and redteam-round10d (283 after docs-838)."},
    ]

    open_obligations = [
        {"id": "HasRes-arbitrary-K", "note": "ResK (43) proves ResProof is K-agnostic (resproof_ignore_K), has_res_K/HasResR_K/has_res_HasRes_K under KZeroOK K = (trace) -> K.ensures zero (calls_in trace), and refutes unrestricted arbitrary-K HasResR at the leaf (hasresR_leaf_K_bad_false, B=64); arbitrary-K HasRes without a K-side ensures assumption is refuted, not merely open. ResKModel (14) adds K_unit/K_toy modelT instances and four modelT threshold negatives; ResKReplay (5) adds Keep_BE_R_old/has_res_old_BE_K/has_res_K_old_BE/replay_has_res_K_R/replay_has_res_fair_K_R (old-step RunBE only; unrestricted Keep_BE_R over arbitrary RunBE remains false); ResKLeaf (1) adds lcLeafReplay_unit for K_unit; LeafK (26) closes the leaf theorem for arbitrary K under KZeroOK K and K.total ≡ some A (theorem1_leaf_K_closed, leafNoResidualK) with K_unit/K_toy instances, and derives arbitrary-K table-ending corollaries (twEndClauses_K/tw_table_ends_K/tw_table_total_K/tw_table_overflow_clause/twRun_keep_K); KZeroOK stays sufficient, not claimed necessary."},
        {"id": "legacy-InToy-vacuity", "note": "legacy InToy uninhabited (intoy_uninhabited); legacy-InToy theorems vacuous; T1Hyp/T1Hyp_toy empty; Term adds P2 finite root fuel p2_fuel/p2_rec_fd/rootfuel_P2/run_terminates_P2/ends_exists_P2 (RootFuel now P0-P3 at thresholds 96/112/8256 universal/104), still vacuous over legacy InToy."},
        {"id": "legacy-replay-keepbe-theorem1", "note": "Legacy Replay, KeepBE, Theorem1, Theorem1Closed, Theorem1L3 remain intact and still use legacy InToy; PortR2 provides the InToyR versions (replay_has_res_R, Keep_BE_R, theorem1_*_R, theorem1_l3_toy_R)."},
        {"id": "concrete-universal-hypotheses", "note": "LeafClose closes NoResidualAbort K_toy leafProgram and constructs concrete leaf MIRRun/FairMIR/IsFair/Starts_B/replay, proving theorem1_leaf_toy_R_closed and theorem1_leaf_toy_R_closed_keep; theorem1_leaf_toy_R (universal is_built/handshake_code route) and theorem1_with_mir_keep_R are not closed (universals refuted by lcNotUniversalBuilt/lcNotUniversalHandshake); L3Closure refutes universal HypToyL3R/HypL3R/L3ModelL3R/SequentialSubset at the leaf, inhabits pointed LeafHypPointed/T1CoreR, MeetsClaim_φ and SequentialSubset leaf, and inhabits L3ModelL3R restricted to returned leaf runs; arbitrary-program L3ModelL3R and unrestricted legacy L3ModelL3 remain open; LeafK lifts the closed leaf theorem to arbitrary K under KZeroOK K and K.total ≡ some A (theorem1_leaf_K_closed, generic leafNoResidualK) and instantiates K_unit/K_toy (theorem1_leaf_unit_R_core/theorem1_leaf_toy_K_core), plus arbitrary-K table-ending corollaries (twEndClauses_K/tw_table_overflow_clause)."},
        {"id": "leaf-Keep_B", "note": "Keep_BR for leaf at B>=64 proved (leaf_keep_toyw_R); Keep_BE leaf false for all K,B; Keep_B leaf false at B=0; legacy Keep_B at B>=64 open; LeafK adds twRun_keep_K (Keep_BR clauses on twRun for arbitrary K under KZeroOK) and the arbitrary-K table-overflow ending clause tw_table_overflow_clause; arbitrary extended Keep_BE_R runs remain out of scope (PortR2.keep_BE_R_false)."},
        {"id": "L2Sim-nondegenerate", "note": "L2SimHalting (17) proves the non-degenerate halting l2simHalting over concrete leafRun/callRun (phase-changing simEqR, Runs_B, all 8 L2Sim fields), l2simHaltingNoStackFault, root-call valid_phi_leaf_call_fits and haltingClosure; L2SimBridge (8) proves generic all-step flat_run_call_fits/flat_run_indirect_call_fits under explicit FlatCallBudget/FlatCallBudgetIndirect guards; L2SimValidR (1) proves valid_sound_to_no_stack_fault_R (InToyR B4 port) and L2SimValidRLeaf (1) its concrete leaf instance; remaining: deriving the flat guard from a run (reverted at 18 GiB cap), actual-RunB step correspondence, compiled flat/tree simulation and legacy InToy B4 vacuity."},
        {"id": "Allow-model-instance", "note": "ResourcesInst constructs concrete modelR/modelT from build_model (a_table ℕ zero) and grounds P0_model/leaf_keep_R_model/has_res_model plus P1_model/P2_model/P3_model, rowP0_model-rowP3_model and P2_universal_model over modelR/modelT (P2_model is the per-x form); ResK adds KZeroOK/generic has_res_K and the leaf arbitrary-K refutation; ResKModel (14) adds K_unit/k_unit_KZeroOK/leaf_keep_tables_R_model/has_res_K_model/HasResR_unit_model/leaf_keep_unit_model/leaf_keep_tables_unit_model/has_resR_toy_model/pu_keep_R_model/puHasRes_model and four modelT threshold negatives; ResKReplay (5) adds Keep_BE_R_old/has_res_old_BE_K/has_res_K_old_BE/replay_has_res_K_R/replay_has_res_fair_K_R; ResKLeaf (1) adds lcLeafReplay_unit for K_unit; H1Link proves AllowHolds/AllowPossible, the carrier moves, the credit link (AllowCredit/AllowSound/AllowSoundSt/model_live_sound/AllowSoundSt_zero/calls) and the CtxPossible split/rejoin invariant; H1StepMatch (9) proves the all-constructor StepMatchPossible wrapper and StepBMatchPossible (actual + stutter); H1StepSound (6) threads model-level AllowSoundSt through every live-to-live StepMatchPossible/StepBMatchPossible step; cell-level iff/semantic countermodel and the trusted Model API gap remain open (only pub build_model is exported; Both/Cells/Key/Index/holds/from_scale/table_at private), as does concrete-state AllowSound (specific carrier state g) threading through step_match_enter; H1Link adds AllowSoundSt_used then AllowSoundSt_of_credit (h1link2) and AllowSoundSt_calls_used (proof6; 35 -> 36, transfer across call credit via AllowSoundSt_calls + AllowSoundSt_used; 2026-12-29) AllowSoundSt_credit (36 -> 37, projects (n : N) x (st.used + n === B) from AllowSoundSt; sw-lemmas 2026-12-30) and AllowSoundSt_used_credit (37 -> 38, transports the credit equation along st.used === st'.used; sw-lemmas2 2026-12-30) and AllowSoundSt_calls_credit (38 -> 39, post-spend credit projection; sw-lemmas3 2026-12-30), with the earlier reverted allocation at 18431.7-18431.9 MB; generic Rule.Logic/Leads/Measure not built."},
        {"id": "run-hypotheses", "note": "NotStackExhaustStep remains exact; executable/MIR correspondence (RunOf/Explanation -> MIRRun) open; leaf MIRRun/IsFair/Starts_B now concrete (LeafClose), general/universal forms open; L3Closure adds general l3cMeetsClaim_gen (Handshake_code + NoResidualAbort + leaf-shaped ends -> MeetsClaim_φ) plus l3cMeetsClaim_no_residual and l3cMeetsClaim_ends projections."},
        {"id": "real-checker-analyzer-ELF", "note": "no proved analyzer, real x86 checker, real Rattle binary, ELF images or codegen pipeline."},
        {"id": "runtime-handshake", "note": "handshake source unbuilt/unproved; stale runtime theory/answer proofs need regeneration."},
        {"id": "eval-blocked-rows", "note": "56/125 dry-run rows blocked (E1',E2',E3',E5',E7'-real,E8',E9',E10',E11' H-1..H-10, E12'); captured toy log is 753/15 (not the 1906/41 library count); no row is blocked solely on an ELF (real-elf-2026-12-26)."},
        {"id": "antt-1915-check-manual", "note": "AnTT check of the 41-module/1915-declaration tree is expected but NOT run by verify.py; run the 8GiB wrapper manually (18 GiB Job Object cap; never 32GiB)."},
        {"id": "status-doc-drift", "note": "gen_manifest stage label is stale 'M1-toy-L3' and its regex undercounts Allow/Check/StackMachine/ResourcesInst/H1Link/ResK/H1StepMatch/L2SimHalting/H1StepSound/ResKModel/ResKReplay/ResKLeaf/L2SimBridge/L2SimValidR/L2SimValidRLeaf/TableWitness/LeafK (heuristic scan vs calibrated 1915; P03Concrete counted exactly)."},
    ]

    section11 = {
        "manifest_version": 0,
        "kind": "section11-shaped design-stage fields (NOT the P3.5 generated STACK-BOUNDED.json)",
        "stage": "M1-toy-partial-1915",
        "reconciled": "2026-12-30",
        "generated": False,
        "rattle_commit": "3237c14",
        "antt_library": "m1/rattle/logic/stack (byte-identical to rattle-src/rattle/logic/stack/src)",
        "build": {
            "target": "toy-MIR (no ELF, no x86_64-linux image)",
            "rattle_commit": "3237c14",
            "antt_commit": None,
            "opt_level": None,
            "features": None,
            "whole_program": None,
            "config_hash": None,
            "runtime_config": None,
        },
        "binary": None,
        "claim": {
            "name": "K_toy", "always": "Unit {0}", "ensures": "status == 0",
            "may_panic": False, "total": "some usual_assumptions", "detaches": False,
            "limit_present": False, "canonical_claim_hash": None,
            "status": "toy Claim {0,0} definition only; no MeetsClaim/IsBuiltFrom link",
        },
        "budget": {
            "B_root": None, "B_min": None, "E_rt": None, "E_sig": None,
            "E_rt_status": None, "E_sig_scope": None,
            "toy_B": {"P0": "B >= 96", "P1": "B >= 112",
                      "P2": "x < 256 -> B >= 64 + (x + 1) * 32; universal B >= 8256",
                      "P3": "B >= 104"},
            "default_policy": "B_root = rlimit - E_rt - E_sig (proposed)",
        },
        "E_rt_components": {
            "reserve_bytes": 4112, "entry_bytes": 16, "bytes_above_path": 9216,
            "room_algebra": "option_A: S0 - r15 >= B_root + ENTRY_BYTES + E_sig; option_B: S0 - C >= B_root + reserve + ENTRY_BYTES + E_sig",
            "note": "design-stage values only; runtime unbuilt, not measured",
        },
        "table": {
            "phi_hash": None, "function_count": 6,
            "phi_values_sorted": [[0, 64], [1, 32], [2, 48], [3, 32], [4, 40], [5, 24]],
            "symbolic_w": "toy_w : FunctionId -> N; 0->64, 1->32, 2->48, 3->32, 4->40, 5->24, other->0",
            "reachability_set_hash": None, "table_agree": None,
            "status": "toy weight table only; no phi, no TableAgree theorem",
        },
        "certificate": {
            "format_version": "M1 Check.antt toy relation (not the real V(phi,E,pi,rho))",
            "sha256": None, "analyzer_sha256": None, "checker_sha256": None,
            "checker_kind": "relation", "dec_instance": False, "checker_verdict": None,
            "per_function_entries": None, "indirect_sites": None, "probe_sites": None,
            "tls_sites": None, "dynamic_stack_sites": None,
            "probe_obligation": "in_span_plus_precheck_window (design; checker prototype Stage-C)",
            "status": "toy Valid relation + valid_sound; Python rq1-stack-cert/1 reference checker passes 838/838 tests (round 10 rol/ror + F7 mul/div constprop + packed integer SSE2 decode + red-team round 10 + 10b + 10c fixes 2026-12-30; hardened 2026-12-26; tooling + ELF fixtures + bounded widening/decoder forms + round 2 + hardening round 3 + constant-index folding round 4 + round 5 fixture/32-bit consts + round 6 constant propagation 2026-12-27 + round 7 E7 real-ELF preparation, red-team fixes, round 8 bitwise/not/neg/imul constprop + decoder forms + deterministic fuzz, red-team round 8 + static ET_EXEC/E7 script + round 9 legacy SSE decoder + red-team round 9 provenance fixes 2026-12-29); no proved executable checker",
        },
        "proof": {
            "stack_judgment": "toy_partial", "proof_manifest_sha256": None,
            "axioms": [], "new_trusted_primitives": [],
            "trusted_base_manifest_sha256": None, "side_condition_hash": None,
            "side_conditions_ok": None,
            "side_condition_scope": "toy explicit N <= premises on P0-P3; universal P2 threshold 8256; no forall-x Side instantiation",
            "has_res_status": "unproved",
            "has_res_status_detail": "proved for K_toy over legacy InToy (vacuous) and over inhabited InToyR (PortR; concrete leaf Keep_BR); PortR2 proves replay_has_res_R/replay_has_res_fair_R and leaf Keep_BR for 64 <= B; LeafClose closes NoResidualAbort K_toy leafProgram, constructs concrete leaf MIRRun/FairMIR/IsFair/Starts_B and lcLeafReplay, and proves theorem1_leaf_toy_R_closed / theorem1_leaf_toy_R_closed_keep; ResourcesInst constructs concrete modelR/modelT and grounds P0_model/leaf_keep_R_model/has_res_model plus P1_model/P2_model/P3_model and rowP0_model-rowP3_model over modelR/modelT (P2_model per-x; P2_universal_model at 8256); ResK proves ResProof K-agnostic (resproof_ignore_K), arbitrary-K has_res_K/HasResR_K/has_res_HasRes_K under KZeroOK, and refutes unrestricted arbitrary-K HasResR at the leaf (hasresR_leaf_K_bad_false); ResKModel (14) adds K_unit/k_unit_KZeroOK/has_res_K_model/HasResR_unit_model/leaf_keep_unit_model/leaf_keep_tables_unit_model/has_resR_toy_model/leaf_keep_tables_R_model/pu_keep_R_model/puHasRes_model plus the four modelT threshold negatives; ResKReplay (5) adds Keep_BE_R_old/has_res_old_BE_K/has_res_K_old_BE/replay_has_res_K_R/replay_has_res_fair_K_R (old-step RunBE only; Keep_BE_R over arbitrary RunBE remains false); ResKLeaf (1) adds lcLeafReplay_unit for K_unit; H1Link proves concrete AllowHolds/AllowPossible, carrier moves, the credit link AllowCredit/AllowSound/AllowSoundSt/model_live_sound and the CtxPossible split/rejoin invariant; H1StepMatch (9) proves StepMatchPossible and StepBMatchPossible (actual + stutter); H1StepSound (6) threads model-level AllowSoundSt through every live-to-live StepMatchPossible/StepBMatchPossible step, leaving the cell-level iff/semantic countermodel, concrete-state AllowSound threading and trusted Model API gap open; L3Closure refutes universal HypToyL3R/HypL3R/L3ModelL3R/SequentialSubset at the leaf, inhabits pointed variants, MeetsClaim_φ and SequentialSubset leaf, and inhabits L3ModelL3R restricted to returned leaf runs; P03Concrete defines concrete p0Program with exact denotation, proves p0_not_intoy_nil (visibility-only pub from proof6), blocks old codeP0-codeP3 (handled-call continuation; P3 choose (fin 1) not MIR-producible), and supplies non-empty-argument InToyR inhabitant puInToy with puRequires/puResProof/pu_keep_R (all B)/puHasRes; L2SimBridge (8) proves flat_run_call_fits/flat_run_indirect_call_fits under explicit FlatCallBudget/FlatCallBudgetIndirect guards; L2SimValidR (1) ports B4 to InToyR (valid_sound_to_no_stack_fault_R) and L2SimValidRLeaf (1) instantiates it at the leaf; arbitrary-K HasRes without K-side ensures is refuted",
            "keep_b_link": False,
            "status": "ToyProgram.intoy_uninhabited makes legacy-InToy theorems vacuous; PortR proves K_toy HasRes/Keep_BR over InToyR; PortR2 ports replay/Keep_BR/fairness/Theorem1R and proves theorem1_leaf_toy_R_core; LeafClose closes its NoResidualAbort hypothesis (lcLeafNoResidual), supplies concrete leaf MIRRun/IsFair/Starts_B/replay, proves the fully closed theorem1_leaf_toy_R_closed and theorem1_leaf_toy_R_closed_keep, and refutes universal is_built/handshake_code; ResourcesInst constructs concrete modelR/modelT and grounds P0_model/leaf_keep_R_model/has_res_model plus P1_model/P2_model/P3_model and rowP0_model-rowP3_model over modelR/modelT (P2_model per-x; P2_universal_model at 8256); ResK proves ResProof K-agnostic, arbitrary-K has_res_K/HasResR_K/has_res_HasRes_K under KZeroOK, and refutes unrestricted arbitrary-K HasResR at the leaf (hasresR_leaf_K_bad_false); ResKModel (14) adds K_unit/K_toy modelT instances, leaf_keep_tables_R_model, pu_keep_R_model/puHasRes_model and four modelT threshold negatives; ResKReplay (5) adds Keep_BE_R_old, has_res_old_BE_K, has_res_K_old_BE, replay_has_res_K_R and replay_has_res_fair_K_R (old-step RunBE only; Keep_BE_R over arbitrary RunBE stays false); ResKLeaf (1) adds lcLeafReplay_unit for K_unit; H1Link proves concrete AllowHolds/AllowPossible, carrier moves, the credit link AllowSoundSt/model_live_sound and the CtxPossible split/rejoin invariant, with cell-level iff, concrete-state AllowSound threading and trusted Model API gap open; H1StepMatch (9) proves StepMatchPossible and StepBMatchPossible (stutter); H1StepSound (6) threads model-level AllowSoundSt through live-to-live StepMatchPossible/StepBMatchPossible steps and (sw-lemmas2 2026-12-30) projects the post-step credit equation stepMatch_AllowSoundSt_credit/stepBMatch_AllowSoundSt_credit and (sw-lemmas3 2026-12-30) proves the post-step used bound stepMatch_used_le/stepBMatch_used_le; H1Link (39) adds AllowSoundSt_calls_credit (sw-lemmas3 2026-12-30); L2SimBridge (8) proves flat_run_call_fits/flat_run_indirect_call_fits under explicit FlatCallBudget/FlatCallBudgetIndirect guards (guard derivation from a run hit the 18 GiB cap and was reverted; canonical brMirCallsStep only); L2SimValidR (1) proves valid_sound_to_no_stack_fault_R (InToyR B4 port) and L2SimValidRLeaf (1) its concrete leaf instance; L3Closure refutes universal HypToyL3R/HypL3R/L3ModelL3R/SequentialSubset at the leaf, inhabits pointed LeafHypPointed/T1CoreR, MeetsClaim_φ and SequentialSubset leaf, and inhabits L3ModelL3R restricted to returned leaf runs; P03Concrete defines concrete p0Program with exact denotation, proves p0_not_intoy_nil (visibility-only pub from proof6), blocks old codeP0-codeP3, and supplies new non-empty-argument InToyR inhabitant puInToy with pu_requires/puResProof/pu_keep_R (all B)/puHasRes; ConcreteT1 proves legacy leaf theorem1_leaf_toy; Vacuity proves T1Hyp empty and Keep_BE leaf false; legacy restricted Theorem1 still conditional on empty legacy InToy hyp; arbitrary-program L3ModelL3R, unrestricted legacy L3ModelL3 and P0-P3 threshold realizations for concrete programs remain open; arbitrary-K HasRes without K-side ensures is refuted (ResK.hasresR_leaf_K_bad_false) while KZeroOK suffices (ResK.has_res_K)",
        },
        "calls": {
            "syscall_table_sha256": None, "syscalls_needed": None, "runtime_calls": None,
            "handshake_calls": ["sysinfo", "getrlimit", "rt_sigprocmask(arg0=3)", "rt_sigaction", "exit_group"],
            "new_syscalls": [],
            "excluded_calls": ["prlimit64", "clone", "fork", "execve", "sigaltstack",
                               "mprotect_on_own_stack", "mmap_growsdown"],
            "seccomp_notes": None,
            "status": "not applicable to the toy; runtime edits unbuilt in private copies",
        },
        "assumptions": assumed,
        "residual_channels": residual_channels,
        "handshake": {
            "mechanism": "claimed_room_check_after_claim_stack_before_main",
            "status": "proposed_not_implemented",
            "min_claimed_room_expr": "B_root + E_rt + E_sig",
            "reserve_bytes": 4112, "entry_bytes": 16, "bytes_above_path": 9216,
            "room_algebra": {
                "option_A": "S0 - r15 >= B_root + ENTRY_BYTES + E_sig",
                "option_B": "S0 - C >= B_root + reserve + ENTRY_BYTES + E_sig",
                "equivalent": True, "reserve_counted_once": True,
                "entry_bytes_includes_thunk_and_return": True,
            },
            "effective_room_check_after_claim_stack": True,
            "check_before_run_main": True,
            "memory_check": False,
            "outcome_on_failure": "H_fail_exit_excluded_from_claim (H_FAIL=125)",
            "handshake_refusal_excluded_from_claim": True,
            "handshake_code": "Handshake_code(E,B) obligation; L3 record defines shape, no inhabitant",
            "handshake_ok": "Handshake_ok launch premise; L3 record over Input",
            "new_syscalls": [],
            "status_detail": "L3.antt proves room_A_to_B/room_B_to_A/room_equiv/handshake_form_b; source edits in D:\\rq1-work\\work-runtime/work-runtime2 unbuilt/unproved; main repo unchanged; report runtime-integration-2026-12-26.md",
        },
        "reproduce": None,
    }

    tools = {
        "python": {"version": platform.python_version(), "implementation": platform.python_implementation(),
                   "platform": platform.platform()},
        "antt_binary": antt_info,
        "budget_prototype": {"path": "prototype/budget", "version": "prototype-2026-12-23",
                             "tests_expected": EXPECTED_BUDGET_TESTS},
        "certcheck_prototype": {"path": "prototype/cert-checker", "version": "0.1.0",
                                "tests_expected": EXPECTED_CERT_TESTS},
        "eval_harness": {"path": "prototype/eval/eval", "version": "dry-run-M1-2026-12-24",
                         "expected_rows": {"total": 125, "pass": 69, "fail": 0, "blocked": 56}},
        "manifest_generator": {"path": "prototype/manifest/gen_manifest.py"},
        "toy_library": {"path": "m1/rattle/logic/stack/src", "modules": lib["module_count"],
                        "declarations_static_total": lib["declarations_static_total"],
                        "declarations_expected": EXPECTED_DECL_TOTAL},
    }

    checked = [
        {"id": "library-static", "status": checks[0]["status"],
         "note": f"{lib['module_count']} modules, {lib['declarations_static_total']} declarations (static scan matches reported per-module AnTT counts; NOT a typecheck)"},
        {"id": "library-hygiene", "status": checks[1]["status"],
         "note": "LF/no BOM/no CR; no axiom/postulate/opaque/sorry/admit in m1/rattle/logic/stack/src"},
        {"id": "rattle-tree-compare", "status": checks[2]["status"],
         "note": "INFO comparison to external rattle-src tree; external tree may advance concurrently"},
        {"id": "budget-prototype-tests", "status": checks[3]["status"], "note": "27/27 unittest OK"},
        {"id": "cert-checker-prototype-tests", "status": checks[4]["status"], "note": "838/838 unittest OK (round 10 rol/ror + F7 mul/div constprop + packed integer SSE2 decode + red-team round 10 9 bug classes + round 10b 4 + round 10c 4 + round 10d 8 finding groups fixed 2026-12-30; reference model, synthesized fixtures + deterministic byte-built ELF fixture; tooling/emit_cli + widening/forms + round 2 P2 call dip/fences/clflush + round 3 differential hardening + round 4 constant-index folding + round 5 32-bit consts/fixture + round 6 constant propagation 2026-12-27 + round 7 constprop/real-ELF shapes/hardening/E7 prep + red-team fixes + round 8 bitwise/not/neg/imul constprop/decoder forms/deterministic fuzz + red-team round 8 + static ET_EXEC/E7 script + round 9 legacy SSE decoder + red-team round 9 provenance fixes 2026-12-29)"},
        {"id": "manifest-generator", "status": checks[5]["status"],
         "note": "gen_manifest.py exit 0; 40 declared modules + Lib; log_used False; residual ledger present"},
        {"id": "eval-harness-dry-run", "status": checks[6]["status"],
         "note": "125 rows: 69 pass, 0 fail, 56 blocked; make_manifest --verify OK; dry-run shape only"},
        {"id": "file-hashes", "status": "pass",
         "note": f"{len(files)} files hashed into manifest.json and checksums.sha256"},
    ]

    manifest = {
        "artifact_manifest_version": 1,
        "kind": "rq1-artifact-skeleton-manifest",
        "stage": "M1-toy-partial-1915",
        "generated": True,
        "generated_by": "artifact/verify.py",
        "note": ("Skeleton verification manifest (non-AnTT). Manifest version 0 section11 fields are "
                 "design-stage and NOT the generated P3.5 STACK-BOUNDED.json. All 1915/41 counts are "
                 "static scan matching reported per-module AnTT counts; verify.py never runs antt. "
                 "Evaluation rows are dry-run only and not paper results. 2026-12-29 docs reconciled in research/docs-1906-round9-2026-12-29.md (library 1906/41; cert-checker 708; artifact 263 checksums); 2026-12-30 sw-lemmas report research/sw-lemmas-2026-12-30.md adds 3 public lemmas (library 1909/41); 2026-12-30 docs reconciled in research/docs-1909-2026-12-30.md (library 1909/41 at docs pass; then sw-lemmas2 report research/sw-lemmas2-2026-12-30.md adds 3 public lemmas: library 1915/41, artifact 275 checksums; cert-checker 838); 2026-12-30 twenty-third docs pass in research/docs-788-2026-12-30.md at HEAD 35842f9 (library 1915/41; cert-checker 788/788 = round 10 + red-team round 10 + round 10b; eval 788 results/manifest/manifest.yaml c45f64ac/15913736/29770f3f; artifact M1-toy-partial-1915 275 checksums now including docs-1912 and redteam-round10b / 276 after docs-788); 2026-12-30 twenty-fourth docs pass in research/docs-806-2026-12-30.md at HEAD 5838c3c (library 1915/41 with H1Link 39, H1StepSound 6, L2SimBridge 8; cert-checker 838/806 = round 10 + red-team round 10 + round 10b + round 10c; eval 806 results/manifest/manifest.yaml 246b7a8e/a8d4dc13/d9911abb; artifact M1-toy-partial-1915 280 checksums now / 280 after docs-806); 2026-12-30 twenty-fifth docs pass in research/docs-838-2026-12-30.md at HEAD e54370b (library 1915/41 with H1Link 39, H1StepSound 6, L2SimBridge 8 and sw-lemmas3; cert-checker 838/838 = round 10 + red-team round 10 + round 10b + round 10c + round 10d; eval 838 results/manifest/manifest.yaml d95fe4ed/8bbe22e8/3930022e; artifact M1-toy-partial-1915 282 checksums now including docs-806, sw-lemmas3 and redteam-round10d / 283 after docs-838)."),
        "tools": tools,
        "checks": checks,
        "library": lib,
        "eval_rows": eval_info,
        "manifest_generator": gen_info,
        "files": files,
        "checked": checked,
        "assumed": assumed,
        "residual_channels": residual_channels,
        "open_obligations": open_obligations,
        "section11": section11,
    }

    manifest_path = artifact / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=True) + "\n",
                             encoding="utf-8", newline="\n")

    # ---- summary ----------------------------------------------------------
    lines.append(f"[INFO] antt command (manual only): {WRAPPER_CMD}")
    lines.append(f"[INFO] antt raw command: {ANSI_CMD}")
    lines.append(f"[INFO] memory cap: 18 GiB Job Object via check-stack.ps1 (default -CapGb 18); "
                 f"antt --memory-limit 8GiB; never 32GiB")
    lines.append(f"[INFO] manifest: {manifest_path} ({manifest_path.stat().st_size} bytes)")
    lines.append(f"[INFO] checksums: {checksums_path} ({len(checksums_lines)} files)")
    lines.append(f"[INFO] eval results sha256={eval_info.get('results_sha256')} "
                 f"manifest sha256={eval_info.get('manifest_sha256')} "
                 f"matches_repo_sample={eval_info.get('matches_repo_sample_results')}")
    all_ok = all(c["status"] in ("pass", "info") for c in checks)
    lines.append(f"RESULT: {'PASS' if all_ok else 'FAIL'}")

    text = "\n".join(lines)
    print(text)
    (artifact / "verify-output.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
