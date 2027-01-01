#!/usr/bin/env python3
"""Compare fictional package declarations and byte receipts; no FreeBSD database."""
from hashlib import sha256
from dataclasses import dataclass

@dataclass(frozen=True)
class Receipt:
    root: str
    path: str
    data: bytes | None
    status: str

def sha(data):
    return sha256(data).hexdigest()

def classify(root, path, expected, receipts):
    matches = [r for r in receipts if (r.root, r.path) == (root, path)]
    if len(matches) != 1:
        return "ambiguous-receipts" if matches else "not-acquired"
    r = matches[0]
    if r.status != "read":
        return r.status
    if r.data is None:
        return "receipt-invalid"
    if expected is None:
        return "no-reference-digest"
    return "matches-reference" if sha(r.data) == expected else "differs-from-reference"

def main():
    path = "/fictional/pkg/manual.txt"
    root = "lab-root-A"
    plain = b"classroom file\n"
    expected = sha(plain)
    good = Receipt(root, path, plain, "read")
    cases = [
      ("match", expected, [good], "matches-reference"),
      ("difference", expected, [Receipt(root, path, b"other classroom bytes\n", "read")], "differs-from-reference"),
      ("missing observation", expected, [], "not-acquired"),
      ("reported missing", expected, [Receipt(root, path, None, "reported-missing")], "reported-missing"),
      ("denied", expected, [Receipt(root, path, None, "denied")], "denied"),
      ("different root same path", expected, [Receipt("lab-root-B", path, plain, "read")], "not-acquired"),
      ("duplicate receipts", expected, [good, good], "ambiguous-receipts"),
      ("no reference digest", None, [good], "no-reference-digest"),
      ("invalid read receipt", expected, [Receipt(root, path, None, "read")], "receipt-invalid"),
    ]
    for label, digest, receipts, result in cases:
        actual=classify(root, path, digest, receipts)
        assert actual == result, (label, actual)
        print(f"PASS {label}: {actual}")
    print(f"{len(cases)} known-answer checks; synthetic declarations and offline bytes only")
if __name__ == "__main__":
    main()
