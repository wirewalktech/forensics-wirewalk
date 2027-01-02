"""Fixed fictional extent reports, not a QCOW2 parser."""
def coverage(rows,start,end):
    cursor=start
    for pos,length in sorted(rows):
        if pos<start or length<=0 or pos+length>end: return "invalid-range"
        if pos<cursor: return "overlap"
        if pos>cursor: return "gap"
        cursor=pos+length
    return "bounded-complete" if cursor==end else "gap"
def region(depth, zero, data, resolved):
    if depth not in resolved: return "dependency-unverified"
    if zero: return "known-zero-receipt"
    if data: return "data-receipt"
    return "not-established"
rows=[
("exact interval",coverage([(4,4),(0,4)],0,8),"bounded-complete"),
("missing tail",coverage([(0,4)],0,8),"gap"),
("overlap",coverage([(0,5),(4,4)],0,8),"overlap"),
("out of scope",coverage([(0,9)],0,8),"invalid-range"),
("inherited data",region(1,False,True,{0,1}),"data-receipt"),
("missing base",region(1,False,True,{0}),"dependency-unverified"),
("optimized zero",region(0,True,False,{0,1}),"known-zero-receipt"),
("data and zero",region(0,True,True,{0,1}),"known-zero-receipt"),
("neither flag",region(0,False,False,{0}),"not-established"),
]
for label,got,expected in rows:
    assert got==expected,(label,got,expected); print(f"PASS {label}: {got}")
print("9 known-answer checks; no disk images opened")
