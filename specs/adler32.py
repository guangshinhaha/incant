ENGLISH = "Adler-32 checksum of a byte string. Start with a = 1 and b = 0. For each byte x in order: a = (a + x) mod 65521, then b = (b + a) mod 65521. Return (b * 65536) + a. The empty string gives 1."
SIGNATURE = "x0 = pointer to the first byte, x1 = number of bytes (may be 0). Each element is ONE byte. Return the checksum in x0."
KIND = "array"
ELEM = 1
MAX_INSNS = 400000
def cases(rnd):
    cs = [([],), ([0],), ([255] * 300,), ([ord(c) for c in "Wikipedia"],), ([255] * 5000,)]
    return cs + [([rnd.getrandbits(8) for _ in range(rnd.randint(0, 300))],) for _ in range(400)]
def reference(xs):
    a, b = 1, 0
    for x in xs:
        a = (a + x) % 65521; b = (b + a) % 65521
    return b * 65536 + a
