ENGLISH = "CRC-32 (the standard one used by zip and PNG) of a byte string: start with crc = 0xFFFFFFFF; for each byte, XOR it into the low 8 bits of crc, then 8 times: if the lowest bit is 1 shift right by 1 and XOR with 0xEDB88320, otherwise just shift right by 1. At the end return crc XOR 0xFFFFFFFF (a 32-bit value). The empty string gives 0. Check value: the bytes of '123456789' give 0xCBF43926."
SIGNATURE = "x0 = pointer to the first byte, x1 = number of bytes (may be 0). Each element is ONE byte. Return the 32-bit CRC (upper 32 bits of x0 zero) in x0."
KIND = "array"
ELEM = 1
MAX_INSNS = 2_000_000
import zlib
def cases(rnd):
    cs = [([],), ([0],), ([255],), ([ord(c) for c in "123456789"],), ([ord(c) for c in "The quick brown fox jumps over the lazy dog"],)]
    return cs + [([rnd.getrandbits(8) for _ in range(rnd.randint(0, 120))],) for _ in range(400)]
def reference(xs): return zlib.crc32(bytes(xs)) & 0xFFFFFFFF
