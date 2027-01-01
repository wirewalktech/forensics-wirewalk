"""Resolve classroom citation receipts to frozen text; no network or ML."""
from hashlib import sha256
import platform

def digest(s):
    return sha256(s.encode("utf-8")).hexdigest()

sources = {
    ("log-A", "v1"): {"row-1": "Copy opened; no write recorded.", "row-2": "Coverage only 09:00 to 10:00 UTC."},
    ("log-A", "v2"): {"row-1": "Copy opened; write recorded.", "row-2": "Coverage only 09:00 to 10:00 UTC."},
    ("memo-B", "v1"): {"line-1": "Planned copy review; not confirmed."},
    ("notes-C", "v1"): {"line-1": "Copy opened; no write recorded."},
}
base = {"source": "log-A", "version": "v1", "locator": "row-1",
        "passage": sources[("log-A", "v1")]["row-1"]}
base["digest"] = digest(base["passage"])

def resolve(citation):
    source_id = (citation["source"], citation["version"])
    if source_id not in sources:
        return "source-version-absent"
    table = sources[source_id]
    if citation["locator"] not in table:
        return "locator-absent"
    observed = table[citation["locator"]]
    if digest(observed) != citation["digest"]:
        return "digest-mismatch"
    if observed != citation["passage"]:
        return "quotation-mismatch"
    return "resolved-only"

cases = [
    ("as-recorded", {}, "resolved-only"),
    ("stale-version", {"version": "v2"}, "digest-mismatch"),
    ("unavailable-version", {"version": "v3"}, "source-version-absent"),
    ("missing-source", {"source": "other"}, "source-version-absent"),
    ("locator-absent", {"locator": "row-9"}, "locator-absent"),
    ("wrong-locator", {"locator": "row-2"}, "digest-mismatch"),
    ("altered-quotation", {"passage": "Copy opened; write recorded."}, "quotation-mismatch"),
    ("incorrect-digest", {"digest": "0" * 64}, "digest-mismatch"),
    ("matching-secondary-words", {"source": "notes-C", "locator": "line-1"}, "resolved-only"),
]
print("Python", platform.python_version())
for label, change, expected in cases:
    observed = resolve({**base, **change})
    assert observed == expected
    print(label, observed)
# Same receipt attached to two conclusions. The resolver has no way to tell.
conclusions = ("Opening recorded in reviewed row.", "No writes happened on any device all day.")
for conclusion in conclusions:
    outcome = resolve(base)
    assert outcome == "resolved-only"
    print("claim", repr(conclusion), outcome)
print("PASS", len(cases) + len(conclusions), "synthetic resolution checks; no semantic judgments")
