"""Closed synthetic review; no Windows, process access, AI or network."""
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Row:
    ref: str
    host: str
    kind: int
    guid: str
    pid: int
    second: int
    provider: str = "fixture-sysmon"

# Literal toy records, not real GUIDs, native event exports or timestamps.
start = Row("R01", "LAB-1", 1, "PROCESS-A", 400, 10)
stop = Row("R02", "LAB-1", 5, "PROCESS-A", 400, 20)
reused = Row("R03", "LAB-1", 1, "PROCESS-B", 400, 21)
connection = Row("R04", "LAB-1", 3, "PROCESS-B", 400, 25)

def classify(rows, candidate, coverage):
    if candidate.provider != "fixture-sysmon" or candidate.kind != 3:
        return "outside review scope"
    if not candidate.host or not candidate.guid:
        return "identity fields missing"
    # A correct row key is established by the exercise, not native record ID.
    if len({r.ref for r in rows + [candidate]}) != len(rows) + 1:
        return "duplicate row identity"
    compatible = [r for r in rows if
                  r.provider == candidate.provider and
                  r.host == candidate.host and r.guid == candidate.guid]
    starts = [r for r in compatible if r.kind == 1]
    stops = [r for r in compatible if r.kind == 5]
    if not starts:
        return "creation not recovered"
    if len(starts) != 1 or len(stops) > 1:
        return "conflicting lifecycle records"
    if starts[0].pid != candidate.pid or any(r.pid != candidate.pid for r in stops):
        return "process fields inconsistent"
    if (candidate.second < starts[0].second or
        any(r.second < candidate.second for r in stops)):
        return "time order inconsistent"
    if not coverage:
        return "scoped join; coverage unresolved"
    return "scoped join; no application outcome inferred"

complete = [start, stop, reused]
cases = [
    ("E01", complete, connection, True, "scoped join; no application outcome inferred"),
    ("E02", [start, stop], connection, True, "creation not recovered"),
    ("E03", complete, replace(connection, host="LAB-2"), True, "creation not recovered"),
    ("E04", complete, replace(connection, guid=""), True, "identity fields missing"),
    ("E05", complete, replace(connection, pid=401), True, "process fields inconsistent"),
    ("E06", complete, replace(connection, second=18), True, "time order inconsistent"),
    ("E07", complete+[replace(stop, ref="R05", guid="PROCESS-B", second=24)],
      connection, True, "time order inconsistent"),
    ("E08", complete+[replace(reused, ref="R06")], connection, True, "conflicting lifecycle records"),
    ("E09", complete, connection, False, "scoped join; coverage unresolved"),
    ("E10", complete, replace(connection, provider="other"), True, "outside review scope"),
    ("E11", complete, replace(connection, kind=1), True, "outside review scope"),
    ("E12", complete, replace(connection, ref="R03"), True, "duplicate row identity"),
]
if __name__ == "__main__":
    for label, rows, candidate, coverage, expected in cases:
        actual = classify(rows, candidate, coverage)
        if actual != expected:
            raise AssertionError((label, actual, expected))
        print(f"{label}: {actual}")
    print(f"{len(cases)}/{len(cases)} known-answer checks passed")
