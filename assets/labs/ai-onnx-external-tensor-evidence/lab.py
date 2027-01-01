"""Closed synthetic inventory; never reads a model or supplied path."""
from hashlib import sha256
BLOBS = {"part-a.bin": b"ABCDEFGH", "part-b.bin": b"IJKLMNOP"}
APPROVED = {name: sha256(data).hexdigest() for name, data in BLOBS.items()}

def classify(row, blobs=BLOBS):
    location, offset, length = row
    if location not in APPROVED:
        return "not-approved"
    if location not in blobs:
        return "missing"
    data = blobs[location]
    if sha256(data).hexdigest() != APPROVED[location]:
        return "file-digest-mismatch"
    if offset is None or length is None:
        return "unresolved-extent"
    if not all(type(x) is int and x >= 0 for x in (offset, length)):
        return "invalid-extent"
    if offset > len(data) or length > len(data) - offset:
        return "out-of-bounds"
    if length == 0:
        return "empty-review"
    return f"covered:{data[offset:offset+length].hex()}"

checks = [
    (("part-a.bin", 0, 4), BLOBS, "covered:41424344"),
    (("part-a.bin", 4, 4), BLOBS, "covered:45464748"),
    (("part-b.bin", 2, 3), BLOBS, "covered:4b4c4d"),
    (("part-b.bin", 0, 8), BLOBS, "covered:494a4b4c4d4e4f50"),
    (("part-a.bin", 7, 2), BLOBS, "out-of-bounds"),
    (("part-a.bin", 9, 0), BLOBS, "out-of-bounds"),
    (("part-a.bin", 8, 0), BLOBS, "empty-review"),
    (("part-a.bin", -1, 1), BLOBS, "invalid-extent"),
    (("part-a.bin", True, 1), BLOBS, "invalid-extent"),
    (("part-a.bin", 0, None), BLOBS, "unresolved-extent"),
    (("part-b.bin", None, 1), BLOBS, "unresolved-extent"),
    (("part-c.bin", 0, 1), BLOBS, "not-approved"),
    (("part-b.bin", 0, 1), {"part-a.bin": BLOBS["part-a.bin"]}, "missing"),
    (("part-a.bin", 0, 4), {**BLOBS, "part-a.bin": b"ABCDxxxx"}, "file-digest-mismatch"),
]
for i, (row, blobs, expected) in enumerate(checks, 1):
    result = classify(row, blobs)
    assert result == expected, (i, result)
    print(f"case {i:02}: {result}")
print(f"PASS {len(checks)} closed inventory checks; no ONNX parser or model")
