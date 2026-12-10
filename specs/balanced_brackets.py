ENGLISH = "Balanced brackets. The text is a byte string made only of the characters ( ) [ and ]. Return 1 if every bracket is closed by the matching kind in the right order (so '([])' is balanced, '([)]' and '(' and ')(' are not), otherwise 0. The empty string is balanced. Nesting can be up to 1000 deep."
SIGNATURE = "x0 = pointer to the first byte, x1 = number of bytes (may be 0). Each element is ONE byte. Return 1 or 0 in x0."
KIND = "array"
ELEM = 1
MAX_INSNS = 400000
def _gen(rnd, n):
    out, stack = [], []
    for _ in range(n):
        if stack and rnd.random() < 0.5:
            out.append(stack.pop())
        else:
            o = rnd.choice("([")
            out.append(o); stack.append(")" if o == "(" else "]")
    out += stack[::-1]
    return "".join(out)
def cases(rnd):
    txt = ["", "()", "[]", "([])", "([)]", "(", ")", ")(", "(]", "[(])", "(()", "())", "()[]()", "((((", "))))", "[[[[]]]]"]
    txt += ["(" * 1000 + ")" * 1000, "[" * 1000 + "]" * 1000, "(" * 1000 + ")" * 999 + "]", "(" * 999]
    for _ in range(300): txt.append(_gen(rnd, rnd.randint(0, 40)))
    for _ in range(300):
        t = list(_gen(rnd, rnd.randint(1, 40)))
        if t:
            k = rnd.randrange(len(t)); t[k] = rnd.choice("()[]")
        txt.append("".join(t))
    for _ in range(100): txt.append("".join(rnd.choice("()[]") for _ in range(rnd.randint(0, 12))))
    return [([ord(c) for c in t],) for t in txt]
def reference(xs):
    st = []
    for c in xs:
        c = chr(c)
        if c in "([": st.append(c)
        else:
            if not st or st.pop() + c not in ("()", "[]"): return 0
    return 0 if st else 1
