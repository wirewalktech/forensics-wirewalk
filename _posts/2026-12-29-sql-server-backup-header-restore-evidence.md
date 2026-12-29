---
title: "SQL Server backup evidence: distinguish the backup set, restore path and recovered database"
seo_title: "SQL Server Forensics: Backup Headers, LSNs and Restore Evidence"
description: "Review SQL Server backup history, media families, backup-set headers and recovery paths before making claims about database state; includes an offline acceptance worksheet."
slug: sql-server-backup-header-restore-evidence
date: '2026-12-29T10:15:00-05:00'
issued: '2026-12-29'
revised: '2026-12-29'
last_modified_at: '2026-12-29T10:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0038
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/sql-server-backup-header-restore-evidence/
content_type: Research & Evidence Methods
format: Technical reference
topics: [Databases, Backup and recovery, Evidence preservation, Evidence quality]
tools: [SQL Server, Transact-SQL]
platforms: [Windows, Linux]
artifact_types: [Backup set, Backup media header, msdb backup history, Transaction log backup, Restore verification record]
filesystems: []
methods: [Coverage assessment, Working-copy verification, Recovery-path assessment]
level: Advanced
use_cases: [Database evidence review, Recovery assurance, Incident readiness]
prerequisites:
- Evidence foundations and approved handling of database backups
- Familiarity with SQL Server backup types and recovery models
- An examiner-supplied metadata inventory or the fictional worksheet cases
version_scope: "Microsoft Learn SQL Server 2025 (17.x) backup history, backupset and VERIFYONLY documentation; SQL Server 2022 (16.x) LSN documentation and full recovery model restore sequence guidance reviewed December 29, 2026. Record exact source and examination engine builds."
execution_status: "Documentation-reviewed methodology and blank planning worksheet; fictional cases only. No SQL Server engine, backup media, database, restore command, real records or recovery-time measurement was exercised."
related:
- build-an-evidence-preservation-record
- backup-restore-evidence-acceptance
- postgresql-wal-recovery-evidence-scope
- sqlite-wal-evidence-scope
content_sha256: 5fe92b4675373637bfb723f84b8dbeeb6d0b1b3450147581a60a82920002858b
---

A SQL Server backup job can report success without establishing that the backup currently in an examiner's possession supports the historical question. A backup filename might not even identify an individual backup set. Conversely, an incomplete server-side history does not establish that the corresponding media never existed. The investigation must separate recorded operations, the actual supplied artifacts, their potential recovery chain and the state independently observed after an authorized restoration.

This guide applies to already-supplied copies and previously exported metadata. It is not an instruction to connect to a production instance, create or delete backups, recover someone else's database, or access confidential records. There is no engine execution in this article. Use its blank worksheet on invented source packages or under a qualified examiner's documented authority.

## 1. Define which state is material

A full recovery model database can have several equally legitimate states: the state represented by a particular full backup, the state after a differential backup, and a state reached through transaction log restoration. An application may also span databases, identity stores, queues or external services. Recovering one database is not the same thing as recovering an application transaction across all of them.

Write a bounded examination question first. For example, "Which state does this named backup set represent, and does our authorized package contain the additional material needed to evaluate a specified recovery point?" Record the time basis, database identification, requested recovery point, exclusions, examiner and authority. Separate a recovery point defined by time from a claim about physical backup creation time. Do not assign a database timestamp to a person.

Preserve the original package and its handoff record. When verifying integrity, account for every backup media file, not just the first file supplied. Record size, cryptographic digest, source identifier, received time, and the manifest version; retain any relevant previously supplied history export separately. Use an explicitly identified working copy for subsequent examination. See the [preservation record](/writing/build-an-evidence-preservation-record/) for handling and derivative tracking.

## 2. Inventory the history and media independently

Microsoft's [backup history and header reference](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/backup-history-and-header-information-sql-server?view=sql-server-ver17) describes the history tables in the `msdb` system database and the media information statements. Treat history rows as records of operations reported by a particular server, at the time and within the scope of that export, not as proof that each referenced backup remains available.

| Layer | What to retain | What it does not establish |
| --- | --- | --- |
| `msdb.dbo.backupset` | Backup set identifier, type, times, position, LSN and recovery metadata | Current presence or condition of the media |
| `backupmediaset` and `backupmediafamily` | Associations between media set and individual families/mirrors | Whether every required media member was supplied |
| Backup media label | Identifier and media context from examiner-reviewed label metadata | Contents or integrity of every backup set |
| Individual backup-set header | Set position, backup kind, database and recovery metadata | Successful restoration or a complete later history |
| File list | Logical file names, type, filegroup and physical names represented in the backup | Complete application dependencies or user attribution |
| Verified working-copy digest | Equality to a particular reference byte sequence | Authentic origin, semantic correctness or lawful scope |
| Restore and validation record | Actual engine, input identities, target and observed acceptance checks | Events outside recovered scope or completeness of unrelated systems |

The `backupset` [column dictionary](https://learn.microsoft.com/en-us/sql/relational-databases/system-tables/backupset-transact-sql?view=sql-server-ver17) describes one row per completed backup set in that history. Retain the export query, server/database identity, extraction time and filters if available. History may have been pruned or restored from an older copy; a missing row cannot establish that no backup occurred. The source path listed in metadata may be stale or point to unrelated bytes today.

## 3. Establish set identity before assessing a restore chain

A single device may contain multiple backup sets. Conversely, a striped backup can require multiple device files to represent one media set. A backup file's name is therefore not a reliable set key. Record the media family identities and the backup's position in the set, then reconcile them with the independently supplied history if possible.

The information commands in the following table are documentation-reviewed, not run. A qualified administrator or examiner may use appropriate commands in a **separate, access-controlled examination engine with authorized working copies**, not on an operational source. Do not grant powerful database creation permissions merely to make a public exercise run; Microsoft documents permission requirements for these information statements. Preserve the outputs as derivatives, together with the exact engine build and input manifest. Do not use LOADHISTORY against an original history database.

| SQL Server information statement | What it can help document |
| --- | --- |
| RESTORE LABELONLY | Media labeling and identity context |
| RESTORE HEADERONLY | Backup sets on the supplied device, including set position and times |
| RESTORE FILELISTONLY | Logical file inventory for a selected backup set |
| RESTORE VERIFYONLY | Engine checks of backup completeness/readability, with bounded checks as documented |

Select the correct backup set and verify that the entire required device group is accounted for. Do not extrapolate a successful label or header read from one accessible family to complete bytes across all families. If a key, certificate or authorized access prerequisite for examination is unavailable, defer the operation and record the limitation. Never attempt to defeat backup encryption.

## 4. Assess the recovery path without treating LSNs as elapsed time

In the full recovery model, the [restore sequence guidance](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/plan-and-perform-restore-sequences-full-recovery-model?view=sql-server-ver15) explains how suitable data backups and subsequent transaction log backups are arranged to reach a selected recovery point. The applicable base for a differential backup and the continuity of the log path matter. A [copy-only full backup](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/copy-only-backups-sql-server?view=sql-server-ver17) does not become a differential base simply because it is recent.

For each candidate set retain its backup type, database identity, first and last LSN, checkpoint and database-backup LSN when reported, differential base identifier where applicable, recovery fork metadata, and relevant recovery model. Treat fields according to the documented backup type and engine release; some are nullable or have type-specific meaning. The [LSN documentation](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/recover-to-a-log-sequence-number-sql-server?view=sql-server-ver16) expressly treats these numbers as ordering/position identifiers rather than quantities that may be added or subtracted.

Two log backup intervals can overlap; simple file order, time order, or exact endpoint equality is not a complete recovery-path validator. A fork represents a distinct path through database history. Matching a bare LSN without the corresponding database and path context is inadequate. Report the candidate chain as provisional until evaluated by the compatible authorized engine.

Do not assume a log backup exists just because the recovery model was expected to be full, or that the same reconstruction is possible under simple recovery. A tail-log acquisition, if pertinent, is a separate operational decision; it is outside this guide.

## 5. Distinguish readable media from recovered evidence

The Microsoft [VERIFYONLY reference](https://learn.microsoft.com/en-us/sql/t-sql/statements/restore-statements-verifyonly-transact-sql?view=sql-server-ver17) describes checks of readability and completeness and checksums where present. This operation is not a database restore and does not establish that the data structure has been validated. Record the exact options, checksum availability, media set selection and actual result rather than merely writing "backup verified."

A subsequent authorized restoration requires an independent plan: isolated destination, approved engine compatibility, appropriate storage and access restrictions, explicit selected backup identities, no production attachment or overwrite, restricted external connections, and documented disposal of derived confidential content. The target should have its own identity and handling record. For source assurance, record the original manifest and verify it again as appropriate; any engine-created recovered state is a derivative, not the original artifact.

A qualified examiner can then define separate acceptance checks for logical database consistency, known-answer rows in an approved synthetic database, the specific recovery point, and any necessary independent application dependencies. Restoration that completes is not proof that an arbitrary factual question was answered. A report should state exactly which checks ran, which failed or were unavailable, and whether restoration to the requested point was actually observed.

## 6. Tabletop: four bounded evidence decisions

Download the [blank backup-scope worksheet](/assets/resources/sql-server-backup-evidence-worksheet.csv). Its result fields are intentionally empty. Fill them using these fictional inputs, not real backup names or client details.

| Supplied fictional package | Evidence decision to document |
| --- | --- |
| History records a full backup, but only the history CSV is supplied | Operation record only; media presence, integrity and restorability untested |
| Two required media families are listed; only one working copy is available | Incomplete package; seek authorized inventory clarification, no successful restore claim |
| Full, differential and logs are listed; differential base or recovery fork conflicts | Candidate path unresolved; do not silently order by file names or assume compatible chain |
| Complete media, digest manifest, successful VERIFYONLY record, no restore report | State the exact documented readability checks; no observed restored database or application acceptance |

A second reviewer should be able to identify the specific supporting row or artifact for each statement and challenge the assumption without needing the original database. A missing source is an unresolved coverage condition, not a reason to fabricate a favorable recovery result.

## 7. Report conclusions in layers

Write conclusions separately: media received and verified against named references; history/headers reviewed and differences; candidate recovery path and limitations; restoration performed or not performed; and any observed logical or application findings. A useful result can be an explicit unresolved question and the single additional record needed to answer it.

This method is educational; it does not establish legal sufficiency or guarantee recoverability. Consult qualified counsel for the scope and handling of litigation evidence and a qualified examiner for high-consequence database examination. Related principles are demonstrated in the [PostgreSQL WAL](/writing/postgresql-wal-recovery-evidence-scope/) and [backup restore acceptance](/writing/backup-restore-evidence-acceptance/) references; their artifact formats and engine behavior are not interchangeable with SQL Server.

### Primary references

Official Microsoft Learn documentation reviewed December 29, 2026: [backup history and header information](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/backup-history-and-header-information-sql-server?view=sql-server-ver17), [backupset column reference](https://learn.microsoft.com/en-us/sql/relational-databases/system-tables/backupset-transact-sql?view=sql-server-ver17), [full model restore sequence planning](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/plan-and-perform-restore-sequences-full-recovery-model?view=sql-server-ver15), [LSN semantics](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/recover-to-a-log-sequence-number-sql-server?view=sql-server-ver16), [copy-only backups](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/copy-only-backups-sql-server?view=sql-server-ver17), and [RESTORE VERIFYONLY](https://learn.microsoft.com/en-us/sql/t-sql/statements/restore-statements-verifyonly-transact-sql?view=sql-server-ver17). Version selectors identify documentation families, not tested engine versions.
