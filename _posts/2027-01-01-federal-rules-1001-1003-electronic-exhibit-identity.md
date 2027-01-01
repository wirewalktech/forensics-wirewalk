---
title: "Federal Rules 1001–1003: distinguish electronic exhibit content from forensic byte identity"
seo_title: "Federal Evidence Rules 1001–1003: Electronic Exhibit Identity"
description: "A federal evidence education worksheet for comparing electronic originals, duplicates and rendered outputs without assuming data integrity establishes admissibility."
slug: federal-rules-1001-1003-electronic-exhibit-identity
permalink: /writing/federal-rules-1001-1003-electronic-exhibit-identity/
date: '2027-01-01T17:08:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T17:08:00-05:00'
version: '1.0'
doc_id: WW-F-A-0226
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Methodology
topics: [Legal and ethical evidence, eDiscovery, Evidence quality, Reporting]
tools: [Federal Rules of Evidence, SHA-256]
platforms: [Cross-platform]
artifact_types: [Preservation record, Electronic exhibit, Rendered output, Duplicate]
filesystems: []
methods: [Representation comparison, Documented transformation, Counsel review worksheet]
level: Intermediate
use_cases: [Counsel education, Examiner report review, Electronic evidence reproduction]
version_scope: "US federal Rules of Evidence 1001–1003, 2025 official pamphlet; checked against US Courts December 1, 2026 amendment notice (Rule 801 only), January 1, 2027."
execution_status: "Documentary review and fictional worksheet only. No litigation, judicial outcome, technical experiment, or legal opinion."
prerequisites: [Evidence preservation foundations, Basic file identity and derivative awareness]
related: [federal-rule-902-electronic-authentication-evidence, federal-rule-37e-esi-loss-replacement-evidence, sha256-file-manifest-verification, forensic-finding-reproduction-record]
content_sha256: aea8b429685318752b6c93742417a5ff010245cd48386da1414c53b5189126df
---

A digital examiner preserves a native export, a second byte-identical copy, and a readable PDF generated from selected rows. Counsel asks which of those is the original. The technical answer and the legal question do not necessarily have the same scope: a forensic record of the source bytes can be more specific than a rule addressing proof of the content of an electronic record.

This educational reference focuses on United States federal evidence Rules 1001–1003. It is not legal advice or a conclusion about any exhibit. Counsel must determine the applicable rules, procedural posture, local requirements, other evidentiary issues and court directions. No actual case or records are described.

## Scope of the current sources

The official [December 1, 2025 Federal Rules of Evidence pamphlet](https://www.uscourts.gov/sites/default/files/document/federal-rules-of-evidence.pdf) contains Article X, which addresses proof of contents of writings, recordings and photographs. The [U.S. Courts current rules notice](https://www.uscourts.gov/forms-rules/current-rules-practice-procedure) identifies Rule 801 as the evidence rule amended effective December 1, 2026. The [Supreme Court's April 8, 2026 order](https://www.supremecourt.gov/orders/courtorders/frev26_da3i.pdf) also identifies Rule 801. As checked January 1, 2027, the 2025 text of Rules 1001–1003 therefore remains the relevant rule text for this narrow discussion; counsel should recheck the official sources for a specific proceeding.

Rule 1001(d) treats legible electronic-data outputs as originals when they faithfully reflect the information. Rule 1001(e) addresses copies made using processes that accurately reproduce an original. Rule 1002 generally requires an original when proving contents, subject to applicable exceptions. Rule 1003 permits duplicate evidence on the same footing as originals, unless a genuine issue about the original’s authenticity is raised or the circumstances would make admission of the copy unfair. These are concise educational paraphrases; read the precise rule text.

These definitions should not be treated as a requirement that every useful electronic exhibit have the same checksum as an entire source device image. Nor should they be taken to mean every displayed excerpt is an accurate reproduction of the underlying information. The examination task is to make supporting technical facts and limitations available for counsel's independent assessment.

## Identify the representation before comparing it

| Retained object | Question a technical examination can address | What that examination does not settle |
| --- | --- | --- |
| Native data export | Which producer, selection, period, fields and parameters did the export represent? | Whether the producer captured every event or the records' assertions are true |
| Byte-identical working copy | Does its hash and length match the preserved export? | Whether the preserved source is complete, authentic to a claimed actor or admissible |
| Rendered PDF derived from selected rows | Are the displayed fields, ordering, transformations and exclusions traceable to the export? | Whether the particular selection is sufficient for the purpose of a proceeding |
| A screenshot | Can the visible content be reconciled with a documented source state, acquisition and view settings? | What was hidden beyond the captured view or whether the screenshot reflects all underlying data |
| A summary table | Are its totals reproducible from a described population and transformation? | Whether use of a summary is permitted under the applicable evidentiary rules |

The checksum of the PDF is not expected to equal that of the export. Different formats represent content differently. The examiner should record the digest of each retained representation, preserve the transformation provenance and separately compare the information relevant to the proposed statement. Hash matching can support a narrowly scoped claim of byte identity; it does not decide a legal characterization as an original or duplicate.

## Fictional worksheet: one export, three different derivatives

Suppose a teaching dataset has exactly three rows in the retained export:

| Row identity | Recorded amount | Recorded status |
| --- | ---: | --- |
| R-001 | 10 | Approved |
| R-002 | 20 | Pending |
| R-003 | 5 | Reversed |

These are invented records, not a case or financial ledger. Three fictional output receipts accompany the table.

- Receipt A: copies all export bytes and records a successful length and digest comparison to the preserved export. For this worksheet, assume the comparison was performed correctly; no actual hash measurement is claimed.
- Receipt B: produces a readable report containing only R-001 and R-002 with amount and status. The producer explicitly states that reversed rows were excluded.
- Receipt C: shows a screenshot of the row count and a total of 35, but does not preserve the report-query parameters or the underlying selected rows.

Ask a student to write three technical statements, each with one explicit limit. Receipt A supports the assumed assertion of byte identity with this retained export, not completeness of the producer's data. Receipt B permits a content comparison for the two displayed rows, assuming the identifiers and fields match; it cannot faithfully represent a claim that the report contains all three rows. Receipt C shows a displayed number consistent with the sum of the fictional data, but does not establish which query, records or transformations generated that number. A matching total could arise from different inputs.

The exercise should not ask which receipt a court must admit. No legal outcome is known or implied.

## A reproducible handoff record for counsel

For any proposed electronic exhibit, preserve the acquisition source and authority; source version and hash; export configuration, tool version, fields, filter predicates and time basis; output hash and byte length; row/page/object mapping; transformations such as conversion, redaction, sorting, filtering and aggregation; independent comparison result; observed discrepancies; and any unavailable source. Record display conventions, time zones, null handling, formula recalculation and omission rules where relevant. Never silently re-export after a source has changed and treat the result as the same acquired artifact.

Document the exact statement under review: specific rendered content, a complete dataset, byte identity, or an interpretation inferred from content. Organize the comparison around that proposition rather than upgrading a narrow technical observation into a global claim about the record. If a source system and its retained export disagree, preserve both observations and escalate the discrepancy rather than altering the source.

Other provisions, including Rules 901/902 (authentication) and, as applicable, Rules 1004–1008, may matter separately. Counsel determines what foundation, notice, testimony or other procedure is needed. Read the [electronic authentication reference](/writing/federal-rule-902-electronic-authentication-evidence/) for distinct identification-process questions, and the [finding reproduction reference](/writing/forensic-finding-reproduction-record/) for a technical record structure. This guide does not substitute for an examiner's actual validation or a court's decision.
