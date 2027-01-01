"""Fixed in-memory BagIt-inspired membership/integrity exercise, not a validator."""
import hashlib
import sys

def sha(b):
    return hashlib.sha256(b).hexdigest()

def classify(payload, manifest, tagfiles, tagmanifest, oxum):
    """Use fixed canonical fixture paths only. No file or network access."""
    size_count=(sum(map(len,payload.values())),len(payload))
    return (
      size_count==oxum,
      set(payload)==set(manifest),
      all(name in payload and sha(payload[name])==digest for name,digest in manifest.items()),
      set(tagmanifest)<=set(tagfiles) and "manifest-sha256.txt" in tagmanifest,
      all(name in tagfiles and sha(tagfiles[name])==digest for name,digest in tagmanifest.items()),
    )

def run():
    assert len(sys.argv)==1, "No external input supported"
    p={"data/document.txt":b"alpha\n","data/notes.txt":b"beta\n"}
    m={name:sha(b) for name,b in p.items()}
    manifest_bytes="".join(f"{digest}  {name}\n" for name,digest in sorted(m.items())).encode()
    tags={"manifest-sha256.txt":manifest_bytes,
          "bagit.txt":b"BagIt-Version: 1.0\nTag-File-Character-Encoding: UTF-8\n",
          "bag-info.txt":b"Payload-Oxum: 11.2\n"}
    tm={name:sha(b) for name,b in tags.items()}
    ok=(True,True,True,True,True)
    cases=[
      ("original",p,m,tags,tm,(11,2),ok),
      ("same-size changed payload",p|{"data/document.txt":b"omega\n"},m,tags,tm,(11,2),(True,True,False,True,True)),
      ("renamed payload file",{"data/renamed.txt":p["data/document.txt"],"data/notes.txt":p["data/notes.txt"]},m,tags,tm,(11,2),(True,False,False,True,True)),
      ("missing payload",{k:v for k,v in p.items() if k!="data/notes.txt"},m,tags,tm,(11,2),(False,False,False,True,True)),
      ("extra empty payload",p|{"data/extra.txt":b""},m,tags,tm,(11,2),(False,False,True,True,True)),
      ("changed tag metadata",p,m,tags|{"bag-info.txt":b"Payload-Oxum: 12.2\n"},tm,(11,2),(True,True,True,True,False)),
      ("missing tag file",p,m,{k:v for k,v in tags.items() if k!="bagit.txt"},tm,(11,2),(True,True,True,False,False)),
      ("omitted payload manifest in tag manifest",p,m,tags,{k:v for k,v in tm.items() if k!="manifest-sha256.txt"},(11,2),(True,True,True,False,True)),
      ("incorrect octet count",p,m,tags,tm,(12,2),(False,True,True,True,True)),
      ("additional unlisted arbitrary tag",p,m,tags|{"review-notes.txt":b"extra"},tm,(11,2),ok),
    ]
    print(f"Python {sys.version.split()[0]}; fixed in-memory fixture")
    print("Tuple: (oxum_match, payload_membership, listed_payload_hashes, tag_coverage, listed_tag_hashes)")
    for name,p1,m1,t1,tm1,oxum,expected in cases:
        actual=classify(p1,m1,t1,tm1,oxum)
        if actual!=expected:
            raise AssertionError((name,actual,expected))
        print(f"{name}: {actual}")
    print(f"PASS {len(cases)} known-answer checks")
if __name__=="__main__":
    run()
