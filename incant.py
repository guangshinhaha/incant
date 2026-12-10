#!/usr/bin/env python3
"""incant: verify AI-emitted ARM64 machine code against an English spec.

usage: incant.py specs/NAME.json     (reads out/NAME.hex)
Accepts the binary only if it passes every check; prints evidence.
"""
import json, random, sys, pathlib
from unicorn import Uc, UcError, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_SP, UC_ARM64_REG_LR
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

MASK = (1 << 64) - 1
CODE, STACK, RET = 0x10000, 0x80000, 0xDEAD000   # RET is unmapped: jumping there = clean return
ARGREGS = [UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3]
MAX_INSNS = 10_000

def run(code, args):
    mu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    mu.mem_map(CODE, 0x1000); mu.mem_write(CODE, code)
    mu.mem_map(STACK, 0x1000)
    mu.reg_write(UC_ARM64_REG_SP, STACK + 0x800)
    mu.reg_write(UC_ARM64_REG_LR, RET)
    for r, v in zip(ARGREGS, args): mu.reg_write(r, v)
    try:
        mu.emu_start(CODE, RET, count=MAX_INSNS)
    except UcError as e:
        # fetching from RET is the expected clean return
        if mu.reg_read(UC_ARM64_REG_LR) != RET and "FETCH_UNMAPPED" not in str(e):
            return None, str(e)
        if "FETCH_UNMAPPED" not in str(e): return None, str(e)
    return mu.reg_read(UC_ARM64_REG_X0), None

def main(spec_path):
    spec = json.loads(pathlib.Path(spec_path).read_text())
    name = pathlib.Path(spec_path).stem
    code = bytes.fromhex(pathlib.Path(f"out/{name}.hex").read_text().replace(" ", "").strip())
    print(f"spec : {spec['english']}")
    print(f"bytes: {code.hex(' ')}  ({len(code)} B)")
    for i in Cs(CS_ARCH_ARM64, CS_MODE_ARM).disasm(code, CODE):
        print(f"  {i.address-CODE:#04x}  {i.mnemonic} {i.op_str}")
    ref = eval("lambda a, b=0, c=0, d=0: " + spec["reference"], {"MASK": MASK})
    rnd = random.Random(0)
    edge = [0, 1, 2, MASK, MASK - 1, 1 << 63, (1 << 63) - 1]
    cases = [(a, b) for a in edge for b in edge]
    cases += [(rnd.getrandbits(64), rnd.getrandbits(64)) for _ in range(5000)]
    bad = 0
    for args in cases:
        got, err = run(code, args[:spec["args"]])
        want = ref(*args[:spec["args"]])
        if err or got != want:
            bad += 1
            if bad <= 3: print(f"FAIL args={args} got={got} want={want} err={err}")
    print(f"checked {len(cases)} cases ({len(edge)**2} edge + 5000 random): {bad} failures")
    print("ACCEPT" if bad == 0 else "REJECT")
    sys.exit(1 if bad else 0)

if __name__ == "__main__": main(sys.argv[1])
