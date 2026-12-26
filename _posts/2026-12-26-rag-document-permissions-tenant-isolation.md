---
title: "RAG security: verify document permissions, tenant isolation and revocation"
seo_title: "RAG Security: Document ACLs, Tenant Isolation and Revocation"
description: "Design authorization for retrieval-augmented generation and verify document and chunk access, stale index permissions, and tenant separation with a reproducible offline Python lab."
slug: rag-document-permissions-tenant-isolation
date: '2026-12-26T10:42:00-05:00'
revised: '2026-12-26'
last_modified_at: '2026-12-26T10:42:00-05:00'
issued: '2026-12-26'
version: '1.0'
doc_id: WW-F-A-0017
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/rag-document-permissions-tenant-isolation/
content_type: Technical Guides
format: Reproducible lab
topics:
- AI security
- Retrieval-augmented generation
- Identity and access management
- Evidence quality
tools: [Python, SHA-256]
platforms: [Cross-platform, Linux]
artifact_types: [Source document metadata, Indexed chunk metadata, Authorization decision record, Retrieval context]
filesystems: []
methods: [Access control validation, Known-answer comparison, Coverage assessment, Version verification]
level: Intermediate
use_cases: [AI application security review, Tenant isolation, Defensive security engineering]
prerequisites:
- Basic identity and document access-control concepts
- Understanding of the role of retrieval in a language-model application
- Python 3.12 for the supplied offline synthetic training exercise
version_scope: "OWASP LLM08:2025 Vector and Embedding Weaknesses; Microsoft Foundry IQ (Azure AI Search) documentation including REST API 2026-10-01, reviewed December 26, 2026; CPython 3.12.16 on Linux x86_64 for the synthetic lab."
execution_status: "Two actual fresh local fixture runs, byte-identical output, 16 known-answer context-selection cases. No model, vector database, provider API, real authentication or live document repository tested."
ai_pillar: Security of AI
series_id: A04
related:
- ai-application-threat-model-trust-boundaries
- ai-agent-least-privilege-approval-controls
- ai-assisted-forensic-triage-evidence-review
- build-an-evidence-preservation-record
content_sha256: 51ce4c0819fa83a8182a17e76f6ed059ed6e30487330731d6232bdc1afb2ca75
---

Retrieval-augmented generation (RAG) connects a model to a body of external material. A search stage finds passages, often called chunks, and the application supplies some of them as context for a generated answer. The additional context can improve relevance. It also creates a new boundary: a search service that can read an entire organization's index must not make all that information available to every user of the assistant.

Consider an internal knowledge assistant shared by engineering and legal operations. A contract stored in one team's repository is not made available to the other team merely because its text is relevant to a question. Search relevance and access authorization are different decisions. Relevance must never override a denial.

This reference describes how to accept or reject a retrieval context against authorized scope. The accompanying local lab uses only fabricated metadata and scores. It does not test an actual model, database, cloud provider or production repository.

## 1. Locate the authority, not just the search index

[OWASP LLM08:2025, Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/), discusses confidentiality risks in shared retrieval environments and distinguishes permission-aware retrieval from data integrity measures. NIST [SP 800-53 Revision 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), particularly the access-control family, provides more general principles for enforcing permitted access. Neither is a certificate that a particular RAG application is secure.

Identify the system that owns each entitlement. The source could derive effective permissions from a document access-control list (ACL), enterprise identities, classification policy, membership of a protected workspace, or a combination. Effective access may be more complex than a list of group names. A searcher's service account, which legitimately indexes many files, is not necessarily the authority for a user's read access.

Record the boundaries and responsibilities separately.

| Component | Responsible for | Must not decide by itself |
|---|---|---|
| Identity service | Authenticated identity, tenant, relevant current membership | Which documents a user may read absent an applicable policy |
| Document authority | Effective access policy, document identity, version and lifecycle | Relevance to a question |
| Index pipeline | Deriving chunks and keeping their identity and trusted permission provenance associated with the source | Inventing a broader grant or treating ordinary document text as a permission declaration |
| Retrieval control | Applying the effective permitted scope to retrieval and rechecking context release where necessary | Broader privileges because the query sounds plausible |
| Model application | Generating a response from authorized context | Expanding scope, approving access, or rewriting the source ACL |
| Audit/review function | Observing authorized decisions, coverage and exceptions | Inferring a person's intent merely from an associated account |

Document identifiers should be unique within their defined namespace. Team names or local group names alone do not establish an identity across organizations or tenants. Use authenticated identity and effective policy supplied independently of the user's question or the model's response.

Different products implement the boundary differently. For instance, [Microsoft's Foundry IQ document-level access documentation](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview) distinguishes application-managed security filters, native permission metadata and source-specific permission ingestion. As reviewed on December 26, 2026, Microsoft documents native permission filtering using REST API version `2026-10-01` with defined Azure Data Lake Storage Gen2 and Blob ingestion support; its standard Blob approach ingests container-level role-based permissions, not arbitrary per-file ACLs. Verify the exact source connector, API version and supported permission behavior rather than extrapolating this implementation to a different storage platform. We do not test that vendor service here.

## 2. Keep restrictions attached to derived material

A parent file can become hundreds of records: plain-text passages, document previews, embeddings, metadata, summaries and cached results. Each derived item needs a defensible relationship to its parent and to the policy under which it can be used.

Design and review the indexing pipeline with the following questions:

- **Identity:** Is each chunk traceably bound to the correct document, content revision, source namespace and tenant?
- **Inheritance:** Does each chunk carry the parent's effective restrictions, including applicable classification, rather than a looser default?
- **Provenance:** Who supplies the permissions? Are they authoritative connector metadata, trusted administrative decisions, or merely strings extracted from document content?
- **Completeness:** Do projections, alternative parsers, secondary indexes, previews and embedding stores enforce equivalent restrictions?
- **Lifecycle:** If the parent is deleted, superseded or access is withdrawn, what happens to its children, cached results, chat context and downstream copies?

Microsoft's [document-level access-control guidance, trust of indexed permissions](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview#trust-the-source-of-indexed-permissions), explicitly distinguishes the source of indexing permissions from the query-time restriction. Treat any policy-bearing index field as part of the controlled ingestion path. Do not infer authorization from a field name inside ordinary, lower-trust content.

A hash helps identify bytes or a serialized artifact, but is not proof of the authority that granted access. A version marker can help reconcile asynchronous components only if the marker itself is trustworthy and consistently bound to the corresponding content or policy. Establish these properties before relying on them as release conditions.

## 3. Apply authorization before exposing context

A recommended reference sequence is:

1. Resolve the authenticated subject, tenant and task scope using trusted application components.
2. Select the eligible source and retrieval scope under the effective applicable document policy. Independently enforce collection, tenant and workload constraints.
3. Apply authorization within the retrieval path so results, ranking inputs and previews are confined to eligible material as required by the design.
4. Validate the selected chunks against authoritative metadata before releasing context to a downstream model, reranker, tool or client. Where consistency is uncertain, refuse release or use an independently verified authorized fallback.
5. Generate a response from the permitted context. Ensure citations, follow-on tools, cached outputs, snippets and telemetry remain inside the same boundary.

The exact ordering and mechanics depend on the application's data stores and trust model. A separate controlled retrieval service may internally evaluate candidates; its storage and execution environment must then be inside the authorized service boundary. Merely stripping restricted passages from a rendered answer is insufficient if the model, a third-party reranker or an untrusted intermediate service already received them.

Relevance ranking should not evict a permitted result merely because an ineligible result had a higher score. In the included training fixture the code filters eligible chunks before sorting fabricated scores. Real nearest-neighbor algorithms, filter strategies and recall metrics require their own version-specific testing; the fixture does not evaluate them.

Additional concerns include document existence disclosure, search counts, scores, timing, traces, error details and previews. A user must not receive an unauthorized title or citation merely because its text was omitted. Test each externally visible surface, not just the final answer.

## 4. Revoke access without assuming immediate index convergence

Permissions change independently of content. Copying an ACL into a search index introduces a possible gap between a source policy update and ingestion of the revised metadata. Membership caches, delegated tokens and response caches can introduce further differences.

Microsoft's [search security best practices](https://learn.microsoft.com/en-us/azure/search/search-security-best-practices) explicitly cautions readers to account for permission freshness and query authorization caches. Determine the actual behavior and documented limits for every selected component.

For example, suppose a synthetic document remains in the index at policy revision 1 while the authority has moved to revision 2. A conservative context gate can withhold the old record rather than trusting the stale grant. The local fixture makes that comparison using an in-memory source mapping. It does not model distributed state, and the revision numbers are invented.

For a real authorized system, document who owns revocation, the permitted maximum staleness, how the system establishes policy freshness, and which layers must invalidate data. Do not promise immediate revocation based on a refresh interval or a single positive test. Ordinary document deletion and retention obligations can differ; consult the organization's retention and preservation authority before deleting actual evidence or records.

Consider disabling shared response caching until access scope and invalidation are understood. If caching is justified, the design must account for all effective authorization inputs, relevant versions and current policy on retrieval, not simply the text of a question. Previously delivered content cannot be made unread by revoking access later. Treat client downloads, conversation histories and downstream copies as separate lifecycle issues.

## 5. Offline known-answer lab: policy, scope and ranking

Use a disposable local directory with Python 3.12 or compatible standard-library runtime. The [fixture script](/assets/labs/rag-access-scope/verify-rag-scope.py) includes fabricated chunk IDs, fictional tenant labels, two local group names and arbitrary integer scores. The [lab notes](/assets/labs/rag-access-scope/README.md) document scope and hashes. No real document, credential or service endpoint occurs in the fixture.

| Fictional source | Tenant | Allowed group | Fabricated relevance scores |
|---|---|---|---|
| a-guide | tenant-a | readers | c1: 50, c2: 40 |
| a-review | tenant-a | reviewers | c1: 90 |
| b-guide | tenant-b | readers | c1: 100 |

The simple policy is allow only when the tenant matches, the trusted source exists, source and index content and permission revisions and group sets agree, the identity has an allowed group, and a chunk identifier is unambiguous in its document. This deliberately narrow rule is **not** a generic ACL interpreter: there are no nested groups, explicit deny entries, inherited exceptions, authentication, delegated grants or classification rules. The supplied identity and authority objects stand in for trusted services. The fixture returns only permitted IDs, not document text or embeddings.

Save the script and, optionally, the [recorded transcript](/assets/labs/rag-access-scope/observed-run.txt). Execute:

```bash
python3 verify-rag-scope.py
python3 verify-rag-scope.py > rerun.txt
diff -u observed-run.txt rerun.txt
```

The program keeps its evaluation in process memory. The redirection creates a local text file only. No configuration change or external request occurs. The script stops with a nonzero exit on the first unexpected result. Other Python/OS versions may change the runtime header; compare the remaining lines with the recorded transcript.

Actual stdout from a fresh execution on CPython 3.12.16, Linux x86_64, December 26, 2026 (a second fresh run by the author produced byte-identical output):

```text
Runtime: CPython 3.12.16; Linux x86_64
PASS: authorized A, restricted higher scores excluded: a-guide/c1
PASS: authorized B, same group label isolated: b-guide/c1
PASS: two authorized sibling chunks: a-guide/c1, a-guide/c2
PASS: different allowed group, same tenant: a-review/c1
PASS: no permitted group: (empty)
PASS: missing identity: (empty)
PASS: unavailable permission authority: (empty)
PASS: missing indexed ACL: (empty)
PASS: mismatched indexed ACL, same revision: (empty)
PASS: ambiguous duplicate chunk: (empty)
PASS: removed source, stale index: (empty)
PASS: changed content revision, stale index: (empty)
PASS: revoked grant, stale index: (empty)
PASS: revoked grant, refreshed index: (empty)
PASS: new group, refreshed index: a-review/c1, a-guide/c1, a-guide/c2
PASS: original snapshot untouched: a-guide/c1
Verified: 16 known-answer cases; 10 empty contexts; 6 nonempty contexts
```

Observe that the shared `readers` group label does not cause the two tenants' permitted contexts to merge. The test for revocation with a stale index yields an empty context under the defined policy. Refreshing the index under the revised grant does not restore access to the former group. A final exercise with the original immutable metadata still produces its original context. These are logic outcomes for this small set of test cases, not detection rates, search-quality metrics, proof of product isolation or measured revocation latency.

The fixture has no concurrency, token validation, cache, storage isolation, actual content or independent permission service. It assumes a coherent authority snapshot. It does not exercise race conditions, nested groups, alternate grants, source connectors, side channels, discovery, backups, retention, encryption, or end-to-end model responses. It is not suitable as production access-control software. Quit the process and remove the local copies when finished.

## 6. Specify acceptance tests before integrating a real retrieval service

The following is a proposed validation matrix for a specifically authorized, isolated test environment with invented documents and ordinary non-sensitive canaries. It was not executed against an actual retrieval product.

| Control family | Positive expectation | Negative/exception expectation to verify |
|---|---|---|
| Identity and tenant | Correct permitted synthetic records appear for each approved identity | Missing or conflicting authority, other tenant and unauthorized group yield no restricted material |
| Source mapping and chunks | Every permitted child's association to parent, tenant, policy and revision is inspectable | Missing, ambiguous or inconsistent associations are withheld |
| Context and citations | Source IDs in model context and returned references are within permitted scope | Denied titles, snippets, source IDs, counts and debug metadata are not exposed outside the authorized boundary |
| Permissions change | Revocation and new grants follow the specified consistency policy | Stale source/index permissions, alternate grants, cache and session behavior remain bounded |
| Failure | Normal service uses an independently authorized path | Authority or freshness unavailable: controlled denial or verified bounded fallback, not an unrestricted query |
| Lifecycle | Approved inventory, history and retention scope recorded | Deleted and superseded content handled across relevant derivatives without silently defeating a preservation hold |

Start with a small known-answer set that includes positive and negative cases across every distinct source connector and access policy. Compare permitted context **before the model call**, inspect returned and subsequent derived results, and state any boundaries not exercised. Run the matrix with version-specific platform documentation and independently approved test identities and data. A correctly phrased final answer is not sufficient evidence that nothing else was retrieved or disclosed.

Agree on the stop condition and rollback in advance. If authorization observations are inconsistent, the accountable owner should isolate or disable the affected test integration, record the exact mismatch and resolve it before resuming. For production systems or actual suspected incidents, follow the organization's authorized incident-response process; do not use this article as permission to probe real systems or change their policies.

## 7. Preserve retrieval decision evidence without reproducing sensitive content

For an authorized investigation, valuable records may include the application and index deployment versions, source and connector scope, policy and document revisions, request and correlation IDs, authoritative identity references, query-mode and filter-policy identifiers, eligible-context selection records, released source IDs, cache decision and freshness metadata, timestamps with time-reference details, and documented exceptions.

Collect only material appropriate to the investigation's scope and privacy obligations. Keep denied document references, sensitive policies and identities inside the authorized investigation boundary; even titles or retrieval counters may themselves be confidential. Preserve source records and any derivatives separately, with a reproducible manifest and appropriate access controls. See the [preservation-record method](/writing/build-an-evidence-preservation-record/) and [AI evidence triage guide](/writing/ai-assisted-forensic-triage-evidence-review/).

A program's record that a chunk was selected does not establish that a specific person read or understood it, nor does the absence of an audit record prove that no retrieval occurred. State coverage and limits rather than assuming that application logs capture all accesses. Consult a qualified examiner and counsel when actual evidence preservation or disclosure obligations are involved. This is educational guidance, not an engagement or legal advice.

## References and source scope

Primary sources reviewed December 26, 2026:

- OWASP GenAI Security Project, [LLM08:2025 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/), the specifically identified 2025 risk entry: permission boundaries, source validation and monitoring.
- Microsoft Learn, [Document-level access control in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview), including trusted indexed permissions, storage-source distinctions and native REST API 2026-10-01 feature scope.
- Microsoft Learn, [Best practices for security in Foundry IQ (Azure AI Search)](https://learn.microsoft.com/en-us/azure/search/search-security-best-practices), including source permissions and freshness considerations. These are product-specific documents, not a guarantee of any deployment's behavior.
- NIST, [SP 800-53 Revision 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), security and privacy control catalog, including AC-3 access enforcement and AC-6 least privilege. The recommendations in this article do not establish compliance.
- Python, [dataclasses, 3.12](https://docs.python.org/3.12/library/dataclasses.html), standard-library structure used in the synthetic exercise.

The fixture, architecture recommendations, test matrix and observations are original educational materials. No AI model, vendor service or organization's defenses were evaluated.
