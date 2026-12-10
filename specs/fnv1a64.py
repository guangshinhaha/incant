ENGLISH = "FNV-1a 64-bit hash of a byte string. Start with h = 0xcbf29ce484222325. For each byte b in order: h = h XOR b, then h = h * 0x100000001b3 (mod 2^64). Return h. The empty string hashes to 0xcbf29ce484222325."
SIGNATURE = "x0 = pointer to the first byte, x1 = number of bytes (may be 0). Each element is ONE byte. Return the hash in x0."
KIND = "array"
ELEM = 1
MAX_INSNS = 200000
MASK = (1 << 64) - 1
def cases(rnd):
    cs = [([],), ([97],), ([0],), ([255],), ([ord(c) for c in "hello"],), ([ord(c) for c in "foobar"],)]
    return cs + [([rnd.getrandbits(8) for _ in range(rnd.randint(0, 100))],) for _ in range(500)]
def reference(xs):
    h = 0xcbf29ce484222325
    for b in xs: h = ((h ^ b) * 0x100000001b3) & MASK
    return h
