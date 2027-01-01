---
title: 'SQLite FTS5 evidence: distinguish indexed tokens, current document rows and
  search coverage'
seo_title: 'SQLite FTS5 Forensics: External Content Index Coverage'
description: Review FTS5 external-content evidence and reproduce 20 native checks
  for missing tokens, stale hits, orphan rows and index consistency.
slug: sqlite-fts5-external-content-index-evidence
permalink: /writing/sqlite-fts5-external-content-index-evidence/
date: '2027-01-01T14:20:32-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T14:20:32-05:00'
version: '1.0'
doc_id: WW-F-A-0175
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Databases
- Database evidence
- Evidence quality
- Tool validation
tools:
- SQLite
- FTS5
- Python
platforms:
- Cross-platform
artifact_types:
- Database schema
- Full-text index
- Content table
- Query result
filesystems: []
methods:
- Index coverage review
- Source-result reconciliation
- Known-answer fixture validation
level: Intermediate
use_cases:
- Authorized database evidence review
- Search quality assessment
- Examiner training
version_scope: SQLite 3.55.0 in CPython 3.12.16 Linux; official FTS5 reference reviewed
  Jan 1, 2027. External-content FTS5 only; orphan content projection differs from
  legacy documentation illustration in this tested build.
execution_status: Twenty native known-answer checks passed on an in-memory SQLite
  3.55.0 classroom fixture. No application, external file, acquisition, production
  database or case examined.
prerequisites:
- SQLite virtual-table basics
- Token search concepts
- Disposable Python environment with FTS5
related:
- sqlite-wal-evidence-scope
- sqlite-rollback-journal-state-evidence
- firefox-places-visit-count-evidence
- forensic-finding-reproduction-record
content_sha256: 635c2991ca4f9ef8bc1b13959ad3f8909d2b00e6021e9ead5580b6bc53bab3d2
---

A SQLite database can contain a perfectly readable document table and an incomplete full-text search index over it. A forensic reviewer who searches only the index may find no match for a document that is actually present. Conversely, a returned search hit may refer to tokens that are no longer in the current document. Treat the index, referenced rows, and search operation as separate evidence sources.

This guide addresses **FTS5 external content**, not the older FTS3 or FTS4 modules, ordinary B-tree indexes, deleted page carving, browser-specific schema or a whole-device acquisition. The [SQLite FTS5 reference, sections 4.4.3 and 4.4.4](https://www.sqlite.org/fts5.html#external_content_tables) documents how the external content mode links an inverted index with a separate table or view in the same database. The native teaching experiment below ran on SQLite 3.55.0 bundled with Python 3.12.16. It is not a test of a commercial application or its historical configuration.

## 1. Draw the evidence boundary

An ordinary FTS5 table stores its own content, while external-content mode references another database object. Contentless variants have different rules. Do not assume a table with a search-like name uses any of these modes: obtain an authorized preserved schema, including its complete virtual-table definition and associated object definitions, from the acquired source.

For one external-content table, inventory the following independently.

| Source | What to identify | Why it matters |
| --- | --- | --- |
| Content object | Table or view name, row locator, projected columns | Defines the material returned for a located match |
| FTS virtual table | Module, `content` and `content_rowid` options, tokenizer, indexed fields | Defines which relation and text representation the search is intended to support |
| Index state | Acquisition set, database generation, companion files, native errors | Indicates whether the searchable structure is available, not whether it has covered every document |
| Synchronization logic | Triggers and their historical applicability, documented application update path | Current triggers do not establish that earlier rows were indexed correctly |
| Query record | Exact expression, filters, parameters, ordering, version, error state | A search result must be reproducible with the same material and settings |

If a view is referenced rather than a base table, retain its definition and dependencies. If a mapped row ID is not the underlying application's durable document identifier, establish the mapping before attaching any claim about the document. A locator that is valid in one database generation need not identify the same application object in another.

A virtual table query that simply scans external content may return rows directly from the source object. In contrast, a query using the full-text index identifies candidate row IDs from indexed tokens and retrieves projected column data separately. This is why visually similar result grids can represent very different operations. The [official FTS5 documentation](https://www.sqlite.org/fts5.html#external_content_table_pitfalls) warns explicitly about inconsistent states.

## 2. Separate document and index findings

In the fictional fixture, source row 10 begins with `violet folder` and row 20 contains `amber booklet`. The index is created after these rows, and is initially empty. A direct row scan sees both source rows. A search for the token violet returns none.

The fixture then indexes only row 10, and changes the content of that row to `indigo folder` without synchronizing the index. The old token violet remains a search hit whose displayed current text says indigo. The new token indigo returns no hit until the index is rebuilt in the disposable fixture.

| Observation | Supported narrow statement | Unsupported statement |
| --- | --- | --- |
| Base-row scan returns row 10 | The query presented row 10 in the preserved logical database view | The index contains every current token |
| Full-text search for violet returns row 10 | Its indexed candidate set linked the hit to row 10 | The current document contained violet |
| Full-text search for indigo returns no row | The specified search produced no match | The current content table had no indigo |
| Row-ID-only search returns 99 | Index query located identifier 99 | A corresponding document row currently exists |
| Requested document projection returns an error | Native search/content retrieval failed with the recorded error | The document is recoverable or was deliberately deleted |

An important version observation arises here. The official external-content pitfalls example describes a missing content row being projected with a NULL text value. In our tested 3.55.0 fixture, querying only the row identifier returns 99, but attempting to retrieve its text raises `SQLITE_CORRUPT_VTAB` with a missing-row error. Treat this as an observed fixture-specific variation; don't promise the error or NULL behavior on every build or query shape. Preserve the actual error, projection and version rather than silently converting the result to a blank hit.

## 3. Reproduce on synthetic data

The lab is entirely in memory. Its SQL creates original harmless classroom strings and deliberately exercises inconsistent states. It also invokes FTS5 special integrity-check and rebuild operations on this generated database only. **Never copy those write-shaped SQL commands into an evidence database or an operational service.** A rebuild changes the very index state under investigation and can destroy its significance.

Download the four companion files into an empty disposable directory:

- [fts_review.py](/assets/labs/sqlite-fts5-content-review/fts_review.py)
- [observed-run.txt](/assets/labs/sqlite-fts5-content-review/observed-run.txt)
- [README.md](/assets/labs/sqlite-fts5-content-review/README.md)
- [SHA256SUMS](/assets/labs/sqlite-fts5-content-review/SHA256SUMS)

After reading the script and checking the companion hashes, run:

```sh
python3 fts_review.py
```

The script accepts no data paths, never connects to a network, creates no database file, and checks 20 native results. It prints the exact Python and SQLite versions. If FTS5 is not available, or a different SQLite version projects the orphan differently, the result is a real environment difference or failed known-answer check to record. Do not modify the preserved result record to enforce a pass. The selected lines below are from the actual execution:

```text
base rows: [(10, 'violet folder'), (20, 'amber booklet')]
unqualified virtual scan: [(10, 'violet folder'), (20, 'amber booklet')]
empty index query: []
index-only integrity: 'accepted'
content-aware integrity: 'SQLITE_CORRUPT_VTAB'
old token retrieves current text: [(10, 'indigo folder')]
new source token unindexed: []
orphan rowid-only index hit: [(99,)]
orphan requested content: ('error', 'SQLITE_CORRUPT_VTAB', "fts5: missing row 99 from content table 'main'.'records'")
content-aware after rebuild: 'accepted'
PASS 20 explicit native SQLite checks
```

The [integrity-check documentation](https://www.sqlite.org/fts5.html#the_integrity_check_command) distinguishes the mode that validates the index structure from the external-table comparison requested using rank 1. The fixture's index-only checks accepted the deliberately inconsistent index while the comparison detected conflict. An accepted structural check therefore does not answer the separate source-consistency question.

After the controlled fixture rebuild, old and orphan tokens no longer match and the content-aware integrity check accepts the state. This is an instructional contrast, not a remediation recommendation for acquired data. The generated example does not establish whether a real index error came from failed synchronization, stale data, acquisition scope, an interrupted operation or another cause.

## 4. Review an authorized acquisition without altering it

Start from a preserved source set, not an application search widget or a database file collected without its relevant companion state. SQLite [WAL evidence considerations](/writing/sqlite-wal-evidence-scope/) and [rollback-journal state](/writing/sqlite-rollback-journal-state-evidence/) are separate acquisition questions. Use an approved examination plan before opening a coherent working derivative. Never let automatic recovery or maintenance alter the original. Record the source hashes, immutable original location, derivative construction, database generation, platform, SQLite build and FTS5 availability. Avoid exporting private text outside the approved environment.

On a suitable reviewed read-only working view:

1. Identify the schema and confirm that it actually uses external-content FTS5. Record the content object's identifier and row-key mapping.
2. Document the content object's coverage and search semantics: columns, tokenizer options, supported query grammar, filtering and app-specific document restrictions.
3. Compare selected known rows with controlled source and index views of the same coherent snapshot under an approved query plan. Preserve exact query, parameters and errors. Do not equate text substring matching with token matching.
4. Record findings as separate source-row existence, index candidate, projected text and consistency observations. Note absent data, incompatible versions, query errors and retention limits.
5. Have a reviewer repeat selected observations independently, using the same immutable derivative and separately recorded tools.

No original evidence or examination database is included in this guide. No attempt to rebuild or repair an existing database is authorized by this article.

## 5. Reporting and acceptance

For an illustrative review record, the claim might be: “The documented source row contains the word indigo in this coherent working snapshot, whereas the corresponding tested FTS query returned no row. An independent source/index consistency investigation remains needed.” That is stronger than an unqualified assertion that an application hid or removed a document. An error may warrant a revised query, tool check or a qualified examiner's advice rather than a database repair.

Record the result set digest, row references, error records, source/derived provenance, search dimensions and limitations with the [finding reproduction record](/writing/forensic-finding-reproduction-record/). If the source contents themselves are missing or the acquired database set is incoherent, stop and qualify the inference. A search failure is not proof of nonexistence, deletion, attribution or tampering. This lab validates a narrow native mechanism on one build, not the completeness of any case or production search.
