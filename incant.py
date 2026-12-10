#!/usr/bin/env python3
"""incant: verify machine code (ARM64) against an English spec.

  incant.py specs/fib.py [--out DIR]      check one spec, reads DIR/fib.hex (default out/)
  incant.py --all [--out DIR]             check every spec, print a table

Checks, per test case:
  * the result (or the in-place array) equals the reference
  * the code returns (to LR) within the spec's instruction budget
  * callee-saved registers x19-x28, x29 and SP are restored (AAPCS64)
  * arrays sit flush against an unmapped page: any read or write past the end faults
  * read-only arrays are write-protected; in-place arrays leave the memory around them untouched
  * the code itself is not writable
"""
import argparse, importlib.util, pathlib, random, sys
from unicorn import Uc, UcError, UC_ARCH_ARM64, UC_MODE_ARM, UC_PROT_READ, UC_PROT_WRITE, UC_PROT_EXEC, UC_PROT_ALL
from unicorn.arm64_const import *
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

MASK = (1 << 64) - 1
CODE, CODE_SIZE = 0x10000, 0x10000
STACK, STACK_SIZE = 0x400000, 0x10000
ARR, ARR_SIZE = 0x800000, 0x10000
ARR2 = 0x900000
RET = 0xDEAD000          # unmapped: arriving here means the function returned
CANARY = 0xAA
ARGREGS = [UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3]
SAVED = [getattr(__import__("unicorn.arm64_const", fromlist=["x"]), f"UC_ARM64_REG_X{i}") for i in range(19, 30)]

def run(code, spec, case):
    """Returns (x0, array_after, error)."""
    mu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    mu.mem_map(CODE, CODE_SIZE); mu.mem_write(CODE, code)
    mu.mem_protect(CODE, CODE_SIZE, UC_PROT_READ | UC_PROT_EXEC)
    mu.mem_map(STACK, STACK_SIZE)
    sp0 = STACK + STACK_SIZE
    mu.reg_write(UC_ARM64_REG_SP, sp0)
    mu.reg_write(UC_ARM64_REG_LR, RET)
    for i, r in enumerate(SAVED): mu.reg_write(r, 0x1111000000000000 + i)
    n_len = None
    if spec.KIND == "scalar":
        args = list(case)
    else:
        xs, extra = case[0], list(case[1:])
        el = getattr(spec, "ELEM", 8)
        data = b"".join(v.to_bytes(el, "little") for v in xs)
        mu.mem_map(ARR, ARR_SIZE)
        mu.mem_write(ARR, bytes([CANARY]) * ARR_SIZE)
        start = ARR + ARR_SIZE - len(data)
        mu.mem_write(start, data)
        if spec.KIND in ("array", "array2"):
            mu.mem_protect(ARR, ARR_SIZE, UC_PROT_READ)
        args = [start, len(xs)] + extra
        if spec.KIND == "array2":
            ys = extra[0]; el = getattr(spec, "ELEM", 8)
            d2 = b"".join(v.to_bytes(el, "little") for v in ys)
            mu.mem_map(ARR2, ARR_SIZE); mu.mem_write(ARR2, bytes([CANARY]) * ARR_SIZE)
            st2 = ARR2 + ARR_SIZE - len(d2); mu.mem_write(st2, d2)
            mu.mem_protect(ARR2, ARR_SIZE, UC_PROT_READ)
            args = [start, len(xs), st2, len(ys)]
    for r, v in zip(ARGREGS, args): mu.reg_write(r, v)
    try:
        mu.emu_start(CODE, RET, count=spec.MAX_INSNS)
    except UcError as e:
        if mu.reg_read(UC_ARM64_REG_PC) != RET:
            return None, None, str(e)
    if mu.reg_read(UC_ARM64_REG_PC) != RET:
        return None, None, f"did not return within {spec.MAX_INSNS} instructions"
    for i, r in enumerate(SAVED):
        if mu.reg_read(r) != 0x1111000000000000 + i:
            return None, None, f"callee-saved register x{19+i} not preserved"
    if mu.reg_read(UC_ARM64_REG_SP) != sp0:
        return None, None, "stack pointer not restored"
    after = None
    if spec.KIND.startswith("array_inplace"):
        mem = bytes(mu.mem_read(ARR, ARR_SIZE))
        if mem[: ARR_SIZE - len(data)] != bytes([CANARY]) * (ARR_SIZE - len(data)):
            return None, None, "wrote outside the array"
        tail = mem[ARR_SIZE - len(data):]
        after = [int.from_bytes(tail[i:i + el], "little") for i in range(0, len(tail), el)]
    return mu.reg_read(UC_ARM64_REG_X0), after, None

def load_spec(path):
    s = importlib.util.spec_from_file_location(pathlib.Path(path).stem, path)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); m.NAME = pathlib.Path(path).stem
    return m

def check(path, outdir, verbose=True, suffix=""):
    spec = load_spec(path)
    f = pathlib.Path(outdir) / f"{spec.NAME}{suffix}.hex"
    if not f.exists(): return spec, None
    code = bytes.fromhex(f.read_text().replace(" ", "").replace("\n", ""))
    if verbose:
        print(f"spec : {spec.ENGLISH}\nbytes: {len(code)} B")
        for i in Cs(CS_ARCH_ARM64, CS_MODE_ARM).disasm(code, 0):
            print(f"  {i.address:#06x}  {i.mnemonic} {i.op_str}")
    cases = spec.cases(random.Random(0))
    bad, shown = 0, []
    for c in cases:
        want = spec.reference(*c)
        got, after, err = run(code, spec, c)
        if err is not None: ok = False
        elif spec.KIND == "array_inplace": ok = after == want
        elif spec.KIND == "array_inplace_len": ok = got == want[0] and after[:want[0]] == want[1]
        else: ok = got == want
        if not ok:
            bad += 1
            if len(shown) < 3:
                short = tuple((x[:6] + ["..."]) if isinstance(x, list) and len(x) > 6 else x for x in c)
                shown.append(f"case={short} want={str(want)[:60]} got={got} after={str(after)[:60]} err={err}")
    return spec, (len(cases), bad, len(code), shown)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", nargs="?"); ap.add_argument("--all", action="store_true")
    ap.add_argument("--out", default="out"); ap.add_argument("--suffix", default="")
    a = ap.parse_args()
    here = pathlib.Path(__file__).parent
    paths = sorted((here / "specs").glob("*.py")) if a.all else [a.spec]
    fails = 0
    for p in paths:
        spec, r = check(p, a.out, verbose=not a.all, suffix=a.suffix)
        if r is None:
            print(f"{spec.NAME:16} NO SUBMISSION"); fails += 1; continue
        n, bad, size, shown = r
        verdict = "ACCEPT" if bad == 0 else "REJECT"
        print(f"{spec.NAME:16} {verdict}  {n - bad}/{n} cases  {size} B" if a.all else f"checked {n} cases: {bad} failures\n{verdict}")
        for s in shown: print("   FAIL", s)
        fails += bad > 0
    sys.exit(1 if fails else 0)

if __name__ == "__main__": main()
