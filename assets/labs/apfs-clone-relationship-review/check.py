from hashlib import sha256

def digest(data): return sha256(data).hexdigest()
def classify(a,b):
    # a and b: (volume, object_id, logical_bytes, hypothetical_backing_tokens)
    if a[:2]==b[:2]:
        return "same-identity-candidate"
    if a[2]!=b[2]:
        return "different-logical-bytes"
    if a[0]==b[0] and a[3] and b[3] and set(a[3]) & set(b[3]):
        return "equal-bytes-and-shared-token-in-model"
    return "equal-bytes-no-shared-token-established"

source=("vol-A",10,b"LAB DATA",(100,))
hardlink=("vol-A",10,b"LAB DATA",(100,))
clone=("vol-A",11,b"LAB DATA",(100,))
changed=("vol-A",11,b"NEW DATA",(101,))
plain=("vol-A",12,b"LAB DATA",(200,))
other_volume=("vol-B",10,b"LAB DATA",(100,))
unknown=("vol-A",13,b"LAB DATA",())
cases=[
("same object",source,hardlink,"same-identity-candidate"),
("separate clone object",source,clone,"equal-bytes-and-shared-token-in-model"),
("private changes",source,changed,"different-logical-bytes"),
("independent equal copy",source,plain,"equal-bytes-no-shared-token-established"),
("other volume token collision",source,other_volume,"equal-bytes-no-shared-token-established"),
("no backing observation",source,unknown,"equal-bytes-no-shared-token-established"),
]
for label,a,b,expected in cases:
    actual=classify(a,b)
    assert actual==expected,(label,actual,expected)
    print(f"{label}: {actual}")
assert digest(source[2])==digest(plain[2])==digest(clone[2])
print("equal digest for three different objects: PASS")
assert digest(source[2])!=digest(changed[2])
print("changed logical bytes differ in digest: PASS")
print(f"PASS {len(cases)+2} closed checks")
