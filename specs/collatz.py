ENGLISH = "Collatz steps: starting from n (n >= 1), repeat: if n is even halve it, otherwise replace it with 3n+1. Return how many steps it takes to reach 1 (collatz(1) = 0). n is below 2,000,000."
SIGNATURE = "x0 = n. Return the number of steps in x0."
KIND = "scalar"
MAX_INSNS = 2_000_000
def cases(rnd):
    return [(n,) for n in range(1, 400)] + [(837799,), (1000000,), (1999999,), (626331,)] + [(rnd.randrange(1, 2_000_000),) for _ in range(200)]
def reference(n):
    s = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        s += 1
    return s
