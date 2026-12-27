#!/usr/bin/env python3
"""Only in-memory, invented LVM membership examples; no disk or AIX access."""
from dataclasses import dataclass
import sys


@dataclass(frozen=True)
class Mapping:
    lp: int
    pv_label: str
    pp: int
    copy_state: str  # independently recorded state, not read from lslv -m alone


def assess(expected_lps, rows, complete_labels):
    """Check manifest membership; do not interpret bytes or synchronize mirrors.

    complete_labels is an invented, identity-matched set. The function assumes
    the record maker correctly identified the LV and expected number of LPs.
    """
    seen = set()
    candidates = set()
    mapped = set()
    for row in rows:
        slot = (row.pv_label, row.pp)
        if (
            row.lp not in range(1, expected_lps + 1)
            or row.pp < 1
            or not row.pv_label
            or row.copy_state not in {"current", "stale", "unknown"}
            or slot in seen
        ):
            return "invalid-map", ()
        seen.add(slot)
        mapped.add(row.lp)
        if row.pv_label in complete_labels and row.copy_state == "current":
            candidates.add(row.lp)
    expected = set(range(1, expected_lps + 1))
    if mapped != expected:
        return "absent-map", tuple(sorted(expected - mapped))
    if candidates != expected:
        return "candidate-gap", tuple(sorted(expected - candidates))
    return "membership-pass-only", ()


def main():
    # A and B are hypothetical identity-matched physical-volume evidence labels.
    # The records are hand-authored, not samples of real AIX command output.
    mirror = [
        Mapping(1, "A", 20, "current"),
        Mapping(1, "B", 31, "current"),
        Mapping(2, "A", 21, "current"),
        Mapping(2, "B", 32, "current"),
    ]
    checks = [
        ("all-mapped-copies", 2, mirror, {"A", "B"}, ("membership-pass-only", ())),
        ("one-complete-mirror", 2, mirror, {"A"}, ("membership-pass-only", ())),
        ("split-across-members", 2, [mirror[0], mirror[3]], {"A"}, ("candidate-gap", (2,))),
        ("only-stale-copy-present", 2, [mirror[0], Mapping(2, "A", 21, "stale"), mirror[3]], {"A"}, ("candidate-gap", (2,))),
        ("unknown-copy-state", 2, [mirror[0], Mapping(2, "A", 21, "unknown")], {"A"}, ("candidate-gap", (2,))),
        ("missing-map-row", 3, mirror, {"A", "B"}, ("absent-map", (3,))),
        ("duplicate-pp-claim", 2, [mirror[0], Mapping(2, "A", 20, "current")], {"A"}, ("invalid-map", ())),
        ("out-of-range-lp", 2, [*mirror, Mapping(3, "A", 22, "current")], {"A", "B"}, ("invalid-map", ())),
        ("no-identity-matched-source", 2, mirror, set(), ("candidate-gap", (1, 2))),
    ]
    print("CPython", sys.version.split()[0])
    for name, expected_lps, rows, labels, expected in checks:
        actual = assess(expected_lps, rows, labels)
        if actual != expected:
            raise AssertionError((name, expected, actual))
        gaps = ",".join(map(str, actual[1])) or "-"
        print(f"{name}: {actual[0]}; missing LP labels: {gaps}")
    print(f"PASS: {len(checks)}/{len(checks)} synthetic known-answer cases")
    print("No disk bytes, LVM metadata, filesystems, backup or recovery were tested.")


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("No arguments accepted: embedded synthetic records only.")
    main()
