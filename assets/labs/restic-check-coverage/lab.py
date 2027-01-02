"""Closed pack-coverage receipts, not a restic implementation or parser."""
import platform

EXPECTED = frozenset({"p1","p2","p3","p4","p5"})
def classify(receipts):
    seen = set()
    structure_ok = False
    for r in receipts:
        if r["repo"] != "class-repo" or r["view"] != "v1":
            return "scope mismatch"
        if r["status"] != "passed":
            return "failed or incomplete check"
        structure_ok |= r["structure"]
        # IDs are fictional independent normalized read receipts. In real work,
        # the existence of such a detailed inventory has to be established.
        if r["mode"] == "structural" and r["packs"]:
            return "contradictory mode and pack receipts"
        if not set(r["packs"]) <= EXPECTED:
            return "inventory mismatch"
        if r["mode"] == "full" and set(r["packs"]) != EXPECTED:
            return "contradictory full-read receipt"
        if r["mode"] not in {"structural","full","specified part","random subset"}:
            return "mode unresolved"
        seen.update(r["packs"])
    if not structure_ok:
        return "structural result unresolved"
    if seen == EXPECTED:
        return "bounded complete pack-read coverage, restore untested"
    if seen:
        return f"bounded partial pack-read coverage ({len(seen)}/5)"
    return "structural only"

BASE = dict(repo="class-repo",view="v1",status="passed",structure=True,
            mode="structural",packs=())
def rc(**kw):
    return BASE | kw

a = rc(mode="specified part", packs=("p1","p2"))
b = rc(mode="specified part", packs=("p3","p4"))
c = rc(mode="specified part", packs=("p5",))
r = rc(mode="random subset", packs=("p1","p2"))
CASES = [
    ("structural only", [BASE], "structural only"),
    ("one identified part", [a], "bounded partial pack-read coverage (2/5)"),
    ("two identified parts", [a,b], "bounded partial pack-read coverage (4/5)"),
    ("all identified parts", [a,b,c], "bounded complete pack-read coverage, restore untested"),
    ("repeated random subset", [r,r,r], "bounded partial pack-read coverage (2/5)"),
    ("whole read", [rc(mode="full",packs=tuple(sorted(EXPECTED)))], "bounded complete pack-read coverage, restore untested"),
    ("short full receipt", [rc(mode="full",packs=("p1",))], "contradictory full-read receipt"),
    ("changed view", [a, b | {"view":"v2"}], "scope mismatch"),
    ("other repository", [a, b | {"repo":"other"}], "scope mismatch"),
    ("failed part", [a, b | {"status":"failed"}], "failed or incomplete check"),
    ("unknown pack", [a, c | {"packs":("p6",)}], "inventory mismatch"),
    ("structural mode with claimed pack reads", [rc(packs=("p1",))], "contradictory mode and pack receipts"),
    ("absent structural result", [r | {"structure":False}], "structural result unresolved"),
]
print(f"CPython {platform.python_version()}; fixed fictional coverage receipts")
for label, receipts, expected in CASES:
    result = classify(receipts)
    assert result == expected, (label,result,expected)
    print(f"PASS {label}: {result}")
print(f"PASS {len(CASES)}/{len(CASES)} known answers")
