ENGLISH = "Evaluate a reverse-Polish (postfix) expression given as a byte string. Tokens: a single digit '0'-'9' pushes that number; '+', '-' and '*' pop two numbers b (top) then a, and push a+b, a-b or a*b (64-bit two's complement wraparound); a space is ignored. Any other character, popping from an empty stack, or finishing with anything other than exactly one number on the stack makes the expression invalid. Return the final number, or 0x8000000000000000 if the expression is invalid. (A valid result is never 0x8000000000000000.) The stack can get up to 100 deep."
SIGNATURE = "x0 = pointer to the first byte, x1 = number of bytes (may be 0). Each element is ONE byte. Return the result in x0 (two's complement) or 0x8000000000000000."
KIND = "array"
ELEM = 1
MAX_INSNS = 500000
BAD = 1 << 63
MASK = (1 << 64) - 1
def cases(rnd):
    txt = ["", "3", "34+", "34-", "34*", "3 4 +", "12+3*", "99*9*", "+", "3+", "34", "34+5", "3a", "3 4 + 5 *", "01-", "0 1 -", "9 9 9 9 + + +", "2 3 4 * -", "5 1 2 + 4 * + 3 -"]
    txt += ["1" * 100 + "+" * 99, "1" * 101, "1" * 100]
    def gen(n):
        out, depth = [], 0
        for _ in range(n):
            if depth >= 2 and rnd.random() < 0.5:
                out.append(rnd.choice("+-*")); depth -= 1
            else:
                out.append(str(rnd.randint(0, 9))); depth += 1
        out += [rnd.choice("+-*")] * (depth - 1)
        return "".join(out)
    for _ in range(300):
        t = gen(rnd.randint(1, 25))
        if rnd.random() < 0.3: t = " ".join(t)
        txt.append(t)
    for _ in range(150):
        t = list(gen(rnd.randint(1, 15))); k = rnd.randrange(len(t))
        t[k] = rnd.choice(["x", "/", "(", " ", "+", "9", "-"]); txt.append("".join(t))
    return [([ord(c) for c in t],) for t in txt]
def reference(xs):
    st = []
    for c in xs:
        c = chr(c)
        if c.isdigit() and "0" <= c <= "9": st.append(int(c))
        elif c == " ": pass
        elif c in "+-*":
            if len(st) < 2: return BAD
            b = st.pop(); a = st.pop()
            st.append((a + b if c == "+" else a - b if c == "-" else a * b) & MASK)
        else: return BAD
    return st[0] & MASK if len(st) == 1 else BAD
