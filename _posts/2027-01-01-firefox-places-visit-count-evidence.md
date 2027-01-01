---
title: 'Firefox Places evidence: why a visit count can differ from the retained visit
  rows'
seo_title: Firefox Places Visit Counts, Transition Types and Evidence
description: Reconcile Firefox Places visit-count semantics, transition exclusions,
  timestamp precision and unresolved relationships using a closed synthetic SQLite
  lab.
slug: firefox-places-visit-count-evidence
date: '2027-01-01T13:11:01-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:11:01-05:00'
version: '1.0'
doc_id: WW-F-A-0164
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/firefox-places-visit-count-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- Browser evidence
- Database evidence
- Timelines
- Evidence quality
tools:
- Firefox
- SQLite
- Python
platforms:
- Cross-platform
artifact_types:
- Visit record
- Page summary
- Transition classification
- Bookmark association
- Raw timestamp
filesystems: []
methods:
- Schema qualification
- Count reconciliation
- Timestamp normalization
- Evidence interpretation
level: Intermediate
use_cases:
- Examiner training
- Authorized browser artifact review
- Evidence quality
version_scope: Mozilla Firefox-main nsPlacesTables.h revision 249bbe33a9a0e71fc46798e26dc9cf8b253579cf,
  nsPlacesTriggers.h revision d74d44d2161103853a99e893de6c21bce3e287a3, nsINavHistoryService.idl
  revision 34584aaaffc35358be189d67cf7fea3064e4da8d and Firefox-main PlacesUtils source
  reviewed January 1, 2027. These are source snapshots, not a supported browser-release
  claim. Synthetic fixture executed with Python 3.12.16 / SQLite 3.55.0.
execution_status: Eleven known-answer checks in a closed in-memory database passed
  twice locally with identical stdout; external-input argument rejection verified.
  No real browser, profile, browsing history, external database, network, acquisition,
  native Firefox behavior, or performance evaluated.
prerequisites:
- Read-only relational query concepts
- Timestamp normalization basics
- Python with SQLite support
related:
- chromium-history-url-visit-schema-evidence
- sqlite-wal-evidence-scope
- normalize-timestamps-without-inventing-a-timeline
- build-an-evidence-preservation-record
content_sha256: b612d77fba3f50a7a9e9fb0db3a715fbbca3bc97793aee0b3b844d5f83a53197
---

A Firefox Places page summary can show a count of two when the retained visit representation contains four rows. Those numbers need not contradict each other. The relevant Firefox source contains a deliberate rule that excludes certain transition classes from its page-level count, while maintaining a last-visit date using a different calculation. A raw SQL count of related rows is therefore not automatically the application's own count.

This is a forensic qualification problem, not a method for profiling someone's browsing. Browser-related records are highly sensitive. Examination of supplied evidence requires specific lawful authority, a defined question, appropriate collection scope and documented preservation. This article examines public source and an invented in-memory teaching model only; it does not describe searching for, opening or collecting browser profiles, reconstructing deleted history, tracking a person or interpreting a real user's visits.

## 1. Identify the thing being counted

Mozilla's [Places table definitions at the pinned source revision](https://raw.githubusercontent.com/mozilla-firefox/firefox/249bbe33a9a0e71fc46798e26dc9cf8b253579cf/toolkit/components/places/nsPlacesTables.h) distinguish three useful relations:

| Representation | Selected fields | Interpretation boundary |
|---|---|---|
| Page summary, `moz_places` | `id`, `url`, `visit_count`, `last_visit_date`, `frecency` | A page-related record; a count and a ranking value are different derived properties. |
| Visit record, `moz_historyvisits` | `id`, `place_id`, `from_visit`, `visit_date`, `visit_type` | A separate record associated with a page and classified by the application. Preserve raw fields and resolution status. |
| Bookmark record, `moz_bookmarks` | `fk`, `dateAdded`, `lastModified` | The bookmark can reference a page record; its own dates concern the bookmark, not necessarily a visit. |

Mozilla's [History API documentation](https://firefox-source-docs.mozilla.org/browser/places/History.html) also distinguishes page objects from visit objects. Its [Places observer documentation](https://firefox-source-docs.mozilla.org/browser/places/notifyObservers.html) explicitly describes page records remaining after associated visits have been removed if the page is bookmarked. A remaining page summary is thus not a substitute for a retained visit.

The cited table definitions contain additional columns beyond this article's subset. IDs in these relations should be qualified by the specific source database and state; no cross-copy continuity is inferred merely from equality of local integer keys. An unmatched reference is a reason to qualify the supplied representation, not to silently discard a record.

## 2. Apply the documented transition rule, not an intuitive count

The [Places transition enum at the pinned source snapshot](https://raw.githubusercontent.com/mozilla-firefox/firefox/34584aaaffc35358be189d67cf7fea3064e4da8d/toolkit/components/places/nsINavHistoryService.idl) describes distinct navigation classifications. The separate [Places trigger definitions at the pinned revision](https://raw.githubusercontent.com/mozilla-firefox/firefox/d74d44d2161103853a99e893de6c21bce3e287a3/toolkit/components/places/nsPlacesTriggers.h) describe the calculation that updates the page visit count on insertion and deletion of history-visit rows.

The following classification describes the reviewed trigger's increment decision, not which events a given release will actually write to its database:

| Known visit-type value | Source classification | Contribution per related row under reviewed rule |
|---|---|---:|
| 1, 2, 3 | Link, typed-category, bookmark | 1 |
| 5, 6 | Permanent or temporary redirect | 1 |
| 0, 4 | Invalid or embedded-content category | 0 |
| 7, 8, 9 | Download, framed link or reload | 0 |

The typed-category definition is notably broader than typing the whole address manually: the source includes selection through various history or location-bar interfaces. Redirects need not represent separate deliberate choices. A download classification alone does not establish that a complete file was successfully retained. These distinctions limit forensic inferences from the numeric code.

The reviewed trigger's exclusion test is numeric. The teaching validator deliberately recognizes only the known classes shown here. If a row contains an unsupported, unexpected or null value, the validator does **not** silently treat it as a verified contribution. Although an implementation might calculate an increment through its default branch, source review has not established the unknown value's semantics. Mark that group unqualified and identify the exact applicable implementation before making a count claim.

An arithmetic match establishes only consistency with the selected rule and retained subset. It is not proof of full acquisition, a complete browsing history or independent corroboration. A mismatch likewise does not prove deletion, manipulation or parser failure: possible explanations include an incomplete projection, an inconsistent capture boundary, unverified version behavior or an actual discrepancy that needs investigation.

## 3. Reconcile last-visit time separately

The reviewed insertion and deletion triggers also maintain `last_visit_date`. That calculation is separate from the count contribution: it selects the larger visit-time value at insertion and the latest remaining visit time at deletion. Consequently, a retained reload-class or download-class row can have a later visit time than the last row contributing to `visit_count`, under the reviewed source model.

Firefox's [PlacesUtils timestamp conversion source](https://searchfox.org/firefox-main/source/toolkit/components/places/PlacesUtils.sys.mjs) describes PRTime conversions between milliseconds and microseconds since the epoch, using integer truncation in the conversion to a JavaScript Date. For an integer epoch-microsecond timestamp, preserve the original value and produce a UTC display derivative using integer arithmetic, not a floating-point approximation. In this lab the known timestamp values are explicitly Unix-epoch microseconds.

For a supplied evidence artifact, verify the field-specific time semantics in the applicable source. Distinguish the timestamp resolution of a representation from the accuracy of its clock. Identical timestamps do not establish ordering; visit IDs and reference relationships add context, but neither local identifier order nor chronology alone establishes a real-world causal action.

## 4. Run an entirely synthetic known-answer exercise

Download the [lab script](/assets/labs/firefox-places-visit-count-evidence/lab.py), [fixture notes](/assets/labs/firefox-places-visit-count-evidence/README.md), [recorded output](/assets/labs/firefox-places-visit-count-evidence/observations.txt) and [SHA-256 manifest](/assets/labs/firefox-places-visit-count-evidence/SHA256SUMS).

Use Python 3 with its standard-library SQLite module in a local teaching environment. Run the downloaded script as:

```console
python3 lab.py
```

It takes no input path or other argument, creates its own database entirely in memory and closes the connection upon completion. It inserts five page labels (A through E), nine visit rows and a bookmark association, all invented. It then enables SQLite's query-only setting on that connection for the reconciliation section. No Firefox application, database file, browsing data, URL or network is accessed. There is no persistent database to restore or clean up.

The lab's own table names intentionally differ from native names. It does not implement the native Firefox database schema, temporary triggers, migrations, synchronization, pruning or ranking. It is a known-answer validation of a bounded comparison rule. In the grouped query, count the retained visit IDs independently, partition their class values into the supported contribution/exclusion sets, and retain an unknown category. Use a separate outer join to preserve a visit with no matching teaching page, and a separate self-join check for a previously referenced visit that is not present.

The following console excerpt was captured from Python 3.12.16 and SQLite 3.55.0 on January 1, 2027:

```console
Python 3.12.16; SQLite 3.55.0
label stored retained counted excluded unknown latestUTC_us status
A 2 4 2 2 0 1767225600000004 consistent
B 0 1 0 1 0 1767225600000005 consistent
C 0 0 0 0 0 None consistent
D 1 2 2 0 0 1767225600000006 mismatch
E 1 1 0 0 1 1767225600000007 unqualified
```

| Specimen | Correct limited conclusion |
|---|---|
| A | Four visit rows, two contribute to the reviewed count. Its summary count is consistent. |
| B | A reload-class row is retained with a stored count of zero; the count does not imply absence of a visit row. |
| C | A bookmark association is present without a retained visit. Neither the bookmark nor count establishes a visit. |
| D | Two known contributing records and a stored count of one are arithmetically inconsistent in this teaching data. A cause is not established. |
| E | Numeric class 77 has intentionally unsupported semantics. Do not force a count verdict. |

In addition, specimen visit 91 refers to absent page ID 99; visit 21 refers to absent predecessor ID 999. Neither record is removed. Two records for D share exactly the same raw timestamp. The script performs eleven explicit known-answer checks, including raw integer-to-UTC conversion and the distinction between the last recorded and last counted-class time. All passed in two local runs with identical stdout; the erroneous external-argument invocation was separately rejected. The downloaded full record contains the comparison values. No native Firefox execution or performance measurements were performed.

## 5. Qualify actual evidence and a derived report

The controlled fixture has no companion state. A real supplied SQLite artifact may have transaction state beyond the main file. [SQLite's WAL documentation](https://sqlite.org/wal.html) explains that the WAL is part of the persistent state when a database uses write-ahead logging. That does not establish that any particular Firefox evidence has that mode, no pending updates, or coherent companions. Qualification of a preserved source and its derivative view belongs before interpretation.

A defensible review record should identify the authorized question and source scope, document the source artifact/version identification and preserved state issued by the examiner, and record the exact derivative procedure. Keep the selected fields and raw numeric types, the inclusion rule and source revision, missing keys, unsupported values and aggregation results. Report an unresolved reference explicitly. Do not modify an original or initiate a browser process with a preserved source to try to make inconsistent numbers agree. Ask the qualified examiner to resolve version or acquisition gaps.

Use neutral language, for example: *The supplied derivative contains four rows associated with the identified page key. Two rows are in known count-contributing classes under the reviewed rule; the other two are in excluded classes. The stored count of two is arithmetically consistent. This comparison does not establish the completeness of the underlying records or the identity or intent of any person.*

The same reasoning applies more broadly to application artifact analysis: a derived statistic, event relationship and raw timestamp may each obey a different rule. Preserve those distinctions rather than replacing one representation with another. This is educational material, not a finding about a real browser, an assurance of recovery or legal advice.
