#!/usr/bin/env python3
"""Closed teaching fixture. No arguments, models, network, or real records."""
from fractions import Fraction
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Cohort:
    eligible: int
    captured: int
    labeled: int
    errors: int

@dataclass(frozen=True)
class Window:
    contract: str
    release: str
    artifact_verified: bool
    cohorts: dict

BASE = Window("review-v1", "model-v1", True, {
    "A": Cohort(80, 80, 80, 8),
    "B": Cohort(20, 20, 20, 10),
})

def compare(base, candidate):
    # Deliberately conservative gate; demonstration thresholds, not standards.
    if base.contract != candidate.contract:
        return "measurement contract changed"
    if base.release != candidate.release:
        return "release changed"
    if not base.artifact_verified or not candidate.artifact_verified:
        return "artifact identity unresolved"
    if not base.cohorts or base.cohorts.keys() != candidate.cohorts.keys():
        return "cohort scope changed"
    for w in (base, candidate):
        for c in w.cohorts.values():
            if not 0 <= c.errors <= c.labeled <= c.captured <= c.eligible:
                return "invalid counts"
            if c.eligible < 10:
                return "insufficient cohort size"
            if Fraction(c.captured, c.eligible) < Fraction(9, 10):
                return "capture coverage insufficient"
            if Fraction(c.labeled, c.captured) < Fraction(9, 10):
                return "label coverage insufficient"
    rates = []
    for k in sorted(base.cohorts):
        a, b = base.cohorts[k], candidate.cohorts[k]
        rates.append(abs(Fraction(a.errors, a.labeled) -
                         Fraction(b.errors, b.labeled)))
    def pooled(w):
        return Fraction(sum(c.errors for c in w.cohorts.values()),
                        sum(c.labeled for c in w.cohorts.values()))
    if max(rates) >= Fraction(1, 10):
        return "within-cohort review needed"
    if abs(pooled(base) - pooled(candidate)) >= Fraction(1, 10):
        return "pooled shift; cohort mix review needed"
    return "no threshold crossing in supplied counts"

def with_cohorts(**changes):
    return replace(BASE, cohorts=BASE.cohorts | changes)

CASES = [
    ("M01", BASE, "no threshold crossing in supplied counts"),
    ("M02", with_cohorts(A=Cohort(20,20,20,2), B=Cohort(80,80,80,40)),
     "pooled shift; cohort mix review needed"),
    ("M03", with_cohorts(A=Cohort(80,80,80,24)),
     "within-cohort review needed"),
    ("M04", with_cohorts(A=Cohort(80,40,40,4)),
     "capture coverage insufficient"),
    ("M05", with_cohorts(B=Cohort(20,20,8,2)),
     "label coverage insufficient"),
    ("M06", replace(BASE, contract="review-v2"), "measurement contract changed"),
    ("M07", replace(BASE, release="model-v2"), "release changed"),
    ("M08", replace(BASE, artifact_verified=False), "artifact identity unresolved"),
    ("M09", replace(BASE, cohorts={"A": BASE.cohorts["A"]}), "cohort scope changed"),
    ("M10", with_cohorts(B=Cohort(20,20,20,21)), "invalid counts"),
    ("M11", with_cohorts(B=Cohort(8,8,8,4)), "insufficient cohort size"),
    ("M12", with_cohorts(A=Cohort(80,80,80,16)),
     "within-cohort review needed"),
]
if __name__ == "__main__":
    for name, candidate, expected in CASES:
        actual = compare(BASE, candidate)
        if actual != expected:
            raise AssertionError((name, actual, expected))
        print(f"{name}: {actual}")
    print(f"{len(CASES)}/{len(CASES)} known-answer checks passed")
