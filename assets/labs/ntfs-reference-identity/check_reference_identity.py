#!/usr/bin/env python3
"""Offline known answers for NTFS 3.0/3.1 reference-join review.

Only invented reference bytes and teaching rows are used. No input files,
devices, filesystem parser, Windows API, network access, or writes.
"""
from dataclasses import dataclass, replace
import struct
import sys


@dataclass(frozen=True)
class Scope:
    volume: str
    snapshot: str


@dataclass(frozen=True)
class Record:
    scope: Scope
    segment: int
    sequence: int
    validated: bool = True
    in_use: bool = True
    base: bool = True


A = Scope("fixture-volume-A", "capture-1")
B = Scope("fixture-volume-B", "capture-1")
LATER = Scope("fixture-volume-A", "capture-2")
UNKNOWN = Scope("fixture-volume-A", "")
ROW = Record(A, 42, 9)
REF = bytes.fromhex("2a00000000000900")
HIGH_REF = bytes.fromhex("78563412bc9af0de")


def decode_reference(raw):
    """Interpret exactly the three documented integer fields; no MFT parsing."""
    if not isinstance(raw, bytes) or len(raw) != 8:
        raise ValueError("invalid-width")
    low, high, sequence = struct.unpack("<IHH", raw)
    if sequence == 0:
        raise ValueError("reserved-sequence")
    return low | (high << 32), sequence


def review(scope, raw, records):
    # Narrow policy: attempt a same-volume, same-capture base-record join only.
    try:
        segment, sequence = decode_reference(raw)
    except ValueError as error:
        return str(error)
    if not scope.volume or not scope.snapshot:
        return "scope-unknown"
    candidates = [
        r for r in records
        if r.scope == scope and r.segment == segment
    ]
    if not candidates:
        return "target-not-supplied-in-scope"
    if len(candidates) != 1:
        return "ambiguous-target"
    row = candidates[0]
    if not row.validated:
        return "record-unvalidated"
    if row.sequence != sequence:
        return "sequence-mismatch"
    if not row.in_use:
        return "not-in-use"
    if not row.base:
        return "extension-needs-base-review"
    return "reference-consistent"


def main():
    if len(sys.argv) != 1:
        raise SystemExit("Fixed fixture: no input arguments accepted")
    # Each expected answer is specified independently of the review routine.
    cases = [
        ("exact", A, REF, [ROW], "reference-consistent"),
        ("segment-reused", A, REF, [replace(ROW, sequence=10)], "sequence-mismatch"),
        ("wrong-volume", A, REF, [replace(ROW, scope=B)], "target-not-supplied-in-scope"),
        ("wrong-capture", A, REF, [replace(ROW, scope=LATER)], "target-not-supplied-in-scope"),
        ("unknown-capture", UNKNOWN, REF, [ROW], "scope-unknown"),
        ("missing-target", A, REF, [], "target-not-supplied-in-scope"),
        ("duplicate-target", A, REF, [ROW, ROW], "ambiguous-target"),
        ("unvalidated", A, REF, [replace(ROW, validated=False)], "record-unvalidated"),
        ("not-in-use", A, REF, [replace(ROW, in_use=False)], "not-in-use"),
        ("extension", A, REF, [replace(ROW, base=False)], "extension-needs-base-review"),
        ("reserved-zero", A, bytes.fromhex("2a00000000000000"), [ROW], "reserved-sequence"),
        ("short-reference", A, REF[:-1], [ROW], "invalid-width"),
        ("oversized-reference", A, REF + bytes(8), [ROW], "invalid-width"),
        ("high-segment-part", A, HIGH_REF, [Record(A, 0x9abc12345678, 0xdef0)], "reference-consistent"),
        ("low-part-only", A, HIGH_REF, [Record(A, 0x12345678, 0xdef0)], "target-not-supplied-in-scope"),
        ("same-slot-other-volume-extra", A, REF, [ROW, replace(ROW, scope=B)], "reference-consistent"),
    ]
    passed = 0
    for label, scope, raw, rows, expected in cases:
        actual = review(scope, raw, rows)
        if actual != expected:
            raise SystemExit(f"FAIL {label}: expected {expected}, got {actual}")
        passed += 1
        print(f"PASS {label}: {actual}")
    print(f"PASS {passed}/{len(cases)} known-answer reference-join cases")


if __name__ == "__main__":
    main()
