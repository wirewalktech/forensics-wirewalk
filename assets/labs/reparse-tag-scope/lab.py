"""Closed evidence worksheet using synthetic tags, not a Windows collector."""
M = 1 << 31
N = 1 << 29
D = 1 << 28

def classify(tag, attribute, reparse_blob_available, body_available):
    if not attribute:
        return "attribute-absent", (), bool(body_available)
    if tag is None:
        return "tag-missing", (), bool(body_available)
    if type(tag) is not int or not 0 <= tag < (1 << 32):
        return "tag-invalid", (), bool(body_available)
    flags = tuple(s for mask,s in [(M,"microsoft"),(N,"name-surrogate"),(D,"directory")] if tag & mask)
    # According to the cited Microsoft overview, D and N are incompatible.
    if tag & N and tag & D:
        return "flag-conflict", flags, bool(body_available)
    return ("tag-and-blob" if reparse_blob_available else "tag-only",
            flags, bool(body_available))

def check(label, got, expected):
    assert got == expected, (label,got,expected)
    print(f"PASS {label}: {got}")

# All invented bit-patterns below are classroom values; no real assignments.
check("attribute absent", classify(M|N|7,False,True,True), ("attribute-absent",(),True))
check("missing tag", classify(None,True,False,False), ("tag-missing",(),False))
check("signed value rejected", classify(-1,True,False,False), ("tag-invalid",(),False))
check("overflow rejected", classify(1<<32,True,False,False), ("tag-invalid",(),False))
check("Microsoft flag", classify(M|7,True,False,False), ("tag-only",("microsoft",),False))
check("surrogate not content", classify(M|N|7,True,True,False), ("tag-and-blob",("microsoft","name-surrogate"),False))
check("directory flag", classify(M|D|9,True,True,False), ("tag-and-blob",("microsoft","directory"),False))
check("flag conflict", classify(M|N|D|3,True,True,True), ("flag-conflict",("microsoft","name-surrogate","directory"),True))
check("body separate", classify(M|N|7,True,True,True), ("tag-and-blob",("microsoft","name-surrogate"),True))
check("application type still unknown", classify(0x1234,True,True,False), ("tag-and-blob",(),False))
print("10 known-answer checks; no Windows I/O, path traversal or tag assignment")
