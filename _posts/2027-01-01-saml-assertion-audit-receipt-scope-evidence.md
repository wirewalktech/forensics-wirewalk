---
title: 'SAML evidence: distinguish issuance receipts, relying-party reports and authenticated
  sessions'
seo_title: 'SAML Audit Evidence: Assertion ID and Relying Party Scope'
description: Review authorized SAML 2.0 audit metadata without treating reported assertion
  issuance or matched identifiers as validated authentication or application access.
slug: saml-assertion-audit-receipt-scope-evidence
permalink: /writing/saml-assertion-audit-receipt-scope-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0274
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Digital identity
- Cloud evidence
- Evidence quality
tools:
- SAML
- Python
- Evidence worksheet
platforms:
- Cross-platform
- Cloud
artifact_types:
- Issuance receipt
- Assertion ID
- Relying-party receipt
- Reported outcome
filesystems: []
methods:
- Receipt reconciliation
- Identity scope review
- Known-answer validation
level: Intermediate
use_cases:
- Federated identity incident review
- Evidence quality assessment
- Examiner training
version_scope: OASIS SAML Core 2.0 standard, March 15 2005, sections 2.3 and 2.5;
  summarized audit receipts only, not an assertion validator; CPython 3.12.16.
execution_status: Eleven fixed synthetic audit receipt comparisons executed twice
  identically using CPython 3.12.16. No SAML assertions, XML, certificates, authentication
  service, session, traffic or credentials tested.
prerequisites:
- Federated identity concepts
- Approved audit export coverage
- Disposable Python environment
related:
- microsoft-entra-signin-audit-evidence
- oauth-token-status-revocation-evidence
- microsoft-365-audit-export-coverage
content_sha256: 2c0423974cd8fa2ed5e7b5c8aa8fa11b47618b3092cf8537b6521e88c1decf7a
---

A security investigation may receive an identity provider export saying an assertion was issued and an application-side log showing a sign-in status. These are different observation boundaries. Identity assertion issuance can occur without a corroborated application session, and a preserved application receipt might use a different event identifier than the identity provider's audit record. Similar descriptions are not proof that two records represent the same federated sign-in.

This guide considers the [OASIS SAML 2.0 Core standard](https://docs.oasis-open.org/security/saml/v2.0/saml-core-2.0-os.pdf), March 15, 2005, particularly its assertion and conditions concepts in sections 2.3 and 2.5. It concerns only already approved, minimized audit summary material. No raw assertions, certificates, XML signatures, private identity data, session material or credentials are used. It provides no procedure for authentication, assertion creation, replay, testing a relying party or bypassing validation. The worksheet classifies receipt correspondence; it is not an authentication decision procedure.

## 1. Define what each producer observed

SAML assertions carry statements attributed to an issuing authority and can be subject to conditions constraining their use. The existence of an assertion identifier in an issuance export is evidence about the issuer's reported operation under the export's scope. It is not in itself a receipt from the relying party that processed it, nor is a log reference evidence that all assertion checks were completed.

An identity provider might log the associated operation before or after an assertion-related event according to its own audit schema. The receiving application might log a different status after local processing, or another subsystem might record resource access later. Standards define protocol structures, not universal operational audit log field names or retention. Use verified source-specific documentation and record the exact producer and timeframe of each supplied export rather than inventing an equivalence between similarly named events.

Establish the approved source scopes: issuer instance, tenant or trust context where relevant, relying-party entity mapping, original record reference, logging policy and export coverage. Some producers may redact an assertion identifier or never retain it; record unavailable fields as such. A reporting interface's session identifier, application identifier and assertion identifier are not necessarily interchangeable, and none by itself establishes the physical person using a device.

Retain a defensible chain from original receipt to minimized working copy. Do not expand collection to raw authentication or user identity material merely to satisfy a worksheet. If the approved material cannot support a conclusion, narrow the finding and involve the appropriate qualified examiner and authorized system owner.

## 2. Preserve issuer, assertion reference and party context

The SAML Core assertion structure includes an identifier and issuer information. The assertion's conditions can specify an audience context; the standard distinguishes time-related conditions and other conditions whose evaluation matters within the governing profile. Do not translate the presence of a matching audience label in an administrative export into a finding that runtime validation succeeded. The preserved log summary might not include the relevant conditions, trust configuration or outcome evidence.

The classroom uses a deliberately narrow, independently reviewed mapping between an invented issuance label and a relying-party receipt label. It uses exactly one expected party label in each synthetic row; this is not the structure or complete semantics of SAML audience restrictions, which can have a more complex expression. The source tokens are inert strings, not assertion IDs generated by any protocol stack or party identifiers that resolve to an actual application.

Under that imposed mapping, an issue-side receipt and a receiving-side receipt that agree on issuer, identifier and party can be linked for further analysis. A different issuer or identifier is not an exact match in the worksheet. A different party is a reception-context disagreement under the *classroom mapping*, not a proof that a real assertion was wrongly accepted. If the mapping cannot be established, the worksheet deliberately declines correspondence regardless of token equality. Both party labels must be present even when the mapping has been reviewed; matching empty labels do not establish a party context.

| Evidence item | Defensible reading | Do not infer |
| --- | --- | --- |
| Issuer-side issuance receipt | Source reported a defined event | Receiving service accepted it |
| Matching issuer and identifier | Candidate shared reference in documented source context | Signature or authority proven |
| Relying-party receipt with reported outcome | That producer reported the status | Independent runtime validity |
| Application session or resource event | Separate application boundary | Physical person or device attribution |
| Missing context or record coverage | Binding not established | Assertion never issued or used |

Application audit records with identical display values may have distinct source scopes. Grouping by a username and time is particularly unreliable where multiple simultaneous operations, clocks and accounts exist. Preserve the source-specific correlation and time provenance rather than constructing a canonical identity from a log presentation. Our [Entra sign-in evidence guide](/writing/microsoft-entra-signin-audit-evidence/) describes the separate issue of identity service sign-in audit coverage.

## 3. Separate reported outcome from validation findings

An application receipt reporting acceptance is an observation from that producer. It could be associated with a successful processing stage, a session-creation step, a subsequent application decision, or a source-specific administrative summary. Understand the producer's event meaning before claiming anything stronger. The worksheet does not verify the authenticity of the receipt, any assertion or a runtime judgment.

Likewise a recorded rejection is meaningful as a reported outcome, but the cause may be unknown. Do not speculate about conditions or validation details from the status label alone. Missing application records may indicate limited retention, different logging scope, filtering, record loss, delay or an operation that never happened; the retained evidence often cannot decide among these. Our [audit export coverage reference](/writing/microsoft-365-audit-export-coverage/) explains why negatively phrased findings need population and coverage evidence.

A context comparison must not become a generic security control. The worksheet intentionally has no raw protocol value to validate, performs no cryptography, parses no XML, and makes no assertion-admission decision. Its output prefix receipt-linked means only that the synthetic labels passed the narrow correspondence criteria stated here. No actor is authenticated.

## Reproduce the closed classroom exercise

- [Teaching script](/assets/labs/saml-audit-receipt-reconciliation/lab.py)
- [Observed output](/assets/labs/saml-audit-receipt-reconciliation/observations.txt)
- [Instructions and scope](/assets/labs/saml-audit-receipt-reconciliation/README.md)
- [SHA-256 manifest](/assets/labs/saml-audit-receipt-reconciliation/SHA256SUMS)

Save all four files in a disposable local teaching directory. Read the script, verify the listed hashes, and run only the supplied fixed fixture:

```sh
sha256sum --check SHA256SUMS
python3 lab.py
```

Observed stdout from CPython 3.12.16, repeated identically in two separate runs:

```text
CPython 3.12.16
linked-reported-accept: receipt-linked-accepted
linked-reported-reject: receipt-linked-rejected
linked-outcome-absent: receipt-linked-unspecified
different-issuer: issuer-or-id-different
different-id: issuer-or-id-different
different-party: recorded-party-different
unknown-map: party-map-unestablished
missing-id: id-fields-incomplete
issuer-coverage-gap: receipt-coverage-incomplete
unmapped-status: unknown-outcome-label
missing-parties: party-label-incomplete
PASS 11 known-answer audit receipt checks
```

The manifest commits the listed teaching material and observed output, not any actual incident or external artifact. The script accepts no external input and needs no network, credentials or production files. No system changes are made, so there is no operational rollback. Remove the disposable teaching copy when finished.


## 4. Build a limited, reproducible finding

In the three linked outcomes, the supplied issue and application summary labels are equal within the established mapping, while the application status is accepted, rejected or unspecified. The result preserves those differences instead of silently equating the linked receipt with success. The coverage-gap and unknown-mapping cases stop before correspondence; different issuer, identifier and party rows stay separate. Matching blank party labels yield an incomplete-context review result. These are eleven synthetic comparisons, not tests of federated authentication or an identity-provider implementation.

For an authorized evidence review, collect or receive source inventories, approved audit schema/version, export filters, pagination and retention information, preserved original references and any known gap. Document how identity scope and party labels were reconciled and why the comparison is appropriate. Keep separately corroborated receiving party and downstream application receipts as distinct layers rather than overwriting the original producer statuses.

A defensible statement could say that a specified issuance receipt and specified application receipt retained the same assertion-reference and issuer labels within an established party mapping, and that the latter reported rejection; the grounds, underlying validation and resource access were not examined. Where the approved record lacks a reliable party mapping, mark the association unestablished.

**Source scope:** OASIS SAML Core 2.0, March 15, 2005; sections 2.3 and 2.5 reviewed January 1, 2027 ET. Neither the synthetic correspondence exercise nor an equality of log fields establishes authenticity, protocol validation, session existence or identity attribution. No native identity service, real assertion, user or credential was accessed.
