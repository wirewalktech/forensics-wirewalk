#!/usr/bin/env python3
"""Closed invented HFS Plus extent-list arithmetic; no input files or disk access."""
import sys

BLOCK_SIZE = 4096
VOLUME_BLOCKS = 100
LOGICAL_SIZE = 33000
FILE_ID = 42
FORK = "data"
CATALOG = [(10, 1), (20, 1), (30, 1), (40, 1),
           (50, 1), (60, 1), (70, 1), (79, 1)]


def qualify(overflow):
    """Model a supplied catalog record and one optional overflow record."""
    extents = list(CATALOG)
    if overflow is not None:
        file_id, fork, start_block, entries = overflow
        if (file_id, fork, start_block) != (FILE_ID, FORK, 8):
            return "unresolved-overflow-key", None
        extents.extend(entries)

    seen = set()
    for start, length in extents:
        if length <= 0 or start < 0 or start + length > VOLUME_BLOCKS:
            return "invalid-volume-bound", None
        blocks = set(range(start, start + length))
        if seen & blocks:
            return "overlapping-physical-extents", None
        seen.update(blocks)
    capacity = sum(length for _, length in extents) * BLOCK_SIZE
    if capacity < LOGICAL_SIZE:
        return "insufficient-mapped-capacity", capacity
    return "sufficient-mapped-capacity", capacity


cases = [
    ("catalog-only", None,
     ("insufficient-mapped-capacity", 32768)),
    ("matching-overflow", (42, "data", 8, [(80, 1)]),
     ("sufficient-mapped-capacity", 36864)),
    ("wrong-fork", (42, "resource", 8, [(80, 1)]),
     ("unresolved-overflow-key", None)),
    ("wrong-file", (43, "data", 8, [(80, 1)]),
     ("unresolved-overflow-key", None)),
    ("wrong-fork-offset", (42, "data", 7, [(80, 1)]),
     ("unresolved-overflow-key", None)),
    ("outside-volume", (42, "data", 8, [(100, 1)]),
     ("invalid-volume-bound", None)),
    ("physical-overlap", (42, "data", 8, [(79, 1)]),
     ("overlapping-physical-extents", None)),
]

print("CPython", sys.version.split()[0])
for name, overflow, expected in cases:
    observed = qualify(overflow)
    if observed != expected:
        raise SystemExit(f"FAIL {name}: {observed!r} != {expected!r}")
    print(f"PASS {name}: {observed[0]} | capacity={observed[1]}")
assert LOGICAL_SIZE - 8 * BLOCK_SIZE == 232
print("PASS final-block logical byte count: 232")
print("8/8 closed synthetic known-answer checks passed")
