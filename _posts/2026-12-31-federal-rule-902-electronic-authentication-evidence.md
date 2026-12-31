---
title: 'Federal Rule 902(13) and (14): distinguish electronic-record authentication
  from copied-data identity'
seo_title: 'Federal Evidence Rule 902: Electronic Records and Digital Copy Authentication'
description: A US federal evidence education guide separating electronic process reliability,
  copied-data identification, certification scope, notice and other admissibility
  questions.
slug: federal-rule-902-electronic-authentication-evidence
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0089
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/federal-rule-902-electronic-authentication-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Digital evidence
- Evidence preservation
- Evidence quality
- Cryptographic integrity
- eDiscovery
tools:
- Evidence worksheet
- SHA-256
platforms:
- Cross-platform
artifact_types:
- Electronic record
- Digital copy
- Digest record
- System documentation
- Certification-support record
filesystems: []
methods:
- Authentication support
- Source verification
- Scope assessment
- Evidence documentation
level: Intermediate
use_cases:
- Litigation support education
- Examiner training
- Evidence readiness
version_scope: United States federal proceedings within FRE 101 and 1101 scope. FRE
  902(13) and (14), effective December 1, 2017, text in official December 1, 2025
  rules pamphlet; US Courts current rules and pending amendments checked December
  31, 2026 (2026 evidence amendment was Rule 801). Educational only; not state-law
  or case-specific advice.
execution_status: Primary-source legal procedure review and invented tabletop only.
  No actual case, certification, court ruling, legal opinion, digital acquisition,
  or hash computation was tested.
prerequisites:
- Basic digital evidence preservation
- Basic understanding of file hashes
- Distinction between technical observations and legal conclusions
related:
- build-an-evidence-preservation-record
- sha256-file-manifest-verification
- preserve-windows-event-logs
- email-mime-attachment-integrity
content_sha256: e5c925545a8d5dccb8dc44e20619b7c815f3c1cd23dfbbc64a253d44d0067296
---

Digital evidence can present several distinct authenticity questions. Is a record the output of a particular process? Is the proffered file the same digital data that was copied from an identified source? Does that record establish the underlying event it is said to describe? In United States federal practice, two provisions of Federal Rule of Evidence (FRE) 902 concern certain certified electronic records and certified digitally copied data. Their scope is authentication, not automatic proof of everything a party alleges.

This article is general legal-process education for technical evidence custodians and examiners. It is not legal advice, a certification template, a strategy recommendation or an assessment of admissibility. Consult qualified counsel for the applicable forum, rules, local procedures, notice, disputes, certification and privilege issues. Do not collect, transmit or examine material without authority.

## 1. Jurisdiction and version

The [United States Courts Federal Rules of Evidence page](https://www.uscourts.gov/forms-rules/current-rules-practice-procedure/federal-rules-evidence) links to the official [rules pamphlet](https://www.uscourts.gov/sites/default/files/document/federal-rules-of-evidence.pdf), compiled through December 1, 2025. Rule 902(13) and (14) took effect December 1, 2017. The current rules page notes that the rules were amended again effective December 1, 2026. The [current rules and procedure overview](https://www.uscourts.gov/forms-rules/current-rules-practice-procedure) identifies Evidence Rule 801 as the amendment in effect December 1, 2026; the official page directs readers to [House Document 119-151](https://www.govinfo.gov/app/details/CDOC-119hdoc151/CDOC-119hdoc151) for the amendment while a consolidated pamphlet is pending.

As checked on December 31, 2026, the [pending rules page](https://www.uscourts.gov/forms-rules/pending-rules-and-forms-amendments) lists possible Rule 902 amendments projected for December 1, 2028, not currently effective text. Future changes may be delayed or withdrawn. This discussion concerns presently applicable federal provisions, subject to the courts and proceedings identified in FRE 101 and 1101. Do not apply it as a description of state proceedings or other jurisdictions.

## 2. The two authentication questions

Rule 902(13) addresses a record produced through an electronic process or system yielding an accurate result, supported by a qualified person's certification meeting specified requirements. Rule 902(14) concerns data copied from a file, storage medium or device, authenticated through a process of digital identification and supported by a qualified person's certification.

Both provisions reference the certification requirements of 902(11) or (12) and the notice requirements of 902(11). The 2017 [Supreme Court rules package and committee materials](https://www.uscourts.gov/sites/default/files/2017-04-27-congressional_package_rev._4-25_final_final_with_signed_letters_and_orders_1.pdf) explain the authentication-focused purpose. The companion [committee materials](https://www.uscourts.gov/sites/default/files/supreme-court-package_0.pdf) expressly distinguish authentication from establishing a hearsay exception. They also describe digital identification through matching hash values and acknowledge reliable alternatives.

| Question | Technical documentation that can help counsel evaluate |
| --- | --- |
| How was the record generated? | System and process description, version and configuration, input/output relationship, review of conditions affecting accuracy |
| Is the copied data the claimed data? | Defined source and copy, acquisition method, comparable byte representations, digital-identification result, errors and provenance |
| Who can substantiate the process? | Documented roles, knowledge boundaries and actions actually performed |
| What exactly is the item sought to be authenticated? | Stable exhibit identifier, source representation, relevant derivative and any transformation |
| What issues remain separate? | Record completeness, meaning, attribution, hearsay, relevance, other admissibility questions and legal procedure |

The qualified-person requirement is not a statement that any particular job title or tool output automatically satisfies the rule. A technical custodian should document their actual knowledge and what they personally verified. Counsel should assess who can properly establish the relevant basis and what further information is required.

## 3. Hash equality has a representation boundary

The committee notes describe comparison of original and copy hash values as a way to support identity. In a modern technical record, specify the digest algorithm and the precise objects compared. A matching digest can be powerful evidence of byte identity for those compared representations, but it cannot establish facts outside their contents or acquisition boundary.

For example, a hash of a compressed forensic container and a hash of the logical source byte stream measure different representations and need not match. Preserve the distinction between a container digest, a verified stream comparison and an extracted file digest. Document the effects of read failures, incomplete acquisition and inaccessible source regions. If the source representation cannot be established, matching two subsequent copies supports sameness between those copies, not necessarily identity to the original source.

An authentic export may still omit entries that were never collected or retained. Accurately copying an electronic record does not prove that the recording system observed every relevant event or assigned every field the expected meaning.

## 4. Fictional teaching scenarios

The examples below are invented documentation questions, not court holdings, certifications or legal recommendations.

| Scenario | Technical issue for further qualified review |
| --- | --- |
| A service generates a monthly access report. The report is copied faithfully but the report query configuration is not known. | The copied-file identity question is distinct from the process accuracy and underlying report-scope questions. |
| An acquired file and its authorized working copy have documented matching modern digests. | Identify the exact compared objects; no claim about authorship, original creation date or truth follows solely from the match. |
| A CSV derivative normalizes source timestamps and removes irrelevant columns. | Maintain the retained source, exact transformation, output identifier and limitations. Do not represent the CSV as a byte-identical copy of the underlying source. |
| A report presents a source system's attributed user ID. | A system's account identifier need not establish the real-world person responsible. Additional evidence and legal assessment may be necessary. |

Authentication certification, where appropriate, does not remove the possibility of challenges to authenticity or independent objections to admissibility. A technically accurate item may raise hearsay, relevance or other issues. In criminal proceedings, constitutional considerations may also arise. Counsel should evaluate these separately; the committee notes emphasize the limited purpose of the two provisions.

## 5. Maintain a support record without drafting testimony

For technical handoff, preserve a concise and accurate record of who handled the data and how, acquisition authority and scope, source and copy identifiers, tool versions, exact verification procedure, observed outcomes, failures and evidence limitations. Link derivative records back to their retained inputs. Identify which matters the technician actually knows, which derive from other documented information, and which are unknown.

Rule 902(11)'s incorporated notice provisions involve notice and making the relevant record and certification available to an adverse party for a fair opportunity to challenge them. The technical worksheet does not determine notice timing, form, sufficiency, disclosure obligations or privilege. Qualified counsel should direct those matters and confirm the current rules for the proceeding.

This guide supplies no signed certification and makes no promise of admission. Its practical purpose is to keep distinct the verifiable technical questions that may arise when counsel evaluates authentication of electronic evidence.
