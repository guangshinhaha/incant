#!/usr/bin/env python3
"""prove: try to PROVE (not test) that ARM64 machine code meets a formal spec, for all inputs, using Z3.

  prove.py NAME [--out DIR] [--bound N] [--timeout SEC]

How: decode the bytes, execute them symbolically (registers are 64-bit solver variables), and fork at
every branch. Each loop is unrolled up to --bound instructions per path. For every path that returns,
ask the solver: is there ANY input where this path's x0 breaks the spec? UNSAT = no such input = proved.
If a path is still running at the bound, the solver must show that path is unreachable, otherwise
the proof is incomplete (the loop might run longer than the bound).
Supported: the small instruction subset the benchmark programs use (no memory, no flags yet).
"""
import argparse, pathlib, re, sys, time
import z3
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM

M = 64
def bv(v): return z3.BitVecVal(v & (2**64 - 1), 64)

# ---- formal specs: spec(args, result) -> z3 boolean that must hold -----------------------------
def spec_add(a, r): return r == a[0] + a[1]
def spec_popcount(a, r):
    return r == z3.Sum([z3.ZeroExt(63, z3.Extract(i, i, a[0])) for i in range(64)])
def spec_gcd(a, r):
    x, y = a
    d = z3.BitVec("d", 64)
    divides = lambda k, n: z3.URem(n, k) == 0
    both_zero = z3.And(x == 0, y == 0)
    return z3.If(both_zero, r == 0, z3.And(
        r != 0, divides(r, x), divides(r, y),
        z3.ForAll([d], z3.Implies(z3.And(d != 0, divides(d, x), divides(d, y)), z3.ULE(d, r)))))
SPECS = {"add": (2, spec_add), "popcount": (1, spec_popcount), "gcd": (2, spec_gcd)}

# ---- tiny ARM64 interpreter over solver terms ---------------------------------------------------
def reg(s):
    s = s.strip()
    if s in ("xzr",): return "zero"
    m = re.fullmatch(r"x(\d+)", s)
    if not m: raise NotImplementedError(f"register {s}")
    return int(m.group(1))
def imm(s): return int(s.strip().lstrip("#"), 0)

def step(i, regs):
    """Execute one non-branch instruction; returns new regs (dict copy)."""
    mn, ops = i.mnemonic, [o.strip() for o in i.op_str.split(",")]
    R = dict(regs)
    def rd(o):
        k = reg(o); return bv(0) if k == "zero" else R[k]
    def val(o):  # register or #imm
        return bv(imm(o)) if o.startswith("#") else rd(o)
    d = reg(ops[0]) if ops else None
    if mn in ("mov", "movz"):   R[d] = val(ops[1])
    elif mn == "movn":          R[d] = ~bv(imm(ops[1]))
    elif mn == "add":           R[d] = rd(ops[1]) + val(ops[2])
    elif mn == "sub":           R[d] = rd(ops[1]) - val(ops[2])
    elif mn == "and":           R[d] = rd(ops[1]) & val(ops[2])
    elif mn == "orr":           R[d] = rd(ops[1]) | val(ops[2])
    elif mn == "eor":           R[d] = rd(ops[1]) ^ val(ops[2])
    elif mn == "mul":           R[d] = rd(ops[1]) * rd(ops[2])
    elif mn == "udiv":          R[d] = z3.If(rd(ops[2]) == 0, bv(0), z3.UDiv(rd(ops[1]), rd(ops[2])))  # ARM: x/0 = 0
    elif mn == "msub":          R[d] = rd(ops[3]) - rd(ops[1]) * rd(ops[2])
    else: raise NotImplementedError(f"instruction '{mn} {i.op_str}'")
    return R

def prove(code, nargs, spec, bound, timeout_ms):
    insns = {i.address: i for i in Cs(CS_ARCH_ARM64, CS_MODE_ARM).disasm(code, 0)}
    args = [z3.BitVec(f"a{k}", 64) for k in range(nargs)]
    regs0 = {k: bv(0) for k in range(31)}
    for k, a in enumerate(args): regs0[k] = a
    stats = dict(returns=0, bounded=0, proved=0)
    work = [(0, regs0, [], 0)]            # pc, regs, path condition, steps
    t0 = time.time()
    def solve(extra, conds):
        s = z3.Solver(); s.set("timeout", timeout_ms)
        for c in conds: s.add(c)
        s.add(extra)
        return s.check(), s
    while work:
        pc, R, path, n = work.pop()
        while True:
            if pc not in insns: return "FAIL", f"fell off the code at {pc:#x}"
            if n >= bound:                      # must show this path is unreachable
                stats["bounded"] += 1
                res, s = solve(z3.BoolVal(True), path)
                if res != z3.unsat: return "INCOMPLETE", f"a path is still running after {bound} instructions (solver: {res})"
                break
            i = insns[pc]; mn = i.mnemonic; n += 1
            if mn == "ret":
                stats["returns"] += 1
                res, s = solve(z3.Not(spec(args, R[0])), path)
                if res == z3.sat:
                    m = s.model(); return "DISPROVED", {str(v): hex(m[v].as_long()) for v in m if str(v).startswith("a")}
                if res != z3.unsat: return "UNKNOWN", f"solver gave '{res}' on a return path (timeout {timeout_ms//1000}s)"
                stats["proved"] += 1
                break
            if mn == "b": pc = int(i.op_str.lstrip("#"), 0); continue
            if mn in ("cbz", "cbnz"):
                r, tgt = [o.strip() for o in i.op_str.split(",")]
                v = R[reg(r)] if reg(r) != "zero" else bv(0)
                taken = (v == 0) if mn == "cbz" else (v != 0)
                work.append((int(tgt.lstrip("#"), 0), R, path + [taken], n))
                path = path + [z3.Not(taken)]; pc += 4; continue
            R = step(i, R); pc += 4
    return "PROVED", dict(stats, seconds=round(time.time() - t0, 1))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("name")
    ap.add_argument("--out", default="runs/oneshot"); ap.add_argument("--bound", type=int, default=800)
    ap.add_argument("--timeout", type=int, default=120)
    a = ap.parse_args()
    code = bytes.fromhex(pathlib.Path(a.out, f"{a.name}.hex").read_text().replace(" ", "").replace("\n", ""))
    nargs, spec = SPECS[a.name]
    verdict, info = prove(code, nargs, spec, a.bound, a.timeout * 1000)
    print(f"{a.name}: {verdict}  {info}")
    sys.exit(0 if verdict == "PROVED" else 1)
