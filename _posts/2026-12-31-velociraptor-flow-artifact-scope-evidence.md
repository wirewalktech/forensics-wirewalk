---
title: 'Velociraptor collection evidence: reconcile artifact scope, result rows and uploaded files'
seo_title: Velociraptor Flow Scope and Collection Evidence
description: Qualify supplied Velociraptor flow results using artifact definitions, execution limits,
  preconditions, uploaded files and independent coverage reconciliation.
slug: velociraptor-flow-artifact-scope-evidence
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0075
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/velociraptor-flow-artifact-scope-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Endpoint evidence
- Evidence quality
- Incident response
- Tool validation
tools:
- Velociraptor
platforms:
- Cross-platform
artifact_types:
- Collection request
- Artifact definition
- Result rows
- Query log
- Uploaded file
- Analyst notebook
filesystems: []
methods:
- Collection-scope review
- Coverage assessment
- Derivative verification
level: Intermediate
use_cases:
- Defensive incident response
- Examiner training
- Investigation reporting
version_scope: Velociraptor official living documentation on collecting artifacts, resource constraints,
  advanced fields, and offline collection data, reviewed December 31, 2026. Confirm actual client/server
  version and definitions from supplied material. No binary version tested.
execution_status: Documentation-reviewed evidence-review method and invented tabletop records only.
  No Velociraptor client/server, hunt, collection, upload, query, notebook or production endpoint
  was executed or accessed.
prerequisites:
- Evidence preservation foundations
- Conceptual understanding of endpoint telemetry and selective collection
- Authorized supplied training artifacts only
related:
- build-an-evidence-preservation-record
- osquery-snapshot-differential-result-coverage
- autopsy-ingest-coverage-and-integrity
- plaso-extraction-coverage-and-export-evidence
content_sha256: b2f38551e4b866383c9dfb66b67f149103cf6b65791f717e344b22f03cb34f28
---

A completed collection is not a statement that an endpoint contains every record needed for an investigation. A Velociraptor flow may contain selected results, files, and execution messages. Those representations are different, and their absence or presence has to be interpreted against the selected artifact definitions and collection request. The review method here begins after a lawful collection has already been supplied; it does not launch collections, deploy clients, search remote devices, or monitor people.

The project's [artifact collection documentation](https://docs.velociraptor.app/docs/clients/artifacts/) distinguishes the request and the separate views for execution logs, results, and uploaded files. Treat those views as evidence objects with separate provenance. Save the original collection container and approved existing exports before opening analysis derivatives. A screenshot is a useful explanation of a result selection but not a substitute for its underlying record set.

## 1. Establish the unit of review

Define a flow by the known client identity, collection identity, authorized time interval, and selected artifacts. If the source is an offline container, preserve the identity recorded at original collection separately from the identity assigned to any imported representation. The [offline collection documentation](https://docs.velociraptor.app/docs/deployment/offline_collections/collection_data/) explains that imported material can be viewed as a collection and its files and results analyzed within Velociraptor. An import is a later processing stage, not fresh evidence from the original endpoint.

Create a reconciliation record with a separate entry for every requested artifact and named result source. The entry should identify the definition supplied with the request, parameters, affected data scope, preconditions, expected kinds of results, and whether source files were intended to accompany rows. Avoid relying on the display label of an artifact. Two definitions with the same title could have different behavior when the selection was made. Record hashes or other stable version identifiers of the actual authorized definitions and dependencies when available. Otherwise mark their identity unverified.

Keep source identity and collected representation identity distinct. For example, a laptop inventory label might refer to more than one historical endpoint. Establish collection provenance before joining a result to another system. Do not infer that a person's account was responsible for the activity merely because the collection was associated with a particular device.

## 2. Resolve preconditions before interpreting an empty table

The project's [advanced artifact fields documentation](https://docs.velociraptor.app/docs/artifacts/advanced_fields/) describes artifact-level and source-level preconditions. A precondition that emits no qualifying rows can cause work to be skipped. Thus an empty result might mean the query ran and found no matching item, a prerequisite prevented execution, a parameter selected a narrower subset than expected, or no usable data was returned. The appropriate review language differs in each case.

For each requested source, answer these questions in order:

- Was the source applicable to this endpoint and its recorded configuration?
- Was it selected, and are the actual parameter values known?
- Did it start, complete, or report an exception?
- Did it have a chance to enumerate the intended evidence and emit results?
- Is the exported table complete for that source and has its pagination or later filtering been accounted for?
- Were source files expected to accompany those results, and were they delivered?

Write unknown for a question whose answer cannot be substantiated from the supplied material. A high-level success indicator alone is inadequate when the individual source is not identifiable in the logs.

## 3. Treat resource limits as evidence limitations

Velociraptor's [resource limit guidance](https://docs.velociraptor.app/docs/artifacts/resources/) describes time bounds, total-row bounds and upload-volume bounds. The total-row limit can terminate a collection; batch size is a different setting concerned with partitioning transmissions. Review the resolved limits as applied to the specific collection, not merely their documented defaults. A cap is operationally desirable but can change the evidentiary meaning of a result.

When a limit was reached, document any result rows already received as observations. Do not delete or treat those rows as invalid solely because another portion was not delivered. Conversely, an intact export of all received rows does not establish there were no further rows on the endpoint. Review query logs, transport evidence where supplied, and the final collection result alongside upload inventories. A limit associated with bulk-file transfer does not by itself specify what happened to result-row delivery. Avoid automatic estimates of the amount of missing evidence unless an independently documented denominator exists.

A follow-up collection, if separately authorized by the engagement owner, is a new observation at a new time. It cannot automatically be substituted for the earlier interval. The evidence record should preserve the earlier partial result and the distinct subsequent result, noting relevant time differences and changes.

## 4. Reconcile rows, files and interpretation

A result row may report a property of a source object, summarize it, or contain an extracted field. An uploaded file is a separate data representation. Not every artifact needs to supply one file per row; not every file contributes a unique row. Review the actual definition and intended output relationships rather than comparing raw totals as if equality were universally required.

If subsequent parsing in a notebook produced an additional row, preserve the notebook selection, inputs and export as derived analysis. Do not label it as a result captured from the endpoint. The [offline collection documentation](https://docs.velociraptor.app/docs/deployment/offline_collections/collection_data/) describes processing files from imported collections; track the transition from preserved file to derived results explicitly. A verification step can compare stable source identifiers and retained bytes against the original collection manifest.

## 5. Practice on these fictional review records

No Velociraptor software was used for this exercise. Names, counts and statuses are invented teaching data, not native schema fields or a recommended artifact set.

| Record | Supplied review information | Defensible initial disposition |
|---|---|---|
| F01 / source A | Applicable, completed, 12 emitted rows, full 12-row export known, no uploads expected | Qualified 12 observations in the stated scope |
| F02 / source B | Precondition not met, zero rows | Skipped; not a negative finding |
| F03 / source C | Query time limit encountered after 8 rows | Eight partial observations; completeness undetermined |
| F04 / source D | 10 result rows refer to three distinct promised file IDs; two file IDs present | Reconcile missing third file; do not invent its bytes |
| F05 / source E | Table screenshot shows five rows; export missing | Five displayed observations, full result unknown |
| F06 / source F | Later analyst notebook reports one additional match in preserved uploads | Derived finding; identify parser and source file |

On paper, assign each record a separate field for observation, scope, exception and remaining uncertainty. For F04, the relationship is explicitly ten rows to three distinct file identifiers. Neither expecting ten uploads nor reporting all ten source objects as captured is justified. For F05, a screenshot may omit pagination or filtering; the displayed five are not the total without more evidence. F06 needs a reference to the earlier preserved file and the later transformation, not a new endpoint timestamp.

## 6. Acceptance and reporting

A reviewed flow package passes an identification gate when all material supplied can be associated with the same collection or an explicitly documented derivative. It passes the integrity gate when packaging and individual hashes can be verified against the trust boundary established at handoff. It passes coverage review only for artifact sources whose selection, applicability, execution and returned representation are understood. These are independent determinations. Mark any unverified definition or omitted source file in the handoff.

Use measured language: “The supplied artifact A result contained 12 rows within the recorded collection parameters; no other source was reviewed.” Avoid “the endpoint was clear.” Retain original logs and the reconciliation sheet if a later reviewer needs to investigate contradictory evidence. Do not initiate further endpoint activity without separate authority. The method supports defensive teams with a repeatable record, not broader claims about an individual device, the collection tool's accuracy, or forensic completeness.
