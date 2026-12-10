ENGLISH = "Return 1 if n is a prime number, otherwise 0. n is an unsigned integer below 2^32. 0 and 1 are not prime."
SIGNATURE = "x0 = n. Return 1 or 0 in x0."
KIND = "scalar"
MAX_INSNS = 5_000_000
def _p(n):
    if n < 2: return 0
    i = 2
    while i * i <= n:
        if n % i == 0: return 0
        i += 1
    return 1
def cases(rnd):
    cs = [(n,) for n in range(0, 300)]
    cs += [(2**31 - 1,), (4294967291,), (4294967295,), (65537,), (65521 * 65521,), (46337 * 46337,), (999983,), (1000001,)]
    cs += [(rnd.randrange(300, 2**20),) for _ in range(150)]
    return cs
def reference(n): return _p(n)
