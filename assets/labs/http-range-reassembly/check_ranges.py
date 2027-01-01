"""Offline classification of fixed fictional single-part byte range evidence."""
from dataclasses import dataclass, replace
import hashlib
import re
import sys

@dataclass(frozen=True)
class Part:
    identity: str
    etag: str
    coding: str
    content_range: str
    data: bytes

def review(parts):
    """Narrow fixture policy; no network, HTTP parser, or transfer decoder."""
    if not parts:
        return ("empty", None)
    first = parts[0]
    # Strict intentionally narrow ASCII opaque-tag subset, no weak validators.
    if any(not re.fullmatch(r'"[A-Za-z0-9_-]+"', p.etag) for p in parts):
        return ("validator-unproven", None)
    if any((p.identity, p.etag, p.coding) != (first.identity, first.etag, first.coding) for p in parts):
        return ("representation-mismatch", None)
    total = None
    known = {}
    for p in parts:
        m = re.fullmatch(r"bytes ([0-9]+)-([0-9]+)/([0-9]+)", p.content_range)
        if not m:
            return ("unsupported-range", None)
        start, end, count = map(int, m.groups())
        if not 0 <= start <= end < count <= 64 or len(p.data) != end - start + 1:
            return ("invalid-extent", None)
        if total is not None and count != total:
            return ("inconsistent-length", None)
        total = count
        for i,b in enumerate(p.data, start):
            if i in known and known[i] != b:
                return ("overlap-conflict", None)
            known[i] = b
    if len(known) != total:
        return ("partial-coverage", None)
    return ("complete-coverage", hashlib.sha256(bytes(known[i] for i in range(total))).hexdigest())

def run():
    assert len(sys.argv) == 1, "No external input supported"
    a=Part("fixture-object-A", '"rev-1"', "identity", "bytes 0-3/8", b"abcd")
    b=replace(a, content_range="bytes 4-7/8", data=b"efgh")
    overlap=replace(a, content_range="bytes 2-5/8", data=b"cdef")
    expected_digest=hashlib.sha256(b"abcdefgh").hexdigest()
    known_cases=[
      ("empty", [], "empty"),
      ("ordered", [a,b], "complete-coverage"),
      ("reverse order", [b,a], "complete-coverage"),
      ("same overlap", [overlap,b,a], "complete-coverage"),
      ("duplicate identical", [a,a,b], "complete-coverage"),
      ("single half", [a], "partial-coverage"),
      ("hole", [replace(a,content_range="bytes 0-2/8",data=b"abc"),b], "partial-coverage"),
      ("missing first byte", [replace(a,content_range="bytes 1-3/8",data=b"bcd"),b], "partial-coverage"),
      ("weak tag", [replace(a,etag='W/"rev-1"'),b], "validator-unproven"),
      ("absent tag", [replace(a,etag=''),b], "validator-unproven"),
      ("changed tag", [a,replace(b,etag='"rev-2"')], "representation-mismatch"),
      ("changed resource", [a,replace(b,identity="fixture-object-B")], "representation-mismatch"),
      ("changed coding", [a,replace(b,coding="gzip")], "representation-mismatch"),
      ("unknown total", [a,replace(b,content_range="bytes 4-7/*")], "unsupported-range"),
      ("unknown unit", [a,replace(b,content_range="items 4-7/8")], "unsupported-range"),
      ("short body", [a,replace(b,data=b"efg")], "invalid-extent"),
      ("extent beyond total", [a,replace(b,content_range="bytes 5-8/8")], "invalid-extent"),
      ("different total", [a,replace(b,content_range="bytes 4-7/9")], "inconsistent-length"),
      ("conflicting overlap", [a,replace(overlap,data=b"cXef"),b], "overlap-conflict"),
    ]
    print(f"Python {sys.version.split()[0]}; fixed in-memory fixture")
    for label,parts,expected in known_cases:
        actual,digest=review(parts)
        if actual!=expected or (digest != (expected_digest if expected=="complete-coverage" else None)):
            raise AssertionError((label, actual, digest, expected))
        print(f"{label}: {actual}")
    print("combined synthetic bytes SHA-256:",expected_digest)
    print(f"PASS {len(known_cases)} known-answer cases")
if __name__=="__main__":
    run()
