"""Closed receipt-reconciliation exercise; no MLflow installation or access."""
import hashlib
from copy import deepcopy


def digest(label):
    return hashlib.sha256(label.encode()).hexdigest()


def compare(decision, alias, worker):
    # Each record is already assumed to be authenticated and temporally bound
    # by the classroom setup; this code does not establish that fact.
    for record, keys in (
        (decision, ("registry", "model", "version", "digest", "decision_id")),
        (alias, ("registry", "model", "alias", "version", "decision_id")),
        (worker, ("registry", "model", "version", "digest", "decision_id")),
    ):
        if any(key not in record or record[key] in (None, "") for key in keys):
            return "incomplete"
        if type(record["version"]) is not int or record["version"] < 1:
            return "invalid-version"
    if not decision["decision_id"] == alias["decision_id"] == worker["decision_id"]:
        return "decision-scope-mismatch"
    if not decision["registry"] == alias["registry"] == worker["registry"]:
        return "registry-mismatch"
    if not decision["model"] == alias["model"] == worker["model"]:
        return "model-mismatch"
    if alias["alias"] != "approved":
        return "alias-mismatch"
    if alias["version"] != decision["version"]:
        return "alias-version-mismatch"
    if worker["version"] != decision["version"]:
        return "worker-version-mismatch"
    if worker["digest"] != decision["digest"]:
        return "worker-byte-receipt-mismatch"
    return "declared-receipts-match"


approval = dict(registry="training-A", model="classifier-demo", version=7,
                digest=digest("synthetic bytes A"), decision_id="sample-001")
resolution = dict(registry="training-A", model="classifier-demo", alias="approved",
                  version=7, decision_id="sample-001")
loaded = deepcopy(approval)
cases = [
    ("match", {}, {}, {}, "declared-receipts-match"),
    ("alias-reassigned", {}, {"version": 8}, {}, "alias-version-mismatch"),
    ("loaded-old-version", {}, {}, {"version": 6}, "worker-version-mismatch"),
    ("same-version-different-bytes", {}, {}, {"digest": digest("synthetic bytes B")}, "worker-byte-receipt-mismatch"),
    ("different-registry", {}, {}, {"registry": "training-B"}, "registry-mismatch"),
    ("different-model", {}, {"model": "other-model"}, {}, "model-mismatch"),
    ("wrong-alias", {}, {"alias": "draft"}, {}, "alias-mismatch"),
    ("later-observation", {}, {"decision_id": "sample-002"}, {}, "decision-scope-mismatch"),
    ("missing-bytes", {}, {}, {"digest": None}, "incomplete"),
    ("boolean-version", {}, {"version": True}, {}, "invalid-version"),
    ("zero-version", {"version": 0}, {}, {}, "invalid-version"),
]
for name, a, b, c, expected in cases:
    observed = compare(approval | a, resolution | b, loaded | c)
    assert observed == expected, (name, observed, expected)
    print(name, observed)
print(f"PASS {len(cases)} closed registry-receipt checks")
