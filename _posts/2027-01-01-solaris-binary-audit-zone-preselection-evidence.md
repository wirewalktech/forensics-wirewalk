---
title: 'Oracle Solaris binary audit evidence: reconcile preselection, zone scope and
  retained audit tokens'
seo_title: 'Solaris 11.4 Audit Trail Forensics: Zone Scope and Binary Records'
description: Qualify supplied Solaris binary audit files using event selection, zone
  configuration, destination and token semantics; distinguish missing records from
  absent activity.
slug: solaris-binary-audit-zone-preselection-evidence
permalink: /writing/solaris-binary-audit-zone-preselection-evidence/
date: '2027-01-01T10:15:37-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T10:15:37-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Unix artifacts
- Logging and monitoring
- Evidence quality
- Enterprise security
tools:
- Solaris auditing
- auditreduce
- praudit
- Evidence worksheet
platforms:
- Oracle Solaris
- Unix
artifact_types:
- Binary audit file
- Audit tokens
- Audit policy
- Zone records
- Audit export
filesystems: []
methods:
- Coverage assessment
- Source reconciliation
- Configuration comparison
level: Advanced
use_cases:
- Legacy enterprise evidence review
- Incident response
- Report reproducibility
version_scope: Oracle Managing Auditing in Oracle Solaris 11.4, November 2020 edition,
  reviewed January 1, 2027. Verify actual Solaris release/SRU, event mappings, zone
  model and tool compatibility.
execution_status: Documentation-reviewed method and invented tabletop; no Solaris
  host, audit file, native utility or enterprise system accessed or tested.
prerequisites:
- Unix account and process concepts
- Solaris zone basics
- Log evidence preservation and integrity
related:
- solaris-zfs-boot-environments-smf-evidence
- linux-audit-event-assembly-and-loss-evidence
- aix-error-log-errpt-evidence-retention
- forensic-finding-reproduction-record
doc_id: WW-F-A-0126
content_sha256: b71045bde270467c23b9a2719cb3cb6ef3f303d075fbe32b167fbfa0dc018792
---

An audit archive from a Solaris enterprise system can preserve a different set of observations than application logs, shell history or filesystem metadata. Its usefulness lies in the structured event records the system was configured to produce, not in a claim that every action on every zone was recorded. Before reviewing a binary trail, establish which classes applied, which service owned the relevant queue, what destinations were retained, and how selected records became the text being reviewed.

This educational method is for already acquired authorized audit packages, existing configuration records, and invented classroom records. Do not change audit settings, enable or disable service components, repair an audit file, collect remote records, or exercise privileges on the original machine to apply this guidance. Protect audit material as sensitive; subject identifiers, operational paths and activity summaries can disclose confidential business information. Analyze verified offline copies in an appropriately restricted environment.

## 1. Keep selection stages separate

Oracle's [Solaris 11.4 audit concepts][concepts] explains a model in which events are grouped by audit class. The first selection is the configuration that determines whether certain events are put into the audit queue. A later selection operates on records that have already been retained. The class mapping itself can be configured.

This creates a critical distinction between three datasets:

| Stage | Evidence required | Limit of interpretation |
|---|---|---|
| Potential events | Applicable event definitions and class mappings | Which records the producer might support |
| Retained audit records | Historic effective selection, policy, destination and received binary files | Which records actually survive in the supplied material |
| Review subset | Post-selection parameters, tool version, output file and errors | Which retained records entered the reported analysis |

A request for records of a particular action must be translated into a valid event/class question using the applicable release and preserved class mapping. Do not assume a class label on one enterprise host has the same membership as that label on another. If only the present-day mapping exists, describe it as a present-day observation, not as authenticated historical configuration.

System defaults are not necessarily the whole effective selection. The Oracle guide describes user- and role-associated preselection information. Determine whether the supplied materials establish the relevant configuration at the audited time. A general configuration screenshot, an incomplete copy of policy settings, or a current listing may be insufficient. Record uncertain classes as unknown rather than asserting full coverage.

## 2. Reconstruct the zone and destination boundary

[Oracle's zone auditing reference][zones] distinguishes shared auditing controlled in the global zone from per-zone auditing, in which separate zone services can have their own queues and configuration. The applicable audit ownership determines which file sets are needed for the scope of review. If the source packet contains one trail from the global zone, this does not establish that every relevant non-global zone is represented.

Construct a scope table before reviewing any output:

| Scope field | Where to establish it from supplied records |
|---|---|
| Installed Solaris release and update level | Package or build receipt |
| Host and zone identity for the affected workload | Authoritative inventory and contemporaneous system records |
| Zone audit ownership at the relevant time | Historic policy/configuration record |
| Effective mapping and event selection | Preserved matching mapping and applicable account/profile settings |
| Binary or other audit destinations | Historic destination configuration and archive receipts |
| Coverage and interruptions | File inventory, record boundaries, diagnostics and missing intervals |

Do not infer zone identity solely from matching process or user numbers. They are scoped identifiers and may be ambiguous across the collected environments. A zone-name token, if present and supported by the preserved policy, can help assign an observation; if absent, the reader must retain the ambiguity rather than invent a zone label.

Oracle also describes distinct destinations: binary files, remote delivery and selected messages directed to syslog. An exported syslog representation need not retain the same token fields and content as a binary record. If both are supplied, retain them as different artifacts and compare only compatible fields rather than treating them as interchangeable copies.

## 3. Preserve the original file boundaries and any interruption markers

Inventory each binary file and its containing source package; record its digest, stored filename, observed byte length and any documented transfer or rotation receipt. Oracle's [non-terminated file guidance][unfinished] notes that a file can retain the open-ended naming marker after an interruption even if the audit service is no longer writing to it. Thus an apparent active-file marker is not sufficient to prove that a file was open when collected.

Preserve the exact names and bytes of these files. Do not normalize, repair, rename, concatenate or delete the originals. A repaired or merged derivative may make administrative analysis easier, but it must not replace the evidentiary source.

Separate filename interval metadata from the timestamps of parsed records and from receipt times. A file's apparent boundaries are a useful lead, not a completeness proof. The final record could be incomplete, the prior file might be missing, or the filename could describe a different interval than the events retained inside. Record any unsupported parsing condition and don't silently skip it.

Compare the observed intervals with available historical records about log rotation, interruption, delivery and configured destination. A gap can indicate a collection issue or an actual source-coverage gap. Neither can be resolved by ordering filenames alone.

## 4. Review token structure before interpreting an output line

Oracle's [audit concepts][concepts] describes structured binary records comprising event-specific tokens. Its [audit service tool reference][tools] distinguishes the record-selection and display steps; [Displaying Audit Trail Data][display] documents the text and structured rendering choices. The native binary material is the source retained for review; a selected textual rendering is a derivative.

If an authorized examiner has the matching offline Solaris utilities and a verified disposable copy, the documented raw numeric/token rendering for a single supplied binary file is (see [praudit(8)][praudit]):

```sh
praudit -r ./authorized-copy.audit
```

This command is documentation-reviewed only; it was not executed for this article, and no output is presented. Run it only in an isolated appropriate analysis environment and with a correctly identified authorized file. Retain exact command, utility release, any errors, output format and input digest. Do not treat the command's exit status as proof that every source record was decoded.

When interpreting a structured record, identify its event class/ID, header time and source, subject attributes, relevant object/context tokens where present, and result token. Some tokens may depend on the event definition and policy. If several records associate the same login identity with different effective account contexts, do not flatten them into a single undifferentiated "user." Record the exact fields, semantics and uncertainties in the applicable event definition.

A successful outcome token reports the result of that audited event as encoded by its producer. It does not prove that a business transaction completed, a remote action succeeded, or a particular natural person operated the account. Correlate independent system and application observations as required for the finding.

## 5. Invented tabletop: three competing scope interpretations

Assume a fictional organization receives a binary audit file B1, a global-zone policy record P1 of uncertain date, a post-selected output T1 and an incident note I1. These are invented classroom inputs, not outputs from a Solaris system.

| Input | Observed classroom fact | Qualified decision |
|---|---|---|
| B1 | Filename includes an open-ended marker; no end-of-collection receipt | Cannot establish that the file was still active; preserve original name and review available record boundaries |
| P1 | Global-zone configuration reported, with no proof of its effective date relative to the event | Candidate reference only; per-zone selection and destination remain unknown |
| T1 | Login-class selection yields one retained event | A record in that subset is represented; other event classes were not reviewed |
| I1 | Note identifies application service in a non-global zone at a disputed time | Determine whether the relevant zone trail was actually retained |

One analyst argues that T1's absence of the disputed file operation proves it did not occur. That interpretation ignores the preselection boundary, the unknown zone owner, and the fact that T1 is a selected login subset. Another analyst interprets a non-terminated filename as proof of current logging, even though the name can survive a closure abnormality. Neither claim meets the evidence gate.

The classroom answer is a four-row uncertainty register: missing authoritative historic policy, missing zone ownership evidence, missing relevant event class coverage, and unresolved interruption/end conditions. The next step would be lawful review of already retained matching records under the appropriate authority; absent those records, conclusions remain bounded. No production setting or audit trail needs to be changed.

## 6. Record a defensible limited conclusion

The finding should name the file IDs and original hashes, platform and zone scope, applicable event mappings where verified, parsed record pointers, selection parameters, tool version and format, and any unresolved destination, coverage or timing gap. Distinguish a positive observation from a bounded negative search result. State which records were not selected or could not be read before characterizing any activity.

Oracle Solaris audit records are valuable when the chain from historic configuration to retained record to interpreted token is established. A readable export does not fill holes in that chain. This reference is documentation-reviewed only; no Solaris native binary file or tool was exercised and no actual audit configuration or completeness result is claimed.

## Primary references

Reviewed January 1, 2027. These references concern the November 2020 edition of the Solaris 11.4 auditing guide; use documentation matching the actual release/update and evidence package.

- [Oracle, Audit Terminology and Concepts][concepts] — classes, record construction, selection and destinations.
- [Oracle, Auditing and Oracle Solaris Zones][zones] — shared and separate zone audit services.
- [Oracle, Cleaning Up Non-Terminated Audit Files][unfinished] — interpretation of interrupted audit file naming.
- [Oracle, Audit Service Man Pages][tools] — roles of review utilities.
- [Oracle, Displaying Audit Trail Data][display] — supported native display and selection modes.

[concepts]: https://docs.oracle.com/cd/E37838_01/html/E61027/auditov-6.html
[zones]: https://docs.oracle.com/cd/E37838_01/html/E61027/auditref-28.html
[unfinished]: https://docs.oracle.com/cd/E37838_01/html/E61027/audittask-cleannonterminated.html
[tools]: https://docs.oracle.com/cd/E37838_01/html/E61027/auditref-36.html
[display]: https://docs.oracle.com/cd/E37838_01/html/E61027/audittask-21.html
[praudit]: https://docs.oracle.com/cd/E88353_01/html/E72487/praudit-8.html
