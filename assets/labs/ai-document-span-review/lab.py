"""Validate claimed text spans against a closed, synthetic authorized corpus."""
from dataclasses import dataclass, replace
from hashlib import sha256

@dataclass(frozen=True)
class Artifact:
    artifact_id: str
    revision: str
    approved: bool
    content: bytes
    digest: str

@dataclass(frozen=True)
class Span:
    artifact_id: str
    revision: str
    digest: str
    unit: str
    start: int
    end: int
    quote: str

# Independently recorded known-answer SHA-256 values for toy immutable bytes.
a = Artifact("D01", "1", True, b"Review status: draft.\n",
             "c54bc52e6474a10f191c9683204da337c41645db396ca149e54ee6cf3819c012")
b = Artifact("D02", "1", True, "Caf\u00e9 access approved for training only.\n".encode("utf-8"),
             "610df217f081d75e01eb05157b82f387fdf66c23034da832da550801fe6c0324")
locked = replace(a, artifact_id="D03", approved=False)
index = {x.artifact_id: x for x in (a, b, locked)}
base = Span("D02", "1", b.digest, "utf8-byte", 6, 12, "access")

def validate(artifacts, span):
    item = artifacts.get(span.artifact_id)
    if item is None:
        return "source unresolved"
    if not item.approved:
        return "outside approved review"
    if item.revision != span.revision:
        return "revision mismatch"
    if (sha256(item.content).hexdigest() != item.digest or
        item.digest != span.digest):
        return "digest mismatch"
    if span.unit != "utf8-byte":
        return "coordinate unit unsupported"
    if not (0 <= span.start < span.end <= len(item.content)):
        return "range invalid"
    try:
        fragment = item.content[span.start:span.end].decode("utf-8", "strict")
    except UnicodeDecodeError:
        return "byte range cuts encoded character"
    if fragment != span.quote:
        return "quotation mismatch"
    return "exact source span; interpretation pending"

cases = [
    ("Q01", index, base, "exact source span; interpretation pending"),
    ("Q02", index, replace(base, artifact_id="D99"), "source unresolved"),
    ("Q03", index, replace(base, artifact_id="D03", digest=a.digest), "outside approved review"),
    ("Q04", index, replace(base, revision="2"), "revision mismatch"),
    ("Q05", index, replace(base, digest=a.digest), "digest mismatch"),
    ("Q06", dict(index, D02=replace(b, content=b.content+b"!")), base, "digest mismatch"),
    ("Q07", index, replace(base, unit="codepoint"), "coordinate unit unsupported"),
    ("Q08", index, replace(base, start=12, end=12), "range invalid"),
    ("Q09", index, replace(base, start=4, end=5), "byte range cuts encoded character"),
    ("Q10", index, replace(base, start=5, end=11), "quotation mismatch"),
    ("Q11", index, replace(base, quote="unrestricted"), "quotation mismatch"),
    ("Q12", index, replace(base, start=6, end=21, quote="access approved"), "exact source span; interpretation pending"),
    ("Q13", index, replace(base, end=100), "range invalid"),
    ("Q14", index, replace(base, start=-1), "range invalid"),
]
if __name__ == "__main__":
    for label, artifacts, span, expected in cases:
        actual = validate(artifacts, span)
        if actual != expected:
            raise AssertionError((label, actual, expected))
        print(f"{label}: {actual}")
    print(f"{len(cases)}/{len(cases)} known-answer checks passed")
