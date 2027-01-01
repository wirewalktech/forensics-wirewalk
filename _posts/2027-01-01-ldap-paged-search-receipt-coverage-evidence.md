---
title: 'LDAP paged search evidence: distinguish terminal page receipts from complete
  directory state'
seo_title: 'LDAP Forensics: Paged Search Receipt and Coverage'
description: Qualify authorized LDAP export page chains, opaque continuation receipts,
  count estimates and changing result sets with 14 offline checks.
slug: ldap-paged-search-receipt-coverage-evidence
permalink: /writing/ldap-paged-search-receipt-coverage-evidence/
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
doc_id: WW-F-A-0185
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Directory services
- Identity evidence
- Evidence quality
- Logging
tools:
- LDAP
- Python
platforms:
- Cross-platform
artifact_types:
- Search request scope
- Paged-results control
- Result entries
- Search completion receipt
filesystems: []
methods:
- Receipt-chain reconciliation
- Known-answer fixture validation
- Coverage assessment
level: Intermediate
use_cases:
- Authorized directory export review
- Defensive identity governance
- Examiner training
version_scope: RFC 2696 (September 1999), §§2–3, simple paged-results control; CPython
  3.12.16 offline. No vendor-specific directory behavior evaluated.
execution_status: Fourteen closed known-answer receipt-chain checks passed twice with
  identical output. No LDAP query, client, server, credential, network, actual account
  or directory evidence used.
prerequisites:
- LDAP search request basics
- Authorized export scope
- Disposable Python environment
related:
- active-directory-replication-metadata-evidence
- windows-group-policy-provenance-rsop-evidence
- microsoft-entra-signin-audit-evidence
- forensic-finding-reproduction-record
content_sha256: 30759b8be4bca928e49ad723736a48de0ce69730861693251586709cc18893f7
---

An authorized directory export may contain thousands of rows and still represent a truncated search. Conversely, the successful end of a paged search does not automatically prove that every object, attribute, or naming context in an organization's directory was visible. Before relying on an inventory produced by paged LDAP search, review the original request and completion evidence rather than relying on the size of the CSV.

This guide specifically addresses the simple paged-results control described in the informational [RFC 2696](https://www.rfc-editor.org/rfc/rfc2696.html). It does not describe directory enumeration techniques, connect to a server or provide query, credential or access instructions. Use it only to review previously authorized export receipts or the closed fictional model.

## 1. Separate request scope from returned entries

A search request can restrict the starting location, scope, filter and attributes, and the directory can apply permissions and other limits. Preserve the request specification, served directory instance (as permitted by the examination scope), client and server software versions, authenticated role context without retaining secret material, and source export timestamps. A result limited to a defined branch does not become a full-directory inventory because its response has no error.

RFC 2696 specifies a control exchanged between client and server during a paged search. It separates the requested page size, a returned total-result estimate and an opaque continuation token. Do not conflate these three fields.

| Field or observation | Evidence meaning | Limit |
| --- | --- | --- |
| Initial request scope | Search definition for the result sequence | Does not establish authority or every relevant directory context |
| Requested page size | Client's request for a bounded result page | Not the total matching entries or server guarantee |
| Returned size estimate | Optional server estimate of the result set size | Can be zero if unavailable; not a required exact count |
| Returned opaque cookie | Server-provided continuation value if more results remain | Not a row number, timestamp, globally meaningful identifier or authentication token |
| Successful terminal result with empty cookie | End of the admitted paged result sequence according to returned control | Not proof that underlying state was unchanged or access scope exhaustive |

The cookie should be treated as uninterpreted bytes under the protocol. An examiner may retain approved comparison references or carefully controlled hashes in a derivative rather than disclose actual token values.

## 2. Reconcile continuation receipts

RFC 2696 explains that the resumed search is the same request except for the message ID, returned continuation cookie and optionally adjusted page size. The next request uses the cookie from the latest completion response. The sequence ends when the response indicates no more entries with an empty cookie, or is terminated by abandonment or error. Reusing earlier cookies is not a defined mechanism for recovering a missing page.

For an authorized review, preserve enough evidence to compare each returned control to the corresponding next request, each result error/status and any collection gap. A normalized receipt chain may include a hash of the request scope plus independently established equality of the retained continuation references. The hash does not prove that missing request fields matched, so record how request identity was derived and whether the source retained the necessary fields.

The following invented chain illustrates a request scope called A. These short strings are classroom labels and do not model the real binary structure of LDAP controls:

| Receipt | Sent cookie label | Returned cookie label | Result |
| --- | --- | --- | --- |
| A1 | Empty initial marker | opaque-x | Success, two entries |
| A2 | opaque-x | Empty terminal marker | Success, one entry |

The evidence chain supports a completed stated search sequence with three recorded entries. A returned estimate of eight in A1 and zero in A2 does not transform that recorded count into eight or zero. If A2 is missing, the last observed control indicates continuation; an export containing only A1 does not establish completion. A missing response control is a different problem from an observed empty cookie. Non-success results require their actual diagnostics and must not be silently recorded as successful terminal receipts.

## 3. Changing data can prevent exact enumeration

The standard explicitly qualifies the assumption of receiving each matching entry once: if the search result set changes during paging, an entry can be repeated or matching entries may be missed. It follows that a terminal response and a successful chain do not by themselves constitute a directory snapshot.

Record both observed row count and distinct entry identifiers under a documented identity scheme. Repeated names can also arise from source identity ambiguity or normalization, so deduplication alone does not establish contemporaneous membership. Distinguish exact byte-level equality, a durable object identifier supplied by the source, and derived display names. A duplicate identifier is a review signal; it is not proof that a specific directory object was edited.

A narrow terminal-chain inventory can supplement, but not replace, independently authorized records concerning directory replicas, replication state, group membership or effective policy. Compare [Active Directory replication metadata](/writing/active-directory-replication-metadata-evidence/) and [Group Policy provenance](/writing/windows-group-policy-provenance-rsop-evidence/) for different evidence questions.

## 4. Reproduce the closed receipt-chain exercise

- [Teaching script](/assets/labs/ldap-paged-results/check_chain.py)
- [Observed output](/assets/labs/ldap-paged-results/observed-run.txt)
- [Instructions and scope](/assets/labs/ldap-paged-results/README.md)
- [SHA-256 manifest](/assets/labs/ldap-paged-results/SHA256SUMS)

In a disposable local directory, save the four files, inspect the script and check the three listed hashes. Run only the included closed fixture with Python 3.12:

```sh
sha256sum --check SHA256SUMS
python3 check_chain.py
```

The fixed teaching rows are normalized page receipts, not LDAP BER or native export format. The script does not implement an LDAP control, wire parser, paging client, query generator, connection or authentication. It has no external input. It declines missing or wrong continuation, changed request scope, server error, absent response control and a size-zero abandonment receipt. It also distinguishes a terminal chain containing duplicated entry labels. It intentionally does not use estimates as cardinality targets.

Observed selected output:

```text
expected chain: terminal-receipt-chain
estimate not count: terminal-receipt-chain
nonempty final cookie: open-chain
wrong cookie: chain-mismatch
missing response control: control-missing
abandon receipt: abandoned
duplicate identity: terminal-with-duplicates
PASS 14 known-answer checks
```

A real client may lack exported controls altogether, combine multiple operations, encounter referrals or expose vendor-specific limits. The toy classifier is deliberately not a protocol conformance test. Its terminal-receipt outcome means the invented chain passed the stipulated checks, not that the model independently recreated source state.

## 5. Report coverage as a bounded finding

Retain original authorized receipts and output hashes, collection software and exact versions, request scope, output attribute set, page receipt ordering, control presence, completion or error state, normalized object count, deduplication decisions, unexamined referrals or partitions, known time interval and any evidence concerning changes during the interval. If the sequence ended normally and its directory changed concurrently, report both facts. If the original connection or request context is unavailable, do not recover it by inventing assumptions from the CSV columns.

A valid finding states that a defined paged-search receipt chain was completed and contains the identified distinct recorded entries, subject to documented scope and state-change limits. It does not assert that every account exists or does not exist, every group membership was captured, a human acted through an account, or the directory was unchanged.

## Reference

- IETF, [RFC 2696 (September 1999), LDAP Control Extension for Simple Paged Results Manipulation, §§2–3](https://www.rfc-editor.org/rfc/rfc2696.html). Read the primary text January 1, 2027.

The fixture validates only normalized page-receipt classification. No directory, credentials, access procedure, actual identities or vendor behavior was tested.
