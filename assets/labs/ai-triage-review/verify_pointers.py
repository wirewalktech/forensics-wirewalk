"""Read only the two supplied synthetic JSON fixture files; resolve record/field pointers.

Pointer existence is NOT semantic claim verification or a test of an AI model.
"""
import json
from pathlib import Path

def main():
    base = Path(__file__).resolve().parent
    records = json.loads((base / "records.json").read_bytes())
    candidates = json.loads((base / "candidates.json").read_bytes())
    if records["record_set_id"] != candidates["record_set_id"]:
        raise ValueError("Record-set IDs differ")
    index = {row["record_id"]: row for row in records["records"]}
    if len(index) != len(records["records"]):
        raise ValueError("Duplicate record IDs")
    items = candidates["candidates"]
    if len({item["candidate_id"] for item in items}) != len(items):
        raise ValueError("Duplicate candidate IDs")
    print(f"Set: {records['record_set_id']}; records: {len(index)}; candidates: {len(items)}")
    resolved = 0
    for item in items:
        failures = []
        if not item["pointers"]:
            failures.append("no pointers")
        for pointer in item["pointers"]:
            record_id, sep, field = pointer.partition("#")
            if not sep or record_id not in index or field not in index[record_id]:
                failures.append(pointer)
        if failures:
            print(f"{item['candidate_id']}: UNRESOLVED ({', '.join(failures)})")
        else:
            resolved += 1
            print(f"{item['candidate_id']}: RESOLVED")
    print(f"Resolved candidate pointer sets: {resolved}/{len(items)}")
    print("No claim truth, completeness, attribution, or AI accuracy was assessed.")

if __name__ == "__main__":
    main()
