import sys
from dataclasses import dataclass, replace

# Audit metadata only: not XML, token, assertion, signature, login, or validator.
@dataclass(frozen=True)
class Issuance:
    issuer: str
    assertion_id: str
    expected_audience: str
    source_complete: bool = True

@dataclass(frozen=True)
class ApplicationReceipt:
    issuer: str
    assertion_id: str
    party: str
    reported_outcome: str
    source_complete: bool = True

def compare(source,appl,*,party_map_reviewed):
    if not (source.source_complete and appl.source_complete):
        return "receipt-coverage-incomplete"
    if not party_map_reviewed:
        return "party-map-unestablished"
    if not (source.issuer and source.assertion_id and appl.issuer and appl.assertion_id):
        return "id-fields-incomplete"
    if (source.issuer,source.assertion_id)!=(appl.issuer,appl.assertion_id):
        return "issuer-or-id-different"
    if not (source.expected_audience and appl.party):
        return "party-label-incomplete"
    if source.expected_audience != appl.party:
        return "recorded-party-different"
    if appl.reported_outcome not in ("accepted","rejected","unspecified"):
        return "unknown-outcome-label"
    return "receipt-linked-"+appl.reported_outcome

i=Issuance("issuer-fixture","ID-A","party-a")
a=ApplicationReceipt("issuer-fixture","ID-A","party-a","accepted")
cases=[
    ("linked-reported-accept",i,a,True,"receipt-linked-accepted"),
    ("linked-reported-reject",i,replace(a,reported_outcome="rejected"),True,"receipt-linked-rejected"),
    ("linked-outcome-absent",i,replace(a,reported_outcome="unspecified"),True,"receipt-linked-unspecified"),
    ("different-issuer",i,replace(a,issuer="issuer-other"),True,"issuer-or-id-different"),
    ("different-id",i,replace(a,assertion_id="ID-B"),True,"issuer-or-id-different"),
    ("different-party",i,replace(a,party="party-b"),True,"recorded-party-different"),
    ("unknown-map",i,a,False,"party-map-unestablished"),
    ("missing-id",i,replace(a,assertion_id=""),True,"id-fields-incomplete"),
    ("issuer-coverage-gap",replace(i,source_complete=False),a,True,"receipt-coverage-incomplete"),
    ("unmapped-status",i,replace(a,reported_outcome="pending"),True,"unknown-outcome-label"),
    ("missing-parties",replace(i,expected_audience=""),replace(a,party=""),True,"party-label-incomplete"),
]
print("CPython", ".".join(map(str, sys.version_info[:3])))
for name,source,appl,verified,want in cases:
    got=compare(source,appl,party_map_reviewed=verified)
    assert got==want,(name,got,want)
    print(name+":",got)
print("PASS",len(cases),"known-answer audit receipt checks")
