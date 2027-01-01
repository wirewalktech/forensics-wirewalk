"""Compare fixed fictional metadata receipts, NOT DICOM files."""
from dataclasses import dataclass
import sys
@dataclass(frozen=True)
class Receipt:
    label: str
    media_uid: str | None
    dataset_uid: str | None
    syntax: str | None
    decoded_under: str | None
    whole_digest_match: bool | None

def assess(r):
    # Scope of each predicate is an explicitly supplied worksheet value.
    if r.media_uid is None or r.dataset_uid is None:
        identity="not assessable"
    else:
        identity="aligned" if r.media_uid == r.dataset_uid else "conflict"
    if r.syntax is None or r.decoded_under is None:
        syntax="not assessable"
    else:
        syntax="aligned" if r.syntax == r.decoded_under else "conflict"
    whole={True:"equal recorded whole-file digest", False:"different digest", None:"not compared"}[r.whole_digest_match]
    return identity,syntax,whole

# Arbitrary classroom labels, not real identifiers or actual archive receipts.
base="2.25.101"
other="2.25.102"
explicit="1.2.840.10008.1.2.1"
implicit="1.2.840.10008.1.2"
cases=[
    (Receipt("a",base,base,explicit,explicit,True),("aligned","aligned","equal recorded whole-file digest")),
    (Receipt("b",base,base,implicit,implicit,False),("aligned","aligned","different digest")),
    (Receipt("c",base,other,explicit,explicit,False),("conflict","aligned","different digest")),
    (Receipt("d",base,None,explicit,None,True),("not assessable","not assessable","equal recorded whole-file digest")),
    (Receipt("e",base,base,explicit,implicit,None),("aligned","conflict","not compared")),
    (Receipt("f",None,base,None,implicit,None),("not assessable","not assessable","not compared")),
]
print(f"Python {sys.version.split()[0]} | six fictional receipt rows; no DICOM parser or files")
for r,want in cases:
    got=assess(r)
    assert got==want,(r.label,got,want)
    print(r.label, "|", " | ".join(got))
print(f"{len(cases)}/{len(cases)} known-answer rows passed")
