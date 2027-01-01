---
title: 'FreeBSD boot environment evidence: reconcile current boot, reboot designation
  and shared dataset scope'
seo_title: 'FreeBSD ZFS Boot Environment Forensics: bectl N R T and Dataset Scope'
description: Distinguish FreeBSD bectl boot-state designations, shallow/deep layouts
  and shared dataset boundaries before describing what a boot environment preserves.
slug: freebsd-bectl-boot-environment-dataset-scope-evidence
permalink: /writing/freebsd-bectl-boot-environment-dataset-scope-evidence/
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Technical Guides
format: Reproducible lab
topics:
- Unix artifacts
- Filesystems
- Backup and recovery
- Evidence quality
tools:
- bectl
- ZFS
- Python
platforms:
- FreeBSD
artifact_types:
- Boot environment inventory
- Boot selection flag
- Dataset mount map
- Snapshot lineage
filesystems:
- ZFS
methods:
- Storage scope reconciliation
- Known-answer testing
- Preservation planning
level: Intermediate
use_cases:
- Authorized storage evidence review
- Recovery acceptance
- Examiner training
version_scope: FreeBSD 14.3-RELEASE bectl(8) manual and FreeBSD Handbook ZFS chapter;
  no universal dataset layout assumed. Python 3.12.16.
execution_status: 11 closed fictional Python standard-library known-answer checks
  executed twice with identical output; not a native platform test, benchmark, or
  real evidence collection.
prerequisites:
- Basic ZFS dataset and snapshot concepts
- Evidence preservation fundamentals
- Basic Python
related:
- freebsd-ufs-zfs-evidence-inventory
- freebsd-geom-provider-topology-evidence
- openzfs-send-stream-chain-provenance-evidence
- backup-restore-evidence-acceptance
doc_id: WW-F-A-0234
content_sha256: 06dac6095b712bf1b1313072e7d98955f5787a74fe5a9fa6e10beb06536a70d3
---

A recovery report says that a FreeBSD ZFS boot environment was saved before maintenance. The report lists a boot environment name and its creation time, and the technician assumes all earlier system logs, home directories and application data are therefore preserved. On systems using boot environments, the operating system dataset tree and other datasets outside that tree can have different lifecycles. A pre-upgrade clone does not automatically freeze or copy every mounted path.

This article concerns interpreting already received administrative inventories or authorized storage metadata. Do not activate, mount, destroy, rename, import, boot or repair an evidence environment simply to resolve uncertainty. Those operations may alter state or determine which data is visible. Qualified examiners must plan collection and recovery separately, using approved copies and boundaries.

## Three designations in one Active column

The [FreeBSD 14.3-RELEASE bectl(8) manual](https://man.freebsd.org/cgi/man.cgi?query=bectl&sektion=8&manpath=FreeBSD+14.3-RELEASE) defines boot environments as bootable dataset clones. Its list subcommand reports three independent boot-related flags in the Active field: N for the current environment, R for the persistent reboot designation, and T for a one-time subsequent boot designation. Combinations are possible. Interpret them in the documented version context, not as generic lifecycle success states.

| Flag | Observation from the applicable inventory | Not established |
| --- | --- | --- |
| N | Designated as the environment active now | Complete execution or service state |
| R | Persistent environment designated for reboot | That a subsequent boot occurred or succeeded |
| T | Designated for one subsequent boot | That the temporary selection was ever used |
| No active marker | Environment has no listed active designation in this view | That the environment was never active |

The command's boot-environment root context matters. The manual explains that the default is normally inferred from the mounted root's pool and its bootfs property; an explicitly supplied alternate root can change the inventory's scope. Preserve invocation, exact output, host/source ID, collection time, OS version, source pool and boot-environment root. If the inventory is exported in tabular form, retain unmodified bytes; the documented list mode for scripting provides a headerless tab-separated representation. Do not infer an omitted environment is absent from another pool or another boot root. An inventory is not a complete lifecycle log.

The selected manual also describes different space reporting options. The full-space estimate under the assumption other boot environments were deleted is not a count of separately preserved bytes or an independent capacity/recoverability measurement. Record displayed field semantics and unit. A creation timestamp records a particular artifact's creation metadata; do not relabel it as a service shutdown, maintenance start time or proof of an actual prior boot.

## Shallow and deep dataset arrangements

The manual's Boot Environment Structures section describes the commonly encountered shallow arrangement. The dataset containing the boot environment typically belongs under a root tree. Other datasets live elsewhere in the pool; their files may be visible under paths inside the running root namespace when mounted. A parent dataset marked not mountable can leave ordinary files under that path in the root boot environment; a distinct child mounted underneath can provide a separate source for that subtree. Do not classify by path prefix alone.

In a deep boot environment layout, some datasets are nested under the boot-environment dataset itself. The manual describes their use of the appropriate boot-time mounting logic and operation scope for recursive boot environment handling. A dataset outside the tree can still be shared. A deep layout does not mean that every mounted or network path belongs to the active environment.

The [FreeBSD Handbook ZFS chapter](https://docs.freebsd.org/en/books/handbook/zfs/) explains the role of shared datasets in common root-on-ZFS layouts: data outside the boot environment can remain common to multiple environments instead of rolling back with the selected clone. The actual administrator-defined layout and mount observations are the authority for the specific host, not a handbook illustration.

## Map each evidence path to an actual storage object

Suppose an authorized operator supplied a dated inventory, dataset topology, and mount map for a fictional classroom system. The map identifies mountpoints for /, /home, /usr/src and /var/log. The root dataset is the current boot environment, while the other three properties show independently mounted datasets outside the boot-environment tree.

| Evidence path in the fictional map | Backing dataset candidate | Implication |
| --- | --- | --- |
| /etc/rc.conf | Classroom root environment dataset | May belong to an environment copy, subject to the actual clone/snapshot lineage |
| /home/student/note.txt | Separate home dataset | May be shared; earlier boot-environment snapshot not alone sufficient |
| /usr/src/a.c | Separate source dataset | Need separate source-tree preservation scope |
| /var/log/service.log | Separate log dataset | Need independent log preservation to support historical claims |

The nearest component-wise mountpoint supplies a lexical candidate in this simple mapping. A raw string prefix match is incorrect: /usr/src-old belongs neither to /usr/src nor its descendants. A real filesystem may include symlinks, nullfs mounts, overlay paths, subordinate filesystems, mount namespaces in jails or time-dependent mounts. The lexical candidate must be independently reconciled with actual resolved object identity and the report's observation time.

Record the dataset's qualified name and stable identifiers where authoritative metadata provides them, its relationship to the boot environment, snapshot/clone origin evidence, actual mounted coverage and any independent acquisition hash or verification record. A current mount map cannot be retrospectively applied to an older boot environment without corroborating that earlier environment's topology. If a log file is separately copied, label the source dataset and observation interval rather than attributing the whole log collection to the environment merely because it was reachable from the active host.

## Preservation versus recovery objectives

Rollback capability and a forensic preservation package have different success criteria. An environment may boot successfully while a shared application or log dataset contains only current data. A retained root dataset may preserve some software and configuration but not the full state of the host at that historical instant. A valid inventory proves only its documented designation/scope, not that the environment or every attached artifact can be recovered.

A recovery acceptance plan should distinguish approved boot tests using a disposable recovery copy from preservation verification and application data restoration. Establish consistency of independent data sources and required version compatibility before changing anything. Record unresolved shared or external datasets as explicit gaps rather than implying that the environment covers them.
## Reproduce a closed evidence-review exercise

The embedded fixture reconciles simplified N/R/T flag sets and a fictional static mount map. Python PurePosixPath tests component boundaries without accessing those paths. It rejects parent-traversal ambiguity. It never accesses ZFS, imports a pool, mounts anything or attempts a boot.

Download the [instructions](/assets/labs/freebsd-bootenv-scope-review/README.md), [script](/assets/labs/freebsd-bootenv-scope-review/check.py), [recorded output](/assets/labs/freebsd-bootenv-scope-review/results.txt), and [integrity manifest](/assets/labs/freebsd-bootenv-scope-review/SHA256SUMS). Copy these four files into an empty disposable directory, verify them, and run locally with Python 3.12.16 or a compatible Python 3 release. The exercise uses only the standard library, accepts no external input, and changes nothing outside the explicitly created classroom directory.

```sh
sha256sum -c SHA256SUMS
python check.py
```

Actual recorded output, CPython 3.12.16:

```text
PASS NR
PASS N plus T
PASS temporary only
PASS invalid flag
PASS repeat flag
PASS shared log
PASS root config
PASS source tree
PASS path prefix boundary
PASS shared home
PASS reject ambiguous parent traversal
11/11 passed
```

A test passes when the simplified expected claim or value equals the computed result for that fixture. All checks were repeated with identical output. Review the expected claims before execution: a successful run establishes only the documented behavior of this worksheet, not validation of a native platform, acquisition procedure, or production evidence parser. Clean up only your disposable classroom directory.

## Report actual coverage

A bounded finding might state: in the received inventory, environment A was active, B was persistently designated for reboot, and C was designated for a one-time boot. Separately, the mounted log dataset was shown outside A's root tree. These observations do not establish that B or C booted, that a specific log file existed in a historical clone, or that unavailable data is unrecoverable. Cite the evidence supporting each layer.

Related references: [FreeBSD UFS and ZFS inventory](/writing/freebsd-ufs-zfs-evidence-inventory/), [ZFS stream lineage](/writing/openzfs-send-stream-chain-provenance-evidence/) and [recovery acceptance](/writing/backup-restore-evidence-acceptance/).
