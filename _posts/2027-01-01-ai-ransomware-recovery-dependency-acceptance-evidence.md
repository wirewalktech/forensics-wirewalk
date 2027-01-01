---
title: 'AI-assisted ransomware recovery planning: verify dependency gates before service
  acceptance'
seo_title: AI-Assisted Ransomware Recovery Dependency Acceptance Lab
description: Run an eleven-case synthetic exercise that rejects missing service evidence,
  invented dependencies, omitted prerequisite relationships and cycles in a proposed
  recovery plan.
slug: ai-ransomware-recovery-dependency-acceptance-evidence
date: '2027-01-01T10:15:37-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T10:15:37-05:00'
version: '1.0'
doc_id: WW-F-A-0129
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-ransomware-recovery-dependency-acceptance-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- AI-assisted security
- Backup and recovery
- Incident response
- Evidence quality
tools:
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Service dependency inventory
- Recovery acceptance evidence
- Recovery decision record
filesystems: []
methods:
- Known-answer validation
- Dependency reconciliation
- Recovery readiness assessment
level: Intermediate
use_cases:
- Ransomware readiness
- Examiner training
- Recovery validation
version_scope: 'CPython 3.12.16 on Linux; CISA #StopRansomware Guide, NIST SP 800-184
  (December 2016) and NIST recovery objectives glossary, reviewed January 1, 2027.'
execution_status: Eleven closed synthetic graph cases executed twice with byte-identical
  output; no AI model, actual service, backup product, malware, recovery operation,
  timing or production system tested.
prerequisites:
- Basic business-service dependency concepts
- Python 3.12 for the closed exercise
- Authorized synthetic recovery evidence
related:
- backup-restore-evidence-acceptance
- ai-model-serving-rollback-dependency-evidence
- nist-sp-1800-41-manufacturing-recovery-evidence
- ai-soar-retry-effect-reconciliation
ai_pillar: Security with AI
series_id: D17
content_sha256: f4da7bede3e4fd5703e8407de9deca54d588ec83d748dc6ab32a563eb968f9db
---

A ransomware-readiness exercise assigns an AI assistant the task of summarizing the status of four fictional business services. The assistant sees a successful database restore and recommends declaring the order-processing application recovered. Yet the database also depends on an identity service and configuration catalog, and one prerequisite lacks a verified acceptance record. A completed storage operation does not settle that dependency question.

The method here is a deterministic acceptance gate for reviewing a proposed inventory and recovery-evidence map, including those prepared with AI assistance. It is not a restoration scheduler, malware experiment or automated authorization to bring an infrastructure service online. The supplied exercise is a closed teaching fixture, uses no cloud or backup software, and accepts no external records.

## 1. Separate restore evidence, dependency scope and recovery objectives

[CISA's #StopRansomware Guide, part 1](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf#page=5) recommends keeping protected offline backups of critical data and exercising their availability and integrity. [NIST SP 800-184](https://csrc.nist.gov/pubs/sp/800/184/final), published December 2016, addresses planning, practicing and improving recovery. Neither a green backup job nor a list of prioritized applications by itself establishes that a business function can resume.

There are multiple review gates:

| Gate | Required observation | Insufficient substitute |
| --- | --- | --- |
| Scope | Approved dependency inventory at a defined service boundary and epoch | AI-inferred architecture from component names |
| Local recovery | Defined acceptance evidence for each required component | Backup job success without independently defined checks |
| Dependency acceptance | Required components are eligible under the agreed gate and compatible with one another | A plan that names all services but silently drops one dependency edge |
| Business readiness | Independently verified, approved business-level checks and the responsible owner's decision | A graph that can be ordered without cycles |
| Recovery objectives | Recorded recovery-point and elapsed-time observations against defined targets | AI-generated completion-time prediction |

The [NIST recovery-point objective](https://csrc.nist.gov/glossary/term/recovery_point_objective) describes the target recovery position in time; the [recovery-time objective](https://csrc.nist.gov/glossary/term/recovery_time_objective) concerns the allowed recovery interval. Each target must identify what is being recovered and the event defining its measurement boundaries. An infrastructure dependency graph does not establish how much state would be lost or how long it would take to recover.

For example, a toy business service might have a 60-minute recovery-time objective and a 15-minute recovery-point objective. If a recovery exercise has neither a measured acceptance endpoint nor an independently supported recovery point, both objective comparisons are unresolved even when the graph reports eligibility. These two numbers are fictional example targets, not measurements or recommendations for any particular service.

## 2. Treat the approved dependency graph as independent evidence

Start with an explicitly approved list of components and their mandatory prerequisite relationships. A model may help review a permitted inventory for ambiguities, but its proposed graph should not become the expected graph without owner confirmation. A circular or incomplete list may be valuable for finding questions that an architect must resolve. It is not permission for the model to invent a new bootstrap path, remove an edge, or mark unfamiliar nodes nonessential.

The following fictional teaching graph gives each node a narrow meaning:

| Service label | Mandatory prerequisites in the exercise | Required local evidence in an actual readiness plan |
| --- | --- | --- |
| Identity | None listed | Approved test of applicable identity configuration and authentication |
| Catalog | None listed | Approved inventory and configuration-content checks |
| Database | Identity, Catalog | Engine-consistent restored data and specified compatibility checks |
| Orders | Database, Identity | Business-level acceptance test with the approved recovered state |

"No prerequisites listed" is not an assertion that the real-world equivalent of that service has none. This deliberately tiny abstraction excludes DNS, time, networks, keys, certificates, monitoring and other potential prerequisites. Those belong in an actual service model if required.

Keep the graph and the evidence state separate. The graph states which dependencies must be met under this exercise. The evidence state records only one of three local statuses: verified, failed or unknown. An omitted local record is treated as missing, not verified. A locally verified component is eligible under the toy acceptance rule only when all its listed mandatory prerequisites are also eligible. In an actual service recovery plan the evidence must include compatible versions, security-state and synchronization checks where applicable; the script cannot validate those facts from a status label.

## 3. Run the closed recovery-graph exercise

Download [review_graph.py](/assets/labs/recovery-acceptance-graph/review_graph.py) and the [fixture README](/assets/labs/recovery-acceptance-graph/README.md). The script has no input, service connection, credential access, file-reading interface or external library dependency. It uses a fixed authorized graph, independently specified expected decisions, and Python's standard-library topological ordering to reject cycles.

Run only in an isolated scratch directory:

```sh
python3 review_graph.py
```

The exercise first checks that a submitted fictional graph has the known component inventory, that dependency references point to known nodes and are not duplicated, and that the graph has no cycle. It also checks that the proposed dependency set matches the independently defined graph. Therefore a model suggestion that makes a service appear ready by dropping a prerequisite cannot pass the fixture. Evidence statuses outside the defined vocabulary are rejected, rather than interpreted as equivalent to verified.

The remaining evaluation traverses the accepted graph in an order where prerequisites are considered first. A locally failed node is a local failure. A node with absent or unknown local evidence is missing evidence. For a locally verified node whose dependencies are not eligible, the result is a dependency hold. Only the remaining nodes get the narrow exercise label eligible.

Actual local output (two executions; CPython 3.12.16, Linux):

```text
complete: Catalog=eligible, Database=eligible, Identity=eligible, Orders=eligible
missing-catalog: Catalog=local-evidence-missing, Database=dependency-hold, Identity=eligible, Orders=dependency-hold
database-failed: Catalog=eligible, Database=local-failure, Identity=eligible, Orders=dependency-hold
unknown-identity: Catalog=eligible, Database=dependency-hold, Identity=local-evidence-missing, Orders=dependency-hold
invented-service: graph=unknown-dependency
missing-node: graph=inventory-mismatch
omitted-approved-edge: graph=dependency-set-mismatch
cycle: graph=dependency-cycle
duplicate-edge: graph=duplicate-dependency
invented-status: graph=invalid-evidence-status
extra-evidence: graph=unexpected-evidence
CPython 3.12.16 Linux
PASS: 11 known-answer graph cases
```

The [actual verification transcript](/assets/labs/recovery-acceptance-graph/verification.txt) lists the run output, rerun comparison and file hashes. The test compares each full result mapping to a known expected mapping, not only the number of eligible nodes. For example, in the missing-catalog case both the database and the downstream order-processing service remain on hold even though their own fictional record labels are verified. The missing prerequisite cannot be patched by accepting their local success summaries.

The omitted-edge case is an important contrast to the cycle case. The proposed graph can be acyclic and contain every expected node yet still misrepresent the approved dependency architecture. A topological sort succeeds for such an incorrect graph; the independent exact-edge comparison detects that particular defect.

## 4. Apply the idea to AI-assisted review without connecting infrastructure

For a tabletop or isolated approved analysis, have a reviewer establish the expected inventory and acceptance conditions before comparing the model's suggested graph and statuses. Require a source evidence ID for every proposed dependency, local verification result and unresolved hold. The output should state precisely whether the relationship was observed, independently confirmed or merely hypothesized. If evidence is contradictory, preserve the conflicting records; do not use more confident prose as a tie-breaker.

A useful review record distinguishes both component-level and service-level acceptance. Each row should identify the service, scope epoch, approved dependency IDs, source of each relationship, local criterion, actual result, test artifact, affected restore point, held prerequisites, reviewer and next authorized action. For an incident, the record should also preserve the distinction between evidence preservation and remediation, including any intentionally deferred recovery work.

If a graph fails because of a genuine circular dependency, route it to the designated service owners to define the documented, tested bootstrap or alternate procedure. Do not simply remove the cycle to make the script pass. A disjoint graph can equally be wrong when the underlying inventory is incomplete. The output of a deterministic validator is only as trustworthy as its independently established reference and input evidence.

No actual service may be changed based on the fixture. During a real incident, preserve relevant authorized evidence before recovery actions affect it. Do not restore over the evidence source, bypass authentication, reconnect an unreviewed service or place backup credentials or sensitive data into a model. The designated incident and service owners determine whether and how to proceed using approved recovery procedures.

## Primary references and limitations

- [CISA #StopRansomware Guide, part 1, preparation guidance](https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf#page=5).
- [NIST SP 800-184, Guide for Cybersecurity Event Recovery](https://csrc.nist.gov/pubs/sp/800/184/final), December 2016.
- [NIST recovery-point objective](https://csrc.nist.gov/glossary/term/recovery_point_objective) and [recovery-time objective](https://csrc.nist.gov/glossary/term/recovery_time_objective) glossary entries.
- [Python 3.12 graphlib](https://docs.python.org/3.12/library/graphlib.html), topological ordering and cycle handling.

Reviewed January 1, 2027. The fixture tests eleven graph and decision conditions, not real restoration, actual recovery time, state compatibility, a model's accuracy, an AI product's benefit or the correctness of any supplied evidence status. It does not discover extra real dependencies absent from its fixed reference. See [backup restore evidence acceptance](/writing/backup-restore-evidence-acceptance/) for a complementary local content-completeness test and [AI model-serving rollback evidence](/writing/ai-model-serving-rollback-dependency-evidence/) for application-release dependency reconciliation.
