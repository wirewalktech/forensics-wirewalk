"""Tiny closed projected-ML-BOM graph exercise, not a CycloneDX validator."""
from copy import deepcopy

# Projection of fictional top-level components and dataset-reference receipts.
# Deliberately not complete CycloneDX serialization.
records = [
    {"ref": "m", "kind": "machine-learning-model"},
    {"ref": "d1", "kind": "data"},
    {"ref": "d2", "kind": "data"},
    {"ref": "lib", "kind": "library"},
]
refs = ["d1", "d2"]


def review(components, dataset_refs):
    index = {}
    for component in components:
        ref = component.get("ref")
        if not isinstance(ref, str) or not ref:
            return "missing-local-ref"
        if ref in index:
            return "duplicate-local-ref"
        index[ref] = component["kind"]
    if index.get("m") != "machine-learning-model":
        return "model-unresolved"
    if not dataset_refs:
        return "no-local-dataset-references"
    if len(dataset_refs) != len(set(dataset_refs)):
        return "repeated-dataset-reference"
    for target in dataset_refs:
        if target not in index:
            return "unresolved-local-dataset-reference"
        if index[target] != "data":
            return "dataset-target-kind-mismatch"
    return "local-dataset-references-resolved"


cases = [
    ("resolved", records, refs, "local-dataset-references-resolved"),
    ("dangling", records, ["d1", "missing"], "unresolved-local-dataset-reference"),
    ("wrong-kind", records, ["lib"], "dataset-target-kind-mismatch"),
    ("self-reference", records, ["m"], "dataset-target-kind-mismatch"),
    ("duplicate-id", records + [{"ref":"d1", "kind":"library"}], refs, "duplicate-local-ref"),
    ("duplicate-edge", records, ["d1", "d1"], "repeated-dataset-reference"),
    ("missing-id", records + [{"kind":"data"}], refs, "missing-local-ref"),
    ("no-reference", records, [], "no-local-dataset-references"),
    ("wrong-model-kind", [{"ref":"m", "kind":"library"}] + records[1:], refs, "model-unresolved"),
]
for name, components, dataset_refs, expected in cases:
    result = review(deepcopy(components), dataset_refs)
    assert result == expected, (name, result, expected)
    print(name, result)
print(f"PASS {len(cases)} synthetic local-graph checks")
