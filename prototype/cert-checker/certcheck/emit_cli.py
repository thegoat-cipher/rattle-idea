"""Command-line driver for certcheck tooling (analyzer + manifest + policy wiring).

    python -m certcheck.emit_cli emit <job.json> [--out-dir DIR] [--elf PATH]
                                             [--policy claim|explicit]
    python -m certcheck.emit_cli verify <elf> <cert> [--policy claim|explicit]
    python -m certcheck.emit_cli verify-manifest <elf> <manifest> [--cert PATH]

`emit` parses a strict rq1-stack-cert-job/1 document, runs the analyzer under
the requested P2/P3 policy, verifies the emitted certificate under both
policies, and writes <stem>.cert.json (when a certificate was produced) and
<stem>.manifest.json into --out-dir.  Exit code 0 only for status "verified".
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from .errors import Reject
from .tooling import (
    POLICIES, emit_job, parse_job_bytes, policy_report, verify_manifest_bytes,
)


def _err(code: str, detail: str = "") -> int:
    print(json.dumps({"error": code, "detail": detail}, sort_keys=True), file=sys.stderr)
    return 2


def _cmd_emit(args) -> int:
    try:
        with open(args.job, "rb") as fh:
            job_bytes = fh.read()
    except OSError as exc:
        return _err("io", f"job: {exc}")
    try:
        job = parse_job_bytes(job_bytes)
    except Reject as exc:
        return _err(exc.code, exc.detail)
    elf_path = args.elf if args.elf is not None else os.path.join(
        os.path.dirname(os.path.abspath(args.job)), job.elf_name)
    try:
        with open(elf_path, "rb") as fh:
            elf_bytes = fh.read()
    except OSError as exc:
        return _err("io", f"elf: {exc}")

    result = emit_job(job, elf_bytes, policy=args.policy)
    out_dir = args.out_dir
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.job))[0]
    manifest_path = os.path.join(out_dir, stem + ".manifest.json")
    cert_path = os.path.join(out_dir, stem + ".cert.json")
    with open(manifest_path, "wb") as fh:
        fh.write(result.manifest_bytes)
    cert_written = None
    if result.cert_bytes is not None:
        with open(cert_path, "wb") as fh:
            fh.write(result.cert_bytes)
        cert_written = cert_path
    print(json.dumps({"status": result.status, "policy": result.policy,
                      "manifest": manifest_path, "certificate": cert_written},
                     sort_keys=True))
    return 0 if result.status == "verified" else 1


def _cmd_verify(args) -> int:
    try:
        with open(args.elf, "rb") as fh:
            elf_bytes = fh.read()
        with open(args.cert, "rb") as fh:
            cert_bytes = fh.read()
    except OSError as exc:
        return _err("io", str(exc))
    report = policy_report(elf_bytes, cert_bytes)
    accepted = report[args.policy]["accepted"]
    print(json.dumps({"policy": args.policy, "accepted": accepted, "report": report},
                     sort_keys=True))
    return 0 if accepted else 1


def _cmd_verify_manifest(args) -> int:
    try:
        with open(args.elf, "rb") as fh:
            elf_bytes = fh.read()
        with open(args.manifest, "rb") as fh:
            manifest_bytes = fh.read()
        cert_bytes = None
        if args.cert is not None:
            with open(args.cert, "rb") as fh:
                cert_bytes = fh.read()
    except OSError as exc:
        return _err("io", str(exc))
    problems = verify_manifest_bytes(manifest_bytes, elf_bytes, cert_bytes)
    print(json.dumps({"ok": not problems, "problems": problems}, sort_keys=True))
    return 0 if not problems else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="certcheck.emit_cli")
    sub = parser.add_subparsers(dest="command", required=True)

    p_emit = sub.add_parser("emit", help="analyze + check + emit cert/manifest")
    p_emit.add_argument("job")
    p_emit.add_argument("--out-dir", default=".")
    p_emit.add_argument("--elf", default=None)
    p_emit.add_argument("--policy", choices=POLICIES, default=None)
    p_emit.set_defaults(func=_cmd_emit)

    p_verify = sub.add_parser("verify", help="check certificate under both policies")
    p_verify.add_argument("elf")
    p_verify.add_argument("cert")
    p_verify.add_argument("--policy", choices=POLICIES, default="claim")
    p_verify.set_defaults(func=_cmd_verify)

    p_man = sub.add_parser("verify-manifest", help="verify manifest bindings and verdicts")
    p_man.add_argument("elf")
    p_man.add_argument("manifest")
    p_man.add_argument("--cert", default=None)
    p_man.set_defaults(func=_cmd_verify_manifest)
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
