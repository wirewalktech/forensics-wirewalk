"""Closed synthetic logical stream receipt comparison; no NTFS API calls."""
import hashlib
import sys
def digest(data):return hashlib.sha256(data).hexdigest()
def receipt(values):return [(n,len(v),digest(v)) for n,v in values]
def compare(expected, observed, termination):
    if termination != "EOF":return "enumeration-incomplete"
    if len({r[0] for r in expected})!=len(expected) or len({r[0] for r in observed})!=len(observed):
        return "ambiguous-receipt"
    a,b={r[0]:r[1:] for r in expected},{r[0]:r[1:] for r in observed}
    if a.keys()!=b.keys():return "membership-difference"
    if any(a[k]!=b[k] for k in a):return "byte-or-length-difference"
    return "matched-listed-streams"
def check(got,want,label):
    assert got==want,(got,want,label)
    print("PASS",label)
def main():
    print(sys.version.split()[0])
    base=receipt([("::$DATA",b"lesson"),(":review-note:$DATA",b"blue"),(":empty:$DATA",b"")])
    check(compare(base,list(reversed(base)),"EOF"),"matched-listed-streams","order-independent same membership")
    check(compare(base,base[:1],"EOF"),"membership-difference","default stream alone omits named bytes")
    check(compare(base,base[:2],"EOF"),"membership-difference","zero-length stream still member")
    check(compare(base,receipt([("::$DATA",b"lesson"),(":review-note:$DATA",b"pink"),(":empty:$DATA",b"")]),"EOF"),"byte-or-length-difference","same length named content mismatch")
    check(compare(base,base,"ACCESS_DENIED"),"enumeration-incomplete","error not an exhaustion receipt")
    check(compare(base,base,"INVALID_PARAMETER"),"enumeration-incomplete","unsupported not an empty listing")
    check(compare(base,base+[base[1]],"EOF"),"ambiguous-receipt","duplicate receipt cannot silently collapse")
    check(compare(base,receipt([("::$DATA",b"lesson"),(":different:$DATA",b"blue"),(":empty:$DATA",b"")]),"EOF"),"membership-difference","equal named stream bytes under different name")
    check(compare([],[],"EOF"),"matched-listed-streams","empty scoped listing may agree")
    check(compare([],[],"ACCESS_DENIED"),"enumeration-incomplete","empty error receipt is not empty success")
    print("10 closed synthetic receipt checks; no NTFS access")
if __name__=="__main__":main()
