#!/usr/bin/env python3
"""Known-answer closed tests. Creates and removes only temporary synthetic directories."""
import hashlib
import pathlib
import subprocess
import sys
import tempfile
import verify_fixture as v
def sha(b):return hashlib.sha256(b).hexdigest()
A=b"synthetic training file\n"; B=b"other invented record\n"
def row(b,n):return f"{sha(b)}  {n}\n"
def setup(p):
    (p/"alpha.txt").write_bytes(A)
    (p/"beta.json").write_bytes(B)
    (p/"SHA256SUMS").write_text(row(A,"alpha.txt")+row(B,"beta.json"), encoding="ascii")
def suffix(p,text):
    with (p/"SHA256SUMS").open("a",encoding="ascii") as f:f.write(text)
def replace(p,text):(p/"SHA256SUMS").write_text(text,encoding="ascii")
def swaplink(p):
    (p/"alpha.txt").unlink(); (p/"alpha.txt").symlink_to(p/"beta.json")
def makedir(p):
    (p/"alpha.txt").unlink(); (p/"alpha.txt").mkdir()
def manifestlink(p):
    (p/"SHA256SUMS").rename(p/"manifest-copy")
    (p/"SHA256SUMS").symlink_to(p/"manifest-copy")
def check(label, mutate, pred):
    with tempfile.TemporaryDirectory() as tmp:
        p=pathlib.Path(tmp); setup(p); mutate(p)
        before={x.name: x.read_bytes() for x in p.iterdir() if x.is_file() and not x.is_symlink()}
        out=v.assess(p)
        after={x.name: x.read_bytes() for x in p.iterdir() if x.is_file() and not x.is_symlink()}
        assert before==after, "file contents changed"
        assert pred(out), (label,out)
        print(f"PASS {label}: {out['status']}")
qualified=lambda x:x["status"]=="qualified-listed-and-exact-membership"
bad=lambda x:x["status"]=="unqualified"
merr=lambda x:bad(x) and x["manifest_error"] and not x["entries"]
def first(result):return lambda x:bad(x) and x["entries"][0]["result"]==result
check("exact two-member directory",lambda p:None,qualified)
check("changed bytes",lambda p:(p/"alpha.txt").write_bytes(b"different"), first("mismatch"))
check("missing member",lambda p:(p/"alpha.txt").unlink(),first("missing"))
check("extra member",lambda p:(p/"extra.txt").write_bytes(b"x"),lambda x:bad(x) and x["extra"]==["extra.txt"])
check("extra symbolic link reported only",lambda p:(p/"extra.link").symlink_to(p/"alpha.txt"),lambda x:bad(x) and x["extra"]==["extra.link"])
check("member symbolic link rejected",swaplink,first("unreadable-or-disallowed"))
check("member directory rejected",makedir,first("unreadable-or-disallowed"))
check("manifest symbolic link rejected",manifestlink,merr)
check("manifest missing",lambda p:(p/"SHA256SUMS").unlink(),merr)
check("duplicate member",lambda p:suffix(p,row(A,"alpha.txt")),merr)
check("case-fold collision",lambda p:suffix(p,row(A,"ALPHA.txt")),merr)
check("traversal member",lambda p:suffix(p,row(A,"../outside.txt")),merr)
check("absolute member",lambda p:suffix(p,row(A,"/outside.txt")),merr)
check("reserved member",lambda p:suffix(p,row(A,"SHA256SUMS")),merr)
check("malformed digest",lambda p:replace(p,"short  alpha.txt\n"),merr)
check("non-ASCII manifest",lambda p:(p/"SHA256SUMS").write_bytes(b"\xff"),merr)
check("empty manifest",lambda p:replace(p,""),merr)
check("over-limit manifest",lambda p:(p/"SHA256SUMS").write_bytes(b"x"*(v.MAX_MANIFEST+1)),merr)
check("unsupported binary-marker syntax",lambda p:replace(p,f"{sha(A)} *alpha.txt\n"),merr)
check("control separator rejected",lambda p:replace(p,row(A,"alpha.txt").rstrip("\n")+"\v"+row(B,"beta.json")),merr)
check("CRLF input",lambda p:(p/"SHA256SUMS").write_bytes((row(A,"alpha.txt")+row(B,"beta.json")).replace("\n","\r\n").encode("ascii")),qualified)
check("bare final carriage return rejected",lambda p:replace(p,(row(A,"alpha.txt")+row(B,"beta.json")).rstrip("\n")+"\r"),merr)
check("valid unterminated final row accepted",lambda p:replace(p,(row(A,"alpha.txt")+row(B,"beta.json")).rstrip("\n")),qualified)
with tempfile.TemporaryDirectory() as tmp:
    p=pathlib.Path(tmp); setup(p)
    exe=pathlib.Path(v.__file__)
    def run():return subprocess.run([sys.executable,str(exe),str(p)],capture_output=True,text=True)
    good=run(); assert good.returncode==0 and '"qualified-listed-and-exact-membership"' in good.stdout
    (p/"alpha.txt").write_bytes(b"bad")
    invalid=run(); assert invalid.returncode==1 and '"mismatch"' in invalid.stdout
    usage=subprocess.run([sys.executable,str(exe)],capture_output=True,text=True)
    assert usage.returncode==2
    print("PASS CLI: 0 exact, 1 unqualified, 2 usage")
print("24 known-answer checks; controlled temporary training fixtures only")
