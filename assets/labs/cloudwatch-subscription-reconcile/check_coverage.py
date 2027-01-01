"""Closed source/destination inventory comparison; no AWS API or credentials."""
from collections import Counter

def compare(source, destination, source_complete=True, dest_complete=True):
    # source rows=(namespace,event-id,was-in-scope), destination rows=(namespace,event-id)
    # namespace is an already established source identity, not a raw AWS account.
    if not source_complete or not dest_complete:
        return "scope-incomplete", (), (), ()
    src_keys=[(scope,event) for scope,event,_ in source]
    if len(set(src_keys)) != len(src_keys):
        return "ambiguous-source-identity", (), (), ()
    expected={(scope,event) for scope,event,admitted in source if admitted}
    out=Counter(destination)
    missing=tuple(sorted(expected-out.keys()))
    extra=tuple(sorted(out.keys()-expected))
    repeat=tuple(sorted(key for key,n in out.items() if n>1))
    status="inventories-match" if not (missing or extra or repeat) else "review-required"
    return status,missing,extra,repeat

a=("A","item-1")
b=("A","item-2")
c=("B","item-1")
source=[(*a,True),(*b,False),(*c,True)]
cases=[
 ("match with filtered source",source,[a,c],True,True,("inventories-match",(),(),())),
 ("missing one",source,[a],True,True,("review-required",(c,),(),())),
 ("unexpected filtered row",source,[a,b,c],True,True,("review-required",(),(b,),())),
 ("repeat destination",source,[a,a,c],True,True,("review-required",(),(),(a,))),
 ("equal counts unequal membership",source,[a,b],True,True,("review-required",(c,),(b,),())),
 ("same label other namespace",source,[c],True,True,("review-required",(a,),(),())),
 ("partial source",source,[a],False,True,("scope-incomplete",(),(),())),
 ("partial destination",source,[a,c],True,False,("scope-incomplete",(),(),())),
 ("ambiguous source key",source+[(*a,True)],[a,c],True,True,("ambiguous-source-identity",(),(),())),
 ("empty admitted set",[(*b,False)],[],True,True,("inventories-match",(),(),())),
]
for name,s,d,sc,dc,expected in cases:
    actual=compare(s,d,sc,dc)
    if actual != expected:
        raise RuntimeError((name,actual,expected))
    print(f"{name}: {actual}")
print(f"PASS {len(cases)} known-answer checks")
