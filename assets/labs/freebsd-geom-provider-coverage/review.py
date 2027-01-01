#!/usr/bin/env python3
"""Closed teaching fixture: validate invented byte coverage, not FreeBSD GEOM."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Record:
    ident: str
    source_parent: str
    recorded_parent: str
    parent_bytes: int
    sector_bytes: int
    first_block: int
    block_count: int
    image_bytes: int

def classify(row: Record) -> tuple[str, int | None, int | None]:
    if row.source_parent != row.recorded_parent:
        return ("wrong-parent", None, None)
    if (row.sector_bytes <= 0 or row.parent_bytes <= 0
            or row.first_block < 0 or row.block_count <= 0
            or row.parent_bytes % row.sector_bytes
            or row.image_bytes < 0):
        return ("invalid-metadata", None, None)
    start = row.first_block * row.sector_bytes
    length = row.block_count * row.sector_bytes
    if start + length > row.parent_bytes:
        return ("out-of-range", start, length)
    if row.image_bytes < length:
        return ("short-copy", start, length)
    if row.image_bytes > length:
        return ("length-mismatch", start, length)
    return ("length-consistent", start, length)

# Expected outcomes were specified independently using the displayed fictional
# sector math and identifiers; they are not generated from classify().
cases = [
    (Record("A", "D1", "D1", 1048576, 512, 8, 40, 20480),
     ("length-consistent", 4096, 20480)),
    (Record("B", "D2", "D2", 1048576, 4096, 8, 40, 20480),
     ("short-copy", 32768, 163840)),
    (Record("C", "D2", "D2", 1048576, 4096, 8, 40, 163840),
     ("length-consistent", 32768, 163840)),
    (Record("D", "D1", "D1", 1048576, 512, 2000, 100, 51200),
     ("out-of-range", 1024000, 51200)),
    (Record("E", "D1", "D2", 1048576, 512, 8, 40, 20480),
     ("wrong-parent", None, None)),
    (Record("F", "D1", "D1", 1048576, 0, 8, 40, 20480),
     ("invalid-metadata", None, None)),
    (Record("G", "D1", "D1", 1048576, 512, 8, 40, 20481),
     ("length-mismatch", 4096, 20480)),
    (Record("H", "D1", "D1", 1048576, 512, 2040, 8, 4096),
     ("length-consistent", 1044480, 4096)),
]
for row, expected in cases:
    actual = classify(row)
    if actual != expected:
        raise AssertionError((row.ident, expected, actual))
    print(f"{row.ident}: {actual[0]} start_bytes={actual[1]} length_bytes={actual[2]}")
print(f"{len(cases)}/{len(cases)} invented provider coverage cases match")
