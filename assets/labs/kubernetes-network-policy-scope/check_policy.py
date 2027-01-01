"""Closed teaching model of ordinary new TCP connections between two Pods."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Direction:
    # None is missing policy inventory; tuple() is a proven empty inventory.
    # Each tuple member is an applicable policy with its already expanded set.
    # Values are fictional (peer UID, numeric TCP destination port) tuples.
    rules: tuple[frozenset[tuple[str,int]],...] | None

def direction(d, target):
    if d.rules is None:
        return "unknown"
    if not d.rules:
        return "non-isolated"
    return "allowed" if any(target in rule for rule in d.rules) else "not-allowed"

def reconcile(egress, ingress, port, observed="unobserved", supported=True):
    e = direction(egress, ("dst",port))
    i = direction(ingress, ("src",port))
    if not supported or "unknown" in (e,i):
        policy = "undetermined"
    elif "not-allowed" in (e,i):
        policy = "declared-not-allowed"
    else:
        policy = "declared-allowed"
    return policy, observed

empty=Direction(())
missing=Direction(None)
deny=Direction((frozenset(),))
egress443=Direction((frozenset({("dst",443)}),))
ingress443=Direction((frozenset({("src",443)}),))
ingress80=Direction((frozenset({("src",80)}),))
union=Direction((frozenset(),frozenset({("src",443)})))
cases=[
 ("no isolation",empty,empty,443,"unobserved",True,("declared-allowed","unobserved")),
 ("ingress denies",empty,deny,443,"unobserved",True,("declared-not-allowed","unobserved")),
 ("egress denies",deny,ingress443,443,"unobserved",True,("declared-not-allowed","unobserved")),
 ("allow union",egress443,union,443,"unobserved",True,("declared-allowed","unobserved")),
 ("other port",egress443,ingress80,443,"unobserved",True,("declared-not-allowed","unobserved")),
 ("incomplete inventory",missing,deny,443,"unobserved",True,("undetermined","unobserved")),
 ("implementation unknown",deny,deny,443,"unobserved",False,("undetermined","unobserved")),
 ("contradictory observation",deny,empty,443,"success-receipt",True,("declared-not-allowed","success-receipt")),
 ("allowed but failed",egress443,ingress443,443,"failure-receipt",True,("declared-allowed","failure-receipt")),
 ("allowed and observed",egress443,ingress443,443,"success-receipt",True,("declared-allowed","success-receipt")),
]
for name, e, i, port, observed, support, expected in cases:
    actual = reconcile(e,i,port,observed,support)
    if actual != expected:
        raise RuntimeError((name,actual,expected))
    print(f"{name}: {' / '.join(actual)}")
print(f"PASS {len(cases)} known-answer checks")
