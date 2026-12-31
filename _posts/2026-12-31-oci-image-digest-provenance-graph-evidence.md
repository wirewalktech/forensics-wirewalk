---
title: 'Container image evidence: distinguish OCI index, manifest, blob and provenance
  identities'
description: Verify the scope of OCI container-image descriptors and separate exact
  byte integrity, graph membership, release provenance and evidence of runtime selection.
slug: oci-image-digest-provenance-graph-evidence
date: '2026-12-31T07:53:00-05:00'
revised: '2026-12-31'
last_modified_at: '2026-12-31T07:53:00-05:00'
issued: '2026-12-31'
version: '1.0'
doc_id: WW-F-A-0057
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/oci-image-digest-provenance-graph-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Container evidence
- Cloud evidence
- Evidence quality
- Software supply chain
tools:
- SHA-256
- Python
- OCI descriptors
platforms:
- Linux
- Cross-platform
- Kubernetes
artifact_types:
- Image index
- Image manifest
- Blob descriptor
- Release provenance
filesystems: []
methods:
- Digest validation
- Membership comparison
- Coverage assessment
level: Intermediate
use_cases:
- Container release evidence
- Software provenance review
- Defensive security engineering
prerequisites:
- Evidence preservation and authorized source-handling concepts
- Basic familiarity with the relevant platform and log or artifact formats
- An isolated training environment or fictional records for the exercise
version_scope: OCI Image Specification and Distribution Specification v1.1.1; CPython
  3.12.16 on Linux x86_64; source material reviewed December 31, 2026.
execution_status: Two fresh local fixture runs matched byte for byte across nine known-answer
  cases; no image, registry, archive, runtime, signature, cloud service or production
  system tested.
related:
- verify-ai-model-bundle-membership-and-digests
- kubernetes-audit-event-stage-evidence
- build-an-evidence-preservation-record
content_sha256: ad6eaa0c1288d40b80caf5c585181c8d14520e95d629c0ef77aee71e22457583
---

A container deployment record can contain a tag such as release-7, an image-index digest, a manifest digest, a configuration digest or an identifier supplied by a runtime. All can be useful evidence, but they identify different things. A digest establishes correspondence to bytes under a specified algorithm; it does not by itself establish who built those bytes, whether the build is trusted, or whether a workload actually ran.

This reference uses the OCI Image Specification v1.1.1 and Distribution Specification v1.1.1. It concerns already authorized evidence of a software release, not registry discovery, building or executing images. The local exercise hashes inert text in memory and does not construct a runnable image.

## 1. Record the exact object you intend to identify

The OCI [content descriptor](https://raw.githubusercontent.com/opencontainers/image-spec/v1.1.1/descriptor.md) associates a target object's media type, digest and byte size with a reference to that object. The digest is computed over the referenced content, not the human-readable tag or a reserialized approximation. Compare bytes as provided through the approved preservation workflow. A JSON parser that sorts keys or changes whitespace can produce semantically equivalent JSON with different bytes and a different digest.

The [OCI image index specification](https://raw.githubusercontent.com/opencontainers/image-spec/v1.1.1/image-index.md) describes an index whose descriptors reference image manifests, often for different operating system/architecture combinations. The [image manifest specification](https://raw.githubusercontent.com/opencontainers/image-spec/v1.1.1/manifest.md) describes a configuration object and ordered layer descriptors. The [image configuration specification](https://raw.githubusercontent.com/opencontainers/image-spec/v1.1.1/config.md) distinguishes layer DiffIDs (uncompressed layer-tar digests) from the digest of a potentially compressed distribution blob.

| Recorded identifier | Question it can help answer | Not established by the identifier alone |
| --- | --- | --- |
| Registry tag | Which reference was recorded at a time | Immutable byte identity |
| Index digest | Which index bytes are identified | Which child platform was selected |
| Image manifest digest | Which manifest bytes are identified | Whether every referenced object was obtained and checked |
| Config digest | Which configuration bytes are identified | Which exact manifest or complete image was executed |
| Layer descriptor digest | Which referenced blob bytes are identified | Identity of the corresponding uncompressed representation without separate validation |
| DiffID | Which uncompressed layer-tar bytes are identified | Digest of the compressed distribution blob |

A tag is a named reference, not an integrity guarantee. An index digest and one of its child manifest digests are not expected to be equal. The same conceptual release may include multiple child manifests. A platform-specific resolution may depend on the actual runtime and image-selection context; preserve the selected platform, selected descriptor and evidence for selection. Do not substitute a different architecture simply because its tags match.

## 2. Establish closure over the relevant descriptor graph

An authorized export might preserve a top-level manifest but omit one or more referenced objects. A verified digest of the manifest cannot prove that the examined archive contains the expected configuration or all layers. Validate the graph for the required examination scope.

Begin with the exact index or manifest bytes and trusted expected digest from the approved release record. For each required reference, preserve and check the descriptor's media type, declared size and digest against the actual authorized object. Record missing, unsupported or inconsistent references rather than assuming that a different object can replace one. If a scope intentionally includes only one platform, say so; do not report an entire multi-platform index as fully verified.

Record the original serialized bytes, source reference, retrieval/transfer context, tool version and object identity separately. Preserve a chain-of-custody manifest maintained outside the container image. Recheck the original source hash after transforming, interpreting or reviewing a derivative.

OCI content verification does not require executing a container. Examination of layers can involve complex archive semantics; never unpack untrusted content into an ordinary working environment or execute its entrypoint. Qualified analysts should use separately authorized isolation, safe archive handling and resource controls. This article avoids extraction or runtime instructions.

## 3. Distinguish content integrity, signature policy and deployment observations

There are three independent questions:

1. **Integrity:** Does each preserved object's digest correspond to the intended bytes? Does the checked membership agree with the required descriptor graph?
2. **Provenance and trust:** Is a relevant signed assertion bound to the exact subject digest? Does it validate under the relying party's required trust policy, including the approved issuer or signer and appropriate time or transparency context?
3. **Deployment:** Is there an independent record that the particular image was selected or executed in the examined workload, environment and interval?

The [OCI Distribution Specification v1.1.1](https://raw.githubusercontent.com/opencontainers/distribution-spec/v1.1.1/spec.md) describes content distribution and discovery of referrers associated with a subject digest. The presence of a referrer is not itself proof of authorization, cryptographic signature validity or the truth of an assertion. A provenance document may refer to an index, a manifest or another subject; compare that subject and expected policy explicitly. Do not treat a signed claim about one object as a claim about any object with a similar tag.

Record signature-verifier version and trust-policy version separately, including any absence of certificate, transparency or other required verification inputs. A byte-identical artifact may still have an unsafe origin. An absent attestation in an incomplete export is not proof that none exists; a successful verifier result is meaningful only with its actual validation scope.

The [Kubernetes audit evidence method](/writing/kubernetes-audit-event-stage-evidence/) discusses why a successful orchestration API request alone does not establish subsequently executed workload state. Corroborate actual selected child image and runtime identity with authorized workload and runtime observations. Avoid equating platform-specific runtime image identifiers with a manifest digest until their semantics are independently documented.

## 4. Offline digest and membership exercise

The [downloadable script](/assets/labs/oci-digest-evidence/check_descriptor.py) represents a descriptor as a size plus a SHA-256 digest and checks only those two properties over fabricated byte strings. It contains two JSON strings with equivalent parsed values but different bytes. None represents a valid OCI artifact. The test demonstrates why byte correspondence and closure of even a small declared inventory need separate checks.

Save the script and [recorded output](/assets/labs/oci-digest-evidence/observed-run.txt) in a new training directory. It requires only Python's standard library and writes nothing. No registry, network, container tool, image parser or trust store is accessed.

```sh
python3 check_descriptor.py
python3 check_descriptor.py > fresh-run.txt
diff -u observed-run.txt fresh-run.txt
```

Use a fresh filename; the runtime header may differ on another computer. The shell redirection creates only the transcript. Delete the local copies when finished.

The following transcript is from an actual local execution on December 31, 2026:

```text
Runtime: CPython 3.12.16; Linux x86_64
PASS: exact object: True
PASS: semantic JSON equality: True
PASS: serialized JSON differs: False
PASS: incorrect size: False
PASS: different bytes same length: False
PASS: complete inventory: True
PASS: missing member: False
PASS: wrong member bytes: False
PASS: unexpected member: False
Verified 9 known answers; no OCI image, runtime, registry or signature tested.
```

The two fresh processes produced identical stdout. The result demonstrates exact byte checks over inert synthetic objects and the stipulated inventory rule. The exercise deliberately does not parse actual descriptors, handle digest negotiation, validate an OCI graph, verify signatures, check platform selection, parse archives or verify a deployment. Its strict equality rule for fictional inventory membership is not a general OCI conformance rule.

## 5. Prepare an auditable release comparison

For a reviewed software release, a decision worksheet should list the expected and observed top-level media type and digest, source/revision record, required platform manifest, selected platform evidence, required configuration and layer object descriptors, each validation result, coverage and exceptions. Use separate fields for signature/trust decision and runtime evidence identity. Unknown values should remain unknown.

Report the highest level you can verify: metadata only, selected manifest bytes, selected-platform graph, or an explicitly verified multi-platform graph under a defined checker. The absence of an object prevents a complete-graph statement but does not prove runtime failure; the expected object may have existed outside the preserved export. A valid configuration object cannot resolve the provenance or execution concerns by itself.

This is educational evidence methodology. Do not use it to acquire unrelated registries, extract real secrets or run an unknown image. Obtain approved handling and consult qualified examiners and counsel about actual disputed evidence.

## Primary references

Reviewed December 31, 2026:

- OCI Image Specification v1.1.1: [descriptor](https://raw.githubusercontent.com/opencontainers/image-spec/v1.1.1/descriptor.md), [index](https://raw.githubusercontent.com/opencontainers/image-spec/v1.1.1/image-index.md), [manifest](https://raw.githubusercontent.com/opencontainers/image-spec/v1.1.1/manifest.md) and [configuration](https://raw.githubusercontent.com/opencontainers/image-spec/v1.1.1/config.md).
- OCI Distribution Specification v1.1.1, [distribution and referrers](https://raw.githubusercontent.com/opencontainers/distribution-spec/v1.1.1/spec.md).
- Related [preservation-record method](/writing/build-an-evidence-preservation-record/) and [AI bundle membership and digests](/writing/verify-ai-model-bundle-membership-and-digests/) for a different artifact type.

The synthetic exercise is original and locally executed; all product-level procedures are documentation-reviewed only.
