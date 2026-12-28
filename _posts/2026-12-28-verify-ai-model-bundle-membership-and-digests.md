---
title: "AI model supply-chain verification: check the entire bundle before relying on its provenance"
seo_title: "AI Model Supply Chain Security: Bundle Inventory and SHA-256 Verification"
description: "Verify model-release membership and individual file digests with an inert offline fixture; distinguish inventory matches from authenticated supplier provenance and deployment safety."
slug: verify-ai-model-bundle-membership-and-digests
date: '2026-12-28T10:43:00-05:00'
revised: '2026-12-28'
last_modified_at: '2026-12-28T10:43:00-05:00'
issued: '2026-12-28'
version: '1.0'
doc_id: WW-F-A-0029
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/verify-ai-model-bundle-membership-and-digests/
content_type: Technical Guides
format: Reproducible lab
topics: [AI security, Software supply chain, Evidence preservation, Tool validation]
tools: [Python, sha256sum]
platforms: [Cross-platform, Linux]
artifact_types: [Model bundle inventory, Digest manifest, Build provenance, Verification record]
filesystems: []
methods: [Working-copy verification, Known-answer comparison, Supply-chain review]
level: Intermediate
use_cases: [AI model release assurance, AI application security review, Defensive security engineering]
prerequisites:
- Basic file integrity and cryptographic digest concepts
- Familiarity with model components and dependency versioning
- Python 3.12 for the offline synthetic exercise
version_scope: "SLSA approved v1.2 Build Provenance and Verifying Artifacts; CPython 3.12.16 on Linux x86_64 and GNU sha256sum for the synthetic fixture."
execution_status: "Two local process executions returned identical transcripts covering nine known-answer cases over inert text; anchors independently computed with sha256sum. No model weights, model loader, supplier signature, provenance attestation, software install or deployment was evaluated."
ai_pillar: Security of AI
series_id: A09
related:
- build-an-evidence-preservation-record
- ai-application-threat-model-trust-boundaries
- ai-agent-least-privilege-approval-controls
- ai-training-dataset-lineage-release-evidence
content_sha256: 55ee794f03a650e8c69b23acd6bdf8a3e459da1b3ec48f616c3a8ee1d68c639f
---

A model release may include far more than a single weights file. A tokenizer, vocabulary, architecture configuration, generation settings, fine-tuning adapter, serving image or permitted runtime extensions can change how the model behaves. Some are separate published artifacts with their own release histories. If a team compares only a digest for one large file, it may not have verified the actual release that its application expects to consume.

A review should first answer exactly what was received and what was expected. It must then ask whether the expected identity was established independently, whether any provenance applies to that material, and whether the approved runtime can consume it safely. These are separate acceptance questions.

The following guide teaches a byte-inventory check using a deliberately inert three-file bundle. It does not download or load a model, inspect an untrusted package, execute a deserializer or validate a real supplier.

## 1. Resolve the release boundary before checking byte integrity

Begin with the serving or training use case and a controlled list of required artifacts. The term "model" may refer to an abstract family, a fixed checkpoint, several files, or a containerized service. A label alone may not identify the deployed material.

| Release component | What to pin or record | Important scope issue |
| --- | --- | --- |
| Base checkpoint | Repository identity, immutable revision, shard set, digest for each member or verified package identity | Checking one shard does not cover the others |
| Architecture and tokenizer configuration | Exact configuration files and vocabulary/tokenizer assets | These affect interpretation of weights and input tokens |
| Adaptation or conversion | Base checkpoint identity, adapter/conversion tool version and resulting output identities | A derived output needs its own evidence |
| Supporting software | Serving runtime, dependency versions, container image identity if applicable | Runtime behavior may differ even with unchanged weights |
| Release policy | Intended model revision, accepted formats/components and independent approval references | Valid bytes are not release authorization |
| Provenance and validation artifacts | Expected producer/builder identity, applicable signed statements, test revision or approved exception | A statement about a different artifact cannot support this one |

Some items are operationally selected after obtaining the checkpoint; document them as a separate deployment configuration rather than silently attributing them to the checkpoint publisher. External model services may not expose the exact artifacts at all. Record the provider-observable version, documented limitations and unresolved evidence boundary rather than claiming direct file or build verification.

A byte digest also cannot establish the actual data used during training. Keep dataset release and processing associations separate from model artifact identity; see [dataset lineage and release evidence](/writing/ai-training-dataset-lineage-release-evidence/) for that question.

## 2. Use independent expected values and authentic provenance

If a supplier publishes a file and a checksum beside it, both values can travel through the same distribution mechanism. A matching checksum is useful for identifying incorrect transfer or substitution relative to that reference. It does not, by itself, establish that the reference was independently authenticated or that the publisher was authorized.

The [SLSA v1.2 Build Provenance specification](https://slsa.dev/spec/v1.2/build-provenance) describes provenance identifying build outputs, the build definition, available resolved dependencies and the builder identity. Its companion [artifact-verification guidance](https://slsa.dev/spec/v1.2/verifying-artifacts) distinguishes validating the provenance signature against configured trust roots, matching the statement's subject to the actual artifact digest, and comparing the represented build process with expected values. These specifications address software supply-chain integrity. A deployment might apply them to relevant model artifacts and supporting software, but a software-build attestation does not automatically prove the completeness of AI training data, quality or model behavior.

Maintain a policy reference outside the unreviewed bundle. A real consumer should establish the expected source, builder/signer trust relationship, applicable attestation type, subject identity, relevant build process and configuration. Apply the currently approved verification method for the supplier and artifact format, and record exactly which claims were checked and which were unavailable. A signature that verifies against an unapproved signer, or a statement whose subject refers to another release, does not satisfy that policy.

The independent reviewer should retain the exact artifact identity and provenance reference and disclose where the chain relies on a third party. Neither this article nor a successful signature check establishes that the producer's upstream dependencies were all trustworthy. The SLSA verification guidance discusses additional recursive dependency checks when dependency information is available. Incomplete dependency evidence remains incomplete; don't inflate the result to a comprehensive supply-chain guarantee.

Do not run a loader merely to determine whether a bundle is trustworthy. File structure inspection, package extraction and deserialization may themselves require hardened, purpose-specific controls. A real workflow should use approved handling for untrusted artifacts, read-only or immutable material where possible, bounded tools, least privilege, no uncontrolled execution or network access, and an independently defined exception path. This lab is confined to plain inert text and does not supply a package-extraction or model-loading procedure.

## 3. Compare membership and bytes as separate assertions

A release inventory normally needs to define the expected member identity and type in addition to the digest. Comparing only hashes for members found in both inventories leaves unanswered whether the intended bundle is complete or contains an unlisted member.

For a flat three-file exercise the rule can be small: exact expected filenames, regular file types and expected SHA-256 digest equality. In a real tree, first define whether directory entries, symbolic links, special files, companion manifests, archive member paths, case sensitivity, Unicode normalization and permissions are in scope. Different packaging conventions may need separate rules for archive bytes and the contents extracted by an approved process. Do not assume that they yield the same digest or are interchangeable forms of evidence.

Calculate digest values over defined bytes, not decoded, normalized or displayed text. For instance, changing newline encoding can alter a byte digest even though the displayed text looks the same. The discrepancy calls for explanation rather than a presumption that some adversary changed the file.

Member order in a directory enumeration is not a property in this toy contract. If a production bundle's ordering has meaning, define and check that ordering separately.

## 4. Run nine known-answer cases using inert text

Download the [Python exercise](/assets/labs/model-bundle-inventory/check_model_inventory.py), [lab notes](/assets/labs/model-bundle-inventory/README.md) and [recorded stdout](/assets/labs/model-bundle-inventory/observed-run.txt) into a new disposable training directory. The program uses the Python 3.12 standard library, including [hashlib](https://docs.python.org/3.12/library/hashlib.html), and creates its own short-lived temporary directories containing known byte strings.

The expected inventory is intentionally fabricated. Initial reference digests were calculated independently with GNU sha256sum, using these original text values (all include a final newline):

```sh
printf 'schema=demo-1\n' | sha256sum
printf 'red\nblue\n' | sha256sum
printf 'not model weights\n' | sha256sum
```

They correspond to these synthetic files:

| Member | Meaning in the exercise |
| --- | --- |
| settings.txt | Inert configuration stand-in |
| labels.txt | Fictional vocabulary stand-in |
| weights-placeholder.txt | Text explicitly saying it is not model weights |

The script makes fresh copies of the base fixture per case; the reference values are fixed in the code and are not generated from the later candidate directories. The known answers were specified before the case classifications. Read the source and run:

```sh
python3 check_model_inventory.py
python3 check_model_inventory.py > fresh-run.txt
diff -u observed-run.txt fresh-run.txt
```

Use a fresh transcript filename. Actual local stdout recorded December 28, 2026:

```text
Runtime: CPython 3.12.16; Linux x86_64
PASS: baseline: INVENTORY_MATCH
PASS: different_order: INVENTORY_MATCH
PASS: configuration_changed: DIGEST_MISMATCH: settings.txt
PASS: labels_changed: DIGEST_MISMATCH: labels.txt
PASS: missing_member: MEMBER_SET_MISMATCH: missing=weights-placeholder.txt; unexpected=-
PASS: unexpected_member: MEMBER_SET_MISMATCH: missing=-; unexpected=notes.txt
PASS: renamed_member: MEMBER_SET_MISMATCH: missing=labels.txt; unexpected=label.txt
PASS: directory_not_file: UNSUPPORTED_TYPE: labels.txt
PASS: line_endings: DIGEST_MISMATCH: labels.txt
9/9 known answers matched.
Inert text only; no model loaded, signature checked or deployment authorized.
```

The author ran the fixture twice in fresh Python processes; the complete transcripts were byte-identical. Two cases matched the inventory. Seven deliberately constructed variants returned the specified mismatch or unsupported-type result. The program exits nonzero if any classification differs.

The script assumes a stable, lab-controlled, flat file directory without concurrent modification. It checks types and then opens files by path; it is not hardened against races or arbitrary package content. It has no external directory input and inspects only the harmless files it constructs. The exercise does not test signature validation, parser safety, actual model loading, supply-chain controls, attack detection, throughput or security of a production artifact store. No production deployment occurred. The temporary directories are removed automatically, and the only retained output from the displayed commands is the transcript in your training location.

## 5. Separate inventory results, provenance results and operational acceptance

A careful reviewer should be able to explain why a byte match does or does not satisfy the proposed release conditions. The following decision table is an original educational proposal, not an executed supplier check.

| Observed result | Disposition |
| --- | --- |
| All expected bytes and members match; provenance unavailable | Identity verified relative to the selected inventory; provenance unresolved, no automatic acceptance |
| Inventory mismatch | Preserve difference details and withhold the candidate from the release process |
| Byte match, but attestation applies to another artifact | Inventory match may still stand; attestation does not establish provenance for this release |
| Applicable attestation validates under an approved trust policy | Record the checked claims; continue to separate artifact-format, dependency and behavior reviews |
| Producer identity or necessary dependency evidence unresolved | Record the gap and require the appropriate authorized review |
| Verified identity and provenance, but unacceptable runtime safety or quality | Withhold relying on that configuration, regardless of valid hashes |

Document exactly which digest algorithm, encoding, byte count, manifest identity, membership rules, bundle/tool version and time basis were used. Include the evidence reference to each provenance result and the policy revision governing the accepted supplier, builder and release. A single passing overall status should not conceal unverified components. When an upstream model or adapter is changed, recalculate and revalidate the applicable identity and association rather than treating the old assessment as transferable.

In a controlled release procedure, stage a candidate without switching the active deployment, review the results and obtain approval under the applicable existing policy. Establish a rollback and availability plan before deployment. If the candidate differs from the approved inventory or an essential verification fails, retain the approved diagnostic record and continue using the independently accepted release or pause the affected operation under the established incident/availability procedures. Never silently replace approved material with unverified content to achieve an apparently successful deployment.

## 6. Form the evidence claim at the appropriate level

A sound report might establish that, for a specified copy and selected inventory, three named members were identical at the time of examination. For a real release it might separately document that an applicable attestation was verified under a named policy and trust relationship. It should not extend that result to statements that every dependency was safe, a particular person made the release, no vulnerable behavior exists or a training set was lawfully obtained.

A digest difference demonstrates a difference relative to the chosen expected bytes; it does not establish who changed the bytes, why a change happened or how a model would behave if they were loaded. Record observed differences separately from competing explanations and maintain preservation boundaries for actual investigations. Do not send confidential artifacts, private policy records, model weights or case evidence to this publication. Consult qualified examiners and organizational security owners for actual assessments and counsel where legal questions arise.

## Primary references and scope

Reviewed December 28, 2026:

- SLSA, [Build: Provenance, v1.2](https://slsa.dev/spec/v1.2/build-provenance), approved specification, provenance model and schema.
- SLSA, [Build: Verifying artifacts, v1.2](https://slsa.dev/spec/v1.2/verifying-artifacts), approved specification, signature/subject/trust checks and expected-value comparison.
- Python 3.12, [hashlib documentation](https://docs.python.org/3.12/library/hashlib.html), SHA-256 objects and incremental byte hashing.

The inventory contract, inert files and test classifications are original educational materials. No actual model, supplier, signed attestation or deployment was verified, and no SLSA level is claimed.
