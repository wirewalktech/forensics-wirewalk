#!/usr/bin/env python3
"""Offline JSON Lines shape audit v0.1.0 (Python 3.12 tested)."""
import argparse
import json
import os
from pathlib import Path
import stat
import sys
MAX_BYTES = 4 * 1024 * 1024
MAX_LINE = 256 * 1024
MAX_LINES = 100_000

class DuplicateKey(ValueError): pass

def object_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateKey()
        result[key] = value
    return result

def invalid_constant(_):
    raise ValueError("nonstandard JSON constant")

def audit(data):
    if len(data) > MAX_BYTES:
        raise ValueError("byte limit")
    rows = data.split(b"\n")
    if rows[-1] == b"": rows.pop()
    if len(rows) > MAX_LINES: raise ValueError("line limit")
    counts = dict(lines=len(rows), valid_objects=0, blank=0, invalid_utf8=0,
                  malformed_json=0, duplicate_keys=0, non_object=0, oversized=0)
    for row in rows:
        if len(row) > MAX_LINE:
            counts["oversized"] += 1
            continue
        try: line = row.decode("utf-8", errors="strict")
        except UnicodeError:
            counts["invalid_utf8"] += 1
            continue
        if not line.strip():
            counts["blank"] += 1
            continue
        try:
            obj = json.loads(line, object_pairs_hook=object_pairs,
                             parse_constant=invalid_constant)
        except DuplicateKey: counts["duplicate_keys"] += 1
        except (ValueError, RecursionError): counts["malformed_json"] += 1
        else: counts["valid_objects" if isinstance(obj, dict) else "non_object"] += 1
    return counts

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    args = p.parse_args()
    try:
        if args.file.is_symlink() or not args.file.is_file(): raise ValueError()
        with args.file.open("rb") as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode): raise ValueError()
            result = audit(f.read(MAX_BYTES+1))
    except (OSError, ValueError):
        print("Input unreadable or above configured limits.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(result["valid_objects"] != result["lines"])
if __name__ == "__main__": raise SystemExit(main())
