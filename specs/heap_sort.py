ENGLISH = "Heapsort. Sort an array of unsigned 64-bit integers into ascending order, in place, using a binary max-heap (build the heap, then repeatedly swap the maximum to the end and sift down). Duplicates are allowed. Do not touch memory outside the array."
SIGNATURE = "x0 = pointer to the first element, x1 = number of elements (may be 0). The sorted array must be left in place. The return value is ignored."
KIND = "array_inplace"
MAX_INSNS = 3_000_000
MASK = (1 << 64) - 1
def cases(rnd):
    cs = [([],), ([9],), ([2, 1],), ([1, 2],), ([MASK, 0],), ([3, 3, 3],), ([5, 4, 3, 2, 1],), ([1, 2, 3, 4, 5],), ([1 << 63, 1, MASK, 0, 1 << 63],)]
    for _ in range(500):
        cs.append(([rnd.getrandbits(rnd.choice([3, 8, 64])) for _ in range(rnd.randint(0, 60))],))
    return cs
def reference(xs): return sorted(xs)
