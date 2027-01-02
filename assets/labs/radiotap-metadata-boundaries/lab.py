import struct
import sys

# Fixed, synthetic metadata prefixes: no IEEE 802.11 packet, radio or external input.
FLAGS, CHANNEL, SIGNAL = 1 << 1, 1 << 3, 1 << 5
KNOWN = FLAGS | CHANNEL | SIGNAL

def prefix(bits, field_bytes=b"", *, version=0, length=None, tail=b""):
    if length is None:
        length = 8 + len(field_bytes)
    return struct.pack("<BBHI", version, 0, length, bits) + field_bytes + tail

def review(data):
    if len(data) < 8:
        return ("header-short",)
    version, _, length, bits = struct.unpack_from("<BBHI", data)
    if version != 0:
        return ("unsupported-version",)
    if length < 8 or length > len(data):
        return ("header-length-review",)
    if bits & ~KNOWN:
        return ("unsupported-present-layout",)
    p, flags, channel, signal = 8, None, None, None
    for bit, alignment, fmt in ((FLAGS, 1, "<B"), (CHANNEL, 2, "<HH"), (SIGNAL, 1, "<b")):
        if not bits & bit:
            continue
        p += (-p) % alignment
        size = struct.calcsize(fmt)
        if p + size > length:
            return ("field-beyond-header",)
        fields = struct.unpack_from(fmt, data, p)
        if bit == FLAGS:
            flags = fields[0]
        elif bit == CHANNEL:
            channel = fields
        else:
            signal = fields[0]
        p += size
    if p != length:
        return ("unexplained-header-tail",)
    return ("decoded-prefix", flags, channel, signal, len(data) - length)

cases = [
    ("all-fields", prefix(KNOWN, bytes([0x10, 0]) + struct.pack("<HHb", 2412, 0x0080, -42), tail=b"XYZ"), ("decoded-prefix", 16, (2412, 128), -42, 3)),
    ("signal-only", prefix(SIGNAL, struct.pack("<b", -67)), ("decoded-prefix", None, None, -67, 0)),
    ("zero-signal", prefix(SIGNAL, b"\x00"), ("decoded-prefix", None, None, 0, 0)),
    ("no-fields", prefix(0), ("decoded-prefix", None, None, None, 0)),
    ("short-base", b"1234567", ("header-short",)),
    ("cut-header", prefix(SIGNAL, b"", length=9), ("header-length-review",)),
    ("underdeclared-header", prefix(SIGNAL, b"", length=7), ("header-length-review",)),
    ("field-past-declared-end", prefix(CHANNEL, b"\x00\x00", tail=b"XYZ"), ("field-beyond-header",)),
    ("extended-bitmap", prefix(1 << 31, b"\x00"*4), ("unsupported-present-layout",)),
    ("unknown-present-bit", prefix(1, b"\x00"*8), ("unsupported-present-layout",)),
    ("different-version", prefix(0, version=1), ("unsupported-version",)),
    ("unexplained-tail", prefix(0, b"\x00"), ("unexplained-header-tail",)),
]

print("CPython", ".".join(map(str, sys.version_info[:3])))
for name, item, want in cases:
    got = review(item)
    assert got == want, (name, got, want)
    print(name + ":", got)
print("PASS", len(cases), "known-answer prefix checks")
