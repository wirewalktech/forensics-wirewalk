---
title: "Backup restore evidence: test completeness, not just job success"
description: "A synthetic known-answer lab and practical recovery acceptance checklist distinguish a completed restore, verified file contents, missing dependencies and service readiness."
slug: backup-restore-evidence-acceptance
date: '2026-12-25T10:30:31-05:00'
revised: '2026-12-25'
last_modified_at: '2026-12-25T10:30:31-05:00'
issued: '2026-12-25'
version: '1.0'
doc_id: WW-F-A-0012
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/backup-restore-evidence-acceptance/
content_type: Technical Guides
format: Reproducible lab
topics: [Backup and recovery, Incident response, Evidence quality, Evidence preservation]
tools: [Python, SHA-256]
platforms: [Cross-platform, Linux]
artifact_types: [Backup manifest, Restore validation report, File content]
filesystems: []
methods: [Known-answer comparison, SHA-256 manifest, Restore scope assessment]
level: Intermediate
use_cases: [Ransomware readiness, Recovery validation, Independent review]
prerequisites:
- Basic command-line and file handling
- Python 3.12 for the supplied synthetic exercise
- Separate approved recovery test plan for any organizational exercise
version_scope: CPython 3.12.16 on Linux; CISA StopRansomware Guide and NIST SP 800-184 reviewed December 25, 2026.
execution_status: Synthetic local file-copy comparison executed twice with byte-identical output; not a production backup, malware test, service restart, recovery-time measurement or vendor-product evaluation.
related:
- build-an-evidence-preservation-record
- sqlite-wal-evidence-scope
- apfs-snapshots-time-machine-evidence-limits
content_sha256: c04c9583c71c73138a89bf58a94aeb857d6b6fefddcedef5e01691544abbab40
---

A green backup job answers a narrow question: what the backup system reported about that job. A green restore job answers another. Neither on its own establishes that a particular service can resume correctly from a particular recovery point. A testable recovery claim needs an independently defined expected state, a recorded destination and an acceptance decision that makes missing coverage visible.

For organizations preparing for ransomware, this matters before an incident. The [CISA StopRansomware Guide, part 1](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf#page=5) recommends maintaining offline, encrypted backups of critical data and regularly exercising their availability and integrity. [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final), *Guide for Cybersecurity Event Recovery* (December 2016), frames recovery as a planned, tested and continually improved capability, not a single storage operation. The acceptance method here translates that guidance into a bounded exercise. It is not a certification or a substitute for product-specific recovery procedures.

## 1. Define the recovery claim before the test

Put the acceptance question in a record before selecting a tool. For example, a training fixture asks whether three known files restored from a named point match the expected contents. A business application may instead require database consistency, access control, configuration and a successful representative transaction.

| Check | Evidence to retain | What passing does not establish |
|---|---|---|
| Backup availability | Named backup identifier, recorded recovery point, accessible repository, authorization | Clean contents or the presence of every dependent system |
| Restore execution | Job identifier, start/end, destination, version, errors and skipped objects | Application correctness |
| File content completeness | Independent expected name set and hashes; actual name set and hashes | Metadata, permissions, ownership, ACLs or alternate streams unless included and checked |
| Data consistency | Engine-supported checks and a known business-level assertion | Every historical event or application dependency |
| Service acceptance | Isolated functional test, approved acceptance criteria and named reviewer | Safety of connecting the environment to production |
| Recovery objectives | Defined start/end boundaries and measured point/time gap | Future performance under a different incident or load |

[Recovery-point objective (RPO)](https://csrc.nist.gov/glossary/term/recovery_point_objective) is a target for acceptable data loss expressed in time; [recovery-time objective (RTO)](https://csrc.nist.gov/glossary/term/recovery_time_objective) is a target for the restoration interval. Record the specific service and boundary used. A backup schedule does not measure RPO, and a file-copy elapsed time does not measure the time to restore business operations.

Define the expected set from an approved reference at the same recovery point: for example, the validated synthetic dataset and versioned configuration. A manifest made only from the recovered files cannot detect the objects that were never included. If there is no independent reference, express completeness relative to known inventory or approved acceptance tests, not as an exhaustive statement.

## 2. Keep evidence preservation and operational recovery separate

Recovery actions can modify or destroy records that incident responders may need. If a real incident is in progress, do not run this training exercise against the affected environment, restore over original systems, change retention, reconnect an unreviewed system, or delete suspected evidence. Coordinate with the accountable incident lead, authorized examiner and counsel where appropriate; define which records must be retained before approved remediation.

For an organizational readiness exercise, obtain authority, nominate an isolated destination with no unintended route to operational services, define a stop condition and a rollback/disposal plan. Do not test with real confidential data simply because a backup is available. The responsible team must confirm the availability of backup access, keys, dependencies and isolated test capacity through its approved procedures; do not place secrets in the test record. The article's fixture needs none of those systems.

Keep original backup and evidence records separate from working derivatives. Capture the backup identifier and recovery-point time, timezone, source scope, tool version, destination, start/end, logs, errors and transformations. Independently verify the output and retain the comparison record. If the result is incomplete, preserve the exception rather than rewriting the reference set to make it pass.

## 3. Run a known-answer file comparison

Download the [fixture script](/assets/labs/restore-scope/restore_scope.py) and [README](/assets/labs/restore-scope/README.md). The script accepts no file or directory arguments; all data is generated from constants and lives briefly in a newly allocated temporary directory. No credentials, network, storage appliance or backup software is used.

```sh
python3 restore_scope.py
```

The generated source contains these three deliberately tiny files:

| Path | Role |
|---|---|
| data/receipts.csv | Two fabricated data rows |
| config/schema-version.txt | A fabricated schema version |
| config/currency.txt | A fabricated configuration value |

The reference is constructed **before** the copies are compared. The script uses Python's [hashlib SHA-256 API](https://docs.python.org/3.12/library/hashlib.html) to hash the bytes under those three relative names, then uses a directory copy as a stand-in for a backup. This is not a simulation of a commercial backup product. The four candidate restore trees are constructed separately: complete; intentionally missing one configuration file; one deliberately stale configuration file; and one extra obsolete file. No real system or backup is modified. Each attempt is compared for matching, missing, changed and unexpected paths.

Actual local output (two fresh runs, CPython 3.12.16 on Linux):

```text
complete matching=3 missing=0 changed=0 unexpected=0
missing-config matching=2 missing=1 changed=0 unexpected=0
stale-config matching=2 missing=0 changed=1 unexpected=0
extra-file matching=3 missing=0 changed=0 unexpected=1
source and backup content manifest unchanged
Python 3.12.16 Linux
PASS: 9 known-answer assertions
```

The [recorded verification transcript](/assets/labs/restore-scope/verification.txt) includes the SHA-256 manifest and the actual names in each result. The extra-file case is significant: all expected files match, but the tree is not an exact match. Whether additional files are acceptable is a policy decision, not something the hash comparison determines. In the other two defective cases the two available correct files do not establish completeness.

In this fixture we know the baseline contents because the program generated them. In a real review a manifest must have documented origin, coverage and time, and be protected against unauthorized alteration. A digest match between two objects is evidence of byte agreement for the measured content, not proof that the reference was clean, authorized, complete or authentic.

## 4. Translate the learning exercise into a recovery acceptance record

For a future authorized readiness test, use the [blank acceptance worksheet](/assets/resources/restore-acceptance-worksheet.csv) or record one row per criterion, with expected outcome, observed outcome, supporting record, limitation and reviewer. Include at minimum:

- **Identity and scope:** system/service, application and schema version, recovery point, exact backup identifier, approved destination, source inventory, inclusions and exclusions.
- **Dependencies:** application packages, configuration, identity, certificates and key availability (not key contents), external data stores and service relationships. Note which dependencies were simulated or absent.
- **Data:** expected records or independent counts and hashes where appropriate; use supported application or database consistency checks on the isolated restored derivative. Database engine recovery semantics differ from a normal file copy.
- **Metadata and policy:** separate checks for file type, ownership, permissions, ACLs, quotas, timestamps and application-level entitlements when required. The toy manifest does not check those.
- **Security and continuity:** approved trusted environment, risk review before reconnection, measured recovery-point and recovery-time boundaries, and separate authorization to resume operations.
- **Review and exceptions:** artifacts reviewed, actual test failures, accepted deviations, outstanding requirements, decision owner, next review.

Do not silently convert a record marked not tested into a pass. Test results should distinguish failure, pass, not applicable (with a reason) and not tested. In an incident the recovery team may need a partial service restoration before all goals are achievable; record that as a bounded operational decision and preserve the remaining uncertainty.

## 5. Interpret and report the result

A suitably narrow conclusion about the fixture is: *The complete candidate matched three expected relative paths and file-content digests, with no unexpected files, under this test.* The stale and missing candidates did not. The extra-file candidate had matching expected content but an additional path. None of those findings establish real application availability, historical completeness or threat eradication.

The program tests ordinary file contents only: there are no symlinks, hard links, ACLs, extended attributes, sparse files, database transactions, cloud resources or concurrency in the generated dataset. No vendor-specific backup format, encryption, immutability, malware detection, performance, latency, RPO or RTO was tested. The temporary files are removed on normal completion; the transcript is the retained observable output. The script must not be repurposed as a general-purpose evidence collection method.

Before claiming operational recovery, repeat with the actual application owner's approved safe scenario, supported vendor procedures, independently defined expected state and explicit service acceptance criteria. For a broader evidence record, see the [preservation record guide](/writing/build-an-evidence-preservation-record/) and [SQLite WAL scope lab](/writing/sqlite-wal-evidence-scope/), which illustrates why a readable data file may omit state.

## Primary references

- [CISA StopRansomware Guide](https://www.cisa.gov/stopransomware/ransomware-guide), and the [PDF, section on preparation](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf#page=5) (read December 25, 2026).
- [NIST SP 800-184, Guide for Cybersecurity Event Recovery](https://csrc.nist.gov/pubs/sp/800/184/final), final December 2016 (read December 25, 2026).
- [Python 3.12 hashlib](https://docs.python.org/3.12/library/hashlib.html), SHA-256 constructor and digest semantics (read December 25, 2026).
