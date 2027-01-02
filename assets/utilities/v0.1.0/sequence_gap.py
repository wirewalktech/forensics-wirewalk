#!/usr/bin/env python3
"""Offline audit of an integer sequence export v0.1.0 (Python 3.12 tested)."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import stat
import sys
MAX_BYTES = 2*1024*1024
MAX_ROWS = 100_000
MAX_ID = 2**63-1

def audit(data):
    if len(data) > MAX_BYTES: raise ValueError("byte limit")
    rows = data.split(b"\n")
    if rows[-1] == b"": rows.pop()
    if len(rows)>MAX_ROWS: raise ValueError("row limit")
    ids = []
    invalid = 0
    for row in rows:
        if row.endswith(b"\r"): row = row[:-1]
        if not re.fullmatch(rb"(?:0|[1-9][0-9]{0,18})", row):
            invalid += 1
            continue
        val = int(row)
        if val > MAX_ID:
            invalid += 1
            continue
        ids.append(val)
    counts = Counter(ids)
    ordered = sorted(counts)
    gaps = [[a+1,b-1] for a,b in zip(ordered, ordered[1:]) if b-a>1]
    return dict(input_rows=len(rows), invalid_rows=invalid,
        valid_rows=len(ids), distinct_ids=len(ordered),
        duplicate_rows=len(ids)-len(ordered), internal_gap_ranges=gaps,
        unobserved_internal_ids=sum(b-a+1 for a,b in gaps),
        descending_adjacent_valid_pairs=sum(a>b for a,b in zip(ids, ids[1:])),
        first_observed=min(ordered, default=None), last_observed=max(ordered, default=None))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    args=p.parse_args()
    try:
        if args.file.is_symlink() or not args.file.is_file(): raise ValueError()
        with args.file.open("rb") as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode): raise ValueError()
            result=audit(f.read(MAX_BYTES+1))
    except (OSError,ValueError):
        print("Input unreadable or above configured limits.",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return int(result["invalid_rows"]>0)
if __name__=="__main__": raise SystemExit(main())
