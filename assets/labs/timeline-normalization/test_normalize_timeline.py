"""Failure-focused checks for the synthetic timeline lab; no external data."""

import csv
from datetime import datetime
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import normalize_timeline as lab

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "synthetic-events.csv"


class TimelineContract(unittest.TestCase):
    def setUp(self):
        self.payload = FIXTURE.read_bytes()
        self.accepted, self.rejected = lab.normalize(lab.read_records(self.payload))

    def test_every_input_has_one_output_and_raw_fields_survive(self):
        original = lab.read_records(self.payload)
        outputs = {item["record_id"]: item for item in self.accepted + self.rejected}
        self.assertEqual(len(outputs), 13)
        for record in original:
            for key, value in record.items():
                self.assertEqual(outputs[record["record_id"]][key], value)

    def test_three_offsets_are_tied_without_deduplication(self):
        tied = [row for row in self.accepted if row["record_id"] in {"E01", "E02", "E03"}]
        self.assertEqual([row["record_id"] for row in tied], ["E01", "E02", "E03"])
        self.assertTrue(all(row["timestamp_utc"] == "2026-12-23T13:00:00.000000Z" for row in tied))
        self.assertTrue(all(row["tie_count"] == 3 for row in tied))

    def test_repeated_wall_time_with_different_offsets_is_one_hour_apart(self):
        times = {row["record_id"]: datetime.fromisoformat(row["timestamp_utc"]) for row in self.accepted}
        self.assertEqual((times["E05"] - times["E04"]).total_seconds(), 3600)

    def test_uncertain_clock_is_not_corrected(self):
        record = next(row for row in self.accepted if row["record_id"] == "E12")
        self.assertEqual(record["timestamp_utc"], "2026-12-23T13:00:03.000000Z")

    def test_rejections_keep_specific_reasons(self):
        self.assertEqual({row["record_id"]: row["reason"] for row in self.rejected}, {
            "E07": "missing_utc_offset", "E08": "invalid_calendar_or_time",
            "E09": "unsupported_timestamp_format", "E10": "precision_exceeds_microseconds",
            "E11": "missing_timestamp", "E13": "unknown_local_offset_outside_lab_profile"})

    def test_fractional_precision_does_not_silently_collapse(self):
        row = next(row for row in self.accepted if row["record_id"] == "E06")
        self.assertEqual(row["timestamp_utc"], "2026-12-23T13:00:00.123456Z")
        self.assertEqual(row["source_fraction_digits"], 6)
        self.assertEqual(next(r for r in self.accepted if r["record_id"] == "E01")["source_fraction_digits"], 0)
        self.assertIsNone(lab.parse_timestamp("2026-12-23T13:00:00.123456789Z")[0])

    def test_duplicate_id_and_bad_schema_stop_before_output(self):
        duplicate = self.payload + self.payload.splitlines(keepends=True)[1]
        with self.assertRaisesRegex(ValueError, "duplicate record_id"):
            lab.read_records(duplicate)
        for payload in (b"record_id,record_id\nA,B\n", self.payload + b"E14,short\n"):
            with self.assertRaises(ValueError):
                lab.read_records(payload)

    def test_existing_destination_is_not_overwritten_and_source_is_unchanged(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "run"
            manifest = lab.run(FIXTURE, output)
            self.assertEqual((manifest["normalized_records"], manifest["quarantined_records"]), (7, 6))
            before = (output / "normalized.csv").read_bytes()
            with self.assertRaises(FileExistsError):
                lab.run(FIXTURE, output)
            self.assertEqual((output / "normalized.csv").read_bytes(), before)
            self.assertEqual(FIXTURE.read_bytes(), self.payload)

    def test_host_timezone_does_not_change_normalized_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            results = []
            for index, tz in enumerate(("UTC", "Pacific/Honolulu")):
                output = Path(folder) / f"run-{index}"
                environment = dict(os.environ, TZ=tz)
                subprocess.run([sys.executable, str(HERE / "normalize_timeline.py"), str(FIXTURE), str(output)],
                               check=True, capture_output=True, env=environment)
                results.append((output / "normalized.csv").read_bytes())
            self.assertEqual(results[0], results[1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
