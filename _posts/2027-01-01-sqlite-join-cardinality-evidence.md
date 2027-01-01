---
title: 'SQLite forensic query review: reconcile join fan-out, missing matches and
  evidence counts'
seo_title: 'SQLite Forensics: Join Cardinality and Evidence Counts'
description: Reproduce SQLite join fan-out and NULL-aware counts, then reconcile source
  records with annotated rows before reporting a forensic finding.
slug: sqlite-join-cardinality-evidence
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/sqlite-join-cardinality-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Database evidence
- Evidence quality
- Documentation
tools:
- SQLite
- Python
platforms:
- Cross-platform
artifact_types:
- Relational tables
- Query results
- Evidence worksheet
filesystems: []
methods:
- Known-answer validation
- Query reconciliation
- Source verification
level: Intermediate
use_cases:
- Evidence review
- Examiner training
- Defensive security engineering
version_scope: SQLite SELECT and aggregate function documentation, checked 1 January
  2027; native SQLite 3.55.0 through CPython 3.12.16 for the closed fixture.
execution_status: Twelve native in-memory SQLite known-answer assertions passed; repeated
  output matched exactly. No vendor database, live system, case evidence or performance
  measurement.
prerequisites:
- Basic SQL SELECT and JOIN
- Evidence preservation fundamentals
- Disposable local Python environment
related:
- sqlite-wal-evidence-scope
- sqlite-fts5-external-content-index-evidence
- forensic-finding-reproduction-record
- csv-tabular-shape-evidence
doc_id: WW-F-A-0193
content_sha256: a70b55d2dba17ebed58b7f0534068f49ea089955d792043393559e5ad3f5c19b
---

An evidence review can correctly retrieve every source record and still report the wrong number. The mistake may be in the transformation rather than the record: a join against several tags, comments or case-review annotations multiplies the observations that have multiple matching annotations. Conversely, a filter intended to select matching labels can silently remove observations that had no match. The resulting number is a valid SQL result, but the unit of that result is not necessarily the unit the examiner intends to report.

This method concerns the cardinality and scope of a derived result, not recovery of lost database pages or discovery of underlying bytes. Its input is a small deliberately constructed classroom database. The analysis is useful when working from lawfully obtained, documented copies of record exports and when reproducing published counts, but it is not a method for accessing a live or third-party database.

## Separate the source and derived units

Define the question before writing a query. For example, are we counting native observations, populated label strings, matching label *records*, observations with at least one matching label, or distinct reviewed incidents? The last unit requires independent case-level classification that a label join cannot establish by itself.

| Unit | Suitable identifier | Common misleading shortcut |
|---|---|---|
| Source observation | Stable source ID plus source scope | Counting all joined rows |
| Annotation record | Annotation primary key | Counting non-null display text |
| Observation with a qualifying annotation | Observation ID and qualification predicate | Treating repeated matching labels as distinct observations |
| Unmatched observation | Source ID with explicit anti-match condition | Assuming absence after an inner join means no relevant source record |
| Derived label category | Recorded rule/version and label | Treating manual tags as native event data |

SQLite's documented SELECT processing identifies the join input relationships before result counting; joins derive combinations from the participating datasets and apply the stated constraints. A left outer join retains left-side rows without a corresponding right-side match and supplies NULL values for missing right-side fields. See [SQLite SELECT, FROM clause processing and WHERE clause filtering](https://www.sqlite.org/lang_select.html). SQLite's [aggregate function reference](https://www.sqlite.org/lang_aggfunc.html) separately defines the non-null counting behavior of count(X) and row counting of count(*).

These are engine semantics. They do not establish that the dataset was complete, that its identifiers have the intended real-world meaning, or that a reviewer was correct to attach any label.

## A closed native SQLite lab

The companion script creates two temporary in-memory tables without reading a disk image or external database. The observations are O1 through O4. O1 has three annotations, two with the same label; O2 has an annotation record with a null text value; O3 has a review label; O4 has none. Two additional annotations do not match any supplied observation, one because its foreign reference is O9 and one because its reference is NULL.

Download the [script](/assets/labs/sqlite-join-cardinality-review/join_review.py), [instructions](/assets/labs/sqlite-join-cardinality-review/README.md), [recorded output](/assets/labs/sqlite-join-cardinality-review/observed-run.txt), and [SHA-256 manifest](/assets/labs/sqlite-join-cardinality-review/SHA256SUMS) into a dedicated local directory. Verify the supplied byte hashes using a local SHA-256 implementation before running the script; the manifest is a transport check, not a signature. Review the code before execution. Run:

```sh
python3 join_review.py
```

The script accepts no input and opens only `:memory:`. It compares each result to a separately stated expected tuple; a mismatch raises an exception rather than being counted as a pass. The captured run used SQLite 3.55.0. A second native execution produced identical output. A different supported SQLite version may print a different version string; compare the ordered semantic results rather than requiring the version banner to match. No performance claim follows from this fixture.

The result groups answer different questions:

| Query result | Observed value | Interpretation |
|---|---:|---|
| Observations | 4 | Source observation rows in this constructed input |
| Annotation rows | 7 | All annotation rows, including two orphaned references |
| Inner join count(*) | 5 | Matching combinations, not five observations |
| Inner join distinct source IDs | 3 | Three observations with at least one matching annotation record |
| Left join count(*) | 6 | Five matching combinations plus one padded unmatched row |
| Left join count(annotation_id) | 5 | Matched annotation records |
| Left join count(label text) | 4 | Matched annotations with non-null text |
| Observations with review via EXISTS | 2 | Two stable IDs with the specifically qualifying text |

The distinction between O2's present annotation with unknown string value and O4's absent annotation is decisive. A display that replaces both with a blank may conceal this difference. Preserve both the nullable value and the row-presence indicator; do not silently translate NULL into "no annotation" or "no event."

## Review predicate placement

The fixture contains three query forms. A WHERE predicate on the matched label after a left join removes null-extended rows. It returns two O1 combinations and one O3 combination. Placing the same predicate in ON preserves all four original observations, with right-side NULL fields where no qualifying annotation exists. It still returns O1 twice because the matching label has two distinct records. An EXISTS subquery asks whether at least one qualifying annotation exists and returns O1 and O3 once each.

These three answers can all be appropriate—but for different questions. Choose the representation matching the reporting claim and preserve the other two as diagnostic worksheets when necessary.

For each result, store query text, parameters, engine version, schema or table definition, source snapshot identity, result shape and whether ordering was requested. When reproducing a report, retain both the original query and the corrected query rather than overwriting the disputed derivation. Record duplicate-key conditions and orphan results separately. A DISTINCT statement may legitimately define observation-level grain for a particular projection; it is not a substitute for investigating why duplicated rows arose or whether two different records have the same projected fields.

## Reconciliation and stop rules

1. Preserve the input bytes and acquisition/export provenance outside the analysis database. Use a verified working copy or a freshly created synthetic database, never run exploratory queries against a production source under this tutorial.
2. Identify the candidate primary and relationship keys. Record scope (such as source or tenant) if IDs are not globally unique. Establish key uniqueness; if it is not guaranteed, retain both competing matches for review rather than selecting one arbitrarily.
3. Count both input relations, matched and unmatched IDs, and matching annotation records. Keep NULL key rows and orphan references visible.
4. Compare a sample of grouped results with the native rows, including a repeated label, a present-but-null value and an unmatched observation. The classroom script's per-observation result provides such a known-answer sample.
5. Independently rerun the same query on the same verified snapshot. Establish the unit, filter boundary, and result order before comparing to a prior report.
6. Stop or qualify the reported number if the source scope, snapshot consistency, key definition, relationship cardinality, or label meaning is unresolved.

For a two-table inner equijoin with non-null keys, the number of matched combinations can be cross-checked by multiplying the occurrence counts on each side for each matching key and summing those products. For a left join, add each unmatched left row once. That algebraic check is independent of the presentation table and can expose an accidental many-to-many relationship, but it does not determine whether the keys are valid. Composite keys, collations, coercion, NULL semantics, multiple joins, additional filters and time-dependent relationships need separate treatment.

The lab deliberately uses simple text identifiers under default comparison behavior. It does not exercise Unicode collation, query planner equivalence, transaction consistency across files, or the semantics of another SQL dialect. In a genuine review these belong in the qualification record if relevant. Do not infer account action, identity, malicious intent or an actual incident count from a constructed association.

## A reporting worksheet

| Question | Record to retain |
|---|---|
| What was counted? | Named unit, defining query and denominator |
| What records were available? | Snapshot identity, input row counts and known source exclusions |
| Why were some rows multiplied? | Relationship cardinality and repeated-match examples |
| Why were some rows omitted? | Predicate placement, null handling and unmatched IDs |
| Could another examiner rerun it? | Exact query, parameters, tool version, independently repeatable checks |
| What remains unknown? | Missing source coverage, labels awaiting verification, ambiguity about identity or event grouping |

Report the number with its unit. "Two of four supplied observations had at least one matching review-label record" is supportable within the fixture; "there were two incidents" is not. A count is strongest when its denominator and transformation are as visible as its numerator.

## Primary references

- [SQLite SELECT](https://www.sqlite.org/lang_select.html), sections on FROM/WHERE and joins, checked 1 January 2027.
- [SQLite built-in aggregate functions](https://www.sqlite.org/lang_aggfunc.html), count(X) and count(*), checked 1 January 2027.
