---
title: 'RPM file verification evidence: distinguish installed-file drift from package
  authenticity'
seo_title: 'RPM Verification Forensics: File Drift and Package Baselines'
description: Interpret supplied RPM verification records, installed package metadata
  and independent package-signature evidence without mistaking a clean comparison
  for a compromised-host assurance.
slug: rpm-installed-file-verification-baseline-evidence
permalink: /writing/rpm-installed-file-verification-baseline-evidence/
date: '2027-01-01T11:17:17-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T11:17:17-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Linux artifacts
- Evidence quality
- Software supply chain
- Enterprise security
tools:
- RPM
- rpmkeys
- Evidence worksheet
platforms:
- Linux
- RPM-based distributions
artifact_types:
- RPM database
- Package archive
- File attributes
- Verification record
- Signing key record
filesystems: []
methods:
- Baseline comparison
- Source reconciliation
- Integrity verification
- Coverage assessment
level: Intermediate
use_cases:
- Endpoint evidence review
- Incident triage
- Software integrity assessment
- Report reproducibility
version_scope: Upstream RPM 4.20 rpm(8) and rpmkeys(8) manuals, reviewed January 1,
  2027. Enterprise distribution builds and verification policies may differ; match
  the supplied record to its actual release.
execution_status: Documentation-reviewed methodology and invented tabletop only. No
  RPM installation, database, package, scanner or live host was examined or executed.
prerequisites:
- Linux file ownership and permission concepts
- Package inventory and evidence preservation basics
- Authorized retained source records or invented classroom data
related:
- debian-dpkg-status-history-evidence
- sha256-file-manifest-verification
- slsa-build-provenance-attestation-evidence
- forensic-finding-reproduction-record
doc_id: WW-F-A-0139
content_sha256: 6cd712ab66aa53fc676e2429651ea8e06972b04aba596362ca8bfa9c78418cfe
---

An installed-file integrity report from an RPM-managed Linux system can help an examiner narrow a large set of files to specific discrepancies. It is not an attestation of the entire host. Comparing installed attributes to a database, checking a distributed package signature, establishing the provenance of the database and establishing execution history are four different evidence questions.

This method is intended for already supplied, authorized package inventory and verification records, or a disposable isolated training environment. Do not run verification, repair the package database, reinstall software or collect data on a suspected production host as an incidental part of reading this article. Package verification can invoke vendor-supplied verification scripts unless that behavior is suppressed. Preserve original evidence and do not run untrusted program code from acquired packages.

## 1. Establish which comparison was actually made

The [upstream RPM 4.20 manual][rpm] describes verification against metadata from the installed package database. Depending on the file and selected tests, RPM compares recorded expectations with observed file attributes. A differing attribute yields a discrepancy. An installation that left a documented category of package files uninstalled can yield no verification entry for those files.

The reviewer must preserve the comparison's two inputs and an evidence record of the operation. Do not treat the report itself as a replacement for its baseline.

| Record | Required context |
|---|---|
| Package identity | Name, epoch, version, release and architecture; identify the complete instance rather than a short name alone |
| Database | Acquired database artifact, source volume, acquisition interval, integrity record, and applicable implementation/backend |
| File tree | Exact corresponding filesystem or snapshot scope, mount/namespace assumptions, path, original evidence identifiers and coverage errors |
| Verification invocation | Tool build, effective configuration, arguments, selected packages and attributes, output, completion and errors |
| Independent comparator | Matching package archive, verified provenance, applicable policy and trusted key identity, if available |

A database collected at one time and a file tree acquired after an upgrade do not form an automatically valid pair. An otherwise legitimate transaction may create discrepancies when the reviewer compares the versions across that boundary. Likewise, a reconstructed package inventory is not proof of the contents of the original installed database.

If the supplied record provides only a list of changed paths, mark package selection, baseline identity and test coverage unknown. It may still be useful for prioritization, but it is not a reproducible whole-package comparison.

## 2. Decode the attribute results before interpreting them

RPM 4.20 documents a nine-position field for file verification. Each position represents a particular comparison, including file size, file type/mode, digest, special-device identity, symbolic-link target, ownership, group, modification time and capabilities. A successful tested position is rendered as a period; a question mark denotes a comparison that could not be performed.

Use the documentation belonging to the observed build rather than assuming that an older eight-position reference describes the same format. Not every test is meaningful for every file, so record applicability and disabled tests separately from the printed status.

| Observation in the supplied record | Evidential interpretation |
|---|---|
| Digest comparison differs | Observed file content does not match the recorded baseline for the relevant comparison; establish digest algorithm and baseline trust |
| Size differs | Reported lengths differ; content identity still needs an independently supported comparison |
| Configuration-file attribute marker | The package identifies the file as configuration; alteration may be ordinary deployment or a relevant unauthorized change |
| Ownership or mode differs | File metadata mismatch requiring context about package defaults and approved administration |
| Attribute comparison unavailable | No conclusion about the affected property |
| No discrepancy for a selected file | No recorded mismatch for applicable completed comparisons; selection and exclusions still control the scope |

Do not identify a particular hash algorithm solely by recognizing RPM's historical digest-column mnemonic. Establish the version and recorded digest metadata before representing the algorithm in a finding.

A configuration difference is neither proof of compromise nor something to dismiss without analysis. For example, a managed configuration file may legitimately have local settings different from its distributor's template. In an authorized assessment, a deployment record or change ticket can explain that difference. Missing approvals or contradictory records justify a narrower unresolved finding, not an invented attacker identity.

## 3. Distinguish verification of an installed file from signature verification of an archive

The [RPM 4.20 rpmkeys manual][rpmkeys] covers validation of the digests and signatures stored with a package archive. That operation concerns the archive and the applicable keyring. It does not examine every installed file on a target machine.

A complete review separates the following questions:

1. Does the received archive retain the expected bytes and integrity record?
2. Does the package-signature verification provide the expected result for the applicable trusted signing key and verification policy?
3. Is that archive actually the package instance identified in the installation records?
4. Which installed file attributes were compared against the database or other established baseline?
5. Are the installed database and file observations from compatible collection points?

A package with a verifiable vendor signature does not establish that a later file on a machine is identical to the vendor package. Conversely, apparent consistency between a file and local package metadata does not independently authenticate either object.

The local database is an evidentiary object with its own provenance, not an unquestionable source of ground truth. If there is reason to distrust that database or if its acquisition was incomplete, request an independently preserved matching distribution archive and trusted release/key documentation. Do not substitute an archive of another release or architecture just because its package name resembles the installed package.

Record the signature-validation environment and limitations. It matters whether the correct key was independently established, whether a signature was present, and whether the verification policy actually required the expected verification result. A key accepted by one environment is not automatically the correct authorizing key for the distribution and release at issue.

## 4. Record exclusions and protect the evidence

If an existing verification transcript includes options suppressing signature, digest or file-attribute checks, record those limitations before describing what passed. The RPM 4.20 manual also documents suppression of package verification scriptlets. A qualified reviewer designing an approved future offline lab procedure should explicitly prevent those scripts from running, use a vetted parser and operate only on sacrificial derivatives.

This article deliberately does not give a production execution command. Reading an existing report is materially different from creating a fresh one on an evidentiary machine. Even an apparently diagnostic operation may change ancillary records, encounter sensitive files or exercise acquired package code. Establish the environment and authorization first.

Maintain the original evidence read-only; record and hash the derivative transcript and any transformed worksheet separately. If a new controlled verification is approved, document errors as evidence instead of silently dropping unreadable files. Do not use update, reinstall or repair behavior as a method of testing correctness on the original evidence. The resulting filesystem would no longer be the same comparison subject.

## 5. Fictional reconciliation exercise

The following invented teaching records represent summary decisions, not measured RPM output. They contain no real systems or package files.

| ID | Supplied evidence | Qualified conclusion |
|---|---|---|
| R1 | Authenticity check for matching archive passes under independently established key policy; installed digest differs | Archive verification and installed-file discrepancy can both be true |
| R2 | Configuration file differs; signed change record explains exact version and contents | Document reconciliation, subject to validity of the change record |
| R3 | All displayed file tests pass, but a directory is outside collection | Do not extend the result to that directory |
| R4 | File digest comparison unavailable because the file was unreadable in supplied run | Preserve an unresolved comparison rather than counting it as a pass |
| R5 | Package inventory precedes a documented upgrade; file tree follows it | Do not use mismatched times and package versions as one trustworthy baseline |

For each row, write down the proposition, baseline and remaining evidence gap. For R1, an exact alternate file identity can help distinguish a known legitimate build from an unrecognized change; the signature result alone cannot close that gap. R4 needs an authorized source of the unavailable bytes. R5 requires compatible records or an explicit interval of uncertainty. None of these records by itself establishes that a process executed or identifies its operator.

## 6. Report the narrow result

An appropriately bounded finding might say: "The supplied verification record reported a digest discrepancy for file F under package instance P. The comparison used the preserved database D; the separately acquired matching archive A was validated under policy K. This is a recorded mismatch, not an execution-history or host-compromise finding."

If the baseline is unverified, state that explicitly. Report selected and examined scope, unavailable comparisons, observed tool errors, timestamps and the evidence necessary for reproduction. Separate an unresolved mismatch from a confirmed unauthorized change.

See the [manifest verification reference](/writing/sha256-file-manifest-verification/) for preserving byte identities and the [finding reproduction method](/writing/forensic-finding-reproduction-record/) for retaining the dependent evidence. This article's tabletop was documentation-reviewed, not executed on native RPM artifacts, and measures neither package verifier accuracy nor host security.

## Primary references

Reviewed January 1, 2027.

- [RPM 4.20 manual][rpm] — package selection, file-attribute verification, exclusions and scriptlet behavior.
- [RPM 4.20 rpmkeys manual][rpmkeys] — package archive checks and keyring scope.

[rpm]: https://rpm.org/docs/4.20.x/man/rpm.8.html
[rpmkeys]: https://rpm.org/docs/4.20.x/man/rpmkeys.8.html
