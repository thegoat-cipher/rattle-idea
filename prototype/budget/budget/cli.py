"""Command-line interface for the P0 budget prototype.

Examples
--------
  python -m budget canon --term "1 + w(0) + x * w(3) + 1"
  python -m budget canon --obligation "x - 1 ≤ B ∧ x ≥ 1"
  python -m budget hash  --obligation "w(0) + x * w(3) + w(3) ≤ B"
  python -m budget table-hash --phi '{"0":64,"1":32,"2":48,"3":32,"4":40,"5":24}'
  python -m budget check --obligation "w(0)+w(1) ≤ B" --params B=96 \
      --phi '{"0":64,"1":32}'
  python -m budget check --obligation "w(0)+x*w(3)+w(3) ≤ B" \
      --requires "x < 256" --domain x=0..255 --params B=8256 --phi phi.json
"""

from __future__ import annotations

import argparse
import itertools
import json
import os
import sys
from typing import Iterable, Mapping, Sequence

from .errors import (
    BudgetError,
    E_BINDING,
    E_CLI,
    E_DOMAIN_TOO_LARGE,
    E_PARAM_RANGE,
)
from .evaluator import (
    check_formula,
    check_obligation,
    formula_dependencies,
    validate_params,
)
from .hashing import (
    canonical_table_json,
    hash_obligation,
    hash_term,
    load_phi_file,
    parse_phi_text,
    phi_hash,
    sha256_hex,
)
from .normalize import (
    canon_nf_formula,
    canon_nf_term,
    load_obligation,
    load_requires,
    load_term,
)
from .parser import MAX_BOUND

MAX_DOMAIN_POINTS = 1_000_000


# ------------------------------------------------------------------- helpers


def _parse_phi_arg(text: str) -> dict[int, int]:
    if os.path.exists(text):
        return load_phi_file(text)
    raw = text
    if raw.startswith("@"):
        path = raw[1:]
        return load_phi_file(path)
    return parse_phi_text(raw)


def _parse_kv_list(entries: Sequence[str] | None) -> dict[str, int]:
    out: dict[str, int] = {}
    for entry in entries or []:
        for item in entry.split(","):
            item = item.strip()
            if not item:
                continue
            if "=" not in item:
                raise BudgetError(E_CLI, f"parameter binding '{item}' is not name=value")
            name, _, value = item.partition("=")
            name = name.strip()
            value = value.strip()
            if not name:
                raise BudgetError(E_CLI, f"empty parameter name in '{item}'")
            if not value.isdigit():
                raise BudgetError(E_PARAM_RANGE, f"parameter {name} must be a decimal natural")
            ivalue = int(value)
            if ivalue >= MAX_BOUND:
                raise BudgetError(E_PARAM_RANGE, f"parameter {name} must be < 2^64")
            if name in out:
                raise BudgetError(E_CLI, f"parameter {name} bound twice")
            out[name] = ivalue
    return validate_params(out)


def _parse_domains(entries: Sequence[str] | None) -> dict[str, tuple[int, int]]:
    out: dict[str, tuple[int, int]] = {}
    for entry in entries or []:
        for item in entry.split(","):
            item = item.strip()
            if not item:
                continue
            if "=" not in item or ".." not in item:
                raise BudgetError(E_CLI, f"domain '{item}' is not name=lo..hi")
            name, _, span = item.partition("=")
            lo_s, _, hi_s = span.partition("..")
            name = name.strip()
            if not name or not lo_s.strip().isdigit() or not hi_s.strip().isdigit():
                raise BudgetError(E_CLI, f"domain '{item}' is not name=lo..hi (natural bounds)")
            lo, hi = int(lo_s), int(hi_s)
            if lo > hi:
                raise BudgetError(E_CLI, f"domain {name}: lo > hi")
            if hi >= MAX_BOUND:
                raise BudgetError(E_PARAM_RANGE, f"domain {name}: hi must be < 2^64")
            if name in out:
                raise BudgetError(E_CLI, f"domain for {name} given twice")
            out[name] = (lo, hi)
    return out


def _load(kind: str, source: str, scope: Iterable[str] | None):
    if kind == "term":
        return load_term(source, scope=scope)
    if kind == "obligation":
        return load_obligation(source, scope=scope)
    if kind == "requires":
        return load_requires(source, scope=scope)
    raise BudgetError(E_CLI, f"unknown expression kind '{kind}'")


def _select_kind(args: argparse.Namespace) -> tuple[str, str]:
    chosen = [
        (kind, getattr(args, kind))
        for kind in ("term", "obligation", "requires")
        if getattr(args, kind) is not None
    ]
    if len(chosen) != 1:
        raise BudgetError(E_CLI, "give exactly one of --term, --obligation, --requires")
    return chosen[0]


def _scope(args: argparse.Namespace) -> set[str] | None:
    if getattr(args, "scope", None) is None:
        return None
    return {s.strip() for s in args.scope.split(",") if s.strip()}


# ------------------------------------------------------------------ commands


def cmd_canon(args: argparse.Namespace) -> int:
    kind, source = _select_kind(args)
    nf = _load(kind, source, _scope(args))
    if kind == "term":
        print(canon_nf_term(nf))
    else:
        print(canon_nf_formula(nf))
    return 0


def cmd_hash(args: argparse.Namespace) -> int:
    kind, source = _select_kind(args)
    nf = _load(kind, source, _scope(args))
    if kind == "term":
        digest = hash_term(nf)
        canonical = canon_nf_term(nf)
    else:
        digest = hash_obligation(nf)
        canonical = canon_nf_formula(nf)
    if getattr(args, "json", False):
        print(json.dumps({"kind": kind, "canonical": canonical, "sha256": digest}))
    else:
        print(digest)
        print(f"canonical: {canonical}")
    return 0


def cmd_table_hash(args: argparse.Namespace) -> int:
    table = _parse_phi_arg(args.phi)
    reachable = None
    if args.reachable is not None:
        reachable = [int(x) for x in args.reachable.split(",") if x.strip()]
    canonical = canonical_table_json(table, reachable=reachable)
    digest = phi_hash(table, reachable=reachable)
    if args.json:
        print(json.dumps({"canonical": canonical, "phi_hash": digest}))
    else:
        print(f"canonical: {canonical}")
        print(f"phi_hash: {digest}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    phi = _parse_phi_arg(args.phi)
    obligation = load_obligation(args.obligation)
    requires = load_requires(args.requires) if args.requires else None

    fixed = _parse_kv_list(args.params)
    domains = _parse_domains(args.domain)

    overlap = set(fixed) & set(domains)
    if overlap:
        raise BudgetError(
            E_BINDING, "parameter(s) both fixed and in a domain: " + ", ".join(sorted(overlap))
        )

    needed: set[str] = set(formula_dependencies(obligation)[0])
    if requires is not None:
        needed |= set(formula_dependencies(requires)[0])
    missing = sorted(needed - set(fixed) - set(domains))
    if missing:
        raise BudgetError(
            E_BINDING, "unbound parameter(s): " + ", ".join(missing)
        )

    domain_names = list(domains)
    total_points = 1
    for name in domain_names:
        lo, hi = domains[name]
        total_points *= hi - lo + 1
        if total_points > MAX_DOMAIN_POINTS:
            raise BudgetError(
                E_DOMAIN_TOO_LARGE,
                f"domain has more than {MAX_DOMAIN_POINTS} points; enumerate in chunks",
            )

    ranges = [range(domains[name][0], domains[name][1] + 1) for name in domain_names]
    checked = 0
    vacuous = 0
    first_failure = None

    for combo in itertools.product(*ranges) if ranges else [()]:
        valuation = dict(fixed)
        valuation.update(zip(domain_names, combo))
        validate_params(valuation)
        if requires is not None and not check_formula(requires, phi, valuation):
            vacuous += 1
            continue
        result = check_obligation(obligation, phi, valuation)
        checked += 1
        if not result.ok:
            first_failure = {
                "valuation": {k: valuation[k] for k in sorted(valuation)},
                "failing": list(result.failing),
            }
            break

    ok = first_failure is None
    payload = {
        "ok": ok,
        "obligation": canon_nf_formula(obligation),
        "checked": checked,
        "vacuous": vacuous,
        "domain_points": total_points,
        "first_failure": first_failure,
    }
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(f"obligation: {payload['obligation']}")
        print(f"checked: {checked}, vacuous: {vacuous}")
        if ok:
            print("result: PASS")
        else:
            print("result: FAIL")
            print(f"  valuation: {json.dumps(first_failure['valuation'], sort_keys=True)}")
            for atom in first_failure["failing"]:
                print(f"  fails: {atom}")
    return 0 if ok else 1


# ------------------------------------------------------------------- parser


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m budget",
        description="P0 canonical budget grammar prototype (not the Rattle/AnTT integration).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    for name, help_text in (
        ("canon", "print the canonical form of a term, obligation, or requires predicate"),
        ("hash", "print the SHA-256 of the canonical bytes"),
    ):
        p = sub.add_parser(name, help=help_text)
        group = p.add_mutually_exclusive_group(required=True)
        group.add_argument("--term", help="closed budget term")
        group.add_argument("--obligation", help="side-condition obligation")
        group.add_argument("--requires", help="requires predicate (parameters only)")
        p.add_argument("--scope", help="comma-separated allowed parameter names")
        if name == "hash":
            p.add_argument("--json", action="store_true")
        p.set_defaults(func=cmd_canon if name == "canon" else cmd_hash)

    p = sub.add_parser("table-hash", help="canonicalize φ and print phi_hash")
    p.add_argument("--phi", required=True, help="φ as a JSON file path or inline JSON object")
    p.add_argument("--reachable", help="comma-separated reachable FunctionIds to restrict to")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_table_hash)

    p = sub.add_parser("check", help="check an obligation under φ and parameter bindings")
    p.add_argument("--obligation", required=True, help="side-condition obligation")
    p.add_argument("--requires", help="optional requires predicate (antecedent scope)")
    p.add_argument("--phi", required=True, help="φ as a JSON file path or inline JSON object")
    p.add_argument("--params", action="append", help="fixed bindings: B=96,x=3 (comma-separated)")
    p.add_argument("--domain", action="append", help="domain: x=0..255 (comma-separated)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_check)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except BudgetError as exc:
        code = f" [{exc.code}]" if exc.code else ""
        print(f"error{code}: {exc.message}", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
