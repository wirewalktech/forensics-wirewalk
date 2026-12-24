---
title: "Linux systemd journal evidence: native files, export streams and JSON"
description: "Compare native systemd journal files, binary-safe export streams and JSON views in a reproducible Linux lab; preserve log coverage and verify derivative limitations."
slug: systemd-journal-native-export-json-evidence
date: '2026-12-24T10:49:46-05:00'
revised: '2026-12-24'
author: Wirewalk Forensics Editorial
content_type: Technical Guides
topics:
- Evidence preservation
- Evidence quality
- Logging
- Linux systemd journal
tools:
- journalctl
- systemd-journal-remote
- Python
- sha256sum
platforms:
- Linux
level: Intermediate
prerequisites:
- Evidence foundations and basic Linux command line
- An isolated test environment with Python 3 and systemd journal tools
- An authorized journal working copy for any follow-on examination
layout: article
editorial: true
issued: '2026-12-24'
version: '1.0'
format: Reproducible lab
artifact_types:
- Native journal files
- Journal Export Format
- JSON Lines
filesystems: []
methods:
- Working-copy verification
- Structured export
- Known-answer fixture validation
use_cases:
- Linux endpoint evidence
- Log preservation
- Tool validation
version_scope: "systemd 257.13-1~deb13u1 and CPython 3.12.16 on Linux; upstream systemd 257.13 manual pages. Other distributions and releases require their own validation."
execution_status: "Executed an offline synthetic three-record import and four output views; 14 fixture assertions passed twice. No live journal, production source, or case material was examined."
permalink: /writing/systemd-journal-native-export-json-evidence/
doc_id: WW-F-A-0006
related:
- build-an-evidence-preservation-record
- preserve-windows-event-logs
- normalize-timestamps-without-inventing-a-timeline
last_modified_at: '2026-12-24T10:49:46-05:00'
content_sha256: aae612871d1b5fc4d94698f4dc434634bf587a2c8e7c4b9fe5782fb34ae86cc5
---

A Linux log export can be readable and internally consistent while leaving out information that was present in the original journal. It can also faithfully preserve every selected field while failing to cover an entire boot, service, machine or period. Those are different failure modes. A forensic preservation record should distinguish them.

This guide compares the systemd journal's native storage with three derivative formats: the Journal Export Format, JSON and a human-readable timeline. The reproducible exercise imports three deliberately invented messages into a private local journal file and examines only that file. It does not collect logs from the running system, connect to a remote machine, activate a listener or examine any real person's records.

The exercise ran with Debian's **systemd 257.13-1~deb13u1** and **CPython 3.12.16**. The upstream systemd 257 manual pages below were reviewed on December 24, 2026. This is a version-specific demonstration of a representation issue, not a benchmark or assurance about other distributions.

## Pick the preserved object before choosing an output format

The native journal's binary storage differs from an exported stream. It contains structures used for searching and indexing, and may support compression and cryptographic sealing; an export serializes entries rather than duplicating the original file. Compare the [systemd file-format specification](https://systemd.io/JOURNAL_FILE_FORMAT/) (the upstream document describes its format at systemd 246, not every later implementation detail) and the [Journal Export and JSON formats](https://systemd.io/JOURNAL_EXPORT_FORMATS/).

| Representation | Appropriate use | Boundary |
|---|---|---|
| Native journal file | Preservation of the acquired file's bytes and native structures; repeated offline analysis | A single file does not establish which other files existed or which entries were never retained. |
| Journal Export Format | Structured, binary-safe stream for transferring selected entries and repeatable downstream processing | Not a copy of the native container. The export is unindexed, and its entry population depends on selection and access. |
| JSON Lines from journalctl | Structured analysis, automated checks and reporting | Large field values can become JSON null without the appropriate option; binary and repeated values need explicit handling. |
| Short text view | Human triage or a report excerpt | Arbitrary structured fields and native metadata are not automatically represented. A displayed message is not the entire record. |

An export should be preserved when it is the authorized acquisition available, including when a native copy cannot be obtained. Record why that was the source. Do not call an imported copy of the export an original native journal.

## Why source coverage matters

A machine running a journal service does not guarantee that its journal contains all endpoint activity. Systemd 257 supports configurable volatile and persistent storage, including persistent storage with volatile fallback while the disk is unavailable. Namespace configurations can differ. Rotation, storage limits, access restrictions and rate limiting can alter the record population. Review the [journald.conf 257 documentation](https://www.freedesktop.org/software/systemd/man/257/journald.conf.html), particularly its storage, size, namespace and rate-limit settings.

Ask the responsible custodian or qualified examiner for the following context; record unavailable fields as unknown. Do not re-access a source merely because a worksheet contains a blank.

- **Authority and source:** approved machine or image identity, acquisition identifier, permitted period, collector and documented collection method.
- **Storage:** whether journal files were acquired from persistent, volatile or collector-side storage; each file's original path, size, acquisition state and hash. Identify active and rotated files where known.
- **Coverage:** permitted users, journal namespaces, machines, boot identifiers, time bounds, effective logging/retention settings at collection, and selection criteria. Record separately the first and last records actually observed.
- **Constraints:** absent files, unreadable sources, failed verification, rate suppression, clock changes, forwarding and collector delays. Configuration at collection may not establish historical configuration.
- **Provenance:** distinguish the supplied file or export from every derived stream, decoded view, normalized timeline and report. A successful hash verification applies to the specified bytes, not to absent history.

A live source continues to change; opening it, acquiring it or stopping it may introduce side effects. Decisions about collection from a running system or volatile storage belong in a separately authorized acquisition plan. Do not rotate, vacuum, flush, synchronize or change journal service configuration while following this exercise. Those are operations on the logging environment, not passive verification.

## Run the synthetic journal comparison

Download [the journal representation lab](/assets/labs/journal-format-comparison/journal_format_lab.py). The [lab notes](/assets/labs/journal-format-comparison/README.md) describe its known answers, provenance and output files. Use an isolated Linux lab and a distribution-provided, version-compatible journal-remote utility. The program needs no network connection and does not need privileges. It creates a new output directory, refuses an existing one, and points every analysis command at one manufactured file.

~~~bash
python3 journal_format_lab.py journal-representation-lab
~~~

On distributions where the local-file importer is supplied at a different location, pass its known executable path using --remote. Do not start its service or socket. The [systemd-journal-remote 257 reference](https://www.freedesktop.org/software/systemd/man/257/systemd-journal-remote.html) documents positional filename input and the explicit output destination used here. That offline mode is different from configuring network receipt.

The exercise begins with a deliberately synthetic export stream containing three records:

| Message | Additional invented fields |
|---|---|
| A | One ordinary class value |
| B | A field of 5,000 ASCII characters |
| C | Two values with the same field name and a four-byte binary value containing NUL and newline |

Every record contains the same training dataset marker. The synthetic clock fields and boot identifier are fixture data, not discovered host metadata. The importer constructs a new native journal file. Its container-level metadata and generated identity can vary across runs, which is why the lab compares known field values rather than demanding identical native-file hashes across independent imports.

The following are the principal analysis commands the program executes, shown as they would be run from inside the newly generated lab output directory and scoped to its generated file. The original supplied stream remains separate from the imported native file and the exports.

~~~bash
journalctl --file=synthetic-import.journal --verify
journalctl --file=synthetic-import.journal --no-pager -o json > default.jsonl
journalctl --file=synthetic-import.journal --no-pager --all -o json > all.jsonl
journalctl --file=synthetic-import.journal --no-pager -o export > native-export.bin
journalctl --file=synthetic-import.journal --no-pager --utc -o short-iso-precise > review.txt
~~~

The file selection is crucial. Bare journalctl reads locally available journals; an explicitly named test file makes the analysis source deliberate. In a separate investigation, never substitute an unqualified command when the intended working copy is not available.

## What the executed test established

This is an excerpt of the actual lab's stdout on December 24, 2026, not a diagnostic result from a real endpoint:

~~~text
Python 3.12.16
journalctl: systemd 257 (257.13-1~deb13u1)
journal-remote: systemd 257 (257.13-1~deb13u1)
journalctl --verify exit: 0
PASS: default.jsonl has all three fixture records
PASS: all.jsonl has all three fixture records
PASS: default JSON long field is present as null
PASS: --all JSON retains the 5000-byte long value
PASS: absent field remains absent
PASS: default JSON retains two tag values
PASS: default JSON retains the four raw bytes
PASS: --all JSON retains two tag values
PASS: --all JSON retains the four raw bytes
PASS: native export contains entire long field
PASS: native export contains length-prefixed binary field
PASS: native export contains both tag values
PASS: short text has three messages but not custom field payloads
PASS: synthetic input bytes unchanged
~~~

All 14 fixture assertions passed. A second run in a different new directory produced an identical summary and byte-identical synthetic input. A deliberate rerun against the existing output directory exited 1 with FileExistsError, before rebuilding its source. The importer reported writing three entries. The internal-consistency check returned success; no cryptographic sealing verification was attempted.

The practical lesson is a distinction between **missing** and **limited representation**. Record A has no long field. Record B has one, but default JSON represents it as null. The same record exported with --all retains the complete 5,000-byte value. A script that collapses missing keys and null values into the same blank spreadsheet cell loses the ability to tell these situations apart.

The [journalctl 257 output-format reference](https://www.freedesktop.org/software/systemd/man/257/journalctl.html) documents the default JSON size boundary at 4,096 bytes and the use of --all to remove that boundary. It also documents repeating fields and raw byte-array encodings. The test deliberately used a 5,000-byte value rather than attempting to establish every possible boundary condition.

For record C, both JSON views retained the two tag values as an array and the raw binary value as [65, 0, 10, 66]. These arrays have different meanings. A parser that assumes every array is a list of independent text observations, or every array is a byte sequence, can misrepresent the source. Carry field shape and type into the derivative; compare them with the export format when necessary. Do not flatten an array by taking only its first item.

The export format retained the long value, both tag values and the length-prefixed binary field. It cannot generally be parsed by splitting every blank line or equals sign: binary-safe fields encode byte length and may contain newline bytes in their payload. Use maintained libraries/tools and known-answer fixtures rather than a simplistic text parser. The short text view displayed the three synthetic messages but omitted the custom field payloads.

This is an exercise against one controlled dataset, not a proof that the utility or every downstream parser will correctly represent all valid journals.

## Verify an authorized working copy, not the source system

For a separately authorized examination, start with a stable file obtained through the approved collection process. Preserve the master under appropriate access controls and work from a verified duplicate. The example commands below are intentionally restricted to a single, already supplied working-copy file. Journalctl's --file option can also accept patterns and multiple selections; if multiple files are needed, inventory and record each explicitly.

First confirm the duplicate matches its acquisition record. Then, from the isolated analysis workspace that contains a working copy named supplied-working.journal, the following produces a new derivative directory. Refuse to proceed if the supplied path is not the intended approved working copy. The commands do not include any live collection.

~~~bash
set -eu
umask 077
test -f supplied-working.journal
mkdir journal-derivatives

sha256sum supplied-working.journal > journal-derivatives/source-before.sha256
journalctl --version > journal-derivatives/tool-version.txt
journalctl --file=./supplied-working.journal --verify \
  > journal-derivatives/verify.txt 2>&1
journalctl --file=./supplied-working.journal --no-pager -o export \
  > journal-derivatives/records.export
journalctl --file=./supplied-working.journal --no-pager --all -o json \
  > journal-derivatives/records.jsonl
sha256sum supplied-working.journal > journal-derivatives/source-after.sha256
cmp journal-derivatives/source-before.sha256 journal-derivatives/source-after.sha256
sha256sum journal-derivatives/records.export journal-derivatives/records.jsonl \
  > journal-derivatives/derivatives.sha256
~~~

These command options were exercised in the synthetic lab; this separate working-copy shell sequence is a documentation-reviewed pattern, not an executed real-source procedure. Inspect errors and output before drawing conclusions. A nonzero verification or export status stops the sequence. A zero exit does not establish read completeness; review warnings and output coverage. Keep the source and error records, and do not try to repair the supplied evidence. If output size is unsuitable for the approved environment, stop and plan a bounded derivative instead. An interrupted export is not a complete export. The outputs may contain sensitive information; protect them as you protect the source, and use a separately identified redacted derivative where required.

The 257 reference describes --verify as a consistency check, with a stronger authenticity check when Forward Secure Sealing was used and the relevant verification key is supplied. Here only the former was performed. A successful consistency check cannot show whether the original log population was complete, or whether entry contents accurately describe external events. A matching pre/post hash establishes that the file bytes checked here are unchanged; separately compare the original acquisition hash and document any intervening handling.

## Interpret journal time and identity separately

Journal entries can contain application-provided fields and metadata attached by the logging system. Consult the [systemd.journal-fields 257 reference](https://www.freedesktop.org/software/systemd/man/257/systemd.journal-fields.html) for their documented semantics. In a normal journal's provenance context, underscore-prefixed trusted fields are supplied by the journaling subsystem rather than arbitrary client fields. The provenance of an imported or supplied file must still be evaluated; the synthetic fixture itself is an example of a deliberately imported training corpus.

- `__REALTIME_TIMESTAMP` represents journal receipt time on the source's wall clock, expressed in microseconds from the UTC epoch. Preserve the original numeric field, rather than retaining only a rendered time string.
- `__MONOTONIC_TIMESTAMP` describes journal receipt using the monotonic clock. Interpret it with the originating `_BOOT_ID`; it is not a shared global clock across boots or machines.
- `_SOURCE_REALTIME_TIMESTAMP`, when present, can convey earlier source-side timing. Its presence and semantics depend on how the event reached the journal.
- Treat `__CURSOR` as opaque record-location metadata, not a universal event number or authenticated identity.
- `MESSAGE`, service names and process/account identifiers do not by themselves establish the person who operated a keyboard, the cause of an outcome or whether an application reported its operation correctly.

A useful timeline records which time field it used, the clock and boot context, and known uncertainty. Keep raw records and the transformation, not only a sorted report. See the [timestamp normalization exercise](/writing/normalize-timestamps-without-inventing-a-timeline/) for a separate treatment of representing time without inventing chronology.

## Acceptance check before relying on a log-derived report

Use these questions as a small review gate:

1. Can a reviewer identify the preserved files or supplied export and reconcile their hashes with the acquisition record?
2. Are all file and record selections, boot/time bounds, filters, access limitations, tool versions, error output and record counts recorded?
3. Does the parser distinguish absent, null, binary and repeated fields using an approved known-answer fixture?
4. Is the source retained separately from full structured exports, selected text and any redacted or normalized presentation?
5. Does the report explain where time and identity values came from, why retained coverage is limited, and what corroboration would be needed?

The most defensible conclusion may be narrow: *the supplied derivative contains these selected records, under the documented scope and representation*. Do not strengthen that statement to a claim that the action necessarily occurred, that a particular actor caused it or that no other relevant records exist. In a matter requiring preservation or expert interpretation, work with the authorized examiner and counsel where appropriate. This is educational material, not an engagement or legal advice.
