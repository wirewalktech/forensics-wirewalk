#!/usr/bin/env python3
"""Synthetic DNS observation-scope fixture: no DNS, packet or network access."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

FIXTURE = Path(__file__).with_name("scope-cases.json")

def utc(value):
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("A timestamp must carry an explicit offset")
    return parsed.astimezone(timezone.utc)

def name_token(value):
    # Limited to uncomplicated ASCII training names. Not a DNS wire parser.
    token = value.removesuffix(".").lower()
    if not re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)*\.test", token):
        raise ValueError(f"Unsupported training name {value!r}")
    return token

def review(case):
    target = case["target"]
    window = case["window"]
    rows = case["rows"]
    if target["event"] not in case["logged_events"] or not case["identity_scope_verified"]:
        return "HOLD_OBSERVATION_SCOPE", 0
    if not case["clock_scope_verified"]:
        return "HOLD_TIME_SCOPE", 0
    start, end = utc(window["start"]), utc(window["end"])
    if start >= end:
        raise ValueError("Search window must have positive duration")
    matches = [
        row for row in rows
        if row["event"] == target["event"]
        and row["resolver"] == target["resolver"]
        and row["client_label"] == target["client_label"]
        and name_token(row["name"]) == name_token(target["name"])
        and row["qtype"].upper() == target["qtype"].upper()
        and row["qclass"].upper() == target["qclass"].upper()
        and start <= utc(row["time"]) < end
    ]
    # A recorded match can coexist with incomplete coverage.
    if matches:
        return "MATCH_IN_RECORDED_ROWS", len(matches)
    if not case["coverage_verified"]:
        return "HOLD_COVERAGE", 0
    return "NO_MATCH_WITHIN_DECLARED_TEST_SCOPE", 0

def main():
    original = FIXTURE.read_bytes()
    data = json.loads(original)
    assert data["scope"] == "invented DNS log records; no real network data"
    seen = set()
    counts = {}
    for case in data["cases"]:
        label = case["case"]
        assert label not in seen
        seen.add(label)
        status, count = review(case)
        assert (status, count) == (case["expected_status"], case["expected_rows"]), label
        counts[status] = counts.get(status, 0) + 1
        print(f"{label}: {status}; rows={count}")
    assert FIXTURE.read_bytes() == original
    assert len(seen) == 14
    print("Fixture SHA-256:", hashlib.sha256(original).hexdigest())
    print(f"PASS: {len(seen)}/14 known-answer cases; "
          f"{counts['NO_MATCH_WITHIN_DECLARED_TEST_SCOPE']} bounded negative results")
    print("No resolver, client, DNS server, packet capture or ingestion pipeline tested.")

if __name__ == "__main__":
    main()
