#!/usr/bin/env python3
"""Closed teaching fixture: no external input, no file extraction or source device access."""
import gzip
import hashlib
import struct
import sys
import zlib

A = b'record A\n'
B = b'record B\n'

def member(data):
    return gzip.compress(data, mtime=0)

def inventory(buffer):
    offset = 0
    rows = []
    while offset < len(buffer):
        stream = zlib.decompressobj(wbits=31)
        payload = stream.decompress(buffer[offset:], 128)
        if not stream.eof or stream.unconsumed_tail:
            raise ValueError('incomplete member or classroom limit')
        end = len(buffer) - len(stream.unused_data)
        if end <= offset:
            raise ValueError('invalid member extent')
        crc, size = struct.unpack('<II', buffer[end-8:end])
        if (crc, size) != (zlib.crc32(payload), len(payload) % (2**32)):
            raise ValueError('trailer mismatch')
        rows.append((offset, end, len(payload), hashlib.sha256(payload).hexdigest(), payload))
        offset = end
    return rows

def rejected(blob):
    try:
        inventory(blob)
    except (zlib.error, ValueError):
        return True
    return False

def main():
    a, b = member(A), member(B)
    blob = a + b
    rows = inventory(blob)
    rejoined = b''.join(row[4] for row in rows)
    corrupt = b[:-8] + bytes([b[-8] ^ 1]) + b[-7:]
    size_bad = b[:-4] + bytes([b[-4] ^ 1]) + b[-3:]
    same_payload = member(A+B)
    tests = {
        'two members': len(rows) == 2,
        'first extent exact': rows[0][:3] == (0, len(a), len(A)),
        'second extent exact': rows[1][:3] == (len(a), len(blob), len(B)),
        'payload reconstruction': rejoined == A+B,
        'gzip aggregate output': gzip.decompress(blob) == rejoined,
        'one-shot zlib first member only': zlib.decompress(blob, wbits=31) == A,
        'same derivative different container': gzip.decompress(same_payload) == rejoined and hashlib.sha256(same_payload).digest() != hashlib.sha256(blob).digest(),
        'second member CRC error': rejected(a + corrupt),
        'second member size error': rejected(a + size_bad),
        'second member truncated': rejected(a + b[:-3]),
        'suffix rejected by strict exercise': rejected(blob + b'TAIL'),
        'empty valid member retained': len(inventory(member(b'') + a)) == 2,
    }
    print('Python', sys.version.split()[0], 'zlib runtime', zlib.ZLIB_RUNTIME_VERSION)
    for row in rows:
        print(f'extent [{row[0]},{row[1]}) expanded={row[2]} sha256={row[3]}')
    for label, result in tests.items():
        print(('PASS' if result else 'FAIL'), label)
    print(f'{sum(tests.values())}/{len(tests)} assertions')
    if not all(tests.values()):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
