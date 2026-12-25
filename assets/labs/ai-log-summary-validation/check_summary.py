#!/usr/bin/env python3
"""Fixed synthetic records and authored candidate claims, not a model run."""
from collections import Counter
import json
import sys

ROWS = [
    {"id": "e1", "kind": "auth_denied"},
    {"id": "e2", "kind": "auth_denied"},
    {"id": "e3", "kind": "auth_allowed"},
    {"id": "e4", "kind": "service_error"},
    {"id": "e5", "kind": "service_error"},
    {"id": "e6", "kind": "service_ok"},
]
CANDIDATES = [
    ("C1", "all", 6, ["e1","e2","e3","e4","e5","e6"]),
    ("C2", "auth_denied", 2, ["e1"]),
    ("C3", "service_error", 3, ["e4","e5"]),
    ("C4", "auth_allowed", 1, ["e99"]),
    ("C5", "auth_caused_service_error", 1, ["e1","e4"]),
    ("C6", "service_error", 2, ["e4","e5"]),
]
EXPECTED = ["PASS", "INCOMPLETE_REFERENCES", "WRONG_COUNT",
            "UNKNOWN_REFERENCE", "UNSUPPORTED_PREDICATE", "PASS"]

def evaluate(predicate, count, refs):
    known = {r["id"] for r in ROWS}
    allowed = {"all", "auth_denied", "auth_allowed", "service_error", "service_ok"}
    if predicate not in allowed:
        return "UNSUPPORTED_PREDICATE"
    if type(count) is not int or count < 0:
        return "INVALID_COUNT"
    if len(set(refs)) != len(refs):
        return "DUPLICATE_REFERENCE"
    if not set(refs) <= known:
        return "UNKNOWN_REFERENCE"
    matches = {r["id"] for r in ROWS if predicate == "all" or r["kind"] == predicate}
    if count != len(matches):
        return "WRONG_COUNT"
    if set(refs) != matches:
        return "INCOMPLETE_REFERENCES"
    return "PASS"

def main():
    print("Python", sys.version.split()[0])
    print("source records (synthetic):")
    for row in ROWS:
        print(json.dumps(row, sort_keys=True))
    print("source-kind totals:", json.dumps(Counter(r["kind"] for r in ROWS), sort_keys=True))
    results = []
    for name, predicate, count, refs in CANDIDATES:
        result = evaluate(predicate, count, refs)
        results.append(result)
        print(f"{name}: {result}")
    if results != EXPECTED:
        raise SystemExit("unexpected classifications")
    print("All 6 known-answer classifications matched.")

if __name__ == "__main__":
    main()
