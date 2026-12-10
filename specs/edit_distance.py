ENGLISH = "Levenshtein edit distance between two byte strings: the minimum number of single-byte insertions, deletions and substitutions that turn the first string into the second. Both strings have at most 64 bytes and may be empty. Use dynamic programming; a table or two rows can live on the stack."
SIGNATURE = "x0 = pointer to string A, x1 = length of A, x2 = pointer to string B, x3 = length of B. Each element is ONE byte. Both are read-only. Return the distance in x0."
KIND = "array2"
ELEM = 1
MAX_INSNS = 2_000_000
def cases(rnd):
    cs = [([], []), ([], [97]), ([97], []), ([97], [97]), ([97], [98])]
    for a, b in [("kitten", "sitting"), ("flaw", "lawn"), ("intention", "execution"), ("abc", "abc"), ("abc", "cba"), ("a" * 64, "b" * 64), ("a" * 64, ""), ("", "b" * 64)]:
        cs.append(([ord(c) for c in a], [ord(c) for c in b]))
    for _ in range(300):
        alpha = rnd.choice([2, 4, 26, 256])
        n, m = rnd.randint(0, 64), rnd.randint(0, 64)
        cs.append(([rnd.randrange(alpha) for _ in range(n)], [rnd.randrange(alpha) for _ in range(m)]))
    return cs
def reference(a, b):
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i]
        for j in range(1, len(b) + 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1])))
        prev = cur
    return prev[-1]
