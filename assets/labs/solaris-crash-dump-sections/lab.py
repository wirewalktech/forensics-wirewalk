"""Closed synthetic dump-section receipt review, no dump data or commands."""
import hashlib
import sys
def entry(section, form, image, capture, content):
    return dict(section=section,form=form,image=image,capture=capture,size=len(content),digest=hashlib.sha256(content).hexdigest())
def review(rows, expected, image, capture):
    if expected is None:return "expected-scope-unknown"
    if any(r["image"]!=image or r["capture"]!=capture for r in rows):
        return "mixed-capture-identity"
    keys=[(r["section"],r["form"]) for r in rows]
    if len(keys)!=len(set(keys)):return "ambiguous-section-receipt"
    compressed={r["section"] for r in rows if r["form"]=="compressed"}
    derivative={r["section"] for r in rows if r["form"]=="decompressed"}
    if set(expected)!=compressed:return "compressed-membership-difference"
    if not derivative<=compressed:return "unbound-derivative"
    return "expected-compressed-membership-observed"
def check(actual,want,label):
    assert actual==want,(actual,want,label)
    print("PASS",label)
def main():
    print(sys.version.split()[0])
    core=entry("kernel","compressed","image-a","dump-7",b"synthetic-a")
    zfs=entry("zfs","compressed","image-a","dump-7",b"synthetic-b")
    derivative=entry("kernel","decompressed","image-a","dump-7",b"fake-derivative")
    wrong=entry("zfs","compressed","image-b","dump-7",b"synthetic-b")
    older=entry("zfs","compressed","image-a","dump-6",b"synthetic-b")
    extra=entry("other","decompressed","image-a","dump-7",b"fake-other")
    check(review([core,zfs],{"kernel","zfs"},"image-a","dump-7"),"expected-compressed-membership-observed","both expected compressed receipts")
    check(review([core],{"kernel","zfs"},"image-a","dump-7"),"compressed-membership-difference","missing expected ZFS section")
    check(review([core],{"kernel"},"image-a","dump-7"),"expected-compressed-membership-observed","kernel-only scope not mislabeled incomplete")
    check(review([core],None,"image-a","dump-7"),"expected-scope-unknown","missing configuration receipt")
    check(review([core,wrong],{"kernel","zfs"},"image-a","dump-7"),"mixed-capture-identity","same number different image")
    check(review([core,older],{"kernel","zfs"},"image-a","dump-7"),"mixed-capture-identity","same image different capture")
    check(review([core,core],{"kernel"},"image-a","dump-7"),"ambiguous-section-receipt","duplicate compressed row")
    check(review([core,derivative],{"kernel"},"image-a","dump-7"),"expected-compressed-membership-observed","derivative is not extra section")
    check(review([derivative],{"kernel"},"image-a","dump-7"),"compressed-membership-difference","derivative alone does not establish original receipt")
    check(review([core,extra],{"kernel"},"image-a","dump-7"),"unbound-derivative","derivative claimed for unlisted section")
    check(core["digest"]!=derivative["digest"],True,"distinct synthetic byte representations have distinct digests")
    print("11 closed receipt checks; no Solaris dump obtained or processed")
if __name__=="__main__":main()
