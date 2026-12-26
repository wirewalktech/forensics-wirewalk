#!/usr/bin/env python3
"""Known-answer exercise for synthetic package membership only.

The byte strings are NOT registry artifacts; all data is generated here.
No disk, registry, image or network access occurs in this exercise.
"""
from dataclasses import dataclass, replace
from hashlib import sha256
import platform


@dataclass(frozen=True)
class Item:
    name: str
    snapshot: str
    payload: bytes


def digest(payload):
    return sha256(payload).hexdigest()


# Teaching fixture. This is an independently specified expected set in the
# exercise, not a universal list of required Windows hive files.
original = (
    Item("TrainingSettings", "fixture-A", b"Training primary bytes v1\n"),
    Item("TrainingSettings.LOG1", "fixture-A", b"Training companion 1 v1\n"),
    Item("TrainingSettings.LOG2", "fixture-A", b"Training companion 2 v1\n"),
)
expected = {i.name: (i.snapshot, len(i.payload), digest(i.payload)) for i in original}


def check(items):
    seen = set()
    problems = []
    for item in items:
        if item.name in seen:
            problems.append(f"duplicate:{item.name}")
            continue
        seen.add(item.name)
        if item.name not in expected:
            problems.append(f"unexpected:{item.name}")
            continue
        snapshot, size, checksum = expected[item.name]
        if item.snapshot != snapshot:
            problems.append(f"source-label:{item.name}")
        if len(item.payload) != size or digest(item.payload) != checksum:
            problems.append(f"bytes:{item.name}")
    for name in sorted(expected.keys() - seen):
        problems.append(f"missing:{name}")
    return tuple(sorted(problems))


def main():
    primary, log1, log2 = original
    scenarios = (
        ("intact package", original, ()),
        ("omitted companion", (primary, log1), ("missing:TrainingSettings.LOG2",)),
        ("changed same-length bytes", (primary, replace(log1, payload=log1.payload.replace(b"v1", b"v2")), log2),
         ("bytes:TrainingSettings.LOG1",)),
        ("identical bytes, different declared source", (primary, log1, replace(log2, snapshot="fixture-B")),
         ("source-label:TrainingSettings.LOG2",)),
        ("unexpected companion", (*original, Item("TrainingSettings.LOG", "fixture-A", b"extra\n")),
         ("unexpected:TrainingSettings.LOG",)),
        ("duplicate inventory entry", (*original, log1), ("duplicate:TrainingSettings.LOG1",)),
        ("logical export substituted", (Item("TrainingSettings.reg", "fixture-A", b"training export\n"), log1, log2),
         ("missing:TrainingSettings", "unexpected:TrainingSettings.reg")),
    )
    print(f"Runtime: {platform.python_implementation()} {platform.python_version()}; {platform.system()} {platform.machine()}")
    print("Synthetic inventory (not Windows hive data):")
    for name, (snapshot, size, checksum) in expected.items():
        print(f"{name}: {snapshot}; {size} bytes; SHA-256 {checksum}")
    for name, items, expected_problems in scenarios:
        observed = check(items)
        print(f"{name}: {', '.join(observed) if observed else 'matches fixture inventory'}")
        if observed != expected_problems:
            raise SystemExit(f"FAILED: {name}: expected {expected_problems!r}")
    print(f"Verified: {len(scenarios)} known-answer cases; 1 match; 6 mismatches")
    print("No Windows hive parsing, recovery, source acquisition or authentication was tested.")


if __name__ == "__main__":
    main()
