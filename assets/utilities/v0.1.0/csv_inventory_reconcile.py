#!/usr/bin/env python3
"""Wirewalk CSV inventory reconciliation, v0.1.0; offline, read-only."""
import argparse
import csv
import io
import json
import os
from pathlib import Path
import stat
import sys

MAX_BYTES = 8 * 1024 * 1024
MAX_ROWS = 100_000
MAX_COLS = 256

def read_inventory(path, key):
    # Accept only explicitly supplied ordinary files; never recurse or fetch URLs.
    p = Path(path)
    if p.is_symlink() or not p.is_file():
        raise ValueError("input must be a regular, non-symlink file")
    with p.open("rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise ValueError("input must be a regular file")
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("input exceeds 8 MiB")
    stream = io.StringIO(data.decode("utf-8-sig", errors="strict"), newline="")
    reader = csv.reader(stream, strict=True)
    header = next(reader, None)
    if not header or len(header) > MAX_COLS or any(not h for h in header):
        raise ValueError("missing, empty or oversized header")
    if len(set(header)) != len(header) or key not in header:
        raise ValueError("duplicate column or missing key column")
    rows = {}
    pos = header.index(key)
    for n, row in enumerate(reader, 1):
        if n > MAX_ROWS:
            raise ValueError("row limit exceeded")
        if len(row) != len(header):
            raise ValueError("row width differs from header")
        ident = row[pos]
        if not ident or ident in rows:
            raise ValueError("blank or duplicate record key")
        rows[ident] = dict(zip(header, row))
    return set(header), rows

def reconcile(before, after, key, details=False):
    old_cols, old = read_inventory(before, key)
    new_cols, new = read_inventory(after, key)
    common_cols = (old_cols & new_cols) - {key}
    removed, added = sorted(old.keys() - new.keys()), sorted(new.keys() - old.keys())
    changed, unchanged = {}, 0
    for ident in sorted(old.keys() & new.keys()):
        fields = sorted(c for c in common_cols if old[ident][c] != new[ident][c])
        if fields:
            changed[ident] = fields
        else:
            unchanged += 1
    result = {
        "version": "0.1.0",
        "before_records": len(old), "after_records": len(new),
        "columns_added": sorted(new_cols - old_cols),
        "columns_removed": sorted(old_cols - new_cols),
        "records_added": len(added), "records_removed": len(removed),
        "records_changed_on_shared_columns": len(changed),
        "records_unchanged_on_shared_columns": unchanged,
        "schema_matches": old_cols == new_cols,
    }
    if details:
        result["record_keys"] = {"added": added, "removed": removed, "changed": changed}
    return result

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--key", required=True)
    parser.add_argument("--details", action="store_true", help="include record keys; may reveal sensitive IDs")
    args = parser.parse_args(argv)
    try:
        result = reconcile(args.before, args.after, args.key, args.details)
    except (OSError, ValueError, csv.Error) as exc:
        # Avoid exposing input paths or record values in error output.
        msg = "input read failed" if isinstance(exc, OSError) else "input failed validation"
        print(msg, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
