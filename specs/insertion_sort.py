ENGLISH = "Sort an array of unsigned 64-bit integers into ascending order, in place. Duplicates are allowed. Do not touch memory outside the array."
SIGNATURE = "x0 = pointer to the first element, x1 = number of elements (may be 0). The sorted array must be left in place. The return value is ignored."
KIND = "array_inplace"
MAX_INSNS = 2_000_000
MASK = (1 << 64) - 1
def cases(rnd):
    cs = [([],), ([5],), ([2, 1],), ([MASK, 0],), ([3, 3, 3],), ([1, 2, 3, 4],), ([4, 3, 2, 1],), ([1 << 63, 1, MASK, 0],)]
    for _ in range(600):
        cs.append(([rnd.getrandbits(rnd.choice([3, 8, 64])) for _ in range(rnd.randint(0, 40))],))
    return cs
def reference(xs): return sorted(xs)
