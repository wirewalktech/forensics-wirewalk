---
title: 'PostgreSQL timeline ancestry evidence: qualify equal WAL positions after a
  recovery fork'
seo_title: PostgreSQL WAL Timeline Ancestry and LSN Evidence
description: Reconcile normalized timeline-history branches, equal LSN positions and
  half-open lineage intervals with eighteen closed offline checks.
slug: postgresql-timeline-ancestry-lsn-evidence
permalink: /writing/postgresql-timeline-ancestry-lsn-evidence/
date: '2027-01-01T16:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T16:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0201
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Databases
- Backup and recovery
- Evidence quality
- Evidence preservation
tools:
- PostgreSQL
- Python
platforms:
- Linux
- Cross-platform
artifact_types:
- Timeline history file
- WAL position
- Cluster identity
- Recovery ancestry
- Archive inventory
filesystems: []
methods:
- Ancestry reconciliation
- Position comparison
- Known-answer comparison
level: Advanced
use_cases:
- Review authorized archive inventories
- Recovery lineage assessment
- Examiner training
version_scope: PostgreSQL major version 18 documentation §§25.3.6 and 8.20. CPython
  3.12.16 closed normalized ancestry model.
execution_status: Eighteen fixed ancestry and LSN checks executed twice identically.
  No native PostgreSQL, WAL record parsing, recovery, archive access or real cluster
  evidence exercised.
prerequisites:
- Physical WAL and backup fundamentals
- Documented examination authority
- Disposable Python directory
related:
- postgresql-wal-recovery-evidence-scope
- postgresql-logical-replication-projection-evidence
- backup-restore-evidence-acceptance
- openzfs-send-stream-chain-provenance-evidence
content_sha256: 9fa2256fcd4fbe2bf324261aa8e51c867ce34325956326eeef12b709cfe9b10a
---

Two database recovery reports refer to the identical PostgreSQL log sequence number (LSN), yet describe different data states. This is possible when point-in-time recovery created distinct history branches. In that situation, a numerical position alone cannot prove that records described by each report are identical. This article extends the [general WAL evidence guide](/writing/postgresql-wal-recovery-evidence-scope/) with a separate branch-ancestry acceptance method: review which lineage a reported coordinate belongs to before assigning it to an examined state. It does not provide recovery commands or modify an archive.

## Interpret WAL position and timeline separately

PostgreSQL's [pg_lsn documentation](https://www.postgresql.org/docs/18/datatype-pg-lsn.html) describes LSNs as 64-bit positions in WAL, expressed with two hexadecimal components separated by a slash. For instance, 1/00 corresponds to the position 4294967296. The position does not count completed transactions and is not a wall-clock timestamp. A comparison or subtraction is numerically defined without embedding the identity of a cluster or timeline. A valid arithmetic result can therefore be meaningless for the intended evidence question if its inputs represent different branches.

The [PostgreSQL 18 recovery manual](https://www.postgresql.org/docs/18/continuous-archiving.html#BACKUP-TIMELINES) describes the creation of timeline IDs on completion of archive recovery, and the inclusion of a timeline ID in the leading portion of WAL segment filenames. History files record the ancestry and fork locations used when selecting WAL from a multi-timeline archive. In logs, timeline identifiers may be formatted differently, including decimal instead of hexadecimal. Preserve raw representations, including leading zeros where significant, and record any explicitly parsed value.

Two matching numerical offsets in a shared ancestor portion of a history graph can legitimately refer to a common inherited logical coordinate. On divergent portions, the same offset in two branches can refer to different records. This is a statement about declared ancestry, not byte-level identity. Independently preserve cluster identity and digests before drawing conclusions about actual content.

## Review a normalized fork diagram

Consider an invented history where timeline 2 branched from timeline 1 at position 0/40, timeline 3 branched from timeline 2 at 0/80, and timeline 4 branched independently from timeline 1 at 0/60. Names and coordinates are tiny teaching labels, not a real PostgreSQL archive.

```text
Timeline 1 (root)
├─ at 0/40 → timeline 2
│            └─ at 0/80 → timeline 3
└─ at 0/60 → timeline 4
```

For a target on timeline 3, the normalized coordinate model can describe the declared ancestry using simple intervals.

| Coordinate range in the target's ancestry | Declared timeline |
| --- | --- |
| Before 0/40 | 1 |
| 0/40 through the position before 0/80 | 2 |
| At and beyond 0/80 | 3 |

The classroom model uses half-open intervals to make edge cases explicit. These intervals classify positions, not binary WAL records or which exact segment file needs to be read at a branch boundary. WAL segment boundaries, record integrity, record start/end positions and native recovery implementation matter for those questions. Do not use this diagram as a recovery configuration or archive segment-selection algorithm.

For target timeline 4, a position at 0/50 still belongs to declared ancestry on timeline 1; at 0/65 it belongs to timeline 4 by the same stipulated scheme. A receipt marked timeline 2 and position 0/65 could make sense for timeline 3's history but does not describe the same declared branch as timeline 4 at that position. Never group post-fork records solely by LSN.

## Review original history receipts before normalization

Work on authorized preserved copies. Retain the full original history files, relevant archive manifests and documented cluster lineage together, with original filenames, hashes, retrieval process and timestamps. History files are small text artifacts; the PostgreSQL manual permits explanatory comments. A comment is not an authenticated explanation of what occurred. Preserve it as received while treating its claim as uncorroborated unless other evidence supports it.

In a derived normalized graph, retain child and parent IDs, fork positions, record source identifiers and parsing decisions. Ensure the relevant parent chain is present and consistent; missing or contradictory ancestry should be represented as unknown, not replaced with the most convenient neighboring timeline. An archive directory may contain valid segments for several histories. File presence and an internally consistent graph do not establish that every WAL byte needed for the proposed recovery is available and compatible with its starting backup.

The recovery manual distinguishes latest, current and specifically targeted timelines. An existing recovery report should state the actual selected timeline and target, base backup identity and the completion outcome. The highest observed archive timeline identifier is not automatically the desired historical state. In particular, the source manual notes that recovery cannot reach a timeline that diverged before the base backup. This must be evaluated with the actual authorized base backup and native restore results; our graph fixture does not make that determination.

For review, keep these evidence questions separate:

- Whether the declared history files support the proposed normalized ancestry.
- Whether WAL files from the appropriate lineage and required range were preserved and verified.
- Whether the designated base backup and target are compatible.
- Whether an independently authorized isolated restoration completed, and what its actual output established.

Passing the first item does not establish the remaining three. Preserve the distinction between comparison results, source existence and demonstrated recovery.

## Execute the closed ancestry fixture

- [Teaching script](/assets/labs/postgresql-timeline-ancestry/check.py)
- [Observed execution](/assets/labs/postgresql-timeline-ancestry/observed-run.txt)
- [Fixture scope and run procedure](/assets/labs/postgresql-timeline-ancestry/README.md)
- [SHA-256 manifest](/assets/labs/postgresql-timeline-ancestry/SHA256SUMS)

Save the four files together in a disposable directory. The normalized edges are embedded in the script; there is no parser for PostgreSQL's real timeline history format and no external input.

```sh
sha256sum --check SHA256SUMS
python3 check.py
```

The code checks fixed root, intermediate, grandchild and divergent sibling positions, exact edge boundaries, missing or contradictory ancestry, and an explicit representation conversion. It rejects invalid LSN strings rather than coercing them. It classifies positions only under the documented simplified half-open model.

Observed output:

```text
root-before-fork: declared-lineage-position
root-at-fork: different-lineage-position
child-at-fork: declared-lineage-position
child-before-fork: different-lineage-position
middle-lineage: declared-lineage-position
middle-at-later-fork: different-lineage-position
grandchild-at-fork: declared-lineage-position
sibling-after-fork: different-lineage-position
root-continues-on-sibling: declared-lineage-position
sibling-lineage: declared-lineage-position
missing-parent: ancestry-unverified
nonmonotone-forks: ancestry-unverified
invalid-parent-order: ancestry-unverified
split-LSN: 4294967296
1/100000000: rejected
-1/2: rejected
0/: rejected
0/ZZ: rejected
PASS 18 known-answer checks
```

The exercise establishes reproducible behavior of the fixture, not authenticity of a file or successful recovery. A full investigation requires actual version-specific history semantics, authorized archive and backup evidence, and, where appropriate, a separately approved isolated validation.

## Findings and limitations

A lineage finding should state source cluster scope, target timeline, relevant parent chain, original artifact identifiers and fork positions; describe the coordinate and each interpretation of it. Separate unknown ancestry from known branch mismatch. If two recovered business rows have the same LSN printed in distinct histories, do not infer identical transactions or states. Seek corroborating records appropriate to the question under the existing authorized scope.

## References

- PostgreSQL 18, [Continuous archiving and point-in-time recovery, §25.3.6 Timelines](https://www.postgresql.org/docs/18/continuous-archiving.html#BACKUP-TIMELINES).
- PostgreSQL 18, [pg_lsn data type, §8.20](https://www.postgresql.org/docs/18/datatype-pg-lsn.html).

The version-specific manual reviewed January 1, 2027. The article documents version 18, not the behavior of every major release; no actual WAL or server was tested.
