# L2 certificate, checker, and analyzer — real x86-64 ELF design (RQ1, M2)

Status: design document, 2026-12-23. Nothing here is implemented or proved. `[proposed]` marks new
definitions; `[check]` marks facts not settled from the extracted sources. Paths without a prefix
are in the Rattle tree at `3237c14` with the `rattle/` prefix dropped (see
`research/rattle-source-verification-2026-12-22.md` §a). This file does not modify any existing
file.

**Scope.** This is the concrete design of the L2 layer of `proof-obligations.md` §3: an
untrusted analyzer that reads the final ELF `E`, emits a certificate `C`, and a small checker
`V(E, C)` whose proved soundness gives per-function stack bounds `φ(f)`, the ABI results, and
the probe/window envelope. `C` is one canonical document; `π` (function map + per-PC invariants
+ probe witnesses) and `ρ` (indirect target sets) from `proof-obligations.md` §4 are its fields.
The M1 toy `m1/rattle/logic/stack/src/Check.antt` (`Instr`/`Cert`/`δ`/`probes`/`targets`/`Valid`)
is the proof-shape reference only; the subject here is the final image bytes.

**Corrected runtime facts this design adopts** (from
`research/rattle-source-verification-2026-12-22.md` §c–d and `runtime-notes.md`):

- `claim_stack`'s probe maps the whole claimed span; a skipped guard page cannot occur inside
  `[r15, entry_rsp]`. L2's probe work is therefore (i) every stack access stays inside the
  certified span and (ii) any `rsp` decrease executed **before** its `r15` check is bounded by
  `reserve` (the "move-first window": `MakeRoom` in `call.rt:202–204`, `OpenFrame` in
  `thunks.rt:250–252`). The toy's page-touch decomposition is kept only as an optional explicit
  policy (`§2.6`); it is not required when the runtime claim holds.
- `find_thread_local` is not a per-call stack cost in this backend: `main` reads the static
  copy (`r14 = 0`), a child's copy is in its `locals_size` at thread start. TLS is not a `φ(f)`
  charge here; `spawn` is excluded by the sequential premise E25.
- `reserve = 4112` already contains the vDSO `4088 + 8 + 8 + 8` path; `ENTRY_BYTES = 16` is the
  entire entry overhead (`Sub rsp,8` + `Call main`). The handshake compares the room **above
  `r15`**: `S0 − r15 ≥ B_root + E_rt + E_sig` (`E_rt = 16 +` other above-`r15` runtime use,
  not `reserve`). The certificate carries the numbers; the checker checks their arithmetic and
  the `V` fields; `Handshake_code(E, B)` (L3) checks the preamble bytes against them.
- Dynamic stack sites (`with_storage` `storage.rt:169–192`, open-type locals
  `prologue.rt:282–292`, witness pool `generic/pools.rt:271–291`) are real and lower `rsp` by
  a table-loaded amount. They are outside the M2 first fragment (§1.4, §3.5).

---

## 1. Certificate format

### 1.1 What the checker derives vs. what the certificate supplies

`V` takes the ELF bytes `E` and the certificate bytes `C`. It decodes `E` itself (program
headers, executable segments, instruction bytes); it never takes the certificate's word about
an address, an instruction, or `φ`. It uses `C` only for:

| Certificate field | Checker use |
|---|---|
| `image.sha256`, `image.size` | equal the SHA-256 and length of `E` (binds `C` to these exact bytes) |
| `root.entry` | start address of the reachable-code closure `V` checks |
| `functions[].mir_id` | name of a function in the table; must be distinct, sorted |
| `functions[].entry`, `.size` | proposed code region; `V` requires decode of `size` bytes into instructions, inside an executable segment, ends on an instruction boundary |
| `functions[].frame_bound` | `φ(mir_id)`; `V` requires every derived offset/access bound ≤ it |
| `functions[].pcs[].lo/.hi` (and `rbp_lo/.rbp_hi`) | claimed post-fixpoint invariant; `V` checks containment, not equality |
| `functions[].pcs[].targets` | claim about indirect targets; `V` checks well-formedness and closure over decodable table entries when they are statically readable (§2.5) |
| `functions[].probes[]` | optional explicit page-probe witness (only under checker probe policy `explicit`, §2.6) |
| `functions[].dynamic[]` | optional dynamic-stack bound witness (§1.4; empty in the first fragment) |
| `budget.*` | arithmetic self-consistency and handshake threshold; `Handshake_code` (L3) checks the preamble against it |

Everything else is informational (`analyzer`, `notes`) and never used by `V`; changing it
changes `cert_sha256` but cannot change the verdict.

`φ : FunctionId ⇀ ℕ` is **defined** by the certificate as `φ(mir_id) = frame_bound`. There is no
second table in the document that could disagree with itself; `TableAgree(φ, w, p)` compares
this derived partial function with the logic's `w` over `p`'s reachable ids (L3/L2.agree, §4).
`φ` entries may over-approximate (sound, only costs budget); under-approximating is what the
checker rejects.

### 1.2 Top-level schema

Canonical JSON (see §1.5). Types: `u64` = non-negative integer ≤ `2^64 − 1` with the checker’s
own caps in §2.8; `Addr` = `u64` virtual address (absolute, as in the ELF `p_vaddr`); `Hash` =
64 lowercase hex digits; `u32` = integer ≤ `2^32 − 1`.

```text
StackCert {
  format:       "rq1-stack-cert/1",
  image:        { sha256: Hash, size: u64 },
  root:         { mir_id: u32, entry: Addr },          // verified main
  budget:       { B_root: u64, E_rt: u64, E_sig: u64,
                  reserve: u64, threshold: u64 },       // §2.7; reserve must equal 4112
  functions:    [ FuncCert, ... ],                      // ascending mir_id, unique
  analyzer:     { name: string, version: string, sha256: Hash },  // informational, 0/1
  extra:        [ ... ]?                                // absent in v1; unknown keys reject
}
```

`budget`: `threshold = B_root + E_rt + E_sig` checked without overflow (`E_rt ≥ 16`, `E_sig ≥ 0`,
`B_root ≤ MAX_B`), `reserve == 4112` (the fixed backend constant), and `threshold ≤ 2^63 − 1`.
`E_rt` here is the above-`r15` entry overhead (`16`) plus any other certified above-`r15` runtime
use; it does **not** include `reserve`. A certificate that sets `reserve` to anything else, or
whose threshold disagrees, rejects `budget_mismatch`.

### 1.3 Per-function and per-PC schema

```text
FuncCert {
  mir_id:      u32,                  // FunctionId of p (image function id; §4 inlining)
  entry:       Addr,                 // canonical entry PC; must be an instruction start
  size:        u64,                  // 1 ≤ size ≤ MAX_FUNC_BYTES
  frame_bound: u64,                  // φ(mir_id), 8 ≤ frame_bound ≤ MAX_PHI
  pcs:         [ PcEntry, ... ],     // EXACTLY the instruction starts of [entry, entry+size), ascending
  probes:      [ ProbeWitness, ... ],// sorted by drop_pc; [] when none
  dynamic:     [ DynEntry, ... ]     // sorted by pc; [] in the first fragment
  // optional per-function extras (must be empty/absent in v1): covers: [u32...]  (§4, [check])
}

PcEntry {
  pc:      Addr,                     // equals decode start; strictly increasing
  lo:      u64,                      // claimed rsp depth interval below entry_rsp
  hi:      u64,                      // lo ≤ hi ≤ frame_bound
  rbp_lo:  u64?,                     // claimed rbp depth, present iff rbp is a tracked frame base
  rbp_hi:  u64?,                     // both present or both absent
  targets: [u32...]?                 // present ONLY on indirect call/jmp; ascending, unique, non-empty
}

ProbeWitness { drop_pc: Addr, touch_pcs: [Addr, ...], ks: [u64, ...] }   // §2.6, optional policy

DynEntry { pc: Addr, kind: "scope" | "alloc" | "tls", max_delta: u64,
           witness: "literal" | "rodata_const", source: Addr? }          // §1.4, stage L1
```

Semantics of `lo/hi`: at `pc`, before the instruction executes,
`depth = entry_rsp(f) − rsp` satisfies `lo ≤ depth ≤ hi`, and the checker proves the actual
value is contained in the claimed interval from the entry `[0, 0]`. `rbp_lo/rbp_hi` is the
optional depth of `rbp` when `rbp` currently equals a stack address inside the frame; absent
means `rbp` is Top (unknown). `targets` is the per-site set `ρ(f, pc)`; present iff the decoded
instruction is `call r/m64` or `jmp r/m64`/`call reg`/`jmp reg`.

### 1.4 Dynamic stack, TLS, scope entries

The checker’s opcode subset treats a non-immediate `rsp` write (`mov rsp, reg`, `sub rsp, reg`,
`lea rsp, [rbp−reg]`, …) as `unsupported_rsp` unless the instruction is a **listed dynamic site**
in `dynamic[]` (stage L1). A `DynEntry` says: at `pc`, the lowering amount is at most
`max_delta`, and the witness is either

- `literal`: the size operand is an immediate in the instruction; `V` reads it and requires
  `imm ≤ max_delta` and that the following access bounds hold with the raised depth; or
- `rodata_const`: the size is a 4- or 8-byte little-endian word at `source` in a **read-only**
  `PT_LOAD` (`PF_W` clear); `V` reads the word, requires `word ≤ max_delta`. (`source` must be
  the address the instruction actually loads; the checker verifies the RIP-relative effective
  address or `[reg+disp]` only when the index is a constant — otherwise rejects.)

`kind` is informational for `V` except: `scope`/`alloc` raise the depth interval by `[0,
max_delta]` (hull, because the amount is not exact); `tls` must have `max_delta ≤ 4096` and is
charged to the frame; in this backend no per-call TLS site is emitted, so a `tls` entry in a
function is a `tls_charge` reject until the runtime changes. An executable dynamic site that is
not listed, or whose witness `V` cannot verify, rejects `dynamic_uncovered`.

There is no separate `for_scope`/alloca in M2-first: `dynamic` is designed and schema-checked,
but the analyzer (`§3.5`) fails with `unsupported_dynamic` rather than emit an entry it cannot
prove. TLS amount for spawned threads is part of thread startup (`locals_size`, `E_rt`), not
`φ`; `spawn` reachability is premise E25 on the MIR program, not a certificate field (a
certificate cannot prove absence of a `clone` syscall from a tiny mapper; if the compiler emits
a spawn-capable preamble the L3 side condition excludes it).

### 1.5 Serialization, canonical order, integer widths

- **Encoding.** UTF-8, no BOM, no insignificant whitespace, no trailing newline. JSON objects
  with keys in the schema order above; arrays in the stated order. No floats, booleans only
  where a field is declared bool (none in v1), no `null` (absence = key omitted).
- **Canonicality rule.** `V` parses `C` into the typed record, re-serializes it with the
  canonical writer, and requires byte equality with the input; otherwise `noncanonical`. This
  makes `cert_sha256 = SHA-256(C)` unique per certificate. (Re-serialization is iterative; the
  parser is depth-bounded to 8.)
- **Addresses / integers.** Decimal JSON integers, no leading zeros except `0`, no sign. `u64`
  token must be ≤ `2^64 − 1`; the checker then applies the smaller caps of §2.8. All arithmetic
  in `V` is done in `ℕ` with explicit `≤` guards and checked against `2^63` before any addition;
  subtraction only where the guard is a prior test in the same case (`first-actions.md §1.12`,
  `THREAT_MODEL_DETAILS.md:385`).
- **Ordering.** `functions`: ascending `mir_id`, unique. `pcs`: ascending `pc`, exactly one per
  decoded instruction start, no gaps or extras. `targets`: ascending, unique, non-empty.
  `probes`: ascending `drop_pc`, unique. `dynamic`: ascending `pc`, unique.
- **Hashes.** `image.sha256` is SHA-256 of the entire ELF file byte string. There is no
  self-checksum or signature in `C`: the certificate is untrusted input, the image hash is the
  binding, and build provenance is recorded in the manifest (`STACK-BOUNDED.json`), not trusted
  by `V`. `analyzer.sha256` is for reproducibility only.
- **Version.** `format` must be exactly `"rq1-stack-cert/1"`; any other rejects `version`.
  Unknown keys reject `malformed`.

### 1.6 What is not in the certificate

- No MIR program, no `w`, no `Side` formula, no `requires` — those live in the logic proof and
  `TableAgree`/`Side` checks (L1/L3). `φ` is the derived table only.
- No analyzer derivation, logs, intermediate fixpoints, or “trust me” flags. `probes`/`targets`
  are claims `V` re-checks; nothing is accepted because the analyzer said so.
- No unbounded reachability claim: `V` does not know which MIR functions are reachable in `p`;
  `Cover(ρ, crates)` and `TableAgree`'s domain equality are L2.dyn/L3 relations.
- No ELF section names, symbols, or source names are trusted. Symbols may be used by the
  analyzer to find boundaries, but `V` validates boundaries by decoding from `root.entry` and
  checking targets; a symbol table is not required (`strip --strip-all` is case C-13).
- No handler stack/code, no runtime code, no `E_rt` computation, no kernel facts: `E_sig` is a
  number checked by the ledger/runtime, `Handshake_code` checks preamble bytes at L3.

### 1.7 Worked example

Image: static-pie ELF, `root.entry = 0x401000`, one callee `mir_id 2` at `0x401200`. Fragment
of `f (mir_id 1)` at `0x401100`, 38 bytes. (`encodings [check]` against the actual assembler;
addresses are illustrative.)

```asm
0x401100: 55                       push rbp
0x401101: 48 89 e5                 mov  rbp, rsp
0x401104: 48 83 ec 20              sub  rsp, 0x20
0x401108: 48 89 7c 24 10           mov  [rsp+0x10], rdi
0x40110d: 48 8d 05 00 00 00 00     lea  rax, [rip+0]           ; function-pointer value
0x401114: 48 89 c7                 mov  rdi, rax
0x401117: 48 8b 05 e3 0e 00 00     mov  rax, [rip+0xee3]       ; [0x402000] = 0x401200
0x40111e: ff d0                    call rax                     ; indirect
0x401120: 48 83 c4 20              add  rsp, 0x20
0x401124: 5d                       pop  rbp
0x401125: c3                       ret
```

Depths (entry depth 0): `push` → 8 and writes at depths [8,16); `mov rbp,rsp` → `rbp` depth 8;
`sub 0x20` → depth 40; `[rsp+0x10]` → address depth `40 − 16 = 24`, 8 bytes → ends at 32;
`call rax` at exact depth 40: `40 mod 16 = 8` (aligned before `call`), the pushed return slot
reaches depth `40 + 8 = 48`; `add` → 8; `pop` reads depths [8,16) and → 0; `ret` at depth 0.
So `φ(1) = 48`. (Depth ranges are depth of the first byte to depth+width.)

```json
{
  "format":"rq1-stack-cert/1",
  "image":{"sha256":"<64 hex of the ELF bytes>","size":20480},
  "root":{"mir_id":0,"entry":"0x401000"},
  "budget":{"B_root":1048576,"E_rt":16,"E_sig":0,"reserve":4112,"threshold":1048592},
  "functions":[
    {"mir_id":1,"entry":"0x401100","size":38,"frame_bound":48,
     "pcs":[
      {"pc":"0x401100","lo":0,"hi":0},
      {"pc":"0x401101","lo":8,"hi":8,"rbp_lo":8,"rbp_hi":8},
      {"pc":"0x401104","lo":8,"hi":8,"rbp_lo":8,"rbp_hi":8},
      {"pc":"0x401108","lo":40,"hi":40,"rbp_lo":8,"rbp_hi":8},
      {"pc":"0x40110d","lo":40,"hi":40,"rbp_lo":8,"rbp_hi":8},
      {"pc":"0x401114","lo":40,"hi":40,"rbp_lo":8,"rbp_hi":8},
      {"pc":"0x401117","lo":40,"hi":40,"rbp_lo":8,"rbp_hi":8},
      {"pc":"0x40111e","lo":40,"hi":40,"rbp_lo":8,"rbp_hi":8,"targets":[2]},
      {"pc":"0x401120","lo":40,"hi":40,"rbp_lo":8,"rbp_hi":8},
      {"pc":"0x401124","lo":8,"hi":8,"rbp_lo":8,"rbp_hi":8},
      {"pc":"0x401125","lo":0,"hi":0}
     ],
     "probes":[],"dynamic":[]}
  ],
  "analyzer":{"name":"stack-analyzer","version":"0.1.0","sha256":"<hex>"}
}
```

(JSON numbers in real certificates are unquoted; addresses shown as strings above only for
readability; the canonical encoding uses decimal `u64` tokens throughout.) At `0x401125` `rbp`
still points at its saved slot (depth 8) after `pop rbp` only restores the register value; the
checker sets `rbp` to Top on `pop rbp`, so that entry is written `{"pc":"0x401125","lo":0,
"hi":0}` without `rbp_*`. The `call rax` slot is read from read-only data at `0x402000`, which
`V` may resolve to target `0x401200` ∈ `mir_id 2`; `targets:[2]` is required regardless.

---

## 2. Checker `V(E, C)`

### 2.1 Signature and result

```text
data Verdict = Accept
             | Reject { code : RejectCode, at : Option (mir_id × pc) }

V(E : Bytes, C : Bytes) → Verdict        -- deterministic, total within §2.8 bounds
```

`Accept` means every clause of §2.2–§2.7 passed. `Reject` carries one primary code and the
smallest offending location (deterministic order: parse → image → ELF → functions → per-function
in `mir_id` order, per-PC ascending). Diagnostic text is secondary; codes are frozen (`§2.10`).

### 2.2 Parse, image binding, ELF decode

1. Parse `C` as canonical JSON (`§1.5`), depth ≤ 8, size ≤ `MAX_CERT_BYTES` (e.g. 64 MiB);
   reject `malformed`/`noncanonical`/`version`.
2. `size(E) == image.size` and `SHA-256(E) == image.sha256`; else `hash_mismatch`.
   `size(E) ≤ MAX_IMAGE_BYTES` (e.g. 1 GiB).
3. Decode the ELF header: `ELFCLASS64`, `ELFDATA2LSB`, `EI_VERSION=1`, `e_machine =
   EM_X86_64`, `e_type = ET_DYN` (static-pie). Reject `elf_header` for any other value.
4. Program headers: `e_phoff`/`e_phnum` in file bounds; **sections are ignored**. Reject
   `elf_bounds` on any out-of-file range. Require:
   - no `PT_INTERP` (**`interp`**) — static-pie only;
   - every `PT_LOAD`: `p_filesz ≤ p_memsz`, `p_vaddr` canonical (no wrap), page-aligned offsets
     as Linux requires (`p_offset ≡ p_vaddr mod 4096`); else `elf_bounds`;
   - a `PF_X` segment with `PF_W` set → **`writable_text`**; overlapping `PF_X` segments with
     different file contents → `elf_bounds`;
   - `PT_DYNAMIC` may exist (static-pie relocation). Parse `Elf64_Dyn`: `DT_NEEDED` present →
     **`dynamic_needed`**; `DT_INIT` nonzero, non-empty `DT_INIT_ARRAY`, `DT_FINI`/`DT_FINI_ARRAY`
     → **`init_code`** (pre-`main` code is outside `φ`); `DT_TEXTREL` → **`writable_text`**;
     a relocation of type `R_X86_64_IRELATIVE` → **`ifunc`**. Other `R_X86_64_RELATIVE` are
     accepted (static-pie base relocations); unknown relocation types → `elf_bounds`.
   - `root.entry` lies in a `PF_X` segment, at an address contained in some `FuncCert` entry.
5. Executable byte access is by `(vaddr → file offset)` translation over `PF_X` segments only.
   Writable data is read (for `rodata_const`, table pointers) only from `PF_W`-clear `PT_LOAD`
   file bytes at their link-time vaddr.

### 2.3 Decoded instruction subset

The checker has its own decoder, total on bounded input, agreeing with the model's
`decoding`/`Subset` (L2.decode). One instruction at `pc` produces a record `(len, class,
operands, stack_effect)`. The checker rejects `decode` if bytes do not decode or the
instruction is not in the subset, and `decode_mid` if any control-flow target is not a decoded
instruction start.

Classes the checker understands (first M2 fragment; anything else `unsupported_instr`):

| Class | Examples | rsp effect | rbp effect | stack operand |
|---|---|---|---|---|
| `Push` | `push r64`, `push imm` | depth +8; writes 8 bytes at depth `[d,d+8]` after update | — | — |
| `Pop` | `pop r64` (incl. rbp) | guarded `8 ≤ lo`; depth −8; reads 8 bytes at `[d,d+8]` | `pop rbp`: rbp := Top | — |
| `SubRspImm` | `sub rsp, imm8/imm32` | depth += imm | — | — |
| `AddRspImm` | `add rsp, imm` | guarded `imm ≤ lo`; depth −= imm | — | — |
| `LeaRsp` | `lea rsp, [rsp+disp]` | like add/sub (guarded) | — | — |
| `MovRspFromReg` etc. | non-constant `rsp` write | `unsupported_rsp` unless a `DynEntry` (§1.4) | — | — |
| `MovRbpRsp` / `LeaRbp` | `mov rbp,rsp`, `lea rbp,[rsp+disp]` | — | rbp := rsp interval (shifted by disp) | — |
| `OtherRbpWrite` | any other write to `rbp` | — | rbp := Top | — |
| `CallRel` | `call rel32` | exact depth, alignment, `d+8 ≤ φ`; returns with rsp unchanged | — | return slot |
| `CallInd` | `call r/m64` | as `CallRel` + targets | — | return slot |
| `JmpRel` | intra-function or tail-call entry | tail: exact depth 0 | — | — |
| `JmpInd` | `jmp r/m64`, jump table | targets | — | — |
| `Jcc` | all `jcc rel` | intra-function only | — | — |
| `Ret` | `ret`, `ret imm16` rejected | exact depth 0 | — | — |
| `Guard` | `cmp rsp, r15` (both orders) followed by `jcc` in the same block | resets since-check depth on fall-through/taken? see §2.6 | — | — |
| `StackOp` | any other instruction with an `[rsp+disp]`/`[rbp+disp]` memory operand (mov, alu, sse/avx load/store) | none | none | bound check |
| `Neutral` | register/flag arithmetic, no rsp/rbp write, no stack operand | none | none | — |

Rejected outright: `enter`, `leave` (unless `leave` is defined as the equivalent `mov rsp,rbp;
pop rbp` with rbp tracked — `[check]` whether codegen emits it), `xlat`, string ops with rsp
effects, `syscall`/`int`/`ud2`/`hlt` in certified functions, indirect jumps whose target list
is missing, and memory operands whose base is a register other than `rsp`/`rbp` when they could
be stack accesses. Memory operands with no stack base (RIP-relative, other regs, absolute) and
non-stack memory are ignored for the stack bound.

`rbp` tracking note: `push rbp` does not change `rbp`’s value; it only writes the old value to
the stack, so `rbp` stays Top until `mov rbp,rsp`/`lea rbp, ...`. A callee is assumed to
preserve `rbp` by the compilation correctness already in `IsBuiltFrom` (not by `V`); if a
certified function clobbers `rbp` without the ABI, that is a compiler bug caught by
`L2.abi`/`IsBuiltFrom`, not by the stack bound. `[check]` whether `V` should instead also scan
push/pop pairs for callee-saved registers; not needed for the depth bound.

### 2.4 Abstract state and local transfer

An **interval** `[lo, hi] ⊆ ℕ`; `Top = [0, MAX_PHI]`. A state is `(dr, br)` with `dr` the rsp
depth interval and `br` an optional rbp depth interval (`Some [lo,hi]` or Top). The checker
does not compute a least fixpoint: the certificate supplies the invariant at every instruction,
and the checker verifies it is a **post-fixpoint** containing the entry state. From the claim
at `pc`, `V` computes `out = transfer(claimed[pc], instr(pc))` and requires:

```text
entry:   [0,0] ⊆ claimed(entry)              (so lo(entry) = 0)
pc:      for every edge pc → pc' (fallthrough, jcc taken/not-taken, jmp,
         call→return point, tail-exit ignored):
             out(pc) ⊆ claimed(pc')
```

with the per-instruction rules:

| Instruction | Preconditions on claimed state | `out` |
|---|---|---|
| `Push` | `hi + 8 ≤ frame_bound` | `[lo+8, hi+8]`; access depth `[hi+8, hi+16] ≤ φ` |
| `Pop` | `8 ≤ lo`; read depth `[lo, hi+8] ≤ φ` | `[lo−8, hi−8]` |
| `SubRspImm imm` | `hi + imm ≤ MAX_PHI`; `imm > 0`; `hi + imm ≤ φ` if no later access? no: bound is at access, but invariant requires `hi + imm ≤ frame_bound` by the `hi ≤ frame_bound` clause below | `[lo+imm, hi+imm]` |
| `AddRspImm imm` | `imm ≤ lo` | `[lo−imm, hi−imm]` |
| `LeaRsp disp` | `disp ≥ 0`: as `SubRspImm`; `disp < 0`: as `AddRspImm (−disp)` | interval shifted |
| `MovRbpRsp` | — | `rbp := dr` |
| `LeaRbp disp` | — | `rbp := [lo−disp, hi−disp]` clipped `≥ 0`; if any negative → rbp Top |
| `OtherRbpWrite` | — | `rbp := Top` |
| `CallRel/CallInd` | `lo == hi` (exact); `lo mod 16 == 8`; `lo + 8 ≤ frame_bound` | `dr` unchanged; `rbp` unchanged (ABI) |
| `JmpRel` intra | target `⊆ claimed(target)` | `dr` unchanged |
| `JmpRel` tail | `lo == hi == 0`; target is a function entry | exit |
| `JmpInd`/`Jcc` | as class | as target edge(s) |
| `Ret` | `lo == hi == 0` | exit |
| `Guard` | — | `dr` unchanged (window state, §2.6) |
| `StackOp` | access bounds below | unchanged |
| `Neutral` | — | unchanged |

Global per-PC requirements: `0 ≤ lo ≤ hi ≤ frame_bound`; `hi ≤ MAX_PHI`; if a state interval
is `⊤` it still has concrete `[0, MAX_PHI]` values, never sentinel arithmetic.

**Access bounds.** For a memory operand of width `w` with base `rsp`, displacement `disp`
(computed by the decoder from `modrm`/`sib`, `disp ∈ ℤ`, bounded `|disp| ≤ 2^31`):
address depth intervals are `[lo − disp, hi − disp]`; for `rbp`: `[rbp_lo − disp, rbp_hi −
disp]` (if `rbp` is Top → reject `fp_unknown`). The accessed byte range is
`[loD, hiD + w)`. Require:
- `max(0, hiD + w) ≤ frame_bound` (no byte below the frame; writes above entry are rejected:
  `hiD < 0` with a store → `access_above_entry`; loads above entry are allowed and unbounded
  above since they address the caller’s already-mapped frame);
- `loD + w` wraparound-free (checked arithmetic);
- if `disp < 0` relative to `rsp` (red-zone access below `rsp`), bytes are counted in `φ` via
  `hiD + w ≤ frame_bound`; if the function also contains any `Call*`, reject `red_zone_call`
  (a live red-zone value across a call is an ABI violation; the first fragment forbids it).

**Why a post-fixpoint suffices (L2.rsp).** If the claimed state contains `[0,0]` at entry and
is closed under every transfer on every edge, induction on the run gives `actual depth_t ∈
claimed(pc_t)` and `actual rbp_t ∈ claimed_rbp(pc_t)` whenever the run reaches `pc_t`. Access
bounds then follow per instruction. No fixpoint computation is needed in `V`; the analyzer does
the hard work and pays for over-approximation in `φ`.

**Why intervals, not a single `δ`.** Every `rsp` transfer is constant on the interval, but
joins of two exact values (`[a,a] ⊔ [b,b] = [min,max]`) lose exactness; deferred precision
can be recovered by splitting in the certificate (two `PcEntry` blocks with different claims?
No: one invariant per pc; the analyzer can only keep precision by not joining, i.e. by proving
all paths agree, which the checker requires at calls/returns via `lo == hi`). At `call`/`ret`
the certificate must exhibit an exact depth; a join that cannot be proved singleton rejects
`rsp_not_exact`. Nonlinear `rsp` writes are excluded or individually bounded (§1.4). This
answers `proof-obligations.md` §3(a): a single `δ` per pc is unsound with guarded `add rsp` and
`pop` unless the invariant includes the legal lower bound; the interval plus guards is the
concrete fix.

### 2.5 Function validation, calls, tail calls, targets

For each `FuncCert` in ascending `mir_id`:

1. **Region.** `entry` in a `PF_X` segment; `size ≥ 1`; `[entry, entry+size)` within the
   segment. Sequentially decode exactly `size` bytes; each instruction start must equal
   `pcs[i].pc`, count equal (`missing_pc` / `extra_pc`); the last instruction ends at
   `entry + size` (`decode_overrun`). No other function entry may lie strictly inside
   `(entry, entry+size)` unless it is an exact alias (`entry` equal, ICF alias C-12); a target
   into the middle of another function rejects `decode_mid`.
2. **Entry invariant.** `pcs[0].lo == 0`; `largest hi ≤ frame_bound`; `frame_bound ≥ 8`
   (includes the entry return slot; a `ret`-only leaf may claim 8).
3. **CFG.** Fallthrough from every non-terminator; `Jcc` taken/fall-through; `JmpRel` target.
   For each direct target: if inside `[entry, entry+size)` it must equal some `pcs[j].pc`
   (`decode_mid`); if outside, only a `JmpRel` may target another function’s `entry`
   (`target_unknown` otherwise), and that is a tail call with `d == 0` exact. `Jcc` targets
   must be intra-function.
4. **Calls.** `CallRel rel32`: `target = pc + len + rel32`, must equal exactly one or more
   `FuncCert.entry` values (ids set `G`, typically one; ICF aliases may give several — all must
   agree on entry); else `target_unknown`. `CallInd r/m64`: the `PcEntry.targets` list must be
   present and non-empty (`indirect_empty`), each id a `FuncCert` in the map
   (`target_unknown`), ascending unique (`target_set`). For a RIP-relative memory call through a
   read-only data slot, `V` reads the 8-byte little-endian value at the effective address (after
   applying `R_X86_64_RELATIVE` addends — link-time vaddr) and requires it to equal a target
   entry and that target’s id ∈ `targets` (`target_closure`). A pointer slot in a writable
   segment is not trusted from bytes; closure then rests on `L2.dyn`/`IsBuiltFrom` (below).
   Register-indirect calls (`call rax`) cannot be resolved from the instruction; the checker
   accepts a non-empty well-formed `targets` and the **containment** premise is proved by
   `L2.dyn` from the compiler’s table/code correspondence and `Cover(ρ, crates)` (L3), not by
   `V`. A certificate that omits a reachable target is therefore caught by L2.dyn/Cover in the
   theorem, or by the checker when the target slot is statically readable; `V` never claims
   containment from bytes alone.
5. **Window/probe.** §2.6.
6. **Dynamic.** §1.4; empty in the first fragment.

At the end of every function: at least one `Ret` reachable on every control path? Not required
for the depth bound: a function that loops forever without ret uses depth bounded by its
invariant; the logic handles termination separately. What is required is that no decoded
control-flow edge exits the function region except a call/ret/tail-call. Falling off the end of
`size` rejects `decode_overrun`.

`root.entry` must equal the entry of some `FuncCert` with `mir_id == root.mir_id`; `V` then
checks **all** functions in the map, not only root-reachable ones (so an unreferenced bad entry
cannot hide; unreachable well-formed entries are just extra). The reachable closure is an L3
fact (`Cover`), not a `V` fact; `V` is linear in the document size.

### 2.6 Probe and move-first-window obligations (corrected model)

Per `research/rattle-source-verification-2026-12-22.md` D3, once the handshake holds the
claimed span `[C, S0]` is mapped, so **no guard-page skip exists inside the span**. Two checks
remain, plus an optional explicit policy:

**(P1) In-span accesses.** Every stack access’s depth must lie in `[0, φ(f)]` (or above entry);
this is exactly the access bound of §2.4 and the per-call sum of L2.abi. Together with the
handshake (`main_entry − r15 ≥ B_root + E_sig`) and the logic invariant `Σ φ(active) ≤ B_root`,
every accessed address is ≥ `r15`, hence mapped. This is a theorem consequence (L2.probe
part 1), not an extra certificate field.

**(P2) Pre-check window (the actual codegen gap).** The backend has instructions that lower
`rsp` before its `r15` check: `MakeRoom` (`Lea rsp, [rsp+Δ]; CheckStack`) and `OpenFrame`
(`Lea rsp, bottom; Cmp rsp, r15; jb Overflow`), and the normal prologue is test-first
(`LowerStack`: check then move). The checker tracks a flow-sensitive quantity
`s = ` cumulative `rsp` decrease executed since the last successful `cmp rsp, r15` check along
the path (since-entry if none). Implement as a second Daflow value in the post-fixpoint:

- `Guard` = an instruction `cmp rsp, r15` (either operand order) whose next control transfer in
  the same basic block is a conditional branch to a trap/overflow target. On the *checked*
  continuation, `s := 0`; the trap branch leaves the function (exit). (Whether the branch is
  taken on `Above`/`Below` does not matter to the stack bound; the safe continuation resets.)
- On `SubRspImm`/`LeaRsp`/`Push`/`Call*` (push return slot) and any rsp-lowering, `s' = s + Δ`
  with checked addition; require `s' ≤ reserve` (4112). This is a **path-insensitive hull** like
  the interval: the certificate may also carry `since_check` per `PcEntry` as an optional
  `win_lo/win_hi` pair if the analyzer needs per-path precision; default checker computes it
  from `lo` and the guard resets and requires the computed hull ≤ `reserve`. A path with a
  larger lowering rejects `window_exceeded`.
- Accesses need not be inside the `s ≤ reserve` window for soundness of *overflow* (the span is
  mapped); the window is solely the signal-frame safety margin: during it the kernel may write
  `E_sig` below `rsp`, which may be up to `reserve − s` above `C`. L2.sig requires `E_sig + W_max
  ≤ reserve` where `W_max = max over functions of max s` computed by `V` and exported in the
  verdict metadata. If the ledger has `E_sig = 0` (no subscribed handlers, default), P2 is
  vacuous but still checked because it costs nothing. A codegen fix (test-first everywhere) makes
  `s = 0` everywhere; then P2 holds with slack `reserve`.

**(P3) Optional explicit probe policy.** The checker has a compile-time `probe_policy ∈
{claim, explicit}`:
- `claim` (default, matches the corrected runtime): P1+P2 only; `probes[]` must be empty
  (`probe_unexpected` if present) and `V` accepts a large `sub rsp, imm` with no preceding
  touches as long as P1/P2 hold.
- `explicit` (defence-in-depth / if the runtime claim is ever removed; the toy `Valid` shape):
  for every `SubRspImm imm` with `imm ≥ 4096`, `probes[]` must contain a `ProbeWitness` with
  `drop_pc == pc`, a non-empty `touch_pcs = [q1..qm]`, `ks = [k1..km]`. `V` requires: each `q_i`
  decodes to a store (`StackOp` with a write) to stack depth exactly `k_i` relative to entry
  (`rsp` at `q_i` exact or the interval implies `k_i` in range), `k_1 ≤ 4096`,
  `k_{i+1} > k_i` (strictly increasing; fixes the audit’s `GapsOK` non-monotonicity H3),
  `k_{i+1} − k_i ≤ 4096`, `imm − k_m ≤ 4096`, all `q_i` immediately precede `pc`
  consecutively in `pcs` (fall-through, same block), and no `jmp`/`jcc`/`call`/`jmp-ind` in the
  function (or any other function) targets any of `q_1..q_m, pc` from outside the sequence
  (`probe_predecessor`). This is the real-ISA form of the toy `ProbeWitness`/`Avoids`.

### 2.7 vDSO, signals, table agreement, handshake

- **vDSO (L2.vdso).** Not a per-instruction check. The ledger assumes the real
  `__vdso_clock_gettime` uses at most 4088 caller bytes (`DETAILS.md:46`); `reserve = 4112`
  contains `8 + 8 + 8 + 4088` (`Reserve.antt:18–22`, verified §d.12). `V` only requires
  `budget.reserve == 4112`; the vDSO call path is a runtime call, not certified user code.
- **Signals (L2.sig).** `E_sig` is a ledger/config number: worst-case kernel frame + handler
  frame for subscribed signals, or `0` when no handler is subscribed (`DETAILS.md:49–57`,
  `CLAIM.md` L12). `V` checks `budget.E_sig` is representable and `E_sig + W_max ≤ reserve` in
  the verdict metadata; the theorem requires the run to have only subscribed handlers whose
  frames fit `E_sig`, no `SA_ONSTACK` (`sigaltstack` rejected in the runtime/config), no
  unbounded nesting, and the killed-run convention (`proof-obligations.md` E11/E19).
- **Table agreement (`TableAgree(φ, w, p)`).** `V` computes `φ` as the partial map
  `{mir_id ↦ frame_bound}` (total on `functions`). It does **not** see `w` or `p`. `TableAgree`
  is an L2.agree/L3 relation: `dom φ` covers every reachable `FunctionId` of `p`; for each such
  id not inlined away, `φ(f) = w(f)`; for inlining, see §4. The checker’s part is only that
  every `φ(mir_id)` is structurally valid (≥ derived maxima).
- **Handshake (`Handshake_code(E, B)`).** L3 decodes the runtime preamble and checks the code
  compares `S0 − r15` against the certificate’s `threshold` and exits `exit_group(H_fail)`
  before `main` on failure. `V` checks the arithmetic
  `threshold = B_root + E_rt + E_sig` (checked `ℕ`) and `reserve = 4112`. No `4088` is added.
  Form: `S0` = `rsp` at the handshake point, `r15 = C + reserve`; condition
  `S0 − r15 ≥ threshold`; equivalently `S0 − C ≥ B_root + reserve + E_rt + E_sig`. In the
  second form `E_rt = 16`; in the first form `reserve` is already excluded from the left side
  and must **not** appear in `E_rt` (`research/rattle-source-verification-2026-12-22.md` D1).

### 2.8 Resource bounds (checker DoS)

All bounds are compile-time constants of the proved checker source; exceeding one rejects
`resource_limit` (never runs out of memory or time unpredictably). `[proposed]` values, tune in
M2:

| Quantity | Bound |
|---|---|
| ELF file bytes | 1 GiB (`MAX_IMAGE_BYTES`) |
| certificate bytes | 64 MiB (`MAX_CERT_BYTES`), JSON nesting depth 8 |
| functions in map | 1,048,576 |
| instructions in a function / total | `2^20` / `2^24` per function, `2^26` total |
| `size` per function | 64 MiB (`MAX_FUNC_BYTES`) |
| `frame_bound`, intervals, addresses | `2^40` (`MAX_PHI = MAX_ADDR = 2^40`; addresses must be < 2^48) |
| `targets` per site | 65,536 |
| `probes` entries / touch list | 65,536 / 4,096 |
| decode/parse work | O(total bytes), no recursion deeper than JSON depth 8; ≤ `10^8` elementary steps; wall-clock 60 s in the harness (`--timeout 60`) |

Every adder uses checked `u64` (or `u128`) arithmetic with the guard before subtraction;
overflow is `resource_limit` or `interval_overflow`, never wrap (`THREAT_MODEL_DETAILS.md:385`,
E24).

### 2.9 Theorem shape `V` must satisfy, and the connection to the toy `Valid`

Let `E` be an image, `C` a certificate with `V(E,C) = Accept`. Write `φ_C(f)` for its
`frame_bound`, `claim_f(pc) = (lo, hi, rbp)` for the invariant, and `ρ(f,pc)` for its targets.
Let `exec(E)` be the x86-64 machine of the model (`x86/specs/Instruction.antt`, `Subset`)
starting at `root.entry` with the Linux-loaded image, and let a run reach a state in which the
active call chain is `g_0 = main, g_1, …, g_k` (each `g_{i+1}` entered by a `call` or tail-`jmp`
at `g_i`’s entry address) and the current instruction is at `pc` in `g_k`. (Premises on the
compilation/loader: decoded bytes = model instructions, no self-modifying code, no foreign
code; `L2.decode` and `IsBuiltFrom.is_compiled`.)

```text
L2.rsp      depth_t := entry_rsp(g_k) − rsp_t
            claim_{g_k}(pc).lo ≤ depth_t ≤ claim_{g_k}(pc).hi ≤ φ_C(g_k)
            (and rbp_t ∈ claim_rbp when rbp_lo present)
L2.access   every byte accessed at a stack address lies at depth < φ_C(g_k) below entry_rsp(g_k)
            or above entry_rsp(g_k); no write above entry_rsp(g_k)
L2.abi      at every executed call: depth exact, depth ≡ 8 (mod 16), depth + 8 ≤ φ_C(g_k);
            at every executed ret: depth = 0; tail jmp: depth = 0;
            rsp at function entry = canonical entry value (depth 0)
L2.dyn      every executed indirect call/jmp target h is in ρ(g_k, pc) and is a certified
            entry (this is the only clause NOT proved by V alone when the target comes from a
            register; it is discharged by L2.dyn from IsBuiltFrom’s table/code
            correspondence + ρ well-formedness checked by V + Cover)
L2.window   for every executed point, since_check ≤ reserve; and E_sig + W_max ≤ reserve
L2.chain    if the logic invariant gives Σ_{i=0..k} φ_C(g_i) ≤ B_root at every call, then
            depth_t ≤ B_root and every stack access is inside [entry_rsp(main) − B_root,
            entry_rsp(main)]
```

So `V_sound` is the pair: (i) the local post-fixpoint check implies `L2.rsp`, `L2.abi`,
`L2.window`, `L2.access` for every run whose call/return targets are certified entries; (ii)
the call-site bound `d+8 ≤ φ` plus the logic’s `Allow` invariant gives `L2.chain` by induction
on the call chain. `V` itself only ever returns `Accept`/`Reject`; `L2.decode` bridges `V`’s
decoder to the model’s decoding and `E`’s bytes, and L2.agree ties `φ_C` to the logic’s `w`.

**Toy correspondence** (`m1/rattle/logic/stack/src/Check.antt`):

| Toy `Valid` (`Check.antt:111–136`) | Real `V` |
|---|---|
| `first: δ f 0 = some 0` | `pcs[0].lo = 0` and `[0,0] ⊆ claimed(entry)`; `rbp` Top |
| `offsets: δ f pc = some d ≤ φ f` | every `pcs[i].hi ≤ frame_bound` plus closure of all edges (`out ⊆ claimed(next)`) |
| `local: StepOK` (`push` +8, `pop` guarded −8, `sub`, `add` guarded, `jmp`/`jcc`/`call`/`ret`) | §2.4 transfer table; interval, not `Option ℕ`; `lo == hi` at call/ret |
| `frame: FrameOK (touch k) → d+k+8 ≤ φ` | §2.4 access bound, real memory operands with widths/displacements; `φ` includes return slot (`d+8 ≤ φ` at calls) and `≥ 8` |
| `probe: ProbeWitness` (touches, `GapsOK`, `Avoids`) | §2.6 P3 under policy `explicit`; under `claim` policy replaced by P1+P2 |
| `targets: In g table → In g (cert.targets f pc)` | §2.5(4): target ids exist, table slots read when rodata; containment in runtime proved by L2.dyn/Cover, not by `V` alone |
| `valid_sound` (`Check.antt:614–625`) | `L2.rsp`/`L2.abi`/`L2.chain`: `valid_sound` was only live-state invariant and did not consume `frame`/`probe`; the real theorem must consume every clause. The toy’s `used` omits the return slot (`m1-killgate.md §4`); real `φ` includes it and the logic’s `Allow` sums `φ` along the chain. |

Differences to state in the paper: (a) real `δ` is an interval per register (`rsp` and optional
`rbp`), not a numeral; (b) real instructions carry widths, displacements and alignment, not
synthetic `touch`; (c) `φ(f)` is a real byte bound including the pushed return slot; (d) the
probe rule is the corrected window + in-span rule; (e) target closure is a theorem obligation
(L2.dyn), and the checker verifies only well-formedness and statically readable tables.

### 2.10 Rejection codes

Frozen set for the harness (E7′, E11′); each rejection reports exactly one primary code and
the first location.

| Code | Meaning / stage |
|---|---|
| `malformed` | JSON parse error, wrong JSON type, unknown key, missing required key, duplicate key |
| `noncanonical` | parsed value does not re-serialize to the input bytes |
| `version` | `format` not `rq1-stack-cert/1` |
| `resource_limit` | any bound in §2.8 exceeded, checker step budget exhausted |
| `hash_mismatch` | `image.sha256`/`size` differs from `E` |
| `budget_mismatch` | `threshold ≠ B_root+E_rt+E_sig`, `reserve ≠ 4112`, `E_rt < 16`, arithmetic overflow |
| `elf_header` | class/data/version/machine/type not as required |
| `elf_bounds` | header/program-header/file range invalid, bad relocation type, misaligned segment |
| `interp` | `PT_INTERP` present |
| `dynamic_needed` | `DT_NEEDED` present |
| `init_code` | `DT_INIT`/`DT_INIT_ARRAY`/`DT_FINI`/`DT_FINI_ARRAY` non-empty |
| `ifunc` | `R_X86_64_IRELATIVE` relocation |
| `writable_text` | executable segment writable, `DT_TEXTREL`, or protected text check fails |
| `decode` | bytes not decodable in the subset |
| `unsupported_instr` | instruction outside the checker subset (e.g. `enter`, string op) |
| `unsupported_rsp` | non-immediate `rsp` write not covered by a valid `DynEntry` |
| `decode_mid` | control-flow target is not a decoded instruction start / entry in its function region |
| `decode_overrun` | body does not decode to exactly `size` or falls off the end |
| `missing_pc` / `extra_pc` | `pcs` does not list exactly the instruction starts |
| `duplicate_id` / `unsorted_id` | `functions` ids not strictly ascending / repeated |
| `entry_unknown` | `root.entry` not in a function entry / `root.mir_id` mismatch; or call target not an entry |
| `target_unknown` | target id not in `functions`; direct call/jump to an address not an entry |
| `indirect_empty` | indirect call/jmp pc has no `targets` or empty list |
| `target_set` | `targets` not ascending/unique, or duplicate |
| `target_closure` | statically readable pointer slot differs from every listed target, or target not listed |
| `missing_pc_invariant` | a decoded pc has no `PcEntry` |
| `interval_domain` | `lo > hi`, `hi > frame_bound`, `lo > MAX_PHI`, address wrap |
| `interval_inconsistent` | `out(pc) ⊄ claimed(pc')` on some edge, or entry `[0,0]` not contained |
| `rsp_underflow` | `pop`/`add`/`lea` with `imm > lo` (would raise `rsp` above entry) |
| `interval_overflow` | `hi + imm > MAX_PHI` |
| `rsp_not_exact` | `lo ≠ hi` at a call, tail-jump, or ret where exact depth is demanded |
| `align` | exact call-site depth not ≡ 8 (mod 16) |
| `frame_bound` | an access or call return-slot bound exceeds `frame_bound`; or `frame_bound < 8` |
| `access_above_entry` | write to a stack address above `entry_rsp` (negative depth) |
| `fp_unknown` | `[rbp+disp]` access while `rbp` is Top |
| `red_zone_call` | red-zone use (`disp < 0` from `rsp`) in a function containing a call |
| `ret_offset` | `ret` at depth ≠ 0 or non-exact depth |
| `tail_call` | tail `jmp` not exact depth 0 or not to a function entry |
| `unsupported_operand` | memory operand with an unhandled register index/base that may alias the stack |
| `probe_missing` / `probe_unexpected` | policy `explicit`: no witness for a ≥ 4096 drop; policy `claim`: witnesses present |
| `probe_order` / `probe_gap` | touch PCs not the consecutive instructions before `drop_pc`; `k` not strictly increasing or gaps > 4096 |
| `probe_predecessor` | any branch/jump/call targets inside `[q_1, drop_pc]` from outside the sequence |
| `window_exceeded` | since-check lowering exceeds `reserve` |
| `dynamic_uncovered` / `dynamic_witness` / `tls_charge` | dynamic site not listed; listed but witness/constant does not verify; `tls` entry in this backend |

### 2.11 Adversarial and mutation cases (≥ 14; mirror E11′ C-1..C-14 and Appendix B)

`E` and `C` denote the positive control (the §1.7 example plus callee `2`). Every case has a
pre-registered expected verdict and primary code.

| ID | Mutation / attack | Expected |
|---|---|---|
| A1 | Patch `sub rsp,0x20` → `sub rsp,0x2000` in `.text`, keep old `C` | Reject: `hash_mismatch` if image hash updated? With old cert: `hash_mismatch`; with recomputed hash: `interval_inconsistent` at next pc (or `frame_bound`/`probe_missing` in `explicit`) |
| A2 | Patch a direct `call` rel32 target to another entry, old `C` | Reject `hash_mismatch`; with fresh hash, `interval_inconsistent` if target entry not in `pcs`? `target_unknown` if not entry; listed different entry → accepts only if callee bounds hold (valid). Pre-register: `hash_mismatch` for old cert; invalid-target variant `target_unknown` |
| A3 | Delete a `touch`/probe store in `explicit` policy | Reject `probe_missing` or `probe_order` |
| A4 | Insert `nop` and shift pcs without updating `C` (inner offsets unchanged, bytes patch) | Reject `missing_pc`/`decode_mid`/`hash_mismatch` (pre-register `hash_mismatch` for byte change, `missing_pc` for cert-only shift) |
| A5 | Swap `frame_bound` of two functions (one under-approximated) | Reject `frame_bound` (access/call exceeds) |
| A6 | Certificate from another build | Reject `hash_mismatch` |
| A7 | Truncate ELF at 50% / 90% | Reject `elf_bounds`/`decode` (terminate ≤60 s) |
| A8 | `jmp` into the middle of an instruction in same function | Reject `decode_mid` |
| A9 | ELF with `R_X86_64_IRELATIVE` | Reject `ifunc` |
| A10 | ELF with non-empty `DT_INIT_ARRAY` constructor | Reject `init_code` |
| A11 | ELF with `PF_W|PF_X` segment or `DT_TEXTREL` | Reject `writable_text` |
| A12 | Two `FuncCert` candidates for two symbols at one entry (ICF) | Accept if both pass `V`; no double count (logic sums `φ` per active frame; one active frame) |
| A13 | Strip all symbols | Accept: `V` uses program headers only |
| A14 | Certificate with 10^6 target entries / huge arrays | Reject `resource_limit` ≤60 s |
| A15 | Change `pcs[k].lo` by +1 / −1 at a straight-line pc | Reject `interval_inconsistent` (or `frame_bound` on an access) |
| A16 | Set `targets` to `[]` at `call rax` | Reject `indirect_empty` |
| A17 | Remove target `2` from `call rax` `targets` when slot `[0x402000]` readable | Reject `target_closure` |
| A18 | Change `frame_bound` from 48 to 47 | Reject `frame_bound` (call slot 40+8 = 48) |
| A19 | `add rsp, 0x21` at `0x401120` (over-restore) | Reject `rsp_underflow` |
| A20 | `ret` with claimed `lo=hi=8` (non-restored rsp) | Reject `ret_offset` |
| A21 | `call` at depth 32 (misaligned, `32 mod 16 = 0`) | Reject `align` |
| A22 | `mov [rsp−16], rax` (red zone) followed by `call` | Reject `red_zone_call`; without the call, accept if `φ` covers 16 more |
| A23 | Insert `lea rsp, [rsp−0x2000]` before its `cmp rsp,r15` (`MakeRoom` shape) | Reject `window_exceeded` (0x2000 > 4112) |
| A24 | `sub rsp, 0x1000` unprobed under policy `explicit` | Reject `probe_missing`; under `claim` accept if interval/frame/window hold |
| A25 | `probes` with `ks = [4096, 4095]` (non-monotone) | Reject `probe_order` |
| A26 | `jmp` from `pc 0` to a `touch` inside a probe sequence | Reject `probe_predecessor` |
| A27 | Certificate `reserve` = 0 / threshold `B+E_rt+E_sig+1` | Reject `budget_mismatch` |
| A28 | `[rbp+0x10]` access after a `pop rbp` made `rbp` Top (no `rbp_*` field) | Reject `fp_unknown` |
| A29 | `sub rsp, rax` (register-sized) with no `dynamic` entry | Reject `unsupported_rsp` |
| A30 | Non-canonical JSON (extra space/key order/scientific number) | Reject `noncanonical`/`malformed` |
| A31 | `C` with `image.size` correct, one data byte changed outside code | `image.sha256` differs → `hash_mismatch` (binding is whole-file) |
| A32 | Old `cert` replayed on `-O3` image of the same program | `hash_mismatch` (and after re-hashing, function map/pc mismatch) |

Every case must terminate without crash; any `Accept` on A1–A11, A14–A18, A20–A23, A25–A30 is
a stop-the-line bug (`evaluation-expansion-2026-12-22.md` §5.2).

---

## 3. Untrusted analyzer blueprint

The analyzer has no trusted status: its only outputs are `C` (checked by `V`) and diagnostics.
A bug can only cause a rejected certificate or a missed proof, never unsoundness, provided `V`
is sound and implements §2.

### 3.1 Where it hooks into Rattle and what it reads

After the final link, before the build is accepted:

- Inputs: the final ELF bytes `E`; the linker symbol map with MIR function ids
  (`mir_id ↔ entry address`, produced by the compiler/linker as metadata; untrusted, used only
  to fill `mir_id`, never to verify addresses); the MIR program `p` only for reachability and
  `TableAgree` reporting (the analyzer does not need it to build the certificate; `V` does not
  take it).
- Reads from `E`: ELF header/program headers (`PT_LOAD`, `PT_DYNAMIC`, relocations
  `R_X86_64_RELATIVE`), `.symtab` if present (debug aid), `.text` bytes through `PF_X` segments,
  read-only data segments for function-pointer tables, `rodata_const` sizes, jump tables.
  Does **not** read `.eh_frame` as proof (unwind metadata is not used; `[check]` whether Rattle
  emits any; it is ignored for stack bounds, and no unwinding is in the verified fragment).
- Works on every config: `Dev`, `-O3`, `--baseline`, `-O3 --whole-program` are just different
  `E` bytes; the analyzer is a fresh per-image run. `Config` id never enters the certificate.

### 3.2 Decode and CFG

Use an independent disassembler (e.g. `iced-x86` in a Rust analyzer) over the same decoder
subset; if the disassembler accepts an instruction the checker’s subset rejects, the resulting
certificate is rejected (`unsupported_instr`) — the analyzer should pre-filter by the shared
subset table to avoid noise. Recursively discover functions from roots: `root.entry` and every
symbol in the linker map; linear decode each region; stop at `ret`, tail `jmp`, or when the next
byte is another entry; build intra-function CFG (fallthrough, `jcc`, `jmp`, jump tables).
Validate with the same CFG rules as `V` (`decode_mid`, unknown targets → diagnostic, no cert).

### 3.3 Abstract domain, transfer, widening/narrowing

Per function, forward dataflow over the product domain:

```text
D = (rsp : Interval, rbp : Option<Interval>)     Interval = [lo,hi] ⊆ [0, MAX_PHI]
join = hull on both components; rbp join: Some⊔Some = hull, Some⊔Top = Top
```

Transfer is §2.4 (with `DynEntry` extension for stage L1). Fixpoint:

- worklist over CFG; start `(rsp=[0,0], rbp=Top)` at entry; other PCs Bot.
- every `k = 8` joins on a PC, **widen** the upper bound to `MAX_PHI` (or to the next threshold
  from a finite set `{8, 16, 4096, 4112, imm multiples seen in the function}`); lower bound is
  monotone-decreasing from 0 and is left as `min` of predecessors (no widening needed).
- after convergence, optional **narrowing** (one or two steps) restores `hi` to the max over
  predecessors’ transferred values where the widened value was not needed; accept only if the
  narrowed state is still a post-fixpoint.
- if any widened state exceeds `MAX_PHI`, or a call/ret does not see exact `lo == hi` after
  narrowing (e.g. a loop with `push`/`pop` per iteration), the analyzer **fails** with a
  diagnostic (`rsp_not_exact`, loop PC) and emits no certificate for that function. It must not
  round to a guess.
- alignment: track `lo mod 16 == hi mod 16 == 8` only if the hull keeps it; otherwise fail at
  the call.

Interprocedural: **no interprocedural fixpoint is needed for bounds**. `φ(f)` is the maximum of
`hi` over `f`’s own states plus `d+8` at its call sites and access extents; callee costs enter
only through the logic’s weights. What is interprocedural is the **call graph** (reachability
from `root`, and indirect target sets):

- direct calls/jmps: edge by target address → function id;
- indirect calls/jmps: target set `T(site)`:
  - RIP-relative memory slot in a read-only segment → read pointer, map to id (exact);
  - slot in a writable segment / register call: take-all-sites fallback: all functions whose
    address is taken anywhere in the image (relocations, immediate stores, `lea` of a symbol,
    function-pointer tables in `.data`/`.rodata`), further closed over the call graph reachable
    from these; if the analysis can show the register comes from a specific load, narrow;
  - jump tables (`jmp [rax*8 + table]`): read the table bounds (the guard compare) and entries
    if the table is rodata; targets must be instruction starts in the same function; else
    take-all within function;
  - `dyn`/vtable and generic witness tables: read their rodata entries (map each to the
    specialized function’s id from the linker map); `[check]` the exact table symbol convention
    at `3237c14`.
- if a site cannot be bounded at all (target computed from input memory, unknown table), the
  analyzer fails (`unsupported_indirect`) or covers `T = all reachable address-taken functions`;
  certificate `targets` is that set (never a subset); `V` checks well-formedness.
- recursion in the call graph is fine for analysis; the logic handles termination/weights. The
  analyzer only needs `φ` per function; recursive SCCs do not create equations. (The `W_dag`
  metric in `evaluation-expansion-2026-12-22.md` §1.3 is separate and not needed here.)

### 3.4 Probe/window analysis and dynamic/TLS/scope

- Analyzer computes the since-check `s` (same transfer as §2.6 P2) and reports
  `W_max = max s`; it emits no field (the checker recomputes). If `s > reserve` the analyzer
  should not emit a certificate; the build should either fix codegen to test-first, bound
  `MakeRoom`’s `count` so `16*(count−3) ≤ reserve`, or split the lowering with a guard.
- Under policy `explicit` only: analyzer finds probe stores (`mov [rsp+disp], reg` after a
  lowering) per large drop, converts to `ProbeWitness` (`touch_pcs`, `ks`); if the compiler does
  not emit probes, none exists and the checker rejects (this is why the default policy is
  `claim`).
- Dynamic (`stage L1`): analyzer pattern-matches `with_storage`/open-type local/pool sequences;
  verifies the size source is an immediate or a rodata word at a computable address; emits
  `DynEntry`; otherwise fails `unsupported_dynamic` with the actual sequence in the diagnostic.
  This matches `research/rattle-source-verification-2026-12-22.md` §d.1–d.3.
- TLS: no per-call entries; if it sees a `%fs`-relative or `find_thread_local` lowering inside a
  function, the analyzer records it in diagnostics and emits no `φ` for it unless `tls` bound
  (out of M2 first fragment). Thread-start locals are in `E_rt`/`locals_size` (ledger, not V).

### 3.5 Optimization levels, inlining, tail calls, jump tables, unwind

- **Inlining / whole-program.** The analyzed image has fewer function entries than `p`.
  Certificate `φ` is keyed by image function id from the linker map; a MIR id inlined into `h`
  has no `entry` of its own. The logic still sums `w` along MIR call chains; the machine frame
  for the inlined body sits inside `φ(h)`. `TableAgree` therefore needs a binding (proposed in
  §4; `[check]`): `FuncCert.covers : [mir_id...]` multiset (later version) and the side
  obligation `φ(h) ≤ Σ_{(g,m)∈{h}∪covers(h)} m·w(g)` so the logic’s `Allow` covers the merged
  frame. M2 first fragment may restrict to certificates where `covers` is empty (no inlining of
  certified functions into others; `--whole-program` then either leaves ids or is reported as a
  completeness miss, not a soundness bug). Do not silently present `φ(h)` as `φ(g)`.
- **Tail calls.** `-O3` turns a call followed by return into `jmp` (`REFERENCE.md:527`). If the
  epilogue has restored `rsp` to entry depth 0, `jmp g` is a tail call: the analyzer emits no
  frame for the return slot (it reuses the entry slot); the checker enforces exact depth 0
  (`tail_call`). The logic’s call + return still charges `w(g)` and restores; stack sum works
  because `φ` of the caller at the jmp is 0 and the callee entry frame starts at the caller’s
  entry_rsp (same 8-byte slot counted in both `φ`s only as an over-approximation). At `Dev` the
  call is a normal call, at `-O3` a tail call; both are valid certificates with different bytes.
  If tail-call conversion leaves a non-zero depth (argument area not undone), reject
  `tail_call`.
- **Jump tables.** Read target list from rodata (bounded by the compare preceding the indirect
  jmp); all targets must be in-function instruction starts; emit `targets` per `JmpInd` site.
- **Unwind info.** `.eh_frame`/`.gcc_except_table` ignored; no exception unwinding in the
  verified x86 subset (`CLAIM.md` L20, no foreign code). If a future backend uses unwinding or
  stack unwinding via frame pointers from handlers, L2.sig/L3 must revisit.
- **Layout/aliases.** ICF: two ids at one entry accepted (A12); φ per id independently checked;
  the logic charges the active id. Duplicate entries with different φ are allowed (over-bound).
  Functions with no symbol: discovered by closure from root and direct/table targets; if an
  entry is only reachable through a computed pointer not resolved, the analyzer cannot emit the
  function → `V` would reject an indirect call to unknown entry; fail with diagnostic.

### 3.6 What the analyzer may fail on (soundness-neutral)

- unsupported instruction / non-decodable byte sequence;
- non-constant `rsp` (dynamic stack) without witness, dynamic size from memory not statically
  readable, table pointer unknown;
- unresolved indirect target with no address-taken superset;
- loop with non-singleton `rsp` at a call/ret, widening to `MAX_PHI`;
- inlining binding not expressible at the current certificate version;
- resource/time limit (must terminate with diagnostic, not partial cert);
- `-O3` devirtualized call target absent from the symbol map.

Each failure is reported as a build/analyzer diagnostic with `class` (`unsupported_dynamic`,
`unsupported_indirect`, `decode`, `interval`, `inlining`, `resource_limit`) and no certificate;
it never produces a certificate that `V` accepts unsoundly. `FR-B` in
`evaluation-expansion-2026-12-22.md` is the empirical count of such misses.

---

## 4. Trust boundary and composition

### 4.1 Proved, trusted, untrusted

| Component | Status | What it is |
|---|---|---|
| `V` (checker source: parser, ELF reader, decoder agreement, interval/window checks) | **proved** (AnTT, new `stack/` library) | decidable relation; `V_sound` (L2.rsp/abi/window/access) consumes every field |
| `L2.decode`, `L2.agree`, `L2.dyn`, `L2.probe`, `L2.vdso`, `L2.sig` | **proved/lemmas** (new) | bridge checker results to x86 model and to `IsBuiltFrom`/`TableAgree`; L2.dyn uses compiler table/code correspondence for ρ containment; vDSO/sig are model/ledger assumptions |
| `L1` (`StackMachine`, `Allow`, `⊢_res^w`, instantiation) | **proved** (new) | M1 library + soundness; see `m1-killgate.md` |
| `L3.cert`, `L3.handshake`, `IsBuiltFrom_φ`, `TableAgree`, `MeetsClaim_φ`, `Handshake_code`, `Handshake_ok` | **proved/new relations** | `IsBuiltFrom_φ` adds the certificate conjunct without editing existing `IsBuiltFrom` (proof-obligations §4.2); `Handshake_ok` is a run/world premise |
| existing `IsBuiltFrom`, `meets`, `is_compiled`, `Theorem.is_built`, model `x86`/`linux` | **trusted** (as today) | reuse unchanged; existing `meets` remains the route for non-stack claims |
| analyzer, its decoder, its diagnostics | **untrusted** | may be wrong; only `V` verdict matters |
| assembler, linker, compiler binary, checker binary bootstrap | **trusted** (same category as compiler binary, `THREAT_MODEL.md:25–26`) | the checker is proved as source; the binary that runs at build time is bootstrap-trusted; `analyzer`/`linker` map is untrusted metadata |
| ELF loader/Linux model, `CLAIM.md` L1–L21, ledger E1–E25 | **assumed** | loader maps the file as `IsBuiltFrom` says; `Handshake_ok` relies on environment; killed runs per `MeetsClaim` |

No signature is in the certificate because the certificate is not trusted; the binding that
matters is `image.sha256` (checked against `E`) plus the build pipeline recording
`cert_sha256`, `phi_hash`, `side_condition_hash`, `proof_manifest_sha256` in the manifest.

### 4.2 Tie to `IsBuiltFrom_φ` / `TableAgree`

```text
IsBuiltFrom_φ(p, E, w, B) ≡
  ∃ crates main bytes φ π ρ.
     IsBuiltFrom limits config crates main bytes        -- existing trusted relation, unchanged
   ∧ program_of limits crates = p
   ∧ φ = V's table (mir_id ↦ frame_bound) ∧ V(E, C) = Accept ∧ C = (π,ρ,·)
   ∧ TableAgree(φ, w, p)
   ∧ Cover(ρ, crates)
   ∧ Handshake_code(E, B)
```

`TableAgree(φ, w, p)` (L2.agree/L3): `dom φ` contains every `FunctionId` reachable in `p`’s
code (or its binding through `covers`, below); for each non-inlined reachable `f`,
`φ(f) = w(f)`; every `φ` value is a `ℕ` ≥ the checker-derived bound. Because `φ` is decoded
from the certificate, `TableAgree` is a simple equality/domain check that the build can run
against the symbolic `w` (P0 canonical table, `p0-budget-interface.md` §3.2) — it does not
require the analyzer to know `w`. `Side(φ, B, params)` is checked closed at build
(`∀ x ⊨ requires`, still the D5/P0 obligation).

Inlining proposal (`[check]`, needs L3 wording): certificate version `+1` adds
`covers : [mir_id]` per entry (multiset by repetition); `TableAgree` requires for every image
entry `h`: `φ(h) ≤ Σ_{g ∈ {h}∪covers(h)} w(g)` and every reachable MIR id appears in exactly
the cover of the entry that absorbed it (or has its own entry). Then the logic’s chain sum
`Σ w` still bounds the merged machine frame. Until that is accepted, M2 keeps `covers` empty
and reports inlined functions as an analyzer completeness miss.

### 4.3 What L3 must still prove (unchanged gaps)

`L3.cert` still needs the snapshot-to-instruction correspondence (`Explanation` gives MIR
snapshots, not a per-instruction stream; `proof-obligations.md` §4.2); `Handshake_ok` requires
the runtime-spec lemma from `Launch-valid`/`stack_size_at` to the effective claimed room and the
preamble code check; `E_sig`/`E_rt`/ledger E1–E25 are parameters of `MeetsClaim_φ`. The checker
closes only the `φ`/ABI/access/window layer; it does not prove the preamble, the loader, or
the MIR replay.

---

## 5. M2 implementation plan

### 5.1 Order (proofs green before analyzer polish)

0. **Gate check.** M1 is not green (`audit/m1-library-audit-2026-12-22.md`: `has_res` false as
   stated, `Args`/`ResProof` defects, C1–C5). Fix M1 items 1–4 and the `Allow` guard before
   starting M2’s real proofs; the toy checker shape is the only dependency.
1. **Formal objects first, outside AnTT.** A reference Rust (or Python) checker and analyzer on
   the §1.7 fixture; mutation harness for A1–A32; freeze the codes of §2.10. Run `E11′`-style
   red team on the reference implementation. This is throwaway but fixes the design.
2. **AnTT `Cert`/`ELF`/`Decode` modules** and `L2.decode` statement against the model’s
   `Subset`/`decoding`; `L2.rsp` local soundness for the interval post-fixpoint (straight-line,
   branches, joins, guards). No global fixpoint proof needed.
3. **`L2.abi`** (entry/call/ret/tail/alignment/return slot) and `L2.chain` composition with
   `Allow`.
4. **`L2.probe`** (P1+P2 window; P3 explicit policy if kept) and `L2.dyn` (`ρ` well-formedness +
   static table reads + compiler table-correspondence premise) and `L2.agree`/`TableAgree`
   (incl. entry-address mapping `entry_of` — still `[check]` in `proof-obligations.md` §3(f)).
5. **L3 wiring:** `IsBuiltFrom_φ`, `Handshake_code`, `MeetsClaim_φ`, `L3.cert`,
   `Handshake_ok`; compiler preamble check (effective-room compare after `claim_stack`, distinct
   `exit_group(H_fail)` before `main`).
6. **Analyzer** (Rust, untrusted) on the real ELF; run E6′/E7′/E8′ micro first; widen fragment
   only when green.

### 5.2 Modules and rough sizes (`[check]` estimates)

New AnTT project `rattle/compiler/backend/refinement/stack/` (name `[proposed]`; no trusted
file edited):

| File | Declarations / lines (est.) | Content |
|---|---|---|
| `Cert.antt` | ~120 decl / 400 lines | canonical schema types, parse/serialize proof obligations, bounds, `φ` derivation |
| `Elf.antt` | ~80 / 500 | phdr/dynamic/reloc checks, segment access, error codes |
| `Decode.antt` | ~150 / 1200 | subset decoder, instruction classes, `L2.decode` statement (agreement with model `Subset`/`decoding`) |
| `Dom.antt` | ~100 / 500 | interval/rbp domain, transfer, post-fixpoint predicate, `L2.rsp` local soundness |
| `Valid.antt` | ~150 / 1500 | `V` algorithm as a total function returning `Verdict`; all clauses §2.2–§2.7; resource bounds |
| `Sound.antt` | ~120 / 2000 | `V_sound`, `L2.abi`, `L2.probe`, `L2.dyn`, `L2.agree`; theorem shape §2.9 |
| `Handshake.antt` | ~60 / 600 | `Handshake_code`, `Handshake_ok`, threshold arithmetic |
| `tests/` | fixtures | positive ELF cert, N1-style rejects, A-cases where feasible |

External analyzer (not proved), e.g. `tools/stack-analyzer/` (Rust, `iced-x86` + `goblin` or
hand-written ELF): ~3–5k lines; CLI `stack-analyzer --binary prog --symbols map.tsv --out
prog.cert --phi-out prog.phi.json`. Harness: `stack-check` (reference checker) and mutation
script ~1k lines. Total estimated 6–10 person-months for M2 with proofs, matching the
`evaluation-expansion` E3′/E7′/E11′ 17 pw envelope; reduce by keeping `explicit` probes and
dynamic sites out of the first milestone.

### 5.3 First milestone (M2.0), acceptance

- Reference checker + analyzer emit and accept a certificate for a 3-function hand-written
  x86-64 ELF fixture (`main` → direct `f` with prologue/`sub rsp`/memory ops/`ret`; indirect
  `call rax` via rodata slot), with `φ` matching the hand calculation (including the 8-byte
  return slot and 16-byte alignment).
- All A-cases in §2.11 reject with the exact primary code; all positive controls accept.
- AnTT: `Cert`, `Elf`, `Decode`, `Dom`, `Valid` typecheck; `L2.rsp` local soundness and
  `L2.abi` lemma stated and proved for the fixture fragment; no new axiom/trusted edit.
- Mutation operator `frame_bound−1` and `targets` omission are rejected by `V` (and the omission
  is also caught by `target_closure` when the pointer slot is rodata).

### 5.4 Open items to resolve before/within M2 (`[check]`)

- Exact `mir_id ↔ entry` convention emitted by the linker and how `root.entry`/`main` is bound
  (stripped binary; `entry_of` lemma in `proof-obligations.md` §3(f)).
- Whether Rattle codegen ever uses `rbp`-relative frames, `leave`, `red zone`, `lea rsp`; the
  first subset table may need adjusting to the real emitted instruction mix.
- `dyn` table/witness layout at `3237c14` for `ρ` (symbol names, relocations).
- Inlining `covers` design and `TableAgree` multiplicity (`§4.2`).
- Whether `V` should verify callee-saved register preservation or leave it to `IsBuiltFrom`.
- `E_rt`/`E_sig`/`W_max` exact arithmetic in the runtime-spec lemma (`§2.7`; D1 correction).
- M1 green status (blocking all M2 claims).
