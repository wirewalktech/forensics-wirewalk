#!/usr/bin/env python3
"""Generate and inspect two fixed, inert capture fixtures. No network I/O.

Only the exact teaching subset is supported. This is not a production PCAP
reader, dissector, capture tool, packet sender, or evidence acquisition utility.
The command accepts a new local output directory, never a source capture.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

EPOCH_SECONDS = 1704067200  # Synthetic 2024-01-01T00:00:00Z, not a capture date.


def require(ok, message):
    if not ok:
        raise ValueError(message)


def synthetic_frame(length, marker):
    # Locally administered synthetic MACs and an experimental EtherType.
    # Inert marker bytes: no IP, transport or application protocol.
    header = bytes.fromhex("02000000000202000000000188b5")
    return header + bytes([marker]) * (length - len(header))


def build_pcap():
    out = struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 64, 1)
    for usec, length, marker in [(100000, 60, 65),
                                  (300000, 100, 66),
                                  (200000, 96, 67)]:
        data = synthetic_frame(length, marker)[:64]
        out += struct.pack("<IIII", EPOCH_SECONDS, usec, len(data), length) + data
    return out


def block(kind, body):
    total = 12 + len(body)
    require(total % 4 == 0, "unaligned block")
    return struct.pack("<II", kind, total) + body + struct.pack("<I", total)


def interface(snaplen, digits):
    # Option code 9: decimal timestamp resolution. End option included.
    options = struct.pack("<HHB3xHH", 9, 1, digits, 0, 0)
    return block(1, struct.pack("<HHI", 1, 0, snaplen) + options)


def enhanced_packet(interface_id, ticks, data, original_length):
    pad = b"\x00" * (-len(data) % 4)
    header = struct.pack("<IIIII", interface_id, ticks >> 32,
                         ticks & 0xFFFFFFFF, len(data), original_length)
    return block(6, header + data + pad)


def build_pcapng():
    out = block(0x0A0D0D0A, struct.pack("<IHHq", 0x1A2B3C4D, 1, 0, -1))
    out += interface(64, 6) + interface(128, 9)
    out += enhanced_packet(0, EPOCH_SECONDS * 10**6 + 100000,
                           synthetic_frame(60, 65), 60)
    out += enhanced_packet(0, EPOCH_SECONDS * 10**6 + 300000,
                           synthetic_frame(100, 66)[:64], 100)
    # One record with precision beyond a microsecond, and earlier than record 2.
    out += enhanced_packet(1, EPOCH_SECONDS * 10**9 + 200000123,
                           synthetic_frame(96, 67), 96)
    return out


def record(number, iface, ticks, digits, caplen, origlen, snaplen):
    require(0 < caplen <= snaplen and caplen <= origlen, "invalid fixture lengths")
    seconds, fraction = divmod(ticks, 10**digits)
    return {
        "record": number, "interface": iface, "timestamp_ticks": ticks,
        "ticks_per_second": 10**digits,
        "epoch_seconds": f"{seconds}.{fraction:0{digits}d}",
        "captured_bytes": caplen, "original_bytes": origlen,
        "omitted_record_bytes": origlen - caplen,
    }


def parse_pcap(data):
    require(len(data) >= 24, "short pcap header")
    magic, major, minor, r1, r2, snaplen, link = struct.unpack_from("<IHHIIII", data)
    require((magic, major, minor, r1, r2, snaplen, link)
            == (0xA1B2C3D4, 2, 4, 0, 0, 64, 1),
            "unsupported pcap fixture header")
    pos = 24
    rows = []
    while pos < len(data):
        require(len(data) - pos >= 16, "short pcap record header")
        sec, usec, caplen, origlen = struct.unpack_from("<IIII", data, pos)
        require(usec < 10**6, "invalid timestamp fraction")
        pos += 16
        require(caplen <= len(data) - pos, "short pcap record data")
        rows.append(record(len(rows) + 1, "file-scope", sec * 10**6 + usec,
                           6, caplen, origlen, snaplen))
        pos += caplen
    return rows


def parse_pcapng(data):
    pos = 0
    interfaces = []
    rows = []
    while pos < len(data):
        require(len(data) - pos >= 12, "short pcapng block")
        kind, total = struct.unpack_from("<II", data, pos)
        require(12 <= total <= len(data) - pos and total % 4 == 0,
                "invalid pcapng block size")
        require(struct.unpack_from("<I", data, pos + total - 4)[0] == total,
                "mismatched pcapng trailing length")
        body = data[pos + 8:pos + total - 4]
        if kind == 0x0A0D0D0A:
            require(pos == 0 and body == struct.pack("<IHHq", 0x1A2B3C4D, 1, 0, -1),
                    "unsupported pcapng section")
        else:
            require(pos > 0, "missing section header")
            if kind == 1:
                require(not rows and len(body) == 20, "unsupported interface block")
                link, reserved, snaplen = struct.unpack_from("<HHI", body)
                code, length, digits, end, endlen = struct.unpack_from("<HHB3xHH", body, 8)
                require(link == 1 and reserved == 0 and snaplen in (64, 128)
                        and (code, length, end, endlen) == (9, 1, 0, 0)
                        and digits in (6, 9), "unsupported fixture interface")
                interfaces.append((snaplen, digits))
            elif kind == 6:
                require(len(body) >= 20, "short enhanced packet header")
                iface, high, low, caplen, origlen = struct.unpack_from("<IIIII", body)
                require(iface < len(interfaces), "unknown interface ID")
                snaplen, digits = interfaces[iface]
                require(len(body) == 20 + ((caplen + 3) & ~3),
                        "packet data length or options outside fixture scope")
                rows.append(record(len(rows) + 1, iface, (high << 32) | low,
                                   digits, caplen, origlen, snaplen))
            else:
                raise ValueError("unsupported pcapng block type")
        pos += total
    require(len(interfaces) == 2, "expected two fixture interfaces")
    return rows


def summarize(data, rows):
    nanos = [r["timestamp_ticks"] * (10**9 // r["ticks_per_second"]) for r in rows]
    return {
        "sha256": hashlib.sha256(data).hexdigest(),
        "file_bytes": len(data),
        "records": len(rows),
        "captured_bytes": sum(r["captured_bytes"] for r in rows),
        "original_bytes": sum(r["original_bytes"] for r in rows),
        "truncated_records": sum(r["omitted_record_bytes"] > 0 for r in rows),
        "omitted_record_bytes": sum(r["omitted_record_bytes"] for r in rows),
        "timestamp_regressions": sum(b < a for a, b in zip(nanos, nanos[1:])),
        "earliest_to_latest_nanoseconds": max(nanos) - min(nanos),
        "rows": rows,
    }


def generate():
    pcap, pcapng = build_pcap(), build_pcapng()
    return {
        "synthetic.pcap": pcap,
        "synthetic.pcapng": pcapng,
    }, {
        "dataset": "Fixed synthetic frames; no observed network activity",
        "pcap": summarize(pcap, parse_pcap(pcap)),
        "pcapng": summarize(pcapng, parse_pcapng(pcapng)),
        "capture_loss": "not measured",
        "clock_accuracy": "not measured",
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output_dir", type=Path, help="a new local output directory")
    args = cli.parse_args()
    artifacts, report = generate()
    args.output_dir.mkdir()  # Refuses an existing directory; no overwrites.
    for name, data in artifacts.items():
        with (args.output_dir / name).open("xb") as fh:
            fh.write(data)
    result = json.dumps(report, indent=2, sort_keys=True) + "\n"
    with (args.output_dir / "report.json").open("x", encoding="utf-8", newline="\n") as fh:
        fh.write(result)
    for key in ("pcap", "pcapng"):
        row = report[key]
        print(f"{key}: records={row['records']} captured={row['captured_bytes']} "
              f"original={row['original_bytes']} truncated={row['truncated_records']} "
              f"omitted={row['omitted_record_bytes']} "
              f"time_regressions={row['timestamp_regressions']}")
        print(f"  bytes={row['file_bytes']} sha256={row['sha256']}")
        for r in row["rows"]:
            print(f"  #{r['record']} interface={r['interface']} "
                  f"epoch={r['epoch_seconds']} captured={r['captured_bytes']} "
                  f"original={r['original_bytes']}")
    print("Capture loss and clock accuracy: not measured (synthetic fixture)")


if __name__ == "__main__":
    main()
