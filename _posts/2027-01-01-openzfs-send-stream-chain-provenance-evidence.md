---
title: 'OpenZFS send-stream evidence: snapshot identity, incremental chains and recovery
  acceptance'
seo_title: 'OpenZFS Send Stream Forensics: Incremental Chain and Snapshot GUIDs'
description: Review full and incremental OpenZFS send-stream evidence using snapshot
  GUIDs, dataset scope, completion and restore dependencies, with a tested synthetic
  manifest exercise.
slug: openzfs-send-stream-chain-provenance-evidence
permalink: /writing/openzfs-send-stream-chain-provenance-evidence/
date: '2027-01-01T09:17:55-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T09:17:55-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Technical reference and reproducible lab
topics:
- Filesystems
- Evidence preservation
- Backup and recovery
- Evidence quality
- Storage evidence
tools:
- OpenZFS
- Python
platforms:
- Linux
- FreeBSD
- Cross-platform
artifact_types:
- Snapshot inventory
- Send stream manifest
- Backup dependency record
- Verification report
filesystems:
- ZFS
methods:
- Backup dependency review
- Snapshot identity reconciliation
- Known-answer validation
level: Intermediate
use_cases:
- Backup evidence readiness
- Authorized recovery planning
- Retention and completeness review
version_scope: OpenZFS 2.3 send/receive commands and dataset properties. Exact installed
  implementation, feature flags, operating system and stream properties must be verified
  for actual evidence; this is not a Solaris ZFS compatibility claim.
execution_status: Eight closed known-answer checks executed twice under Python 3.12.16
  on fictional normalized manifest rows; no native ZFS implementation, stream parsing,
  disk, key, dataset, receive operation, pool or recovery test was exercised.
prerequisites:
- ZFS dataset and snapshot concepts
- Basic Python 3.10+ syntax for the classroom exercise
- Evidence manifest and backup verification concepts
related:
- freebsd-ufs-zfs-evidence-inventory
- solaris-zfs-boot-environments-smf-evidence
- sha256-file-manifest-verification
- backup-restore-evidence-acceptance
doc_id: WW-F-A-0113
content_sha256: 6fcf748a26c9987d0422b349a4105c6b887f6c3a906f9b813ade2c038b3cef1e
---

When an authorized examiner receives files described as ZFS backups, it is tempting to equate a collection of streams with a recoverable set of historical snapshots. That equation breaks when an incremental stream has a missing base, when a replication package excludes a child dataset, when a later copy lacks a particular intermediate state, or when an identifier is compared by display name rather than snapshot identity.

This reference concerns the evidence in an already approved package: manifest records, provided stream copies and independently supplied source/receiver inventory. Do not attempt to receive untrusted data, import any evidence pool, change a filesystem, load an encryption key, create or destroy snapshots, override a destination or connect to production storage. An actual recovery experiment requires a separately authorized isolated target and qualified review.

## 1. A stream represents a defined state, not a physical disk image

The [OpenZFS 2.3 send documentation][send] describes generating a full stream for a snapshot by default. The incremental options can instead represent changes from an appropriate base to the target. A stream is a logical representation; it is not a complete block-level image of the original pool, and its existence does not establish access to unallocated space, unrelated datasets, all historical files, or every snapshot before and after the transmitted point.

The same documentation distinguishes a direct incremental send from a package including intervening snapshots and from a replication stream that includes descendants and other dataset state under its documented scope. Replication exclusions can narrow that coverage. Do not infer that every intermediate snapshot is represented merely because a starting and finishing point are named.

A preservation inventory can record the supplied stream identity, observed size and hash, acquisition source, source dataset, claimed full or incremental form, base and target identities, feature/version evidence, descendant selection and whether an independently established completion record exists.

A hash calculated over the delivered stream establishes a fixed byte reference for later comparison. It does not prove the stream is structurally valid, that a receiver accepted it, that its contents are decryptable, or that all originally requested datasets were sent.

## 2. Establish snapshot identity and dependency

The [OpenZFS 2.3 dataset properties][properties] define a snapshot GUID as a persistent identifier retained when the snapshot is sent and received into another pool. By contrast, the object-set identifier belongs to a particular pool and is not retained across such a copy. Snapshot names and dataset display paths remain useful provenance but are not substitutes for matching identities.

The [receive documentation][receive] states that an incremental receive requires the receiving filesystem to exist and to have a matching most recent snapshot as its base. For evidence review, note the identity needed for a proposed next step and compare it against a separately established receiver inventory, not merely a matching text label. The documentation also describes saved partial-receive state; a partial state is not proof of complete reconstruction.

Use a dependency worksheet to track these observations:

| Field | Reason to retain it |
|---|---|
| Source acquisition and dataset scope | Distinguish multiple datasets or unrelated streams |
| From snapshot identity | Required dependency for an incremental stream |
| To snapshot identity | State represented after successful reconstruction |
| Full, incremental or package form | Defines the possible reconstruction path and scope |
| Completion and actual verification evidence | Distinguish a claimed stream from an analyzed or successfully received one |
| Implementation, features and encryption condition | Determines possible compatibility and unresolved access restrictions |
| Digest and byte length | Fixes the exact supplied object for independent validation |

Where base identities are represented through a bookmark, distinguish the marker from retained snapshot contents. The OpenZFS send documentation allows some incremental sources to be represented by bookmarks; that does not imply the receiver already has the required matching data state or that the marker itself is a reconstructible snapshot.

## 3. Examine descendant, feature and completion limits

A full stream for an individual dataset is not necessarily a replication package covering all descendants. The documented packaging and exclusion options affect the expected set. Verify separately whether a child filesystem or volume belongs to the acquisition question. An inventory of the parent cannot prove that a specified child was included.

The send and receive documentation also describes feature-dependent records and encrypted-stream behavior. OpenZFS 2.3 places restrictions on raw encrypted send/receive chains, including the relationship between raw and non-raw incremental receives. Do not infer recoverable plaintext from the existence of an encrypted stream. Preserve the authorization boundary; do not seek or test keys without a separate approved procedure.

Do not rely on command-line spelling alone to establish behavior unless the exact version and effective options are known. This matters especially for cross-platform or historical archives, for which current OpenZFS 2.3 documentation is not automatically applicable.

Receiving may modify destination storage and alter snapshot state. Consequently this guide provides no receive commands. A qualified examiner may arrange a controlled, separately approved restore test with disposable isolated storage, no production connection and documented starting state, stop conditions, actual outcomes and cleanup. Record the tested artifacts, target version/features, expected scope, reconstructed identities and file-level verification. Even a successful scoped restore is not a claim about recoverability of material outside that scope.

## 4. Closed lab: qualify invented single-dataset manifest chains

This classroom program operates only on eight sets of intentionally invented, normalized rows. It is not a ZFS stream parser, real backup validator or recovery test. Its assumptions are deliberately narrow: one logical dataset, ordered full-plus-incremental endpoint rows, already established completion values and abstract snapshot identities. A failure withholds chain qualification, rather than attempting to repair it. A candidate means only that the simplified sequence and desired endpoint match.

Run this exact code in an ordinary disposable local Python environment. It does not read or write files, access the network, execute ZFS, enumerate devices or touch datasets.



Download the [standalone exercise](/assets/labs/zfs-chain-evidence/review.py), [recorded output](/assets/labs/zfs-chain-evidence/results.txt) and [fixture scope and SHA-256 digests](/assets/labs/zfs-chain-evidence/README.md). The downloaded code is the same closed exercise shown below (a script may also have a Python shebang).

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Row:
    dataset: str
    start: int | None
    end: int
    complete: bool

def qualify(rows, dataset, wanted):
    current = None
    accepted = []
    for row in rows:
        if row.dataset != dataset or not row.complete:
            return "withhold", accepted
        if row.start != current or row.end in accepted:
            return "withhold", accepted
        current = row.end
        accepted.append(current)
    return ("candidate" if current == wanted else "withhold"), accepted

full = Row("training", None, 101, True)
delta = Row("training", 101, 104, True)
delta2 = Row("training", 104, 110, True)
cases = [
    ("complete chain", [full, delta, delta2], 110, ("candidate", [101, 104, 110])),
    ("missing base", [delta, delta2], 110, ("withhold", [])),
    ("wrong base GUID", [full, Row("training", 102, 104, True)], 104, ("withhold", [101])),
    ("partial delta", [full, Row("training", 101, 104, False)], 104, ("withhold", [101])),
    ("different dataset", [full, Row("child", 101, 104, True)], 104, ("withhold", [101])),
    ("incomplete endpoint", [full, delta], 110, ("withhold", [101, 104])),
    ("repeated endpoint", [full, delta, Row("training", 104, 101, True)], 101, ("withhold", [101, 104])),
    ("direct endpoint", [full, Row("training", 101, 110, True)], 110, ("candidate", [101, 110])),
]
for name, rows, wanted, expected in cases:
    actual = qualify(rows, "training", wanted)
    assert actual == expected, (name, expected, actual)
    print(f"{name}: {actual[0]} / {actual[1]}")
print(f"PASS: {len(cases)} known-answer chain checks")
```

Local execution, January 1, 2027, Python 3.12.16. The program's complete output is reproduced below. A second execution produced byte-identical stdout.

```text
complete chain: candidate / [101, 104, 110]
missing base: withhold / []
wrong base GUID: withhold / [101]
partial delta: withhold / [101]
different dataset: withhold / [101]
incomplete endpoint: withhold / [101, 104]
repeated endpoint: withhold / [101, 104]
direct endpoint: candidate / [101, 110]
PASS: 8 known-answer chain checks
```

The complete-chain case identifies the eligible endpoint 110 under this model; the direct endpoint case only lists 101 and 110, deliberately not every imagined intermediate point. In the wrong-base case, even if the inventory used the same human-readable snapshot name, distinct observed identifiers would fail the toy dependency condition. A missing base, partial record, wrong dataset, incomplete endpoint or repeated endpoint also produces a withhold decision.

This simple model assumes authoritative normalization and does not validate snapshot GUID encoding, stream content, record ordering inside a stream, multi-dataset replication, bookmarks, clones, encryption, feature compatibility, receiving environment or real-world recoverability. The fake completion flag is a supplied classroom assumption, not evidence that a native receive succeeded.

## 5. Acceptance and reporting

The distinction between these statuses prevents accidental overstatement:

- **Supplied:** an archive object was received and recorded, but its content and provenance may be incomplete.
- **Reviewed dependency candidate:** independently established identity and metadata agree with the intended reconstruction pathway, subject to stated limits.
- **Structurally inspected:** an appropriate version-matched analysis has examined an actual stream; preserve its output and limitations.
- **Recovery demonstrated:** the specified destination was reconstructed in an approved experiment, with observed snapshot identities, scope and accepted checks. Document any excluded states and artifacts.

Only the first two can be illustrated through this article's fictional manifest. The local run demonstrates a tiny dependency-checking rule, not the native validation or restoration workflows.

A defensible statement from the direct endpoint case is: "The supplied illustrative manifest names an initial full state 101 and a complete direct incremental reference from 101 to 110. Under the stated model, the dependency records qualify for further review. No native stream or restore was examined; the representation does not establish intermediate states." The [backup restoration acceptance reference](/writing/backup-restore-evidence-acceptance/) provides a wider framework for separating backup possession from demonstrated recovery, while the [FreeBSD evidence inventory](/writing/freebsd-ufs-zfs-evidence-inventory/) covers independent filesystem acquisition identity.

## Primary references

Reviewed January 1, 2027, specifically the OpenZFS 2.3 manual set:

- [zfs-send(8)][send], full, incremental and replication scope and feature options.
- [zfs-receive(8)][receive], required incremental base, destination state and encrypted stream limitations.
- [zfsprops(7)][properties], GUID, object-set identity and saved receive state.

These documents describe OpenZFS 2.3 behavior. They do not establish that a particular backup was healthy, retained or recoverable.

[send]: https://openzfs.github.io/openzfs-docs/man/v2.3/8/zfs-send.8.html
[receive]: https://openzfs.github.io/openzfs-docs/man/v2.3/8/zfs-receive.8.html
[properties]: https://openzfs.github.io/openzfs-docs/man/v2.3/7/zfsprops.7.html
