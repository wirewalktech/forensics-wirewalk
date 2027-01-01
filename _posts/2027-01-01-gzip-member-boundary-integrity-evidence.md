---
title: 'Gzip evidence: distinguish member boundaries from decompressed output integrity'
seo_title: 'Gzip Forensics: Concatenated Members, CRC32 and Evidence Scope'
description: 'Reconcile compressed gzip members, trailer checks and derived payloads in a closed Python lab that exposes partial decompression and container identity limits.'
slug: gzip-member-boundary-integrity-evidence
date: '2027-01-01T14:20:36-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T14:20:36-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/gzip-member-boundary-integrity-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Evidence quality
- Filesystems
- Documentation
tools:
- Python
- gzip
- zlib
platforms:
- Cross-platform
artifact_types:
- Gzip stream
- Compressed member
- Derived payload
filesystems: []
methods:
- Known-answer validation
- Format reconciliation
- Integrity verification
level: Intermediate
use_cases:
- Evidence review
- Examiner training
- Log preservation
version_scope: 'RFC 1952 version 4.3 (May 1996); Python 3.12 gzip and zlib documentation; local CPython 3.12.16, zlib runtime 1.4 as reported by the interpreter.'
execution_status: 'Twelve known-answer assertions passed in two matching executions on tiny in-memory synthetic records; no real archive, log source, forensic suite or performance evaluation.'
prerequisites:
- Evidence preservation fundamentals
- Basic binary file and hash concepts
- Disposable local teaching environment
related:
- sha256-file-manifest-verification
- tar-member-order-and-duplicate-name-evidence
- zip-central-directory-recovery-evidence-limits
- build-an-evidence-preservation-record
- forensic-finding-reproduction-record
doc_id: WW-F-A-0179
content_sha256: b094a21553f15e05e76b5b0f2e6fef597e22d214a51d7734db85355cd98fb614
---

A compressed log export can be deceptively simple: an application opens it and displays ordinary text. The decision about what those displayed bytes represent may nevertheless depend on which compressed members the application read. Gzip permits more than one member in the same byte stream. A tool that consumes only the first member can return perfectly plausible text while omitting a later portion of the received material. A tool that joins all decoded payloads may preserve their sequence but conceal the original member boundaries. Both outputs can be useful, but they answer different questions.

This guide asks a narrow forensic-method question: how can an examiner qualify the completeness of a working derivative relative to the compressed object they actually received? The lab performs no content acquisition. It constructs two tiny invented records in memory and compares two APIs, checks member boundaries and tests rejection of intentionally incomplete teaching inputs.

## Define three independent objects

The [gzip format specification, RFC 1952](https://www.rfc-editor.org/rfc/rfc1952.txt) (May 1996, sections 2.2–2.3) defines a stream of consecutive compressed members. Each member has its own header, compressed payload and trailer. Its trailer contains a CRC-32 calculated over uncompressed data, together with the uncompressed input size reduced modulo 2 to the power of 32. These fields are useful format checks but are neither digital signatures nor independent proof of provenance. In particular, a CRC can be recalculated; a producer can create a well-formed member containing incorrect statements.

| Object | Record in examination | Do not infer |
| --- | --- | --- |
| Entire received compressed representation | Exhibit ID, byte size, strong digest, receipt and producer/export context | Completeness of the original producer's logs |
| Each validated member | Ordinal, compressed byte interval, parser and outcome, decoded byte count and digest | That a member corresponds to exactly one file, process or time interval |
| Working derivative | Digest, ordered parent member references, transformation and parser version | That its digest verifies the compressed representation |

The optional gzip member header name and time fields belong to the compressor's representation. They must not replace independent file-system metadata, original export provenance or parsed event timestamps. Even if a producer's documentation explains its rotation mechanism, evidence of the stream's own coverage is a separate question from evidence of the logger's configured scope or retention.

Use half-open byte intervals in an inventory: `[start,end)` includes the first byte but not the byte at the stated end. This convention makes adjacent members easy to reconcile without double-counting an endpoint. An ordinal should refer to the occurrence in this source stream, not merely a displayed header name. Two members can have identical payloads without being the same occurrence.

## Why a successful decompression is not a complete inventory

The [Python 3.12 gzip API](https://docs.python.org/3.12/library/gzip.html#gzip.decompress) documents that `gzip.decompress` accepts multi-member data. The [zlib decompression API](https://docs.python.org/3.12/library/zlib.html#zlib.Decompress.unused_data) instead exposes stream boundaries through a decompression object, including remaining bytes after the end of a stream and an end-of-stream indicator. Use a precise API name, version and options in a report. Do not claim these functions characterize the behavior of every archiver, forensic suite or language binding.

The member inventory must account for both valid decoded bytes and any input extent not qualified by the selected parser. A format error in a later member does not logically invalidate the first member's successful decoding; equally, a valid first member does not validate the rest. State the error and its location without silently claiming the partial derivative is complete. A report should retain a partial-derived-artifact ID if partial bytes are deliberately used, and note what was not verified. If a second examiner or alternate parser disagrees, preserve both reports and investigate the representation and options before accepting either as authoritative.

## Closed classroom procedure

Use only the published companion; it requires Python's standard library and takes no file input. It is not a general archive parser. The intentionally tiny output limit and strict suffix policy avoid handling unbounded or arbitrary inputs, and deliberately do not attempt compatibility with all tolerant gzip tools. An empty byte buffer returns an empty inventory, not a validated gzip object. No extraction, production access or actual evidence occurs.

1. Download [check_members.py](/assets/labs/gzip-member-evidence/check_members.py), [README](/assets/labs/gzip-member-evidence/README.md), [recorded execution](/assets/labs/gzip-member-evidence/execution.txt) and [SHA256SUMS](/assets/labs/gzip-member-evidence/SHA256SUMS) into a dedicated classroom directory. Review the source and verify the files against a trusted retained manifest before running them.
2. Run `python3 check_members.py` in that directory. Compare the complete recording including the runtime and assertion names. The compressed extent sizes can differ with compressor implementations; the payload digests and known answers should remain meaningful even when the runtime is different.
3. Compare the two member rows, the combined output and the separate single-member encoding of that combined output. The latter yields identical expanded bytes but differs as a compressed byte object.
4. Observe the intentionally changed CRC and size trailers and the shortened final member. The exercises reject these inputs. The suffix control rejects residual non-member data under this particular strict educational exercise; other implementations may accept padding or exhibit other documented behavior, which must be qualified rather than assumed.
5. Keep the original recording if there is a difference, including the failing test, tool version and source checksum. The program does not change the supplied files, so no rollback is necessary. Delete working classroom copies when no longer needed; do not apply that cleanup to actual retained evidence.

The two actual runs under local Python 3.12.16 produced byte-identical execution recordings. The compact excerpt below is taken from the recording; the full output is linked above.

```text
Python 3.12.16 zlib runtime 1.4
extent [0,29) expanded=9 sha256=2def3e57b06d03e5857d1f0348bcce9411203d2b56031f5e44f6745f52cb535d
extent [29,58) expanded=9 sha256=6d169695be562d1481d7bbfb3cc8dd3e9a36dd6b04d5bd0038f79f6e6ee9a635
PASS gzip aggregate output
PASS one-shot zlib first member only
PASS same derivative different container
PASS second member CRC error
PASS second member size error
PASS second member truncated
12/12 assertions
```

These twelve checks demonstrate specific behavior for the constructed inputs and runtime; they do not establish the condition of any compressed artifact used in an engagement. They do not measure decompression throughput, test an archive larger than the classroom limit, validate optional headers exhaustively, or represent every gzip implementation. The classroom parser is not hardened for arbitrary untrusted input, even though the fixture limits the output it requests. Seek qualified review before choosing tooling for a real, authorized examination.

## Apply the distinction to a preservation record

For lawfully acquired compressed files, record who supplied each object, the selected export interval and filters, rotation and retention evidence actually available, and the transfer mechanism. Independently hash the original received bit representation and preserve it intact under the applicable examination procedure. Define the expected class of compressed data and the analytical purpose before selecting software. Run parsers only on controlled copies in approved isolation subject to established resource limits; a compressed object can expand substantially. Record the actual software releases and options. Do not interpret a tool returning text as proof it read the entire input.

A useful workpaper has one inventory line per member or unaccounted interval. Reconcile the extent sum with the original byte count, record whether each decoded data length and trailer check are known, and tie all derived hashes back to the original ID. It is legitimate to report that an extent could not be parsed or that the exporter did not supply sufficient coverage details. Never substitute a reconstructed derivative for the received bytes or silently append synthesized missing records.

Consider the separate questions of source-event coverage, representation coverage, parser coverage and report scope. Source-event coverage is whether the producer recorded and retained the events of interest. Representation coverage asks what was actually delivered. Parser coverage asks which delivered extents and features the chosen tool processed. Report scope asks whether findings accurately describe that analysis. No successful checksum resolves the other three questions on its own. Preserve uncertainty in the workpaper rather than converting it to a claim that an event did not occur.

A defensible review record therefore says something like: *The received compressed object was preserved and independently digested. The specified parser validated the recorded member intervals and produced the listed derived payloads. The source logger's historical coverage was not established by this analysis.* If the validated intervals do not cover the whole object, state the unresolved interval and reason explicitly. This is educational technical methodology, not a determination of admissibility or legal advice.
