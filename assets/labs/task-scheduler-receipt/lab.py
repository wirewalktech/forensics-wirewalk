#!/usr/bin/env python3
"""Closed fictional receipt classifier, not a Windows event-log parser."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Event:
    host: str
    task: str
    instance: str
    kind: str

def classify(host, task, instance, registered, coverage, events, output):
    scoped = [e for e in events if (e.host, e.task, e.instance) == (host, task, instance)]
    kinds = {e.kind for e in scoped}
    if "end" in kinds and "start" in kinds:
        lifecycle = "start-and-end-records"
    elif "end" in kinds:
        lifecycle = "end-record-only"
    elif "start" in kinds:
        lifecycle = "start-record-only"
    else:
        lifecycle = "no-matching-record"
    return ("definition-observed" if registered else "definition-not-supplied",
            coverage, lifecycle, "output-receipt" if output else "output-not-evaluated")

START = Event("lab-host-A", "classroom-report", "attempt-1", "start")
END = Event("lab-host-A", "classroom-report", "attempt-1", "end")
OTHER_INSTANCE = Event("lab-host-A", "classroom-report", "attempt-2", "end")
OTHER_HOST = Event("lab-host-B", "classroom-report", "attempt-1", "end")
def main():
    cases = [
      ("registration only", True, "unknown", [], False, ("definition-observed", "unknown", "no-matching-record", "output-not-evaluated")),
      ("matching start", True, "bounded", [START], False, ("definition-observed", "bounded", "start-record-only", "output-not-evaluated")),
      ("matching lifecycle not output", True, "bounded", [START, END], False, ("definition-observed", "bounded", "start-and-end-records", "output-not-evaluated")),
      ("output independently supplied", True, "bounded", [START, END], True, ("definition-observed", "bounded", "start-and-end-records", "output-receipt")),
      ("other instance not joined", True, "bounded", [START, OTHER_INSTANCE], False, ("definition-observed", "bounded", "start-record-only", "output-not-evaluated")),
      ("other host not joined", True, "bounded", [START, OTHER_HOST], False, ("definition-observed", "bounded", "start-record-only", "output-not-evaluated")),
      ("end without start", True, "partial", [END], False, ("definition-observed", "partial", "end-record-only", "output-not-evaluated")),
      ("historical observations no definition", False, "partial", [START, END], False, ("definition-not-supplied", "partial", "start-and-end-records", "output-not-evaluated")),
      ("output without scheduler receipts", False, "unknown", [], True, ("definition-not-supplied", "unknown", "no-matching-record", "output-receipt")),
    ]
    for label, registered, coverage, events, output, expected in cases:
        actual = classify("lab-host-A", "classroom-report", "attempt-1", registered, coverage, events, output)
        assert actual == expected, (label, actual)
        print(f"PASS {label}: {actual}")
    print(f"{len(cases)} known-answer checks; fictional receipts; no Windows calls, registration or execution")
if __name__ == "__main__":
    main()
