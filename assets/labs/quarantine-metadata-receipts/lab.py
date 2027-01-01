#!/usr/bin/env python3
"""Review synthetic acquisition receipts, not live quarantine or xattr APIs."""
from hashlib import sha256
from dataclasses import dataclass

@dataclass(frozen=True)
class Receipt:
    data: bytes | None
    state: str

def digest(data):
    return sha256(data).hexdigest()

def relation(a, b):
    if a.state == b.state == "read-complete":
        if a.data is None or b.data is None:
            return "invalid-receipt"
        return "equal-scope-bytes" if digest(a.data) == digest(b.data) else "different-scope-bytes"
    if a.state == b.state == "absent-observed":
        return "both-reported-absent"
    if (a.state, b.state) in (("read-complete", "absent-observed"), ("absent-observed", "read-complete")):
        return "recorded-presence-difference"
    return "not-comparable"

def main():
    original = Receipt(b"inert classroom data", "read-complete")
    identical = Receipt(b"inert classroom data", "read-complete")
    attr_a = Receipt(b"opaque-fixture-A", "read-complete")
    attr_b = Receipt(b"opaque-fixture-B", "read-complete")
    absent = Receipt(None, "absent-observed")
    cases = [
      ("ordinary bytes", original, identical, "equal-scope-bytes"),
      ("attribute bytes different", attr_a, attr_b, "different-scope-bytes"),
      ("present empty value", Receipt(b"", "read-complete"), Receipt(b"", "read-complete"), "equal-scope-bytes"),
      ("empty versus absent", Receipt(b"", "read-complete"), absent, "recorded-presence-difference"),
      ("denied versus absent", Receipt(None, "denied"), absent, "not-comparable"),
      ("never requested versus absent", Receipt(None, "not-requested"), absent, "not-comparable"),
      ("both absent observations", absent, absent, "both-reported-absent"),
      ("partial versus complete", Receipt(b"opaque", "partial"), attr_a, "not-comparable"),
      ("no value for complete receipt", Receipt(None, "read-complete"), attr_a, "invalid-receipt"),
    ]
    for label, a, b, expected in cases:
        actual = relation(a,b)
        assert actual == expected, (label, actual)
        print(f"PASS {label}: {actual}")
    print(f"{len(cases)} known-answer checks; fictional receipts; no macOS or xattr calls")
if __name__ == "__main__":
    main()
