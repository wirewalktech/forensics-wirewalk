"""Closed fictional ledger: no external inputs, real records or legal decision."""
from collections import Counter
from hashlib import sha256
import platform
import json

ROWS = (
    ("R01", "A", "settled", 1000),
    ("R02", "A", "settled", 1000),
    ("R03", "A", "reversed", -1000),
    ("R04", "B", "settled", 2500),
    ("R05", "B", "pending", 2500),
    ("R06", "B", "settled", 500),
)

def digest(data):
    return sha256(json.dumps(data, separators=(",", ":")).encode("utf-8")).hexdigest()

selected = [r for r in ROWS if r[2] == "settled"]
omitted = [(r[0], r[2]) for r in ROWS if r[2] != "settled"]
totals = Counter()
mapping = {}
for rid, group, state, cents in selected:
    totals[group] += cents
    mapping.setdefault(group, []).append(rid)
naive = {(r[1],r[2],r[3]) for r in selected}
naive_totals = sum(r[2] for r in naive)
checks = [
    ("source identity count", len({r[0] for r in ROWS}) == len(ROWS) == 6),
    ("selection count", len(selected) == 4),
    ("exclusion receipt", omitted == [("R03","reversed"),("R05","pending")]),
    ("partition", len(selected)+len(omitted)==len(ROWS)),
    ("summary A", totals["A"]==2000),
    ("summary B", totals["B"]==3000),
    ("summary cell mapping", mapping=={"A":["R01","R02"],"B":["R04","R06"]}),
    ("no duplicated selected IDs", len({i for v in mapping.values() for i in v})==len(selected)),
    ("total exact", sum(totals.values())==5000),
    ("projection dedup loses row", naive_totals==4000),
    ("all statuses change the question", sum(r[3] for r in ROWS)==6500),
]
print("Python", platform.python_version())
print("source JSON SHA-256:", digest(ROWS))
print("selected cell totals in cents:", dict(totals))
print("cell source IDs:", mapping)
print("excluded rows:", omitted)
print("naive projected dedup cents:", naive_totals)
print("all-status cents:", sum(r[3] for r in ROWS))
for label, ok in checks:
    assert ok, label
    print("PASS", label)
print(f"PASS {len(checks)}/{len(checks)} known-answer checks")
