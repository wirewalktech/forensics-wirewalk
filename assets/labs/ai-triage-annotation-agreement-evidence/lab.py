"""Paired nominal labels with exact arithmetic; no model predictions."""
from collections import Counter
from fractions import Fraction as F
def agreement(pairs):
    if not pairs or any(len(pair) != 2 or any(label not in ("review", "defer") for label in pair) for pair in pairs):
        raise ValueError("requires fully paired, explicit nominal labels")
    n = len(pairs)
    a, b = (Counter(pair[i] for pair in pairs) for i in (0,1))
    po = F(sum(x == y for x,y in pairs), n)
    pe = sum(F(a[label]*b[label], n*n) for label in ("review","defer"))
    return po, pe, None if pe == 1 else (po-pe)/(1-pe)
R, D = "review", "defer"
balanced = [(R,R)]*4 + [(D,D)]*4 + [(R,D), (D,R)]
skewed = [(R,R)]*8 + [(R,D), (D,R)]
case_sets = [
    ("balanced", balanced, (F(4,5), F(1,2), F(3,5))),
    ("skewed", skewed, (F(4,5), F(41,50), F(-1,9))),
    ("perfect", [(R,R),(D,D)], (F(1), F(1,2), F(1))),
    ("opposite", [(R,D),(D,R)], (F(0),F(1,2),F(-1))),
    ("single-label", [(R,R)]*5, (F(1),F(1),None)),
    ("one-sided", [(R,R),(R,D)], (F(1,2),F(1,2),F(0))),
    ("swapped", [(y,x) for x,y in skewed], (F(4,5),F(41,50),F(-1,9))),
]
count = 0
for name, pairs, expected in case_sets:
    got = agreement(pairs)
    assert got == expected, (name,got)
    count += 3
    print(name, "observed", got[0], "expected", got[1], "kappa", got[2])
for pairs in [[], [(R,None)], [(R,)], [(R,"unresolved")]]:
    try: agreement(pairs)
    except ValueError:
        count += 1
        print("ineligible pair-set rejected")
    else: raise AssertionError("must reject ineligible set")
print(f"PASS {count} exact checks; synthetic paired labels only")
