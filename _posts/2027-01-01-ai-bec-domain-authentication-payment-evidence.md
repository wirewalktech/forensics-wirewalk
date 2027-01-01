---
title: 'AI-assisted business email compromise review: domain authentication is not
  payment authority'
seo_title: 'AI-Assisted BEC Review: DMARC and Payment Verification'
description: Use trusted authentication records, the May 2026 DMARC standard and a
  synthetic review-policy exercise to separate domain validation from authorization
  of a payment request.
slug: ai-bec-domain-authentication-payment-evidence
date: '2027-01-01T09:17:55-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T09:17:55-05:00'
version: '1.0'
doc_id: WW-F-A-0119
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-bec-domain-authentication-payment-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- AI-assisted security
- Email evidence
- Business email compromise
- Evidence quality
tools:
- Python
- DMARC
- Authentication-Results
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Original mail record
- Mail authentication result
- Independent confirmation record
- Reviewer disposition
filesystems: []
methods:
- Source verification
- Scope assessment
- Known-answer validation
level: Intermediate
use_cases:
- Defensive security engineering
- Evidence review
- Examiner training
version_scope: IETF RFC 9989 (May 2026; obsoletes RFC 7489 and 9091), RFC 8601 (May
  2019), FBI BEC guidance reviewed January 1, 2027; CPython 3.12.16.
execution_status: Eight closed in-memory known-answer assertions executed twice with
  byte-identical local output; no email, DNS, protocol evaluation, payment, model,
  mail service, detection tool or production record tested.
prerequisites:
- Basic email header concepts
- Python 3.12 for closed exercise
- Authorized synthetic evidence records
related:
- smtp-received-trace-transport-responsibility-evidence
- email-mime-attachment-integrity
- ai-assisted-forensic-triage-evidence-review
- build-an-evidence-preservation-record
ai_pillar: Security with AI
series_id: D16
content_sha256: 3a46f00c2866516880bbbe42b8640fe2c3f9bd9ef277e684b4d65fc2ba0245f2
---

An AI-generated incident triage note describes a message requesting changed billing arrangements as authenticated and therefore genuine. The authentication result may correctly concern a domain associated with the message, but the conclusion about the request does not follow. Business email compromise review requires separate evidence about the source of the technical result, its narrow authentication scope, and the independent business decision.

This guide uses abstract invented result records and a small local control-logic program. It contains no real email, payment data, message body, contact information or transaction mechanism. Do not send private correspondence to a model or external service for this exercise.

## 1. Distinguish domain authentication from authorization

The IETF published [RFC 9989, DMARC](https://www.rfc-editor.org/rfc/rfc9989.html), in May 2026. It replaces RFCs 7489 and 9091. Section 4.1 explains that a DMARC pass depends on the applicable Author Domain policy record and successful alignment between that domain and an authenticated identifier. The mechanisms used for that authentication include SPF and DKIM. Section 3.2.10 differentiates strict alignment (identical domains) from relaxed alignment (same Organizational Domain).

Domain authentication relates to use of an email domain. It is not authentication of every email address's local part, an endorsement of the contents or a finding that a particular human initiated a transaction. A technically successful domain authentication outcome is compatible with a message not being an authorized business request. RFC 9989 also defines a domain-focused scope: it is not a solution to every form of deceptive email.

For a real evidentiary review, read the actual records and version documented by the responsible mail operator, including which protocol implementation and configuration were effective. Do not derive a historical validation result solely from a current DNS lookup; configurations may have changed. This guide does not perform any DNS query or protocol validation.

| Question | Evidence to retain | Scope limit |
| --- | --- | --- |
| What did the recipient's mail service observe? | Original authorized message and available trusted gateway result identity, timestamps and correlation receipt | A displayed badge may omit authentication context |
| Which domain was validated? | Recorded method and result, identifier and Author Domain relationship where available | Not the human author, organization relationship or business authority |
| What action was requested? | Authorized request record and independently established existing procedure reference | Message wording is a claim, not approval |
| Has the change been independently confirmed? | Approved confirmation record and reconciliation against the relevant business request | Confirmation is not the same as final release of payment |
| Who decided the next action? | Authorized decision owner, disposition, timestamp, exact reviewed scope | AI prose cannot substitute for the company's approval mechanisms |

## 2. Verify the provenance of the authentication assertion

[RFC 8601, Authentication-Results](https://www.rfc-editor.org/rfc/rfc8601.html), describes a header used to convey authentication results across a defined trust boundary. In sections 1.2 and 5, it explains that trust depends on the relationship between the producer and consumer, and addresses removal of untrusted assertions at the boundary. A string that appears to say a result passed cannot itself establish that it came from the service entrusted to perform the assessment.

Resolve that source using approved administration documentation and retained provider records. Preserve the original authorized acquisition and any safe derivative separately. Record whether the assertion was obtained directly within the expected boundary, through a forwarded or encapsulated artifact, or only from an uncorroborated summary. RFC 8601 specifically cautions about results in forwarded/encapsulated messages: their presence alone does not carry the original receiving boundary's trust into the new reviewer context.

A qualified reviewer should also distinguish a reported negative or temporary-error result from unassessed or unavailable evidence. The exact recorded method, result and producer belong in the technical finding. Do not change a failure to a pass because the business request appears plausible; nor turn a missing result into a fraud allegation.

The [FBI's business email compromise guidance](https://www.fbi.gov/how-we-can-help-you/common-frauds-and-scams/business-email-compromise) recommends checking payment and purchase requests and verifying changes through an independently established contact rather than relying on the suspect message. An organization's business-control procedure may require further approval and segregation of duties. A technical analyst can document the validity and limits of the message records, while the designated decision owner resolves request authority through those approved controls. This is educational guidance, not direction to send or reverse a payment.

## 3. Define two separate review outcomes

The tiny teaching policy below receives four already-classified fixture fields:

- Provenance of the domain validation assertion: trusted, untrusted or unknown.
- The domain outcome as reported: pass, fail or temporary error.
- Whether an independently established confirmation record confirms, contradicts or leaves the request unknown.
- Whether the compared business request matches, contradicts or remains unknown.

The first output is the technical outcome if a source is independently trusted, and otherwise unresolved. The second is a routing disposition: hold for confirmation, hold and escalate if evidence conflicts, or send for human review if the independent confirmation and scope match.

No disposition approves a transaction. Even a row reaching human review with a domain failure or unresolved technical record remains subject to investigation/reconciliation and all established business checks. Record the two outputs separately so missing technical evidence cannot silently overwrite the confirmation state. Neither a technically positive result nor a matching independent record should lead an automated assistant to release funds.

## 4. Reproduce eight closed known answers

Copy the complete program below to a disposable directory and run it using Python 3.12. The program reads no files, accepts no arguments and contacts no service. All identifiers and classified fields are invented constants. It is a deliberately simplified decision worksheet, not a parser, message authentication implementation, fraud detector, payment-control system or general input validator.


Download the [standalone exercise](/assets/labs/bec-review-evidence/review.py), [recorded output](/assets/labs/bec-review-evidence/results.txt) and [fixture scope and SHA-256 digests](/assets/labs/bec-review-evidence/README.md). The downloaded code is the same closed exercise shown below (a script may also have a Python shebang).

```python
# Closed teaching fixture: no mail, network, DNS, model, or payment operation.
def classify(provenance, domain_result, independent_confirmation, match):
    technical = domain_result if provenance == "trusted" else "unresolved"
    if independent_confirmation == "confirmed" and match == "matches":
        route = "human-review"
    elif independent_confirmation == "contradicted" or match == "contradicts":
        route = "hold-escalate"
    else:
        route = "hold-confirmation"
    return technical, route

cases = [
    ("aligned-but-unconfirmed", "trusted", "pass", "unknown", "unknown",
     ("pass", "hold-confirmation")),
    ("confirmed-aligned", "trusted", "pass", "confirmed", "matches",
     ("pass", "human-review")),
    ("confirmed-domain-fail", "trusted", "fail", "confirmed", "matches",
     ("fail", "human-review")),
    ("untrusted-result", "untrusted", "pass", "unknown", "unknown",
     ("unresolved", "hold-confirmation")),
    ("contradicted-invoice", "trusted", "pass", "contradicted", "contradicts",
     ("pass", "hold-escalate")),
    ("incomplete-match", "trusted", "pass", "confirmed", "unknown",
     ("pass", "hold-confirmation")),
    ("partial-technical-record", "unknown", "pass", "confirmed", "matches",
     ("unresolved", "human-review")),
    ("transient-result", "trusted", "temperror", "unknown", "unknown",
     ("temperror", "hold-confirmation")),
]
for label, p, d, c, m, expected in cases:
    actual = classify(p, d, c, m)
    assert actual == expected, (label, actual, expected)
    print(label + ": " + ", ".join(actual))
print("PASS: " + str(len(cases)) + " known-answer assertions")
```

Actual local output from CPython 3.12.16, repeated in two fresh processes with identical bytes:

```text
aligned-but-unconfirmed: pass, hold-confirmation
confirmed-aligned: pass, human-review
confirmed-domain-fail: fail, human-review
untrusted-result: unresolved, hold-confirmation
contradicted-invoice: pass, hold-escalate
incomplete-match: pass, hold-confirmation
partial-technical-record: unresolved, human-review
transient-result: temperror, hold-confirmation
PASS: 8 known-answer assertions
```

The first and fifth cases are the main negative controls: a trusted positive domain result leaves an unconfirmed request on hold and a contradicted request escalated. The confirmed-domain-fail case is equally important. Its domain state remains a failure, but business confirmation is available for authorized human review; the exercise does not determine whether a suspicious transaction or malicious message occurred. An untrusted positive assertion is unresolved, not promoted to a technical pass. A temporary error stays distinct from both pass and fail.

The test proves the outcomes of these eight supplied fixture combinations in a small deterministic routing function. It does not prove that any upstream classifier assigned the right state, any sender was authentic, any message was safe, any model produced correct conclusions or any external control prevented fraud.

## 5. Apply the method to AI-assisted review

A useful AI role is to prepare a checklist of missing corroboration or draft a bounded summary for an authorized reviewer. It must cite exact source references and distinguish original observations from model-generated suggestions. A review should reject unsupported claims of human identity, authorized change or payment safety. No private invoice, actual email, real banking data or evidence should be submitted to unapproved model services.

For an actual authorized evidence review, retain the source message acquisition and hash record, designated receiving-boundary result, relevant configuration or provider version, available independent confirmation record, scope-match reason, and documented human disposition. Record missing information and unresolved conflicts. Do not use technical email metadata to impute malicious intent or identify a person. Preserve evidence before authorized operational steps; route suspected incidents to the responsible security team and appropriate professional resources.

## Primary references and execution limits

- [RFC 9989: Domain-Based Message Authentication, Reporting, and Conformance (DMARC)](https://www.rfc-editor.org/rfc/rfc9989.html), May 2026, sections 3.2.10, 4.1 and 2.4.
- [RFC 8601: Message Header Field for Indicating Message Authentication Status](https://www.rfc-editor.org/rfc/rfc8601.html), May 2019, sections 1.2, 5 and 7.
- [FBI: Business Email Compromise](https://www.fbi.gov/how-we-can-help-you/common-frauds-and-scams/business-email-compromise), protective guidance, reviewed January 1, 2027.

The test is platform-neutral and uses Python standard language operations only. It does not evaluate SMTP, SPF, DKIM, DMARC calculations, message-header handling, third-party payment systems, classification accuracy, actual transaction authorization or model output. No credential or external system was accessed. Review the [SMTP trace evidence guide](/writing/smtp-received-trace-transport-responsibility-evidence/) separately for interpretation of transport trace records.
