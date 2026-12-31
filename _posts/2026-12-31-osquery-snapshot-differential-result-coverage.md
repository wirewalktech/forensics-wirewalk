---
title: "osquery evidence review: distinguish snapshots, differential rows and missing history"
seo_title: "osquery Snapshot vs Differential Results: Forensic Coverage"
description: "Reconcile osquery 5.18.0 snapshot and differential records, epoch boundaries, query and logger configuration, and uncertainty with a ten-case synthetic exercise."
date: '2026-12-31T10:43:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T10:43:00-05:00'
version: '1.0'
doc_id: WW-F-A-0070
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: osquery-snapshot-differential-result-coverage
permalink: /writing/osquery-snapshot-differential-result-coverage/
content_type: Technical Guides
format: Reproducible lab
topics: [Endpoint evidence, Logging, Tool validation, Evidence quality]
tools: [osquery, Python]
platforms: [Windows, Linux, macOS]
artifact_types: [Scheduled query result, Snapshot log, Differential log, Status log, Query configuration]
filesystems: []
methods: [Coverage assessment, State reconstruction, Known-answer fixture validation]
use_cases: [Endpoint evidence review, Log preservation, Defensive monitoring qualification]
level: Intermediate
version_scope: "osquery 5.18.0 configuration and logging documentation reviewed December 31, 2026. Closed synthetic row-model exercise executed under Python 3.12.16; no osquery build or endpoint tested."
execution_status: "Two local Python executions reproduced identical results for ten known-answer checks on invented unique rows. No osquery installation, query, daemon, endpoint telemetry, log parser or production system was exercised."
prerequisites: [Basic SQL result-set concepts, Evidence preservation foundations, Understanding of scheduled telemetry]
related: [build-an-evidence-preservation-record, linux-audit-event-assembly-and-loss-evidence, normalize-timestamps-without-inventing-a-timeline, preserve-windows-event-logs]
content_sha256: e7dd5a1972dd0f90d8656a99e27ad4cd3afc1c05e8571ef38b1d9a2a3858ba9e
---

A monitoring record with an added row is not necessarily evidence that an activity just began. A missing record is not necessarily evidence that nothing changed. These are especially important distinctions when an incident reviewer receives a partial export of osquery results without the configuration that generated them.

This guide concerns lawful review of an already authorized, preserved export or invented training data. It does not deploy endpoint monitoring, retrieve live system data or instruct readers to expand collection scope. The [osquery 5.18.0 logging manual](https://osquery.readthedocs.io/en/5.18.0/deployment/logging/) and matching [configuration manual](https://osquery.readthedocs.io/en/5.18.0/deployment/configuration/) provide a fixed documentation baseline. Check the actual installed release, source table, platform and deployment configuration separately.

## Separate observation from result representation

A scheduled ordinary table query returns a set of rows selected according to its SQL and table semantics. That is not an uninterrupted event history. An observation can miss brief intermediate states between executions. A projected column may omit the field that would distinguish two otherwise identical observations. Not all tables are ordinary sampled views: dedicated event tables have their own instrumentation and retention behavior and need separate qualification.

osquery documents two ordinary query logging approaches:

| Representation | Recorded information | Review limitation |
|---|---|---|
| Snapshot mode | Complete result of that execution | It describes the selected query result, not every state on the host or every intermediate change. |
| Differential mode | Rows newly present or no longer present relative to the preceding query result; initial ordinary query results are treated as additions | Baseline and subsequent coverage are necessary to reconstruct the selected rows. |
| Differential with `removed: false` | Additions without corresponding removal records | Historical membership cannot be reconstructed reliably from this stream alone. |
| Status logs | Daemon and query-health context | Not a replacement for query results or proof that every intended collection completed. |

The documented result formats also differ: per-row events use action and columns, batched records use a differential result object, and snapshot records hold a snapshot array. A batch is not a row; several individual event lines may represent changes from one run. Counting JSON lines as executions is therefore unreliable. Preserve original bytes, and validate the parser against the declared logger mode and schema before transforming them.

A row marked removed means it no longer appeared in the comparison result. This could reflect a changed projected value, a particular row leaving the query predicate, an observed object no longer being present, or another change in collection context. A removed row by itself does not prove object deletion, process termination, or an intentional act. Similarly, a pair of removal/addition records may correspond to a changed projected field rather than two separate physical operations.

## Establish what can be reconstructed

Collect no additional data beyond the approved evidence plan. Request existing preserved artifacts through the authorized examiner or custodian if more context is required. On a disposable working copy, record these fields:

- Matching source identity and host-Identifier configuration. A display hostname is not inherently unique or authoritative. Check changes, duplicate names and association with the approved source inventory.
- Full query name, exact SQL, projected schema, installed release, OS build, relevant table documentation, schedule and applicable configuration revision. A reused query name is not proof of an unchanged definition.
- Result mode, removed-row logging setting, logger plugin, scheduling and epoch context; preserve both numeric and string representations as received.
- Original container paths and digests, export time and bounds, logger destination and any available independent collection/forwarding health records.
- Source timestamps, downtime, status warnings, policy or software changes, retention and export restrictions. See [timestamp normalization](/writing/normalize-timestamps-without-inventing-a-timeline/) for retaining original time semantics.

The osquery 5.18.0 logging manual explains that a differential query can have a new initial result when the schedule epoch changes. The initial ordinary-query counter starts at zero; some event-table results can begin at one. Group according to source, verified definition and epoch. Do not apply a new initial result as a delta to an earlier epoch. A counter is not a unique identifier for each row. A gap may include unchanged executions that generated no differential results; it is not by itself proof of dropped messages. Conversely, adjacent counters do not independently demonstrate that every record in a run reached the destination.

The [configuration manual](https://osquery.readthedocs.io/en/5.18.0/deployment/configuration/) describes schedule intervals in terms of daemon runtime. Sleep can interrupt their progress; applicability rules and resource guardrails may also affect execution. Consequently a nominal interval is not an assurance of wall-clock observations at those precise times.

## A reproducible synthetic review

Suppose an invented ordinary table returns a unique, projected pair consisting of a fictional lab label and state. These independently specified observations are not actual telemetry:

| Execution | Known result | Expected differential |
|---|---|---|
| 0 | A ready; B ready | Add A ready and B ready (initial result) |
| 1 | A paused; B ready | Remove A ready; add A paused |
| 2 | A paused; B ready | No change |
| 3 | A paused; B ready; C ready | Add C ready |
| 4 | A paused; C ready | Remove B ready |

A full snapshot at execution 3 would contain all three rows. If the reviewer kept only the addition at that execution, they would know about a recorded difference but not the full result. If removal output was disabled, treating historical additions as current membership would keep B even after execution 4.

The Python exercise below processes only invented data. It models unique rows as sets, relies on independently supplied completeness and removal flags, and deliberately refuses reconstruction when necessary assumptions are missing. It does **not** parse real osquery records, model duplicates, verify those flags or authenticate an export. For reproducibility, download [the synthetic Python script](/assets/labs/osquery-result-replay/osquery-replay.py) and [the captured output](/assets/labs/osquery-result-replay/results.txt), or paste the following into a new disposable file. Read the code first and run with Python 3.12, offline and without elevated privileges.

```python
# Teaching fixture only: closed, synthetic rows; not an osquery log parser.
def replay(baseline, added, removed, *, complete, removals):
    if baseline is None or not complete or not removals:
        return None
    before, adds, drops = set(baseline), set(added), set(removed)
    if not drops <= before or adds & (before - drops):
        return None  # missing predecessor or duplicate in this unique-row model
    return tuple(sorted((before - drops) | adds))

a1 = ("lab-A", "ready")
a2 = ("lab-A", "paused")
b = ("lab-B", "ready")
c = ("lab-C", "ready")
cases = [
    ("change", (a1, b), (a2,), (a1,), True, True, (a2, b)),
    ("no change", (a2, b), (), (), True, True, (a2, b)),
    ("new row", (a2, b), (c,), (), True, True, (a2, b, c)),
    ("removed row", (a2, b, c), (), (b,), True, True, (a2, c)),
    ("baseline missing", None, (c,), (), True, True, None),
    ("coverage uncertain", (a2, b), (c,), (), False, True, None),
    ("removals suppressed", (a2, b), (c,), (), True, False, None),
    ("unexpected removal", (a2, b), (), (c,), True, True, None),
    ("duplicate addition", (a2, b), (b,), (), True, True, None),
    ("empty baseline", (), (a1,), (), True, True, (a1,)),
]
for name, baseline, adds, drops, complete, removals, expected in cases:
    actual = replay(baseline, adds, drops, complete=complete, removals=removals)
    if actual != expected:
        raise AssertionError((name, expected, actual))
    print(f"PASS: {name}")
print(f"{len(cases)}/{len(cases)} known-answer checks passed")
```

Two separate local Python 3.12.16 processes on December 31, 2026 produced identical standard output. The actual transcript follows; it reports known-answer checks against the closed fixture, not a measurement of the osquery engine.

```console
PASS: change
PASS: no change
PASS: new row
PASS: removed row
PASS: baseline missing
PASS: coverage uncertain
PASS: removals suppressed
PASS: unexpected removal
PASS: duplicate addition
PASS: empty baseline
10/10 known-answer checks passed
```

The successful empty-baseline test is different from the missing-baseline test: one establishes a known empty set, the other establishes nothing about the prior contents. For real datasets, row multiplicity, null handling, numeric types, incomplete batches, retransmission, order and parser-specific semantics need independent tests before accepting reconstruction. Do not silently collapse duplicate-looking projected rows.

## Review an authorized export

1. Keep an untouched supplied copy and work from a separate verified derivative. Inventory the artifacts and preserve the exact configuration/version context available.
2. Identify records within the same source, query definition and epoch. Distinguish snapshots, initial results and subsequent differential records; do not merge them merely because they share a label.
3. If a baseline, complete subsequent result coverage and removal semantics are established independently, apply qualified changes per execution. Compare resulting membership to an independently available, comparable snapshot at a documented observation point. If there is a mismatch, retain it for review instead of discarding it or guessing a repair.
4. If baseline or continuity cannot be established, preserve the individual observations and mark reconstructed state unresolved. Stop replay at an unexplained change in definition, epoch or source. A later qualified snapshot may establish a new observation, not repair missing earlier history.
5. Record actual configuration and collection limitations. Independent evidence of collection health is required; do not infer it just from a sparse results file. A known-answer absence in a qualified fixture is not a general completeness guarantee.
6. Record the reviewed input hash, parser version and settings, underlying records, derived table and reconciliation notes. Cleanup in the synthetic exercise means deleting only the expendable script and teaching outputs when no longer required; no native deployment or evidence alteration is required.

A defensible statement is narrow: an identified export recorded specified rows at certain scheduled observations, with stated gaps and reconstruction assumptions. An analyst cannot infer continuous absence, exact transition time, user intent or personal attribution from those records alone.

## Primary references

- osquery, [5.18.0 Logging](https://osquery.readthedocs.io/en/5.18.0/deployment/logging/).
- osquery, [5.18.0 Configuration](https://osquery.readthedocs.io/en/5.18.0/deployment/configuration/).

Documentation reviewed December 31, 2026.
