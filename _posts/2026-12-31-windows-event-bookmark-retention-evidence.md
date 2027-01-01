---
title: 'Windows Event Log bookmarks: distinguish a collector restart position from retained evidence'
seo_title: Windows Event Log Bookmark and Retention Evidence
description: Reconcile Windows event collection bookmarks, retained channel bounds, subscriptions, filtered exports and ingestion
  receipts without assuming a successful restart proves continuity.
slug: windows-event-bookmark-retention-evidence
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0092
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/windows-event-bookmark-retention-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Windows event logs
- Evidence preservation
- Evidence quality
- Timelines
tools:
- Windows Event Log API
- Evidence worksheet
platforms:
- Windows
- Windows Server
artifact_types:
- EVTX
- Event bookmark
- Channel metadata
- Collector receipt
filesystems: []
methods:
- Retention qualification
- Collection checkpoint review
- Source reconciliation
level: Intermediate
use_cases:
- Defensive monitoring assurance
- Incident response
- Examiner training
version_scope: Win32 Windows Event Log API bookmark, subscription flags and log property documentation; Windows Vista/Server
  2008 or later desktop API. Confirm collector implementation, OS build and channel type.
execution_status: Documentation-reviewed procedure and fictional tabletop only. No Windows computer, actual event channel,
  client log, native subscription, export or collector was accessed or exercised.
prerequisites:
- Evidence preservation basics
- Windows event-channel concepts
- Understanding of event selection and collection checkpoints
related:
- preserve-windows-event-logs
- normalize-timestamps-without-inventing-a-timeline
- linux-audit-event-assembly-and-loss-evidence
- sha256-file-manifest-verification
content_sha256: eadaeae4d0eb6625e13eff05a979fe6d59fd0d805821c7aa279ec2b60c6eb66c
---

A Windows event collector may restart after a network interruption, resume from a saved bookmark and deliver new records without reporting an obvious startup error. That is useful operational behavior. It does not by itself establish that every event of interest between the last observed event and the new delivery was retained, selected or committed.

This guide covers the evidence question rather than building or changing a collector. It assumes an approved package of pre-existing channel metadata, collector receipts and exports, or the invented worksheet below. Do not establish a new subscription, alter event channels or read other people's logs for this exercise.

## 1. Distinguish the channel, the subscription and the destination

Microsoft's [Bookmarking Events documentation](https://learn.microsoft.com/en-us/windows/win32/wes/bookmarking-events) describes saving a bookmark associated with an event so that subsequent reads can use it as a position. The [EvtCreateBookmark reference](https://learn.microsoft.com/en-us/windows/win32/api/winevt/nf-winevt-evtcreatebookmark) specifically notes that a query spanning multiple channels has per-channel bookmark information, and a bookmark cannot be created for a log file with that function. An exported EVTX file is therefore a distinct evidence object; do not assume its replay or parser has the same checkpoint semantics as an active-channel subscription.

Preserve identifiers at every boundary. A display label such as "System" is not a unique key across all hosts and historical channel instances. Associate the bookmark with the identified source and channel, exact query and subscription implementation, acquisition or checkpoint time, and any recorded log lifecycle boundaries. Preserve the original XML checkpoint, not just a displayed record number.

A useful review follows these four distinct stages:

| Stage | Evidence to reconcile | What it cannot establish alone |
|---|---|---|
| Source | Channel identity, retained record bounds, configuration and collection time | Retention during an earlier unobserved interval |
| Selection | Query/filter, query diagnostics, subscription mode and checkpoint | All records outside the selection |
| Delivery | Collector's delivery or processing receipts, errors and retries | Durable storage by the destination |
| Storage | Confirmed commit receipts or independently scoped export/inventory | All earlier source events or an absence of collection failures |

Collector integrations may checkpoint on receipt, after conversion, or after a separately confirmed durable write. Those are product-specific choices, not guaranteed by the mere availability of the Windows bookmark API. Obtain the implementation's version and documented checkpoint contract.

## 2. Read missing-bookmark behavior explicitly

The [EVT_SUBSCRIBE_FLAGS reference](https://learn.microsoft.com/en-us/windows/win32/api/winevt/ne-winevt-evt_subscribe_flags) distinguishes subscriptions beginning at the future, the oldest retained record, or a saved bookmark. A subscription beginning after a bookmark selects events matching the subscription query. With strict behavior requested, an unavailable bookmarked event can cause the subscription call to fail; without strict behavior the service may resume after the nearest event instead. The API also provides for notification of missing records in strict mode. Determine whether such diagnostics were actually retained by the particular collector.

The documentation separately describes a flag allowing recovery from some query syntax errors. The retained query may not express the originally intended selection in such a case. Record the original request, effective selection if observable, and all diagnostics. Do not treat a successfully established subscription as proof that its selection exactly matched the intended criteria.

The key evidence question is whether the earlier committed checkpoint belongs to the same source and channel context as the current retained bounds. If the earlier record is unavailable and a collector resumes successfully, a gap assessment is required. If strict resume failed, preserve that failure as evidence rather than silently replacing the checkpoint with a newly observed record number. Do not infer that a particular event was overwritten unless independent evidence supports that conclusion.

## 3. Qualify retained log metadata at its own observation time

The [EVT_LOG_PROPERTY_ID reference](https://learn.microsoft.com/en-us/windows/win32/api/winevt/ne-winevt-evt_log_property_id) describes properties including oldest record number, number of records, log creation and modification timestamps, file size and a full indicator. These are source-level observations distinct from destination records.

A circular channel may continue to accept new records while older material ages out. The documented full indicator is false for circular or automatically backed-up sequential logs; a false value therefore does not demonstrate complete historical retention. A present-day oldest record number describes the observation, not necessarily the range available yesterday. Do not reconstruct a remote collector's missing interval solely from that current value.

For a saved source metadata report, record whether the observation describes a channel or log file, the source identity, collection time and utility/API version. Keep raw record numbers and timestamps alongside any normalized values. Confirm lifecycle boundaries independently before comparing record IDs. A filtered event derivative may have non-consecutive record IDs even if collection is functioning exactly as selected; treat gaps in a filtered list differently from an independently established gap in its source.

## 4. Reconcile four invented checkpoint cases

Assume the following input was supplied by an instructor. The numbers are fictional, assigned to the same channel context only where explicitly indicated, and have no wall-clock mapping. "Committed" means the fictional destination issued a durable receipt, not merely that a callback delivered a row.

| Case | Earlier checkpoint | Later evidence | Narrow interpretation |
|---|---|---|---|
| A | Record 100 committed | Same source; oldest retained 95; resume and receipts recorded for selected records 105 and 110 | Compatible restart for the selected records; intervening IDs need not match the query |
| B | Record 100 committed | Same source; oldest retained 120; restart success but bookmark unavailable and non-strict behavior documented | Earlier part of the source interval cannot be recovered from that observed retained channel alone |
| C | Record 100 received, destination commit unknown | Same source; collector advances checkpoint, record 105 committed | Receipt and durable storage differ; record 100's destination status needs corroboration |
| D | Record 100 committed on source instance A | Later bookmark display and records supplied for source instance B | Do not join numeric record positions across the unqualified source boundary |

Record 100 in case A is within the observed numeric bounds, but those bounds do not independently confirm the event's presence at resume or prove that downstream duplicates were handled correctly. In case B the retained metadata indicates an unavailable earlier range; it does not enumerate all the events that were generated in it, or prove which would have matched the query. In case C a later durable receipt does not cure missing proof of an earlier write. In case D the first task is source identity, not arithmetic.

## 5. Produce a reproducible continuity finding

Keep the analysis read-only against copies; preserve source package hashes, report the exact collector version, query, stream identity, checkpoint material, diagnostics and commit receipts used. Define what counts as a duplicate in the actual destination; record any deduplication or normalization before comparing counts. Do not suppress equivalent records from another host because their numeric IDs happen to match.

For each relevant interval, specify the time coverage actually observed, gaps, query scope, collection settings and whether source and destination reconciliations were possible. As a reporting exercise, formulate a bounded conclusion such as: "The retained checkpoint and destination receipts support these selected event deliveries. The source interval before the oldest retained record could not be independently reconciled from the supplied artifacts." State whether missing diagnostics reflect collection limits or are unknown.

The [Windows log preservation guide](/writing/preserve-windows-event-logs/) addresses native export and evidence preservation; this reference concerns later collector/checkpoint continuity. Read the [timestamp guide](/writing/normalize-timestamps-without-inventing-a-timeline/) before converting event times and the [file manifest guide](/writing/sha256-file-manifest-verification/) before verifying a derivative package. No continuity or person-attribution claim follows from one successful subscription.

**Sources checked December 31, 2026:** Microsoft [Bookmarking Events](https://learn.microsoft.com/en-us/windows/win32/wes/bookmarking-events), [EvtCreateBookmark](https://learn.microsoft.com/en-us/windows/win32/api/winevt/nf-winevt-evtcreatebookmark), [subscription flags](https://learn.microsoft.com/en-us/windows/win32/api/winevt/ne-winevt-evt_subscribe_flags), and [log metadata properties](https://learn.microsoft.com/en-us/windows/win32/api/winevt/ne-winevt-evt_log_property_id). Documentation and fictional reasoning only.
