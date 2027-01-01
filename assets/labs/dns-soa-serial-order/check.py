M = 2**32
def compare(old,new):
    if not all(type(x) is int and 0<=x<M for x in (old,new)):
        return "invalid"
    delta=(new-old)%M
    if delta==0: return "equal"
    if delta==M//2: return "undefined-half-space"
    return "new-follows-old" if delta<M//2 else "new-precedes-old"
cases=[
 ("regular",9,10,"new-follows-old"),
 ("reverse",10,9,"new-precedes-old"),
 ("same",10,10,"equal"),
 ("rollover",M-1,0,"new-follows-old"),
 ("rollover-distance",M-2,1,"new-follows-old"),
 ("rollover-reverse",1,M-2,"new-precedes-old"),
 ("half-space",0,M//2,"undefined-half-space"),
 ("half-space-reverse",M//2,0,"undefined-half-space"),
 ("just-below-half",0,M//2-1,"new-follows-old"),
 ("just-above-half",0,M//2+1,"new-precedes-old"),
 ("out-of-range",M,0,"invalid"),
 ("negative",-1,1,"invalid"),
 ("text","1",2,"invalid"),
]
for label,a,b,want in cases:
    got=compare(a,b)
    assert got==want,(label,got,want)
    print(f"{label}: {got}")
# Half-space ordering is not globally transitive under arbitrary comparisons.
# Values below are chosen to demonstrate the ordering cycle, not a valid history.
a,b,c=0,0x60000000,0xC0000000
assert [compare(a,b),compare(b,c),compare(c,a)]==["new-follows-old"]*3
print("arbitrary-three-value cycle: observed")
print(f"PASS {len(cases)+1} known-answer checks")
