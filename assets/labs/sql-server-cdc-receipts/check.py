from dataclasses import dataclass,replace
@dataclass(frozen=True)
class Receipt:
    scope: str="db-a/capture-a"
    at_export_min: int | None=20
    at_export_max: int | None=80
    low: int=30
    high: int=70
    successful: bool=True
    projection: str="all update old"
    count: int=2
def assess(r):
    if r.scope!="db-a/capture-a": return "wrong-instance"
    if not r.successful: return "query-not-established"
    if r.at_export_min is None or r.at_export_max is None or r.at_export_min==0:
        return "bounds-unverified"
    if r.low>r.high or r.at_export_min>r.at_export_max or r.count<0:
        return "invalid-receipt"
    if r.low<r.at_export_min and r.high>r.at_export_max:
        return "both-endpoints-uncovered"
    if r.low<r.at_export_min: return "low-end-uncovered"
    if r.high>r.at_export_max: return "high-end-uncovered"
    if r.projection=="net": return "in-range-net-changes"
    if r.projection=="all": return "in-range-after-only"
    if r.projection!="all update old": return "projection-unverified"
    return "in-range-empty" if r.count==0 else "in-range-all-images"
a=Receipt()
cases=[
 ("valid",a,"in-range-all-images"),
 ("inclusive-boundaries",replace(a,low=20,high=80),"in-range-all-images"),
 ("empty-valid",replace(a,count=0),"in-range-empty"),
 ("expired-low",replace(a,low=19),"low-end-uncovered"),
 ("unprocessed-high",replace(a,high=81),"high-end-uncovered"),
 ("both-uncovered",replace(a,low=19,high=81),"both-endpoints-uncovered"),
 ("different-instance",replace(a,scope="db-a/capture-b"),"wrong-instance"),
 ("absent-minimum",replace(a,at_export_min=None),"bounds-unverified"),
 ("zero-minimum",replace(a,at_export_min=0),"bounds-unverified"),
 ("missing-maximum",replace(a,at_export_max=None),"bounds-unverified"),
 ("query-error",replace(a,successful=False),"query-not-established"),
 ("reversed-request",replace(a,low=71,high=70),"invalid-receipt"),
 ("net-change",replace(a,projection="net"),"in-range-net-changes"),
 ("after-only",replace(a,projection="all"),"in-range-after-only"),
 ("unknown-projection",replace(a,projection="?"),"projection-unverified"),
]
for label,r,want in cases:
    got=assess(r)
    assert got==want,(label,got,want)
    print(f"{label}: {got}")
print(f"PASS {len(cases)} known-answer checks")
