#!/usr/bin/env python3
"""Inert digest and membership examples, not OCI image validation."""
from hashlib import sha256
import json
import platform
def desc(data):
    return (len(data), sha256(data).hexdigest())
def match(expected, data):
    return data is not None and desc(data) == expected
a=b'{"record":"training","revision":1}'
b=b'{ "revision": 1, "record": "training" }'
c=b'training note only'
inventory={"record":desc(a), "note":desc(c)}
def complete(objects):
    return set(objects)==set(inventory) and all(match(d,objects.get(k)) for k,d in inventory.items())
cases=[
    ("exact object", match(desc(a),a), True),
    ("semantic JSON equality",json.loads(a)==json.loads(b),True),
    ("serialized JSON differs",match(desc(a),b),False),
    ("incorrect size",match((len(a)+1,desc(a)[1]),a),False),
    ("different bytes same length",match(desc(a),a.replace(b"1",b"2")),False),
    ("complete inventory",complete({"record":a,"note":c}),True),
    ("missing member",complete({"record":a}),False),
    ("wrong member bytes",complete({"record":b,"note":c}),False),
    ("unexpected member",complete({"record":a,"note":c,"extra":b"x"}),False),
]
print(f"Runtime: {platform.python_implementation()} {platform.python_version()}; {platform.system()} {platform.machine()}")
for name,actual,expected in cases:
    if actual != expected:
        raise SystemExit(f"FAIL: {name}: {actual} != {expected}")
    print(f"PASS: {name}: {actual}")
print(f"Verified {len(cases)} known answers; no OCI image, runtime, registry or signature tested.")
