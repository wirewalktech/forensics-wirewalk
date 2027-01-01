#!/usr/bin/env python3
"""Closed, synthetic UTF-8 coordinate exercise; no files or external input."""
import io, hashlib, sys
source = "A\r\n café\rB\n".encode("utf-8")
literal = source.decode("utf-8", errors="strict")
with io.TextIOWrapper(io.BytesIO(source), encoding="utf-8", newline=None) as f:
    normalized=f.read()
def digest(b): return hashlib.sha256(b).hexdigest()
claims=[
 ("source byte length", len(source), 12),
 ("literal code point count", len(literal), 11),
 ("normalized code point count", len(normalized), 10),
 ("native line ending byte sequences", source.hex(), "410d0a20636166c3a90d420a"),
 ("literal byte span (4,9)", source[4:9].decode("utf-8"), "café"),
 ("literal text index", literal.index("café"), 4),
 ("normalized text index", normalized.index("café"), 3),
 ("wrong byte span derived from text indices", source[3:7], b" caf"),
 ("source digest differs from normalized derivative", digest(source) != digest(normalized.encode("utf-8")), True),
 ("target digest matches independently encoded excerpt", digest(source[4:9]) == digest("café".encode("utf-8")), True),
]
try:
    source[8:9].decode("utf-8",errors="strict")
except UnicodeDecodeError:
    split_rejected=True
else:
    split_rejected=False
claims.append(("split multibyte sequence rejected",split_rejected,True))
print("CPython",sys.version.split()[0])
for label, actual, expected in claims:
    if actual != expected: raise AssertionError((label,actual,expected))
    print(f"{label}: {actual!r}")
print("source SHA-256:",digest(source))
print("normalized derivative SHA-256:",digest(normalized.encode("utf-8")))
print(f"PASS {len(claims)}/{len(claims)} known-answer assertions")
