import re

def parse_lsn(s):
    if not isinstance(s,str) or not re.fullmatch(r"[0-9A-Fa-f]{1,8}/[0-9A-Fa-f]{1,8}",s):
        raise ValueError("invalid LSN")
    hi,lo=(int(x,16) for x in s.split("/"))
    return (hi<<32)|lo

# Simplified normalized child -> (parent, fork position), not a history-file parser.
# Root timeline 1 is explicit, and every relevant parent must be present.
history={2:(1,parse_lsn("0/40")),3:(2,parse_lsn("0/80")),4:(1,parse_lsn("0/60"))}

def ancestry(edges,target):
    result=[]
    seen=set()
    t=target
    last=None
    while t!=1:
        if t in seen or t not in edges:
            return None
        seen.add(t)
        parent,fork=edges[t]
        if parent>=t or fork<0 or (last is not None and fork>last):
            return None
        result.append((t,fork,last))
        last=fork
        t=parent
    result.append((1,0,last))
    return result

def classify(edges,target,source,position):
    intervals=ancestry(edges,target)
    if intervals is None: return "ancestry-unverified"
    for t,start,end in intervals:
        # Half-open teaching convention for a position, not WAL record validity.
        if position>=start and (end is None or position<end):
            return "declared-lineage-position" if t==source else "different-lineage-position"
    return "invalid-position"

cases=[
 ("root-before-fork",history,3,1,"0/20","declared-lineage-position"),
 ("root-at-fork",history,3,1,"0/40","different-lineage-position"),
 ("child-at-fork",history,3,2,"0/40","declared-lineage-position"),
 ("child-before-fork",history,3,2,"0/30","different-lineage-position"),
 ("middle-lineage",history,3,2,"0/65","declared-lineage-position"),
 ("middle-at-later-fork",history,3,2,"0/80","different-lineage-position"),
 ("grandchild-at-fork",history,3,3,"0/80","declared-lineage-position"),
 ("sibling-after-fork",history,3,4,"0/90","different-lineage-position"),
 ("root-continues-on-sibling",history,4,1,"0/50","declared-lineage-position"),
 ("sibling-lineage",history,4,4,"0/65","declared-lineage-position"),
 ("missing-parent",{3:history[3]},3,2,"0/60","ancestry-unverified"),
 ("nonmonotone-forks",{2:history[2],3:(2,20)},3,2,"0/30","ancestry-unverified"),
 ("invalid-parent-order",{2:(3,40),3:(2,80)},3,2,"0/50","ancestry-unverified"),
]
for label,edges,target,source,lsn,want in cases:
    got=classify(edges,target,source,parse_lsn(lsn))
    assert got==want,(label,got,want)
    print(f"{label}: {got}")
assert parse_lsn("1/00")==4294967296
print("split-LSN: 4294967296")
for invalid in ("1/100000000","-1/2","0/", "0/ZZ"):
    try: parse_lsn(invalid)
    except ValueError: print(f"{invalid}: rejected")
    else: raise AssertionError(invalid)
print(f"PASS {len(cases)+5} known-answer checks")
