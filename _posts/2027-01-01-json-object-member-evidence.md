---
title: 'JSON evidence: preserve duplicate object names before interpreting exported
  records'
seo_title: 'JSON Forensics: Duplicate Object Names and Parser Evidence'
description: Reproduce a controlled JSON parsing experiment, document lost object
  members and preserve native bytes before interpreting structured evidence exports.
slug: json-object-member-evidence
date: '2027-01-01T10:15:37-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T10:15:37-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/json-object-member-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Evidence quality
- Documentation
- Log analysis
tools:
- Python
- JSON
platforms:
- Cross-platform
artifact_types:
- JSON records
- Parser output
- Evidence worksheet
filesystems: []
methods:
- Known-answer validation
- Source verification
- Parser scope assessment
level: Intermediate
use_cases:
- Evidence review
- Examiner training
- Defensive security engineering
version_scope: RFC 8259 (December 2017), section 4; Python 3.12 documentation; local
  CPython 3.12.16
execution_status: Ten closed in-memory known-answer assertions passed in CPython 3.12.16,
  twice with byte-identical output. No real evidence, vendor parser, model, service
  or incident assessed.
prerequisites:
- Evidence preservation fundamentals
- Basic JSON and Python
- Disposable local teaching environment
related:
- build-an-evidence-preservation-record
- sha256-file-manifest-verification
- forensic-finding-reproduction-record
- systemd-journal-native-export-json-evidence
doc_id: WW-F-A-0120
content_sha256: ea415f99c4c744366621a73ef65a6759798c26988586c55686f16e271b17797d
---

A structured export may appear orderly after a parser converts it to a dictionary, spreadsheet or database row. That does not establish that the displayed representation is a one-to-one rendering of the received bytes. This reference addresses a narrow reproducibility problem: what happens when one JSON object has more than one member with the same decoded name?

The experiment uses only invented classroom color labels. Its purpose is to document representation loss, not to evaluate software security, alter application inputs or test an external service. Preserve upstream records and perform any authorized analysis on controlled copies.

## Research question and protocol

We predefine a known-answer set of seven tiny UTF-8 JSON strings. Our question is whether CPython's normal decoder retains every object member in its usual dictionary representation, and whether an alternate review policy can flag repeated object names before silently choosing a value. We compare the two outputs on the same immutable strings, calculate each string's SHA-256, and rerun the exact script to test deterministic reproduction.

[RFC 8259, section 4](https://www.ietf.org/ietf-ftp/rfc/rfc8259.html#section-4), recommends unique names within each object. It describes divergent receiver behavior when names repeat, including retaining a final member, rejecting the text and retaining all members. This is a reason to record interpretation policy; it does not mean that every repeated-name specimen is rejected by every conforming program.

The [Python 3.12 JSON library documentation](https://docs.python.org/3.12/library/json.html#repeated-names-within-an-object) explicitly describes default acceptance of repeated names and retention of the last value. Its decoder's ordered-pair hook allows an application to inspect the decoded pairs instead of immediately assigning them into a dictionary. We use a small hook that refuses a repeated name within an individual object. Separate objects are independently scoped. This is our review policy for one possible ambiguity—not a claim that the alternate parser guarantees data integrity.

### Controlled specimens and expected outcome

| Specimen | Predefined expected review | Reason |
| --- | --- | --- |
| Unique names | Accept under this check | Two distinct object names |
| Repeated label | Flag label | Within-object duplicate |
| Nested repeat | Flag label | The inner object has a repeated name |
| Same label and same value | Flag label | Ambiguity concerns membership as well as conflicting values |
| Escaped equivalent name | Flag label | Compare decoded names rather than raw spellings |
| Label in separate array objects | Accept | Object scope differs |
| Array of multiple values | Accept | A member having an array is not a duplicate name |

The last two are negative controls. A simplistic text search for occurrences of a word would incorrectly conflate separate object scope or arrays with duplicate member names. The escaped-name specimen additionally distinguishes literal spelling from the decoded string.

## Reproduce the closed exercise

Downloads: [lab.py](/assets/labs/json-object-member-evidence/lab.py), [README](/assets/labs/json-object-member-evidence/README.md), [recorded observations](/assets/labs/json-object-member-evidence/observations.txt), [SHA-256 manifest](/assets/labs/json-object-member-evidence/SHA256SUMS).

Use only the furnished script and synthetic strings; it accepts no file paths, command-line input or network data. Create a disposable folder, save the four companion files there, verify companion-file digests against the manifest using a local integrity utility, then run with Python 3.12. The reference scripts require only its standard library.

```sh
python3 -I lab.py
```

The program prints a digest of each exact UTF-8 string and one action for each. It runs additional assertions on the normal parser's final retained value for the plain, nested and escaped repeats. The following excerpt is from the actual Jan 1 local execution; whole output is in the companion file.

```text
Python 3.12.16
unique: unique; SHA-256=b431771f1f04af99b404f7931571c38ffe88c4c808980bff1c24ae921d4c1bcc
repeated: duplicate:label; SHA-256=9504027286bca845409fbc329844ab4e60ebf3eca809f631dcce70d3fbf2c0d0
nested: duplicate:label; SHA-256=1f72af7dd6bbe91ae113d1020c255e90beeafce65a8aa97f762470e91e88e275
10 known-answer assertions passed.
```

The excerpt omits four specimen lines; no timing or throughput measurement was made. Our repeat execution produced an identical output file. This result corroborates the documentation for the installed decoder and the particular synthetic specimens. It does not establish that the implementation of an unrelated converter, indexing system or forensic suite makes the same choice.

## Treat the parser as part of the evidence derivation

Consider a case-neutral export with a meaningful field whose value appears only once in a rendered table. The question is not merely whether the table cell is readable. Ask which version of which source represented the field, whether the parser had a policy for duplicates, and whether the table can be traced back to a specific source object.

1. Establish authorization and the exact received representation. Record source system, export format, export scope, source identifiers, time range, known schema and producer version where available. Retain the original byte sequence; hash it after lawful collection and keep it segregated from derivatives.
2. Record the parser version and settings and a reproducible mapping from source to derivative. Document whether framing is JSON text, multiple independent records, another container or transformed rows. The exercise does not establish correct record framing.
3. Qualify naming, encoding and type semantics before normalizing fields. Distinguish a missing member, an explicit null, an empty string, a list and an ambiguously repeated member. A derivative that substitutes one for another should state the transformation.
4. If ambiguity is detected, record its source position or stable record reference, parser disposition, and what could not be represented by the derivative. Do not edit the original or choose a preferred interpretation merely to present a clean table. Request a reproducible correction or clarification when appropriate.
5. Independently reproduce the finding on a verified copy with a named version, known-answer controls and bounded scope. Compare the relevant source records—not simply overall row counts.

A SHA-256 equality check on two derivative files establishes byte equality to a reasonable practical standard; it does not reconstruct upstream fields that both derivatives already omitted. Conversely a derivative may deliberately differ from its source, and proving that it does differ does not mean the transformation was erroneous. Record the purpose of the transformation and the information it preserves and discards.

## Suggested examiner record

| Record element | What the reviewer needs |
| --- | --- |
| Source identity | Source ID, exact original digest and acquisition/receipt record |
| Source format | Encoding, framing, producer and schema version or unknown status |
| Derivative identity | Output digest, format and tool/version |
| Parser policy | Actual installed configuration, duplicate-name disposition and limits |
| Known-answer tests | Inputs, expected outcomes, observation files and repeat status |
| Discrepancy | Source reference and precise representation difference |
| Disposition | Qualified conclusion, outstanding questions and independent review |

A defensible narrow conclusion is that **a named local decoder and configuration produced a given derivative from a specified input**. That is different from saying the producer intended a particular value, that all upstream fields were acquired, or that a person caused an event.

## Limitations and stopping point

The hook is a teaching check, not a production parser, schema validator, full RFC conformance suite or forensic acquisition tool. It detects repeated decoded names in objects passed to it. It does not establish correct numeric precision, valid business semantics, character encoding policy, complete log coverage, timestamp interpretation, safe large-input resource handling, or the meaning of a producer's event field. It aborts on the first detected repeat rather than inventorying all repeats in a source; it does not emit byte offsets. Do not use it on unreviewed large or sensitive records.

The supplied program never writes or reads external evidence and has no cleanup beyond removing your disposable training copy. Seek a qualified examiner where a finding depends on uncertain native representation or material source disagreement. For legal proceedings consult counsel about preservation and disclosure obligations; this is education, not legal advice.

**Sources checked January 1, 2027:** IETF RFC 8259 (December 2017, section 4) and the Python 3.12 JSON decoder documentation (Repeated Names Within an Object and Encoders and Decoders). Test result applies to the stated local CPython version only.
