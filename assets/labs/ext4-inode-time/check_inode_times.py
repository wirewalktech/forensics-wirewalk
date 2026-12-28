#!/usr/bin/env python3
"""Closed synthetic fixture: no filenames, devices, directories or network inputs."""
import hashlib
import struct
import sys

# Narrow teaching profile, not an inode structure validator.
BASE = {"atime": 0x08, "ctime": 0x0C, "mtime": 0x10, "crtime": 0x90}
EXTRA = {"atime": 0x8C, "ctime": 0x84, "mtime": 0x88, "crtime": 0x94}

def decode(data, declared_size, name):
    if declared_size not in (128, 256) or len(data) != declared_size:
        raise ValueError("record-size mismatch or unsupported profile")
    flags = struct.unpack_from("<I", data, 0x20)[0]
    if flags & 0x00200000:
        raise ValueError("extended-attribute value inode not in profile")
    used = 128
    if declared_size > 128:
        extra_size = struct.unpack_from("<H", data, 0x80)[0]
        if extra_size % 4 != 0 or 128 + extra_size > declared_size:
            raise ValueError("extended-field span invalid")
        used += extra_size
    if name not in BASE:
        raise ValueError("field not in profile")
    if BASE[name] + 4 > used:
        return ("not-present",)
    seconds = struct.unpack_from("<i", data, BASE[name])[0]
    if EXTRA[name] + 4 > used:
        return ("seconds-only", seconds, None)
    extra_word = struct.unpack_from("<I", data, EXTRA[name])[0]
    ns = extra_word >> 2
    if ns >= 1_000_000_000:
        raise ValueError("nanoseconds out of range")
    return ("extended", seconds + (extra_word & 3) * (1 << 32), ns)

def fixture(size, used_extra=0, fields=()):
    # This creates invented arrays in memory only. No filesystem or devices.
    record = bytearray(size)
    if size > 128:
        struct.pack_into("<H", record, 0x80, used_extra)
    for offset, value in fields:
        struct.pack_into("<I", record, offset, value)
    return bytes(record)

# Hex words and literal known answers are deliberately separate.
# Extra word 0xee6b27fc stores 999,999,999 nanoseconds, epoch zero.
# The first post-2038 integer is +2147483648, not -2147483648.
cases = (
    ("legacy-negative", fixture(128, fields=((0x0C, 0xFFFFFFFF),)), 128,
     "ctime", ("seconds-only", -1, None)),
    ("legacy-no-crtime", fixture(128), 128,
     "crtime", ("not-present",)),
    ("unused-slack-not-extension", fixture(256, 0, ((0x0C, 1), (0x84, 0xFFFFFFFF))), 256,
     "ctime", ("seconds-only", 1, None)),
    ("per-field-span-ctime", fixture(256, 8, ((0x0C, 3), (0x84, 8))), 256,
     "ctime", ("extended", 3, 2)),
    ("per-field-span-mtime", fixture(256, 8, ((0x10, 3), (0x88, 0xFFFFFFFF))), 256,
     "mtime", ("seconds-only", 3, None)),
    ("atime-nanos-max", fixture(256, 16, ((0x08, 0), (0x8C, 0xEE6B27FC))), 256,
     "atime", ("extended", 0, 999999999)),
    ("last-signed-positive", fixture(256, 8, ((0x0C, 0x7FFFFFFF),)), 256,
     "ctime", ("extended", 2147483647, 0)),
    ("first-post-2038", fixture(256, 8, ((0x0C, 0x80000000), (0x84, 1))), 256,
     "ctime", ("extended", 2147483648, 0)),
    ("higher-epoch", fixture(256, 12, ((0x10, 0), (0x88, 2))), 256,
     "mtime", ("extended", 8589934592, 0)),
    ("birth-seconds-only", fixture(256, 20, ((0x90, 10), (0x94, 0xFFFFFFFF))), 256,
     "crtime", ("seconds-only", 10, None)),
    ("birth-full", fixture(256, 24, ((0x90, 10), (0x94, 4))), 256,
     "crtime", ("extended", 10, 1)),
    ("birth-slack-not-creation", fixture(256, 16, ((0x90, 10),)), 256,
     "crtime", ("not-present",)),
    ("invalid-nanos", fixture(256, 8, ((0x84, 0xEE6B2800),)), 256,
     "ctime", "nanoseconds out of range"),
    ("truncated", fixture(128), 256, "ctime",
     "record-size mismatch or unsupported profile"),
    ("oversized-span", fixture(256, 132), 256, "ctime",
     "extended-field span invalid"),
    ("unaligned-span", fixture(256, 7), 256, "ctime",
     "extended-field span invalid"),
    ("ea-value-inode", fixture(256, 32, ((0x20, 0x00200000),)), 256,
     "ctime", "extended-attribute value inode not in profile"),
    ("dtime-boundary", fixture(256, 32), 256, "dtime",
     "field not in profile"),
)

def main():
    if len(sys.argv) != 1:
        raise SystemExit("This lab accepts no arguments.")
    before = [hashlib.sha256(data).digest() for _, data, _, _, _ in cases]
    for label, data, size, name, expected in cases:
        try:
            result = decode(data, size, name)
        except ValueError as exc:
            result = str(exc)
        if result != expected:
            raise SystemExit(f"FAIL {label}: {result!r} != {expected!r}")
        print(f"PASS {label}: {result}")
    after = [hashlib.sha256(data).digest() for _, data, _, _, _ in cases]
    if before != after:
        raise SystemExit("FAIL fixture changed")
    print(f"PASS {len(cases)}/{len(cases)} known answers; all fixture hashes unchanged")

if __name__ == "__main__":
    main()
