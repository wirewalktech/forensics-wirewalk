#!/usr/bin/env python3
"""Closed PNG structural check on one generated 1x1 classroom image."""
import struct
import zlib
import hashlib
import platform
SIG = b"\x89PNG\r\n\x1a\n"

def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))

def inventory(buf):
    if not buf.startswith(SIG):
        raise ValueError("signature")
    offset = 8
    out = []
    while offset < len(buf):
        if len(buf) - offset < 12:
            raise ValueError("truncated")
        n, kind = struct.unpack_from(">I4s", buf, offset)
        end = offset + 12 + n
        if end > len(buf):
            raise ValueError("truncated")
        data = buf[offset+8:end-4]
        crc = struct.unpack_from(">I", buf, end-4)[0]
        out.append((offset, kind, data, crc == (zlib.crc32(kind+data) & 0xffffffff)))
        offset = end
        if kind == b"IEND":
            if offset != len(buf):
                raise ValueError("trailing")
            return out
    raise ValueError("missing IEND")

def rejects(buf, expected):
    try:
        inventory(buf)
    except ValueError as e:
        return str(e) == expected
    return False

def main():
    # Grayscale, 8-bit, one pixel; filter byte 0 followed by sample 0.
    sample = SIG + chunk(b"IHDR", struct.pack(">IIBBBBB", 1,1,8,0,0,0,0))
    sample += chunk(b"tEXt", b"Comment\0classroom-blue")
    sample += chunk(b"IDAT", zlib.compress(b"\x00\x00"))
    sample += chunk(b"tEXt", b"Comment\0classroom-red") + chunk(b"IEND", b"")
    rows = inventory(sample)
    texts = [(o, p.partition(b"\0")[0], p.partition(b"\0")[2]) for o,k,p,ok in rows if k==b"tEXt"]
    damaged = bytearray(sample)
    damaged[texts[0][0]+8+8] ^= 1  # synthetic fixture damage, not a real image
    tests = [
        ("types preserve file sequence", [k for _,k,_,_ in rows] == [b"IHDR",b"tEXt",b"IDAT",b"tEXt",b"IEND"]),
        ("all original chunk CRCs match", all(ok for *_,ok in rows)),
        ("two same-key text chunks", [x[1:] for x in texts] == [(b"Comment",b"classroom-blue"), (b"Comment",b"classroom-red")]),
        ("dict collapses same-key items", len({k:v for _,k,v in texts}) == 1),
        ("classroom damage caught by CRC", [ok for *_,ok in inventory(bytes(damaged))] == [True,False,True,True,True]),
        ("file bytes changed", hashlib.sha256(sample).digest() != hashlib.sha256(damaged).digest()),
        ("truncated final chunk rejected", rejects(sample[:-1], "truncated")),
        ("missing IEND rejected", rejects(sample[:-12], "missing IEND")),
        ("trailing data distinguished", rejects(sample+b"x", "trailing")),
    ]
    print("CPython", platform.python_version())
    print("Synthetic PNG SHA-256:", hashlib.sha256(sample).hexdigest())
    for desc, passed in tests:
        if not passed:
            raise AssertionError(desc)
        print("PASS", desc)
    print("9/9 known-answer checks passed")
if __name__ == "__main__":
    main()
