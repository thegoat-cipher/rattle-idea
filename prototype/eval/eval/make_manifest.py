#!/usr/bin/env python3
"""Emit / verify the dry-run evaluation manifest (STACK-BOUNDED-shaped).

Reads out/results.json produced by eval/run_eval.py and emits a deterministic
JSON or YAML manifest of the harness run plus a `stack_bounded` object shaped
after evaluation-plan.md section 11. Stdlib only (no PyYAML).

All values are dry-run (M1): unavailable build fields are null. No timings.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

EVAL_SEED = 3405691582
SOURCE_DATE_EPOCH = "1700000000"

TOP_KEYS = [
    "manifest_version", "kind", "stage", "generated", "generated_by", "note",
    "tools", "environment", "eval_run", "stack_bounded",
]
SB_KEYS = [
    "manifest_version", "build", "binary", "claim", "budget", "E_rt_components",
    "table", "certificate", "proof", "calls", "residual_channels", "assumptions",
    "handshake", "reproduce",
]
BUILD_KEYS = [
    "rattle_commit", "antt_commit", "target", "opt_level", "features",
    "whole_program", "config_hash", "runtime_config",
]
CLAIM_KEYS = ["canonical_claim_hash", "total", "may_panic", "detaches", "limit_present"]
BUDGET_KEYS = ["B_root", "B_min", "E_rt", "E_rt_status", "E_sig", "E_sig_scope", "default_policy"]
ERT_KEYS = [
    "reserve_bytes", "entry_bytes", "runtime_helpers_max", "startall_frames",
    "make_tables_frames", "fill_in_pointers_frames", "rt_sigaction_frames",
    "ctor_bytes", "tls_bytes", "bytes_above_path", "room_algebra",
]
TABLE_KEYS = ["phi_hash", "function_count", "phi_values_sorted", "reachability_set_hash", "table_agree"]
CERT_KEYS = [
    "format_version", "sha256", "analyzer_sha256", "checker_sha256", "checker_kind",
    "dec_instance", "checker_verdict", "per_function_entries", "indirect_sites",
    "probe_sites", "tls_sites", "dynamic_stack_sites", "probe_obligation",
]
PROOF_KEYS = [
    "stack_judgment", "proof_manifest_sha256", "axioms", "new_trusted_primitives",
    "side_condition_hash", "side_conditions_ok", "side_condition_scope",
    "has_res_status", "keep_b_link", "trusted_base_manifest_sha256",
]
CALLS_KEYS = [
    "syscall_table_sha256", "syscalls_needed", "runtime_calls", "handshake_calls",
    "new_syscalls", "excluded_calls", "seccomp_notes",
]
HANDSHAKE_KEYS = [
    "mechanism", "status", "min_claimed_room_expr", "reserve_bytes", "entry_bytes",
    "bytes_above_path", "room_algebra", "effective_room_check_after_claim_stack",
    "check_before_run_main", "memory_check", "memory_premise",
    "vdso_pre_main_covered_by_reserve", "vdso_user_code_charge",
    "outcome_on_failure", "failure_marker", "handshake_refusal_excluded_from_claim",
    "handshake_code", "handshake_ok", "new_syscalls",
]
REPRO_KEYS = ["command_hash", "env_allowlist", "seeds", "outputs_sha256"]
ROW_KEYS = ["id", "experiment", "description", "command", "inputs", "expected", "actual", "status", "artifact_hash", "reason"]
RESIDUAL_KINDS = [
    "stack_overflow", "heap_overflow", "table_overflow", "type_overflow",
    "user_abort", "external_fatal_signal", "thread_spawn", "foreign_code",
]


# --------------------------------------------------------------------------- hashing


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    return sha256_bytes(path.read_bytes())


def sha256_tree(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.sha256()
    files = sorted(
        p for p in path.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"
    )
    for p in files:
        rel = p.relative_to(path).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


# --------------------------------------------------------------------------- YAML emitter


def _yaml_scalar(value) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return repr(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    return json.dumps(str(value), ensure_ascii=False)


def _is_block(value) -> bool:
    return isinstance(value, (dict, list)) and len(value) > 0


def _yaml_emit(value, indent: int) -> list[str]:
    pad = "  " * indent
    lines: list[str] = []
    if isinstance(value, dict):
        for k, v in value.items():
            key = k if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", str(k)) else json.dumps(str(k))
            if _is_block(v):
                lines.append(f"{pad}{key}:")
                lines.extend(_yaml_emit(v, indent + 1))
            else:
                if isinstance(v, (dict, list)):
                    inline = "{}" if isinstance(v, dict) else "[]"
                else:
                    inline = _yaml_scalar(v)
                lines.append(f"{pad}{key}: {inline}")
    elif isinstance(value, list):
        for item in value:
            if _is_block(item):
                lines.append(f"{pad}-")
                lines.extend(_yaml_emit(item, indent + 1))
            elif isinstance(item, (dict, list)):
                lines.append(f"{pad}- " + ("{}" if isinstance(item, dict) else "[]"))
            else:
                lines.append(f"{pad}- {_yaml_scalar(item)}")
    else:
        lines.append(f"{pad}{_yaml_scalar(value)}")
    return lines


def to_yaml(value) -> str:
    return "\n".join(_yaml_emit(value, 0)) + "\n"


# --------------------------------------------------------------------------- manifest build


def load_results(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def build_tools(root: Path) -> dict:
    budget_pkg = root / "prototype" / "budget" / "budget"
    cert_pkg = root / "prototype" / "cert-checker" / "certcheck"
    toy_src = root / "eval" / "artifacts" / "toy_library"
    toy_log = root / "eval" / "artifacts" / "toy_check_753.txt"
    toy_files = sorted(toy_src.glob("*.antt")) if toy_src.exists() else []
    return {
        "python": {
            "version": platform.python_version(),
            "implementation": platform.python_implementation(),
        },
        "budget_prototype": {
            "path": "prototype/budget",
            "version": "prototype-2026-12-23",
            "package_sha256": sha256_tree(budget_pkg),
            "tests_sha256": sha256_file(root / "prototype" / "budget" / "tests" / "test_budget.py"),
            "test_count": 27,
        },
        "certcheck_prototype": {
            "path": "prototype/cert-checker",
            "version": "0.1.0",
            "package_sha256": sha256_tree(cert_pkg),
            "tests_sha256": sha256_file(root / "prototype" / "cert-checker" / "tests" / "test_certcheck.py"),
            "fixtures_sha256": sha256_file(root / "prototype" / "cert-checker" / "tests" / "fixtures.py"),
            "test_count": 79,
        },
        "toy_library": {
            "path": "eval/artifacts/toy_library",
            "source_sha256": sha256_tree(toy_src),
            "module_count": len(toy_files),
            "declarations_admitted": 753,
            "rejected": 0,
            "holes": 0,
            "check_output": "eval/artifacts/toy_check_753.txt",
            "check_output_sha256": sha256_file(toy_log),
            "antt_reinvoked": False,
            "note": "captured check output from D:\\rq1-work\\work-thm1wire (2026-12-24); harness never invokes antt",
        },
        "preregistration": {
            "attack_table": "eval/preregistration.tsv",
            "attack_table_sha256": sha256_file(root / "eval" / "preregistration.tsv"),
            "positive_table": "eval/preregistration_positive.tsv",
            "positive_table_sha256": sha256_file(root / "eval" / "preregistration_positive.tsv"),
        },
    }


def build_stack_bounded(tools: dict, results_sha: str | None) -> dict:
    phi_values = [[0, 64], [1, 32], [2, 48], [3, 32], [4, 40], [5, 24]]
    phi_hash = "936c608ce1398783d6b44497ad2ce13883dbff272eda79d8bb73ec5fb9003d2e"
    return {
        "manifest_version": 1,
        "build": {
            "rattle_commit": None,
            "antt_commit": None,
            "target": "x86_64-linux",
            "opt_level": None,
            "features": None,
            "whole_program": None,
            "config_hash": None,
            "runtime_config": None,
        },
        "binary": None,
        "claim": {
            "canonical_claim_hash": None,
            "total": "toy_partial K_toy only; no IsBuiltFrom/MeetsClaim link",
            "may_panic": False,
            "detaches": False,
            "limit_present": False,
        },
        "budget": {
            "B_root": None,
            "B_min": None,
            "E_rt": None,
            "E_rt_status": "asserted_check",
            "E_sig": None,
            "E_sig_scope": "no_handlers",
            "default_policy": "B_root = rlimit - E_rt - E_sig (proposed)",
        },
        "E_rt_components": {
            "reserve_bytes": 4112,
            "entry_bytes": 16,
            "runtime_helpers_max": None,
            "startall_frames": None,
            "make_tables_frames": None,
            "fill_in_pointers_frames": None,
            "rt_sigaction_frames": None,
            "ctor_bytes": None,
            "tls_bytes": None,
            "bytes_above_path": 9216,
            "room_algebra": "option_A: S0 - r15 >= B_root + ENTRY_BYTES + E_sig; option_B: S0 - C >= B_root + reserve + ENTRY_BYTES + E_sig",
        },
        "table": {
            "phi_hash": phi_hash,
            "function_count": 6,
            "phi_values_sorted": phi_values,
            "reachability_set_hash": None,
            "table_agree": None,
        },
        "certificate": {
            "format_version": "rq1-stack-cert/1 prototype schema; no build certificate",
            "sha256": None,
            "analyzer_sha256": None,
            "checker_sha256": None,
            "checker_kind": "executable",
            "dec_instance": False,
            "checker_verdict": None,
            "per_function_entries": None,
            "indirect_sites": None,
            "probe_sites": None,
            "tls_sites": None,
            "dynamic_stack_sites": None,
            "probe_obligation": "in_span_plus_precheck_window",
        },
        "proof": {
            "stack_judgment": "toy_partial",
            "proof_manifest_sha256": None,
            "axioms": [],
            "new_trusted_primitives": [],
            "side_condition_hash": None,
            "side_conditions_ok": None,
            "side_condition_scope": "toy P0-P3 thresholds checked on enumerated points by prototype evaluator; forall x Side(phi,B,params(x)) not checked",
            "has_res_status": "unproved",
            "keep_b_link": False,
            "trusted_base_manifest_sha256": None,
        },
        "calls": {
            "syscall_table_sha256": None,
            "syscalls_needed": None,
            "runtime_calls": None,
            "handshake_calls": [
                "sysinfo", "getrlimit", "rt_sigprocmask(arg0=3)", "rt_sigaction", "exit_group",
            ],
            "new_syscalls": [],
            "excluded_calls": [
                "prlimit64", "clone", "fork", "execve", "sigaltstack",
                "mprotect_on_own_stack", "mmap_growsdown",
            ],
            "seccomp_notes": "not applicable at M1; handshake preamble unbuilt; excluded_calls are design entries",
        },
        "residual_channels": [
            {
                "kind": "stack_overflow",
                "status": "OPEN_PENDING_HAS_RES",
                "blocks_progress": "pending_has_res",
                "note": "Keep_B forbids; has_res proved for K_toy only (HasRes.antt); arbitrary-K HasRes, concrete Program/InToy, L2Sim inhabitation, FairMIR<->IsFair, replay hypotheses, Keep_BE link open at M1",
            },
            {
                "kind": "heap_overflow",
                "status": "OPEN",
                "blocks_progress": True,
                "note": "P3.2; toy has no heap operators; no real-program relation mechanized",
            },
            {
                "kind": "table_overflow",
                "status": "OPEN",
                "blocks_progress": True,
                "note": "generic/witness/for_tables; table_exhausts classified aborted table_overflow",
            },
            {
                "kind": "type_overflow",
                "status": "OPEN",
                "blocks_progress": True,
                "note": "layout/type depth; toy trees exclude",
            },
            {
                "kind": "user_abort",
                "status": "OPEN_WHEN_MAY_PANIC",
                "blocks_progress": "depends_on_claim",
                "note": "K_toy.may_panic = false",
            },
            {
                "kind": "external_fatal_signal",
                "status": "MEETSCLAIM_ONLY",
                "blocks_progress": False,
                "note": "outside toy model; real side MeetsClaim-only",
            },
            {
                "kind": "thread_spawn",
                "status": "OUT_OF_SCOPE",
                "blocks_progress": "if_reachable",
                "note": "StackStep has no spawn constructor; real side needs NoSpawn(p,K) scanners",
            },
            {
                "kind": "foreign_code",
                "status": "OUT_OF_SCOPE",
                "blocks_progress": "if_reachable",
                "note": "P3.3",
            },
        ],
        "assumptions": [
            {"id": "L11.vdsoStack.model", "source": "CLAIM.md L11/Settings", "value": 256},
            {"id": "L11.vdsoStack.compiler_assumption", "source": "DETAILS.md:46", "value": 4088,
             "covered_by": "reserve 4112 (pre-main); user-code clock_gettime charge 4096 pseudo-frame or route through reserve"},
            {"id": "L12.handler_stacks_not_strictly_checked", "source": "CLAIM.md:261", "checked": False},
            {"id": "L13.stack_limit", "source": "CLAIM.md:264", "checked": False},
            {"id": "L18.growth", "source": "CLAIM.md L18", "checked": False},
            {"id": "L20.program_duties", "source": "CLAIM.md L20", "checked": False},
            {"id": "probe_obligation", "source": "RQ1 L2", "checked": True,
             "shape": "in_span_access + precheck_window_le_reserve_or_test_first"},
            {"id": "probe_contract", "source": "RQ1 M21/R3-04", "checked": False},
            {"id": "no_code_relocs", "source": "RQ1 L2/R3-07", "checked": False},
            {"id": "memory_premise", "source": "RQ1 E7/R3-01", "checked_by_handshake": False},
            {"id": "signal_regime", "source": "RQ1 E11/R3-05", "checked": False},
            {"id": "no_spawn", "source": "RQ1 E25 + NoSpawn(p,K)/R3-06", "checked": True,
             "scope": "toy scanners L3.SpawnFreeProgram/SequentialSubset"},
            {"id": "u64_well_formed", "source": "RQ1 E24/R3-08",
             "expr": "B_root + E_rt + E_sig < 2^64", "checked": False},
        ],
        "handshake": {
            "mechanism": "claimed_room_check_after_claim_stack_before_main",
            "status": "proposed_not_implemented",
            "min_claimed_room_expr": "B_root + E_rt + E_sig",
            "reserve_bytes": 4112,
            "entry_bytes": 16,
            "bytes_above_path": 9216,
            "room_algebra": {
                "option_A": "S0 - r15 >= B_root + ENTRY_BYTES + E_sig",
                "option_B": "S0 - C >= B_root + reserve + ENTRY_BYTES + E_sig",
                "equivalent": True,
                "reserve_counted_once": True,
                "entry_bytes_includes_thunk_and_return": True,
            },
            "effective_room_check_after_claim_stack": True,
            "check_before_run_main": True,
            "memory_check": False,
            "memory_premise": "E7 environment premise; handshake checks limit/claimed span only",
            "vdso_pre_main_covered_by_reserve": True,
            "vdso_user_code_charge": "4096_pseudo_frame_at_clock_gettime_or_route_through_reserve",
            "outcome_on_failure": "H_fail_exit_excluded_from_claim",
            "failure_marker": "stderr_marker_or_always_clause_not_reserved_status",
            "handshake_refusal_excluded_from_claim": True,
            "handshake_code": "Handshake_code(E,B) obligation",
            "handshake_ok": "Handshake_ok launch host world B premise",
            "new_syscalls": [],
        },
        "reproduce": {
            "command_hash": None,
            "env_allowlist": ["PYTHONHASHSEED=0", "SOURCE_DATE_EPOCH=1700000000"],
            "seeds": {
                "EVAL_SEED": EVAL_SEED,
                "INPUT_SEED": "sha256(EVAL_SEED || program_id || config)",
                "MUT_SEED": "sha256(EVAL_SEED || program_id || config)",
            },
            "outputs_sha256": {
                "out/results.json": results_sha,
                "eval/artifacts/toy_check_753.txt": tools["toy_library"]["check_output_sha256"],
                "eval/artifacts/toy_library": tools["toy_library"]["source_sha256"],
                "eval/preregistration.tsv": tools["preregistration"]["attack_table_sha256"],
                "eval/preregistration_positive.tsv": tools["preregistration"]["positive_table_sha256"],
                "prototype/budget/budget": tools["budget_prototype"]["package_sha256"],
                "prototype/cert-checker/certcheck": tools["certcheck_prototype"]["package_sha256"],
            },
        },
    }


def build_manifest(root: Path, results_path: Path) -> dict:
    results = load_results(results_path)
    results_sha = sha256_file(results_path)
    tools = build_tools(root)
    rows = results["rows"]
    counts = {
        "rows_total": len(rows),
        "rows_pass": sum(1 for r in rows if r.get("status") == "pass"),
        "rows_fail": sum(1 for r in rows if r.get("status") == "fail"),
        "rows_blocked": sum(1 for r in rows if r.get("status") == "blocked"),
    }
    manifest = {
        "manifest_version": 1,
        "kind": "rq1-eval-harness-run-manifest",
        "stage": "M1-dry-run",
        "generated": True,
        "generated_by": "eval/make_manifest.py",
        "note": (
            "DRY-RUN harness manifest (M1), not a paper result and not the generated build "
            "output of evaluation-plan section 11. `stack_bounded` follows the section 11 "
            "shape with nulls for unavailable build fields; all rows are labelled dry-run. "
            "753 declarations / 15 modules is the captured work-thm1wire check output (antt "
            "not re-invoked). M1 is not green: arbitrary-K HasRes, concrete Program/InToy, "
            "L2Sim inhabitation, FairMIR<->IsFair, replay hypotheses and the Keep_BE link "
            "remain open; has_res is proved for K_toy only."
        ),
        "tools": tools,
        "environment": {
            "platform": platform.platform(),
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "python": platform.python_version(),
            "python_implementation": platform.python_implementation(),
            "cwd": ".",
            "env_allowlist_values": {
                "PYTHONHASHSEED": os.environ.get("PYTHONHASHSEED", "unset"),
                "SOURCE_DATE_EPOCH": SOURCE_DATE_EPOCH,
            },
        },
        "eval_run": {
            "label": "dry-run",
            "stage": "M1-dry-run",
            "harness": "eval/run_eval.py",
            "rows_total": counts["rows_total"],
            "rows_pass": counts["rows_pass"],
            "rows_fail": counts["rows_fail"],
            "rows_blocked": counts["rows_blocked"],
            "rows": rows,
        },
        "stack_bounded": build_stack_bounded(tools, results_sha),
    }
    if results.get("label") != "dry-run":
        manifest["note"] += " WARNING: results label is not dry-run."
    return manifest


# --------------------------------------------------------------------------- verify


def _check_keys(obj, keys, where, errors, allow_null=False):
    if obj is None and allow_null:
        return
    if not isinstance(obj, dict):
        errors.append(f"{where}: expected object, got {type(obj).__name__}")
        return
    missing = [k for k in keys if k not in obj]
    extra = [k for k in obj if k not in keys]
    if missing:
        errors.append(f"{where}: missing keys {missing}")
    if extra:
        errors.append(f"{where}: unknown keys {extra}")


def verify_manifest(manifest: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(manifest, dict):
        return ["manifest root is not an object"]
    _check_keys(manifest, TOP_KEYS, "root", errors)
    if manifest.get("manifest_version") != 1:
        errors.append("root: manifest_version must be 1")
    if not isinstance(manifest.get("eval_run"), dict):
        errors.append("eval_run: missing/not object")
    else:
        er = manifest["eval_run"]
        rows = er.get("rows")
        if not isinstance(rows, list):
            errors.append("eval_run.rows: not a list")
            rows = []
        seen = set()
        counts = {"pass": 0, "fail": 0, "blocked": 0}
        for i, row in enumerate(rows):
            where = f"eval_run.rows[{i}]"
            if not isinstance(row, dict):
                errors.append(f"{where}: not an object")
                continue
            for k in ROW_KEYS:
                if k not in row:
                    errors.append(f"{where}: missing {k}")
            rid = row.get("id")
            if rid in seen:
                errors.append(f"{where}: duplicate id {rid!r}")
            seen.add(rid)
            st = row.get("status")
            if st not in counts:
                errors.append(f"{where}: bad status {st!r}")
            else:
                counts[st] += 1
            if row.get("expected") is None or row.get("actual") is None:
                errors.append(f"{where}: expected/actual must not be null")
            ah = row.get("artifact_hash")
            if ah is not None and not (isinstance(ah, str) and re.fullmatch(r"[0-9a-f]{64}", ah)):
                errors.append(f"{where}: artifact_hash must be null or 64 lowercase hex")
        for k, ck in (("rows_total", "total"), ("rows_pass", "pass"),
                      ("rows_fail", "fail"), ("rows_blocked", "blocked")):
            expected = len(rows) if ck == "total" else counts[ck]
            if er.get(k) != expected:
                errors.append(f"eval_run.{k}: {er.get(k)!r} != {expected}")
    sb = manifest.get("stack_bounded")
    if not isinstance(sb, dict):
        errors.append("stack_bounded: missing/not object")
        return errors
    _check_keys(sb, SB_KEYS, "stack_bounded", errors)
    _check_keys(sb.get("build"), BUILD_KEYS, "stack_bounded.build", errors)
    if sb.get("binary") is not None and not isinstance(sb.get("binary"), dict):
        errors.append("stack_bounded.binary: must be null or object")
    _check_keys(sb.get("claim"), CLAIM_KEYS, "stack_bounded.claim", errors)
    _check_keys(sb.get("budget"), BUDGET_KEYS, "stack_bounded.budget", errors)
    _check_keys(sb.get("E_rt_components"), ERT_KEYS, "stack_bounded.E_rt_components", errors)
    _check_keys(sb.get("table"), TABLE_KEYS, "stack_bounded.table", errors)
    _check_keys(sb.get("certificate"), CERT_KEYS, "stack_bounded.certificate", errors)
    _check_keys(sb.get("proof"), PROOF_KEYS, "stack_bounded.proof", errors)
    _check_keys(sb.get("calls"), CALLS_KEYS, "stack_bounded.calls", errors)
    _check_keys(sb.get("handshake"), HANDSHAKE_KEYS, "stack_bounded.handshake", errors)
    _check_keys(sb.get("reproduce"), REPRO_KEYS, "stack_bounded.reproduce", errors)
    rc = sb.get("residual_channels")
    if not isinstance(rc, list):
        errors.append("stack_bounded.residual_channels: not a list")
    else:
        kinds = []
        for i, entry in enumerate(rc):
            _check_keys(entry, ["kind", "status", "blocks_progress", "note"], f"residual_channels[{i}]", errors)
            if isinstance(entry, dict):
                kinds.append(entry.get("kind"))
                if entry.get("kind") == "stack_overflow":
                    if entry.get("status") not in ("OPEN_PENDING_HAS_RES", "DEFINED_NOT_LINKED"):
                        errors.append("residual stack_overflow must be OPEN_PENDING_HAS_RES/DEFINED_NOT_LINKED at M1, not CLOSED_BY_THEOREM")
        for k in RESIDUAL_KINDS:
            if k not in kinds:
                errors.append(f"residual_channels: missing kind {k}")
    if not isinstance(sb.get("assumptions"), list) or not sb.get("assumptions"):
        errors.append("stack_bounded.assumptions: missing/empty")
    else:
        for i, a in enumerate(sb["assumptions"]):
            if not isinstance(a, dict) or "id" not in a or "source" not in a:
                errors.append(f"assumptions[{i}]: needs id and source")
    hand = sb.get("handshake")
    if isinstance(hand, dict) and isinstance(hand.get("room_algebra"), dict):
        ra = hand["room_algebra"]
        for k in ("option_A", "option_B", "equivalent", "reserve_counted_once", "entry_bytes_includes_thunk_and_return"):
            if k not in ra:
                errors.append(f"handshake.room_algebra: missing {k}")
        if "reserve + ENTRY_BYTES" in str(ra.get("option_A", "")) and "S0 - r15" in str(ra.get("option_A", "")):
            errors.append("handshake.room_algebra: Option A double-counts reserve with S0-r15")
    return errors


# --------------------------------------------------------------------------- CLI


def main() -> int:
    here = Path(__file__).resolve().parent
    default_root = here.parent
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(default_root))
    ap.add_argument("--results", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--format", choices=("json", "yaml"), default="json")
    ap.add_argument("--verify", default="", help="verify a JSON manifest against the schema")
    args = ap.parse_args()
    root = Path(args.root).resolve()

    if args.verify:
        p = Path(args.verify).resolve()
        try:
            m = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"manifest verify FAILED: cannot parse JSON: {e}")
            return 1
        errs = verify_manifest(m)
        if errs:
            print("manifest verify FAILED:")
            for e in errs:
                print(f"  - {e}")
            return 1
        er = m["eval_run"]
        sb = m["stack_bounded"]
        print(
            f"manifest OK: {er['rows_total']} rows "
            f"({er['rows_pass']} pass, {er['rows_fail']} fail, {er['rows_blocked']} blocked); "
            f"residual_channels={len(sb['residual_channels'])}; "
            f"stack_overflow={next(c['status'] for c in sb['residual_channels'] if c['kind'] == 'stack_overflow')}"
        )
        return 0

    results_path = Path(args.results) if args.results else root / "out" / "results.json"
    if not results_path.is_absolute():
        results_path = root / results_path
    manifest = build_manifest(root, results_path)
    errs = verify_manifest(manifest)
    if errs:
        print("internal schema check FAILED:")
        for e in errs:
            print(f"  - {e}")
        return 1
    text = json.dumps(manifest, indent=2, ensure_ascii=False, sort_keys=False) + "\n"
    if args.format == "yaml":
        text = to_yaml(manifest)
    if args.out:
        out = Path(args.out)
        if not out.is_absolute():
            out = root / out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
