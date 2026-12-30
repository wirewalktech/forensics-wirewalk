"""Closed, synthetic Linux Audit event-assembly and PATH index review.

No external inputs, filesystem reads, subprocesses, network, or audit API.
Not an audit parser. Fixed teaching envelope carries origin and epoch.
"""
import re
from collections import Counter, defaultdict

HEADER = re.compile(r"^type=([A-Z_]+) msg=audit\(([0-9]+\.[0-9]{3}):([0-9]+)\): (.*)$")
ITEMS = re.compile(r"(?:^| )items=([0-9]+)(?= |$)")
ITEM = re.compile(r"(?:^| )item=([0-9]+)(?= |$)")


def review(rows):
    groups = defaultdict(list)
    quarantine = Counter()
    for origin, epoch, line in rows:
        # Source provenance is a separate, trusted teaching input, not
        # inferred from a hostname, PID, path or the raw audit serial.
        if not origin or not epoch:
            quarantine["unknown-source-scope"] += 1
            continue
        match = HEADER.fullmatch(line)
        if not match:
            quarantine["unparsed-header"] += 1
            continue
        typ, timestamp, serial, fields = match.groups()
        groups[(origin, epoch, timestamp, serial)].append((typ, fields))

    outcomes = Counter()
    for records in groups.values():
        syscalls = [fields for typ, fields in records if typ == "SYSCALL"]
        paths = [fields for typ, fields in records if typ == "PATH"]
        if not syscalls:
            result = "orphan-path" if paths else "outside-path-profile"
        elif len(syscalls) != 1:
            result = "ambiguous-syscall"
        else:
            expected = ITEMS.findall(syscalls[0])
            indexed = [ITEM.findall(fields) for fields in paths]
            if len(expected) != 1 or any(len(value) != 1 for value in indexed):
                result = "invalid-path-index-profile"
            else:
                count = int(expected[0])
                indices = [int(value[0]) for value in indexed]
                if len(set(indices)) != len(indices):
                    result = "duplicate-index-needs-review"
                elif any(i >= count for i in indices):
                    result = "index-out-of-range"
                elif len(indices) != count:
                    result = "declared-paths-incomplete"
                else:
                    result = "path-indices-consistent"
        outcomes[result] += 1
    return dict(outcomes), dict(quarantine)


def record(typ, fields, serial=40, stamp="1700000000.123", origin="lab-a", epoch="boot-1"):
    return (origin, epoch, f"type={typ} msg=audit({stamp}:{serial}): {fields}")


S = lambda count, **kw: record("SYSCALL", f"items={count}", **kw)
P = lambda i, **kw: record("PATH", f"item={i} name=fixture-{i}", **kw)
E = lambda **kw: record("EOE", "synthetic-end-marker", **kw)

# Independent hand-specified known answers, not derived by review().
CASES = [
    ("interleaved-order", [P(0), S(1, serial=41), S(1), P(0, serial=41)],
     {"path-indices-consistent": 2}, {}),
    ("serial-other-timestamp", [S(1), P(0, stamp="1700000001.123")],
     {"declared-paths-incomplete": 1, "orphan-path": 1}, {}),
    ("other-origin", [S(1), P(0, origin="lab-b")],
     {"declared-paths-incomplete": 1, "orphan-path": 1}, {}),
    ("other-epoch", [S(1), P(0, epoch="boot-2")],
     {"declared-paths-incomplete": 1, "orphan-path": 1}, {}),
    ("missing-path-with-end", [S(2), P(0), E()],
     {"declared-paths-incomplete": 1}, {}),
    ("duplicate-index", [S(2), P(0), P(0)],
     {"duplicate-index-needs-review": 1}, {}),
    ("two-distinct-indices", [S(2), P(1), P(0)],
     {"path-indices-consistent": 1}, {}),
    ("out-of-range-index", [S(1), P(1)],
     {"index-out-of-range": 1}, {}),
    ("zero-paths-consistent", [S(0)],
     {"path-indices-consistent": 1}, {}),
    ("zero-paths-unexpected", [S(0), P(0)],
     {"index-out-of-range": 1}, {}),
    ("orphan-path", [P(0)], {"orphan-path": 1}, {}),
    ("single-user-record", [record("USER_LOGIN", "res=success")],
     {"outside-path-profile": 1}, {}),
    ("ambiguous-syscall", [S(1), S(1), P(0)],
     {"ambiguous-syscall": 1}, {}),
    ("missing-item-field", [S(1), record("PATH", "name=fixture")],
     {"invalid-path-index-profile": 1}, {}),
    ("missing-items-field", [record("SYSCALL", "success=yes"), P(0)],
     {"invalid-path-index-profile": 1}, {}),
    ("missing-source", [S(1, origin=None), P(0, epoch=None)],
     {}, {"unknown-source-scope": 2}),
    ("malformed-header", [("lab-a", "boot-1", "unrecognized fixture text")],
     {}, {"unparsed-header": 1}),
]


if __name__ == "__main__":
    for name, rows, expected, expected_quarantine in CASES:
        actual = review(rows)
        if actual != (expected, expected_quarantine):
            raise SystemExit(f"FAIL {name}: {actual!r}")
        summary = ", ".join(f"{k}={v}" for k, v in sorted(actual[0].items()))
        if actual[1]:
            summary += (", " if summary else "") + ", ".join(
                f"quarantine:{k}={v}" for k, v in sorted(actual[1].items()))
        print(f"PASS {name}: {summary}")
    print(f"PASS {len(CASES)}/{len(CASES)} known-answer event-scope cases")
