#!/usr/bin/env python3
"""Known-answer cases for synthetic normalized IPv4 lease review, not a DHCP parser."""
import hashlib
import json
from pathlib import Path

FIXTURE = Path(__file__).with_name("lease-cases.json")

def evaluate(case):
    if not case["scope"] or not case["address_context_known"]:
        return "SCOPE_UNRESOLVED", []
    if case["source_kind"] != "historical":
        return "SNAPSHOT_ONLY", []
    # All times are labelled integer seconds in the same synthetic clock.
    # Inclusive event uncertainty window, half-open lease interval.
    lo, hi = case["event_min"], case["event_max"]
    assert type(lo) is int and type(hi) is int and lo <= hi
    hits = []
    for row in case["rows"]:
        if row["scope"] != case["scope"] or row["ip"] != case["ip"]:
            continue
        if row["kind"] != "binding":
            continue
        start, end = row["start"], row["end"]
        assert type(start) is int and type(end) is int and start < end
        if start <= hi and lo < end:
            hits.append(row)
    clients = sorted({row["client"] for row in hits if row["client"]})
    if any(not row["client"] for row in hits):
        return "IDENTIFIER_INCOMPLETE", clients
    if len(clients) > 1:
        return "MULTIPLE_CANDIDATES", clients
    if hits:
        if not any(row["start"] <= lo and hi < row["end"] for row in hits):
            return "TIME_BOUNDARY_UNCERTAIN", clients
        if not case["coverage_reviewed"]:
            return "MATCH_COVERAGE_LIMITED", clients
        return "LEASE_ROW_CONSISTENT", clients
    if not case["coverage_reviewed"]:
        return "NO_MATCH_COVERAGE_LIMITED", []
    return "NO_MATCH_IN_SUPPLIED_ROWS", []

def main():
    raw = FIXTURE.read_bytes()
    data = json.loads(raw)
    seen = set()
    for case in data["cases"]:
        assert case["id"] not in seen
        seen.add(case["id"])
        actual = evaluate(case)
        expected = (case["expected_status"], case["expected_clients"])
        assert actual == expected, (case["id"], actual, expected)
        print(f'{case["id"]}: {actual[0]} | {", ".join(actual[1]) or "-"}')
    assert FIXTURE.read_bytes() == raw
    print(f"PASS: {len(seen)}/{len(data['cases'])} known-answer cases; input SHA-256 {hashlib.sha256(raw).hexdigest()}")

if __name__ == "__main__":
    main()
