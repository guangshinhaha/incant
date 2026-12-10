ENGLISH = "Parse an unsigned decimal number from ASCII text. The text is a byte string. Return its value. Return 0xFFFFFFFFFFFFFFFF if the text is empty, contains any character other than '0'-'9', or the value is larger than 2^64 - 2 (so it does not fit). Leading zeros are allowed and ignored."
SIGNATURE = "x0 = pointer to the first byte, x1 = number of bytes (may be 0). Each element is ONE byte. Return the value (or all ones) in x0."
KIND = "array"
ELEM = 1
MAX_INSNS = 100000
MASK = (1 << 64) - 1
def cases(rnd):
    cs = [([],)]
    for t in ["0", "7", "00", "007", "123", "18446744073709551614", "18446744073709551615", "18446744073709551616",
              "99999999999999999999", "1844674407370955161", "18446744073709551610", "1a", "a1", " 1", "1 ", "-1", "+1", "12.5", "0000000000000000000000001"]:
        cs.append(([ord(c) for c in t],))
    for _ in range(400):
        n = rnd.randint(1, 22)
        cs.append(([ord(rnd.choice("0123456789")) for _ in range(n)],))
    for _ in range(100):
        n = rnd.randint(1, 12); t = [ord(rnd.choice("0123456789")) for _ in range(n)]
        t[rnd.randrange(n)] = rnd.choice([47, 58, 32, 65, 0, 255, 45])  # chars just outside '0'-'9' and others
        cs.append((t,))
    return cs
def reference(xs):
    if not xs or any(not (48 <= c <= 57) for c in xs): return MASK
    v = int("".join(chr(c) for c in xs))
    return v if v <= MASK - 1 else MASK
