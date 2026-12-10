ENGLISH = "Remove consecutive duplicates from a sorted array of unsigned 64-bit integers, in place. The array is sorted ascending and may contain repeats. After the call the first k elements must be the distinct values in ascending order, where k is the number of distinct values; return k. Elements after position k can be anything. Do not touch memory outside the array."
SIGNATURE = "x0 = pointer to the first element, x1 = number of elements (may be 0). Each element is 8 bytes. Return k in x0."
KIND = "array_inplace_len"
MAX_INSNS = 400000
MASK = (1 << 64) - 1
def cases(rnd):
    cs = [([],), ([5],), ([5, 5],), ([1, 1, 2, 2, 3, 3],), ([0, 0, 0, 0],), ([0, MASK, MASK],), ([1, 2, 3],)]
    for _ in range(500):
        xs = sorted(rnd.getrandbits(rnd.choice([2, 4, 64])) for _ in range(rnd.randint(0, 40)))
        cs.append((xs,))
    return cs
def reference(xs):
    d = sorted(set(xs)); return (len(d), d)
