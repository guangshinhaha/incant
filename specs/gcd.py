ENGLISH = "Return the greatest common divisor of two unsigned 64-bit integers. gcd(a, 0) = a, gcd(0, b) = b, gcd(0, 0) = 0."
SIGNATURE = "x0 = a, x1 = b. Return the result in x0."
KIND = "scalar"
MAX_INSNS = 100000
import math
MASK = (1 << 64) - 1
def cases(rnd):
    edge = [0, 1, 2, 12, 18, 97, MASK, MASK - 1, 1 << 63, (1 << 63) - 1]
    cs = [(a, b) for a in edge for b in edge]
    cs += [(rnd.getrandbits(64), rnd.getrandbits(64)) for _ in range(500)]
    for _ in range(500):
        g = rnd.getrandbits(rnd.randint(1, 30)) or 1
        cs.append((g * rnd.getrandbits(30), g * rnd.getrandbits(30)))
    return cs
def reference(a, b): return math.gcd(a, b)
