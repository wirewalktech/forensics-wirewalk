"""Closed synthetic cross-partition token-set overlap; no external text."""
import hashlib, re, unicodedata
from fractions import Fraction as F

def jaccard(a,b):
    if a == b:
        return F(1) if a else None
    return F(len(a&b),len(a|b))
def tokens(s):
    return set(re.findall(r"\w+",unicodedata.normalize("NFC",s).casefold()))

cases = [
    ("byte-equal","ALPHA BETA","ALPHA BETA",True,F(1)),
    ("case-space","Alpha beta","ALPHA  BETA",False,F(1)),
    ("different-order","ALLOW DENY","DENY ALLOW",False,F(1)),
    ("message-change","ALPHA BRAVO 17","ALPHA BRAVO 71",False,F(1,2)),
    ("boilerplate","system log code alpha","system log code bravo",False,F(3,5)),
    ("unicode","Café bleu","Cafe\u0301 bleu",False,F(1)),
    ("different","ALPHA","OMEGA",False,F(0)),
    ("blank",""," ",False,None),
    ("repeated","ALPHA ALPHA BETA","ALPHA BETA",False,F(1)),
]
for name,a,b,eq,score in cases:
    same=hashlib.sha256(a.encode()).digest()==hashlib.sha256(b.encode()).digest()
    got=jaccard(tokens(a),tokens(b))
    assert (same,got)==(eq,score),(name,same,got)
    decision = "review" if got is not None and got >= F(3,5) else "unscored" if got is None else "not-flagged"
    print(name,same,str(got),decision)
a,b,c=map(tokens,["alpha bravo","alpha bravo charlie","bravo charlie"])
assert jaccard(a,b)>=F(3,5) and jaccard(b,c)>=F(3,5) and jaccard(a,c)<F(3,5)
print("chain",jaccard(a,b),jaccard(b,c),jaccard(a,c))
print("PASS 10 closed pair/chain checks; no real corpus")
