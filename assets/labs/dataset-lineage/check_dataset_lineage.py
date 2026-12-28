"""Known-answer exercise: trace a fictional training release to reviewed inputs.

No datasets, model training, network or external authorization service. All
records and approvals are deliberately fabricated; exercise only.
"""
from copy import deepcopy
from platform import machine, python_implementation, python_version, system

APPROVED_PURPOSE = "classroom-training"
# Independent synthetic input receipt list from the imaginary processing job.
# Each value is the exact parent set declared by that receipt.
RECEIPTS = {"clean": {"cards", "labels"}, "release": {"clean"}}
# Independently modeled source-review dispositions, not trusted signatures.
REVIEWS = {
    "cards": {"classroom-training", "classroom-evaluation"},
    "labels": {"classroom-training"},
}
BASE = [
    {"id": "cards", "kind": "source", "parents": []},
    {"id": "labels", "kind": "source", "parents": []},
    {"id": "clean", "kind": "derived", "parents": ["cards", "labels"]},
    {"id": "release", "kind": "derived", "parents": ["clean"]},
]


def audit(records, receipts, reviews):
    nodes = {n["id"]: n for n in records}
    if len(nodes) != len(records):
        return "AMBIGUOUS_ID"
    active, completed = set(), set()

    def visit(node_id):
        if node_id in active:
            return "CYCLIC_LINEAGE"
        if node_id in completed:
            return None
        item = nodes.get(node_id)
        if item is None:
            return "MISSING_RECORD"
        parents = item["parents"]
        if len(set(parents)) != len(parents):
            return "DUPLICATE_PARENT"
        if item["kind"] == "source":
            if parents or node_id in receipts:
                return "RECORD_KIND"
            if node_id not in reviews:
                return "REVIEW_UNAVAILABLE"
            if APPROVED_PURPOSE not in reviews[node_id]:
                return "PURPOSE_NOT_APPROVED"
        elif item["kind"] == "derived":
            if not parents:
                return "EMPTY_LINEAGE"
            if node_id not in receipts:
                return "RECEIPT_UNAVAILABLE"
            if set(parents) != receipts[node_id]:
                return "INPUT_SET_MISMATCH"
            active.add(node_id)
            for parent in parents:
                problem = visit(parent)
                if problem:
                    return problem
            active.remove(node_id)
        else:
            return "RECORD_KIND"
        completed.add(node_id)
        return None

    return visit("release") or "LINEAGE_READY_FOR_REVIEW"


def run():
    cases = []
    cases.append(("complete_scope", BASE, RECEIPTS, REVIEWS, "LINEAGE_READY_FOR_REVIEW"))
    rows = deepcopy(BASE)
    rows[2]["parents"].reverse()
    cases.append(("parent_order", rows, RECEIPTS, REVIEWS, "LINEAGE_READY_FOR_REVIEW"))
    cases.append(("missing_source", BASE[1:], RECEIPTS, REVIEWS, "MISSING_RECORD"))
    cases.append(("repeated_id", BASE + [BASE[0]], RECEIPTS, REVIEWS, "AMBIGUOUS_ID"))
    rows = deepcopy(BASE)
    rows[2]["parents"] = ["cards"]
    cases.append(("undeclared_input", rows, RECEIPTS, REVIEWS, "INPUT_SET_MISMATCH"))
    rows = deepcopy(BASE)
    rows[2]["parents"] = ["cards", "cards", "labels"]
    cases.append(("repeated_parent", rows, RECEIPTS, REVIEWS, "DUPLICATE_PARENT"))
    cases.append(("receipt_missing", BASE, {"release": {"clean"}}, REVIEWS, "RECEIPT_UNAVAILABLE"))
    cases.append(("review_missing", BASE, RECEIPTS, {"cards": REVIEWS["cards"]}, "REVIEW_UNAVAILABLE"))
    cases.append(("training_not_approved", BASE, RECEIPTS, {"cards": REVIEWS["cards"], "labels": {"classroom-evaluation"}}, "PURPOSE_NOT_APPROVED"))
    rows = deepcopy(BASE)
    rows[2]["parents"] = ["release"]
    receipts = {"release": {"clean"}, "clean": {"release"}}
    cases.append(("cyclic_lineage", rows, receipts, REVIEWS, "CYCLIC_LINEAGE"))
    rows = deepcopy(BASE)
    rows[3]["parents"] = []
    cases.append(("empty_derivative", rows, RECEIPTS, REVIEWS, "EMPTY_LINEAGE"))
    rows = deepcopy(BASE)
    rows[2]["kind"] = "source"
    cases.append(("misdeclared_source", rows, RECEIPTS, REVIEWS, "RECORD_KIND"))
    print(f"Runtime: {python_implementation()} {python_version()}; {system()} {machine()}")
    failures = 0
    for name, records, receipts, reviews, expected in cases:
        observed = audit(records, receipts, reviews)
        matched = observed == expected
        print(f"{'PASS' if matched else 'FAIL'}: {name}: {observed}")
        if not matched:
            print(f"  expected: {expected}")
            failures += 1
    print(f"{len(cases) - failures}/{len(cases)} known answers matched.")
    print("No dataset bytes, genuine authorization, training process or model tested.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(run())
