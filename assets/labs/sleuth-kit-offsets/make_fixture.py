#!/usr/bin/env python3
"""Build an inert, deterministic MBR/FAT12 disk image for a local lab.

Accepts a new directory name only. Does not accept a device or input image.
The image contains one known allocated file, not real evidence.
"""
import hashlib
import pathlib
import struct
import sys

SECTOR = 512
DISK_SECTORS = 8192
START = 2048
LENGTH = 4096
FAT_SECTORS = 12
ROOT_ENTRIES = 224
ROOT_SECTORS = ROOT_ENTRIES * 32 // SECTOR
ROOT_START = 1 + 2 * FAT_SECTORS
DATA_START = ROOT_START + ROOT_SECTORS
PAYLOAD = b"Wirewalk synthetic fixture.\r\n"


def build_partition():
    """Create a small FAT12 volume without executing or using boot code."""
    volume = bytearray(LENGTH * SECTOR)
    # Standard jump bytes are followed by a label and a BPB; no executable
    # bootstrap routine is supplied.
    volume[0:3] = b"\xeb\x3c\x90"
    volume[3:11] = b"WWLAB   "
    struct.pack_into("<HBHBHHBHHHII", volume, 11,
                     SECTOR, 1, 1, 2, ROOT_ENTRIES, LENGTH, 0xf8,
                     FAT_SECTORS, 32, 64, START, 0)
    volume[36:39] = b"\x80\x00\x29"
    struct.pack_into("<I", volume, 39, 0x51414101)
    volume[43:54] = b"NO NAME    "
    volume[54:62] = b"FAT12   "
    volume[510:512] = b"\x55\xaa"
    # Reserved FAT entries and an end-of-chain entry for allocated cluster 2.
    for fat_start in (1, 1 + FAT_SECTORS):
        i = fat_start * SECTOR
        volume[i:i + 5] = b"\xf8\xff\xff\xff\x0f"
    entry = ROOT_START * SECTOR
    volume[entry:entry + 11] = b"KNOWN   TXT"
    volume[entry + 11] = 0x20  # archive bit
    written = (44 << 9) | (1 << 5) | 1  # fixed DOS date: 2024-01-01
    for date_offset in (16, 18, 24):
        struct.pack_into("<H", volume, entry + date_offset, written)
    struct.pack_into("<HI", volume, entry + 26, 2, len(PAYLOAD))
    volume[DATA_START * SECTOR:DATA_START * SECTOR + len(PAYLOAD)] = PAYLOAD
    return bytes(volume)


def build_disk(partition):
    if len(partition) != LENGTH * SECTOR:
        raise ValueError("Wrong partition length")
    disk = bytearray(DISK_SECTORS * SECTOR)
    # Single primary partition. CHS fields do not convey geometry in this lab;
    # the exercise uses the explicit LBA fields.
    struct.pack_into("<B3sB3sII", disk, 446,
                     0, b"\x00\x00\x00", 1, b"\x00\x00\x00", START, LENGTH)
    disk[510:512] = b"\x55\xaa"
    disk[START * SECTOR:(START + LENGTH) * SECTOR] = partition
    return bytes(disk)


def generate(output):
    output.mkdir(exist_ok=False)
    partition = build_partition()
    disk = build_disk(partition)
    for name, data in (("synthetic.img", disk), ("partition.img", partition)):
        with (output / name).open("xb") as f:
            f.write(data)
        print(f"{name}: {len(data)} bytes sha256={hashlib.sha256(data).hexdigest()}")
    print(f"primary partition: start_lba={START} sectors={LENGTH} "
          f"end_lba={START + LENGTH - 1} byte_start={START * SECTOR}")
    print("Only generated synthetic images; no source devices opened.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 make_fixture.py NEW_DIRECTORY")
    generate(pathlib.Path(sys.argv[1]))
