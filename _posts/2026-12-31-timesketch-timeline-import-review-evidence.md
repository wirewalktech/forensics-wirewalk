---
title: "Timesketch timeline review: verify imports, search scope and analyst annotations"
seo_title: "Timesketch CSV and JSONL Import and Search Evidence Review"
description: "A safe Timesketch import and review qualification method: preserve original rows, verify indexing and selected timelines, reproduce query results and distinguish analyst annotations from source events."
date: '2026-12-31T10:43:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T10:43:00-05:00'
version: '1.0'
doc_id: WW-F-A-0069
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: timesketch-timeline-import-review-evidence
permalink: /writing/timesketch-timeline-import-review-evidence/
content_type: Technical Guides
format: Step-by-step guide
topics: [Tool validation, Timelines, Evidence quality]
tools: [Timesketch, OpenSearch, Plaso]
platforms: [Cross-platform]
artifact_types: [JSONL, CSV, Indexed timeline, Search view, Analyst annotations]
filesystems: []
methods: [Import reconciliation, Search qualification, Annotation provenance, Independent review]
use_cases: [Examiner training, Timeline analysis, Investigation reporting]
level: Intermediate
version_scope: "Timesketch release 20261014 and rolling official import, sketch and search guides reviewed December 31, 2026. Confirm installed version, importer, index mappings and UI before following the plan."
execution_status: "Documentation-reviewed procedure with invented JSONL teaching rows and expected search outcomes. No Timesketch or OpenSearch service, importer, search, export, annotation or deployment was tested."
prerequisites: [Evidence preservation foundations, Structured log review, An approved isolated lab with a locally administered Timesketch instance]
related: [plaso-extraction-coverage-and-export-evidence, normalize-timestamps-without-inventing-a-timeline, build-an-evidence-preservation-record]
content_sha256: a95fcd9eb9d9ceed0ad072586633eca5f71b1a3f69bb54ffbee409130547a6b9
---

A search interface can obscure the difference between the original evidence and an indexed interpretation. In Timesketch, a row displayed in Explore might be an imported event, an analyst-added event, or a source record projected through a query and a set of active timelines. Search results may also change because a timeline was added, a date filter was applied, or an annotation caused an analyst to hide a row.

This guide establishes a known-answer method for validating the transition from a preserved event package to a defensible review view. Timesketch's official [release 20261014](https://github.com/google/timesketch/releases/tag/20261014) and rolling user documentation are the version scope. Timesketch and OpenSearch were not executed for this article. Use only invented records in an independently approved local teaching instance isolated from external services. Never upload actual evidence to an unapproved hosted instance, diagnostic service, external analyzer or model.

## Preserve import lineage before opening a sketch

The [CSV and JSONL import guide](https://timesketch.org/guides/user/import-from-json-csv/) documents three required semantic fields for rendering events: a message, a date/time value in ISO 8601 form, and the meaning of that timestamp. They are represented by `message`, `datetime` and `timestamp_desc`. Additional source-specific fields may be supplied. The importer offers header mapping when the mandatory fields are missing; mapping can combine or rename fields or supply a fixed description.

A default timestamp description can obscure the difference between a recorded occurrence time, document-modification time and export time. Do not fill an unknown meaning simply to make import succeed. Maintain the mapping record and the original bytes, including rows withheld for invalid or ambiguous timestamps. An analyst should be able to identify the precise derivative associated with an indexed row.

Before import, record:

- Source identifiers, package membership, file digest and row counts independently established outside Timesketch.
- How raw timestamps were converted, where uncertainty remains, and which field identifies the source record.
- The exact importer version, mapping choices, expected data types and approved timeline scope.
- Which records are intentionally excluded, duplicated or aggregated, with reasons and retained original data.
- Whether enrichment and manual annotation are allowed, and whether external access is blocked.

For a CSV file, count parsed records, not physical text lines, because quoted messages can contain newlines. For JSONL, distinguish structurally invalid lines from rows intentionally omitted. A successful upload response is only a transport result.

## Create a closed teaching package

The invented records below have no relation to any real host, user or activity. Copy the first three lines into a new local file named `training-a.jsonl` and the next two into `training-b.jsonl`. Store them outside the service so that a clean copy remains available for comparison. Each record deliberately carries an independent `source_ref`; the two LABALPHA records share a timestamp and message but represent different source references.

`training-a.jsonl`:

```json
{"message":"LABALPHA","datetime":"2024-02-03T04:05:00+00:00","timestamp_desc":"Training observation time","source_ref":"A01","fixture_group":"A"}
{"message":"LABALPHA","datetime":"2024-02-03T04:05:00+00:00","timestamp_desc":"Training observation time","source_ref":"A02","fixture_group":"A"}
{"message":"LABBETA","datetime":"2024-02-03T04:06:00+00:00","timestamp_desc":"Training record creation time","source_ref":"A03","fixture_group":"A"}
```

`training-b.jsonl`:

```json
{"message":"LABALPHA","datetime":"2024-02-03T04:05:00+00:00","timestamp_desc":"Training record creation time","source_ref":"B01","fixture_group":"B"}
{"message":"LABGAMMA","datetime":"2024-02-03T04:07:00+00:00","timestamp_desc":"Training observation time","source_ref":"B02","fixture_group":"B"}
```

The extensions are required for the documented import path. The teaching package comprises exactly five JSONL objects and five distinct source references. Its timestamps have explicit offsets, and its matching tokens deliberately avoid punctuation or unusual word boundaries. These are authored known answers, not results from an actual import.

## Import and reconcile before analysis

The official [sketch overview](https://timesketch.org/guides/user/sketch-overview/) describes a sketch as a collaborative workspace that holds multiple timelines and views. In the approved training instance:

1. Create a fresh private sketch for the exercise. Confirm only authorized lab users have access and do not add existing timelines containing real data. Record the sketch identifier and version information.
2. Import the two files separately using the documented timeline import interface. Name each timeline to associate it with its independent package record. The files already contain the required fields; do not remap them unnecessarily.
3. Record the status of each timeline and inspect available import or indexing error information. Do not accept a processing or failed timeline as complete. Wait for documented readiness and verify beyond the status badge.
4. In Explore, inspect an event from each timeline to confirm all intended fields, including `source_ref`, are represented. Reconcile the visible source references with the independently enumerated input.
5. Record displayed time-zone settings and compare explicit UTC values after accounting for display conversion. Preserve the original values and descriptions; avoid silently rewriting either.
6. Keep the two timeline identities and all analysis subsets in the review manifest. Do not combine them in a way that loses source membership.

If a timeline reports fewer than expected records, distinguish validation rejection, mapping failure, incomplete processing, duplicate behavior, and display filtering. A count alone does not distinguish these. Record any disagreement and use a new disposable sketch or timeline for a repeat, preserving the first run's review record.

## Qualify the search view against known answers

The [search guide](https://timesketch.org/guides/user/search-query-guide/) documents fielded queries and Boolean operators. The following are expected review observations, not screenshots or tested search returns. Clear prior query state, date filters, manually hidden events and any other narrowing controls before starting each test; select the stated timelines. Confirm the actual field capabilities and query behavior of the installed index rather than assuming defaults.

| Selected timeline(s) | Query | Expected source references |
|---|---|---|
| A | `message:"LABALPHA"` | A01, A02 |
| B | `message:"LABALPHA"` | B01 |
| A and B | `message:"LABALPHA"` | A01, A02, B01 |
| A and B | `message:"LABALPHA" AND timestamp_desc:"Training record creation time"` | B01 |
| A and B | `message:"LABGAMMA"` | B02 |
| A and B | `message:"LABDELTA"` | No matching teaching row |

Test that a change of timeline selection changes the result while the query remains constant. Check the actual matching source references, not simply the count at the top of a results table. A record may be visible on one page but not another. Two visually identical records do not necessarily represent a duplicate source event; here they explicitly have different provenance.

For real sources, field mappings matter. The import documentation describes long indexed strings that remain searchable as text while specific keyword or wildcard representations can be unavailable. Verify the actual field and mapping before using exact-match, wildcard, sorting or aggregation behavior as evidence of absence. A source field that was renamed in a new processing release also requires fresh query validation.

## Preserve analyst-layer changes separately

Timesketch's [basic concepts guide](https://timesketch.org/guides/user/basic-concepts/) distinguishes timeline events, comments, tags, views, stories and manually added events. Document any authorized analyst action and separate it from the source event. If an instructor adds a training note, it is an annotation to an existing observation. The reviewed basic concepts guide describes creation of manual events via the API client rather than the web UI. A manually added event with a chosen date is an investigator-created record, not proof of an independently recorded historical event.

The [search guide](https://timesketch.org/guides/user/search-query-guide/) explains that saved searches carry query and presentation context. Record the full view definition, explicit selected timelines, time zone, filters, hidden-event state, analyst identity or training role, run date and the exported subset. Save a separately traceable input inventory. For later reproduction, the same query against expanded or changed timelines may produce different findings. A saved view name alone is not a fixed evidentiary result.

Check what an export actually includes. The [sketch overview](https://timesketch.org/guides/user/sketch-overview/) and [CLI documentation](https://timesketch.org/guides/user/cli-client/) distinguish sketch-level exports containing investigation material from the command client's ordinary event-export path. Retain the original packages, inspected subset, relevant view and annotations alongside a reproducibility record. Do not assume a convenient export contains every input or every piece of analysis context.

## Version-specific compatibility requires a gate

Release 20261014 sets a minimum supported Plaso package version of 20260720, changes legacy storage-file compatibility and notes field renamings. Its maintainers describe exporting older Plaso storage with the matching older psort version to JSONL as a compatibility route. Preserve the original storage and record that transformation independently before importing the converted derivative. Verify input schema, record counts and known source references; recheck custom saved queries targeting renamed fields instead of blindly reusing them.

For a real examination, obtain authorization and suitable privacy, integrity and retention review before using a collaborative service. The laboratory exercise qualifies five known source records and six intended search outcomes if executed; it is not a measurement of indexing completeness or search recall for arbitrary evidence. Clean up only the disposable training sketch and copies after retaining the approved exercise records. Refuse to equate an empty query result with absence of an underlying action.

## Primary references

- Timesketch, [release 20261014](https://github.com/google/timesketch/releases/tag/20261014).
- Timesketch, [Import from JSON or CSV](https://timesketch.org/guides/user/import-from-json-csv/).
- Timesketch, [Sketch overview](https://timesketch.org/guides/user/sketch-overview/).
- Timesketch, [Basic concepts](https://timesketch.org/guides/user/basic-concepts/).
- Timesketch, [Search query guide](https://timesketch.org/guides/user/search-query-guide/).
- Timesketch, [Command line client](https://timesketch.org/guides/user/cli-client/).

Documentation reviewed December 31, 2026.
