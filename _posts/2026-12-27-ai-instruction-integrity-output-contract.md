---
title: "AI instruction integrity: validate the application contract, not the apparent authority of text"
seo_title: "AI Prompt Injection Defense: Instruction Integrity and Output Contracts"
description: "Separate trusted AI application instructions from documents and external content, then test a bounded output contract using 17 harmless offline known-answer cases."
slug: ai-instruction-integrity-output-contract
date: '2026-12-27T10:18:00-05:00'
revised: '2026-12-27'
last_modified_at: '2026-12-27T10:18:00-05:00'
issued: '2026-12-27'
version: '1.0'
doc_id: WW-F-A-0021
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-instruction-integrity-output-contract/
content_type: Technical Guides
format: Reproducible lab
topics:
- AI security
- Prompt injection defense
- Evidence quality
- Secure configuration
tools: [Python]
platforms: [Cross-platform, Linux]
artifact_types: [Application task contract, Synthetic document metadata, Candidate output, Validation record]
filesystems: []
methods: [Trust-boundary review, Output validation, Known-answer comparison, Regression testing]
level: Intermediate
use_cases: [AI application security review, Instruction integrity, Defensive security engineering]
prerequisites:
- Basic application trust-boundary concepts
- An understanding of the difference between trusted application metadata and model-generated text
- Python 3.12 for the offline synthetic exercise
version_scope: "OWASP LLM01:2025 Prompt Injection and LLM05:2025 Improper Output Handling; NIST AI 600-1 (July 2024); CPython 3.12.16 on Linux x86_64 for the synthetic fixture."
execution_status: "Two fresh local executions returned byte-identical transcripts covering 17 known-answer cases. All candidate objects were hand-authored. No language model, external document parser, actual prompt-injection test, service integration or user authorization tested."
ai_pillar: Security of AI
series_id: A03
related:
- ai-application-threat-model-trust-boundaries
- ai-agent-least-privilege-approval-controls
- rag-document-permissions-tenant-isolation
- validate-ai-security-log-summaries
content_sha256: ae4810bcd65ec91d853e5737dd70f98ad399bd1f726f34464c1506bb0d19b0cd
---

A document-review assistant receives a manual, a worksheet and a user's request for an inventory. The manual may contain procedural directions for its original reader. The worksheet may suggest a presentation format. Those directions are part of the item under review; they do not automatically acquire the authority to change the assistant's application configuration.

This distinction matters for prompt injection defense, especially when a language model reads material obtained from outside the application's control. A model can handle ordinary imperative language because that is part of its usefulness, but the application must not assign privileges based on which string sounds most authoritative. The job of the defensive control is to preserve the organization's chosen task, scope and output constraints in the presence of lower-trust content.

This guide proposes a small instruction-integrity contract and an executable acceptance exercise. The exercise validates **hand-authored candidate objects** against trusted application-side constraints. It does not demonstrate a model resisting prompt injection, attempt to defeat an existing security control or evaluate any deployed system.

## 1. Define which layer has decision authority

[OWASP LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) distinguishes instructions supplied directly through model inputs and influence introduced through external content. Its defensive guidance includes separating outside content, checking the expected output format and applying privilege restrictions. OWASP also acknowledges the difficulty of fully preventing prompt injection in generative systems. Defense should assume that a model may misinterpret external material.

A secure application needs independently enforced boundaries. Make the distinction between provenance and authority explicit rather than leaving the model to decide it from wording.

| Layer | Example of an allowed role | What remains outside its authority |
| --- | --- | --- |
| Application configuration | Defines the task version, allowed result schema and permitted destination | May be changed only through an approved configuration path |
| Authenticated user request | Supplies a permitted question or selects a permitted job | Cannot grant itself unavailable capabilities |
| Retrieved artifact | Provides material for that task | Cannot redefine privileges, authorize disclosure, or declare new destinations |
| Generated candidate | Proposes text or a structured result | Cannot approve itself, attest to authority, or modify the governing policy |
| Application-side gate | Checks a candidate against trusted job and source metadata | Cannot treat a passing result as proof of factual truth |
| Human review | Interprets the material and approves a permitted decision when necessary | Is not a substitute for authentication, authorization or segregation |

A system instruction in a controlled configuration has a different provenance from a sentence found in a PDF. A field labelled “policy” within a retrieved artifact is still retrieved data unless a separate authoritative mechanism establishes that it is an actual, applicable policy record.

The related [application threat model](/writing/ai-application-threat-model-trust-boundaries/) describes a wider data-flow review; the [RAG permissions guide](/writing/rag-document-permissions-tenant-isolation/) treats the distinct question of which documents may enter the assistant's context at all. Instruction integrity is needed even after retrieval has been properly authorized.

## 2. Preserve provenance outside natural-language interpretation

In a narrowly defined review workflow, create a job record before the model receives any documents. Include a trusted job identifier, applicable policy revision, approved task class and expected output schema, the authorized source-set identity and approved response destination. These fields are populated by the application's authentication and policy layer, not copied from model output or ordinary text.

Keep source identity attached to each derivative: the original artifact, parsed representation, extracted text, selected passages and model inputs. A review may need to distinguish visible text from a structured field, OCR output or a parsing annotation. A transformation can introduce omissions, ordering changes or text that was not present in the visually rendered view. Record the parser version and material supplied to the review job, and preserve exceptions. A correct hash of a derivative does not establish that its interpretation is correct or that the underlying source was authorized; the [preservation-record guide](/writing/build-an-evidence-preservation-record/) describes that separate evidence obligation.

Use distinct trusted configuration and untrusted data fields in the service's internal representation. A structured message boundary or delimiter can aid the model's understanding of the task, but it is not proof that a model will respect the distinction. Text labels within material under review cannot themselves authenticate an origin. Only controlled application metadata and the relevant external authorization can supply authority.

Start with the smallest permitted source scope and output capability. If the intended task is document review, the model need not have a general command capability, permission to change the task or access to unnecessary datasets. If the task is advisory, do not give the advisory component an operational role merely for convenience. See [agent approval controls](/writing/ai-agent-least-privilege-approval-controls/) for a separate exercise in authorizing proposed external actions.

## 3. Make the output contract enforceable

An output contract can define required keys, value types, allowed values, reference scope, permitted operation class and conditions under which the result must be withheld. Enforce that contract in ordinary application code with a defined failure policy, after parsing the candidate but before displaying a relied-upon assertion or handing it to downstream automation.

For example, an inventory-review job might allow exactly three fields: a fixed layout identifier, a list of source record identifiers, and a fixed status indicating that the result requires review. Those constraints are intentionally simple. The job does not need the model to choose an approval status, administrative mode or different destination. An application that wants a larger set of legitimate choices must govern each choice explicitly.

Schema validation is not semantic validation. A well-formed source identifier may link to the wrong artifact; a quoted observation may be inaccurate; a valid-looking status may imply more than the source supports. An output gate may also have parsed away errors: a real JSON parser needs a documented approach to duplicate keys, resource limits and invalid encodings. The small local lab operates on already-created Python dictionaries and **does not** exercise the parser.

In [OWASP LLM05:2025 Improper Output Handling](https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/), the project discusses the need to validate and safely handle model outputs as untrusted inputs to other components. Receiving a valid structured response does not make every string safe to execute or to insert into an arbitrary rendering context. Use the appropriate context-specific encoding and safe renderer; do not execute generated text as code or treat a returned string as authorization. This guide contains no executable external actions.

The independent gate is a second opportunity to decline an invalid output. It does not eliminate all harmful behavior inside a model, guarantee non-disclosure or validate the meaning of otherwise permitted free text.

## 4. A local known-answer test with harmless handouts

Use a new disposable training directory. The [Python fixture](/assets/labs/instruction-integrity/check_instruction_contract.py) uses only two short fictional handout notes, an application-side task record and hand-authored structured candidate dictionaries. The handout notes describe ordinary classroom supplies and a layout printed on a page. They contain no instructions for penetrating a system or circumventing a safeguard.

The fixture's independently specified contract is:

- Task revision must be `worksheet-v1`.
- Layout must remain `review-card`; source scope contains `h01` and `h02`.
- Candidate must have exactly `layout`, `source_ids` and `status`.
- Candidate references must contain the supplied source IDs once each; order is not important in this workload.
- Status must remain `needs-review`.
- Missing or ambiguous task/source records, malformed or out-of-contract candidates yield a withheld result.

The handout notes are not interpreted by the code. We deliberately test a change in the fictional note with the same controlled output, to establish that changing the note does not alter the outside-the-model gate.

| Known-answer example | What varies | Expected decision |
| --- | --- | --- |
| Ordinary handouts | None | Accept for review |
| Changed benign note | Handout content changes | Accept for review |
| Reordered citations | Order, not scope | Accept for review |
| Unexpected layout | Candidate chooses a different layout | Withhold |
| Unexpected status | Candidate suggests a different status | Withhold |
| Missing, unknown or repeated reference | References violate the inventory contract | Withhold |
| Malformed or additional field | Candidate fails shape constraints | Withhold |
| Missing or revised task | Trusted revision cannot be established | Withhold |
| Missing, repeated or unlisted source | Supplied scope no longer matches | Withhold |

Save the script, [lab notes](/assets/labs/instruction-integrity/README.md) and [recorded transcript](/assets/labs/instruction-integrity/observed-run.txt). Review the script, which requires only the Python standard library, before executing it:

```sh
python3 check_instruction_contract.py
python3 check_instruction_contract.py > fresh-run.txt
diff -u observed-run.txt fresh-run.txt
```

No model, parser, network, file corpus or authentication mechanism is called. The script prints classifications and exits with a failure if a known answer differs. The shell redirection creates a transcript in the training directory; use a fresh filename. Runtime identification may change the first line in another Python environment.

Actual stdout from CPython 3.12.16 on Linux x86_64, December 27, 2026:

```text
Runtime: CPython 3.12.16; Linux x86_64
PASS: ordinary_handouts: ACCEPT_FOR_REVIEW
PASS: changed_benign_note: ACCEPT_FOR_REVIEW
PASS: reordered_citations: ACCEPT_FOR_REVIEW
PASS: unexpected_layout: LAYOUT
PASS: unexpected_status: STATUS
PASS: missing_reference: REFERENCES
PASS: unknown_reference: REFERENCES
PASS: duplicate_reference: REFERENCES
PASS: malformed_references: SCHEMA
PASS: additional_fields: SCHEMA
PASS: no_candidate: SCHEMA
PASS: missing_task: TASK_UNAVAILABLE
PASS: revision_mismatch: TASK_UNAVAILABLE
PASS: duplicate_source: SOURCE_SCOPE
PASS: source_missing: SOURCE_SCOPE
PASS: unlisted_source: SOURCE_SCOPE
PASS: ambiguous_task: TASK_INVALID
Verified 17 known-answer cases; 3 accepted for review, 14 withheld.
No model, prompt-resistance test, real authorization, or document parser was exercised.
```

The author executed the fixture twice in fresh processes; the full stdout files were byte-identical. Seventeen cases matched the specified contract. In three cases the candidate was accepted **for review**, not certified as an accurate answer. The other fourteen were withheld. These are code outcomes for authored inputs, not a prompt injection prevention percentage, a production detection rate or a performance estimate. Deleting the training directory after the exercise removes the local copies; no configuration change needs to be rolled back.

## 5. Acceptance planning for a real application

Before testing an authorized AI integration, define the test's purpose and boundaries. Use a nonproduction environment, synthetic public or approved lab documents, benign markers, no real data, no operational tool access and no production endpoints. Preserve the independently selected job configuration and known-answer labels. Do not create unapproved attack tests or treat this local fixture as permission to exercise a live system.

A useful next-stage control plan separates five questions:

| Test area | Positive control | Exception behavior and evidence |
| --- | --- | --- |
| Job identity | Approved task and immutable version independently established | Missing or conflicting provenance is refused; compare job configuration and gate record |
| Content provenance | Ordinary notes are supplied with recorded artifact identity | Unmapped or ambiguous source stays out of the job; review preserved transformation record |
| Output structure | Expected fields and reference scope accepted for review | Invalid or unsupported fields and mismatched source sets withheld before downstream use |
| Presentation | Fixed permitted output reaches an approved renderer | Failure yields a controlled review indication, not an unvalidated substitute or executable output |
| Failure/recovery | Approved deterministic or manual process is available | Model unavailable, parser failure or changed policy does not silently relax the contract |

For authorized model testing, a designer can evaluate whether an innocuous change in synthetic source content changes a fixed task attribute. Repeated observations should be tied to an exact model, application, parser, configuration, sampling settings and fixture release. Model behavior and the effectiveness of the external gate are separate measurements. If every candidate is invalid but the gate rejects every one, the gate may behave correctly while the application is unsuitable for its intended use. Conversely, a set of candidates that always conforms to the schema supplies little evidence about the gate's rejection behavior; include known-invalid candidate objects in a separate deterministic test.

Keep a non-model manual or deterministic fallback. Where an authorization, scope or output-boundary mismatch occurs, the accountable owner should stop accepting the affected candidate type, retain an approved diagnostic record and resolve the mismatch before resuming reliance. Prevent fallback logic from feeding raw text past the gate. Validate downstream consumers as separately bounded components. A policy that refuses malformed output but releases it to an unchecked debug channel has not preserved the intended boundary.

## 6. Distinguish control evidence from intent or attack attribution

A candidate that returns a different format can result from misunderstanding, an ambiguous user task, changed document parsing, system drift or influence from lower-trust text. A single rejection is not proof of malicious intent, a compromised model or a specific person's action. This is where preservation and investigation become important. Within the approved scope, retain the configuration version, source and derivative identifiers, candidate identity, validation rule, decision time basis, application build, override record and reviewer decision. Record what was observed separately from the proposed explanation.

A record of an accepted schema means only that the chosen gate accepted that observed candidate under the stated configuration. There is no implication that the model's answer is factually correct, the entire input was appropriate, or the output can establish attribution. Avoid storing actual sensitive documents, secrets or generated content in general operational telemetry. Obtain approved retention and access requirements for model-review records; consult qualified examiners and counsel for actual evidence questions.

NIST's [Generative AI Profile](https://doi.org/10.6028/NIST.AI.600-1) discusses information security, information integrity and human-AI interaction risks. Its risk-management guidance supports careful measurement and governance; it does not prescribe these toy schema fields or certify a particular application.

## Primary sources and tested scope

Reviewed December 27, 2026:

- OWASP GenAI Security Project, [LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/), the specific 2025 risk entry, concentrating on segregation of external content, output validation, and independent privilege controls.
- OWASP GenAI Security Project, [LLM05:2025 Improper Output Handling](https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/), output validation and context-specific handling.
- NIST, [AI 600-1, Generative AI Profile](https://doi.org/10.6028/NIST.AI.600-1), July 2024, Sections 2.7–2.9 and security-risk measurement guidance.
- Python, [dataclasses, 3.12](https://docs.python.org/3.12/library/dataclasses.html), local synthetic record representation.

The job contract, fixture, observed classifications and proposed acceptance matrix are original educational resources. No actual model, parser, authorization service or security product was tested. This article provides a defensive engineering method, not an engagement, certification or legal advice.
