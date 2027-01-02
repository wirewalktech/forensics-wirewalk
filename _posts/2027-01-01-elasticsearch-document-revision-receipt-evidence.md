---
title: 'Elasticsearch evidence: pair sequence number with primary term and concrete
  document scope'
seo_title: 'Elasticsearch Forensics: Document Sequence Number and Primary Term'
description: Reconcile Elasticsearch 8.19 revision receipts, conditional-write conflicts,
  concrete index identity and search visibility from fixed synthetic records.
slug: elasticsearch-document-revision-receipt-evidence
permalink: /writing/elasticsearch-document-revision-receipt-evidence/
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0256
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Database evidence
- Logging
- Evidence quality
tools:
- Elasticsearch
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Document change receipt
- Primary term
- Sequence number
- Conditional response
filesystems: []
methods:
- Revision reconciliation
- Known-answer validation
- Response scope review
level: Intermediate
use_cases:
- Search index incident review
- Log integrity review
- Examiner training
version_scope: Elastic Elasticsearch Guide 8.19 optimistic concurrency control and
  Index API; archival version-specific documentation; fixed CPython 3.12.16 cases.
execution_status: 8 closed synthetic known-answer checks passed twice with identical
  output in CPython 3.12.16. No native service, real account, network, hardware, performance
  or production operation tested.
prerequisites:
- Index/alias identity
- Previously approved response records
- Disposable local Python environment
related:
- postgresql-pgstat-statements-evidence
- sql-server-temporal-row-history-evidence
- sqlite-join-cardinality-evidence
- forensic-finding-reproduction-record
content_sha256: f99be21a14d65517f5110218768dbcecc33db3ea561e85fad9cc0fa13c8fb565
---

When application evidence is stored in Elasticsearch, a search response often represents a current indexed projection rather than an immutable historic record. Reviewing an apparent change between two authorized exports requires establishing what concrete document each result represents and whether the returned operation identifiers can be compared. A number that is higher than another is not a global event sequence across a cluster.

This guide uses the documented Elasticsearch 8.19 behavior, not newer versions or a claim that 8.19 remains supported. The [optimistic concurrency control guide](https://www.elastic.co/guide/en/elasticsearch/reference/8.19/optimistic-concurrency-control.html) and [Index API](https://www.elastic.co/guide/en/elasticsearch/reference/8.19/docs-index_.html) describe relevant response fields and operation constraints. Only fixed synthetic receipts are used. Do not query or write to a cluster, access a client index, alter refresh settings or rerun a historical conditional write to obtain evidence.

## 1. Establish a concrete scoped document

The record comparison should include the cluster or service instance, time-bounded concrete index identity, routing context where relevant and document ID. A logical alias or application search name may point at a different backing index over time. A restored, recreated or reindexed object can retain a familiar display name. Ask for the already approved configuration and index-generation receipts if these boundaries are not present in the source records.

The routing section of the documented Index API explains that custom routing can affect which shard is selected. Do not compare equal document IDs in unverified routing contexts merely because the visible index label agrees. For the classroom worksheet, the first four keys are stipulated stable pseudonyms already qualified by the owner. The script does not determine actual index UUIDs, aliases, shards or routing configuration.

Preserve the query or export definition, source API, requested metadata, actual returned fields, any truncation or errors, and the acquisition time. Record an original byte digest and any normalized worksheet digest in their distinct roles. The source payload itself may be projected: retrieved fields, highlighting, filtering and other transformations must be recorded separately from the raw response.

## 2. Compare both revision fields

Elasticsearch assigns a sequence number to document operations through the coordinating primary shard. The relevant revision receipt includes the operation sequence number and primary term. The 8.19 guide documents these last-change fields in GET responses and the optional request for both fields in search results. Do not assume a generic CSV export that labels one column "sequence" includes a primary term or represents the same response surface.

A matching pair supports a comparison of the reported revision identifiers when the concrete document scope also matches. It is not a cryptographic digest of the content, a proof that an exported representation is complete, nor a proof of the person responsible. A different pair supports a reported revision distinction, not necessarily a semantic change in a particular field: the Index API explains that an indexing update can create a version even where submitted document content is unchanged.

Sequence numbers are coordinated within a primary-shard context. They need not be consecutive for one document because other document operations can consume values. Do not interpret a gap between two reported numbers as the count of missing versions of that single document. Do not use them as a wall-clock order for unrelated documents on different shards or clusters.

## 3. Interpret a conditional operation receipt separately

An application may retain a conditional operation receipt referring to both revision fields. In the documented 8.19 Index API, a mismatch of the stated precondition produces a conflict response with status 409. Preserve the request reference and returned status together; if only one side is available, the specific condition may not be assessable.

A conflict receipt does not supply the intervening document content or tell which other operation modified the record. Conversely, a reported success does not prove that every configured replica stored the result. The Index API separates shard response details from the pre-operation active-shard check and acknowledges that replication can still fail after a primary write. Assess any separately returned shard success or failure counts and retained replication evidence rather than deriving estate-wide durability from the operation status.

Refresh behavior is another boundary. The Index API documentation distinguishes making changes available to search from operation execution. An earlier or later search receipt may reflect visibility different from a separately observed GET response. Do not try to resolve that historic discrepancy by making a refresh request on a live cluster.

| Receipt condition | Narrow conclusion | Unresolved questions |
| --- | --- | --- |
| Same concrete scope and pair | Matching revision identifiers reported | Equal source or derived bytes |
| Same scope, different pair | Distinct revision identifiers reported | Exact intervening operations |
| Same ID, different index instance | Separate scope | Migration relationship |
| Missing primary term | Pair comparison not assessable | Original response coverage |
| Conditional 409 with matching request receipt | Conflict reported | Who changed what, and when |

## 4. Exercise revision reconciliation

The fixed Python worksheet evaluates a baseline pair (12,3), an equal pair, a different sequence, a different term, a missing term and four different concrete scope cases. Different reports from different index instances intentionally retain the same document ID and pair. The classifier separates scope mismatch before interpreting revision values and refuses to manufacture a missing term. It does not infer numeric ordering from the pair.

The worksheet assumes that each input field is already correctly decoded from an authorized receipt. It does not emulate shard selection, primary failover, optimistic concurrency control, refresh or search consistency; it makes no operational requests. Independent review should preserve the exact two source references, scope tuple, both fields, their representation, query/export context, and any conditional request/response or replica receipt. Report what changed in the supplied identifiers and separately what was independently observed in the original or transformed content. If the material does not establish lineage across restored or migrated index identities, report that relationship as unresolved rather than assuming continuity.

## Reproduce the closed teaching exercise

- [Teaching script](/assets/labs/elastic-revision-receipts/check_receipts.py)
- [Observed output](/assets/labs/elastic-revision-receipts/observed-run.txt)
- [Instructions and scope](/assets/labs/elastic-revision-receipts/README.md)
- [SHA-256 manifest](/assets/labs/elastic-revision-receipts/SHA256SUMS)

Save the four linked files together in a new classroom directory, inspect the script, check the listed byte hashes and execute only the local teaching script. It uses fixed synthetic values and Python's standard library.

```sh
sha256sum --check SHA256SUMS
python3 check_receipts.py
```

Actual captured stdout from CPython 3.12.16, repeated identically:

```text
same pair: same-revision-pair
higher seq: different-revision-pair
term differs: different-revision-pair
missing term: not-assessable
different cluster: different-scope
recreated index: different-scope
different route: different-scope
different document: different-scope
PASS 8 known-answer checks
```

No vendor service, production data or native protocol implementation was tested. These known answers check the defined classroom method only. A passing manifest confirms the delivered bytes listed in it, not their origin or completeness. Preserve the script, fixture version and exact output separately from the original evidence in any documentation-only review.

## Sources

- Elastic, [Optimistic concurrency control, Elasticsearch Guide 8.19](https://www.elastic.co/guide/en/elasticsearch/reference/8.19/optimistic-concurrency-control.html), historical versioned guide.
- Elastic, [Index API, Elasticsearch Guide 8.19](https://www.elastic.co/guide/en/elasticsearch/reference/8.19/docs-index_.html), optimistic concurrency control, routing, distributed operation, active shards and refresh sections.

Primary documentation reviewed January 1, 2027 ET.
