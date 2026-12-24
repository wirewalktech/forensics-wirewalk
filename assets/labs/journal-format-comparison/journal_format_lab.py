#!/usr/bin/env python3
"""Compare journal representations with a tiny, wholly synthetic dataset.

No live journal, socket, network, source collection, or service operation.
Requires Python 3 and systemd journalctl + systemd-journal-remote.
Run without privilege in an isolated lab; output directory must not exist.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess


def textfield(key, value):
    return key.encode("ascii") + b"=" + value.encode("utf-8") + b"\n"


def binaryfield(key, value):
    return key.encode("ascii") + b"\n" + struct.pack("<Q", len(value)) + value + b"\n"


def fixture():
    # Fictional boot ID and clock data identify this test corpus only.
    def entry(index, fields):
        return (
            textfield("__REALTIME_TIMESTAMP", str(1798110000000000 + index * 1000000))
            + textfield("__MONOTONIC_TIMESTAMP", str(index * 1000000))
            + textfield("_BOOT_ID", "d00df00dd00df00dd00df00dd00df00d")
            + textfield("LAB_DATASET", "WIREWALK-SYNTHETIC-2026-12-24")
            + fields + b"\n"
        )
    return (
        entry(1, textfield("MESSAGE", "Training fixture: A")
              + textfield("LAB_CLASS", "ordinary"))
        + entry(2, textfield("MESSAGE", "Training fixture: B")
                + textfield("LAB_CLASS", "long")
                + textfield("LAB_LONG", "L" * 5000))
        + entry(3, textfield("MESSAGE", "Training fixture: C")
                + textfield("LAB_CLASS", "structured")
                + textfield("LAB_TAG", "first") + textfield("LAB_TAG", "second")
                + binaryfield("LAB_BYTES", b"A\x00\nB"))
    )


def run(command, destination=None):
    result = subprocess.run(command, capture_output=True, check=True, timeout=30)
    if destination is not None:
        destination.write_bytes(result.stdout)
    return result


def require(condition, label):
    if not condition:
        raise RuntimeError("FAIL: " + label)
    print("PASS: " + label)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--remote", default="/usr/lib/systemd/systemd-journal-remote",
                    help="path to the distribution-provided journal-remote")
    ap.add_argument("output", type=Path, help="new, nonexistent output directory")
    args = ap.parse_args()
    output = args.output.resolve()
    output.mkdir(mode=0o700)  # fail closed if it exists; never overwrite source
    source = output / "synthetic-input.export"
    source.write_bytes(fixture())
    before = hashlib.sha256(source.read_bytes()).hexdigest()
    native = output / "synthetic-import.journal"
    print("Python " + __import__("platform").python_version())
    print("journalctl: " + run(["journalctl", "--version"]).stdout.decode().splitlines()[0])
    print("journal-remote: " + run([args.remote, "--version"]).stdout.decode().splitlines()[0])
    # Local filename input only; explicit fresh output file; no listener or URL.
    imported = run([args.remote, "--output=" + str(native), str(source)])
    if imported.stdout:
        (output / "import-stdout.txt").write_bytes(imported.stdout)
    (output / "import-stderr.txt").write_bytes(imported.stderr)
    verify = run(["journalctl", "--file=" + str(native), "--verify"])
    (output / "verify.txt").write_bytes(verify.stdout + verify.stderr)
    print("journalctl --verify exit: " + str(verify.returncode))
    base = ["journalctl", "--file=" + str(native), "--no-pager"]
    run(base + ["-o", "json"], output / "default.jsonl")
    run(base + ["--all", "-o", "json"], output / "all.jsonl")
    run(base + ["-o", "export"], output / "native-export.bin")
    run(base + ["--utc", "-o", "short-iso-precise"], output / "review.txt")

    def by_class(name):
        rows = [json.loads(line) for line in (output / name).read_bytes().splitlines()]
        indexed = {row["LAB_CLASS"]: row for row in rows}
        require(len(rows) == 3 and set(indexed) == {"ordinary", "long", "structured"}
                and all(row["LAB_DATASET"] == "WIREWALK-SYNTHETIC-2026-12-24"
                        for row in rows), name + " has all three fixture records")
        return indexed

    default = by_class("default.jsonl")
    full = by_class("all.jsonl")
    require("LAB_LONG" in default["long"] and default["long"]["LAB_LONG"] is None,
            "default JSON long field is present as null")
    require(full["long"]["LAB_LONG"] == "L" * 5000,
            "--all JSON retains the 5000-byte long value")
    require("LAB_LONG" not in full["ordinary"], "absent field remains absent")
    for label, rows in (("default JSON", default), ("--all JSON", full)):
        require(sorted(rows["structured"]["LAB_TAG"]) == ["first", "second"],
                label + " retains two tag values")
        require(rows["structured"]["LAB_BYTES"] == [65, 0, 10, 66],
                label + " retains the four raw bytes")
    stream = (output / "native-export.bin").read_bytes()
    require(textfield("LAB_LONG", "L" * 5000) in stream,
            "native export contains entire long field")
    require(binaryfield("LAB_BYTES", b"A\x00\nB") in stream,
            "native export contains length-prefixed binary field")
    require(all(textfield("LAB_TAG", value) in stream for value in ("first", "second")),
            "native export contains both tag values")
    text = (output / "review.txt").read_text()
    require(len(text.splitlines()) == 3 and "LAB_LONG" not in text
            and "LAB_BYTES" not in text and "L" * 5000 not in text,
            "short text has three messages but not custom field payloads")
    require(hashlib.sha256(source.read_bytes()).hexdigest() == before,
            "synthetic input bytes unchanged")
    print("Synthetic input SHA-256: " + before)
    print("All 14 fixture assertions passed.")
    print("Outputs retained in the new lab directory; not live evidence.")


if __name__ == "__main__":
    main()
