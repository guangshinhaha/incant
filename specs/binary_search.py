ENGLISH = "Binary search. The array holds distinct unsigned 64-bit integers sorted in ascending order. Return the index of target in the array, or 0xFFFFFFFFFFFFFFFF if it is not present."
SIGNATURE = "x0 = pointer to the first element, x1 = number of elements (may be 0), x2 = target. Return the index (or all ones) in x0."
KIND = "array"
MAX_INSNS = 100000
MASK = (1 << 64) - 1
def cases(rnd):
    cs = []
    for _ in range(600):
        n = rnd.randint(0, 50)
        xs = sorted(set(rnd.getrandbits(rnd.choice([8, 16, 64])) for _ in range(n)))
        pool = xs + [0, 1, MASK, 1 << 63] + [rnd.getrandbits(16) for _ in range(3)]
        for t in rnd.sample(pool, min(len(pool), 6)): cs.append((xs, t))
    return cs
def reference(xs, t): return xs.index(t) if t in xs else MASK
