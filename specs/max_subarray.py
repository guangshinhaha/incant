ENGLISH = "Maximum subarray sum (Kadane). The array holds signed 64-bit integers (two's complement), each between -10^9 and 10^9, and has at least 1 element. Return the largest sum of any non-empty contiguous run of elements, as a signed 64-bit value."
SIGNATURE = "x0 = pointer to the first element, x1 = number of elements (at least 1). Return the sum in x0 (two's complement)."
KIND = "array"
MAX_INSNS = 100000
MASK = (1 << 64) - 1
def cases(rnd):
    cs = [([-5 & MASK],), ([7],), ([x & MASK for x in (-3, -1, -2)],), ([1, 2, 3],), ([x & MASK for x in (-2, 1, -3, 4, -1, 2, 1, -5, 4)],)]
    for _ in range(500):
        lim = rnd.choice([5, 1000, 10**9])
        cs.append(([rnd.randint(-lim, lim) & MASK for _ in range(rnd.randint(1, 60))],))
    return cs
def reference(xs):
    s = [x - (1 << 64) if x >> 63 else x for x in xs]
    best = cur = s[0]
    for v in s[1:]:
        cur = max(v, cur + v); best = max(best, cur)
    return best & MASK
