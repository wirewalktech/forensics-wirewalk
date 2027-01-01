"""Toy integrity-tree lesson, not a dm-verity on-disk format implementation."""
import hashlib
from sys import version_info

BASE = (b"lesson:block A", b"lesson:block B", b"lesson:block C", b"outside scope")
SALT = b"fixed classroom salt"

# Real SHA-256 of toy domain-separated nodes, unlike dm-verity storage layout.
def leaf(block):
    return hashlib.sha256(b"L" + SALT + block).digest()

def root(blocks, covered_count):
    if covered_count < 1 or covered_count > len(blocks):
        raise ValueError("invalid coverage")
    return hashlib.sha256(b"R" + SALT + b"".join(
        leaf(block) for block in blocks[:covered_count]
    )).digest()

def classify(blocks, covered_count, supplied, trusted):
    calculated = root(blocks, covered_count)
    if calculated != supplied:
        return "mismatch"
    if supplied != trusted:
        return "consistent_but_untrusted_root"
    return "matched_trusted_covered_scope"

if __name__ == "__main__":
    trusted = root(BASE, 3)
    changed_inside = (BASE[0], b"lesson:changed B", BASE[2], BASE[3])
    changed_outside = BASE[:3] + (b"changed outside scope",)
    changed_order = (BASE[1], BASE[0], BASE[2], BASE[3])
    cases = [
        ("stable scope", BASE, 3, trusted, "matched_trusted_covered_scope"),
        ("covered edit", changed_inside, 3, trusted, "mismatch"),
        ("outside edit", changed_outside, 3, trusted, "matched_trusted_covered_scope"),
        ("changed order", changed_order, 3, trusted, "mismatch"),
        ("untrusted baseline", changed_inside, 3, root(changed_inside, 3), "consistent_but_untrusted_root"),
        ("different covered count", BASE, 2, trusted, "mismatch"),
        ("new covered count/root", BASE, 4, root(BASE, 4), "consistent_but_untrusted_root"),
    ]
    print(f"Python {version_info.major}.{version_info.minor}.{version_info.micro}")
    for name, blocks, scope, supplied, expected in cases:
        actual = classify(blocks, scope, supplied, trusted)
        assert actual == expected, name
        print(f"{name}: {actual}")
    try:
        root(BASE, 5)
    except ValueError:
        print("bounds: invalid coverage rejected")
    else:
        raise AssertionError("invalid coverage accepted")
    print(f"PASS {len(cases)+1}/{len(cases)+1} toy integrity assertions")
