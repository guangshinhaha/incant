ENGLISH = "N-Queens: count the number of ways to place n queens on an n-by-n chessboard so that no two attack each other (no shared row, column or diagonal). n is between 1 and 8. Known answers: 1, 0, 0, 2, 10, 4, 40, 92."
SIGNATURE = "x0 = n. Return the number of solutions in x0."
KIND = "scalar"
MAX_INSNS = 30_000_000
def cases(rnd): return [(n,) for n in range(1, 9)]
def reference(n): return [1, 0, 0, 2, 10, 4, 40, 92][n - 1]
