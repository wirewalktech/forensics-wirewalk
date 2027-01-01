"""Closed normalized IKEv2 lifecycle review; no keys, crypto or traffic."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Receipt:
    ike_up: bool = True
    old: str | None = "pair-a"
    new: str | None = "pair-b"
    request: bool = True
    accepted: bool = False
    same_exchange: bool = True
    local_installed: bool = False
    peer_installed: bool = False
    old_deleted: bool = False
    traffic: str = "unobserved"

def review(r):
    if not r.request:
        lifecycle = "rekey-request-unobserved"
    elif not r.old or not r.new or r.old == r.new or not r.same_exchange:
        lifecycle = "lineage-uncertain"
    elif not r.accepted:
        lifecycle = "proposal-only"
    elif not r.local_installed or not r.peer_installed:
        lifecycle = "negotiated-install-uncertain"
    elif r.old_deleted:
        lifecycle = "both-installs-old-delete-observed"
    else:
        lifecycle = "both-installs-old-delete-unobserved"
    return ("ike-observed" if r.ike_up else "ike-unobserved", lifecycle, r.traffic)

cases=[
 ("ike-only",Receipt(request=False),("ike-observed","rekey-request-unobserved","unobserved")),
 ("proposal",Receipt(),("ike-observed","proposal-only","unobserved")),
 ("unmatched exchange",Receipt(accepted=True,same_exchange=False),("ike-observed","lineage-uncertain","unobserved")),
 ("same instance label",Receipt(new="pair-a",accepted=True),("ike-observed","lineage-uncertain","unobserved")),
 ("unidentified predecessor",Receipt(old=None,accepted=True),("ike-observed","lineage-uncertain","unobserved")),
 ("negotiated only",Receipt(accepted=True),("ike-observed","negotiated-install-uncertain","unobserved")),
 ("local only",Receipt(accepted=True,local_installed=True),("ike-observed","negotiated-install-uncertain","unobserved")),
 ("both installed",Receipt(accepted=True,local_installed=True,peer_installed=True),("ike-observed","both-installs-old-delete-unobserved","unobserved")),
 ("retirement",Receipt(accepted=True,local_installed=True,peer_installed=True,old_deleted=True),("ike-observed","both-installs-old-delete-observed","unobserved")),
 ("traffic apart",Receipt(accepted=True,local_installed=True,peer_installed=True,old_deleted=True,traffic="bounded-traffic-receipt"),("ike-observed","both-installs-old-delete-observed","bounded-traffic-receipt")),
]
for name,r,expected in cases:
    actual=review(r)
    if actual!=expected:
        raise RuntimeError((name,actual,expected))
    print(f"{name}: {' / '.join(actual)}")
print(f"PASS {len(cases)} known-answer checks")
