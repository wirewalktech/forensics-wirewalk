---
doc_id: WW-F-A-0153
slug: macos-gatekeeper-notarization-policy-evidence
title: 'macOS Gatekeeper and notarization evidence: tie decisions to the assessed
  software'
seo_title: 'macOS Gatekeeper and Notarization Forensics: Evidence Scope'
description: Reconcile macOS Gatekeeper warnings, notarization records, code-signing
  identity and endpoint policy without treating a software assessment as execution
  history.
content_type: Research & Evidence Methods
format: Technical reference and identity reconciliation worksheet
topics:
- Endpoint evidence
- macOS artifacts
- Evidence quality
- Software supply chain
tools:
- Gatekeeper
- Apple notary service
- Code-signing evidence
platforms:
- macOS
artifact_types:
- Application bundle
- Notarization receipt
- Signature assessment
- Policy record
filesystems:
- APFS
methods:
- Software identity reconciliation
- Policy provenance
- Documentary review
level: Intermediate
use_cases:
- Authorized software release evidence review
- Managed endpoint investigation
- Evidence quality assurance
version_scope: Apple Platform Security Gatekeeper guide published December 19, 2024;
  Apple support guidance on macOS Catalina and later default notarization requirement;
  Apple developer notarization documentation retrieved January 1, 2027. Exact endpoint
  behavior requires release-specific validation.
execution_status: Documentation-reviewed reference and fictional identity worksheet;
  no macOS, Gatekeeper, executable, signature, or notarization service tested.
prerequisites:
- Software identity and digests
- macOS evidence fundamentals
- Evidence preservation
related:
- macos-unified-log-archive-coverage
- apfs-snapshots-time-machine-evidence-limits
- sha256-file-manifest-verification
- build-an-evidence-preservation-record
date: '2027-01-01T13:15:01-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:15:01-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/macos-gatekeeper-notarization-policy-evidence/
content_sha256: dfcf97799984ec1b02142d2d5abd57f8302ccc9f79761057e0eb8718c63e0523
---
An organization's examiner receives a preserved macOS application bundle and an administrative record saying that installation was unsuccessful. The bundle appears to have been signed; a separate record says notarization was accepted. Those are useful observations, but they concern different objects, control stages and instants. No single one is proof that the program was safe, that it was opened, or that its execution caused an incident.

This reference covers authorized review of **already preserved** application packages and administrative records. It does not execute a preserved program, resubmit it to Apple, remove security metadata, weaken platform protection, or tell a user how to override an alert. The procedure is particularly useful when a software distributor and a managed Mac fleet maintain separate records and the examiner must reconcile them.

## Separate the software identity and policy decisions

Apple's [Platform Security guide, Gatekeeper and runtime protection](https://support.apple.com/guide/security/gatekeeper-and-runtime-protection-sec5599b66df/web), published December 19, 2024, explains that Gatekeeper checks downloaded software for a recognized developer identity, Apple's notarization assessment and integrity. It distinguishes these checks from ongoing runtime protection. Apple's [software opening guidance](https://support.apple.com/en-us/102445) describes the default notarization requirement beginning with macOS Catalina, as well as online checking for certificate revocation and known malicious content. Treat those documents as baseline vendor semantics, not a promise of identical implementation or alerts across every macOS release.

The following evidence matrix deliberately separates the artifacts:

| Preserved object or decision | Narrow observation | Claim requiring separate evidence |
|---|---|---|
| Distributed archive or disk image | A captured container has a specified digest | Every installed bundle came from that exact container |
| Application bundle signature assessment | Specific assessed bytes meet the tool's recorded signature conditions | The publisher is the person who launched the software |
| Notarization receipt or ticket | Evidence of a review of a submitted software identity | No later malicious behavior or modification |
| Gatekeeper assessment or alert | A control decision or user-visible warning in its context | Complete history of launches or prevention by all controls |
| Device-management policy record | Declared or delivered organizational policy | The precise effective state at the incident instant |
| Process or runtime telemetry | Separate evidence of a recorded process or runtime activity | All operations performed by that executable |

Apple's [developer notarization documentation](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution) emphasizes that notarization is automated security checking, distinct from App Review. The service can issue a ticket, which may be included with distributed software, and the ticket is also made available online for Gatekeeper. A preserved ticket and an online assessment are different evidence objects. The presence of one does not prove the circumstances of a different machine's assessment. Receipt data must be tied to the exact submitted software; a filename or human-readable product version is not sufficient identity.

As a result, the absence of a separately captured ticket is not alone evidence of failed notarization. It might reflect which material was preserved, the distributable format, or the online lookup pathway. Likewise, a valid receipt from the distributor may apply to the earlier release, not the derivative bundle acquired from a Mac.

## Build a preservation and identity map

For each acquired entity, assign an evidence ID and record the native source, collector identity, collection instant with offset, method, hash and any incompleteness. First record the bytes of the container and the acquisition structure; then document the relationships to independent working copies and derived reports. Application bundles are directory structures, so a single digest needs a precise definition of the serialization or file manifest to which it applies.

The evidence map should answer three questions:

1. **What object was supplied by the distributor?** Record release identifier, approved source and separate package hash if available. Preserve the distributor's signing and notarization records with provenance and timestamps. Identify whether the receipt refers to the package, nested bundle or some other submitted object.
2. **What object was assessed on the endpoint?** Preserve the authorized endpoint collection and recorded path, source volume/snapshot identity, bundle membership and metadata where acquired. Document whether capture included the necessary file metadata and related operating-system records, not merely a copied executable.
3. **What policy and trust context applied?** Record macOS release/build, management enrollment and delivered policy evidence where authorized, relevant time and clock uncertainty, and the origin and time of each assessment. An assessment on a present-day examiner workstation does not reconstruct an earlier authorization decision on another Mac.

Use a metadata-preserving, reviewed acquisition method. A secondary transfer or archive extraction may lose metadata or rename or restructure files. A normalized manifest is valuable only if it retains enough provenance to trace a line back to the known acquired object. Do not alter the evidence bundle to make a comparison easier. See [evidence preservation records](/writing/build-an-evidence-preservation-record/) and [APFS snapshot limitations](/writing/apfs-snapshots-time-machine-evidence-limits/) for adjacent acquisition concerns.

## Conduct a documentary review and resolve contradictions

Start from recorded outputs and artifacts already approved for review. Define separately what an integrity assessment says, what a notarization result says, what the OS policy said, and what corroborating runtime evidence says. If a later specialist assessment is necessary, have it performed in an approved isolated workflow with a fresh derivative, validated tools and documented network/trust conditions. Do not rely on the default behavior of an examiner workstation when analyzing potentially active evidence. Notarization and revocation checks can involve remote services; even a read-oriented assessment may therefore fail under isolation or evaluate trust state different from the historical state. Do not transmit preserved software or evidence to a third-party service without authorization, confidentiality and privacy review.

Apple's support documentation describes multiple warning causes, including an inability to verify software, changed or damaged software, detected malicious content and revoked authorization. Similar wording may reflect different reasons and version-specific UI. Take screenshots as supporting records only: preserve source, device, time, context and exact text. A screenshot lacks the full evaluation conditions and may come from a different copy of the bundle.

Compare the candidate observations using an explicit contradiction record:

| Fictional documentary case | Review conclusion | Missing evidence |
|---|---|---|
| Distributor release R1 and endpoint derivative D1 have no documented identity join | Receipt for R1 cannot be directly assigned to D1 | Verified relationship between assessed code and captured bundle |
| Recorded warning at 10:20; policy export made at 15:00 | Export establishes later configuration only | Historical management delivery/acknowledgment or contemporaneous device record |
| Preserved valid signature result and later revocation-related alert | Both observations may be compatible with different times | Signer identity, trust data and exact observed times |
| Notarized release and independent report of unexpected runtime behavior | Notarization does not settle the runtime investigation | Process, application, permitted data and control evidence |
| No matching process event in an incomplete log archive | The queried source does not establish a launch | Coverage review and an independent source where legitimately available |

These are invented teaching cases, not recovered incidents or results of a Gatekeeper run. A reviewer should be able to draw a separate evidentiary arrow for each identity or chronological relationship. Where the identity relation is merely inferred, record exactly why; do not promote it to a documented match.

For log review, preserve the archive identity, coverage and original records, then record the filter and tool version used to construct a derivative. The [macOS unified log archive guide](/writing/macos-unified-log-archive-coverage/) explains why missing events in a supplied archive must not be promoted into broad absence of activity. A control warning, a recorded process launch, independent runtime records and an administrative disposition may concern different events. A process identity may support a device-level observation but is not proof of a person's intent.

## Use a bounded conclusion and a read-only follow-up

A fictional defensible finding could state: "The distributor record for release R1 describes an accepted notarization submission. The preserved endpoint record shows an unsuccessful software assessment at the recorded time. The supplied collection did not establish that the endpoint-assessed code matched release R1, nor did it establish the effective policy and trust conditions at that earlier time." The finding does not assign malicious intent or an individual to a decision.

If the device owner wishes to improve evidence readiness prospectively, preserve approved release identifiers, exact distribution manifests, approved software policy history and independently collected audit coverage in accordance with data minimization and retention requirements. Avoid asking staff to collect software or screenshots through informal channels. Plan a separate authorized benign test for any claim that depends on platform-version behavior, including successful and unsuccessful assessments. Preserve the clean authorized test sources and do not expose real user material.

No native Mac, Gatekeeper operation, signature validation, notarization service interaction or executable run was performed for this documentation-reviewed reference. It is not a control assessment for a particular organization. Legal, incident-response and disclosure decisions require a qualified examiner and appropriate counsel when authorization or evidence scope is uncertain.
