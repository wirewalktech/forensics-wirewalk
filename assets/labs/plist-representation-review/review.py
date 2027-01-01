#!/usr/bin/env python3
"""Closed, inert property list serialization exercise. No files or services."""
import plistlib
import hashlib
import sys

# A teaching dictionary, deliberately not a usable service definition.
record = {"Label": "training-record", "ObservationNote": "fictional"}
xml = plistlib.dumps(record, fmt=plistlib.FMT_XML)
binary = plistlib.dumps(record, fmt=plistlib.FMT_BINARY)
modified = plistlib.dumps(
    {"Label": "training-record", "ObservationNote": "different"},
    fmt=plistlib.FMT_BINARY,
)
digest = lambda data: hashlib.sha256(data).hexdigest()
checks = [
    ("XML round trip", plistlib.loads(xml) == record),
    ("binary round trip", plistlib.loads(binary) == record),
    ("semantic equality across encodings",
     plistlib.loads(xml) == plistlib.loads(binary)),
    ("byte digests differ across encodings", digest(xml) != digest(binary)),
    ("same label does not imply same parsed content",
     plistlib.loads(binary)["Label"] == plistlib.loads(modified)["Label"]
     and plistlib.loads(binary) != plistlib.loads(modified)),
]
print("CPython", sys.version.split()[0])
for name, passed in checks:
    if not passed:
        raise SystemExit("FAIL " + name)
    print("PASS " + name)
print(f"{len(checks)}/{len(checks)} closed synthetic known-answer checks passed")
