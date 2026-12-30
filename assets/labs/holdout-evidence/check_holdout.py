"""Closed known-answer exercise; not a dataset scanner or ML evaluation."""
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import platform

CUTOFF = datetime(2026, 1, 10, tzinfo=timezone.utc)
FIT_STAGES = {"vocabulary_fit", "imputer_fit", "model_fit"}
SELECT_STAGES = {"candidate_selection"}
REQUIRED = FIT_STAGES | SELECT_STAGES
PARTITIONS = {"train", "development", "holdout"}


def row(identifier, partition, group, text, date):
    return {"id": identifier, "partition": partition, "group": group,
            "text": text, "event_at": date, "available_at": date}


def fixture():
    return {
        "rows": [
            row("t1", "train", "case-a", "synthetic alpha", "2026-01-03T00:00:00Z"),
            row("v1", "development", "case-b", "synthetic beta", "2026-01-07T00:00:00Z"),
            row("h1", "holdout", "case-c", "synthetic gamma", "2026-01-12T00:00:00Z"),
        ],
        "receipts": {
            "vocabulary_fit": ["t1"], "imputer_fit": ["t1"],
            "model_fit": ["t1"], "candidate_selection": ["t1", "v1"],
        }
    }


def clock(value):
    instant = datetime.fromisoformat(value)
    if instant.tzinfo is None:
        raise ValueError("offset required")
    return instant.astimezone(timezone.utc)


def review(case):
    rows = case["rows"]
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        return "DUPLICATE_SAMPLE_ID"
    if any(not r["group"] for r in rows):
        return "GROUP_UNKNOWN"
    if any(r["partition"] not in PARTITIONS for r in rows):
        return "PARTITION_UNKNOWN"
    if {r["partition"] for r in rows} != PARTITIONS:
        return "PARTITION_MISSING"
    development = [r for r in rows if r["partition"] != "holdout"]
    holdout = [r for r in rows if r["partition"] == "holdout"]
    if {r["group"] for r in development} & {r["group"] for r in holdout}:
        return "CROSS_HOLDOUT_GROUP"
    def digests(records):
        return {sha256(r["text"].encode("utf-8")).hexdigest() for r in records}
    if digests(development) & digests(holdout):
        return "CROSS_HOLDOUT_EXACT_BYTES"
    try:
        for r in development:
            if clock(r["event_at"]) > clock(r["available_at"]):
                return "TIME_ORDER_INVALID"
            if clock(r["available_at"]) > CUTOFF:
                return "DEVELOPMENT_AFTER_CUTOFF"
        for r in holdout:
            if clock(r["event_at"]) > clock(r["available_at"]):
                return "TIME_ORDER_INVALID"
            if clock(r["event_at"]) <= CUTOFF:
                return "HOLDOUT_NOT_AFTER_CUTOFF"
    except (ValueError, TypeError):
        return "TIME_UNKNOWN"
    by_id = {r["id"]: r["partition"] for r in rows}
    receipts = case["receipts"]
    if set(receipts) != REQUIRED or not all(receipts.values()):
        return "RECEIPT_SCOPE_UNRESOLVED"
    for stage, used in receipts.items():
        if len(used) != len(set(used)) or any(i not in by_id for i in used):
            return "RECEIPT_INPUT_UNRESOLVED"
        allowed = {"train"} if stage in FIT_STAGES else {"train", "development"}
        if any(by_id[i] not in allowed for i in used):
            return "FIT_INPUT_OUT_OF_POLICY" if stage in FIT_STAGES else "SELECTION_INPUT_OUT_OF_POLICY"
    return "READY_FOR_FURTHER_REVIEW"


def change_row(case, pos, field, value):
    case["rows"][pos][field] = value


def change_receipt(case, stage, values):
    case["receipts"][stage] = values


CASES = [
    ("separate", "READY_FOR_FURTHER_REVIEW", lambda c: None),
    ("duplicate_id", "DUPLICATE_SAMPLE_ID", lambda c: change_row(c, 2, "id", "t1")),
    ("missing_group", "GROUP_UNKNOWN", lambda c: change_row(c, 2, "group", "")),
    ("unknown_partition", "PARTITION_UNKNOWN", lambda c: change_row(c, 2, "partition", "unknown")),
    ("missing_holdout", "PARTITION_MISSING", lambda c: c["rows"].pop()),
    ("shared_case", "CROSS_HOLDOUT_GROUP", lambda c: change_row(c, 2, "group", "case-a")),
    ("duplicate_bytes", "CROSS_HOLDOUT_EXACT_BYTES", lambda c: change_row(c, 2, "text", "synthetic alpha")),
    ("late_development", "DEVELOPMENT_AFTER_CUTOFF", lambda c: change_row(c, 1, "available_at", "2026-01-11T00:00:00Z")),
    ("early_holdout", "HOLDOUT_NOT_AFTER_CUTOFF", lambda c: change_row(c, 2, "event_at", "2026-01-10T00:00:00Z")),
    ("clock_without_zone", "TIME_UNKNOWN", lambda c: change_row(c, 2, "event_at", "2026-01-12T00:00:00")),
    ("impossible_time", "TIME_ORDER_INVALID", lambda c: change_row(c, 2, "event_at", "2026-01-13T00:00:00Z")),
    ("missing_receipt", "RECEIPT_SCOPE_UNRESOLVED", lambda c: c["receipts"].pop("vocabulary_fit")),
    ("unscoped_stage", "RECEIPT_SCOPE_UNRESOLVED", lambda c: change_receipt(c, "extra_stage", ["t1"])),
    ("unknown_input", "RECEIPT_INPUT_UNRESOLVED", lambda c: change_receipt(c, "model_fit", ["unknown"])),
    ("holdout_fit", "FIT_INPUT_OUT_OF_POLICY", lambda c: change_receipt(c, "imputer_fit", ["t1", "h1"])),
    ("development_fit", "FIT_INPUT_OUT_OF_POLICY", lambda c: change_receipt(c, "model_fit", ["t1", "v1"])),
    ("holdout_selection", "SELECTION_INPUT_OUT_OF_POLICY", lambda c: change_receipt(c, "candidate_selection", ["t1", "h1"])),
]

if __name__ == "__main__":
    print(f"Runtime: {platform.python_implementation()} {platform.python_version()}; {platform.system()} {platform.machine()}")
    passed = 0
    for name, expected, edit in CASES:
        candidate = deepcopy(fixture())
        edit(candidate)
        observed = review(candidate)
        ok = observed == expected
        print(f"{'PASS' if ok else 'FAIL'}: {name}: {observed}" + ("" if ok else f"; expected {expected}"))
        passed += ok
    print(f"{passed}/{len(CASES)} known answers matched.")
    print("Synthetic metadata and strings only; no training, external dataset, model or score tested.")
    raise SystemExit(passed != len(CASES))
