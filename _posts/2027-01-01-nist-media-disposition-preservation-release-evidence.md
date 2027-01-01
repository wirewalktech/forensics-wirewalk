---
title: 'Media disposition and preservation: review the authorization and validation
  record'
seo_title: 'NIST SP 800-88r2: Media Disposition and Preservation Release Evidence'
description: Separate preservation release, device inventory, sanitization verification
  and validation when reviewing authorized media lifecycle records.
slug: nist-media-disposition-preservation-release-evidence
permalink: /writing/nist-media-disposition-preservation-release-evidence/
date: '2027-01-01T16:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T16:08:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
doc_id: WW-F-A-0209
content_type: Technical Guides
format: Technical reference and review worksheet
topics:
- Evidence preservation
- Security engineering
- Privacy
- Evidence quality
- Backup and recovery
tools:
- NIST SP 800-88r2
- Media inventory worksheet
platforms:
- Cross-platform
artifact_types:
- Disposition authorization
- Asset inventory
- Verification receipt
- Validation decision
- Preservation hold record
filesystems: []
methods:
- Scope reconciliation
- Authorization review
- Independent acceptance
level: Intermediate
use_cases:
- Authorized media lifecycle review
- Preservation-aware records management
version_scope: NIST SP 800-88 Rev. 2, September 2025, official FAQ and release page
  reviewed January 1, 2027.
execution_status: Documentation-only fictional review exercise; no media sanitization,
  cryptographic erase, device access or production test.
prerequisites:
- Evidence preservation basics
- Authorized evidence question
- Fictional records or approved preserved materials
related:
- build-an-evidence-preservation-record
- ssd-nvme-deallocation-recovery-evidence-limits
- backup-restore-evidence-acceptance
- sha256-file-manifest-verification
content_sha256: 671461294ab63512d4b2fe503bd4a5f585b853edd76c89b3416919ee41ce5d7d
---

A retired storage-device inventory contains two kinds of risk. Sensitive data can remain on media that is no longer needed. A device that remains relevant to a preservation obligation can be changed or lost by premature disposition. A technically successful disposal process does not decide which media should have been disposed of, and a preservation record does not by itself prove that eventual disposition was effective.

This article provides a documentation review approach for authorized records and fictional classroom inventories. It is not a procedure for destroying media or information, modifying evidence or circumventing a hold. Do not perform any media-changing action in the exercise. Where litigation, investigation, regulation or other preservation requirements may apply, ask the responsible authority and counsel to resolve scope and authorization before disposition.

## 1. Use the current revision and separate the program from a procedure

[NIST SP 800-88 Revision 2][nist], finalized September 26, 2025, replaces the 2014 Revision 1. NIST's [release notice][release] describes the change in emphasis toward an organizational media sanitization program, alignment with other standards and evaluation of trust in vendors' implementation. Except for cryptographic erase guidance, it directs organizations toward applicable external or organizationally approved standards rather than supplying all tool implementation details itself.

The referenced [FAQ][faq] distinguishes the operational inspection of a result (verification) from the broader organizational decision accepting effectiveness against data sensitivity and residual risk (validation). This distinction matters to an evidence reviewer: a tool's success receipt is one input, not the final authorizing decision.

Record the cited revision and the actual version of the approved local standard. Avoid treating an old checklist derived from Revision 1 as a complete implementation of Revision 2. The applicable policy, supported device technology, sensitivity classification and responsible owners may differ. In a controlled evidence review, any operational documentation should be supplied by an authorized custodian; this reference does not direct execution of a sanitization technique.

## 2. Decide which record is being reviewed

Five record families provide different kinds of support:

| Record | What it describes | What it cannot establish alone |
| --- | --- | --- |
| Preservation scope and release decision | Items and information in the hold, authorized scope, responsible decision and conditions | Implementation at each asset or factual completeness of preservation |
| Asset/media inventory | Physical or logical component identities and relationships | Prior content or absence of additional copies |
| Approved disposition plan | Applicable authorization, method standard and roles | Successful implementation |
| Operational verification record | Observed outcomes or errors associated with a particular operation | Risk acceptance or authorization |
| Validation and custody record | Responsible review of evidence, residual risk, exceptions and final custody transfer | Independent proof that every claimed action occurred unless supported by underlying records |

Do not compress these into a single boolean "finished" on a spreadsheet. Maintain identity and time relationships between them. A server asset identifier may correspond to multiple storage devices; a replacement device may inherit a position label but not a prior serial number. A cloud volume identity is not a physical drive identity. Virtual disks, snapshots, remote replicas, removable media and separately managed keys may follow different lifecycles. Keep each boundary visible rather than multiplying a single receipt across unrelated objects.

## 3. Construct a reviewable inventory

Begin from the authorized asset and information scope. Prepare one row per relevant media component, with a stable internal identifier, device type, observed identity and source, relationship to a system, preservation status and planned handling. Record mismatches between inventory source, observed custody and receipt. Mark stale or unresolved records rather than silently choosing one identifier.

Never use this review as permission to inspect someone's disk, remove hardware, decrypt content, run device commands or change a system. Use already-authorized inventory and receipt records, or the synthetic tabletop below. If inspection of an actual asset is necessary, ask the accountable decision-maker to specify a safe and authorized method and qualified personnel.

For preservation purposes, connect an item to the record that established scope and the authorization for release, including dates, conditions and signoff. A general approval for a retiring server does not necessarily release every device or related backup. A missing hold record is an unknown, not a release decision. An expired retention value does not automatically supersede a matter-specific hold. Preserve any disagreement for counsel and the organizational evidence owner.

## 4. Assess verification separately from validation

A review of documented verification should identify what the receipt actually observed, what it did not observe, whether it belongs to the intended component and whether errors or anomalies were retained. The receipt should be locatable and preserved, with its issuing system and version identified where relevant. A generic completion line without identity is weaker than an identity-bound receipt accompanied by its relevant diagnostics, but even a detailed receipt is not a legal or organizational approval.

Validation may use a verification record, media characteristics, data classification, approved methods and identified exceptions. The approving organization must decide whether its requirements have been met and document that determination. Record who or what role reviewed it, which source records were used, and what uncertainties or deviations remain. No one should infer successful validation from an unchecked status field or from a summary prepared before the verification event.

If preservation release is unresolved, do not characterize the media as cleared for disposition. If the inventory and operation receipt refer to different serials, classify the receipt as unmatched pending review. If the verification result contains errors, preserve them rather than normalizing status to complete. If a validation decision is missing, label it missing. These are factual record-quality findings, not an instruction about a specific organization's disposition policy.

## 5. Fictional record reconciliation

The following records are invented for the tabletop and do not depict any real device, investigation or completed sanitization.

| Asset component | Preservation record | Verification receipt | Validation record | Technical review |
| --- | --- | --- | --- | --- |
| Component X-01 | Authorized release, identity matches | X-01, receipt reporting completed without errors | Reviewer record refers to X-01 and receipt | Record chain present; underlying assertions not independently witnessed |
| Component X-02 | Release not documented | X-02, success reported | No record | Missing authorization and validation evidence |
| Component X-03 | Release documented | Receipt refers to X-04 | Reviewer record refers to X-03 | Unreconciled receipt identity |
| Component X-05 | Hold still marked active | No receipt | No record | Unresolved preservation status; refer to responsible authority |
| Component X-06 | Release documented | X-06, reports an anomaly | Approval record does not mention anomaly | Exception disposition not established |

The exercise does not synthesize a claim of actual media treatment. Ask a reviewer to produce one row for each object with links to fictional source records, distinct scope and receipt statuses, an open issues list and recommended questions for the appropriate owners. Do not calculate an overall success percentage by counting every row with a completion field; the denominators for release, verification, validation and exceptions are different. In the toy table, only X-01 has a complete *documented* chain as presented. That still says nothing about the effectiveness of a particular technique.

## 6. Preserve the review itself

A lifecycle audit can be reproduced only when its own records are stable. Capture the version of the inventory and each input document, the selection criteria and the transformations used to produce the derived matrix. If using a digest manifest, independently verify the referenced bytes and explain that integrity does not prove truthful contents. Retain mismatched identities and failed checks with their original values.

An acceptance decision should not silently substitute a later inventory for the one used at the time of review. If a subsequent receipt resolves a mismatch, issue a revision with the new evidence, prior limitation and decision date. Keep sensitive details within approved handling and access boundaries; a public training worksheet needs only fictional identifiers. The final handoff should describe the number and scope of records reviewed, what was actually verified from them, unresolved exceptions, and what was not examined or tested.

The central methodological point is that protection of confidentiality and preservation of potential evidence both require governance, identity, and scope. A reliable review retains the supporting record for each decision rather than equating different authority and evidence layers.

## Sources

- [NIST SP 800-88 Rev. 2, final publication][nist].
- [NIST September 26, 2025 release notice][release].
- [NIST SP 800-88r2 FAQ][faq]; official explanation of verification and validation, linked from the publication's July 17, 2026 planning note.

[nist]: https://csrc.nist.gov/pubs/sp/800/88/r2/final
[release]: https://csrc.nist.gov/news/2025/guidelines-for-media-sanitization-rev-2
[faq]: https://csrc.nist.gov/files/pubs/sp/800/88/r2/final/docs/sp800-88r2-faq.pdf
