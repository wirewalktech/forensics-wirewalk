---
title: 'Federal Rule 37(e): document potential ESI loss and evaluate replacement scope'
seo_title: 'Rule 37(e) ESI Loss: Technical Preservation and Replacement Record'
description: Build a neutral technical record of missing electronically stored information,
  preservation measures, alternative sources and limitations for counsel-led review.
slug: federal-rule-37e-esi-loss-replacement-evidence
permalink: /writing/federal-rule-37e-esi-loss-replacement-evidence/
date: '2027-01-01T16:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T16:08:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
doc_id: WW-F-A-0208
content_type: Research & Evidence Methods
format: Technical reference and tabletop worksheet
topics:
- Legal and ethical evidence
- Evidence preservation
- Evidence quality
- Backup and recovery
tools:
- FRCP Rule 37(e)
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Retention record
- Legal hold implementation record
- Source inventory
- Recovery validation record
- Replacement comparison
filesystems: []
methods:
- Preservation scope review
- Alternative source reconciliation
- Neutral chronology
level: Intermediate
use_cases:
- Counsel-directed preservation assessment
- Independent recovery-scope review
version_scope: 'U.S. federal civil procedure: Rule 37(e), text in December 1, 2025
  rules pamphlet; U.S. Courts current rules page consulted January 1, 2027 confirms
  no civil rule amendment in 2026.'
execution_status: Documentation-reviewed, fictional tabletop only; no real legal matter,
  recovery attempt or opinion on spoliation.
prerequisites:
- Evidence preservation basics
- Authorized evidence question
- Fictional records or approved preserved materials
related:
- federal-rule-902-electronic-authentication-evidence
- build-an-evidence-preservation-record
- backup-restore-evidence-acceptance
- forensic-finding-reproduction-record
content_sha256: b6175c4a95fba76903119f5536f2f79f4b2c07fccf60fe728c515fa1afd7e231
---

A missing electronic message, an absent audit record and an unavailable backup are different observations. An examiner may be asked to determine whether potentially relevant electronically stored information (ESI) is missing and whether another preserved source can supply the same information. That assignment is narrower than deciding whether a party had a duty, acted reasonably, caused a legal prejudice or intended a deprivation.

This reference concerns United States district court civil proceedings. It is not advice about what to preserve, whether a particular rule applies, or sanctions. Counsel determines the legal scope and forum-specific obligations. The court makes legal findings. The technical examiner documents what can be observed, how it was tested and why gaps remain.

## 1. Read the rule as distinct factual questions

The [U.S. Courts current Federal Rules of Civil Procedure page][current] identifies the rules governing U.S. district court civil matters, and states that civil rules were not amended in 2026. The [official 2025 pamphlet, Rule 37(e)][rule] sets out a sequence of conditions for the court: ESI that ought to have been preserved for litigation, loss attributable to failure to take reasonable preservation steps, and inability to restore or obtain a replacement through further discovery. The rule distinguishes a prejudice-based remedy limited to addressing that prejudice from specified more serious measures available only upon a finding of intent to deprive.

Those are legal conditions, not labels an automated tool can produce. A log parser can describe an observed gap. A backup test can report whether identified content was restored within tested scope. Neither can decide reasonableness or intent. Counsel may need documentation beyond computer artifacts, including correspondence and witnesses, and may assess different legal requirements in other proceedings.

| Counsel's question | Technical evidence to preserve for review | Do not conclude from that item alone |
| --- | --- | --- |
| What information was in scope? | Counsel-approved source and information categories; system boundaries and time interval | That every available device was authorized for collection |
| Was information previously present? | Contemporaneous inventory, authenticated exports, transaction history and retention receipts | That a later empty result proves prior deletion |
| What preservation measures were implemented? | Configuration state, effective dates, acknowledgment, collection and change records | Legal adequacy or fault |
| Is the information currently missing? | Query scope, coverage, parser errors, unavailable source identification | Universal absence outside the observed source |
| Can another source recover or replace it? | Candidate comparison at relevant record and field level; restoration tests | Legal equivalence or admissibility |

## 2. Define the information rather than the file name

A discussion about a missing `mail-export.pst` may concern the file as an object, a set of messages, individual attachment bytes, timestamps, participants, mailbox folders or event history. Specify the information units with counsel, distinguish units that can be linked by defensible identifiers from units that cannot, and document uncertainty. A readable PDF printout of an email may preserve visible body text while omitting routing headers, MIME structure, attachment bytes and mailbox properties; it is not automatically a replacement for everything the PST carried.

An inventory entry is a statement about an observed collection. Retain the manifest, collection parameters and relevant source state rather than copying only the investigator's conclusion. Define the time basis including the source's clock and offset, whether start and end boundaries are inclusive, and any retention differences across platforms. Record the exact product and export versions, permission scope and failure messages. An export performed today cannot automatically establish what a source retained before its retention configuration changed.

## 3. Preserve a neutral event chronology

Create a chronology with at least five columns: timestamp as recorded, source and record locator, observation, confidence or gap, and alternative explanation. Separate system events from reported events and from subsequent interpretation. For instance, a documented policy configuration change is not evidence that its scheduled cleanup actually ran. A job completion receipt may be limited to one dataset. A receipt from a third-party service may summarize several operations without retaining individual record outcomes.

Record explicit unknowns: when the original export was created, whether a hold was applied to every intended mailbox or workload, whether the requested date interval survived retention, or whether the export identity can be linked to the original. Do not fill gaps by choosing the nearest timestamp. When a new source contradicts an earlier statement, preserve the earlier record and identify the contradiction rather than erasing it from the chronology.

Preservation of current evidence takes priority over speculative reconstruction. Do not run cleanup, change retention, restore onto an original, or attempt an invasive acquisition simply to answer a question. Escalate to counsel and the authorized system owner for preservation and collection direction. A qualified examiner can design read-only verification or an isolated restoration where appropriate and authorized.

## 4. Test replacement by field-level coverage

A test of restoration is an operation on an authorized separate environment, not a legal conclusion. Record reference identities independently of the candidate replacement; a successful job message is not an independent reference. Document the candidate's origin, preservation, digest and retrieval process. Compare content at the information grain of the question before aggregating counts. A digest match can support byte identity for two objects, but a difference may come from format conversion rather than different message meaning. A matching message ID alone may leave body, attachment or delivery history unresolved.

Use a matrix such as the following on the actual authorized scope. In each cell indicate exact match, semantically comparable with disclosed transformation, missing, contradictory, or untested. Retain source locators for both sides, and record the comparison procedure.

| Information unit | Original reference | Candidate source | Observed coverage |
| --- | --- | --- | --- |
| Visible message text | Earlier preserved transcript | Archived recipient copy | Compare content and encoding; do not assume equivalence |
| Attached object bytes | Earlier attachment manifest | Recipient attachment | Compare digest and verified object membership |
| Mailbox folder placement | Earlier mailbox inventory | Recipient copy | Different mailbox context; not established |
| Delivery or access history | Earlier workload audit record | Mailbox message | Distinct artifact; not established by message alone |

If the original reference was never captured or no trustworthy inventory exists, classify comparison as limited. A replacement candidate may still be useful but the missing denominator should remain explicit. A recovered file that opens successfully establishes neither completeness nor the historical application state. Alternative sources may introduce duplicate records, privacy restrictions and other custodians; obtain counsel-led authorization before collecting them.

## 5. Fictional tabletop: isolate the evidence questions

Assume an invented organization has a preservation inventory for three project messages M1–M3. An archived recipient copy reproduces visible text for M1 and M2 and includes M2's attachment. M3 does not appear. The inventory recorded only message IDs and attachment digest for M2; there is no archived original for M1/M3 bodies, no mailbox folder metadata, and no log of individual accesses. A separate job report states the backup completed, but its dataset list excludes the mailbox.

An independent reader should identify these conclusions:

- M1 and M2 recipient records are candidate replacements for some information. Visibility in the candidate does not establish that their text is an exact match to an unpreserved original.
- If the recorded M2 attachment digest and candidate's calculated digest match, byte identity relative to that recorded digest is supported; authenticity and complete context are separate issues.
- M3 is absent in the tested archive, not demonstrated irrecoverable across all possible sources.
- The backup receipt does not establish mailbox restoration because the job covered a different dataset.
- Folder and access data remain untested or missing. Whether they matter legally is outside the technical worksheet.

These are hypothetical conditions, not measured results or case facts. A trainee can fill the matrix on paper using these invented inputs; a second trainee should be able to distinguish restoration claims from replacement hypotheses without knowing the intended legal position.

## 6. A reviewable handoff

Deliver the scope instruction and source inventory, acquisition and access limitations, chronology with original timestamp locators, preservation records, alternative-source coverage matrix, recorded tests and exceptions, and a separate limitations section. Identify the next questions and prospective tests without instructing unauthorized collection. A correction should identify the earlier finding and what new evidence changed it, from the actual preserved record.

A well-qualified technical conclusion might say that an identified record was not present in a particular preserved export, that an authorized alternate source contained some matching identifiers, and that specified fields could not be compared because the original inventory lacked them. This is more informative than labeling all information "lost" or "recovered." The legal assessment belongs with counsel and the court.

## Sources and further reading

- [U.S. Courts: current Federal Rules of Civil Procedure][current] (status checked January 1, 2027).
- [U.S. Courts: Federal Rules of Civil Procedure, December 1, 2025, Rule 37(e)][rule] (rule text; current page confirms no 2026 amendments).
- [Preservation record](/writing/build-an-evidence-preservation-record/), [restoration acceptance](/writing/backup-restore-evidence-acceptance/) and [counsel resources](/writing/counsel/).

[current]: https://www.uscourts.gov/forms-rules/current-rules-practice-procedure/federal-rules-civil-procedure
[rule]: https://www.uscourts.gov/sites/default/files/document/federal-rules-of-civil-procedure.pdf#page=83
