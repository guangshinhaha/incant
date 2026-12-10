ENGLISH = "Given an array of unsigned 64-bit integers, return their sum, wrapping around on overflow."
SIGNATURE = "x0 = pointer to the first element, x1 = number of elements (may be 0). Return the sum in x0."
KIND = "array"   # read-only array
MAX_INSNS = 100000
MASK = (1 << 64) - 1
def cases(rnd):
    edge = [0, 1, 2, MASK, MASK - 1, 1 << 63, (1 << 63) - 1]
    cs = [([],)] + [([v],) for v in edge] + [(edge[:n],) for n in range(2, 8)]
    return cs + [([rnd.getrandbits(64) for _ in range(rnd.randint(0, 200))],) for _ in range(1500)]
def reference(xs): return sum(xs) & MASK
