#!/usr/bin/env python3
"""Known-answer training fixture. Does not parse native AWS logs or access AWS."""
from copy import deepcopy
import platform
import sys

# Intentionally local evidence-review question, with RFC 5737 documentation IPs.
QUERY = ("training-eni-A", "192.0.2.10", "198.51.100.20", 6, 443, "ACCEPT")
START, END = 1000, 1060  # fictional normalized time window, not AWS timestamps

def review(case):
    if not case["supported_traffic"]:
        return "outside_documented_scope"
    if case["expected_interface"] != QUERY[0] or case["field_basis"] != "interface":
        return "unresolved_observation_point"
    if case["filter"] not in ("ALL", "ACCEPT"):
        return "action_outside_filter"

    rows = [row for row in case["rows"] if row["interface"] == QUERY[0]]
    # Normalized rows intentionally use integer interval bounds supplied by
    # fixture author, not reconstructed native flow start/end windows.
    if any(row["start"] > row["end"] for row in rows):
        return "invalid_interval"
    relevant = [r for r in rows if r["start"] <= END and r["end"] >= START]
    incomplete = (
        not case["scope_reviewed"]
        or not case["export_complete"]
        or not relevant
        or any(r["status"] not in ("OK", "NODATA") for r in relevant)
    )
    matched = False
    for r in relevant:
        if r["status"] != "OK":
            continue
        key = (r["interface"], r.get("src"), r.get("dst"),
               r.get("protocol"), r.get("dport"), r.get("action"))
        if None in key or "-" in key:
            incomplete = True
        elif key == QUERY:
            # A positive is only an observation in the supplied training rows.
            matched = True
    if matched:
        return "match_in_rows_scope_unresolved" if incomplete else "match_in_rows"
    if incomplete:
        return "absence_unresolved"
    if all(r["status"] == "NODATA" for r in relevant):
        return "reported_nodata"
    return "no_match_in_supplied_rows"

def fixture_cases():
    base = {
        "supported_traffic": True, "scope_reviewed": True,
        "export_complete": True, "expected_interface": QUERY[0],
        "filter": "ALL", "field_basis": "interface",
        "rows": [{"interface": QUERY[0], "start": START, "end": END,
                  "status": "OK", "src": QUERY[1], "dst": QUERY[2],
                  "protocol": QUERY[3], "dport": QUERY[4], "action": QUERY[5]}]
    }

    def changed(**updates):
        c = deepcopy(base)
        c.update(updates)
        return c

    def row(**updates):
        r = deepcopy(base["rows"][0])
        r.update(updates)
        if r["status"] != "OK":
            for k in ("src", "dst", "protocol", "dport", "action"):
                r.pop(k, None)
        return r

    return [
        ("matching_row", base, "match_in_rows"),
        ("rejected_row", changed(rows=[row(action="REJECT")]), "no_match_in_supplied_rows"),
        ("other_port", changed(rows=[row(dport=8443)]), "no_match_in_supplied_rows"),
        ("only_reject_subscription", changed(filter="REJECT"), "action_outside_filter"),
        ("wrong_interface", changed(expected_interface="training-eni-B"), "unresolved_observation_point"),
        ("unverified_address_basis", changed(field_basis="unknown"), "unresolved_observation_point"),
        ("traffic_excluded", changed(supported_traffic=False), "outside_documented_scope"),
        ("gap_with_positive", changed(rows=[row(), row(status="SKIPDATA")]), "match_in_rows_scope_unresolved"),
        ("skipdata_only", changed(rows=[row(status="SKIPDATA")]), "absence_unresolved"),
        ("nodata_only", changed(rows=[row(status="NODATA")]), "reported_nodata"),
        ("no_rows", changed(rows=[]), "absence_unresolved"),
        ("wrong_interval", changed(rows=[row(start=800,end=900)]), "absence_unresolved"),
        ("unknown_status", changed(rows=[row(status="-")]), "absence_unresolved"),
        ("truncated_export", changed(export_complete=False, rows=[row(dport=8443)]), "absence_unresolved"),
        ("scope_not_verified", changed(scope_reviewed=False, rows=[row(dport=8443)]), "absence_unresolved"),
        ("missing_destination", changed(rows=[row(dst="-")]), "absence_unresolved"),
        ("malformed_with_positive", changed(rows=[row(), row(dst="-")]), "match_in_rows_scope_unresolved"),
        ("reversed_interval", changed(rows=[row(start=1060,end=1000-1)]), "invalid_interval"),
    ]

def main():
    print(f"Python {platform.python_version()} ({platform.system()} {platform.machine()})")
    checks = fixture_cases()
    passed = 0
    for name, case, expected in checks:
        actual = review(case)
        if actual != expected:
            print(f"FAIL {name}: {actual} != {expected}", file=sys.stderr)
            return 1
        passed += 1
        print(f"PASS {name}: {actual}")
    print(f"{passed}/{len(checks)} known-answer cases; no AWS requests")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
