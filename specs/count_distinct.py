ENGLISH = "Count how many distinct values are in an array of unsigned 64-bit integers. The array has at most 1000 elements, may be empty, and any value is possible, including 0 and 0xFFFFFFFFFFFFFFFF. The input array is read-only, so use your own scratch memory on the stack (for example a hash table) to track values already seen."
SIGNATURE = "x0 = pointer to the first element, x1 = number of elements (0 to 1000). Each element is 8 bytes. Return the count in x0. You have at least 64 KB of stack below sp."
KIND = "array"
MAX_INSNS = 5_000_000
MASK = (1 << 64) - 1
def cases(rnd):
    cs = [([],), ([0],), ([MASK],), ([0, 0, 0],), ([0, MASK, 0, MASK],), ([5, 5, 5, 5],), ([1, 2, 3, 4],)]
    cs.append(([i * 2048 for i in range(1000)],))            # same low bits: collision stress
    cs.append(([i << 32 for i in range(1000)],))             # same low 32 bits
    cs.append((list(range(1000)),))
    for _ in range(300):
        pool = [rnd.getrandbits(64) for _ in range(rnd.randint(1, 50))] + [0, MASK]
        cs.append(([rnd.choice(pool) for _ in range(rnd.randint(0, 200))],))
    return cs
def reference(xs): return len(set(xs))
