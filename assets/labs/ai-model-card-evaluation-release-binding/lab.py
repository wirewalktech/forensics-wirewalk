"""Closed fictional release records. No repository, model loader or network."""
from copy import deepcopy
from hashlib import sha256
import json
import platform

def h(value):
    return sha256(value.encode()).hexdigest()

base = {
    "model": h("weights release one"),
    "preprocess": h("tokenizer and preprocessing one"),
    "runtime": h("evaluation configuration one"),
    "dataset": h("fixed classroom dataset"),
    "split": h("holdout A"),
    "protocol": h("classroom evaluation protocol"),
    "metric": "exact-match/units:fraction",
    "population": "classroom examples 1-20",
    "excluded": 0,
    "denominator": 20,
    "numerator": 18
}
required = tuple(base)
def reconcile(a, b):
    if any(k not in a or k not in b or a[k] is None or b[k] is None
           for k in required):
        return "incomplete"
    def valid(x):
        return (
            type(x["denominator"]) is int and x["denominator"] > 0
            and type(x["numerator"]) is int
            and 0 <= x["numerator"] <= x["denominator"]
            and type(x["excluded"]) is int and x["excluded"] >= 0
        )
    if not (valid(a) and valid(b)):
        return "invalid-counts"
    keys = [k for k in required if k != "numerator"]
    changed = [k for k in keys if a[k] != b[k]]
    if changed:
        return "different:" + ",".join(changed)
    return "same-declared-frame"

cases = [
    ("same-record", {}, (), "same-declared-frame"),
    ("new-outcome", {"numerator": 19}, (), "same-declared-frame"),
    ("weights-changed", {"model": h("weights release two")}, (), "different:model"),
    ("preprocessor-changed", {"preprocess": h("tokenizer two")}, (), "different:preprocess"),
    ("runtime-changed", {"runtime": h("configuration two")}, (), "different:runtime"),
    ("new-split", {"split": h("holdout B")}, (), "different:split"),
    ("metric-changed", {"metric": "macro-F1/units:fraction"}, (), "different:metric"),
    ("filtered-population", {"population": "classroom subset", "excluded": 5, "denominator": 15, "numerator": 14}, (), "different:population,excluded,denominator"),
    ("unbound-card", {}, ("model",), "incomplete"),
    ("invalid-counts", {"denominator": 3}, (), "invalid-counts"),
    ("zero-denominator", {"denominator": 0, "numerator": 0}, (), "invalid-counts"),
]
print("Python", platform.python_version())
for name, updates, omit, expected in cases:
    record = deepcopy(base)
    record.update(updates)
    for key in omit:
        del record[key]
    got = reconcile(base, record)
    assert got == expected, (name, got, expected)
    print(name, got)
print("PASS", len(cases), "synthetic release-record checks")
