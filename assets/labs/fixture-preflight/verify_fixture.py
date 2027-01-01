#!/usr/bin/env python3
"""Wirewalk educational fixture preflight v1.0. Read-only, no network.

Only for a static, trusted, disposable directory of published classroom downloads.
Not for client evidence or untrusted/concurrently changing directories.
"""
import hashlib
import json
import itertools
import re
import stat
import sys
from pathlib import Path

VERSION = "1.0"
MAX_MANIFEST = 128 * 1024
MAX_FILES = 256
MAX_FILE = 32 * 1024 * 1024
ROW = re.compile(r"([a-fA-F0-9]{64})  ([A-Za-z0-9][A-Za-z0-9._-]{0,127})\Z")
RESERVED = {"SHA256SUMS"}

def read_regular(path, limit):
    """Reject non-regular and over-limit paths before reading; no recursive access."""
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode):
        raise ValueError("not a regular file (including symbolic link)")
    if st.st_size > limit:
        raise ValueError("file exceeds classroom byte limit")
    # Static trusted directory only; lstat/open is not atomic against racing writers.
    with path.open("rb") as fh:
        data = fh.read(limit + 1)
    if len(data) > limit:
        raise ValueError("file exceeded byte limit while read")
    return data

def assess(root):
    report = {"utility": VERSION, "manifest": "SHA256SUMS", "entries": [], "extra": [],
              "manifest_error": None, "status": "unqualified"}
    root = Path(root)
    try:
        if not stat.S_ISDIR(root.lstat().st_mode):
            raise ValueError("directory argument is not a regular directory")
        raw = read_regular(root / "SHA256SUMS", MAX_MANIFEST)
        decoded = raw.decode("ascii")
        if decoded.endswith("\r"):
            raise ValueError("bare terminal carriage return")
        lines = decoded.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        # Accept ordinary LF/CRLF line endings, not other control separators.
        lines = [line.removesuffix("\r") for line in lines]
        if not (1 <= len(lines) <= MAX_FILES):
            raise ValueError("empty or excessive manifest rows")
        entries, seen = [], set()
        for number, line in enumerate(lines, 1):
            matched = ROW.fullmatch(line)
            if not matched:
                raise ValueError(f"unsupported manifest syntax at row {number}")
            digest, name = matched.groups()
            # Reject case-insensitive collisions as a portability policy even on Linux.
            key = name.casefold()
            if key in seen or key == "sha256sums":
                raise ValueError(f"duplicate or reserved member at row {number}")
            seen.add(key)
            entries.append((name, digest.lower()))
        directory_entries = list(itertools.islice(root.iterdir(), MAX_FILES + 2))
        if len(directory_entries) > MAX_FILES + 1:
            raise ValueError("directory exceeds classroom entry limit")
    except (OSError, ValueError) as exc:
        report["manifest_error"] = (str(exc) if isinstance(exc, ValueError) else
                                    f"manifest/directory inaccessible: {type(exc).__name__}")
        return report
    expected = {name for name, _ in entries} | RESERVED
    # Only names, never follow or hash unknown entries.
    report["extra"] = sorted(p.name for p in directory_entries if p.name not in expected)
    for name, digest in entries:
        row = {"name": name, "expected_sha256": digest, "observed_sha256": None}
        try:
            observed = hashlib.sha256(read_regular(root / name, MAX_FILE)).hexdigest()
            row.update(observed_sha256=observed, result="match" if observed == digest else "mismatch")
        except FileNotFoundError:
            row["result"] = "missing"
        except (OSError, ValueError):
            row["result"] = "unreadable-or-disallowed"
        report["entries"].append(row)
    report["status"] = ("qualified-listed-and-exact-membership"
                        if not report["extra"] and all(r["result"] == "match" for r in report["entries"])
                        else "unqualified")
    return report

def main(argv):
    if len(argv) != 2:
        print("Usage: python3 verify_fixture.py TRAINING_DIRECTORY", file=sys.stderr)
        return 2
    report = assess(argv[1])
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return 0 if report["status"] == "qualified-listed-and-exact-membership" else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))
