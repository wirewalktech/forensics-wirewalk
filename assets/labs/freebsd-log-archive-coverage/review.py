#!/usr/bin/env python3
"""Closed archive-membership and gzip representation exercise, memory only."""
import gzip
import hashlib
import sys

payload = b"training-message-alpha\ntraining-message-beta\n"
copy_a = gzip.compress(payload, mtime=1)
copy_b = gzip.compress(payload, mtime=2)
archive_inventory = {"training.log", "training.log.0.gz", "training.log.1.gz"}
supplied = {"training.log": b"training-message-gamma\n",
            "training.log.0.gz": copy_a}
sha = lambda data: hashlib.sha256(data).hexdigest()
checks = [
    ("first gzip decodes to independent fixture", gzip.decompress(copy_a) == payload),
    ("second gzip decodes to independent fixture", gzip.decompress(copy_b) == payload),
    ("compressed digests differ", sha(copy_a) != sha(copy_b)),
    ("decoded digests agree", sha(gzip.decompress(copy_a)) == sha(gzip.decompress(copy_b))),
    ("inventory identifies one missing member",
     archive_inventory - supplied.keys() == {"training.log.1.gz"}),
    ("current and newest archive have exactly three teaching lines",
     len(supplied["training.log"].splitlines()) +
     len(gzip.decompress(supplied["training.log.0.gz"]).splitlines()) == 3),
]
print("CPython", sys.version.split()[0])
for name, passed in checks:
    if not passed:
        raise SystemExit(f"FAIL {name}")
    print(f"PASS {name}")
print("6/6 closed synthetic known-answer checks passed")
