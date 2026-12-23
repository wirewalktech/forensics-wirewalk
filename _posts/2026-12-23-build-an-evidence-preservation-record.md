---
title: Build an evidence preservation record before choosing a tool
description: A practical preservation worksheet for defining authority, source boundaries, time, transformations, custody and unanswered questions before a forensic collection.
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2026-12-23T16:23:30-05:00'
issued: '2026-12-23'
revised: '2026-12-23'
version: '1.0'
content_type: Resource Checklists
format: Method and checklist
topics:
- Evidence preservation
- Evidence quality
- Documentation
tools:
- CSV editor
platforms:
- Cross-platform
artifact_types:
- Preservation record
- Custody record
filesystems: []
methods:
- Scope definition
- Provenance documentation
use_cases:
- Preservation planning
- Independent review
level: Beginner
prerequisites:
- Basic file handling
- An approved training question
version_scope: Platform-neutral documentation method; NIST SP 800-86 (2006) background and SP 800-61 Rev. 3 (April 2025).
execution_status: Source-reviewed methodology and blank worksheet; no device acquisition or case examination performed.
slug: build-an-evidence-preservation-record
permalink: /writing/build-an-evidence-preservation-record/
doc_id: WW-F-A-0001
related:
- preserve-windows-event-logs
- apfs-snapshots-time-machine-evidence-limits
- normalize-timestamps-without-inventing-a-timeline
figure: /assets/publication/build-an-evidence-preservation-record.svg
figure_alt: 'Four separate records: source, preservation, derivative and interpretation.'
figure_caption: Original workflow diagram. The four records are a documentation recommendation, not a prescribed legal form.
content_sha256: 94a2675520362a43fcaf06bd248fa28d997421590db6643aa648915edb7ac33b
last_modified_at: '2026-12-23T16:23:30-05:00'
---

A file can be copied perfectly and still answer the wrong question. An export can be readable while omitting the relevant dates. A report can identify an account without identifying the person who used it. The first useful deliverable in a preservation exercise is therefore a record of what is authorized, what must be explained, and what the available sources can support.

This guide provides a blank, reusable documentation method for an approved training exercise or an authorized preservation plan. It is not an incident-specific collection instruction. In an active incident, use the organization's response authority and qualified examiners to decide actions; use the site's [emergency guidance](/emergency/) when immediate help is needed. Do not send case material through the publication.

The starting point is NIST's distinction between collection, examination, analysis and reporting in [SP 800-86, section 3](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-86.pdf). That publication dates to 2006 and is used here for methodology, not current platform commands. NIST's [SP 800-61 Revision 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final), finalized in April 2025, places incident response within broader cybersecurity risk management. Neither source turns a generic checklist into authority to collect a particular person's data.

## Start with a question that can be tested

Write the decision the evidence is meant to inform. “Collect everything” is not a useful first question. A bounded training question might be: *Which records are present in the supplied synthetic log, and what do their timestamps mean?* That question identifies a source and permits an honest answer even when some records cannot be interpreted.

Next, separate the question from a preferred conclusion. A request to establish that a named person deleted a file contains assumptions about identity, action and intent. Break those into propositions that can be evaluated independently. The device might record a deletion-related event; connecting that event to a person or a reason requires additional evidence. Keep these distinctions visible in the eventual report.

Record the required output as well. A preservation inventory, a verified copy, a timeline and an opinion are different deliverables. A verified copy can be complete within its declared byte scope while the investigation remains incomplete. A report should make that distinction understandable to a reader who never operated the tool.

## Record authority and boundaries as concrete fields

The worksheet below is an editorial recommendation. It does not prescribe a legal form, determine a jurisdiction's requirements, or change Wirewalk's engagement terms. Counsel should resolve legal authority, privilege, preservation obligations and disclosure restrictions for a real matter.

| Field | Useful entry | What a blank means |
|---|---|---|
| Exercise or matter reference | A unique internal identifier | The package cannot be reliably associated with its instruction |
| Authorizing person and record | Who approved which activity, and where the approval is retained | Access capability has not been shown to be permission |
| Sources in scope | Identified device, volume, account export or supplied file | The collector may select a different population than intended |
| Time and content boundaries | Relevant interval, channels, folders or query criteria | An apparently successful export may omit or exceed scope |
| Permitted actions | Inventory, approved export, analysis of working copies | The reader cannot tell which changes were authorized |
| Stop conditions | Unclear scope, access restriction, missing source, unsupported format | The operator lacks a defined escalation point |

Use “unknown” or “not yet verified” instead of silently filling a gap. For an exercise, use synthetic identifiers and do not copy real names or host details into a public worksheet. For a real matter, store completed records only through its approved confidential process.

## Describe the source at the level the method actually reaches

A physical device, a filesystem volume, a snapshot, an application export and a query result are different scopes. Give each an identifier and describe the relationship to its parent. A mailbox export may exclude objects outside the selection. A log export may contain only retained records. A snapshot may belong to one volume. The relevant tool documentation determines the particular limits; the [Windows EVTX guide](/writing/preserve-windows-event-logs/) and [APFS reference](/writing/apfs-snapshots-time-machine-evidence-limits/) show why those distinctions matter.

In the record, separate what the interface called the object from what you independently established. A friendly filename or volume label is helpful for navigation. It is not a substitute for the source identifier, acquisition method, date range and exclusions. Record both when available.

Also distinguish *not observed* from *not present*. If a tool does not support a format, it has not established that the source lacks relevant content. If only a selected export was supplied, the examiner's conclusions should remain within that supplied population unless another source is obtained under appropriate authority.

## Keep the operation history with the preserved object

For every collection or transformation, record its input, output, operator, tool version, settings, start and end observations, error conditions and verification. Preserve the original command or GUI selection description. Include whether the operation was run on a live system, a mounted source or an existing copy. Describing a command as read-only is not a claim that the surrounding running system made no changes.

NIST SP 800-86's collection and reporting discussion emphasizes documenting the handling and the process used. The following four-record model is our practical implementation of that principle, rather than a mandatory NIST form:

1. **Source record:** identity, ownership/authority reference, scope and observed state.
2. **Preservation record:** acquired object, collection method, selection and verification.
3. **Derivative record:** input reference and the parsing, filtering, normalization or redaction applied.
4. **Interpretation record:** supported observations, reasoning, alternatives and unresolved questions.

Do not overwrite the preservation record when a derivative is improved. An updated parser output should identify its predecessor and explain why the result changed. This makes a correction reviewable without asking someone to trust an undocumented replacement.

## Use integrity checks for the question they answer

An integrity digest is useful for comparing recorded bytes before and after a copy or transfer. Record the algorithm, precise file or byte scope, size, digest, tool version and verification result. A matching digest supports the stated comparison. It does not determine whether the original source was truthful, whether a selection was complete, or who performed the underlying activity.

This distinction is especially useful when a recipient asks whether two packages are “the same.” Identical files may arrive in different archive containers; different containers may include the same primary export plus different reports. Identify the object being compared and preserve the manifest. Avoid replacing a failed comparison with an explanation that was never tested.

If a mismatch occurs, stop the handoff and retain both observations. Check the declared scope, actual paths, tool errors and transfer record through the authorized process. Do not silently recalculate the baseline and call the replacement a successful original verification.

## Keep time observations separate from clock corrections

Record both the raw timestamp and its meaning: an event's recorded time, a file metadata time, an export start time and the time of an examiner's observation are not interchangeable. Include timezone/offset information and the source of any clock-accuracy assessment. A current synchronized clock does not establish that the clock was accurate during a past event.

A defensible timeline can contain uncertainty. Keep equal-time events as a tie when their order is not established. Retain records with missing offsets or unsupported precision outside the normalized ordering until there is an explicit interpretation basis. The [timestamp lab](/writing/normalize-timestamps-without-inventing-a-timeline/) supplies synthetic data and executed results for these cases.

A clock correction applied in a derived timeline should be a separate, documented transformation with a stated basis and uncertainty. Preserve the original value. An apparently tidy timeline becomes less useful if it hides the assumptions that made it tidy.

## Make custody a sequence of accountable transfers

A custody entry should identify the object transferred, the sender and recipient, the transfer time and method, the purpose, and verification at receipt where applicable. It should also identify the storage or handling record without publishing sensitive locations. Include failed or incomplete transfers; they are part of the history.

This is a documentation recommendation, not a guarantee of admissibility or a substitute for the receiving organization's procedure. A technically readable export with a missing acquisition history can still be useful, but its provenance limitation belongs in the report. Do not invent a continuous custody history from the fact that a file exists now.

## Use a small acceptance review before handoff

Download the [blank preservation worksheet](/assets/resources/preservation-record.csv). It is a CSV table of fields, explanations and empty values, with no real evidence or client facts. Keep the downloaded blank as a template and complete a separate copy under the exercise owner's instructions.

Ask another reviewer to answer these questions using the package alone:

- What question was authorized, and what sources and dates were covered?
- Which object is preserved, and which files are derivatives?
- Can the reviewer identify the method, tool version, selection and errors?
- Is each integrity comparison attached to an unambiguous object?
- Are timestamp meanings and uncertainty visible?
- Does the transfer history explain the current holder and verification?
- Does the report separate observations, interpretations and unanswered questions?

If the reviewer cannot answer, improve the record or label the gap. Do not promise to collect more than the authorization permits. The stopping point is a package another person can understand and challenge, with omissions and uncertainty still visible.

### Sources and validation

Source review: December 23, 2026. The worksheet and workflow organization are original editorial recommendations. No device acquisition, case examination, legal determination or product benchmark was performed for this article. NIST SP 800-86 is historical methodological background; platform-specific behavior must be checked against current product documentation and the actual source state.
