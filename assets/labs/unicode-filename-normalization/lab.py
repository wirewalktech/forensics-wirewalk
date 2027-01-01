"""Closed synthetic evidence-label comparison. No filesystem enumeration."""
import hashlib
import json
import sys
import unicodedata as ud
from collections import defaultdict

# Literal invented exhibit labels. These are not paths to be opened.
labels = (
    ("E01", "Caf\u00e9.txt"),
    ("E02", "Cafe\u0301.txt"),
    ("E03", "record\u2460.txt"),
    ("E04", "record1.txt"),
    ("E05", "Photo.txt"),
    ("E06", "photo.txt"),
    ("E07", "other.txt"),
    ("E08", "other.txt"),
)

def sha(value):
    return hashlib.sha256(value.encode("utf-8", errors="strict")).hexdigest()

def groups(key):
    collisions = defaultdict(list)
    for exhibit, label in labels:
        collisions[key(label)].append(exhibit)
    return sorted(tuple(ids) for ids in collisions.values() if len(ids) > 1)

def check(name, observed, expected):
    if observed != expected:
        raise AssertionError(f"{name}: {observed!r} != {expected!r}")
    print(f"PASS {name}: {json.dumps(observed, ensure_ascii=True)}")

def main():
    print(f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}; UCD {ud.unidata_version}")
    before = tuple((i, sha(s)) for i, s in labels)
    for exhibit, label in labels:
        print(f"{exhibit} {json.dumps(label, ensure_ascii=True)} utf8={label.encode('utf-8').hex()} sha256={sha(label)}")
    a, b = labels[0][1], labels[1][1]
    c, d = labels[2][1], labels[3][1]
    check("distinct UTF-8 hashes for canonical equivalents", sha(a) != sha(b), True)
    check("NFC equates composed/decomposed", ud.normalize("NFC", a) == ud.normalize("NFC", b), True)
    check("NFD equates composed/decomposed", ud.normalize("NFD", a) == ud.normalize("NFD", b), True)
    check("NFC retains compatibility distinction", ud.normalize("NFC", c) != ud.normalize("NFC", d), True)
    check("NFKC removes chosen compatibility distinction", ud.normalize("NFKC", c) == ud.normalize("NFKC", d), True)
    check("raw name groups", groups(lambda s: s), [("E07", "E08")])
    check("NFC groups", groups(lambda s: ud.normalize("NFC", s)), [("E01", "E02"), ("E07", "E08")])
    check("NFKC groups", groups(lambda s: ud.normalize("NFKC", s)), [("E01", "E02"), ("E03", "E04"), ("E07", "E08")])
    check("NFC plus casefold groups", groups(lambda s: ud.normalize("NFC", s).casefold()), [("E01", "E02"), ("E05", "E06"), ("E07", "E08")])
    check("original representation hashes unchanged", tuple((i, sha(s)) for i,s in labels) == before, True)
    print("10 known-answer checks complete; 8 distinct exhibit IDs retained")

if __name__ == "__main__":
    main()
