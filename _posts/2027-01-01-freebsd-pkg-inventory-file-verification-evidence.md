---
title: 'FreeBSD package evidence: registered inventory, declared files and independent
  verification'
seo_title: 'FreeBSD pkg Forensics: Installed Inventory, File Receipts and Checksums'
description: Interpret FreeBSD package-manager records and independently acquired
  files without treating a current package inventory or local digest as installation
  history.
slug: freebsd-pkg-inventory-file-verification-evidence
date: '2027-01-01T16:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T16:08:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/freebsd-pkg-inventory-file-verification-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- Unix artifacts
- Endpoint evidence
- Evidence quality
- Secure configuration
tools:
- FreeBSD pkg
- SHA-256
- Python
platforms:
- FreeBSD
- Cross-platform
artifact_types:
- Installed-package inventory
- Package manifest
- File digest
- Root-scoped file receipt
filesystems: []
methods:
- Package declaration reconciliation
- Known-answer validation
- Baseline integrity review
level: Intermediate
use_cases:
- Endpoint evidence review
- Software provenance
- Examiner training
version_scope: FreeBSD Handbook Ports and Packages, FreeBSD pkg project documentation,
  FreeBSD Ports 14.3 pkg-check(8) manual retrieved January 1, 2027; synthetic CPython
  3.12.16 exercise.
execution_status: Nine synthetic known-answer checks repeated with identical output.
  No native FreeBSD system, pkg operation, actual package database, package install
  or repair tested.
prerequisites:
- Evidence preservation and hashing fundamentals
- Basic BSD package concepts
- Disposable Python classroom
related:
- freebsd-jail-runtime-configuration-evidence
- freebsd-ufs-zfs-evidence-inventory
- rpm-installed-file-verification-baseline-evidence
- debian-dpkg-status-history-evidence
doc_id: WW-F-A-0195
content_sha256: 31a92cb82b705a62654d1365e1de7af96ad79e28c2359e0dca00f1c395c7931b
---

A FreeBSD package inventory is a valuable evidence source in a software review, but it addresses a narrower question than an inventory of everything that has been present, installed or executed. The package manager's database can record an installed package even when the original file bytes are not available in the acquired root. Files may also exist outside the package manager's declared membership, or in a different jail or boot environment.

Investigators reviewing an unexpected software component, a restoration discrepancy, or a change-management question should preserve package declarations and acquired bytes as related but independent observations. This article refers to the modern FreeBSD pkg tool and not the legacy package database and tools from older releases. Confirm the exact operating-system and pkg versions before applying a native documentation contract.

## What the package registry can say

The FreeBSD Handbook's chapter [Installing Applications: Packages and Ports](https://docs.freebsd.org/en/books/handbook/ports/) describes the distinctions between FreeBSD's packages and Ports Collection. Section 4.4.7 documents obtaining information about packages registered as installed using pkg-info(8), and shows package attributes such as version, installation-date field, origin, architecture and prefix.

A registered package is evidence of a recorded package-manager state at the observation, not a log of all prior transactions. An apparent installation date in an inventory may help establish a candidate timeline but must be considered in context: a copied or restored database can contain historical metadata while corresponding files or system state have changed.

An origin identifies a package's declared Ports origin; it is not itself proof of who built the acquired bytes or of the identity of a person who installed software. A package archive's manifest, a repository catalog, the registered package database and the actual acquired filesystem are different artifacts. Similarly named packages can be installed at different versions or configured differently in independent roots.

The [FreeBSD Ports 14.3 pkg-check(8) reference](https://man.freebsd.org/cgi/man.cgi?apropos=0&manpath=FreeBSD+Ports+14.3&query=pkg-check&sektion=8) describes checking installed-file checksums and checking missing dependencies. In the documented interface, dependency checking can install missing dependencies. Other versions may expose different checking or repair behaviors; some operations may modify the filesystem or package records. Do not run a repair action, issue commands that assume approval, or refresh a production package registry in order to evaluate forensic evidence.

The [pkg project documentation](https://github.com/freebsd/pkg/blob/main/README.md) also explains that a system-provided pkg bootstrap program can install the full package manager when it is missing. Even a command generally considered informational can encounter version- and environment-dependent first-run behavior. For this reason, this article operates only on already acquired inventory receipts and synthetic data. It does not instruct the reader to issue any native pkg command against an evidence system.

## Identify three scopes

| Source | Candidate evidence | Scope limitation |
| --- | --- | --- |
| Installed-package declaration | Registered name, version, origin and applicable declared attributes | Does not prove complete files, installation history or execution |
| Reference manifest | Declared paths and reference digest values from an identified package representation | Does not establish that a particular installed root retained all those bytes |
| Acquired file receipt | Source-root-qualified path, successful read status and digest | Does not establish package membership unless successfully joined to the declaration |

If a backup intended to preserve package evidence contains only an inventory text file, it may be a useful first source but does not automatically contain the raw registration database, related transaction state or filesystem-level evidence. Ask the original collector what was preserved and how it was acquired; retain native serialized metadata under controlled access when available rather than reconstructing it from a rendered text report.

In a jail or an alternate system root, the same apparent absolute path can point to a different object. Preserve root boundaries, source dataset or image context and any validated snapshot or jail identity. The filesystem root associated with a package-manifest receipt must be joined to the root from which the file receipt was acquired. A pathname comparison alone cannot establish same-root identity.

Treat the exact checksum algorithm and reference source as part of the evidence. A local database's expected digest is not an independent assurance of authenticity if the database's own integrity or provenance is uncertain. Comparison against an independently approved, authenticated package source, when available and appropriate, is a separate test. Do not use a current remote repository as a proxy for the precise historical package served at an earlier time; retain the exact version, manifest and documented trust context. Do not contact outside services with source paths or confidential package inventories without authorization.

## Offline synthetic package-membership exercise

Download the [lab program](/assets/labs/freebsd-package-receipts/lab.py), [README](/assets/labs/freebsd-package-receipts/README.md), [actual observations](/assets/labs/freebsd-package-receipts/observations.txt), and [integrity manifest](/assets/labs/freebsd-package-receipts/SHA256SUMS). No FreeBSD host or actual package database is needed. The worksheet uses an invented package declaration for a fictional root, a fictional file path, and a SHA-256 reference digest calculated from known classroom bytes. It compares the single root and path to supplied receipts; it never interprets the path as a real filesystem location.

The classifier detects a matching read, disagreement, no matching observation, reported missing, denied, duplicate receipts, a missing reference digest, and an incomplete receipt. These labels are designed for interpretation training rather than native pkg status values. Its SHA-256 is a teaching reference independent of specific pkg manifest digest conventions. It does not model filesystem links, package schema, transaction processing, signed archive verification or package repair.

Run as an ordinary user in a disposable classroom directory after checking and reading the files:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Actual output selected from author runs in CPython 3.12.16:

```text
PASS match: matches-reference
PASS difference: differs-from-reference
PASS different root same path: not-acquired
PASS duplicate receipts: ambiguous-receipts
PASS no reference digest: no-reference-digest
PASS invalid read receipt: receipt-invalid
9 known-answer checks; synthetic declarations and offline bytes only
```

Two invocations produced identical recordings. As a follow-up, an instructor can ask whether the data difference still has meaning when the original package reference provenance is unknown. The digest relationship remains a defensible local comparison between the supplied reference and observed bytes. The conclusion of tampering or legitimate customization does not follow.

## From negative comparison to qualified next steps

For an authorized acquired filesystem, a package-oriented review can be organized into a precise receipt inventory without operating the original package manager:

1. Identify the source acquisition, root/jail/snapshot context, filesystem and operating-system release.
2. Record package-manager version, local database or inventory receipt and any known coverage gaps. Confirm whether the inventory includes relevant base-system packages for that release, separately managed packages, or only a subset.
3. Preserve the raw declaration or exact supplied export and its digest. Label derived field parsing, normalized paths and filtering separately.
4. Identify each file object's source root, receipt, read status and byte digest. Resolve path equivalences only under documented namespace and acquisition semantics.
5. Compare matching declared and observed records without hiding duplicate or unresolved items. Report unread and not-acquired items independently.
6. If integrity or authenticity is material, establish the trusted reference and baseline independently. Record whether such corroboration is unavailable; do not invent expected hashes.
7. Separate installed-state findings from prior installation transactions, execution, vulnerability exposure and identity. Each calls for other corroborating evidence with its own coverage limitations.

A configuration change may legitimately cause a file to differ; missing data could stem from an incomplete backup, optional collection scope, removal or denied access. Conversely, exact equality to a declared reference does not prove all pertinent files in the system are safe, that unregistered files were absent, or that the declared software executed.

A suitable finding might read: "The supplied registered package inventory identifies version X in root A. The corresponding file-read receipt from root A has a digest that differs from the supplied reference digest. The reference archive's authenticity and historical transaction coverage were not established. The cause of the difference remains unresolved." Here version X and root A stand for actual documented identifiers in a future authorized examination, not a reported case outcome.

This article does not establish native package database schema, support for every FreeBSD release, file completeness, tampering, malware, prior installation or person attribution. It is educational procedure for already acquired data; preservation and any native verification should be designed by an authorized qualified examiner for the exact platform.

## Primary references

- FreeBSD Documentation Project, [Installing Applications: Packages and Ports](https://docs.freebsd.org/en/books/handbook/ports/), section 4.4.7.
- FreeBSD Ports 14.3 Manual Pages, [pkg-check(8)](https://man.freebsd.org/cgi/man.cgi?apropos=0&manpath=FreeBSD+Ports+14.3&query=pkg-check&sektion=8).
- FreeBSD pkg project, [README](https://github.com/freebsd/pkg/blob/main/README.md), modern package-management tool and bootstrap behavior. References checked January 1, 2027; no FreeBSD runtime was available for this lab.
