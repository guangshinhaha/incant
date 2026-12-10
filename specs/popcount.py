ENGLISH = "Return the number of 1 bits in a 64-bit unsigned integer."
SIGNATURE = "x0 = x. Return the count in x0."
KIND = "scalar"
MAX_INSNS = 10000
MASK = (1 << 64) - 1
def cases(rnd):
    cs = [(0,), (1,), (MASK,), (1 << 63,), (MASK - 1,), (0x5555555555555555,), (0xAAAAAAAAAAAAAAAA,)]
    cs += [(1 << i,) for i in range(64)]
    return cs + [(rnd.getrandbits(64),) for _ in range(1500)]
def reference(x): return bin(x).count("1")
