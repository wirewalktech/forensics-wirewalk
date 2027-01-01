"""Inert classroom transform; exact arithmetic, no ML packages or network."""
from fractions import Fraction
from hashlib import sha256
import json
import platform

def digest(spec):
    return sha256(json.dumps(spec, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

approved = {"mean_seconds": 10, "scale_seconds": 2, "missing_seconds": 10,
            "vocabulary": {"ok": 1, "review": 2}, "unknown_code": 0,
            "output_order": ["duration", "state"], "unit": "seconds"}
golden = [
    ((10, "seconds", "ok"), ("0", "1")),
    ((14, "seconds", "review"), ("2", "2")),
    ((6, "seconds", "ok"), ("-2", "1")),
    ((None, "seconds", "review"), ("0", "2")),
    ((14, "seconds", "unseen"), ("2", "0")),
    ((14000, "milliseconds", "ok"), ("2", "1")),
    ((10, "bad-unit", "ok"), "reject-unit"),
]
def transform(spec, row):
    duration, unit, state = row
    if unit not in {"seconds", "milliseconds"}:
        return "reject-unit"
    if duration is None:
        seconds = Fraction(spec["missing_seconds"])
    else:
        seconds = Fraction(duration, 1000) if unit == "milliseconds" and spec["unit"] == "seconds" else Fraction(duration)
    features = {"duration": (seconds - spec["mean_seconds"]) / spec["scale_seconds"],
                "state": spec["vocabulary"].get(state, spec["unknown_code"])}
    return tuple(str(features[key]) for key in spec["output_order"])

print("Python", platform.python_version())
print("approved transform sha256", digest(approved))
checks = 0
for i, (record, truth) in enumerate(golden, 1):
    observed = transform(approved, record)
    assert observed == truth
    checks += 1
    print("golden", i, observed)
changes = [
    ("fit-other-mean", {"mean_seconds": 12}, [1, 2, 3, 4, 5, 6]),
    ("unit-mismatch", {"unit": "milliseconds"}, [6]),
    ("missing-default", {"missing_seconds": 0}, [4]),
    ("vocabulary-reordered", {"vocabulary": {"ok": 2, "review": 1}}, [1, 2, 3, 4, 6]),
    ("unknown-default", {"unknown_code": 9}, [5]),
    ("feature-order", {"output_order": ["state", "duration"]}, [1, 3, 4, 5, 6]),
]
for label, update, expected in changes:
    changed = {**approved, **update}
    assert digest(changed) != digest(approved)
    checks += 1
    differing = [i for i, (row, truth) in enumerate(golden, 1) if transform(changed, row) != truth]
    assert differing == expected, (label, differing)
    checks += 1
    print(label, "changed known answers", differing)
print("PASS", checks, "synthetic transform checks")
