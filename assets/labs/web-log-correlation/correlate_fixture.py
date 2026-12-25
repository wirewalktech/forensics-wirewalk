#!/usr/bin/env python3
"""Offline known-answer lab: correlate only invented, projected log records.

No server, network, production logs, third-party dependencies or existing inputs.
Writes to a new directory only. The fixture schema is not a native log parser.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
import platform


def fixture():
    def edge(rid, t, route="/documents", status=200, cache="MISS", ms=200):
        return dict(request_id=rid, response_end=t, elapsed_ms=ms, route=route,
                    response_status=status, cache=cache)

    def origin(rid, t, ms=40, attempt=1, status=200):
        return dict(request_id=rid, request_begin=t, elapsed_ms=ms,
                    attempt=attempt, response_status=status)

    def app(rid, t, attempt=1, event="handler_finished"):
        return dict(request_id=rid, event_time=t, attempt=attempt, event=event)

    return {
        "edge.jsonl": [
            edge("R001", "2026-12-01T10:00:00.200+00:00"),
            edge("R002", "2026-12-01T10:00:01.300+00:00", ms=300),
            edge("R003", "2026-12-01T10:00:02.200+00:00"),
            edge("R003", "2026-12-01T10:00:03.200+00:00"),
            edge("R004", "2026-12-01T10:00:04.200+00:00"),
            edge("R005", "2026-12-01T10:00:05.200+00:00"),
            edge("", "2026-12-01T10:00:06.200+00:00"),
            edge("R006", "2026-12-01T10:00:07.200+00:00", cache="HIT"),
        ],
        "origin.jsonl": [
            origin("R001", "2026-12-01T05:00:00.020-05:00"),
            origin("R002", "2026-12-01T05:00:01.010-05:00", attempt=1, status=503),
            origin("R002", "2026-12-01T05:00:01.180-05:00", attempt=2),
            origin("R003", "2026-12-01T05:00:02.020-05:00"),
            origin("R004", "2026-12-01T05:00:14.020-05:00"),
            origin("R009", "2026-12-01T05:00:05.020-05:00"),
        ],
        "app.jsonl": [
            app("R001", "2026-12-01T10:00:00.055+00:00"),
            app("R002", "2026-12-01T10:00:01.040+00:00", attempt=1,
                event="handler_returned_error"),
            app("R002", "2026-12-01T10:00:01.205+00:00", attempt=2),
            app("R003", "2026-12-01T10:00:02.050+00:00"),
            app("R004", "2026-12-01T10:00:14.050+00:00"),
            app("R009", "2026-12-01T10:00:05.050+00:00"),
        ],
    }


def dump_jsonl(path, records):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        for record in records:
            stream.write(json.dumps(record, sort_keys=True) + "\n")


def read_source(path):
    rows = []
    # The schema is fixed and synthetic; an invalid record fails the exercise.
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        record = json.loads(line)
        if not isinstance(record["request_id"], str):
            raise ValueError("request_id is not a string")
        rows.append(dict(record, ref=f"{path.name}:{number}"))
    return rows


def instant(raw):
    when = datetime.fromisoformat(raw)
    if when.utcoffset() is None:
        raise ValueError("explicit timestamp offset required")
    return when


def duration(record):
    ms = record["elapsed_ms"]
    if type(ms) is not int or ms < 0:
        raise ValueError("nonnegative integer milliseconds required")
    return timedelta(milliseconds=ms)


def correlate(edge, origin, app, tolerance_ms=100):
    """Exact nonempty IDs only; temporal checks do not repair or create IDs."""
    tolerance = timedelta(milliseconds=tolerance_ms)
    counts = Counter(row["request_id"] for row in edge if row["request_id"])
    indices = defaultdict(lambda: {"origin": [], "app": []})
    for source, rows in (("origin", origin), ("app", app)):
        for row in rows:
            if row["request_id"]:
                indices[row["request_id"]][source].append(row)
    report = []
    for row in edge:
        rid = row["request_id"]
        end = instant(row["response_end"])
        start = end - duration(row)
        candidates = indices.get(rid, {"origin": [], "app": []}) if rid else {"origin": [], "app": []}
        bounds = []
        for item in candidates["origin"]:
            begin = instant(item["request_begin"])
            bounds.append((begin, begin + duration(item)))
        for item in candidates["app"]:
            when = instant(item["event_time"])
            bounds.append((when, when))
        time_ok = all(start - tolerance <= lo <= hi <= end + tolerance for lo, hi in bounds)
        if not rid:
            state = "missing_id"
        elif counts[rid] != 1:
            state = "nonunique_edge_id"
        elif not time_ok:
            state = "time_conflict"
        elif not bounds:
            state = "edge_only"
        elif len(candidates["origin"]) != 1 or len(candidates["app"]) != 1:
            state = "review_candidate_multiplicity"
        else:
            state = "single_candidate_each_layer"
        report.append({
            "edge_ref": row["ref"], "request_id": rid, "cache": row["cache"],
            "state": state,
            "origin_refs": [item["ref"] for item in candidates["origin"]],
            "app_refs": [item["ref"] for item in candidates["app"]],
        })
    orphan_refs = sorted(row["ref"] for row in [*origin, *app]
                         if not row["request_id"] or row["request_id"] not in counts)
    return {"tolerance_ms": tolerance_ms, "edge_rows": report,
            "orphan_refs": orphan_refs, "states": dict(sorted(Counter(row["state"] for row in report).items()))}


def assert_known_answers(report):
    rows = report["edge_rows"]
    expected = [
        "single_candidate_each_layer", "review_candidate_multiplicity",
        "nonunique_edge_id", "nonunique_edge_id", "time_conflict",
        "edge_only", "missing_id", "edge_only",
    ]
    checks = [
        ("all edge rows retained", len(rows) == 8),
        ("classification sequence", [row["state"] for row in rows] == expected),
        ("offset conversion candidate", rows[0]["origin_refs"] == ["origin.jsonl:1"] and
         rows[0]["app_refs"] == ["app.jsonl:1"]),
        ("multiple candidate refs retained", rows[1]["origin_refs"] == ["origin.jsonl:2", "origin.jsonl:3"] and
         rows[1]["app_refs"] == ["app.jsonl:2", "app.jsonl:3"]),
        ("duplicate ID candidates not assigned uniquely", rows[2]["origin_refs"] == rows[3]["origin_refs"]),
        ("time-conflict refs retained", rows[4]["origin_refs"] == ["origin.jsonl:5"] and
         rows[4]["state"] == "time_conflict"),
        ("nearby orphan not assigned to R005", rows[5]["origin_refs"] == [] and rows[5]["app_refs"] == []),
        ("blank ID not joined", rows[6]["origin_refs"] == [] and rows[6]["app_refs"] == []),
        ("cache label retained without invented upstream", rows[7]["cache"] == "HIT" and rows[7]["origin_refs"] == []),
        ("orphan evidence retained", report["orphan_refs"] == ["app.jsonl:6", "origin.jsonl:6"]),
    ]
    failures = [name for name, ok in checks if not ok]
    if failures:
        raise AssertionError(failures)
    return len(checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new output directory")
    args = parser.parse_args()
    out = args.output
    out.mkdir(mode=0o700, parents=False, exist_ok=False)
    for name, records in fixture().items():
        dump_jsonl(out / name, records)
    inputs = [out / name for name in ("edge.jsonl", "origin.jsonl", "app.jsonl")]
    before = {p.name: sha256(p.read_bytes()).hexdigest() for p in inputs}
    rows = [read_source(p) for p in inputs]
    report = correlate(*rows)
    if before != {p.name: sha256(p.read_bytes()).hexdigest() for p in inputs}:
        raise AssertionError("fixture inputs changed")
    checks = assert_known_answers(report)
    report["source_sha256"] = before
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{platform.python_implementation()} {platform.python_version()}")
    print(f"Fixture: edge={len(rows[0])}, origin={len(rows[1])}, app={len(rows[2])}")
    for key, count in report["states"].items():
        print(f"{key}: {count}")
    print(f"Orphan origin/application rows: {len(report['orphan_refs'])}")
    print(f"PASS: {checks} known-answer checks; input SHA-256 unchanged")


if __name__ == "__main__":
    main()
