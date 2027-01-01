from struct import pack, unpack

MAGIC=0x0b10ca04
def summarize(block, expected_size, ino_count, feature, present):
    if not feature or not present:
        return "not-in-scope", ()
    if len(block)!=expected_size or expected_size<8 or expected_size%4:
        return "wrong-size", ()
    words=unpack("<"+"I"*(len(block)//4),block)
    if words[-2]!=MAGIC:
        return "wrong-magic", ()
    candidates=tuple(i for i in words[:-2] if i)
    if any(i>ino_count for i in candidates):
        return "out-of-range-inode", candidates
    if len(set(candidates))!=len(candidates):
        return "duplicate-candidate", candidates
    return "checksum-unverified", candidates

def block(*slots, magic=MAGIC, token=77):
    return pack("<256I",*slots,*([0]*(254-len(slots))),magic,token)
base=block(3,14,500)
cases=[
("ordinary candidate slots",base,1024,500,True,True,("checksum-unverified",(3,14,500))),
("feature absent",base,1024,500,False,True,("not-in-scope",())),
("presence flag absent",base,1024,500,True,False,("not-in-scope",())),
("wrong envelope size",base[:-4],1024,500,True,True,("wrong-size",())),
("bad magic",block(3,magic=0),1024,500,True,True,("wrong-magic",())),
("outside inode range",block(3,501),1024,500,True,True,("out-of-range-inode",(3,501))),
("duplicate candidate",block(3,3),1024,500,True,True,("duplicate-candidate",(3,3))),
("empty slots",block(),1024,500,True,True,("checksum-unverified",())),
("tail token not an inode",block(3,token=9999),1024,500,True,True,("checksum-unverified",(3,))),
]
for label,data,size,count,feature,present,want in cases:
    actual=summarize(data,size,count,feature,present)
    assert actual==want,(label,actual,want)
    print(f"{label}: {actual[0]}, candidates={actual[1]}")
print(f"PASS {len(cases)} closed checks")
