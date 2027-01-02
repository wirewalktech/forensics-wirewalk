"""Closed fictional scope receipts, not an Apple export parser. No input."""
from datetime import date
import platform

# A reviewer-supplied, confirmed inclusive classroom window. It is NOT a
# claim about the precise actual report's daily bucket/time-zone behavior.
START, END = date(2026, 12, 26), date(2027, 1, 1)
REPORT_DEVICE = "class-device"
REPORT_EPOCH = "class-epoch-2"

def classify(r):
    if r["device"] != REPORT_DEVICE or r["epoch"] != REPORT_EPOCH:
        return "scope mismatch"
    if not r["known_window"] or r["category"] == "unknown":
        return "coverage unresolved"
    target = date.fromisoformat(r["day"])
    if not START <= target <= END:
        return "outside confirmed window"
    if r["category"] == "browser private session":
        return "documented network exclusion"
    if r["category"] not in {"sensor", "app network", "website network"}:
        return "unsupported category"
    if r["status"] == "unavailable":
        return "unavailable, not empty"
    if r["status"] == "empty":
        return "no rows returned in bounded receipt"
    if r["status"] != "listed":
        return "outcome unresolved"
    return {
        "sensor": "reported access, not transfer",
        "app network": "reported domain, not initiator or payload",
        "website network": "reported website-context domain, not person",
    }[r["category"]]

BASE = dict(device=REPORT_DEVICE, epoch=REPORT_EPOCH, known_window=True,
            day="2026-12-29", category="sensor", status="listed")
CASES = [
    ("sensor access", {}, "reported access, not transfer"),
    ("app-domain receipt", {"category":"app network"}, "reported domain, not initiator or payload"),
    ("website-context receipt", {"category":"website network"}, "reported website-context domain, not person"),
    ("private browser network", {"category":"browser private session","status":"empty"}, "documented network exclusion"),
    ("unknown category", {"category":"unknown"}, "coverage unresolved"),
    ("not activated yet", {"day":"2026-12-25"}, "outside confirmed window"),
    ("after export", {"day":"2027-01-02"}, "outside confirmed window"),
    ("unknown activation", {"known_window":False}, "coverage unresolved"),
    ("wrong device", {"device":"other"}, "scope mismatch"),
    ("old cleared epoch", {"epoch":"class-epoch-1"}, "scope mismatch"),
    ("unavailable display", {"status":"unavailable"}, "unavailable, not empty"),
    ("successful empty", {"status":"empty"}, "no rows returned in bounded receipt"),
    ("error receipt", {"status":"error"}, "outcome unresolved"),
]
print(f"CPython {platform.python_version()}; fixed synthetic scope receipts")
for name, changes, expected in CASES:
    result = classify(BASE | changes)
    assert result == expected, (name, result, expected)
    print(f"PASS {name}: {result}")
print(f"PASS {len(CASES)}/{len(CASES)} known answers")
