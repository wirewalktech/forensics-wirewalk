"""Closed invented Cloud Storage export worksheet. No network or SDK."""
import sys
from dataclasses import dataclass

@dataclass(frozen=True)
class Record:
    bucket: str
    name: str
    generation: str
    metageneration: str
    state: str

def object_key(r):
    return (r.bucket, r.name, r.generation)

def metadata_key(r):
    return (*object_key(r), r.metageneration)

def compare(left, right):
    """Classification of two complete synthetic records, not an API response."""
    if (left.bucket, left.name) != (right.bucket, right.name):
        return "different object names or buckets"
    if left.generation != right.generation:
        return "different data generations"
    if left.metageneration != right.metageneration:
        return "different metadata revisions"
    return "same identity fields"

def capture_review(inventory, returned):
    """Fail closed when exact requested generation or revision differs."""
    if object_key(inventory) != object_key(returned):
        return "data identity mismatch"
    if metadata_key(inventory) != metadata_key(returned):
        return "metadata revision mismatch"
    if inventory.state != returned.state:
        return "state observation mismatch"
    return "identifier and state agreement; bytes not checked"

a = Record("fictional-bucket-a", "training.txt", "9007199254740999", "1", "live")
a_revision = Record(a.bucket, a.name, a.generation, "2", "live")
b = Record(a.bucket, a.name, "9007199254740993", "1", "live")
a_old = Record(a.bucket, a.name, a.generation, "2", "noncurrent")
a_soft = Record(a.bucket, a.name, a.generation, "2", "soft-deleted")
restored = Record(a.bucket, a.name, "9007199254740997", "1", "live")
other_bucket = Record("fictional-bucket-b", a.name, a.generation, "1", "live")
other_name = Record(a.bucket, "other.txt", a.generation, "1", "live")
precision_control = Record(a.bucket, a.name, "9007199254740998", "1", "live")

tests = [
    ("same generation + same metadata", compare(a, a), "same identity fields"),
    ("metadata update preserves data key", compare(a, a_revision), "different metadata revisions"),
    ("replacement resets metadata revision", compare(a, b), "different data generations"),
    ("lower generation is still a distinct version", compare(b, a), "different data generations"),
    ("same numeric fields, different bucket", compare(a, other_bucket), "different object names or buckets"),
    ("same numeric fields, different name", compare(a, other_name), "different object names or buckets"),
    ("adjacent large decimal strings remain distinct", compare(a, precision_control), "different data generations"),
    ("same key but revision changed", capture_review(a, a_revision), "metadata revision mismatch"),
    ("same key but state changed", capture_review(a_revision, a_old), "state observation mismatch"),
    ("soft-deleted state not interchangeable with noncurrent", capture_review(a_old, a_soft), "state observation mismatch"),
    ("restore creates new generation in worksheet", capture_review(a_soft, restored), "data identity mismatch"),
    ("identity and state do not establish byte integrity", capture_review(a_revision, a_revision), "identifier and state agreement; bytes not checked"),
]
print(f"CPython {sys.version.split()[0]} | closed invented export records")
for idx, (label, observed, expected) in enumerate(tests, 1):
    if observed != expected:
        raise SystemExit(f"FAIL {idx:02}: {label}: {observed!r} != {expected!r}")
    print(f"PASS {idx:02}: {label} -> {observed}")
print(f"{len(tests)}/{len(tests)} known-answer classifications passed")
