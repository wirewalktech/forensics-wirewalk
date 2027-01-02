"""Closed in-memory RIFF/WAVE test; silent zero frames, no external input."""
import hashlib
import io
import struct
import wave

def chunk(tag, payload):
    return tag + struct.pack('<I', len(payload)) + payload + b'\0' * (len(payload) % 2)

def make_wave(extra=b''):
    out = io.BytesIO()
    with wave.open(out, 'wb') as w:
        w.setparams((1, 2, 8000, 0, 'NONE', 'not compressed'))
        w.writeframes(b'\0' * 16)
    raw = out.getvalue()
    body = raw[8:12] + extra + raw[12:]
    return b'RIFF' + struct.pack('<I', len(body)) + body

def digest(data):
    return hashlib.sha256(data).hexdigest()

def bounds(raw):
    if len(raw) < 12 or raw[:4] != b'RIFF' or raw[8:12] != b'WAVE':
        raise ValueError('not the bounded RIFF/WAVE form')
    end = 8 + struct.unpack_from('<I', raw, 4)[0]
    if end != len(raw):
        raise ValueError('RIFF extent disagrees with supplied byte length')
    pos = 12
    items = []
    while pos < end:
        if pos + 8 > end:
            raise ValueError('partial chunk header')
        name, size = struct.unpack_from('<4sI', raw, pos)
        start = pos + 8
        stop = start + size
        nxt = stop + (size % 2)
        if nxt > end:
            raise ValueError('partial chunk or pad')
        items.append((name.decode('ascii'), start, stop, nxt))
        pos = nxt
    return items

def inspect(raw):
    with wave.open(io.BytesIO(raw), 'rb') as reader:
        return (reader.getnchannels(), reader.getsampwidth(),
                reader.getframerate(), reader.getnframes(),
                reader.readframes(reader.getnframes()))

plain = make_wave()
annotated = make_wave(chunk(b'JUNK', b'abc'))
a, b = inspect(plain), inspect(annotated)
checks = [
 ('plain container length', len(plain), 60),
 ('annotated container length', len(annotated), 72),
 ('plain chunks', bounds(plain), [('fmt ',20,36,36),('data',44,60,60)]),
 ('annotated chunks', bounds(annotated), [('JUNK',20,23,24),('fmt ',32,48,48),('data',56,72,72)]),
 ('declared format and frame count', a[:4], (1,2,8000,8)),
 ('decoded results equal', a == b, True),
 ('read byte count', len(a[4]), 16),
 ('whole-file hashes differ', digest(plain) != digest(annotated), True),
 ('sample-byte hashes match', digest(a[4]) == digest(b[4]), True),
]
short = plain[:-2]
with wave.open(io.BytesIO(short), 'rb') as r:
    checks.extend([('truncated header-reported frame count', r.getnframes(), 8),
                   ('truncated bytes actually read', len(r.readframes(8)), 14)])
try:
    bounds(short)
except ValueError as exc:
    checks.append(('strict extent failure', str(exc), 'RIFF extent disagrees with supplied byte length'))
else:
    raise AssertionError('unexpected truncated extent acceptance')
for label, observed, expected in checks:
    assert observed == expected, (label, observed, expected)
    print(f'PASS {label}: {observed}')
print(f'{len(checks)} known-answer checks passed')
