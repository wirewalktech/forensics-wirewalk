"""Closed known-answer rank-5 precision bounds; no search engine or documents."""
from fractions import Fraction as F

def bounds(run, judgments, k):
    if len(run) != len(set(run)) or k <= 0:
        raise ValueError("identity/cutoff")
    slots=run[:k]
    counts = [0,0,0,k-len(slots)] # relevant, judged negative, unknown, empty
    for i in slots:
        label=judgments.get(i)
        if label is True:
            counts[0]+=1
        elif label is False:
            counts[1]+=1
        elif label is None:
            counts[2]+=1
        else:
            raise ValueError("label")
    r,n,u,e=counts
    return tuple(counts), F(r,k),F(r+u,k),F(r+n,k)

judgments={"a":True,"b":False,"d":True,"f":True,"g":False}
runs=[
    ("A",["a","b","c","d","e"],((2,1,2,0),F(2,5),F(4,5),F(3,5))),
    ("B",["d","f","a","b","g"],((3,2,0,0),F(3,5),F(3,5),F(1))),
    ("short",["a","c"],((1,0,1,3),F(1,5),F(2,5),F(1,5))),
    ("empty",[],((0,0,0,5),F(0),F(0),F(0))),
    ("unknown",["c","e","h","i","j"],((0,0,5,0),F(0),F(1),F(0))),
    ("beyond-cutoff",["a","b","c","d","e","f"],((2,1,2,0),F(2,5),F(4,5),F(3,5))),
]
for name, run, want in runs:
    got=bounds(run,judgments,5)
    assert got==want,(name,got,want)
    print(name,got[0],*(str(x) for x in got[1:]))
for name,run,k,j in [("duplicate",["a","a"],5,judgments),("zero-cutoff",[],0,judgments),("invalid-label",["a"],5,{"a":2})]:
    try: bounds(run,j,k)
    except ValueError: print(name,"rejected")
    else: raise AssertionError(name)
print("PASS 9 closed ranked-list checks; no search engine")
