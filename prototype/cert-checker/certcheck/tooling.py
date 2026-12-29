"""Tooling layer for rq1-stack-cert/1: analyzer driver, policy wiring, manifests.

Strictly additive to the reference model (canonical.py / checker.py / analyzer.py):
certificate semantics are unchanged and nothing here loosens the checker.

Public surface:

* ``POLICIES`` / ``POLICY_PROFILES`` / ``validate_policy`` -- P2 ("claim":
  P1+P2, probe witnesses forbidden) and P3 ("explicit": P1+P2+P3, probe
  witnesses required for every static lowering >= 4096) policy definitions.
* ``Job`` / ``parse_job_bytes`` -- strict job document for the analyzer driver
  (ELF name, explicit function specs or symbol-derived discovery, root id,
  optional indirect hints, policy, budget). ``discover_functions`` maps
  validated ELF .symtab/.dynsym STT_FUNC symbols to deterministic FuncSpecs.
* ``emit_certificate`` / ``emit_job`` -- run the untrusted analyzer with the
  requested policy, then run the checker under BOTH policies; emit a canonical
  manifest recording the certificate binding, per-function summary, both
  policy verdicts and any analyzer failure.  Never returns a partial
  certificate; a certificate rejected by the checker gets status "rejected".
* ``policy_report`` -- check an existing certificate under both policies.
* ``parse_manifest_bytes`` / ``verify_manifest_bytes`` -- strict manifest
  validation and recomputation of the recorded policy verdicts.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Tuple

from .analyzer import AnalyzerFailure, FuncSpec, analyze
from .canonical import Budget, StackCert, parse_cert, parse_json_bytes
from .checker import RESERVE, check
from .elf import parse_elf
from .errors import CODES, Reject, Verdict

MANIFEST_FORMAT = "rq1-stack-cert-manifest/1"
JOB_FORMAT = "rq1-stack-cert-job/1"
POLICIES = ("claim", "explicit")
SYMBOL_SOURCES = ("auto", "symtab", "dynsym")

POLICY_PROFILES = {
    "claim": {
        "profile": "P1+P2",
        "probe_policy": "claim",
        "probes": "forbidden",
        "description": (
            "P1 interval/well-formedness checks plus the P2 move-first lowering "
            "window; ProbeWitness lists must be empty."
        ),
    },
    "explicit": {
        "profile": "P1+P2+P3",
        "probe_policy": "explicit",
        "probes": "required",
        "description": (
            "P1+P2 plus P3 page-probe witnesses for every static lowering of "
            "4096 bytes or more."
        ),
    },
}

_STATUSES = ("verified", "rejected", "analyzer_failed")
_U64_MAX = (1 << 64) - 1
_U32_MAX = (1 << 32) - 1
_VERDICT_KEYS = ("accepted", "code", "at", "detail", "meta")
_META_KEYS = ("phi", "w_max", "E_sig", "threshold", "reserve")


def validate_policy(policy: str) -> str:
    if policy not in POLICIES:
        raise ValueError(f"unknown probe policy {policy!r}")
    return policy


# --------------------------------------------------------------------------- job document

@dataclass(frozen=True)
class Job:
    elf_name: str
    functions: Tuple[FuncSpec, ...]
    names: Dict[int, str]
    root_id: int
    hints: Dict[int, List[int]]
    policy: str
    budget: Optional[Budget]
    symbol_source: Optional[str] = None


def _is_uint(v: Any, limit: int) -> bool:
    return type(v) is int and 0 <= v <= limit


def _job_addr(v: Any, what: str) -> int:
    if type(v) is int:
        n = v
    elif (isinstance(v, str) and len(v) > 2 and v[:2].lower() == "0x"
          and all(c in "0123456789abcdefABCDEF" for c in v[2:])):
        n = int(v, 16)
    else:
        raise Reject("malformed", f"job: {what}: expected integer or 0x-hex string")
    if n < 0 or n > _U64_MAX:
        raise Reject("malformed", f"job: {what}: out of u64 range")
    return n


def _job_obj(v: Any, required: tuple, optional: tuple = (), what: str = "object") -> dict:
    if not isinstance(v, dict):
        raise Reject("malformed", f"job: {what}: expected object")
    allowed = set(required) | set(optional)
    for k in v:
        if k not in allowed:
            raise Reject("malformed", f"job: {what}: unknown key {k!r}")
    for k in required:
        if k not in v:
            raise Reject("malformed", f"job: {what}: missing key {k!r}")
    return v


def parse_job_bytes(data: bytes) -> Job:
    """Parse a strict rq1-stack-cert-job/1 document. Raises Reject('malformed').

    Function specs are either explicit (`functions` array) or derived from ELF
    STT_FUNC symbols (`symbols`: {"source": "auto"|"symtab"|"dynsym"}); the two
    forms are mutually exclusive. Symbol-derived function ids are assigned 0..N-1
    in ascending entry-address order at emit time.
    """
    obj = parse_json_bytes(data)
    o = _job_obj(obj, ("format", "elf", "root_id"),
                 ("functions", "symbols", "hints", "policy", "budget"), "job")
    if o["format"] != JOB_FORMAT:
        raise Reject("malformed", f"job: format must be {JOB_FORMAT!r}")
    elf_name = o["elf"]
    if not isinstance(elf_name, str) or not elf_name or "\x00" in elf_name:
        raise Reject("malformed", "job: elf must be a non-empty string")
    root_id = o["root_id"]
    if not _is_uint(root_id, _U32_MAX):
        raise Reject("malformed", "job: root_id: expected u32")
    has_funcs = "functions" in o
    has_syms = "symbols" in o
    if has_funcs and has_syms:
        raise Reject("malformed", "job: functions and symbols are mutually exclusive")
    if not has_funcs and not has_syms:
        raise Reject("malformed", "job: missing functions")
    specs: List[FuncSpec] = []
    names: Dict[int, str] = {}
    symbol_source: Optional[str] = None
    if has_syms:
        so = _job_obj(o["symbols"], (), ("source",), "symbols")
        src = so.get("source", "auto")
        if src not in SYMBOL_SOURCES:
            raise Reject("malformed", f"job: symbols.source must be one of {SYMBOL_SOURCES}")
        symbol_source = src
    else:
        fn_list = o["functions"]
        if not isinstance(fn_list, list) or not fn_list:
            raise Reject("malformed", "job: functions must be a non-empty array")
        seen_ids = set()
        for i, item in enumerate(fn_list):
            what = f"functions[{i}]"
            fo = _job_obj(item, ("mir_id", "entry", "size"), ("name",), what)
            mid = fo["mir_id"]
            if not _is_uint(mid, _U32_MAX):
                raise Reject("malformed", f"job: {what}.mir_id: expected u32")
            if mid in seen_ids:
                raise Reject("malformed", f"job: {what}.mir_id: duplicate {mid}")
            seen_ids.add(mid)
            entry = _job_addr(fo["entry"], f"{what}.entry")
            size = fo["size"]
            if not _is_uint(size, _U64_MAX) or size == 0:
                raise Reject("malformed", f"job: {what}.size: expected positive u64")
            if "name" in fo:
                if not isinstance(fo["name"], str):
                    raise Reject("malformed", f"job: {what}.name: expected string")
                names[mid] = fo["name"]
            specs.append(FuncSpec(mid, entry, size))

    hints: Dict[int, List[int]] = {}
    if "hints" in o:
        hlist = o["hints"]
        if not isinstance(hlist, list):
            raise Reject("malformed", "job: hints must be an array")
        for i, item in enumerate(hlist):
            what = f"hints[{i}]"
            ho = _job_obj(item, ("pc", "targets"), (), what)
            pc = _job_addr(ho["pc"], f"{what}.pc")
            if pc in hints:
                raise Reject("malformed", f"job: {what}.pc: duplicate {pc:#x}")
            tgts = ho["targets"]
            if not isinstance(tgts, list) or not tgts:
                raise Reject("malformed", f"job: {what}.targets: expected non-empty array")
            for t in tgts:
                if not _is_uint(t, _U32_MAX):
                    raise Reject("malformed", f"job: {what}.targets[]: expected u32")
            hints[pc] = [int(t) for t in tgts]

    policy = o.get("policy", "claim")
    if policy not in POLICIES:
        raise Reject("malformed", f"job: policy must be one of {POLICIES}")

    budget: Optional[Budget] = None
    if "budget" in o:
        bo = _job_obj(o["budget"], ("B_root", "E_rt", "E_sig"), (), "budget")
        vals = {}
        for k in ("B_root", "E_rt", "E_sig"):
            if not _is_uint(bo[k], _U64_MAX):
                raise Reject("malformed", f"job: budget.{k}: expected u64")
            vals[k] = bo[k]
        threshold = vals["B_root"] + vals["E_rt"] + vals["E_sig"]
        budget = Budget(B_root=vals["B_root"], E_rt=vals["E_rt"], E_sig=vals["E_sig"],
                        reserve=RESERVE, threshold=threshold)

    return Job(elf_name=elf_name, functions=tuple(specs), names=names,
               root_id=root_id, hints=hints, policy=policy, budget=budget,
               symbol_source=symbol_source)


def discover_functions(elf_bytes: bytes, source: str = "auto") -> Tuple[List[FuncSpec], Dict[int, str]]:
    """Discover deterministic FuncSpecs from ELF .symtab/.dynsym STT_FUNC symbols.

    Returns (specs, names) with mir_id 0..N-1 assigned in ascending entry
    address order. Raises Reject('elf_bounds') for malformed ELF/symbol tables,
    undefined/zero-size/out-of-range/overlapping symbols.
    """
    if source not in SYMBOL_SOURCES:
        raise ValueError(f"unknown symbol source {source!r}")
    img = parse_elf(bytes(elf_bytes))
    syms = img.function_symbols(source)
    specs: List[FuncSpec] = []
    names: Dict[int, str] = {}
    for mid, sym in enumerate(syms):
        specs.append(FuncSpec(mid, sym.entry, sym.size))
        names[mid] = sym.name
    return specs, names


# --------------------------------------------------------------------------- policy wiring

def _at_list(at) -> Optional[List[int]]:
    return [at[0], at[1]] if at is not None else None


def _verdict_obj(v: Verdict) -> dict:
    meta: Dict[str, Any] = {}
    for k, val in v.meta.items():
        if k == "phi":
            meta["phi"] = {str(m): int(b) for m, b in sorted(val.items())}
        elif k in _META_KEYS and type(val) is int:
            meta[k] = val
        else:
            meta[k] = int(val) if type(val) is int else str(val)
    return {
        "accepted": bool(v.accepted),
        "code": v.code,
        "at": _at_list(v.at),
        "detail": v.detail,
        "meta": meta,
    }


def policy_report(elf_bytes: bytes, cert_bytes: bytes) -> Dict[str, dict]:
    """Run the checker on (elf, cert) under both P2 and P3 policies."""
    out: Dict[str, dict] = {}
    for pol in POLICIES:
        out[pol] = _verdict_obj(check(elf_bytes, cert_bytes, probe_policy=pol))
    return out


# --------------------------------------------------------------------------- emit driver

@dataclass(frozen=True)
class EmitResult:
    status: str                      # "verified" | "rejected" | "analyzer_failed"
    policy: str
    cert: Optional[StackCert]
    cert_bytes: Optional[bytes]
    manifest: dict
    manifest_bytes: bytes
    failure: Optional[dict] = None

    @property
    def ok(self) -> bool:
        return self.status == "verified"


def _manifest_obj(image_sha: str, image_size: int, policy: str, status: str,
                  cert_sha: Optional[str], cert_size: Optional[int],
                  analyzer: Optional[dict], functions: List[dict],
                  report: Optional[Dict[str, dict]], failure: Optional[dict]) -> dict:
    return {
        "format": MANIFEST_FORMAT,
        "image": {"sha256": image_sha, "size": image_size},
        "policy": policy,
        "status": status,
        "certificate": (None if cert_sha is None
                        else {"sha256": cert_sha, "size": cert_size}),
        "analyzer": analyzer,
        "functions": functions,
        "policy_report": report,
        "failure": failure,
    }


def serialize_manifest(manifest: dict) -> bytes:
    return json.dumps(manifest, separators=(",", ":"), ensure_ascii=True,
                      sort_keys=False).encode("utf-8")


def _function_summary(cert: StackCert) -> List[dict]:
    out = []
    for f in sorted(cert.functions, key=lambda x: x.mir_id):
        out.append({
            "mir_id": f.mir_id,
            "entry": f.entry,
            "size": f.size,
            "frame_bound": f.frame_bound,
            "probes": len(f.probes),
            "dynamic": len(f.dynamic),
        })
    return out


def _analyzer_failed_result(image_sha: str, image_size: int,
                            policy: str, cls: str, detail: str, at) -> EmitResult:
    failure = {"class": cls, "detail": detail, "at": _at_list(at)}
    manifest = _manifest_obj(image_sha, image_size, policy, "analyzer_failed",
                             None, None, None, [], None, failure)
    return EmitResult(status="analyzer_failed", policy=policy, cert=None,
                      cert_bytes=None, manifest=manifest,
                      manifest_bytes=serialize_manifest(manifest), failure=failure)


def emit_certificate(elf_bytes: bytes, functions: Iterable[FuncSpec], root_id: int,
                     *, policy: str = "claim", hints: Optional[Dict[int, List[int]]] = None,
                     budget: Optional[Budget] = None,
                     analyzer_name: str = "certcheck-analyzer",
                     analyzer_version: str = "0.1.0") -> EmitResult:
    """Analyze + check + manifest under `policy` ("claim" or "explicit").

    The analyzer runs untrusted with the matching probe policy; the emitted
    bytes are then checked under BOTH policies.  `status` is "verified" only
    when the checker accepts the certificate under the requested policy;
    "rejected" records a certificate the checker refuses; "analyzer_failed"
    records an AnalyzerFailure (no certificate bytes are produced).
    """
    validate_policy(policy)
    elf_bytes = bytes(elf_bytes)
    image_sha = hashlib.sha256(elf_bytes).hexdigest()
    image_size = len(elf_bytes)
    try:
        cert, cert_bytes = analyze(
            elf_bytes, list(functions), root_id, budget=budget, hints=hints,
            probe_policy=policy, analyzer_name=analyzer_name,
            analyzer_version=analyzer_version,
        )
    except AnalyzerFailure as exc:
        return _analyzer_failed_result(image_sha, image_size, policy,
                                       exc.cls, exc.detail, exc.at)

    report = policy_report(elf_bytes, cert_bytes)
    status = "verified" if report[policy]["accepted"] else "rejected"
    cert_sha = hashlib.sha256(cert_bytes).hexdigest()
    analyzer = {"name": cert.analyzer.name, "version": cert.analyzer.version}
    manifest = _manifest_obj(image_sha, image_size, policy, status, cert_sha,
                             len(cert_bytes), analyzer, _function_summary(cert),
                             report, None)
    return EmitResult(status=status, policy=policy, cert=cert, cert_bytes=cert_bytes,
                      manifest=manifest, manifest_bytes=serialize_manifest(manifest),
                      failure=None)


def emit_job(job: Job, elf_bytes: bytes, *, policy: Optional[str] = None) -> EmitResult:
    """Emit for a parsed Job, optionally overriding its policy (e.g. CLI --policy).

    Explicit-function jobs use `job.functions` unchanged. Symbol-derived jobs
    discover validated STT_FUNC symbols from the ELF at emit time; a discovery
    Reject becomes an "analyzer_failed" manifest with failure class "elf".
    """
    pol = validate_policy(job.policy if policy is None else policy)
    elf_bytes = bytes(elf_bytes)
    functions = job.functions
    if job.symbol_source is not None:
        try:
            functions, _names = discover_functions(elf_bytes, job.symbol_source)
        except Reject as exc:
            image_sha = hashlib.sha256(elf_bytes).hexdigest()
            return _analyzer_failed_result(image_sha, len(elf_bytes),
                                           pol, "elf", f"{exc.code}: {exc.detail}", exc.at)
    return emit_certificate(elf_bytes, functions, job.root_id, policy=pol,
                            hints=job.hints, budget=job.budget)


# --------------------------------------------------------------------------- manifest parsing

def _m_obj(v: Any, required: tuple, optional: tuple = (), what: str = "manifest") -> dict:
    if not isinstance(v, dict):
        raise Reject("malformed", f"manifest: {what}: expected object")
    allowed = set(required) | set(optional)
    for k in v:
        if k not in allowed:
            raise Reject("malformed", f"manifest: {what}: unknown key {k!r}")
    for k in required:
        if k not in v:
            raise Reject("malformed", f"manifest: {what}: missing key {k!r}")
    return v


def _m_sha(v: Any, what: str) -> str:
    if not isinstance(v, str) or len(v) != 64 or any(c not in "0123456789abcdef" for c in v):
        raise Reject("malformed", f"manifest: {what}: expected 64 lowercase hex digits")
    return v


def _m_uint(v: Any, bits: int, what: str) -> int:
    limit = (1 << bits) - 1
    if type(v) is not int or v < 0 or v > limit:
        raise Reject("malformed", f"manifest: {what}: expected u{bits}")
    return v


def _m_at(v: Any, what: str) -> Optional[List[int]]:
    if v is None:
        return None
    if not isinstance(v, list) or len(v) != 2:
        raise Reject("malformed", f"manifest: {what}: expected null or [mir_id, pc]")
    return [_m_uint(v[0], 32, f"{what}[0]"), _m_uint(v[1], 64, f"{what}[1]")]


def _m_verdict(v: Any, what: str) -> Optional[dict]:
    if v is None:
        return None
    o = _m_obj(v, _VERDICT_KEYS, (), what)
    if type(o["accepted"]) is not bool:
        raise Reject("malformed", f"manifest: {what}.accepted: expected boolean")
    if o["accepted"]:
        if o["code"] is not None:
            raise Reject("malformed", f"manifest: {what}.code: accepted verdict must have null code")
    elif not isinstance(o["code"], str) or o["code"] not in CODES:
        raise Reject("malformed", f"manifest: {what}.code: rejected verdict needs a frozen code")
    _m_at(o["at"], f"{what}.at")
    if not isinstance(o["detail"], str):
        raise Reject("malformed", f"manifest: {what}.detail: expected string")
    meta = o["meta"]
    if not isinstance(meta, dict):
        raise Reject("malformed", f"manifest: {what}.meta: expected object")
    for k, val in meta.items():
        if k not in _META_KEYS:
            raise Reject("malformed", f"manifest: {what}.meta: unknown key {k!r}")
        if k == "phi":
            if not isinstance(val, dict):
                raise Reject("malformed", f"manifest: {what}.meta.phi: expected object")
            for pk, pv in val.items():
                if (not isinstance(pk, str) or not pk
                        or any(c not in "0123456789" for c in pk)
                        or not _is_uint(int(pk), _U32_MAX)):
                    raise Reject("malformed", f"manifest: {what}.meta.phi: bad key {pk!r}")
                _m_uint(pv, 64, f"{what}.meta.phi[{pk}]")
        else:
            _m_uint(val, 64, f"{what}.meta.{k}")
    return o


def parse_manifest_bytes(data: bytes) -> dict:
    """Strict parser for rq1-stack-cert-manifest/1 bytes. Raises Reject('malformed')."""
    obj = parse_json_bytes(data)
    o = _m_obj(obj, ("format", "image", "policy", "status", "certificate",
                     "analyzer", "functions", "policy_report", "failure"))
    if o["format"] != MANIFEST_FORMAT:
        raise Reject("malformed", f"manifest: format must be {MANIFEST_FORMAT!r}")
    img = _m_obj(o["image"], ("sha256", "size"), (), "image")
    _m_sha(img["sha256"], "image.sha256")
    _m_uint(img["size"], 64, "image.size")
    if o["policy"] not in POLICIES:
        raise Reject("malformed", f"manifest: policy must be one of {POLICIES}")
    status = o["status"]
    if status not in _STATUSES:
        raise Reject("malformed", f"manifest: bad status {status!r}")

    cert = o["certificate"]
    if cert is not None:
        c = _m_obj(cert, ("sha256", "size"), (), "certificate")
        _m_sha(c["sha256"], "certificate.sha256")
        _m_uint(c["size"], 64, "certificate.size")

    analyzer = o["analyzer"]
    if analyzer is not None:
        a = _m_obj(analyzer, ("name", "version"), (), "analyzer")
        if not isinstance(a["name"], str) or not isinstance(a["version"], str):
            raise Reject("malformed", "manifest: analyzer name/version must be strings")

    funcs = o["functions"]
    if not isinstance(funcs, list):
        raise Reject("malformed", "manifest: functions must be an array")
    prev_mid = -1
    for i, f in enumerate(funcs):
        what = f"functions[{i}]"
        fo = _m_obj(f, ("mir_id", "entry", "size", "frame_bound", "probes", "dynamic"), (), what)
        mid = _m_uint(fo["mir_id"], 32, f"{what}.mir_id")
        if mid <= prev_mid:
            raise Reject("malformed", f"manifest: {what}.mir_id: not strictly ascending")
        prev_mid = mid
        _m_uint(fo["entry"], 64, f"{what}.entry")
        _m_uint(fo["size"], 64, f"{what}.size")
        _m_uint(fo["frame_bound"], 64, f"{what}.frame_bound")
        _m_uint(fo["probes"], 64, f"{what}.probes")
        _m_uint(fo["dynamic"], 64, f"{what}.dynamic")

    report = o["policy_report"]
    if report is not None:
        ro = _m_obj(report, POLICIES, (), "policy_report")
        for pol in POLICIES:
            _m_verdict(ro[pol], f"policy_report.{pol}")

    failure = o["failure"]
    if failure is not None:
        fo = _m_obj(failure, ("class", "detail", "at"), (), "failure")
        if not isinstance(fo["class"], str) or not isinstance(fo["detail"], str):
            raise Reject("malformed", "manifest: failure class/detail must be strings")
        _m_at(fo["at"], "failure.at")

    # status/field consistency
    if status == "analyzer_failed":
        if cert is not None or analyzer is not None or funcs or report is not None or failure is None:
            raise Reject("malformed", "manifest: analyzer_failed shape inconsistent")
    else:
        if cert is None or analyzer is None or report is None or failure is not None:
            raise Reject("malformed", f"manifest: {status} shape inconsistent")
        if not funcs:
            raise Reject("malformed", f"manifest: {status} shape has empty functions")
        pol_v = report[o["policy"]]
        if pol_v is None:
            raise Reject("malformed", "manifest: requested policy verdict missing")
        if status == "verified" and not pol_v["accepted"]:
            raise Reject("malformed", "manifest: verified status with rejected verdict")
        if status == "rejected" and pol_v["accepted"]:
            raise Reject("malformed", "manifest: rejected status with accepted verdict")
    return o


_META_ORDER = ("phi", "w_max", "E_sig", "threshold", "reserve")


def _order_manifest(o: dict) -> dict:
    """Re-key a parsed manifest into the canonical schema key order.

    The parsed JSON object preserves input key order; comparing its canonical
    re-serialization against the input bytes would otherwise accept any key
    ordering.  This rebuild fixes object key order (top-level, nested objects,
    verdict meta) so key-order tampering is detected as non-canonical.
    """
    def ordered_meta(meta: dict) -> dict:
        out = {}
        for k in _META_ORDER:
            if k not in meta:
                continue
            val = meta[k]
            if k == "phi":
                out[k] = {str(m): val[str(m)] for m in sorted(val, key=lambda s: int(s))}
            else:
                out[k] = val
        return out

    out = {}
    out["format"] = o["format"]
    img = o["image"]
    out["image"] = {"sha256": img["sha256"], "size": img["size"]}
    out["policy"] = o["policy"]
    out["status"] = o["status"]
    cert = o["certificate"]
    out["certificate"] = None if cert is None else {"sha256": cert["sha256"], "size": cert["size"]}
    an = o["analyzer"]
    out["analyzer"] = None if an is None else {"name": an["name"], "version": an["version"]}
    out["functions"] = [
        {"mir_id": f["mir_id"], "entry": f["entry"], "size": f["size"],
         "frame_bound": f["frame_bound"], "probes": f["probes"], "dynamic": f["dynamic"]}
        for f in o["functions"]]
    rep = o["policy_report"]
    if rep is None:
        out["policy_report"] = None
    else:
        rr = {}
        for pol in POLICIES:
            v = rep[pol]
            if v is None:
                rr[pol] = None
                continue
            vv = {"accepted": v["accepted"], "code": v["code"], "at": v["at"],
                  "detail": v["detail"]}
            vv["meta"] = ordered_meta(v["meta"])
            rr[pol] = vv
        out["policy_report"] = rr
    fl = o["failure"]
    out["failure"] = None if fl is None else {"class": fl["class"], "detail": fl["detail"],
                                              "at": fl["at"]}
    return out


def verify_manifest_bytes(manifest_bytes: bytes, elf_bytes: bytes,
                          cert_bytes: Optional[bytes] = None) -> List[str]:
    """Recompute bindings and both policy verdicts; return a list of problems ([] = ok)."""
    try:
        man = parse_manifest_bytes(manifest_bytes)
    except Reject as r:
        return [f"manifest: {r.code}: {r.detail}"]
    problems: List[str] = []
    if serialize_manifest(_order_manifest(man)) != manifest_bytes:
        problems.append("manifest bytes are not canonical")
    if man["image"]["sha256"] != hashlib.sha256(elf_bytes).hexdigest() or man["image"]["size"] != len(elf_bytes):
        problems.append("image sha256/size differs from manifest")
    if man["status"] == "analyzer_failed":
        if cert_bytes is not None:
            problems.append("certificate supplied for analyzer_failed manifest")
        return problems
    if cert_bytes is None:
        problems.append("certificate bytes required for status " + man["status"])
        return problems
    csha = hashlib.sha256(cert_bytes).hexdigest()
    if man["certificate"]["sha256"] != csha or man["certificate"]["size"] != len(cert_bytes):
        problems.append("certificate sha256/size differs from manifest")
    try:
        cert = parse_cert(cert_bytes)
    except Reject as r:
        problems.append(f"certificate: {r.code}: {r.detail}")
    else:
        if man["functions"] != _function_summary(cert):
            problems.append("functions summary differs from certificate")
        if man["analyzer"] != {"name": cert.analyzer.name,
                               "version": cert.analyzer.version}:
            problems.append("analyzer metadata differs from certificate")
    report = policy_report(elf_bytes, cert_bytes)
    if man["policy_report"] != report:
        problems.append("policy report differs from re-check")
    expected_status = "verified" if report[man["policy"]]["accepted"] else "rejected"
    if man["status"] != expected_status:
        problems.append("status inconsistent with re-check")
    return problems
