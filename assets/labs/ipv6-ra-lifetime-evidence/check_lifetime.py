#!/usr/bin/env python3
"""Known-answer arithmetic on invented, already-decoded metadata only."""
import json
import platform
from pathlib import Path

INFINITE_PREFIX = (1 << 32) - 1


def classify(case):
    field = case["field"]
    value = case.get("seconds")
    limit = {"router": (1 << 16) - 1, "prefix": INFINITE_PREFIX}[field]
    if value is None:
        return "unknown-field"
    if type(value) is not int or not 0 <= value <= limit:
        return "invalid-field"
    if value == 0:
        return "zero-advertised-interval"
    if field == "prefix" and value == INFINITE_PREFIX:
        return "no-finite-advertised-deadline"
    lower = case.get("send_lower")
    upper = case.get("send_upper")
    query = case.get("query")
    if None in (lower, upper, query):
        return "unknown-time"
    if any(type(x) is not int for x in (lower, upper, query)) or lower > upper:
        return "invalid-time"
    start = lower + value
    end = upper + value
    if query < start:
        relation = "before-all"
    elif query >= end:
        relation = "at-or-after-all"
    else:
        relation = "order-unresolved"
    return f"{start}..{end}:{relation}"


def prefix_order(case):
    preferred, valid = case.get("preferred"), case.get("valid")
    if preferred is None or valid is None:
        return "pair-unresolved"
    if any(type(v) is not int or not 0 <= v <= INFINITE_PREFIX
           for v in (preferred, valid)):
        return "invalid-pair-field"
    return "preferred-exceeds-valid" if preferred > valid else "pair-order-consistent"


def main():
    data = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
    cases = data["cases"]
    if len({case["id"] for case in cases}) != len(cases):
        raise SystemExit("duplicate fixture IDs")
    failed = 0
    print(f"Runtime: {platform.python_implementation()} {platform.python_version()}; "
          f"{platform.system()} {platform.machine()}")
    for case in cases:
        actual = (prefix_order(case) if case["check"] == "prefix-order"
                  else classify(case))
        passed = actual == case["expected"]
        failed += not passed
        print(f"{'PASS' if passed else 'FAIL'} {case['id']}: {actual}"
              + ("" if passed else f" (expected {case['expected']})"))
    print(f"{len(cases) - failed}/{len(cases)} known-answer metadata checks passed")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
