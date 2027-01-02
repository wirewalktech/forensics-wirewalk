import sys
from dataclasses import dataclass, replace

# Opaque, synthetic receipt values. No SIP messages, URLs or external lookups.
@dataclass(frozen=True)
class Receipt:
    side: str
    call: str | None
    local: str | None
    remote: str | None
    state: str

def review(a, b, pair_proven):
    if not pair_proven:
        return "endpoint-pair-unestablished"
    if a.side != "left" or b.side != "right":
        return "same-observation-side-review"
    if not all((a.call, a.local, a.remote, b.call, b.local, b.remote)):
        return "dialog-identity-incomplete"
    if a.call != b.call:
        return "different-call-id"
    if (a.local, a.remote) != (b.remote, b.local):
        return "tag-pair-different"
    if a.state != b.state:
        return "mirrored-id-state-different"
    return "mirrored-id-and-reported-state"

a = Receipt("left","C-A","L-A","R-A","early")
b = Receipt("right","C-A","R-A","L-A","early")
cases = [
    ("mirrored",a,b,True,"mirrored-id-and-reported-state"),
    ("status-change",a,replace(b,state="confirmed"),True,"mirrored-id-state-different"),
    ("confirmed-both",replace(a,state="confirmed"),replace(b,state="confirmed"),True,"mirrored-id-and-reported-state"),
    ("fork-tag",a,replace(b,local="R-B"),True,"tag-pair-different"),
    ("case-different",a,replace(b,call="c-a"),True,"different-call-id"),
    ("not-mirrored",a,replace(b,local="L-A",remote="R-A"),True,"tag-pair-different"),
    ("missing-tag",a,replace(b,local=None),True,"dialog-identity-incomplete"),
    ("missing-id",a,replace(b,call=None),True,"dialog-identity-incomplete"),
    ("same-side",a,a,True,"same-observation-side-review"),
    ("uncorrelated-pair",a,b,False,"endpoint-pair-unestablished"),
]
print("CPython", ".".join(map(str, sys.version_info[:3])))
for name,left,right,pair,want in cases:
    got=review(left,right,pair)
    assert got == want, (name,got,want)
    print(name+":",got)
print("PASS",len(cases),"known-answer receipt checks")
