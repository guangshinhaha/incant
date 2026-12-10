ENGLISH = "Return how many prime numbers are strictly less than n. n is between 0 and 3000."
SIGNATURE = "x0 = n. Return the count in x0."
KIND = "scalar"
MAX_INSNS = 20_000_000
def cases(rnd): return [(n,) for n in list(range(0, 60)) + [100, 1000, 2999, 3000, 1237, 2048] + [rnd.randrange(60, 3000) for _ in range(40)]]
def reference(n):
    return sum(1 for k in range(2, n) if all(k % d for d in range(2, int(k ** 0.5) + 1)))
