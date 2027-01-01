"""Closed ECMA-119 field-extract teaching exercise; no filesystem parser or input paths."""
import hashlib

SECTOR = 2048

def pair(value, width):
    return value.to_bytes(width, "little") + value.to_bytes(width, "big")

def model(blocks=40, block_size=2048):
    # Deliberately incomplete descriptor specimens, not a mountable filesystem.
    raw = bytearray(40 * SECTOR)
    start = 16 * SECTOR
    raw[start:start+7] = b"\x01CD001\x01"
    raw[start+40:start+72] = b"LESSON_01".ljust(32, b" ")
    raw[start+80:start+88] = pair(blocks, 4)
    raw[start+128:start+132] = pair(block_size, 2)
    raw[17*SECTOR:17*SECTOR+7] = b"\xffCD001\x01"
    return bytes(raw)

def inspect(blob):
    start = 16 * SECTOR
    if len(blob) < start + SECTOR:
        return "descriptor-sector-truncated", None
    d = blob[start:start+SECTOR]
    if d[:7] != b"\x01CD001\x01":
        return "primary-not-at-fixture-offset", None
    blocks_l, blocks_b = (int.from_bytes(d[80:84], "little"),
                           int.from_bytes(d[84:88], "big"))
    size_l, size_b = (int.from_bytes(d[128:130], "little"),
                       int.from_bytes(d[130:132], "big"))
    fields = (blocks_l, blocks_b, size_l, size_b)
    if blocks_l != blocks_b or size_l != size_b:
        return "both-order-disagreement", fields
    if not blocks_l or size_l not in (512, 1024, 2048):
        return "unsupported-dimension", fields
    if len(blob) < 18 * SECTOR:
        return "terminator-sector-truncated", fields
    if blob[17*SECTOR:17*SECTOR+7] != b"\xffCD001\x01":
        return "fixture-terminator-missing", fields
    if blocks_l * size_l > len(blob):
        return "declared-volume-exceeds-specimen", fields
    if blocks_l * size_l < len(blob):
        return "specimen-extends-beyond-declared-volume", fields
    return "selected-fields-agree", fields

def replace(blob, off, data):
    return blob[:off] + data + blob[off+len(data):]

base = model()
start = 16 * SECTOR
tests = [
    ("equal declared extent specimen", base, ("selected-fields-agree", (40,40,2048,2048))),
    ("32-bit second copy disagrees", replace(base, start+84, (41).to_bytes(4,"big")),
     ("both-order-disagreement", (40,41,2048,2048))),
    ("16-bit second copy disagrees", replace(base, start+130, (1024).to_bytes(2,"big")),
     ("both-order-disagreement", (40,40,2048,1024))),
    ("alternate unit, equal byte extent", model(80,1024),
     ("selected-fields-agree", (80,80,1024,1024))),
    ("zero count", model(0), ("unsupported-dimension", (0,0,2048,2048))),
    ("declared extent longer", model(41), ("declared-volume-exceeds-specimen", (41,41,2048,2048))),
    ("declared extent shorter", model(39), ("specimen-extends-beyond-declared-volume", (39,39,2048,2048))),
    ("primary magic changed", replace(base,start+1,b"INVALID"[:5]),
     ("primary-not-at-fixture-offset", None)),
    ("primary sector truncated", base[:start+SECTOR-1], ("descriptor-sector-truncated", None)),
    ("terminator sector truncated", base[:18*SECTOR-1], ("terminator-sector-truncated", (40,40,2048,2048))),
    ("terminator magic missing", replace(base,17*SECTOR+1,b"ABCDE"),
     ("fixture-terminator-missing", (40,40,2048,2048))),
]
print("Closed descriptor fragment exercise; no image mounted")
print("base sha256=" + hashlib.sha256(base).hexdigest())
for name, specimen, expected in tests:
    actual = inspect(specimen)
    if actual != expected:
        raise SystemExit(f"FAIL {name}: got {actual}, want {expected}")
    print(f"PASS {name}: {actual[0]}")
print(f"{len(tests)}/{len(tests)} known-answer checks passed")
