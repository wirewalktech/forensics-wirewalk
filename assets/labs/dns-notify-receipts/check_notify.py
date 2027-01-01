"""Closed DNS receipt qualification; does not send or parse a DNS message."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Record:
    # receipt fields already validated against source artifacts by an examiner
    response: str = "none"
    matched: bool = False
    later_primary_serial: int | None = None
    transfer: str = "unknown"
    installed_secondary_serial: int | None = None
    served_secondary_serial: int | None = None

def classify(r):
    if r.response == "none":
        notification = "response-unobserved"
    elif not r.matched:
        notification = "response-unmatched"
    elif r.response != "NOERROR":
        notification = "response-error"
    else:
        notification = "notice-receipt-observed"
    # Equality only: no inference about serial arithmetic or completion from
    # unmatched notices, or about records other than the documented SOA.
    expected = r.later_primary_serial
    if expected is None:
        copy = "target-serial-unobserved"
    elif r.served_secondary_serial == expected:
        copy = "matching-served-soa-observed"
    elif r.served_secondary_serial is not None:
        copy = "nonmatching-served-soa"
    elif r.installed_secondary_serial == expected:
        copy = "matching-install-observed-only"
    elif r.transfer == "complete":
        copy = "transfer-complete-only"
    elif r.transfer == "failed":
        copy = "transfer-failure-observed"
    else:
        copy = "copy-status-unobserved"
    return notification, copy

cases = [
 ("notice alone", Record("NOERROR", True), ("notice-receipt-observed","target-serial-unobserved")),
 ("source mismatch", Record("NOERROR",False,12), ("response-unmatched","copy-status-unobserved")),
 ("NOTIMP", Record("NOTIMP",True,12), ("response-error","copy-status-unobserved")),
 ("missing response", Record(later_primary_serial=12,served_secondary_serial=12), ("response-unobserved","matching-served-soa-observed")),
 ("older secondary", Record("NOERROR",True,12,served_secondary_serial=11), ("notice-receipt-observed","nonmatching-served-soa")),
 ("conflicting served and install", Record("NOERROR",True,12,"complete",12,11), ("notice-receipt-observed","nonmatching-served-soa")),
 ("completed transfer", Record("NOERROR",True,12,"complete"), ("notice-receipt-observed","transfer-complete-only")),
 ("installed only", Record("NOERROR",True,12,"complete",12), ("notice-receipt-observed","matching-install-observed-only")),
 ("matching service", Record("NOERROR",True,12,"complete",12,12), ("notice-receipt-observed","matching-served-soa-observed")),
 ("failed transfer", Record("NOERROR",True,12,"failed"), ("notice-receipt-observed","transfer-failure-observed")),
 ("equal zero serial", Record("NOERROR",True,0,"unknown",None,0), ("notice-receipt-observed","matching-served-soa-observed")),
]
for name, receipt, expected in cases:
    observed = classify(receipt)
    if observed != expected:
        raise RuntimeError((name, observed, expected))
    print(f"{name}: {' / '.join(observed)}")
print(f"PASS {len(cases)} known-answer checks")
