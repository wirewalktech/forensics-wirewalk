---
title: "Chromium history evidence: distinguish a URL summary from a recorded visit"
seo_title: "Chromium History SQLite: URL Rows vs. Visit Records"
description: "Qualify Chromium history URL summaries, visit relationships and timestamp semantics with a four-check in-memory SQLite exercise that uses only invented URLs."
slug: chromium-history-url-visit-schema-evidence
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0082
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/chromium-history-url-visit-schema-evidence/
content_type: Technical Guides
format: Reproducible lab
topics: [Browser evidence, Database evidence, Timelines, Evidence quality]
tools: [SQLite, Python, Chromium]
platforms: [Cross-platform]
artifact_types: [Synthetic SQLite database, URL summary, Visit row, Raw timestamp]
filesystems: []
methods: [Schema qualification, Timestamp normalization, Relational reconciliation, Evidence interpretation]
level: Intermediate
use_cases: [Examiner training, Authorized browser artifact review, Evidence quality]
version_scope: "Chromium source snapshots at visit_database.cc commit 2abf60f75c4975fe8bdd8174b3258a004b0004d6, current url_database.cc and transition declarations, and time.h commit c5403e727aaaa1419b919aaa2ef28bf8fb17a0dc, reviewed December 31, 2026. Source examples are not an assertion of a specific installed browser release. In-memory synthetic SQLite 3.55.0 exercise."
execution_status: "Four closed known-answer assertions executed locally using only an invented in-memory SQLite schema and reserved .invalid URLs. No browser or browser profile, actual browsing data, network request, browser history acquisition, native browser behavior, or Chromium parser was exercised."
prerequisites: [Read-only relational query concepts, Timestamp normalization basics, Python with SQLite support]
related: [sqlite-wal-evidence-scope, normalize-timestamps-without-inventing-a-timeline, build-an-evidence-preservation-record, correlate-nginx-apache-application-logs]
content_sha256: 6ed53fec79fdf8ec06d05903bf2c1b66cf4669fbd352f9b8981a863a6e32fdbc
---

A URL in a browser-related SQLite database is not itself an independently established visit. A count recorded on a summary row is not automatically the number of retained timestamped visit rows for that URL. The distinction matters whenever an examiner is asked to explain an apparent history timeline: forcing a summary and event table to agree can discard evidence of differences between representations.

This article shows the relational issue through an invented schema inspired by the public Chromium source. The exercise does not access a profile, locate browser data, recover deleted information, make network requests or review a person's browsing. In professional work, browser-related records can be highly sensitive; a qualified examiner needs specific authority, relevant scope and an approved preserved source before considering interpretation. No result here establishes human behavior.

## 1. Understand the schema before making a claim

Chromium's [visit database source at revision 2abf60f](https://chromium.googlesource.com/chromium/src/+/2abf60f75c4975fe8bdd8174b3258a004b0004d6/components/history/core/browser/visit_database.cc) defines a visit table with an identifier, a URL reference and visit time, as well as additional relationship and transition fields. The [URL database source](https://chromium.googlesource.com/chromium/src/+/main/components/history/core/browser/url_database.cc) separately represents URL text and aggregate information, including counts, title and last-visit information. Those are distinct levels of representation.

Do not assume one current code snapshot fully specifies a database made by another release or Chromium-based browser. Schema migrations, differences among supported platforms, product settings and source selection can affect the meaning and availability of records. Version-specific verification is a prerequisite for interpreting supplied evidence. Even within one supported schema, a derived report that includes only matched rows may hide relationships that could not be resolved.

For a lawfully acquired source the approved examiner should retain the actual schema identity, application/version information, original representation and acquisition metadata. SQLite's [write-ahead logging documentation](https://sqlite.org/wal.html) explains that the WAL belongs with the database's persistent state when copied. A database acquired without relevant companion material may not represent the intended state. This tutorial creates a new in-memory database, so it has none of those acquisition risks or claims.

## 2. Keep one visit and one URL row distinct

The teaching model contains three URL summaries and four visits. A URL identifier is the reference joining them, not a globally unique URL identity. Two visits may refer to a single URL row. One summary may have no corresponding visit in the supplied teaching subset. A visit may have an unresolved reference.

| Field in this teaching model | What to retain | What it does not establish |
|---|---|---|
| URL summary ID | Source database context plus ID | Global URL record identity |
| Summary count | Original numeric value | Number of rows present in the retained subset |
| Visit ID | Source database context plus ID | Human identity or an entire browser session |
| Visit URL reference | Linked summary ID or unmatched state | Proof of a network transfer |
| Visit time | Original integer, normalized derivative | A trusted clock or independent confirmation |
| From-visit reference | Original value and resolution state | A guaranteed cause or intentional human interaction |

Chromium additionally defines navigation transition types in its [page transition declarations](https://chromium.googlesource.com/chromium/src/+/main/ui/base/page_transition_types.h). The source models a core transition category and qualifying flags. A transition classification is recorded application metadata, not direct proof of a human's particular mental state. This exercise does not include or decode transition flags.

The [time source at revision c5403e7](https://chromium.googlesource.com/chromium/src/+/c5403e727aaaa1419b919aaa2ef28bf8fb17a0dc/base/time/time.h) describes its absolute time representation in integer microseconds relative to the UTC 1601 epoch. It distinguishes this representation from duration and monotonic time concepts. Conversion should retain integer precision, source value and the applicable time field semantics. A clock adjustment or an unreliable source clock can affect the real event time despite a mathematically exact conversion.

## 3. Run the in-memory exercise

Use Python with its SQLite module. It creates the database entirely in memory, with no file or browser path opened, and all URLs use the reserved training domain. Do not replace the fixture with someone's browser data. The deliberately unmatched visit is a model test, not a claim that Chromium produces this inconsistency in normal operation.

```python
import sqlite3
from datetime import datetime, timezone, timedelta

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE urls(id INTEGER PRIMARY KEY, url TEXT, visit_count INTEGER);
CREATE TABLE visits(id INTEGER PRIMARY KEY, url INTEGER,
                    visit_time INTEGER, from_visit INTEGER);
INSERT INTO urls VALUES
    (10,'https://training.invalid/index',3),
    (11,'https://training.invalid/catalog',1),
    (12,'https://training.invalid/unused',1);
INSERT INTO visits VALUES
    (1,10,11644473600000000,0),
    (2,11,11644473601234567,1),
    (3,10,11644473605000000,2),
    (4,99,11644473607000000,3);
""")

rows = db.execute("""
    SELECT v.id,u.url,v.visit_time,v.from_visit
    FROM visits v LEFT JOIN urls u ON u.id=v.url
    ORDER BY v.id
""").fetchall()
counts = db.execute("""
    SELECT u.id,u.visit_count,COUNT(v.id)
    FROM urls u LEFT JOIN visits v ON v.url=u.id
    GROUP BY u.id ORDER BY u.id
""").fetchall()

epoch = datetime(1601,1,1,tzinfo=timezone.utc)
converted = [(i,u,(epoch+timedelta(microseconds=t)).isoformat(),f)
             for i,u,t,f in rows]
assert len(rows) == 4
assert converted[1] == (2, "https://training.invalid/catalog",
                         "1970-01-01T00:00:01.234567+00:00", 1)
assert converted[-1][1] is None
assert counts == [(10,3,2),(11,1,1),(12,1,0)]
print("SQLite", sqlite3.sqlite_version)
for i,u,t,f in converted:
    print(i, u or "(unmatched)", t, f)
for i,s,c in counts:
    print("counts",i,s,c)
print("4/4 synthetic known-answer checks passed")
```

The local execution on December 31, 2026 produced:

```text
SQLite 3.55.0
1 https://training.invalid/index 1970-01-01T00:00:00+00:00 0
2 https://training.invalid/catalog 1970-01-01T00:00:01.234567+00:00 1
3 https://training.invalid/index 1970-01-01T00:00:05+00:00 2
4 (unmatched) 1970-01-01T00:00:07+00:00 3
counts 10 3 2
counts 11 1 1
counts 12 1 0
4/4 synthetic known-answer checks passed
```

The value 11644473600000000 is the difference between the epochs in microseconds, so the first fixture timestamp is exactly the Unix epoch. The second fixture adds 1,234,567 microseconds; using integer arithmetic retains the fractional precision. Count lines list the summary identifier, its stored summary count and matching retained visit count. No event column in the fixture claims to have been generated by Chromium.

## 4. Compare the result with its alternatives

An inner join from visits to summaries in the teaching model would return three rather than four visit rows. It would make the unknown URL reference disappear. A report starting from summaries alone would retain all three URL rows but collapse visits unless expanded deliberately. Reconciliation should account for each representation without silently altering it.

In a real authorized review an unexplained mismatch would warrant a documented check of schema, derivative selection, acquisition continuity and application behavior against relevant primary documentation. It would not establish deliberate removal, wrongdoing, browser corruption or unrecorded web requests by itself. A nominal URL string also says nothing independent about what a remote server sent or what a user saw. Other approved sources may establish network observations or application state, but their own coverage and identity boundaries must be evaluated.

The lab demonstrates four known answers about the hand-built relational fixture and no more. It does not test an actual history database, retention policy, history synchronization, browser navigation, extraction software, parsing of companion database files or clock accuracy.

## 5. Prepare a qualified report

For a review that has authority to proceed, record the provenance, supported schema and version, time conversion rules, count definitions and all unmatched relationships. Keep raw source values distinct from analyst-derived findings. Explicitly label each selection or exclusion; minimize sensitive output. Use a second reviewer to test whether the conclusion follows from the source representation rather than a plausible narrative. Where the source scope cannot be resolved, report the limitation and consult an appropriately qualified examiner.

The teaching database exists only during process execution. Exiting the interpreter disposes of the invented fixture; no acquisition, preservation original or external endpoint is modified. The code is freely reusable for the synthetic exercise, not a method of obtaining another person's data.
