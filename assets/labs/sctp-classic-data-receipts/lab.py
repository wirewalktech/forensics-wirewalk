"""Normalized classic SCTP DATA metadata; no packets, payloads, sockets or replay."""
import platform
from collections import defaultdict

checks = 0
def check(name, actual, expected):
    global checks
    assert actual == expected, (name, actual, expected)
    checks += 1
    print(f"{name}: {actual!r}")

# (association, direction, TSN, stream ID, SSN, beginning, end, payload octets)
def review(rows):
    # Scope: ordered, classic DATA only, no wrap, no extensions, no payload.
    by_tsn = {}
    conflicts = set()
    conflict_groups = set()
    duplicates = 0
    for row in rows:
        a,d,t,s,n,b,e,l = row
        key = (a,d,t)
        if key in by_tsn:
            if by_tsn[key] == row:
                duplicates += 1
            else:
                conflicts.add(key)
                old = by_tsn[key]
                conflict_groups.update(((a,d,s,n), (old[0],old[1],old[3],old[4])))
        else:
            by_tsn[key] = row
    groups = defaultdict(list)
    for a,d,t,s,n,b,e,l in by_tsn.values():
        groups[(a,d,s,n)].append((t,b,e,l))
    result = {key:"CONFLICT" for key in sorted(conflict_groups)}
    for k, members in sorted(groups.items()):
        a,d,s,n = k
        members.sort()
        if k in conflict_groups or any((a,d,t) in conflicts for t,b,e,l in members):
            result[k] = "CONFLICT"
            continue
        consecutive = all(z[0] == x[0]+1 for x,z in zip(members,members[1:]))
        flags = all(b == (i==0) and e == (i==len(members)-1)
                    for i,(_,b,e,_) in enumerate(members))
        if consecutive and flags:
            result[k] = sum(l for _,_,_,l in members)
        else:
            result[k] = "INCOMPLETE"
    return result, duplicates, len(conflicts)

print(f"Python {platform.python_version()}")
start = ("A","out",10,1,7,True,False,6)
end = ("A","out",11,1,7,False,True,4)
complete = ("A","out",12,2,7,True,True,3)
a1=("A","out",1,7); a2=("A","out",2,7)
check("two fragments one message", review([start,end])[0], {a1:10})
check("reversed observation order", review([end,start])[0], {a1:10})
check("identical repeated metadata counted separately", review([start,end,start]), ({a1:10},1,0))
check("stream sequence value does not identify other stream", review([start,end,complete])[0], {a1:10,a2:3})
check("missing final flag receipt", review([start])[0], {a1:"INCOMPLETE"})
check("missing beginning coverage", review([end])[0], {a1:"INCOMPLETE"})
gap = ("A","out",12,1,7,False,True,4)
check("nonconsecutive fragment TSNs", review([start,gap])[0], {a1:"INCOMPLETE"})
bad = ("A","out",10,1,7,True,False,9)
check("contradictory metadata for same TSN", review([start,end,bad]), ({a1:"CONFLICT"},0,1))
misplaced = ("A","out",10,2,7,True,True,9)
check("conflicting stream placement affects both groups", review([start,end,misplaced])[0], {a1:"CONFLICT",a2:"CONFLICT"})
other = ("B","out",10,1,7,True,True,2)
check("same TSN in other association", review([start,end,other])[0], {a1:10,("B","out",1,7):2})
opposite = ("A","in",10,1,7,True,True,8)
check("same TSN in opposite direction", review([start,end,opposite])[0], {("A","in",1,7):8,a1:10})
check("single B/E receipt", review([complete])[0], {a2:3})
check("two complete receipts on reused SSN unresolved", review([complete,("A","out",13,2,7,True,True,4)])[0], {a2:"INCOMPLETE"})
print(f"PASS {checks} fixed known-answer checks")
