"""Closed, deliberately limited safetensors-like U8/F32 byte-coverage exercise."""
import json, struct, math

def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate-key")
        result[k] = v
    return result

def examine(blob):
    if len(blob) < 8:
        return "short-prefix"
    n = struct.unpack("<Q", blob[:8])[0]
    if n > 4096 or n > len(blob) - 8:   # classroom bound, not format limit
        return "header-length"
    raw = blob[8:8+n]
    if not raw.startswith(b"{"):
        return "header-start"
    try:
        h = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    except (UnicodeError, ValueError) as e:
        return "duplicate-key" if str(e) == "duplicate-key" else "header-json"
    if type(h) is not dict:
        return "header-json"
    payload = blob[8+n:]
    intervals = []
    for name, desc in h.items():
        if name == "__metadata__":
            if type(desc) is not dict or not all(type(v) is str for v in desc.values()):
                return "metadata-value"
            continue
        if type(desc) is not dict or set(desc) != {"dtype", "shape", "data_offsets"}:
            return "unsupported-profile"
        dtype, shape, offsets = (desc[k] for k in ("dtype", "shape", "data_offsets"))
        if type(dtype) is not str or dtype not in {"U8", "F32"}:
            return "unsupported-profile"
        if type(shape) is not list or not all(type(x) is int and 0 <= x <= 32 for x in shape):
            return "unsupported-profile"
        if type(offsets) is not list or len(offsets) != 2 or not all(type(x) is int for x in offsets):
            return "unsupported-profile"
        a, b = offsets
        if not 0 <= a <= b <= len(payload):
            return "offset-range"
        if b - a != math.prod(shape) * {"U8": 1, "F32": 4}[dtype]:
            return "size-mismatch"
        intervals.append((a, b))
    cursor = 0
    for a, b in sorted(intervals):
        if a != cursor:
            return "gap-or-overlap"
        cursor = b
    if cursor != len(payload):
        return "unindexed-tail"
    return "bounded-coverage"

def tensor(dtype, shape, a, b):
    return {"dtype": dtype, "shape": shape, "data_offsets": [a,b]}

def pack(header, payload=b"\0" * 8):
    raw = header if type(header) is bytes else json.dumps(header, separators=(",", ":")).encode()
    return struct.pack("<Q", len(raw)) + raw + payload

clean = {"marker": tensor("U8", [4], 0, 4), "value": tensor("F32", [], 4, 8)}
cases = [
    ("contiguous", pack(clean), "bounded-coverage"),
    ("empty-tensor", pack({"empty": tensor("F32",[0],0,0),**clean}), "bounded-coverage"),
    ("metadata-strings", pack({**clean,"__metadata__":{"note":"fiction"}}), "bounded-coverage"),
    ("short", b"123", "short-prefix"),
    ("header-extends-file", struct.pack("<Q",500)+b"{}", "header-length"),
    ("short-data", pack(clean,b"\0"*7), "offset-range"),
    ("size", pack({"a": tensor("F32",[2],0,4),"b":tensor("U8",[4],4,8)}), "size-mismatch"),
    ("gap", pack({"a":tensor("U8",[3],0,3),"b":tensor("F32",[],4,8)}), "gap-or-overlap"),
    ("overlap", pack({"a":tensor("U8",[5],0,5),"b":tensor("F32",[],4,8)}), "gap-or-overlap"),
    ("tail", pack({"a":tensor("U8",[4],0,4)}), "unindexed-tail"),
    ("duplicate", pack(b'{"a":{},"a":{}}'), "duplicate-key"),
    ("metadata-object", pack({**clean,"__metadata__":{"note":42}}), "metadata-value"),
    ("non-profile", pack({"a":tensor("I8",[8],0,8)}), "unsupported-profile"),
]
for name, blob, expected in cases:
    got = examine(blob)
    assert got == expected, (name,got,expected)
    print(name,got)
print(f"PASS {len(cases)} closed inert-byte cases; no model loader")
