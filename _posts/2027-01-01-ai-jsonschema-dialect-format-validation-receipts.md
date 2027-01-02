---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0259
content_type: Research & Evidence Methods
format: Reproducible lab
platforms:
- Cross-platform
filesystems: []
level: Intermediate
slug: ai-jsonschema-dialect-format-validation-receipts
title: 'AI validation receipts: JSON Schema dialect, format checking and schema validity
  are separate controls'
seo_title: 'AI JSON Schema Validation Evidence: Draft, Format Checker and Receipts'
description: Reproduce JSON Schema validator behavior with jsonschema 4.26.0 using
  inert fixtures, then record dialect, optional format enforcement and schema-versus-instance
  validation evidence.
topics:
- AI security
- Application security
- Evidence quality
- Tool validation
tools:
- JSON Schema
- jsonschema
- Python
artifact_types:
- JSON Schema
- Validator configuration
- Validation result
- Structured output receipt
methods:
- Configuration reconciliation
- Known-answer validation
- Scope assessment
use_cases:
- AI structured output review
- Schema migration assurance
- Independent reproduction
version_scope: JSON Schema 2020-12 and Draft 7 semantics, jsonschema 4.26.0 versioned
  validation documentation and native library; CPython 3.12.16.
execution_status: Eleven native known-answer checks repeated in two local processes
  with identical output, using hand-authored schemas and objects only. No inference,
  external reference resolution, live app, prompt injection or application policy
  test.
prerequisites:
- JSON representation concepts
- Structured output contract
- Approved isolated Python environment
related:
- ai-instruction-integrity-output-contract
- ai-application-threat-model-trust-boundaries
- json-object-member-evidence
- ai-architecture-policy-enforcement-receipts
ai_pillar: Security of AI
series_id: A03
permalink: /writing/ai-jsonschema-dialect-format-validation-receipts/
content_sha256: 0428b4a80557705992520c6bfd7975bd279b6fd8cede5ab8dcde9f56fcc8949c
---

A security review receives a recorded statement that a structured AI application response was accepted by a JSON Schema validator. The schema identifies a type and a format for a field, but the receipt does not disclose which validator draft was selected or whether the format checker was enabled. The accepted statement cannot be interpreted until these choices are established.

This reference concerns an offline, fixed validation harness, not the generation of responses or the application's authorization policy. It uses native jsonschema 4.26.0 to examine a small series of hand-authored instance values and two deliberately different validator configurations. The result is useful to reviewers of an existing application whose validation receipts do not distinguish schema interpretation and rule enforcement.

## 1. Identify the validation layer and applicable dialect

A JSON Schema document is interpreted according to a particular draft and implemented vocabulary. The [2020-12 release notes][release] describe changes to array tuple validation from earlier drafts. A familiar-looking keyword does not establish that the selected validator implements its intended semantics.

The [versioned Python jsonschema documentation][doc] describes schema checking and instance validation as distinct operations. A schema-check result addresses whether a supplied schema is acceptable under a selected meta-schema. An instance-check result addresses whether a supplied value meets applicable constraints under that validator configuration. Neither result is proof that the schema expresses the application's complete approved policy.

Record these separate identities:

| Receipt | Required evidence |
| --- | --- |
| Schema identity | Original schema bytes/digest, schema revision, declared dialect |
| Validator identity | Selected class/draft, exact package version and configured supported vocabulary |
| Validation environment | Format checker, applicable optional implementations, approved reference-resolution scope |
| Instance identity | Original delivered representation/digest and the exact parsed value submitted to validation |
| Semantic decision | Independent application rule, authorization, action and disposition evidence |

Do not quietly replace a failed schema with a corrected version and attribute the new validation result to the original. Retain both and record the approved change. For a schema authorized to reference other resources, its dependency identities and resolution receipts may be material to interpretation. This fixture has no external references and does not fetch documents.

## 2. Make the format-checking policy explicit

The [2020-12 validation specification][validation] distinguishes format-related vocabulary roles. The Python jsonschema 4.26.0 documentation describes its optional format checker: a validator without a checker does not enforce a format assertion in its ordinary configured behavior; a checker also cannot validate formats that it does not know. Dependencies and installed format support can affect available checks, so a general statement that the code supports every named format is unwarranted.

Our fixture defines an object with integer field specimen and string field source. Both fields are required, additional fields are rejected, and source has an IPv4 format annotation. The example address belongs to a documentation-only range, and the program never performs a network request. Two validator objects are instantiated from the same fixed schema. The first has no format checker, while the second explicitly receives a checker.

The expected comparison is not a threat model: an approved format is a syntactic property, not authorization to access a network location or an assertion about its owner. The test deliberately includes a non-address string, a numeric value where a string is required, a missing required field and an extra field. These controls separate format enforcement from ordinary type and object constraints.

The fixture also defines a separate fixed schema containing a classroom-only unknown format name. A checker accepting a string under an unknown format does not validate a real-world format. A defensible acceptance procedure should explicitly record the required format names and demonstrated enforcement, rather than assume that presence of `FormatChecker` proves complete vocabulary coverage.

## 3. Repeat the native validation receipts

Use the [lab source](/assets/labs/ai-jsonschema-validation-scope/lab.py), [README](/assets/labs/ai-jsonschema-validation-scope/README.md), [observations](/assets/labs/ai-jsonschema-validation-scope/observations.txt) and [SHA-256 manifest](/assets/labs/ai-jsonschema-validation-scope/SHA256SUMS). Use an approved disposable environment with Python jsonschema 4.26.0. The exercise accepts no external schema or instance. All values and schema fragments are constructed within the script, so it never accesses a model, a tool connector or the network.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Selected observed output from two identical local runs is below. Each pair reports validity without and with a checker, respectively.

```text
check_schema: accepted
documented_address: (True, True)
not_address: (True, False)
not_string: (False, False)
missing_source: (False, False)
extra_field: (False, False)
unknown_format_accepted: True
```

The distinction is exact for the supplied instances. The checker rejects the non-address string; both reject the type mismatch, missing field and extra field. The named unknown format is not checked by the native configured checker. The result demonstrates neither an actual application vulnerability nor a bypass of a production system. It describes two offline validator configurations receiving hand-authored, harmless data.

## 4. Distinguish draft semantics with a tuple receipt

Array position and membership may matter when an AI application's returned data is consumed as a named result and associated receipt. The 2020-12 draft uses positional `prefixItems` and the remaining-item rule expressed with `items`. Our second fixed schema permits an integer followed by a string, and disallows further items. It does not assert a minimum length; the empty array is therefore permitted. This is an explicitly narrow test, not a recommended application contract. If a real specification needs both values, it needs its own length requirements and controls.

The script invokes schema checking under the explicit Draft 2020-12 and Draft 7 classes, then performs instance validation under both. It deliberately supplies the same schema fragment to two different classes, isolating interpretation rather than automatic draft selection. The observed results were:

```text
draft_2020_12_vs_7_pair: (True, False)
draft_2020_12_vs_7_reversed: (False, False)
draft_2020_12_vs_7_empty: (True, True)
draft_2020_12_vs_7_extra: (False, False)
11 known-answer checks passed.
```

Under the tested Draft 7 class the newer positional keyword is not used to assign two allowed positions; the false item schema rejects occupied positions. Under the tested Draft 2020-12 class the allowed pair succeeds. The empty array succeeds under both because no minimum length is asserted. A reviewer should retain the actual expected acceptance table, selected dialect and results, not merely the fact that the two schema checks returned without exception.

## 5. State exactly what was accepted

For an actual authorized application assessment, reconcile the original response, parsed representation, schema version, validator implementation and observed checker's configuration. Establish before testing which documented controls are required; use small positive and negative cases to prove the relevant validators reject or accept the intended representations. If dependency versions or approved schema references are unavailable, report that evidence gap. A validation error can justify rejecting the input under the defined contract, but it does not itself establish malicious intent. Equally, an accepted instance may remain unauthorized, inaccurate or unfit for a downstream action.

The [application output contract reference](/writing/ai-instruction-integrity-output-contract/) concerns trust boundaries and policy choices. This guide adds library-level evidence for one narrower control: the schema validation receipt, with dialect and format-checker configuration. Neither resource substitutes for application authorization, source verification or approval of actions. No actual model, incident or third-party integration was used. The inert exercise makes no persistent changes and requires no rollback.

**Source scope:** official JSON Schema 2020-12 release and validation material and jsonschema 4.26.0 docs reviewed January 1, 2027 ET. Native CPython 3.12.16/jsonschema 4.26.0 tests are limited to the declared fixed cases; external reference resolution was not tested.

[doc]: https://python-jsonschema.readthedocs.io/en/v4.26.0/validate/
[release]: https://json-schema.org/draft/2020-12/release-notes
[validation]: https://json-schema.org/draft/2020-12/json-schema-validation
