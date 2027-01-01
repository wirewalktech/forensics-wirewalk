#!/usr/bin/env python3
"""Closed synthetic evidence abstractions. No input, files, network, or model."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Mark:
    role: str
    lower: int | None
    upper: int | None
    reference: str

def compare(a, b, role="event"):
    if a.role != role or b.role != role:
        return "incomparable time roles"
    if not a.reference or a.reference != b.reference:
        return "unreconciled reference"
    if any(v is None for v in (a.lower, a.upper, b.lower, b.upper)):
        return "unbounded"
    if a.lower > a.upper or b.lower > b.upper:
        return "invalid interval"
    if a.upper < b.lower:
        return "A strictly earlier"
    if b.upper < a.lower:
        return "B strictly earlier"
    return "order unresolved"

def event(lo, hi, ref="synthetic-clock-1"):
    return Mark("event", lo, hi, ref)

CASES = [
    ("T01", event(100,120), event(130,145), "A strictly earlier"),
    ("T02", event(130,145), event(100,120), "B strictly earlier"),
    ("T03", event(100,140), event(120,150), "order unresolved"),
    ("T04", event(100,120), event(120,140), "order unresolved"),
    ("T05", event(100,100), event(100,100), "order unresolved"),
    ("T06", event(None,None), event(100,120), "unbounded"),
    ("T07", event(120,100), event(130,145), "invalid interval"),
    ("T08", event(100,120), event(130,145, "synthetic-clock-2"), "unreconciled reference"),
    ("T09", Mark("receipt", 100,120,"synthetic-clock-1"), event(130,145), "incomparable time roles"),
    ("T10", event(100,200), event(140,150), "order unresolved"),
    ("T11", event(100,100), event(101,101), "A strictly earlier"),
    ("T12", event(None,120), event(130,145), "unbounded"),
]
if __name__ == "__main__":
    for case_id, a, b, expected in CASES:
        actual = compare(a, b)
        if actual != expected:
            raise AssertionError((case_id, actual, expected))
        print(f"{case_id}: {actual}")
    print(f"{len(CASES)}/{len(CASES)} known-answer checks passed")
