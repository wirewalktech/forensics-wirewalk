---
doc_id: WW-F-A-0154
slug: linux-dm-verity-root-integrity-coverage-evidence
title: 'Linux dm-verity forensic evidence: qualify mapped integrity and trusted-root
  scope'
seo_title: 'Linux dm-verity Evidence: Root Hash and Integrity Coverage'
description: Distinguish dm-verity coverage, block-tree verification, expected digest
  provenance and runtime integrity using a closed synthetic SHA-256 teaching exercise.
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Linux artifacts
- Storage evidence
- Evidence quality
- Cryptographic integrity
tools:
- dm-verity
- Device Mapper
- Python
- SHA-256
platforms:
- Linux
- Cross-platform
artifact_types:
- Root digest
- Hash tree
- Block-device mapping
- Integrity report
filesystems: []
methods:
- Integrity scope review
- Trusted-reference reconciliation
- Known-answer validation
level: Intermediate
use_cases:
- Authorized image integrity report evaluation
- Evidence validation
- Examiner training
version_scope: Linux kernel 6.1 dm-verity documentation; Python 3.12.16 classroom
  model. Toy SHA-256 tree does not implement dm-verity format.
execution_status: 8/8 synthetic in-memory integrity assertions passed twice with matching
  stdout; no actual dm-verity, device mapper, kernel, signature validation, boot,
  filesystem or performance tested.
prerequisites:
- Block device concepts
- Evidence acquisition manifest
- Python 3 for teaching exercise
related:
- sha256-file-manifest-verification
- linux-lvm-classic-thin-snapshot-evidence-dependencies
- forensic-finding-reproduction-record
- ssd-nvme-deallocation-recovery-evidence-limits
date: '2027-01-01T13:15:02-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:15:02-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/linux-dm-verity-root-integrity-coverage-evidence/
content_sha256: ee16525607873badb12b9be965743d25146f0a0999146a1c842caa907cf60537
---
A Linux device image is accompanied by a note stating that its dm-verity root hash matched. What does that establish? It may establish the integrity of a defined mapped byte range with reference to a trusted digest, if the verification and trust path are properly documented. It does not automatically authenticate every partition, prove the provenance of a release, or establish that the identical bytes existed on a host throughout its history.

This article is for readers evaluating an authorized and already preserved Linux integrity report or image set. It does not activate a block device, change the boot configuration, repair hashes, mount originals, or direct collection on a live server. The included classroom test uses only fictional byte strings in Python memory.

## Map the layers before accepting a claim

The [Linux kernel 6.1 dm-verity documentation](https://docs.kernel.org/6.1/admin-guide/device-mapper/verity.html) describes a read-only device-mapper target for digest-based integrity checking. A tree of hashes links individual data-block digests to a trusted root digest. The documentation also describes on-demand verification during access; it is not by itself a statement that a particular host has read every protected block.

The basic trust relationship can be drawn as follows:

```text
Authenticated release / authorized reference
                    |
         trusted expected root digest
                    |
          specified hash tree geometry
                    |
             covered data blocks
```

The first link is essential. A root digest supplied by the same untrusted object that carries its corresponding data does not independently identify an authorized release. The verifier must also know what the digest covers and which mapping parameters were used. A whole-file SHA-256 of a captured image is a different observation from a root digest calculated according to a block tree specification; comparing the two strings as if they were the same representation is meaningless.

Document the following as separate fields rather than relying on a single "verified" status:

| Parameter group | Evidence relevance |
|---|---|
| Underlying data and hash devices | Identifies source members and whether the hash area belongs to a separate or shared source |
| Format version and hash algorithm | Identifies the actual hashing layout and digest family |
| Data and hash block sizes | Defines units and interpretation of offsets and tree geometry |
| Count of protected data blocks | Specifies the represented data range; extra blocks are outside that mapping |
| Hash-tree starting position | Locates the root hash block with the documented hash-block units |
| Salt and expected digest | Distinguishes this configured hash tree from arbitrary digest comparisons |
| Kernel, target implementation and options | Defines the recorded runtime verification behavior and limitations |
| Expected digest provenance | Explains how the digest was tied to a trusted release or signed reference |

The documentation distinguishes format version 0 from format 1 (including salt order and digest storage). A verifier must interpret the correct format instead of assuming a generic tree implementation. It also explains that the kernel target operates on the supplied mapping parameters and hash blocks, not on independently authenticating the metadata header. A verified user-space header or authenticated boot/configuration provenance is therefore an additional concern.

## Preserve coverage and verification evidence

For a lawful acquired collection, retain the acquisition manifest, exact source storage identity, logical-versus-physical representation, and original captured extent boundaries. Record whether the hash tree and any separate associated metadata are available and how they were acquired. Hash each supplied object separately, record sizes and method, and do not mix members of different snapshots. If the same path names were reused over deployments, path equality alone cannot establish member pairing.

Preserve the original verifier report with tool version, execution instant, selected devices or filenames, parameters, status and full error messages. If the report says it verified all protected data, require the method and scope that establish this. A record of successful ordinary boot or an application reading certain files is not a complete offline verification pass. Conversely, a full checksummed read of a particular derivative cannot reconstruct a historical runtime read on the original host.

The kernel reference describes optional handling behaviors, including logging without failing reads, skipping expected-zero block verification, first-read-only data verification, recovery through forward error correction, and optional signature-based root-hash checking dependent upon kernel configuration. These affect the interpretation of a successful read or reported check. Do not infer a default fail-closed runtime state from an image or a root digest alone, and do not assume a successful operational read proves the original storage was undamaged. A recovered read can be valid for the expected digest while the received storage specimen remains important evidence.

Errors should be preserved in the verification record. Distinguish conflicting scope or incomplete inputs from a digest mismatch under a correctly identified mapping. A mismatch does not itself explain whether bytes changed through media failure, acquisition errors, a mismatched version, or unauthorized modification. A qualified examiner should decide whether the supplied sources permit a controlled re-verification using a version-matched native tool; never repair or reinitialize the original tree as part of examination.

## Closed classroom exercise: a verified scope and an untrusted reference

Download the [teaching script](/assets/labs/verity-integrity-scope/lab.py), [recorded output](/assets/labs/verity-integrity-scope/observations.txt), and [SHA-256 manifest](/assets/labs/verity-integrity-scope/SHA256SUMS) into a disposable local directory. The script has no device, file, network or input parameters. It uses real SHA-256 over deliberately tiny invented in-memory strings, with a fixed label and domain-separated toy leaf/root calculations. **It is not an implementation of the dm-verity on-disk format**, and it must not be used to validate a real image. The trusted digest comes from a fixed known-answer input in the test rather than a signature or real boot chain.

Inspect the script and run as an unprivileged user:

```sh
sha256sum -c SHA256SUMS
python3 -I lab.py
```

The first observation uses three covered toy blocks out of four available blocks. The script checks a covered edit against the original root, then edits the fourth (uncovered) block. A separate case compares modified covered blocks to a newly associated digest while preserving the baseline digest computed from the fixed original strings before comparing variants. The remaining cases check order, changed extent and invalid bounds. This is a relational known-answer exercise, not an independently precomputed cryptographic test vector. It is a lesson in provenance and scope, not a recipe for adjusting any actual protected device.

Actual stdout recorded January 1, 2027:

```text
Python 3.12.16
stable scope: matched_trusted_covered_scope
covered edit: mismatch
outside edit: matched_trusted_covered_scope
changed order: mismatch
untrusted baseline: consistent_but_untrusted_root
different covered count: mismatch
new covered count/root: consistent_but_untrusted_root
bounds: invalid coverage rejected
PASS 8/8 toy integrity assertions
```

Two separate invocations produced identical text and the two supplied file hashes passed local verification. The uncovered edit is the important negative control: a valid result can coexist with a change outside the claimed extent. The untrusted-reference result is a different limitation: internal consistency alone cannot authenticate the release. No native dm-verity verification, device-mapper activation, boot, memory acquisition, FEC, kernel caching, signature validation, filesystem check or performance test occurred. Do not infer actual platform behavior from the toy calculations; their scope is only the explained reasoning contract.

## Record a qualified, repeatable finding

Keep the statement of provenance separate from the numeric digest. A reviewable finding might say: "The supplied report records successful integrity verification for mapping M, using the stated block count and geometry and expected digest D. The originating release record supplies D under its documented trust procedure. Verification of other partitions, mutable runtime state and historic device identity is outside the scope of that report." This is a fictional report pattern, not a finding about a real image. If the expected digest provenance is absent, expressly state that only internal consistency, not independent authorization, has been established.

Document all unresolved dependencies and the method for obtaining them lawfully. A separate local verifier could start with fresh derivatives of the same evidence members, review the authorized expected-digest source, record options, run an explicitly scoped read-only verification, and independently preserve status and errors. See [file-manifest hash verification](/writing/sha256-file-manifest-verification/) and [finding reproduction records](/writing/forensic-finding-reproduction-record/) for complementary evidence controls. Where preservation authority or trust material is disputed, consult the authorized custodian, qualified examiner and legal counsel before gaining further access.
