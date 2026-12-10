#!/usr/bin/env python3
"""loop: English spec -> model writes ARM64 bytes -> incant checks -> feedback -> repeat.

The model is `claude -p` with NO tools (it cannot run an assembler, a checker, python or read files).
For every trial: one first attempt. If it is rejected, the SAME failure is repaired two ways, up to
--rounds rounds each, so the two feedback styles are compared on identical failures:
  plain   = checker verdict, number of failing cases, first failing case
  disasm  = plain + a disassembly of the model's own bytes (what the CPU actually decodes)

  loop.py SPEC [SPEC ...] --trials 3 --rounds 3 --model sonnet
Results go to runs/auto/results.json and runs/auto/<mode>/*.hex
"""
import argparse, json, pathlib, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
import incant

HERE = pathlib.Path(__file__).parent
OUT = HERE / "runs" / "auto"

TASK = """You are acting as a compiler from English to ARM64 (AArch64, little-endian, Apple Silicon) machine code. Write ONE function as raw machine code bytes.

SPEC: {english}
CALLING CONVENTION: {signature}

General rules for the function (standard AAPCS64):
- Arguments arrive in x0..x3, the result goes in x0. You may freely use x0-x17 as scratch. If you use x19-x28 or x29 you must save and restore them on the stack; SP must be exactly restored at return. Return with `ret` (branch to x30). Do not modify x30 unless you save/restore it.
- The code must be position independent and self-contained: no relocations, no literal pools, no syscalls, no libc, no calls to other functions except yourself via relative branches.
- Memory: you may only touch memory the spec hands you, plus your own stack (below sp, at least 64 KB available). Any read or write outside that crashes the program. Your code is tested on many inputs including edge cases.

You have NO tools: you cannot run an assembler, disassembler, compiler or any program. Work out every instruction encoding and every branch offset by hand, and double-check each one.

OUTPUT FORMAT: you may reason first. Your final answer must end with ONE fenced code block tagged `hex` containing only the machine code bytes in memory (little-endian) order, space separated, e.g. `add x0, x0, x1; ret` is
```hex
00 00 01 8b c0 03 5f d6
```
"""

REPAIR = """

--- YOUR PREVIOUS ATTEMPT ---
```hex
{hex}
```
--- CHECKER RESULT ---
REJECT. {bad} of {n} test cases failed. First failure: {first}
{extra}
Fix the machine code. Same rules, same output format (end with one ```hex block with the complete corrected function)."""

def ask(prompt, model, timeout=420):
    r = subprocess.run(["claude", "-p", "--tools", "", "--model", model, "--no-session-persistence",
                        "--disable-slash-commands", prompt], capture_output=True, text=True, timeout=timeout)
    return r.stdout

def parse_hex(text):
    blocks = re.findall(r"```hex\s*(.*?)```", text, re.S)
    if not blocks: return None
    toks = re.findall(r"[0-9a-fA-F]{2}", blocks[-1])
    return " ".join(t.lower() for t in toks) if toks else None

def disasm(hexstr):
    code = bytes.fromhex(hexstr.replace(" ", ""))
    lines = [f"  {i.address:#06x}  {i.bytes[::-1].hex()}  {i.mnemonic} {i.op_str}" for i in Cs(CS_ARCH_ARM64, CS_MODE_ARM).disasm(code, 0)]
    if len(code) % 4: lines.append(f"  (warning: {len(code)} bytes is not a multiple of 4)")
    return "\n".join(lines)

def score(spec_path, hexstr, tag, mode):
    d = OUT / mode; d.mkdir(parents=True, exist_ok=True)
    name = pathlib.Path(spec_path).stem
    (d / f"{name}{tag}.hex").write_text(hexstr + "\n")
    try:
        spec, r = incant.check(spec_path, d, verbose=False, suffix=tag)
    except Exception as e:                       # e.g. odd-length bytes
        return dict(ok=False, n=0, bad=0, first=f"checker error: {e}", size=0)
    n, bad, size, shown = r
    return dict(ok=bad == 0, n=n, bad=bad, first=shown[0] if shown else "", size=size)

def trial(spec_path, k, rounds, model):
    spec = incant.load_spec(spec_path)
    base = TASK.format(english=spec.ENGLISH, signature=spec.SIGNATURE)
    res = dict(spec=spec.NAME, trial=k, first=None, plain=None, disasm=None)
    text = ask(base, model); h = parse_hex(text)
    if not h:
        res["first"] = dict(ok=False, note="no hex block"); return res
    s = score(spec_path, h, f"_t{k}_r0", "first"); res["first"] = s
    if s["ok"]: return res
    for mode in ("plain", "disasm"):
        cur, cur_s, hist = h, s, []
        for r in range(1, rounds + 1):
            extra = ("Here is a disassembly of the bytes you submitted, i.e. what the CPU actually decodes:\n" + disasm(cur)) if mode == "disasm" else ""
            text = ask(base + REPAIR.format(hex=cur, bad=cur_s["bad"], n=cur_s["n"], first=cur_s["first"], extra=extra), model)
            nh = parse_hex(text)
            if not nh: hist.append(dict(round=r, ok=False, note="no hex block")); continue
            cur = nh; cur_s = score(spec_path, cur, f"_t{k}_r{r}", mode)
            hist.append(dict(round=r, ok=cur_s["ok"], bad=cur_s["bad"], n=cur_s["n"]))
            if cur_s["ok"]: break
        res[mode] = dict(fixed=bool(hist and hist[-1].get("ok")), rounds_used=len(hist), history=hist)
    return res

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("specs", nargs="+")
    ap.add_argument("--trials", type=int, default=3); ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--model", default="sonnet"); ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(str(HERE / "specs" / f"{s}.py"), k) for s in a.specs for k in range(1, a.trials + 1)]
    t0 = time.time(); results = []
    with ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(trial, p, k, a.rounds, a.model) for p, k in jobs]
        for f in futs:
            r = f.result(); results.append(r)
            fs = "PASS" if r["first"].get("ok") else "FAIL"
            print(f'{r["spec"]:18} t{r["trial"]}  first={fs}  plain={r["plain"] and (r["plain"]["fixed"], r["plain"]["rounds_used"])}  disasm={r["disasm"] and (r["disasm"]["fixed"], r["disasm"]["rounds_used"])}', flush=True)
    (OUT / "results.json").write_text(json.dumps(dict(model=a.model, rounds=a.rounds, results=results, seconds=round(time.time() - t0)), indent=1))
    print("wrote runs/auto/results.json")
