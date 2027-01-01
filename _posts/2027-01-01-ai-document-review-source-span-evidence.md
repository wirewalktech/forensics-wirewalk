---
title: 'AI-assisted document review: verify exact source spans without confusing quotation
  and interpretation'
seo_title: 'AI Document Review: Exact Source Span and Citation Validation'
description: Verify AI-assisted document citations against source revisions and UTF-8
  byte ranges. Rerun fourteen synthetic checks and distinguish quotation from interpretation.
slug: ai-document-review-source-span-evidence
date: '2027-01-01T12:16:42-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T12:16:42-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-document-review-source-span-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI-assisted security
- eDiscovery
- Document evidence
- Evidence quality
- Documentation
- Validation
tools:
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Document representation
- Source-span reference
- Evidence receipt
- Review record
filesystems: []
methods:
- Known-answer validation
- Source verification
- Provenance documentation
level: Intermediate
use_cases:
- Document-review quality assurance
- Examiner training
- AI-assisted evidence validation
version_scope: NIST AI 600-1 (July 2024) MS-2.5-003; NIST SP 800-86 (August 2006);
  Python 3.12 data model and Unicode HOWTO reviewed January 1, 2027; CPython 3.12.16
  closed fixture only.
execution_status: Fourteen closed synthetic known-answer checks passed on two byte-identical
  local runs. No actual document, OCR, legal matter, AI model, discovery workflow
  or empirical accuracy was assessed.
prerequisites:
- Evidence preservation fundamentals
- UTF-8 byte versus code-point awareness
- Python 3.12 for offline fixture
related:
- build-an-evidence-preservation-record
- forensic-finding-reproduction-record
- sha256-file-manifest-verification
- ooxml-package-story-provenance
- pdf-disclosure-copy-redaction-verification
- ai-assisted-forensic-triage-evidence-review
ai_pillar: Security with AI
series_id: D19
doc_id: WW-F-A-0141
content_sha256: ac89d5f2a05a69d8570732026a9d34fe1616b0c3b2ef5bdd20241c8cc24fc23d
---

An AI review system returns a confident statement and a quotation labeled as coming from a document. The quotation might never have appeared in the authorized source. The right words might be present but belong to a different revision, or a short matching phrase might omit an important limitation in the surrounding sentence.

A useful review checkpoint separates three different questions: whether the source is an approved item, whether the exact quotation resolves to the claimed representation, and whether the source context supports the interpretation. Treat the AI output as a proposed derivative that must survive review, not as an evidentiary record in its own right.

This technical reference is for document-review and forensic methodology education. It uses a closed synthetic dataset, no legal matter, no actual documents, no OCR, no AI system and no third-party processing. It offers no determinations about privilege, admissibility, discovery obligations or legal sufficiency. Qualified counsel and examiners should determine the authorized workflow in a real engagement.

## 1. Identify both the original and the derivative

A scanned contract, message export or native document may be rendered or extracted into text for analysis. The extraction is a representation with its own encoding, processing decisions and limitations. A hash of the text does not establish that it faithfully represents every page, image, annotation, comment or hidden section of the native source.

For each review item, preserve the authorized original's identity and digest, a unique representation ID, the exact extraction method, tool/version, worker settings, source-to-representation page or section mapping and processing warnings. If a second parser is used, record its output as a separate representation. Do not overwrite the earlier derived text or move an existing quotation to a new document simply because a name matches.

| Review object | Identity and coverage needed |
| --- | --- |
| Source object | Document ID and revision, custody reference, digest or other approved integrity evidence |
| Text representation | Its own ID, digest, encoding, extraction settings, tools and scope |
| Span reference | Representation ID, revision, coordinate convention, start/end values and exact quote |
| Proposed interpretation | Bounded assertion, source citations, review status and limitation |
| Human validation | Reviewer role, method, date and outcome; unresolved alternatives retained |

The [NIST SP 800-86 forensic process guide](https://doi.org/10.6028/NIST.SP.800-86) separates examining data from drawing conclusions and preparing reports. The [NIST AI 600-1 Generative AI Profile](https://doi.org/10.6028/NIST.AI.600-1), July 2024, includes a recommended action MS-2.5-003 to independently check sources and citations presented by generative AI. These general references inform the proposed review control, not any legal standard or authorization to disclose actual material.

First resolve approval. An item can be technically accessible and still be outside the authorized review scope. Do not copy actual documents to a new AI tool merely to reproduce a claim, and do not record content that the examiner is not authorized to see. In a real workflow the custodian establishes the allowed corpus, role permissions and retention boundaries independently of model output.

## 2. Choose a precise coordinate convention

A page number alone can be useful for a human but ambiguous across an extraction and a native document. A character offset may mean UTF-8 bytes, Unicode code points, UTF-16 code units, display glyphs, token indexes, or an extractor-specific scheme. Without the relevant convention, the wrong fragment can be extracted.

This exercise defines a span as zero-based offsets into a fixed UTF-8 byte sequence with the start included and the end excluded. The representation contains no byte-order mark, and newlines are part of its bytes. The [Python 3.12 language reference](https://docs.python.org/3.12/reference/datamodel.html) distinguishes strings composed of Unicode code points from sequences of bytes. The [Unicode HOWTO](https://docs.python.org/3.12/howto/unicode.html) explains why a Unicode code point may occupy multiple UTF-8 bytes.

Consider the wholly invented text `Café access approved for training only.` followed by a newline. In UTF-8 the initial C, a and f consume three bytes and the accented é occupies two. The following space is byte 5; the start of `access` is byte 6, rather than code-point position 5. The exercise expects `[6:12]` for that word in its bytes.

| Claimed range | Interpretation in the fixture |
| --- | --- |
| Byte [6,12) | The word access |
| Byte [4,5) | Only part of an encoded character; strict decoding fails |
| Byte [5,11) | The wrong text segment |
| Byte [6,21) | The phrase access approved, omitting the restriction |

This convention is a contract for this synthetic representation, not a universal standard. Real extraction may normalize line endings; combine or decompose accents; collapse whitespace; change page order; or omit content. Recording a range across different derivative bytes without a documented and validated mapping is unreliable. Never silently repair offsets or compare only case-folded strings when the claim concerns an exact quotation.

## 3. Reproduce a closed review gate

Download the [fixture program](/assets/labs/ai-document-span-review/lab.py), [README](/assets/labs/ai-document-span-review/README.md), [recorded output](/assets/labs/ai-document-span-review/observations.txt), and [SHA-256 manifest](/assets/labs/ai-document-span-review/SHA256SUMS) into a fresh local training directory. Inspect the program and verify its manifest if the appropriate tool is installed. It reads no files, requires no account or network, and operates only on embedded invented texts.

The fixture has two approved text artifacts, a third restricted toy item and predetermined SHA-256 receipt values for the literal bytes. For each claim it first resolves its source and checks the supplied approval status before comparing revision and digests. It verifies the requested byte-coordinate type, valid nonempty range, strict decoding and exact quotation equality.

The receipt must be independently trustworthy in an actual workflow: recomputing a digest from altered material and copying that value into the index is not verification against a preserved known source. The fixture uses fixed literal receipts and only exercises comparisons against them. It does not implement an evidence system, secure authorization service or a general-purpose parser.

Two local executions on CPython 3.12.16 produced byte-identical transcripts:

```console
$ python3 -I lab.py
Q01: exact source span; interpretation pending
Q02: source unresolved
Q03: outside approved review
Q04: revision mismatch
Q05: digest mismatch
Q06: digest mismatch
Q07: coordinate unit unsupported
Q08: range invalid
Q09: byte range cuts encoded character
Q10: quotation mismatch
Q11: quotation mismatch
Q12: exact source span; interpretation pending
Q13: range invalid
Q14: range invalid
14/14 known-answer checks passed
```

Q05 supplies the digest of the wrong toy artifact; Q06 changes the preserved bytes but retains the receipt. Q07 specifies a different coordinate unit. Q08, Q13 and Q14 provide empty, oversized and negative ranges respectively. Q09 attempts strict decoding inside a multi-byte character. Q10 submits the wrong offset while still naming a plausible quote, and Q11 supplies a different quote entirely.

The most important case is Q12. The text "access approved" matches the specified range, but the actual source continues "for training only." The code correctly leaves interpretation pending. A matching exact quotation can still support an overbroad or misleading statement if a reviewer neglects its qualification.

## 4. Validate the claim against context, not merely the span

For a proposed statement in an authorized training corpus, preserve the review request, model/application/version if known, source list and generated response as separate artifacts. Create a source verification record for each material assertion and its exact supporting span. Retrieve only material approved for the review role.

A human reviewer should verify:

1. Is this an authentic and authorized representation of the source revision?
2. Was the proposed quotation located exactly, under the documented convention?
3. Does the surrounding sentence, section or referenced attachment change the meaning?
4. Could a different passage or revision contradict the claim?
5. Was any relevant material outside the extraction population or authorization boundary?
6. Is the final interpretation distinguishable from the source content and AI output?

If the source remains unresolved, withhold the assertion. Do not invent a replacement citation or search private sources outside the approved corpus. If a quote matches but context contradicts the proposal, document the original proposal, independent review and corrected scope. A reproduced span helps another examiner revisit the result; it is not a verdict on the original document.

Report a precise outcome: "The cited phrase was found at the specified byte interval in the approved version of the derived text. The adjacent limiting clause prevents interpreting it as unrestricted approval. Correspondence between the text and authoritative native representation requires separate examination."

## Primary references and limitations

- [NIST AI 600-1, Generative Artificial Intelligence Profile](https://doi.org/10.6028/NIST.AI.600-1), 2024; suggested actions MS-2.5-001 and MS-2.5-003 concern generalizability and citation review.
- [NIST SP 800-86](https://doi.org/10.6028/NIST.SP.800-86), 2006; sections 3.2–3.4 on examination, analysis and reporting.
- [Python 3.12 data model](https://docs.python.org/3.12/reference/datamodel.html), immutable sequence types, and [Unicode HOWTO](https://docs.python.org/3.12/howto/unicode.html), encoding. Reviewed January 1, 2027.

Fourteen deterministic validation cases were repeated locally. No actual document processing quality, OCR accuracy, model accuracy, legal review, privilege decision, citation completeness, recall or case outcome was measured. The published exercise is a reference for source-span validation only.
