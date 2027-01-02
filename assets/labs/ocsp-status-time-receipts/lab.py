"""Closed, normalized OCSP status receipt logic. No cryptography or network."""
import platform
from dataclasses import dataclass, replace

checks = 0
def check(name, actual, expected):
    global checks
    assert actual == expected, (name, actual, expected)
    checks += 1
    print(f"{name}: {actual!r}")

# Labels are invented identifiers, not cryptographic values. Times are
# minutes relative to a made-up reference. No standard freshness is implied.
@dataclass(frozen=True)
class Receipt:
    cert_id: tuple
    response_status: str
    certificate_status: str
    signed_verified: bool
    authorized_responder: bool
    produced_at: int
    this_update: int
    next_update: int | None

target = ("sha256","issuer-A-name","issuer-A-key",7)
base = Receipt(target,"successful","good",True,True,100,95,130)

def assess(r, target, at, max_age):
    if r.response_status != "successful":
        return "ERROR_RESPONSE"
    if r.cert_id != target:
        return "WRONG_CERTIFICATE"
    if not r.signed_verified or not r.authorized_responder:
        return "UNVERIFIED_RESPONDER"
    if r.produced_at > at or r.this_update > at:
        return "FUTURE_AT_REVIEW"
    if r.next_update is not None and r.next_update < r.this_update:
        return "INCONSISTENT_INTERVAL"
    # Teaching policy: at most max_age minutes since thisUpdate even if
    # nextUpdate is later; require nextUpdate strictly after review if present.
    if at-r.this_update > max_age or (r.next_update is not None and at >= r.next_update):
        return "STALE_BY_CLASSROOM_POLICY"
    return "REPORTED_"+r.certificate_status.upper() if r.certificate_status in ("good","revoked","unknown") else "UNSUPPORTED_STATUS"

print(f"Python {platform.python_version()}")
check("matching good receipt", assess(base,target,110,30), "REPORTED_GOOD")
check("same serial different issuer", assess(base,("sha256","issuer-B-name","issuer-B-key",7),110,30),"WRONG_CERTIFICATE")
check("same serial and name different key", assess(base,("sha256","issuer-A-name","issuer-B-key",7),110,30),"WRONG_CERTIFICATE")
check("same serial different hash algorithm", assess(base,("sha1","issuer-A-name","issuer-A-key",7),110,30),"WRONG_CERTIFICATE")
check("responder error", assess(replace(base,response_status="tryLater"),target,110,30),"ERROR_RESPONSE")
check("unverified signature", assess(replace(base,signed_verified=False),target,110,30),"UNVERIFIED_RESPONDER")
check("signer authority unresolved", assess(replace(base,authorized_responder=False),target,110,30),"UNVERIFIED_RESPONDER")
check("stale even before nextUpdate", assess(base,target,128,30),"STALE_BY_CLASSROOM_POLICY")
check("at nextUpdate", assess(base,target,130,100),"STALE_BY_CLASSROOM_POLICY")
check("past nextUpdate", assess(base,target,131,100),"STALE_BY_CLASSROOM_POLICY")
check("future thisUpdate", assess(replace(base,this_update=111),target,110,30),"FUTURE_AT_REVIEW")
check("future producedAt", assess(replace(base,produced_at=111),target,110,30),"FUTURE_AT_REVIEW")
check("nextUpdate absent within local age rule", assess(replace(base,next_update=None),target,110,30),"REPORTED_GOOD")
check("nextUpdate absent beyond local age rule", assess(replace(base,next_update=None),target,130,30),"STALE_BY_CLASSROOM_POLICY")
check("contradictory interval", assess(replace(base,next_update=90),target,110,30),"INCONSISTENT_INTERVAL")
check("unknown not good", assess(replace(base,certificate_status="unknown"),target,110,30),"REPORTED_UNKNOWN")
check("revoked not good", assess(replace(base,certificate_status="revoked"),target,110,30),"REPORTED_REVOKED")
print(f"PASS {checks} fixed known-answer checks")
