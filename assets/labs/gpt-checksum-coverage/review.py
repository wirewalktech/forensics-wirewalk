#!/usr/bin/env python3
"""Closed synthetic GPT checksum scope model; no device, image or file inputs."""
import struct
import sys
import zlib


def checksum(b):
    return zlib.crc32(b) & 0xffffffff


# Invented logical geometry: 512-byte blocks, 128 x 128-byte entry array.
# Only selected header fields are modeled. Never use as a GPT generator/parser.
array = bytes(16384)
header = bytearray(512)
header[:8] = b'EFI PART'
struct.pack_into('<III', header, 8, 0x00010000, 92, 0)
struct.pack_into('<QQ', header, 24, 1, 4095)
struct.pack_into('<QQ', header, 40, 34, 4062)
struct.pack_into('<QIII', header, 72, 2, 128, 128, checksum(array))
struct.pack_into('<I', header, 16, checksum(header[:92]))


def check_header(raw):
    # The exact fixture's header size is known: this is not general validation.
    part = bytearray(raw[:92])
    recorded = struct.unpack_from('<I', part, 16)[0]
    part[16:20] = bytes(4)
    return recorded == checksum(part)


def check_array(raw, entries):
    return len(entries) == 16384 and struct.unpack_from('<I', raw, 88)[0] == checksum(entries)


def flip(raw, offset):
    output = bytearray(raw)
    output[offset] ^= 1
    return bytes(output)


def test(label, condition):
    if not condition:
        raise SystemExit('FAIL: '+label)
    print('PASS: '+label)


print('Python', sys.version.split()[0])
test('original header CRC matches', check_header(header))
test('original entry-array CRC matches', check_array(header, array))
test('bit change inside header coverage changes result', not check_header(flip(header, 56)))
test('bit change outside 92-byte header coverage does not change header CRC result', check_header(flip(header, 100)))
test('bit change in entry array fails array CRC while header remains unchanged', not check_array(header, flip(array, 900)) and check_header(header))
test('truncated array rejected before checksum comparison', not check_array(header, array[:-1]))
test('correct CRC does not certify entire containing logical block', check_header(header) and check_header(flip(header, 100)) and bytes(header) != flip(header, 100))
print('7/7 known-answer checks passed')
