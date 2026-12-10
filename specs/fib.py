ENGLISH = "Return the n-th Fibonacci number, with fib(0) = 0, fib(1) = 1, fib(2) = 1. n is between 0 and 90."
SIGNATURE = "x0 = n. Return fib(n) in x0."
KIND = "scalar"
MAX_INSNS = 10000
def cases(rnd): return [(n,) for n in range(0, 91)]
def reference(n):
    a, b = 0, 1
    for _ in range(n): a, b = b, a + b
    return a
