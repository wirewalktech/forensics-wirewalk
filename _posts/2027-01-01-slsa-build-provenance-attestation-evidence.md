---
title: 'SLSA build provenance evidence: match artifact identity, trusted builder and
  release expectations'
seo_title: SLSA v1.2 Build Provenance and Attestation Evidence Review
description: Review software artifact provenance against a preserved subject digest,
  authenticated builder and versioned build policy, with a fictional acceptance worksheet.
slug: slsa-build-provenance-attestation-evidence
date: '2027-01-01T09:17:55-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T09:17:55-05:00'
version: '1.0'
doc_id: WW-F-A-0115
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/slsa-build-provenance-attestation-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Software supply chain
- Evidence quality
- Cryptographic integrity
- Security engineering
tools:
- SLSA
- in-toto attestation
- Evidence worksheet
- SHA-256
platforms:
- Cross-platform
artifact_types:
- Build provenance statement
- Attestation envelope
- Build policy
- Artifact digest
- Verification record
filesystems: []
methods:
- Policy reconciliation
- Provenance interpretation
- Source scope assessment
level: Advanced
use_cases:
- Software provenance review
- Release acceptance
- Evidence readiness
version_scope: SLSA specification v1.2 approved Build Provenance and Verifying Artifacts
  documents reviewed January 1, 2027; the defined build predicate URI remains https://slsa.dev/provenance/v1.
execution_status: Documentation-reviewed defensive methodology and fictional verification-outcome
  tabletop. No attestation signing, verification tool, software build, repository,
  external service, cryptographic test or runtime examined.
prerequisites:
- Cryptographic integrity concepts
- Authorized evidence handling
- Basic software build and release terminology
related:
- oci-image-digest-provenance-graph-evidence
- sha256-file-manifest-verification
- ai-training-dataset-lineage-release-evidence
- build-an-evidence-preservation-record
content_sha256: a961976aa21580e7d42de3ac5bcea6b70b37138d80d82146714beb5c8656a164
---

A build attestation is evidence that can aid a release investigation, but its mere availability is not the end of verification. Consider a binary whose digest matches a stated subject and an attestation envelope with a valid signature. The build may still be outside the relying party's approved source, platform or parameter policy. Alternatively, the provenance may be unavailable even when other evidence strongly supports the release history. These are different findings.

This reference concerns already authorized, preserved software release specimens, not trust-policy circumvention or execution of untrusted software. No repository, service, build system or signing key is required for the exercise. It extends the [OCI digest and descriptor evidence guide](/writing/oci-image-digest-provenance-graph-evidence/): verifying an artifact graph and verifying how a software artifact was built are related but separate.

## 1. Separate four propositions

The approved [SLSA v1.2 Build Provenance specification](https://slsa.dev/spec/v1.2/build-provenance) describes an attestation of a build platform producing software artifacts from a recorded build definition. The predicate type in the in-toto attestation framework is the URI `https://slsa.dev/provenance/v1`; do not require a predicate value ending in v1.2 merely because that is the specification edition consulted here.

The reviewer should distinguish four independent questions:

| Proposition | Relevant evidence | What remains unresolved |
| --- | --- | --- |
| These are the intended artifact bytes | Preserved object and digest under an independently established identifier | Who built or deployed them |
| The purported attestation applies to this object | Statement subject and its digest, checked against the exact bytes | Whether its claims are trustworthy |
| The attestation came from an acceptably trusted builder | Authenticated envelope and identity compared with configured roots of trust | Whether the build met release-specific expectations |
| This build meets the relying party's policy | Versioned expectations and verified build definition and identities | Runtime deployment and behavior |

The [SLSA v1.2 artifact verification guide](https://slsa.dev/spec/v1.2/verifying-artifacts) ties confidence to the relying party's configured trust relationship, verifies the provenance signature, checks that the subject digest matches the artifact, and compares recorded build parameters against expected values. The trust policy is not a claim that an untrusted artifact can establish by itself.

Preserve the original attestation envelope and any independently authorized verification receipts; preserve the artifact bytes separately. Do not execute an artifact or disclose signing material in order to review its provenance. A filename, apparent project logo, release tag or checksum embedded only inside the same untrusted delivery is inadequate as independent policy evidence.

## 2. Identify the meaning of the fields before deciding

The Build Provenance schema distinguishes information about the intended execution from information about the particular build run. Record the exact predicate type, version scope and schema-validation result if available. These fields help organize the review:

| Field | Evidence purpose |
| --- | --- |
| Statement subject | Associates the attestation with a named artifact and its digest |
| buildDefinition.buildType | Identifies the build-definition type whose parameter semantics must be understood |
| buildDefinition.externalParameters | Identifies the externally provided build inputs to compare with the approved policy |
| buildDefinition.resolvedDependencies | Describes resolved inputs to the build, to the extent recorded |
| runDetails.builder.id | Identifies the claimed build platform, whose identity must be checked under the actual trust policy |
| runDetails.metadata | Records build execution metadata when supplied; inspect the precise field semantics |

These are not substitutes for an independent trust configuration. A valid JSON structure or displayed builder identifier does not authenticate that identifier. The specification treats external parameters as untrusted inputs to verification. Unknown or unapproved values should not be silently normalized into a passing policy result.

Where the evidence is retained across time, distinguish the exact verifier version and policy used when the release was accepted from a decision made under today's rules. A changed policy might reach a different result for the same attestation without either result being an error. Retain both decisions and the reason for the difference.

## 3. Dependencies and source expectations

A build's approved source reference may be defined by a canonical repository and independently expected immutable revision. Use the source representation and parameter semantics defined by the particular build type. A broad claim such as a project name or release number does not establish the exact source input.

The v1.2 Build Provenance model discusses resolved dependencies, but the resulting record should not automatically be treated as an exhaustive inventory of software components present in the produced artifact. A build dependency, a delivered constituent and a runtime dependency occupy different scopes. Recursively evaluating dependency provenance is presented in the verification guide as an optional further step; a missing or out-of-scope dependency attestation requires a documented limitation, not a guess.

An organization may separately require a reviewed component inventory, a source acceptance decision, a build attestation and a deployment record. Compare each on the basis of its intended scope. For example, provenance indicating approved source and build parameters is not a demonstration that the artifact is free of defects or that any running workload corresponds to it.

## 4. Fictional acceptance worksheet

The following teaching policy is deliberately invented, abbreviated and not a SLSA verifier configuration. An independent release record names artifact A and expected builder B, build type T, source revision R and allowed build-parameter set P. The corresponding trust policy has a dated, authorized root of trust. Assume the analyst receives documented observations from an appropriately configured verifier; the lesson does not generate or cryptographically verify any signature.

| Case | Preserved observations | Bounded worksheet decision |
| --- | --- | --- |
| 1 | Signature trusted under policy; subject digest matches A; B, T, R and P match | Meets the stated fictional release checks; deployment remains unverified |
| 2 | Trusted signature, but subject digest identifies another artifact | Do not apply the attestation to A |
| 3 | Subject matches A; displayed builder is B; envelope authenticity is unverified | Builder trust not established |
| 4 | Signature and subject match; recorded build inputs do not match the independent release expectation | Policy mismatch; authentic provenance need not establish approval |
| 5 | All stated release checks pass; no independent deployment record | Build-policy acceptance only; runtime state unknown |
| 6 | Build provenance is missing, or retained evidence cannot be validated | Insufficient provenance for these checks; not proof of malicious software |

No case here establishes a SLSA Build level. That requires the appropriate platform, provenance and trust requirements and the configured assessment, not a count of matching worksheet fields. Case 6 should not be conflated with case 4: absence of evidence and observed mismatch have different meanings and require different next questions.

For training, ask another reviewer to classify each case from the displayed observations alone, then compare decisions. A disagreement should point to a missing assumption or unclear policy, not an invented verifier result.

## 5. Preserve a reproducible review record

A release decision should include the exact evidence IDs and hashes for the preserved artifact and envelope; subject selection; builder authentication result; policy and verifier version; expected versus observed source revision, build type and external parameters; dependency coverage disposition; and a separate result for any runtime correspondence. Note any evidence that was not available. Retain the clock semantics, time of verification and the distinction between all observed data and derived conclusions.

If a claim requires independent corroboration from a CI system, package ecosystem or deployment logs, request scope-limited already authorized evidence. Do not log into operational build services, run software, change trust policies or request private keys as a shortcut. A case requiring such actions belongs under an approved examination or operational plan, beyond this classroom review.

A defensible report can conclude that a particular attestation matched a preserved artifact and satisfied documented release expectations under specified trust conditions. It should not imply complete software safety, verified deployment, source authorship or person attribution. An approved software release still needs appropriate security, testing and operational acceptance controls.

## Source notes

- [SLSA v1.2: Build Provenance](https://slsa.dev/spec/v1.2/build-provenance), approved specification; subject/predicate model, build definition, run details and builder identity.
- [SLSA v1.2: Verifying artifacts](https://slsa.dev/spec/v1.2/verifying-artifacts), approved specification; configured trust roots, signature, artifact matching, build expectations and optional recursive dependency checks.

Both sources reviewed January 1, 2027. The worksheet is original fictional teaching material, not an executed signature or tool test, a platform assessment or a vendor review.
