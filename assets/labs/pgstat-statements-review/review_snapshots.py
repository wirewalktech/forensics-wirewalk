"""Review adjacent fictional snapshots; no PostgreSQL connection or SQL execution."""
from pathlib import Path
import json

KEY = ("instance", "major", "dbid", "userid", "queryid", "toplevel")
PAIR_CONTEXT = ("queryid_provider", "config_id", "stats_reset", "stats_since")

def compare(case):
    a, b = case["before"], case["after"]
    if a is None or b is None:
        return "MISSING_SNAPSHOT_ROW"
    if any(a.get(k) is None or b.get(k) is None for k in (*KEY,*PAIR_CONTEXT,"dealloc","calls","rows")):
        return "CONTEXT_INCOMPLETE"
    if tuple(a[k] for k in KEY) != tuple(b[k] for k in KEY):
        return "DIFFERENT_ENTRY_SCOPE"
    if not case["ordered_bounds_qualified"]:
        return "SNAPSHOT_ORDER_UNRESOLVED"
    if any(a[k] != b[k] for k in PAIR_CONTEXT):
        return "EPOCH_OR_CONFIGURATION_CHANGED"
    if a["dealloc"] != b["dealloc"]:
        # Global deallocation might not affect this entry, but this exercise declines
        # to publish a difference without additional continuity evidence.
        return "DEALLOCATION_REVIEW"
    if any(type(x[k]) is not int or x[k] < 0 for x in (a,b) for k in ("calls","rows","dealloc")):
        return "COUNTER_INVALID"
    calls = b["calls"] - a["calls"]
    rows = b["rows"] - a["rows"]
    if min(calls, rows) < 0:
        return "COUNTER_REGRESSION"
    return f"AGGREGATE_DIFFERENCE calls={calls} rows={rows}"

def main():
    cases = json.loads(Path(__file__).with_name("cases.json").read_text())
    for c in cases:
        actual = compare(c)
        assert actual == c["expected"], (c["id"], actual, c["expected"])
        print(f'{c["id"]}: {actual}')
    print(f"PASS {len(cases)}/{len(cases)} known-answer comparisons; no native PostgreSQL execution.")

if __name__ == "__main__":
    main()
