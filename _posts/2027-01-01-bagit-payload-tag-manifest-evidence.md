---
title: 'BagIt transfer evidence: distinguish payload totals, membership, hashes and
  tag coverage'
seo_title: 'BagIt Evidence Packaging: Payload and Tag Verification'
description: Review RFC 8493 transfer packages with separate payload membership, checksum,
  Payload-Oxum and tag coverage checks in a 10-case offline lab.
slug: bagit-payload-tag-manifest-evidence
permalink: /writing/bagit-payload-tag-manifest-evidence/
date: '2027-01-01T14:20:35-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T14:20:35-05:00'
version: '1.0'
doc_id: WW-F-A-0178
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Evidence preservation
- Evidence quality
- Cryptographic integrity
- Documentation
tools:
- BagIt
- SHA-256
- Python
platforms:
- Cross-platform
artifact_types:
- Transfer package
- Payload manifest
- Tag manifest
- Receipt inventory
filesystems: []
methods:
- Manifest membership reconciliation
- Digest verification
- Known-answer fixture validation
level: Intermediate
use_cases:
- Preservation transfer review
- Examiner training
- Litigation support
version_scope: RFC 8493 BagIt v1.0 (October 2018); CPython 3.12.16 closed in-memory
  model; no native BagIt implementation executed.
execution_status: Ten synthetic known-answer classification checks on fixed fictional
  paths and bytes. No bag, external path, archive extraction, case evidence or network
  accessed.
prerequisites:
- Basic file hashing
- Received-package provenance
- Disposable Python environment
related:
- sha256-file-manifest-verification
- build-an-evidence-preservation-record
- tar-member-order-and-duplicate-name-evidence
- forensic-finding-reproduction-record
content_sha256: 986fc15d325994792ebba591f80576756de9e0e682fb1f365fdb5321a71a047a
---

A transfer package can have the expected total byte count and the expected number of files yet contain the wrong file bytes. A received manifest can correctly validate every listed file yet omit an additional payload member. And payload digests can all match while metadata files outside the payload have changed. These are three separate evidence questions.

[The BagIt File Packaging Format 1.0, RFC 8493, October 2018](https://www.rfc-editor.org/rfc/rfc8493.html), is an informational RFC defining a directory-oriented package and manifest conventions. This reference is for technical preservation and transfer review under an approved evidence-handling plan. It is not a rule of admissibility, a digital signature scheme, proof of custody, or a guarantee of completeness of the data at its source. The companion is a closed local exercise, not a general BagIt validator.

## 1. Map the received package

The format distinguishes the payload directory from tag files that describe or help verify the package. A named payload manifest records payload paths and checksums. A tag manifest, where supplied, records checksums for selected tag files, including all payload manifests; tag manifests do not list one another. The standard specifies exact path, text encoding, declaration and algorithm conventions. Use an appropriate version-qualified BagIt implementation for full structural validation.

| Element | Technical purpose | Distinct review concern |
| --- | --- | --- |
| bagit.txt | Declaration of format version and tag file encoding | Correct syntax/version, not evidence of identity |
| data/ | Payload hierarchy containing the transferred files | Exact path membership and received bytes |
| manifest-sha256.txt (illustrative algorithm) | Checksums scoped to payload files | All payload paths and hashes, not only successful matches among listed names |
| bag-info.txt | Optional descriptive metadata | Whether present/verified, meaning and source of the assertions |
| tagmanifest-sha256.txt | Optional integrity coverage for listed tag files | Check all payload manifests are included and distinguish listed from unlisted tag files |
| fetch.txt, if supplied | Optional inventory of remotely provided members | Unfilled payload is not complete; do not fetch external links automatically |

These names are standard conventions, not invented proprietary fields. The [RFC's structure section](https://www.rfc-editor.org/rfc/rfc8493.html#section-2) describes required and optional tag elements, including algorithm-qualified manifests. Its validation section differentiates checks for completeness and checksum correctness. A review may need wider sender-receiver scope reconciliation even when the BagIt format's validation requirements have been met.

Preserve the received material, transport container if any, source and custody record, receipt time, original member names and manifest bytes. If the bag arrives as an archive, preserve the original archive and treat extraction as a separate approved derivative operation. Archive path traversal, filesystem aliases, duplicate names or unsupported name representations require cautious handling; never import an unfamiliar package directly into a case workspace. A legitimate payload can also include files that should not be executed simply because their hashes match.

## 2. Why quick totals are not integrity evidence

An optional Payload-Oxum field in a BagIt bag-info tag provides the total payload octet count and file count. It can be a fast completeness hint; [RFC 8493 §2.2.2](https://www.rfc-editor.org/rfc/rfc8493.html#section-2.2.2) requires checksum validation before declaring validity even when this quick check agrees.

In the invented exercise, the two text files contain six and five bytes respectively, including their final newline. The expected aggregate is 11 bytes across two files, conventionally represented as `11.2`. Replacing alpha followed by newline with omega followed by newline preserves both totals, but changes the digest for the first file. Renaming its path while preserving bytes also preserves both totals yet fails reconciliation against the original manifest paths.

| Fictional variation | Quick totals | Exact payload membership | Listed payload digest check |
| --- | --- | --- | --- |
| Received bytes and names match | Agree | Agree | Agree |
| Same-length content changed | Agree | Agree | Fails |
| File renamed | Agree | Fails | Fails for missing listed path |
| Extra empty payload file | File count differs | Fails | Listed hashes still agree |

A scope note is important: check both membership directions. Every listed payload member must be present with the appropriate digest; every actual payload file must be accounted for by the payload manifest. A report of “all listed checksums passed” alone leaves an extra unlisted file unexamined. This is not the same question as whether all relevant source files were selected upstream.

Similar caution applies to tag files. Tag manifests are optional, and not every arbitrary tag file necessarily falls within their checksum coverage. If an additional unlisted tag exists, record that fact separately; it is not equivalent to unlisted payload. Whether such a tag is mandated by a transfer agreement or should be part of an evidence review is a different scope decision. An optional unlisted metadata file should never become a trusted assertion merely because other file hashes agree.

## 3. Perform the offline exercise

This companion checks a fixed in-memory projection of fictional paths and bytes. It makes explicit the separation between five observations: quick totals, payload membership, listed payload hashes, required tag-manifest coverage within the modeled exercise, and listed tag hashes. It does not read or parse files supplied by the user, unpack archives, fetch remote paths, interpret arbitrary manifest syntax, recognize every approved algorithm or resolve filesystem identity.

- [review_bag.py](/assets/labs/bagit-payload-membership/review_bag.py)
- [observed-run.txt](/assets/labs/bagit-payload-membership/observed-run.txt)
- [README.md](/assets/labs/bagit-payload-membership/README.md)
- [SHA256SUMS](/assets/labs/bagit-payload-membership/SHA256SUMS)

Save the four companion files in a new disposable directory, inspect the source, independently verify the supplied file digests and run:

```sh
python3 review_bag.py
```

The script defines two invented payload paths, three tag files and their generated digest maps. For each known variation it computes the five independent booleans. It considers only the explicitly supplied modeled maps, not a full format parse. For instance, in this closed exercise the payload manifest exists as a generated tag-file byte string and as a supplied map; a real validator must parse the exact bytes, validate syntax and reconcile paths and algorithms without assuming that correspondence.

Actual selected output, on CPython 3.12.16:

```text
Tuple: (oxum_match, payload_membership, listed_payload_hashes, tag_coverage, listed_tag_hashes)
original: (True, True, True, True, True)
same-size changed payload: (True, True, False, True, True)
renamed payload file: (True, False, False, True, True)
extra empty payload: (False, False, True, True, True)
changed tag metadata: (True, True, True, True, False)
omitted payload manifest in tag manifest: (True, True, True, False, True)
additional unlisted arbitrary tag: (True, True, True, True, True)
PASS 10 known-answer checks
```

The last modeled case passes the limited five booleans, but the unlisted arbitrary tag remains outside verified tag scope. This is why the five booleans are named observations and not a single certification label. The full run captures missing payload and tag files and incorrect total count as well. This is deterministic local evidence about the comparison mechanics, not a measured package-transfer or tool-performance benchmark.

## 4. Practical received-package review

A cautious workflow can separate the following gates before any examination of content:

1. **Authority and receipt:** Record expected transfer scope, source/recipient identifiers, transport details, access boundaries, custody information and digest of sealed original where available. Preserve the original. Request clarifying documentation through the approved channel when the package scope is uncertain.
2. **Representation:** Identify the BagIt version and encoding. If unpacking is authorized, record the archive-reading and extraction tool/version, destination and path-handling decisions; reject ambiguous/unsafe members rather than overwrite or normalize them silently.
3. **Structure and membership:** Enumerate actual payload names and compare them against all required manifests in both directions. Check optional referenced files and unresolved fetch entries. Do not automatically contact a URL from a received file.
4. **Checksums:** With an approved validated implementation, verify every applicable listed checksum against the intended exact bytes. Record each error, unsupported algorithm or unreadable file. Separately record tag-file coverage and whether a metadata assertion is included in that verified scope.
5. **Sender-scope reconciliation:** Compare the package's verified contents to the independently provided transfer inventory and requested collection scope. A technically valid bag can omit an item that was never selected for packaging.
6. **Review and retention:** Preserve the exact received manifests, results, tool version and structured discrepancy record. Keep derivative work separate; do not rewrite an incoming manifest to make it pass. Any corrected package is a new identified receipt under the existing chain of custody.

Do not replace a missing external file with a locally sourced guess or change the manifest to include actual files without preserving the as-received discrepancy. Never use a successful check as permission to open potentially hostile content in an operational environment. Review any confidentiality, privilege or sensitive-data questions with the responsible qualified personnel. This article provides technical education and not legal advice.

## 5. Report the conclusion at the right scope

In an illustrative receiving record, state the evidence ID, received file/manifest references, hash algorithms, tool/version, expected and actual path inventory, quick-count check, listed checksum outcomes, unlisted tag coverage and exclusions. Record the supplied independent inventory and any unresolved differences. The [evidence preservation record](/writing/build-an-evidence-preservation-record/) and [SHA-256 file manifest verification guide](/writing/sha256-file-manifest-verification/) provide complementary procedures: the first defines acquisition provenance, the second addresses exact checksum verification. BagIt adds format-specific packaging and tag-coverage relationships.

A qualified report can state that a received bag was validated under a particular tool/version and that its verified members matched a separately supplied inventory, where actually established. It cannot claim by that fact alone that each file is original, that the sender is authentic, that the collection contained all relevant source data, or that a court would accept it. The teaching script neither runs a native BagIt implementation nor delivers an actual bag. The independently verifiable fixtures demonstrate why independent validation dimensions matter.
