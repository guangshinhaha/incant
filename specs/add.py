ENGLISH = "Return the sum of two unsigned 64-bit integers. Wrap around on overflow."
SIGNATURE = "x0 = a, x1 = b. Return the result in x0."
KIND = "scalar"
MAX_INSNS = 1000
MASK = (1 << 64) - 1
def cases(rnd):
    edge = [0, 1, 2, MASK, MASK - 1, 1 << 63, (1 << 63) - 1]
    return [(a, b) for a in edge for b in edge] + [(rnd.getrandbits(64), rnd.getrandbits(64)) for _ in range(3000)]
def reference(a, b): return (a + b) & MASK
