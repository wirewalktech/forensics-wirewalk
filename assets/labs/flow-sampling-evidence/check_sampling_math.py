#!/usr/bin/env python3
"""Exact arithmetic under a fictional independent inclusion model; no traffic."""
from fractions import Fraction as F
import platform
def zero(n,p):
    if n<0 or not 0<=p<=1:
        raise ValueError("invalid fictional model")
    return (1-p)**n
def estimate(s,p):
    if s<0 or not 0<p<=1:
        raise ValueError("estimate undefined")
    return F(s)/p
cases=[
    ("no candidates",zero(0,F(1,2)),F(1)),
    ("certain inclusion",zero(4,F(1)),F(0)),
    ("fictional half inclusion, two candidates",zero(2,F(1,2)),F(1,4)),
    ("fictional half inclusion, four candidates",zero(4,F(1,2)),F(1,16)),
    ("expected selected count",F(8)*F(1,2),F(4)),
    ("one observed, estimate under stipulated model",estimate(1,F(1,2)),F(2)),
    ("three observed, estimate under stipulated model",estimate(3,F(1,2)),F(6)),
]
print(f"Runtime: {platform.python_implementation()} {platform.python_version()}; {platform.system()} {platform.machine()}")
for name,actual,expected in cases:
    if actual!=expected:
        raise SystemExit(f"FAIL: {name}: {actual} != {expected}")
    print(f"PASS: {name}: {actual}")
try:
    estimate(1,F(0))
except ValueError:
    print("PASS: estimate rejected at zero probability")
else:
    raise SystemExit("FAIL: zero probability accepted")
print("Verified 8 known answers; no packets, exporter, sampling process, collector or network measured.")
