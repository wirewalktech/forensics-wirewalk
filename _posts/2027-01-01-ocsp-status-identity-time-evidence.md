---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0287
title: 'OCSP certificate evidence: separate status identity, responder authority and
  response-time scope'
seo_title: 'OCSP Certificate Evidence: CertID, Status and Freshness'
description: Review bounded OCSP status receipts without equating successful response
  transport or good status with certificate issuance, identity validation or proof
  of a historic TLS decision.
slug: ocsp-status-identity-time-evidence
permalink: /writing/ocsp-status-identity-time-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Evidence quality
- Digital identity
tools:
- OCSP
- X.509
- Evidence worksheet
- Python
platforms:
- Cross-platform
artifact_types:
- Certificate status receipt
- CertID
- Responder authority receipt
- Time validity fields
filesystems: []
methods:
- Certificate scope reconciliation
- Time-bound review
- Known-answer validation
level: Intermediate
use_cases:
- Certificate review
- Incident timeline review
- Independent examination
version_scope: RFC 6960 (June 2013), §§2.2, 2.4–2.6, 3.2, 4.1.1 and 4.2; fixed normalized
  basic-response receipt schema, no DER decoding, extensions or cryptographic verification;
  CPython 3.12.16.
execution_status: Seventeen closed synthetic metadata and policy checks repeated in
  two local processes with identical output. No actual certificate, network request,
  OCSP responder, signature validation, TLS session or trust-chain evaluation performed.
prerequisites:
- Certificate and issuer identity
- Trust-chain review concepts
- Basic time policy and disposable local Python environment
related:
- tls-certificate-path-service-identity-evidence
- ntp-offset-delay-exchange-evidence
- oauth-token-status-revocation-evidence
- windows-authenticode-catalog-signature-evidence
content_sha256: 841c1eccd3c8fe97a0485b39cd15e28db7d3bc451d089c7eaf331d0662c57b52
---

An examiner reviewing a historical TLS connection finds an archived certificate-status record marked good. That label has a narrower meaning than a statement that the certificate was legitimate and accepted by the original client. It must be related to the intended certificate, the responder and its authority, the time information actually represented, and the policy or client decision under review.

The [Online Certificate Status Protocol specification, RFC 6960][ocsp] defines request and response structures and distinguishes definitive certificate status indicators from protocol error responses. This guide focuses on those declared evidence boundaries using invented certificate identifiers and minute offsets. No real certificate data, service, query, cryptographic verification or access to a live incident is involved.

## 1. Establish the certificate status identity

Section 4.1.1 defines the certificate identifier, CertID, using the hash algorithm identifier, issuer-name hash, issuer-key hash and certificate serial number. An examiner cannot match a certificate status receipt based on a displayed serial alone. Two issuers can assign the same serial value; issuer name alone is also insufficient to establish the relevant issuing key.

Preserve an approved copy of the certificate and original response bytes when available, along with the acquisition source, capture or export scope, exact certificate identity and validated CertID interpretation. Record the method used to associate the response with its intended certificate and the source of the algorithm and issuer fields. If only normalized status logs are available, identify the transformation, tool version, issuer and algorithm information retained or omitted, and the degree to which the original association can be verified from those records.

The worksheet uses human-readable stand-in values for the issuer hashes and algorithm label. In a real comparison, CertID represents structured values, and accurate comparison requires properly validated interpretation of those fields. Label similarity or a string representation of an ostensibly matching serial is not equivalent. The fixture neither parses DER nor computes or validates hashes of real issuer names or keys.

## 2. Separate response-level success, signed authority and certificate status

A successful response status indicates a response at the protocol level; assess its actual per-certificate status entry separately. RFC 6960 §2.2 distinguishes good, revoked and unknown. The good indicator does not necessarily prove that a certificate was ever issued or that the response was made within the certificate's validity period. The revoked indicator is a specific responder assertion subject to applicable protocol semantics, including circumstances defined by the standard. Unknown means the responder cannot determine the requested state, not that it has affirmed it.

The signed response must be verified independently against a trusted, authorized responder under the applicable framework. A successful cryptographic signature check alone would not establish the signing key's authority for this issuer and certificate. RFC 6960 discusses responder-signature authority and delegation in §§2.2 and 2.6. Preserve the validation method, signer identity, authority evidence, applicable trust context and relevant validation time. If the response status was an error, absence of a definitive status is not equivalent to an unknown per-certificate result, a good result or a demonstrated revocation.

| Observation | Limited evidentiary significance |
| --- | --- |
| Successful protocol response | Outer response outcome; inspect matching per-certificate status and provenance |
| Definitive good status | Responder's limited status assertion for the matched certificate identifier |
| Revoked or unknown status | Separate reported states; retain without collapsing to good |
| Cryptographic verification receipt | Evidence of verified signature under its defined checks |
| Responder authorization receipt | Independently assess signer authority for the appropriate issuer/scope |
| Historical client acceptance | Separate client evidence and applicable certificate/trust/policy evaluation |

Failure modes in the worksheet include a mismatched issuer, altered algorithm label, protocol error, absent verified signature or unresolved responder authority. It uses already supplied Boolean receipts for verification and authority; it does not perform those checks. They cannot be populated with a default true in any case-review workflow.

## 3. Distinguish status-time and observation-time fields

RFC 6960 §2.4 distinguishes three time concepts. thisUpdate is the point at which the responder most recently knew the given report to be correct. nextUpdate describes when fresher status information is expected to be available by, when that field is supplied. producedAt is when the response was signed. A revocation-time field for applicable responses is yet another field with its own semantics. An observed network event or export time is not a substitute for these fields.

Section 2.5 also recognizes response pre-production; a response can have been signed before the receipt was observed. For a historical reconstruction, retain historic observation time, validated time fields, timestamp precision, clock assumptions and the original client's applicable freshness and acceptance rules. Section 3.2 sets requirements for acceptance of a signed response, including sufficient recency of thisUpdate and nextUpdate after the current time when available. Absence of nextUpdate does not by itself establish unlimited freshness.

The toy worksheet deliberately adopts an invented additional age limit of 30 minutes from thisUpdate for several known-answer cases. This is not a standard-mandated 30-minute freshness rule and not a recommended production configuration. Other cases vary this chosen limit to isolate the nextUpdate boundary. It marks a future time as unresolved without applying a clock-skew tolerance and requires a present nextUpdate to be strictly later than the fictional decision time. A real authorized validator may have documented clock tolerance and policy details; reconstruct them from independently established evidence, not from this lab.

For the closed fixture the response has thisUpdate 95, producedAt 100, nextUpdate 130 and review time 110, in minutes relative to a made-up origin. Under the classroom age rule the matching good receipt is reported good. At review time 128 the age exceeds the fictional 30-minute limit even though nextUpdate has not arrived. Using a wider age limit at review time 130 still triggers the separate nextUpdate check. Missing nextUpdate uses the stipulated classroom age rule and returns a stale result when that limit is exceeded. Inconsistent time order and future fields are separate review observations; this does not imply the underlying endpoint was malicious.

## Reproduce the closed classroom exercise

- [Fixed teaching script](/assets/labs/ocsp-status-time-receipts/lab.py)
- [Observed execution transcript](/assets/labs/ocsp-status-time-receipts/observations.txt)
- [Scope, prerequisites and verification](/assets/labs/ocsp-status-time-receipts/README.md)
- [SHA-256 integrity manifest](/assets/labs/ocsp-status-time-receipts/SHA256SUMS)

Save the four files in a disposable directory. Review the code and the scope first; verify the supplied digests with an approved SHA-256 utility (on a Linux teaching host, `sha256sum -c SHA256SUMS`). Run `python lab.py` in the documented environment with CPython 3.12.16 and its standard library. The script has no external inputs or network operations. It does not modify the fixtures or any evidence. A failed assertion is a review signal, not permission to repair evidence or substitute a convenient result.

Seventeen known-answer checks repeated identically in two local executions. The test covers matching identifiers, differing issuer name/key or algorithm, error response, missing signature or authority checks, age and nextUpdate boundaries, future times, optional nextUpdate, contradictory intervals, and unknown/revoked states. No signature, actual status protocol, revocation data or client decision was tested.

## 4. State what a status receipt cannot prove

Describe precisely which certificate the preserved record matches, which responder authority and signature evidence was available, what status was reported, the temporal limits, and the original policy/decision evidence if separately established. A contemporaneous good receipt is not proof of valid service identity, a trusted full certification path, certificate issuance or actual acceptance by a particular client. The [certificate path and service identity guide](/writing/tls-certificate-path-service-identity-evidence/) addresses those distinct trust and identity questions.

When comparing event times, retain the original reference clocks and uncertainty as explained in the [NTP timing evidence reference](/writing/ntp-offset-delay-exchange-evidence/). A current status check, if authorized under another procedure, cannot automatically establish what a responder reported to the original client at a historic instant. This article deliberately includes no procedures for querying live responders or probing services.

## Primary documentation and limitations

- [RFC 6960, X.509 Internet Public Key Infrastructure Online Certificate Status Protocol][ocsp], June 2013: response status, timing semantics, preproduction, authority, response acceptance and identifier structure.

RFC 9654 (August 2024), the [OCSP nonce-extension update](https://www.rfc-editor.org/rfc/rfc9654.html), supersedes RFC 8954 and updates RFC 6960. Nonce binding is outside this exercise. The references were checked January 1, 2027. This bounded educational worksheet is not a conforming OCSP validator and does not address every extension, nonce binding, response multiplicity, delegated responder chain, revocation-time interpretation, trust-policy detail or amended specification. Determine applicable updates and implementation behavior for an actual historical examination. No certificate validity, revocation determination, client acceptance, forensic admission or conclusion about a person is asserted.

[ocsp]: https://www.rfc-editor.org/rfc/rfc6960.html
