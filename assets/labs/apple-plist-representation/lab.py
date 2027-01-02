"""Generate and compare small property lists in memory; no external input."""
from datetime import datetime
from hashlib import sha256
import platform
import plistlib

def projection(v):
    """A type-tagged, bounded logical comparison, not a canonical plist."""
    if type(v) is dict:
        return ("dict", tuple((k, projection(v[k])) for k in sorted(v)))
    if type(v) is list:
        return ("list", tuple(projection(x) for x in v))
    if type(v) is datetime:
        return ("datetime", v.isoformat())
    if type(v) is plistlib.UID:
        return ("UID", v.data)
    if type(v) in {bool, int, float, str, bytes}:
        return (type(v).__name__, v)
    raise TypeError(type(v))

value = {"title": "Fixture A", "active": True, "count": 1,
         "raw": b"ABC", "when": datetime(2026, 12, 31, 12, 34, 56),
         "sequence": [1, "1", True]}
xml = plistlib.dumps(value, fmt=plistlib.FMT_XML)
binary = plistlib.dumps(value, fmt=plistlib.FMT_BINARY)
x, b = plistlib.loads(xml), plistlib.loads(binary)
reverse = dict(reversed(list(value.items())))
xml_reordered = plistlib.dumps(reverse, sort_keys=False)
uid = plistlib.loads(plistlib.dumps({"ref":plistlib.UID(7)}, fmt=plistlib.FMT_BINARY))["ref"]
unknown_xml = b'<?xml version="1.0"?><plist version="1.0"><dict><key>a</key><integer>5</integer><unrecognized/></dict></plist>'
xml_unknown = plistlib.loads(unknown_xml)
checks = [
    ("XML header", xml.startswith(b"<?xml")),
    ("binary header", binary.startswith(b"bplist00")),
    ("different source bytes", xml != binary),
    ("different source SHA-256", sha256(xml).digest() != sha256(binary).digest()),
    ("same type-tagged common logical values", projection(x) == projection(b)),
    ("dictionary order changes bytes", xml != xml_reordered),
    ("dictionary order does not change bounded projection", projection(x) == projection(plistlib.loads(xml_reordered))),
    ("boolean tag retained", type(b["active"]) is bool),
    ("integer tag retained", type(b["count"]) is int),
    ("Python equality alone conflates true and 1", True == 1 and projection(True) != projection(1)),
    ("opaque bytes retained as bytes", type(x["raw"]) is bytes and x["raw"] == b"ABC"),
    ("date decoded without explicit tzinfo in this 3.12 fixture", x["when"].tzinfo is None and b["when"].tzinfo is None),
    ("UID and integer remain distinct", type(uid) is plistlib.UID and projection(uid) != projection(7)),
    ("documented ignored XML element observed", xml_unknown == {"a":5}),
    ("array order changes bounded projection", projection([1,2]) != projection([2,1])),
]
print(f"CPython {platform.python_version()}; plistlib generated-byte fixtures")
for name, ok in checks:
    assert ok, name
    print("PASS", name)
print("XML SHA-256:", sha256(xml).hexdigest())
print("Binary SHA-256:", sha256(binary).hexdigest())
print(f"PASS {len(checks)}/{len(checks)} known answers")
