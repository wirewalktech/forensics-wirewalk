from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Poll:
    origin: str = "device-a/interface-a"
    counter: str = "ifInOctets"
    bits: int = 32
    n: int = 20
    t: int = 1
    epoch: str = "epoch-a"
    discontinuity: int | None = 0

def assess(a, b, maximum):
    if (a.origin, a.counter, a.bits) != (b.origin, b.counter, b.bits):
        return ("scope-mismatch", None)
    if a.epoch != b.epoch:
        return ("epoch-change", None)
    if a.discontinuity is None or b.discontinuity is None:
        return ("continuity-unverified", None)
    if a.discontinuity != b.discontinuity:
        return ("discontinuity", None)
    if b.t <= a.t or a.bits not in (32,64) or maximum < 0:
        return ("invalid-interval", None)
    m=1<<a.bits
    if not (0<=a.n<m and 0<=b.n<m):
        return ("counter-out-of-range",None)
    d=(b.n-a.n)%m
    if maximum<d:
        return ("inconsistent-bound",None)
    if maximum>=d+m:
        return ("wrap-ambiguous",None)
    return ("admitted-minimum-is-unique",d)

a=Poll()
b=replace(a,t=2,n=25)
m=1<<32
cases=[
 ("ordinary",a,b,10,("admitted-minimum-is-unique",5)),
 ("unchanged",a,replace(b,n=20),100,("admitted-minimum-is-unique",0)),
 ("one-wrap",replace(a,n=m-3),replace(b,n=4),100,("admitted-minimum-is-unique",7)),
 ("equal-after-full-wrap-possible",a,replace(b,n=20),m,("wrap-ambiguous",None)),
 ("multiple-wrap-possible",a,b,m+5,("wrap-ambiguous",None)),
 ("changed-discontinuity",a,replace(b,discontinuity=700),100,("discontinuity",None)),
 ("unproven-continuity",a,replace(b,discontinuity=None),100,("continuity-unverified",None)),
 ("new-epoch",a,replace(b,epoch="epoch-b"),100,("epoch-change",None)),
 ("new-interface",a,replace(b,origin="device-a/interface-b"),100,("scope-mismatch",None)),
 ("counter-change",a,replace(b,counter="ifOutOctets"),100,("scope-mismatch",None)),
 ("bound-too-low",a,b,4,("inconsistent-bound",None)),
 ("unordered-polls",a,replace(b,t=1),100,("invalid-interval",None)),
 ("bad-sample",a,replace(b,n=m),100,("counter-out-of-range",None)),
 ("64-bit-wrap",replace(a,bits=64,n=(1<<64)-1),replace(b,bits=64,n=1),100,("admitted-minimum-is-unique",2)),
]
for label,a,b,bound,want in cases:
    got=assess(a,b,bound)
    assert got==want,(label,got,want)
    print(f"{label}: {got[0]}"+("" if got[1] is None else f" ({got[1]} octets)"))
print(f"PASS {len(cases)} known-answer checks")
