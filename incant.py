#!/usr/bin/env python3
"""incant: verify AI-emitted ARM64 machine code against an English spec.

usage: incant.py specs/NAME.json     (reads out/NAME.hex)
Accepts the binary only if it passes every check; prints evidence.
"""
import json, random, sys, pathlib
from unicorn import Uc, UcError, UC_ARCH_ARM64, UC_MODE_ARM, UC_PROT_READ, UC_PROT_ALL
from unicorn.arm64_const import UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_SP, UC_ARM64_REG_LR, UC_ARM64_REG_PC
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

MASK = (1 << 64) - 1
CODE, STACK, RET = 0x10000, 0x80000, 0xDEAD000   # RET is unmapped: jumping there = clean return
ARGREGS = [UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3]
MAX_INSNS = 10_000

ARR = 0x200000  # array page; the array ends exactly at the page end, next page is unmapped

def run(code, args, array=None):
    """Run the code once. array: list of u64 placed read-only, flush against an unmapped page,
    so any read past the end, or any write, faults. Returns (x0, error)."""
    mu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    mu.mem_map(CODE, 0x1000); mu.mem_write(CODE, code)
    mu.mem_map(STACK, 0x1000)
    mu.reg_write(UC_ARM64_REG_SP, STACK + 0x800)
    mu.reg_write(UC_ARM64_REG_LR, RET)
    if array is not None:
        data = b"".join(v.to_bytes(8, "little") for v in array)
        mu.mem_map(ARR, 0x10000, UC_PROT_ALL)
        start = ARR + 0x10000 - len(data)
        mu.mem_write(start, data)
        mu.mem_protect(ARR, 0x10000, UC_PROT_READ)
        args = [start, len(array)]
    for r, v in zip(ARGREGS, args): mu.reg_write(r, v)
    try:
        mu.emu_start(CODE, RET, count=MAX_INSNS)
    except UcError as e:
        if mu.reg_read(UC_ARM64_REG_PC) != RET:
            return None, str(e)
    if mu.reg_read(UC_ARM64_REG_PC) != RET:
        return None, f"did not return within {MAX_INSNS} instructions"
    return mu.reg_read(UC_ARM64_REG_X0), None

def main(spec_path):
    spec = json.loads(pathlib.Path(spec_path).read_text())
    name = pathlib.Path(spec_path).stem
    code = bytes.fromhex(pathlib.Path(f"out/{name}.hex").read_text().replace(" ", "").strip())
    print(f"spec : {spec['english']}")
    print(f"bytes: {code.hex(' ')}  ({len(code)} B)")
    for i in Cs(CS_ARCH_ARM64, CS_MODE_ARM).disasm(code, CODE):
        print(f"  {i.address-CODE:#04x}  {i.mnemonic} {i.op_str}")
    rnd = random.Random(0)
    edge = [0, 1, 2, MASK, MASK - 1, 1 << 63, (1 << 63) - 1]
    bad = 0
    if spec.get("inputs") == "array":
        ref = eval("lambda xs: " + spec["reference"], {"MASK": MASK})
        cases = [[]] + [[v] for v in edge] + [edge[:n] for n in range(2, 8)]
        cases += [[rnd.getrandbits(64) for _ in range(rnd.randint(0, 200))] for _ in range(2000)]
        for xs in cases:
            got, err = run(code, [], array=xs)
            want = ref(xs)
            if err or got != want:
                bad += 1
                if bad <= 3: print(f"FAIL len={len(xs)} got={got} want={want} err={err}")
        label = f"{len(cases)} arrays (lengths 0-200, incl. empty and edge values)"
    else:
        ref = eval("lambda a, b=0, c=0, d=0: " + spec["reference"], {"MASK": MASK})
        cases = [(a, b) for a in edge for b in edge]
        cases += [(rnd.getrandbits(64), rnd.getrandbits(64)) for _ in range(5000)]
        for args in cases:
            got, err = run(code, args[:spec["args"]])
            want = ref(*args[:spec["args"]])
            if err or got != want:
                bad += 1
                if bad <= 3: print(f"FAIL args={args} got={got} want={want} err={err}")
        label = f"{len(cases)} cases ({len(edge)**2} edge + 5000 random)"
    print(f"checked {label}: {bad} failures")
    print("ACCEPT" if bad == 0 else "REJECT")
    sys.exit(1 if bad else 0)

if __name__ == "__main__": main(sys.argv[1])
