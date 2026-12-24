"""Canonical JSON schema for ``rq1-stack-cert/1``.

Design references: certificate-checker-design-2026-12-23.md sections 1.2-1.5.

* strict JSON parser (no floats/booleans/nulls in typed positions, duplicate keys reject);
* typed records with the exact schema key order;
* canonical writer: UTF-8, no whitespace, no trailing newline;
* canonicality is checked by the caller (re-serialize and compare bytes).

The parser is iterative in spirit but bounded by JSON depth <= 8 and by the
caller's MAX_CERT_BYTES; Python recursion never exceeds depth 8.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Optional

from .errors import Reject

FORMAT_V1 = "rq1-stack-cert/1"
U64_MAX = (1 << 64) - 1
U32_MAX = (1 << 32) - 1


# --------------------------------------------------------------------------- schema records

@dataclass
class Image:
    sha256: str
    size: int


@dataclass
class Root:
    mir_id: int
    entry: int


@dataclass
class Budget:
    B_root: int
    E_rt: int
    E_sig: int
    reserve: int
    threshold: int


@dataclass
class PcEntry:
    pc: int
    lo: int
    hi: int
    rbp_lo: Optional[int] = None
    rbp_hi: Optional[int] = None
    targets: Optional[List[int]] = None


@dataclass
class ProbeWitness:
    drop_pc: int
    touch_pcs: List[int]
    ks: List[int]


@dataclass
class DynEntry:
    pc: int
    kind: str
    max_delta: int
    witness: str
    source: Optional[int] = None


@dataclass
class FuncCert:
    mir_id: int
    entry: int
    size: int
    frame_bound: int
    pcs: List[PcEntry]
    probes: List[ProbeWitness]
    dynamic: List[DynEntry]
    covers: Optional[List[int]] = None  # absent -> None; v1 allows only [] if present


@dataclass
class Analyzer:
    name: str
    version: str
    sha256: str


@dataclass
class StackCert:
    format: str
    image: Image
    root: Root
    budget: Budget
    functions: List[FuncCert]
    analyzer: Analyzer


# --------------------------------------------------------------------------- strict JSON parser

class _JsonParser:
    def __init__(self, text: str, max_depth: int = 8):
        self.s = text
        self.n = len(text)
        self.i = 0
        self.max_depth = max_depth

    def fail(self, detail: str) -> Reject:
        return Reject("malformed", f"json: {detail} at offset {self.i}")

    def ws(self) -> None:
        s, n = self.s, self.n
        while self.i < n and s[self.i] in " \t\n\r":
            self.i += 1

    def peek(self) -> str:
        if self.i >= self.n:
            raise self.fail("unexpected end of input")
        return self.s[self.i]

    def parse(self) -> Any:
        self.ws()
        v = self.value(0)
        self.ws()
        if self.i != self.n:
            raise self.fail("trailing data")
        return v

    def value(self, depth: int) -> Any:
        c = self.peek()
        if c == "{":
            return self.object(depth + 1)
        if c == "[":
            return self.array(depth + 1)
        if c == '"':
            return self.string()
        if c == "t":
            return self.literal("true", True)
        if c == "f":
            return self.literal("false", False)
        if c == "n":
            return self.literal("null", None)
        if c == "-" or c.isdigit():
            return self.number()
        raise self.fail(f"unexpected character {c!r}")

    def literal(self, word: str, val: Any) -> Any:
        if self.s.startswith(word, self.i):
            self.i += len(word)
            return val
        raise self.fail(f"bad literal, expected {word}")

    def object(self, depth: int) -> dict:
        if depth > self.max_depth:
            raise Reject("resource_limit", "json nesting depth > 8")
        self.i += 1  # {
        out = {}
        self.ws()
        if self.peek() == "}":
            self.i += 1
            return out
        while True:
            self.ws()
            if self.peek() != '"':
                raise self.fail("object key must be a string")
            key = self.string()
            if key in out:
                raise self.fail(f"duplicate key {key!r}")
            self.ws()
            if self.peek() != ":":
                raise self.fail("expected ':'")
            self.i += 1
            self.ws()
            out[key] = self.value(depth)
            self.ws()
            c = self.peek()
            if c == ",":
                self.i += 1
                continue
            if c == "}":
                self.i += 1
                return out
            raise self.fail("expected ',' or '}'")

    def array(self, depth: int) -> list:
        if depth > self.max_depth:
            raise Reject("resource_limit", "json nesting depth > 8")
        self.i += 1  # [
        out = []
        self.ws()
        if self.peek() == "]":
            self.i += 1
            return out
        while True:
            self.ws()
            out.append(self.value(depth))
            self.ws()
            c = self.peek()
            if c == ",":
                self.i += 1
                continue
            if c == "]":
                self.i += 1
                return out
            raise self.fail("expected ',' or ']'")

    def string(self) -> str:
        s, n = self.s, self.n
        assert s[self.i] == '"'
        self.i += 1
        out = []
        while True:
            if self.i >= n:
                raise self.fail("unterminated string")
            c = s[self.i]
            if c == '"':
                self.i += 1
                return "".join(out)
            if c == "\\":
                self.i += 1
                if self.i >= n:
                    raise self.fail("unterminated escape")
                e = s[self.i]
                self.i += 1
                if e == '"':
                    out.append('"')
                elif e == "\\":
                    out.append("\\")
                elif e == "/":
                    out.append("/")
                elif e == "b":
                    out.append("\b")
                elif e == "f":
                    out.append("\f")
                elif e == "n":
                    out.append("\n")
                elif e == "r":
                    out.append("\r")
                elif e == "t":
                    out.append("\t")
                elif e == "u":
                    hexs = s[self.i:self.i + 4]
                    if len(hexs) != 4 or any(h not in "0123456789abcdefABCDEF" for h in hexs):
                        raise self.fail("bad \\u escape")
                    self.i += 4
                    cp = int(hexs, 16)
                    # surrogate pair
                    if 0xD800 <= cp <= 0xDBFF:
                        if s[self.i:self.i + 2] != "\\u":
                            raise self.fail("lone high surrogate")
                        lo_hex = s[self.i + 2:self.i + 6]
                        if len(lo_hex) != 4 or any(h not in "0123456789abcdefABCDEF" for h in lo_hex):
                            raise self.fail("bad surrogate escape")
                        lo = int(lo_hex, 16)
                        if not (0xDC00 <= lo <= 0xDFFF):
                            raise self.fail("bad low surrogate")
                        self.i += 6
                        cp = 0x10000 + ((cp - 0xD800) << 10) + (lo - 0xDC00)
                    elif 0xDC00 <= cp <= 0xDFFF:
                        raise self.fail("lone low surrogate")
                    out.append(chr(cp))
                else:
                    raise self.fail(f"bad escape \\{e}")
            elif ord(c) < 0x20:
                raise self.fail("unescaped control character")
            else:
                out.append(c)
                self.i += 1

    def number(self) -> Any:
        s, n = self.s, self.n
        start = self.i
        if s[self.i] == "-":
            self.i += 1
        if self.i >= n or not s[self.i].isdigit():
            raise self.fail("bad number")
        if s[self.i] == "0":
            self.i += 1
        else:
            while self.i < n and s[self.i].isdigit():
                self.i += 1
        is_float = False
        if self.i < n and s[self.i] == ".":
            is_float = True
            self.i += 1
            if self.i >= n or not s[self.i].isdigit():
                raise self.fail("bad fraction")
            while self.i < n and s[self.i].isdigit():
                self.i += 1
        if self.i < n and s[self.i] in "eE":
            is_float = True
            self.i += 1
            if self.i < n and s[self.i] in "+-":
                self.i += 1
            if self.i >= n or not s[self.i].isdigit():
                raise self.fail("bad exponent")
            while self.i < n and s[self.i].isdigit():
                self.i += 1
        raw = s[start:self.i]
        if is_float:
            return float(raw)  # typed layer rejects floats as malformed
        return int(raw)


def parse_json_bytes(data: bytes) -> Any:
    if len(data) >= 3 and data[:3] == b"\xef\xbb\xbf":
        raise Reject("malformed", "UTF-8 BOM present")
    try:
        text = data.decode("utf-8", errors="strict")
    except UnicodeDecodeError as e:
        raise Reject("malformed", f"invalid UTF-8: {e}")
    return _JsonParser(text).parse()


# --------------------------------------------------------------------------- typed construction

def _is_int(v: Any) -> bool:
    return type(v) is int  # excludes bool


def _uint(v: Any, bits: int, what: str) -> int:
    if not _is_int(v):
        raise Reject("malformed", f"{what}: expected integer")
    if v < 0:
        raise Reject("malformed", f"{what}: negative integer")
    if v > (1 << bits) - 1:
        raise Reject("malformed", f"{what}: exceeds u{bits}")
    return v


def _obj(v: Any, required: tuple, optional: tuple = (), what: str = "object") -> dict:
    if not isinstance(v, dict):
        raise Reject("malformed", f"{what}: expected object")
    allowed = set(required) | set(optional)
    for k in v:
        if k not in allowed:
            raise Reject("malformed", f"{what}: unknown key {k!r}")
    for k in required:
        if k not in v:
            raise Reject("malformed", f"{what}: missing key {k!r}")
    return v


def _str(v: Any, what: str) -> str:
    if not isinstance(v, str):
        raise Reject("malformed", f"{what}: expected string")
    return v


def _hash(v: Any, what: str) -> str:
    s = _str(v, what)
    if len(s) != 64 or any(c not in "0123456789abcdef" for c in s):
        raise Reject("malformed", f"{what}: expected 64 lowercase hex digits")
    return s


def _list(v: Any, what: str) -> list:
    if not isinstance(v, list):
        raise Reject("malformed", f"{what}: expected array")
    return v


def _pc_entry(v: Any) -> PcEntry:
    o = _obj(v, ("pc", "lo", "hi"), ("rbp_lo", "rbp_hi", "targets"), "PcEntry")
    has_lo = "rbp_lo" in o
    has_hi = "rbp_hi" in o
    if has_lo != has_hi:
        raise Reject("malformed", "PcEntry: rbp_lo and rbp_hi must be both present or both absent")
    pc = _uint(o["pc"], 64, "PcEntry.pc")
    lo = _uint(o["lo"], 64, "PcEntry.lo")
    hi = _uint(o["hi"], 64, "PcEntry.hi")
    rbp_lo = rbp_hi = None
    if has_lo:
        rbp_lo = _uint(o["rbp_lo"], 64, "PcEntry.rbp_lo")
        rbp_hi = _uint(o["rbp_hi"], 64, "PcEntry.rbp_hi")
    targets = None
    if "targets" in o:
        arr = _list(o["targets"], "PcEntry.targets")
        targets = [_uint(x, 32, "PcEntry.targets[]") for x in arr]
    return PcEntry(pc=pc, lo=lo, hi=hi, rbp_lo=rbp_lo, rbp_hi=rbp_hi, targets=targets)


def _probe(v: Any) -> ProbeWitness:
    o = _obj(v, ("drop_pc", "touch_pcs", "ks"), what="ProbeWitness")
    drop_pc = _uint(o["drop_pc"], 64, "ProbeWitness.drop_pc")
    touch_pcs = [_uint(x, 64, "ProbeWitness.touch_pcs[]") for x in _list(o["touch_pcs"], "ProbeWitness.touch_pcs")]
    ks = [_uint(x, 64, "ProbeWitness.ks[]") for x in _list(o["ks"], "ProbeWitness.ks")]
    return ProbeWitness(drop_pc=drop_pc, touch_pcs=touch_pcs, ks=ks)


def _dyn(v: Any) -> DynEntry:
    o = _obj(v, ("pc", "kind", "max_delta", "witness"), ("source",), "DynEntry")
    pc = _uint(o["pc"], 64, "DynEntry.pc")
    kind = _str(o["kind"], "DynEntry.kind")
    if kind not in ("scope", "alloc", "tls"):
        raise Reject("malformed", f"DynEntry.kind: bad value {kind!r}")
    max_delta = _uint(o["max_delta"], 64, "DynEntry.max_delta")
    witness = _str(o["witness"], "DynEntry.witness")
    if witness not in ("literal", "rodata_const"):
        raise Reject("malformed", f"DynEntry.witness: bad value {witness!r}")
    source = None
    if witness == "rodata_const":
        if "source" not in o:
            raise Reject("malformed", "DynEntry: rodata_const requires source")
        source = _uint(o["source"], 64, "DynEntry.source")
    else:
        if "source" in o:
            raise Reject("malformed", "DynEntry: source is only valid with rodata_const")
    return DynEntry(pc=pc, kind=kind, max_delta=max_delta, witness=witness, source=source)


def _func(v: Any) -> FuncCert:
    o = _obj(v, ("mir_id", "entry", "size", "frame_bound", "pcs", "probes", "dynamic"), ("covers",), "FuncCert")
    mir_id = _uint(o["mir_id"], 32, "FuncCert.mir_id")
    entry = _uint(o["entry"], 64, "FuncCert.entry")
    size = _uint(o["size"], 64, "FuncCert.size")
    frame_bound = _uint(o["frame_bound"], 64, "FuncCert.frame_bound")
    pcs = [_pc_entry(x) for x in _list(o["pcs"], "FuncCert.pcs")]
    probes = [_probe(x) for x in _list(o["probes"], "FuncCert.probes")]
    dynamic = [_dyn(x) for x in _list(o["dynamic"], "FuncCert.dynamic")]
    covers = None
    if "covers" in o:
        covers = [_uint(x, 32, "FuncCert.covers[]") for x in _list(o["covers"], "FuncCert.covers")]
        if covers:
            # v1: covers must be empty/absent (design section 1.3, 3.5, 4.2)
            raise Reject("malformed", "FuncCert.covers: non-empty covers is not valid in v1")
    return FuncCert(mir_id=mir_id, entry=entry, size=size, frame_bound=frame_bound,
                    pcs=pcs, probes=probes, dynamic=dynamic, covers=covers)


def cert_from_obj(obj: Any) -> StackCert:
    o = _obj(obj, ("format", "image", "root", "budget", "functions", "analyzer"), what="StackCert")
    fmt = _str(o["format"], "format")
    io = _obj(o["image"], ("sha256", "size"), what="image")
    image = Image(sha256=_hash(io["sha256"], "image.sha256"), size=_uint(io["size"], 64, "image.size"))
    ro = _obj(o["root"], ("mir_id", "entry"), what="root")
    root = Root(mir_id=_uint(ro["mir_id"], 32, "root.mir_id"), entry=_uint(ro["entry"], 64, "root.entry"))
    bo = _obj(o["budget"], ("B_root", "E_rt", "E_sig", "reserve", "threshold"), what="budget")
    budget = Budget(
        B_root=_uint(bo["B_root"], 64, "budget.B_root"),
        E_rt=_uint(bo["E_rt"], 64, "budget.E_rt"),
        E_sig=_uint(bo["E_sig"], 64, "budget.E_sig"),
        reserve=_uint(bo["reserve"], 64, "budget.reserve"),
        threshold=_uint(bo["threshold"], 64, "budget.threshold"),
    )
    functions = [_func(x) for x in _list(o["functions"], "functions")]
    ao = _obj(o["analyzer"], ("name", "version", "sha256"), what="analyzer")
    analyzer = Analyzer(
        name=_str(ao["name"], "analyzer.name"),
        version=_str(ao["version"], "analyzer.version"),
        sha256=_hash(ao["sha256"], "analyzer.sha256"),
    )
    return StackCert(format=fmt, image=image, root=root, budget=budget,
                     functions=functions, analyzer=analyzer)


# --------------------------------------------------------------------------- canonical writer

_ESC = {'"': '\\"', "\\": "\\\\", "\b": "\\b", "\f": "\\f", "\n": "\\n", "\r": "\\r", "\t": "\\t"}


def _q(s: str) -> str:
    out = ['"']
    for ch in s:
        e = _ESC.get(ch)
        if e is not None:
            out.append(e)
        elif ord(ch) < 0x20:
            out.append("\\u%04x" % ord(ch))
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _u(n: int) -> str:
    return str(n)


def _gen(v: Any) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        raise ValueError("floats are not part of the canonical schema")
    if isinstance(v, str):
        return _q(v)
    if isinstance(v, list):
        return "[" + ",".join(_gen(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ",".join(_q(k) + ":" + _gen(val) for k, val in v.items()) + "}"
    raise TypeError(f"cannot serialize {type(v)}")


def cert_to_obj(cert: StackCert) -> dict:
    """Build the ordered object tree (insertion order == canonical key order)."""
    funcs = []
    for f in cert.functions:
        pcs = []
        for p in f.pcs:
            d = {"pc": p.pc, "lo": p.lo, "hi": p.hi}
            if p.rbp_lo is not None:
                d["rbp_lo"] = p.rbp_lo
                d["rbp_hi"] = p.rbp_hi
            if p.targets is not None:
                d["targets"] = list(p.targets)
            pcs.append(d)
        probes = [{"drop_pc": w.drop_pc, "touch_pcs": list(w.touch_pcs), "ks": list(w.ks)} for w in f.probes]
        dyn = []
        for e in f.dynamic:
            d = {"pc": e.pc, "kind": e.kind, "max_delta": e.max_delta, "witness": e.witness}
            if e.source is not None:
                d["source"] = e.source
            dyn.append(d)
        d = {
            "mir_id": f.mir_id,
            "entry": f.entry,
            "size": f.size,
            "frame_bound": f.frame_bound,
            "pcs": pcs,
            "probes": probes,
            "dynamic": dyn,
        }
        if f.covers is not None:
            d["covers"] = list(f.covers)
        funcs.append(d)
    return {
        "format": cert.format,
        "image": {"sha256": cert.image.sha256, "size": cert.image.size},
        "root": {"mir_id": cert.root.mir_id, "entry": cert.root.entry},
        "budget": {
            "B_root": cert.budget.B_root,
            "E_rt": cert.budget.E_rt,
            "E_sig": cert.budget.E_sig,
            "reserve": cert.budget.reserve,
            "threshold": cert.budget.threshold,
        },
        "functions": funcs,
        "analyzer": {"name": cert.analyzer.name, "version": cert.analyzer.version, "sha256": cert.analyzer.sha256},
    }


def serialize_cert(cert: StackCert) -> bytes:
    """Canonical bytes: UTF-8, no whitespace, no trailing newline, schema key order."""
    return _gen(cert_to_obj(cert)).encode("utf-8")


def parse_cert(data: bytes) -> StackCert:
    """Parse bytes into the typed record. Raises Reject('malformed') on any JSON/schema error.

    Version and canonicality are checked by the checker (parse -> version -> caps -> noncanonical).
    """
    obj = parse_json_bytes(data)
    return cert_from_obj(obj)
