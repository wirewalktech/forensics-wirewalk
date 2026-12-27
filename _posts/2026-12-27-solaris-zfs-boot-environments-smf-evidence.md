---
title: "Solaris forensics: reconcile ZFS boot environments, zones and SMF service evidence"
seo_title: "Solaris Forensics: ZFS Boot Environments, Zones and SMF"
description: "A Solaris 11.4 evidence inventory method separating boot environment datasets, shared storage, non-global zones and running versus edited SMF service configuration."
date: '2026-12-27T10:18:00-05:00'
issued: '2026-12-27'
revised: '2026-12-27'
last_modified_at: '2026-12-27T10:18:00-05:00'
version: '1.0'
doc_id: WW-F-A-0023
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: solaris-zfs-boot-environments-smf-evidence
permalink: /writing/solaris-zfs-boot-environments-smf-evidence/
content_type: Research & Evidence Methods
format: Technical reference
topics:
- Filesystems
- Evidence preservation
- Evidence quality
- Logging
tools:
- beadm
- zoneadm
- zfs
- svcs
- svcprop
platforms:
- Solaris
- illumos
artifact_types:
- ZFS boot environments
- Shared datasets
- Solaris zone inventory
- SMF service configuration
- SMF service logs
filesystems:
- ZFS
methods:
- Metadata inventory
- Configuration comparison
- Coverage assessment
use_cases:
- Unix endpoint evidence
- Service interruption investigation
- Snapshot preservation
level: Intermediate
version_scope: "Oracle Solaris 11.4 administration guides (2019–2026 editions) and illumos upstream beadm(8), svcs(1) and svcprop(1) manuals checked December 27, 2026; Solaris command examples are not asserted compatible with every illumos distribution or Solaris SRU."
execution_status: "Source-reviewed read-only inventory approach and fictional tabletop; Solaris and illumos commands were not executed. No service repository, zone, boot environment, dataset or live storage was accessed."
prerequisites:
- Documented authority and an evidence handling plan
- Understanding of ZFS datasets and Solaris Service Management Facility
- An isolated prepared training system with a known harmless service instance, or an already supplied inventory
related:
- freebsd-ufs-zfs-evidence-inventory
- build-an-evidence-preservation-record
- normalize-timestamps-without-inventing-a-timeline
- systemd-journal-native-export-json-evidence
content_sha256: 453ba69b08b32bf93ab4b6891ec5beee88cc8a82a0e39871fbc5153ab68be8fd
---

A Solaris service may have two plausible descriptions at the same time: the values saved by a configuration change and the values in the running service configuration. A Solaris host can likewise have two different answers to “what operating system is active?” if its currently booted environment differs from the one selected for the next reboot. Neither difference proves a fault, much less misconduct. The examiner's first job is to identify which state a record represents.

This guide develops an inventory for Oracle Solaris 11.4, including continuity questions about ZFS boot environments, non-global zones, and the Service Management Facility (SMF). The commands are intended only for an isolated prepared training machine with invented data. The preceding [FreeBSD storage inventory](/writing/freebsd-ufs-zfs-evidence-inventory/) explains generic filesystem and pool-scope questions. Here, the emphasis is the Solaris-specific relationship between the operating system instance, isolated execution context and service configuration provenance.

The reference was checked against Oracle's Solaris 11.4 documentation and, for portability limitations, upstream illumos manual pages on December 27, 2026. No Solaris or illumos system was available for execution. All named teaching systems and the exercise below are fictional. This is not a recipe to boot, mount, import, repair, refresh or reconfigure evidence.

## 1. Keep five boundaries distinct

| Boundary | Question to answer before interpreting service evidence |
| --- | --- |
| Storage pool and datasets | Which logical data objects were acquired, and which devices supplied them? |
| Boot environment (BE) | Which operating-system root and nested datasets did a collected record come from? |
| Shared storage | Which datasets remain independent of the choice of BE? |
| Zone | Which execution context had the service or pathname in scope? |
| SMF state and repository | Does the record show an instance's status, running properties, an editing configuration or the contents of a log? |

A BE is a bootable instance of Solaris with its associated software. Oracle describes a root dataset and optionally nested datasets belonging to that BE. It distinguishes these from shared datasets outside the BE root, which remain accessible when the selected BE changes ([Oracle: About Boot Environments](https://docs.oracle.com/cd/E37838_01/html/E60980/aboutbes.html)).

Therefore, the label “pre-update snapshot” is not a host-wide historical fact. A replica of one BE might represent an older system configuration while the shared application data supplied with it represents a later observation. If no compatible historical record of that application dataset was collected, do not assume the files were preserved at the BE snapshot time.

## 2. Establish the operating context without changing it

In an actual investigation, stop if the source has not been lawfully acquired or an approved examiner plan does not already authorize the necessary live interaction. Read-only intent is not hardware write protection. Queries on a live machine can affect runtime state, caches, audit records and access metadata. The decision to preserve a running system, isolate it, or shut it down requires separate incident-specific planning. Treat remote storage, encrypted datasets, clustered systems and zones outside the authority boundary as unavailable.

For the intended lab, ask its operator to provide an isolated Solaris 11.4 VM with two synthetic BEs, a harmless prepared local service, optionally an already-running training zone and one independent local dataset. Do not attach original disks, expose the lab to production networks or copy real repositories into it. Use the output location designated by the lab operator rather than a path in an evidence filesystem.

In that prepared VM, record the observation context before querying individual services:

```sh
uname -a
date -u '+%Y-%m-%dT%H:%M:%SZ'
zonename
beadm list
beadm list -H
```

A UTC clock reading observed during collection is not an independent measurement of clock accuracy. Record the installed Solaris Support Repository Update (SRU) from a trusted version inventory; retain the tool versions and raw clock information. The date written by a vendor utility is not necessarily the same time zone as the shell's UTC observation.

Oracle's [zone-related information guide](https://docs.oracle.com/en/operating-systems/solaris/oracle-solaris/11.4/use-zones/displaying-zone-related-information.html) describes the current-zone name query. Oracle documents the meaning of the flags in [Listing Existing Boot Environments and Snapshots](https://docs.oracle.com/cd/E37838_01/html/E60980/list.html). Distinguish `N` (currently booted) from `R` (selected for next boot); `NR` combines them. The lack of an active flag identifies an inactive BE rather than an indication that it never ran. Keep the raw flag rather than flattening the data to a Boolean. A time or creation field in the inventory is not an execution history.

On Solaris 11.4, `beadm list -H` supplies semicolon-delimited records, with creation time represented as epoch seconds. Preserve the column definition and raw value alongside any normalized rendering. A non-global zone's associated parent identifier is not the same thing as an independently established whole-host identity.

## 3. Inventory what belongs to a BE and what does not

Assume the fictional lab has a BE named `lab-before`. These next commands only inspect already-existing objects:

```sh
beadm list -a lab-before
zfs list -t filesystem,volume -o name,type,mountpoint
zfs list -t snapshot -o name,creation
```

Oracle's BE reference documents the detailed `-a` view, including subordinate datasets and snapshots. Capture the BE's identifying fields, root dataset, nested datasets and each listed snapshot. The ZFS inventory is a separate perspective: it can identify other filesystems beyond the root dataset. It does not acquire their bytes. Record mountpoints and observed mount state independently, retaining inapplicable or unavailable values. Explicitly request snapshot objects rather than assuming the default filesystem listing represents them; see [Oracle's snapshot inventory reference](https://docs.oracle.com/en/operating-systems/solaris/oracle-solaris/11.4/manage-zfs/displaying-accessing-zfs-snapshots.html).

A useful collection planning matrix has two columns beyond the raw inventory: **independently acquired representation** and **relevant time boundary**. A snapshot name in an inventory is not the same as a verified acquired snapshot or replication stream.

| Fictional dataset | In-BE membership | Acquired object reported in a hypothetical manifest |
| --- | --- | --- |
| `rpool/ROOT/lab-before` | BE root | Historical root snapshot |
| `rpool/ROOT/lab-before/var` | BE-specific if confirmed by inventory | Not reported |
| `rpool/VARSHARE` | Outside BE root in this invented layout | Current logical export |
| `labpool/appdata` | Independent shared dataset | Not reported |

The names in this table are invented, not a default installation specification. A missing report for the nested `var` dataset is particularly important when evaluating a claim about historical repository or log files stored under `/var`. In a real system, map each actual artifact path to the acquired dataset and relevant observation time. Do not assume all of `/var`, or any subdirectory, is BE-specific.

Oracle notes that when zone BEs are cloned, their shared datasets are not cloned along with the zone root dataset ([Oracle: Zones and Shared Datasets](https://docs.oracle.com/cd/E37838_01/html/E60980/zonename.html)). This matters when a recovery copy appears to contain an older service definition but a newer application log or database.

## 4. Disambiguate zone identity

The global zone can hold evidence about more than one separate execution context. A service full name or a familiar local path does not by itself identify that context.

Only from the isolated lab's global zone, if the operator has explicitly authorized the synthetic zone inventory:

```sh
zoneadm list -cv
zoneadm list -cp
beadm list -z labzone
```

The first command gives a human-readable zone inventory; the second documents parsed fields, including zone UUID, without relying on a transient running ID. The third is a Solaris 11.4 query concerning the BEs associated with the named synthetic zone. Confirm `labzone` exists within the approved lab scope before querying it. Oracle's [zoneadm documentation](https://docs.oracle.com/en/operating-systems/solaris/oracle-solaris/11.4/use-zones/using-zoneadm-command.html), [zone UUID guide](https://docs.oracle.com/en/operating-systems/solaris/oracle-solaris/11.4/use-zones/zone-uuids.html), and [BE listing reference](https://docs.oracle.com/cd/E37838_01/html/E60980/list.html) distinguish these views.

Store the zone UUID where present, name, current state, path, brand, scope of the collecting host and BE association. Name and running zone ID alone are not durable identity keys. A zone can be renamed, and the same zone ID can refer to another running instance at a different time. A zone not currently running can still have relevant stored artifacts. Do not start it to fill the gap. Do not enter other zones merely because a query is possible.

A source-side service status listing and an offline filesystem export might be from different zones. Establish that they refer to the same zone and BE before comparing their contents. A zone list is metadata inventory, not proof that its persistent storage, application data or memory has been preserved.

## 5. Separate service status from service configuration

In the lab's already-running, in-scope execution context, query only a known harmless teaching service. The example FMRI (Fault Management Resource Identifier) must have been prepared by the lab operator; it is not a standard Solaris service. The supplied example property `config/interval` must exist in that teaching service and must not contain sensitive data.

```sh
svcs -l svc:/site/lab-counter:default
svcs -L svc:/site/lab-counter:default
svcprop -p config/interval svc:/site/lab-counter:default
svcprop -c -p config/interval svc:/site/lab-counter:default
```

These queries do not change service configuration. Scope narrowly rather than exporting all repository properties; configuration or log fields can contain secrets and sensitive information. Failure due to permission or an absent service is a finding to document—not a reason to broaden permissions or substitute a different identifier.

Oracle's [service listing guide](https://docs.oracle.com/cd/E37838_01/html/E60998/svclist.html) documents `svcs -l` details such as service state, dependencies and source/configuration paths. The state timestamp relates to entering the reported state; it is not a complete service lifecycle. An online state does not prove successful application transactions, service health from a user's perspective, or the absence of previous interruption.

Oracle's [configuration inspection guide](https://docs.oracle.com/cd/E37838_01/html/E60998/showcfg.html) explains why the two `svcprop` invocations may differ. With a full instance FMRI and a persistent property, the ordinary query expresses its effective running configuration; `-c` requests the composed editing view, including inherited properties. Do not confuse `-c` with uppercase `-C`, which reports directly associated properties in the editing view without inheriting service-parent properties. Use the same property and full instance identifier for any comparison. Preserve the individual observation times: these separate queries are not an atomic measurement of both views.

For this method, distinguish the SMF repository's effective values from an application's in-process behavior. The application may read additional configuration files, apply defaults, or have changed state after a query. Reviewing the running snapshot does not show that every application action used the value observed. Query times, process state, service/application logs and independent business-event evidence matter.

Do not refresh, enable, disable, restart, clear a maintenance state or restore a repository during examination to make the two views agree. Those actions can overwrite or change the difference the examiner needs to explain.

## 6. Preserve service logs together with their provenance

The path reported by `svcs -L` identifies the service's associated log file; preserve the path as a reference to the source. Oracle describes the SMF service log as a record of significant restarter activity and method output, including errors ([Oracle: Viewing Service Log Files](https://docs.oracle.com/cd/E37838_01/html/E60998/viewlog.html)). It is not a full application transaction ledger. A file path printed in a report is not itself a copy of the file.

For authorized analysis of a supplied artifact, retain independently verified copies of relevant SMF service logs and any related archived logs, the source path and zone/BE/dataset association, and the collection time and method. Obtain application logs or independent audit evidence separately when the question requires them. Record any repository snapshot, backup or manifest as a separate object with a documented time and method. A missing log may mean rotation, retention, unavailable scope or unavailable collection; it does not establish a deliberate deletion.

The [timestamp reference](/writing/normalize-timestamps-without-inventing-a-timeline/) illustrates normalization while retaining source values. Compare observations using explicit clock assumptions and treat timestamps as uncertain where those assumptions are not established. In particular, never splice a service list observed today with logs collected from a different BE yesterday and report the resulting sequence as a single observed history.

## 7. Work a bounded tabletop

Use the [blank Solaris evidence-scope worksheet](/assets/resources/solaris-be-zone-smf-scope.csv) to evaluate the following invented training question: did a change to a harmless counter's polling interval take effect before a fictional maintenance window?

The fictional supplied inventory reports:

- `lab-before` has the currently active flag while `lab-after` is selected for the next reboot.
- In the same approved zone and observation interval, the running repository value for the training property is reported as 10 and the editing view as 20.
- Only the earlier BE's root dataset snapshot has an independently recorded acquisition hash.
- The manifest lists a separate current shared-dataset export and does not report acquisition of the nested `var` dataset or service log.

The answer should identify at least three independent gaps. The next-boot BE does not establish execution during the maintenance window. The repository views disagree at observation time, but neither is direct proof of the value actually consumed by the application during the window. The root snapshot does not demonstrate that the nested dataset or relevant historical shared-data state was acquired.

A defensible statement from this tabletop is: “At the documented inventory time, the fictional reports distinguish a running property value from a later editing value. The supplied scope does not establish historical application behavior.” Do not turn either numeric value in this exercise into a real examination finding.

For each row in the worksheet, add a source artifact identifier, observation time, scope and verification reference; then classify whether the source is observed, reported, absent from the package, excluded or unknown. Retain the table as derived analysis with a trace to unmodified source records. Re-examine the narrative against a negative control: if the only available log came from another zone with the same FMRI, it could not corroborate this instance without additional evidence.

## 8. Apply the portability gate to illumos

Do not treat illumos as identical to a particular Oracle Solaris 11.4 SRU. Check the installed distribution, version, man pages and feature set. The upstream [illumos beadm(8)](https://illumos.org/man/8/beadm), [svcs(1)](https://illumos.org/man/1/svcs) and [svcprop(1)](https://illumos.org/man/1/svcprop) manuals support the broad inventory concepts, but option sets and interpretation can differ. For example, the upstream `beadm` documentation includes a temporary next-boot flag (`T`) not part of the Oracle listing summarized above. The upstream `svcprop` description also distinguishes nonpersistent property groups from persisted running-snapshot values.

The Oracle-specific zone-BE options in this article are not a compatibility promise for illumos. Do not reuse Solaris machine-output field assumptions when parsing an illumos distribution's saved inventory. Test the parser using known-answer artifacts produced by the exact target environment before applying it to supplied records, and record any unrecognized fields or version gaps instead of silently dropping them.

## Report only what the collected state supports

A final source manifest should record the exact platform release, collection authority, query logs and exit status, output hashes, observed time and time zone, BE and zone identifiers, dataset scopes, service FMRI, property query modes and the source for each derived statement. A protected working copy and approved storage plan remain necessary for forensic interpretation of actual datasets.

Useful findings here concern scope and provenance, not actor identity. A different boot choice, repository value, service state or missing logfile is a question for investigation. An apparent configuration discrepancy alone does not prove who made a change, whether an event was malicious or whether the same state existed before the observation. Escalate unresolved historical or acquisition questions to a qualified examiner; counsel should determine the appropriate legal scope and retention obligations.
