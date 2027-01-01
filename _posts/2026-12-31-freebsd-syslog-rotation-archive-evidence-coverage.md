---
title: 'FreeBSD syslog evidence: reconcile message routing, rotation and archived log coverage'
seo_title: FreeBSD syslog and newsyslog Forensic Archive Evidence
description: Qualify FreeBSD 14.3 log selection, retained archives and evidence coverage with a closed, repeatable gzip and
  archive-membership exercise.
slug: freebsd-syslog-rotation-archive-evidence-coverage
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0097
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/freebsd-syslog-rotation-archive-evidence-coverage/
content_type: Technical Guides
format: Reproducible lab
topics:
- Unix artifacts
- Evidence preservation
- Evidence quality
- Timelines
- Incident response
tools:
- Python gzip
- syslogd
- newsyslog
- Evidence worksheet
platforms:
- FreeBSD
- Cross-platform
artifact_types:
- Syslog file
- Logging configuration
- Rotated log archive
- Compressed log derivative
filesystems: []
methods:
- Coverage assessment
- Archive inventory reconciliation
- Representation verification
level: Intermediate
use_cases:
- Enterprise Unix evidence readiness
- Examiner training
- Log coverage review
version_scope: FreeBSD 14.3-RELEASE syslog.conf(5), newsyslog.conf(5) and newsyslog(8) documentation; other versions and implementations
  may differ. CPython 3.12.16 synthetic in-memory gzip exercise only.
execution_status: Two local Python processes returned byte-identical transcripts for six closed known-answer checks. No FreeBSD
  installation, native syslog or rotation tool, log file, device, configuration or real event was accessed or exercised.
prerequisites:
- Unix logging basics
- Evidence preservation and digests
- Python 3 for the closed lab
related:
- freebsd-ufs-zfs-evidence-inventory
- systemd-journal-native-export-json-evidence
- normalize-timestamps-without-inventing-a-timeline
- sha256-file-manifest-verification
content_sha256: 10e6ff2d20054dbf4d3a237f7d9f63a056bea21fd3cc5e7b1229554a33c77a7c
---

An archive inventory with a current log and several compressed predecessors looks like a continuous history. But file rotation count, event-time coverage and collection scope are different quantities. A FreeBSD syslog archive that decodes correctly may omit an expected object, lack the relevant category of messages or reflect a source period different from the one a reviewer is investigating.

This guide addresses the already supplied and lawfully preserved artifact package; it does not instruct readers to operate a logging daemon, rotate files, alter filters, send new messages, or access real machine logs. The exercise uses three invented text lines and in-memory byte objects.

## 1. Start with routing, not the filenames

FreeBSD's version-specific [syslog.conf(5) manual for 14.3-RELEASE](https://man.freebsd.org/cgi/man.cgi?manpath=FreeBSD+14.3-RELEASE&query=syslog.conf&sektion=5) documents selector matching, actions, additional filter specifications and configuration inclusion. The observed destination file corresponds to those conditions under the effective configuration. It is neither a whole-system event inventory nor necessarily a complete record of one facility.

Preserve the supplied effective configuration and its component identities, scope, logging implementation and observed time. Distinguish the root configuration from included fragments; the file name of one current component does not prove that its contents were used throughout the relevant incident interval. Some applications may write their own files independently of this facility, making separate source inventories necessary.

A filename such as a generic messages log describes a destination, not the full population of devices, programs or messages that generated records in it. For forwarded material establish the collection and source-host attribution limitations from independently retained transport and collector evidence. Treat any source identity printed in text as reported context rather than an authenticated individual.

## 2. Determine what an archive count actually means

The [FreeBSD 14.3 newsyslog.conf(5) manual](https://man.freebsd.org/cgi/man.cgi?manpath=FreeBSD+14.3-RELEASE+and+Ports&query=newsyslog.conf&sektion=5) separates the archive count from the current log and describes conditions based on file size or timing. A configured maximum archive count is neither an assertion that those particular files exist nor a measurement of the time they span.

The [newsyslog(8) manual](https://man.freebsd.org/cgi/man.cgi?manpath=FreeBSD+14.3-RELEASE&query=newsyslog&sektion=8) describes both sequential archive naming and a timestamp-based naming mode. Sequential names describe relative archiving order for the specified naming arrangement, and rotation scheduling affects when a configured condition is realized. It is not safe to interpret every sequential suffix as exactly one day of prior records. Files named with archive creation time still require independent review of their contained event times.

For a supplied evidence package preserve:

- The current file and each independently identified archive, including original name, source context, byte digest, size and acquisition time.
- The applicable rotation configuration and its observed scope, any alternative archive location provided by the source inventory, version and scheduler evidence when available.
- The original compressed object and any decoded derivative as separate evidence representations.
- Known missing objects, parser errors, truncated records and any uncertainty about whether active writers continued during the authorized acquisition.

A current configuration with an archive maximum of four does not answer whether four files existed, whether the examiner received them all, how many events they contain, or which calendar interval is covered. If there is no independent acquisition inventory, do not infer that a missing numeric suffix proves unauthorized removal.

## 3. Preserve time and representation separately

The [FreeBSD Handbook logging discussion](https://docs.freebsd.org/en/books/handbook/config/) describes the traditionally used BSD syslog time format. Supplied records may not contain a year or UTC offset in every timestamp. Verify the actual observed record format, time-zone context, source clock uncertainty and any subsequently derived normalization. A file's filesystem or archive timestamp is not automatically the event time of each line in it. Native formats and configured deployments may differ.

An archive's compressed digest proves equality only against an independently trustworthy digest of that compressed representation. Decompressing it yields a new byte object. A matching decoded digest between two compressed specimens can be meaningful for payload equivalence, but it does not prove common acquisition origin or completeness of the overall archive set.

For actual approved archive material, consult the exact codec and version documentation, use controlled working derivatives, and account for malformed or unsupported archives and resource bounds. Do not accept a decoded pile of lines as a replacement for original archive membership. Avoid automatically deduplicating identical lines across different sources or observations; identical message text may come from distinct event occurrences.

## 4. Repeat a closed synthetic archive exercise

Download [review.py](/assets/labs/freebsd-log-archive-coverage/review.py), [lab instructions](/assets/labs/freebsd-log-archive-coverage/README.md) and [the actual output](/assets/labs/freebsd-log-archive-coverage/results.txt). The script uses Python's [gzip module](https://docs.python.org/3.12/library/gzip.html) to generate two gzip representations of the same two harmless teaching text lines, with different invented header modification-time values. It also supplies a third plain-text line as the current log.

The model contains an independent stipulated inventory of three archive-package members. Only two are present in the actual synthetic dictionary: the current log and the newest archive. The older archive is deliberately missing. There is no real syslog format, host identifier, timestamp or operating-system action in the model. Read the script, then run it in an isolated directory without adding any other input:

```sh
python3 review.py
```

The observed output below was reproduced in two CPython 3.12.16 process runs with byte-identical transcripts:

```text
CPython 3.12.16
PASS first gzip decodes to independent fixture
PASS second gzip decodes to independent fixture
PASS compressed digests differ
PASS decoded digests agree
PASS inventory identifies one missing member
PASS current and newest archive have exactly three teaching lines
6/6 closed synthetic known-answer checks passed
```

The first four checks establish only the model's compressed versus decoded representation relationships. The fifth distinguishes completeness from decoding success, using the explicitly supplied membership list as a known answer. The sixth is a count of literal synthetic lines, not an assertion of event generation rate or real syslog parsing. No gzip files were read from disk, no files were rotated and no FreeBSD daemon behavior was exercised.

## 5. Form the archive coverage statement

For each source and requested observation interval, record the actual message-routing scope if available and reconstruct only the retained records within the supplied members. Keep raw timestamp text and native record locations before normalizing dates, and preserve ambiguous or malformed entries. Identify which files are present, which are expected according to independent evidence, their individual time ranges, duplicate/overlap concerns, and the known acquisition exceptions.

A reviewer of the closed fixture should report: "Two of the three stipulated package members were supplied, and each supplied representation can be read. Three text lines are available. An older independently expected member was absent; completeness of the full package is not established." Nothing in the exercise determines what was in the missing member.

In professional work, if the relevant message is absent from the package, do not conclude it was never generated without separately qualifying production, forwarding, retention, acquisition and parser coverage. Retain the logs and archive inventory separately from any administrative rotation configuration. If further collection is independently authorized, preserve original material and compare a new package without changing the original.

The [FreeBSD storage inventory guide](/writing/freebsd-ufs-zfs-evidence-inventory/) discusses filesystem and volume evidence that may separately corroborate acquisition scope. The [timestamp normalization reference](/writing/normalize-timestamps-without-inventing-a-timeline/) addresses uncertain time fields. The [SHA-256 membership guide](/writing/sha256-file-manifest-verification/) describes why a package digest alone cannot supply an independent expected-member inventory.

**Primary references checked December 31, 2026:** FreeBSD 14.3-RELEASE [syslog.conf(5)](https://man.freebsd.org/cgi/man.cgi?manpath=FreeBSD+14.3-RELEASE&query=syslog.conf&sektion=5), [newsyslog.conf(5)](https://man.freebsd.org/cgi/man.cgi?manpath=FreeBSD+14.3-RELEASE+and+Ports&query=newsyslog.conf&sektion=5), [newsyslog(8)](https://man.freebsd.org/cgi/man.cgi?manpath=FreeBSD+14.3-RELEASE&query=newsyslog&sektion=8), [FreeBSD Handbook](https://docs.freebsd.org/en/books/handbook/config/), and [Python 3.12 gzip](https://docs.python.org/3.12/library/gzip.html).
