#!/usr/bin/env python3
"""Normalize a deliberately narrow timestamp profile in a local CSV lab.

No collection, network access, time-zone inference, or source-file writes.
The destination must be a new directory. Use only synthetic or authorized copies.
Tested with CPython 3.12.16; standard library only.
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import platform
import re
import sys

VERSION = "1.0.0"
FIELDS = ["record_id", "source", "time_role", "timestamp_raw", "event", "clock_note"]
OUTPUT_FIELDS = ["input_record", *FIELDS, "timestamp_utc", "source_fraction_digits", "tie_count"]
REJECT_FIELDS = ["input_record", *FIELDS, "reason"]
STAMP = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}"
    r"(?:\.(?P<fraction>\d+))?(?P<offset>Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)\Z"
)
NAIVE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?\Z")


def parse_timestamp(raw: str) -> tuple[datetime | None, int | None, str | None]:
    if raw == "":
        return None, None, "missing_timestamp"
    if NAIVE.fullmatch(raw):
        return None, None, "missing_utc_offset"
    match = STAMP.fullmatch(raw)
    if not match:
        return None, None, "unsupported_timestamp_format"
    digits = len(match.group("fraction") or "")
    if digits > 6:
        return None, digits, "precision_exceeds_microseconds"
    if match.group("offset") == "-00:00":
        return None, digits, "unknown_local_offset_outside_lab_profile"
    try:
        value = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        utc = value.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return None, digits, "invalid_calendar_or_time"
    return utc, digits, None


def read_records(payload: bytes) -> list[dict[str, str]]:
    # Keep source bytes intact; CSV parsing decodes text fields, not evidence media.
    stream = io.StringIO(payload.decode("utf-8"), newline="")
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError("CSV headers must exactly match: " + ",".join(FIELDS))
    rows = []
    seen = set()
    for number, row in enumerate(reader, start=1):
        if None in row or any(value is None for value in row.values()):
            raise ValueError(f"CSV record {number}: wrong number of fields")
        if not row["record_id"] or row["record_id"] in seen:
            raise ValueError(f"CSV record {number}: empty or duplicate record_id")
        seen.add(row["record_id"])
        if not row["source"] or not row["time_role"]:
            raise ValueError(f"CSV record {number}: source and time_role are required")
        rows.append(row)
    if not rows:
        raise ValueError("CSV contains no data records")
    return rows


def normalize(rows: list[dict[str, str]]) -> tuple[list[dict], list[dict]]:
    accepted = []
    rejected = []
    for number, row in enumerate(rows, start=1):
        utc, digits, reason = parse_timestamp(row["timestamp_raw"])
        item = {"input_record": number, **row}
        if reason:
            rejected.append({**item, "reason": reason})
        else:
            assert utc is not None
            accepted.append({**item, "timestamp_utc": utc.isoformat(timespec="microseconds").replace("+00:00", "Z"),
                             "source_fraction_digits": digits, "_utc": utc})
    # A secondary input-record key makes the display deterministic, not causal.
    accepted.sort(key=lambda item: (item["_utc"], item["input_record"]))
    counts = Counter(item["timestamp_utc"] for item in accepted)
    for item in accepted:
        item["tie_count"] = counts[item["timestamp_utc"]]
        del item["_utc"]
    return accepted, rejected


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(source: Path, destination: Path) -> dict:
    if not source.is_file():
        raise ValueError("source must be an existing local CSV file")
    payload = source.read_bytes()
    rows = read_records(payload)
    accepted, rejected = normalize(rows)
    # mkdir refuses an existing directory, file or symlink; there is no --force.
    destination.mkdir(mode=0o700)
    write_csv(destination / "normalized.csv", OUTPUT_FIELDS, accepted)
    write_csv(destination / "quarantine.csv", REJECT_FIELDS, rejected)
    manifest = {
        "script_version": VERSION,
        "python_version": platform.python_version(),
        "platform": platform.system(),
        "input_name": source.name,
        "input_sha256": hashlib.sha256(payload).hexdigest(),
        "input_records": len(rows),
        "normalized_records": len(accepted),
        "quarantined_records": len(rejected),
        "timestamp_profile": "YYYY-MM-DDTHH:MM:SS[.1-6_digits](Z|+HH:MM|-HH:MM); -00:00 excluded",
        "clock_correction_applied": False,
        "tie_order": "original CSV record order; not chronological or causal evidence within a tie",
        "quarantine_reasons": dict(sorted(Counter(item["reason"] for item in rejected).items())),
        "outputs": {name: hashlib.sha256((destination / name).read_bytes()).hexdigest()
                    for name in ("normalized.csv", "quarantine.csv")},
    }
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="local CSV fixture or authorized working copy")
    parser.add_argument("destination", type=Path, help="new output directory; parent must exist")
    args = parser.parse_args()
    try:
        manifest = run(args.source, args.destination)
    except (OSError, UnicodeError, ValueError, csv.Error) as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 2
    print(f"Input records: {manifest['input_records']}")
    print(f"Normalized records: {manifest['normalized_records']}")
    print(f"Quarantined records: {manifest['quarantined_records']}")
    print("Clock correction applied: no")
    print("Output files: normalized.csv, quarantine.csv, manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
