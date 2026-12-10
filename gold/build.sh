#!/bin/sh
# Compile the C reference solutions to raw ARM64 bytes (gold/out/NAME.hex). Used only to validate the specs.
cd "$(dirname "$0")"
for c in *.c; do
  n=${c%.c}
  clang -O2 -fno-vectorize -fno-slp-vectorize -fno-unroll-loops -fno-stack-protector -fno-omit-frame-pointer -fno-builtin -arch arm64 -c "$c" -o /tmp/gold_$n.o || exit 1
  if otool -rv /tmp/gold_$n.o | grep -q "Relocation information (__TEXT,__text) [1-9]"; then echo "$n: has relocations, skipped"; continue; fi
  python3 - "$n" <<'PY'
import subprocess, sys
n = sys.argv[1]
out = subprocess.check_output(["otool", "-t", f"/tmp/gold_{n}.o"], text=True).splitlines()[2:]
words = [w for line in out for w in line.split()[1:]]
open(f"out/{n}.hex", "w").write(" ".join(bytes.fromhex(w)[::-1].hex() for w in words) + "\n")
PY
done
