"""Known-answer and negative controls for the fixed synthetic packet lab."""
import struct
import unittest
from packet_fixture import build_pcap, build_pcapng, generate, parse_pcap, parse_pcapng


class PacketFixtureTests(unittest.TestCase):
    def test_pcap(self):
        rows = parse_pcap(build_pcap())
        self.assertEqual([r["captured_bytes"] for r in rows], [60, 64, 64])
        self.assertEqual([r["original_bytes"] for r in rows], [60, 100, 96])
        self.assertEqual([r["epoch_seconds"] for r in rows],
                         ["1704067200.100000", "1704067200.300000", "1704067200.200000"])

    def test_pcapng(self):
        rows = parse_pcapng(build_pcapng())
        self.assertEqual([r["interface"] for r in rows], [0, 0, 1])
        self.assertEqual([r["captured_bytes"] for r in rows], [60, 64, 96])
        self.assertEqual([r["ticks_per_second"] for r in rows], [10**6, 10**6, 10**9])
        self.assertEqual(rows[-1]["epoch_seconds"], "1704067200.200000123")

    def test_summaries(self):
        _, report = generate()
        for name, captured, omitted, truncated in [
                ("pcap", 188, 68, 2), ("pcapng", 220, 36, 1)]:
            obj = report[name]
            self.assertEqual((obj["records"], obj["captured_bytes"], obj["original_bytes"],
                              obj["omitted_record_bytes"], obj["truncated_records"],
                              obj["timestamp_regressions"], obj["earliest_to_latest_nanoseconds"]),
                             (3, captured, 256, omitted, truncated, 1, 200_000_000))
        self.assertEqual(report["capture_loss"], "not measured")

    def test_pcap_short_data(self):
        with self.assertRaisesRegex(ValueError, "short pcap record data"):
            parse_pcap(build_pcap()[:-1])

    def test_pcap_bad_time(self):
        corrupted = bytearray(build_pcap())
        struct.pack_into("<I", corrupted, 28, 1_000_000)
        with self.assertRaisesRegex(ValueError, "invalid timestamp fraction"):
            parse_pcap(corrupted)

    def test_pcapng_trailer(self):
        corrupted = bytearray(build_pcapng())
        corrupted[-1] ^= 1
        with self.assertRaisesRegex(ValueError, "mismatched pcapng trailing length"):
            parse_pcapng(corrupted)

    def test_pcapng_unknown_interface(self):
        corrupted = bytearray(build_pcapng())
        # 28-byte SHB + two 32-byte IDBs = first EPB at offset 92.
        struct.pack_into("<I", corrupted, 100, 99)
        with self.assertRaisesRegex(ValueError, "unknown interface ID"):
            parse_pcapng(corrupted)

    def test_deterministic(self):
        self.assertEqual(generate(), generate())


if __name__ == "__main__":
    unittest.main()
