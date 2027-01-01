---
title: 'WARC capture evidence: reconcile record, block and payload digests before
  comparing web archives'
seo_title: 'WARC Evidence: Record IDs, Block and Payload Digests'
description: Review WARC 1.1 records, block and payload integrity, revisits and segments
  using preserved archive coordinates and a closed byte-scope classroom exercise.
slug: warc-record-block-payload-evidence
permalink: /writing/warc-record-block-payload-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
doc_id: WW-F-A-0232
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Web evidence
- Evidence quality
- File formats
- Integrity verification
tools:
- WARC
- Python
- SHA-256
platforms:
- Cross-platform
artifact_types:
- Web archives
- HTTP response records
- Record digest
filesystems: []
methods:
- Provenance documentation
- Integrity verification
- Known-answer validation
level: Intermediate
use_cases:
- Web evidence review
- Digital preservation
- Examiner training
version_scope: IIPC annotated WARC 1.1 specification (checked January 1, 2027); CPython
  3.12.16 standard library; constructed uncompressed response records only.
execution_status: Eleven native Python byte-boundary and digest assertions passed
  on generated records. No crawler, production archive, general WARC parser, or remote
  website tested.
prerequisites:
- Basic HTTP message structure
- SHA-256 digest scope
- Authorized preservation copy
related:
- http-cache-age-vary-validation-evidence
- gzip-member-boundary-integrity-evidence
- sha256-file-manifest-verification
- forensic-finding-reproduction-record
content_sha256: c0666120d99f475a519e4d41f2c5afb9e188cfbae0e2afc70e9578648a2893ca
---

Two archived HTTP responses can contain the same body but have different response headers, archive record identifiers or capture timestamps. A reviewer who compares only the body digest may collapse two genuinely different observations; a reviewer who demands identical digests of the entire archive file may reject two representations of the same logical material. The first question is not whether a hash matches, but which bytes it describes and how those bytes were obtained.

WARC (Web ARChive) has distinct scopes for record identity, the record's content block and a payload. A web archive can also contain metadata, requests, resource records, revisits and segmented records rather than one complete independently usable response per target URL. Examine an authorized preserved archive and its collection documentation; this method does not access a webpage or replay an archived site.

## Define the comparison unit

The [International Internet Preservation Consortium maintained annotated WARC 1.1 specification](https://iipc.github.io/warc-specifications/specifications/warc-format/warc-1.1-annotated/) describes the following fields. The site includes community errata annotations that are unratified and non-normative; record which edition and interpretation a parser follows. The ISO text and the annotated web rendering are not interchangeable citations for an assertion about a particular certified implementation.

| Observation | Scope of a useful comparison | What does not follow |
|---|---|---|
| Whole stored-file SHA-256 | Exact preserved file bytes, including container representation | Complete or authentic capture of a website |
| WARC-Record-ID | Identifier assigned to the record | Identity of a person or authenticity of recorded content |
| WARC-Target-URI and WARC-Date | Stated target URI and reported beginning of data capture for this record | Time of creation of represented content or the beginning of a human visit |
| Content-Length and block digest | Record block under its documented boundaries | Equality of WARC wrappers, file containers or omitted payloads |
| Payload digest | Payload under the record-type convention | Equality of the whole HTTP response, request, headers or entire record |

The specification distinguishes the digest of the block from a digest of the payload referenced by or contained in a record. For an application/http response, the payload corresponds to the message entity body in the cited WARC definition. The two byte sequences need not be equal. In particular, the payload digest can refer to content not stored in the current record block (for example, a revisit or a segment), so a successful local digest check of the block does not establish that the payload is present in that record. A digest label includes its algorithm; do not directly compare characters from different algorithms or encodings.

Record identity needs the full identifier and the source archive context. A repeated target URI is expected across observations. A target URI might also refer to a redirect or an error response; it is not a statement that the final page displayed successfully.

## Closed byte-scope experiment

Download the [script](/assets/labs/warc-digest-scope/digest_scope.py), [instructions](/assets/labs/warc-digest-scope/README.md), [recorded output](/assets/labs/warc-digest-scope/observed-run.txt), and [SHA-256 manifest](/assets/labs/warc-digest-scope/SHA256SUMS) into a disposable local directory. Read the script and verify hashes before execution. It makes two tiny uncompressed WARC-like classroom records from fixed bytes; it does not read a supplied archive or make a network request.

```sh
python3 digest_scope.py
```

The two response blocks include different values for a fictional response header, the same body, and equal block lengths. Each wrapper identifies a different record and declares the computed block and payload digests. Eleven checks were executed using Python 3.12.16.

| Comparison | Observed result |
|---|---|
| Body length | 10 bytes |
| Target URI | Same reserved placeholder |
| Record identifiers | Different |
| Block lengths | Equal |
| Payload bytes and SHA-256 digests | Equal |
| Block SHA-256 digests | Different |
| Full generated record SHA-256 digests | Different |
| Declared digest reconciliation | Both records match the independently recomputed digest for each declared scope |
| Deliberately truncated classroom record | Boundary check rejected it |

The exercise uses a restricted splitter solely on known generated bytes. Its output does not qualify it as a WARC validation, HTTP parsing or archive recovery tool. It does not implement general header rules, HTTP transformations, compression members, revisit profiles, segmented logical content or hostile-input validation. These are material limitations when choosing an actual examination tool.

## Reviewing an authorized archive

1. Preserve the delivered archive files, original names, receipt records, byte sizes, full-file digests, collection interval, exporter/crawler release and settings. Record whether the files are uncompressed WARC, compressed containers, indexes or derived exports. Document omissions or inaccessible segments.
2. Work from an identified read-only copy. Inventory each record's archive file, logical and stored coordinate where available, record ID, type, target URI, date, declared content length and digest fields. Record the parser release, applicable profile and any error or truncated marker. Treat decoded, exported, or replayed content as derivatives.
3. Select the comparison unit before hashing. Keep the original algorithm label, byte length, exact byte-scope definition, transformation or decode rules and independent result. Do not replace the archived digest with a new digest as though the producer had supplied it.
4. For a revisit, identify the applicable profile and any referenced records or dates. Verify that the required compatible prior observation can actually be located in the authorized collection. Distinguish an explicitly referenced object from a candidate selected only because its URL or digest happens to match. Leave unresolved references visible.
5. For segmentation, inventory the sequence and origin identifier; verify expected members and declared logical boundaries using the version-appropriate tool before comparing reconstructed content. Record missing or overlapping segments and preserve individual files. The classroom splitter is not suitable.
6. If material is rendered for an exhibit, preserve both the source record and the rendered derivative, renderer release, settings, time-zone interpretation and any intentionally restricted replay features. A screenshot can convey what was rendered without reproducing every captured response or proving what a particular browser displayed on an earlier date.

Keep the inspection offline where feasible: archived responses can contain active or private content. Use an approved isolated environment and do not turn replay on against external servers or import case records into public tools. An incomplete observation or unresolved reference is a scope limitation, not proof that the omitted material did not exist.

## Report the nearest supportable claim

A useful conclusion for the fictional records is: the two generated records contain identical ten-byte payloads; the response blocks differ in one header's value and their digests; the record IDs are distinct. It would be wrong to report that both web captures are identical or that a named user received exactly the same response. For a real authorized examination the same distinction applies, with scope qualifications for collection coverage, parser behavior and provenance. Preserve the archive's upstream receipt and transformation records in addition to digest worksheets.

If a required component is unavailable, report which scope is verifiable and which remains unverified. Do not re-fetch a live site to fill the missing capture: a new response would be a new observation, not recovery of the original. Further legal or evidentiary decisions belong to the appropriate counsel and examiner.

## Source and validation boundary

- [IIPC annotated WARC 1.1: record headers, digest fields, revisit records and segmentation](https://iipc.github.io/warc-specifications/specifications/warc-format/warc-1.1-annotated/) — checked January 1, 2027.
- [Python 3.12 hashlib](https://docs.python.org/3.12/library/hashlib.html) — hash interface for the small exercise. No implementation performance measured.

The exercise demonstrates hash-scope differences on synthetic bytes, not native archive fidelity, capture accuracy or a comprehensive validator. For preservation and independent review, record evidence object identities, hash scope, exact method and the output's limitations rather than relying on a single digest field.
