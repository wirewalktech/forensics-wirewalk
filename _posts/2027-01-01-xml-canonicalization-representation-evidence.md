---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
title: 'XML evidence: separate preserved bytes from canonicalization-option equivalence'
seo_title: 'XML Forensics: Canonicalization Options and Source Byte Identity'
description: Use Python ElementTree C14N 2.0 on inert XML strings to distinguish byte
  identity, comments, namespace prefixes, whitespace and normalization settings.
slug: xml-canonicalization-representation-evidence
permalink: /writing/xml-canonicalization-representation-evidence/
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0290
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- File formats
- Evidence quality
- Data validation
tools:
- Python
- ElementTree
- SHA-256
platforms:
- Cross-platform
artifact_types:
- XML text
- Canonicalized representation
- Transformation receipt
filesystems: []
methods:
- Known-answer validation
- Transformation provenance
- Hash verification
level: Intermediate
use_cases:
- Logical XML comparison
- Evidence review
- Examiner training
version_scope: CPython 3.12.16 ElementTree canonicalize C14N 2.0 implementation, fixed
  in-memory UTF-8 strings. Not an XML signature verifier or arbitrary-file parser.
execution_status: 10 native ElementTree known-answer checks executed on six inert
  strings; no client data, signed documents or external entities tested.
prerequisites:
- Basic XML
- Hash verification
- Disposable Python environment
related:
- json-object-member-evidence
- ooxml-package-story-provenance
- sha256-file-manifest-verification
- forensic-finding-reproduction-record
content_sha256: 04dd30f9a03e4c57564f135b1e9eaa6b3ec3105b7ace346b966871a51b58fe10
---

XML appears in configuration exports, office document packages, security records and integration messages. Two preserved XML objects may differ in source bytes even when a specified transformation produces equal output. The comparison becomes ambiguous if a report calls the transformed files “identical” without explaining the normalization algorithm or options. Another danger is to infer that different normalized values prove a substantive change in business meaning: an application's data model and producer-specific rules may define equivalence differently.

This exercise examines the canonicalization function in a named Python XML library, using six static fictional strings. It is not an XML-signature-validation procedure, a parser for unknown files or a method for opening client material. Use only a disposable environment for the provided fixture.

## 1. Distinguish three representations

1. **Delivered bytes:** the exact encoded object received or preserved, including line endings, encoding, comments, ordering, namespace declarations and any wrapper that is part of the acquisition.
2. **Parsed representation:** what a specific reader recognizes under its configuration and error behavior. Its data model may omit some lexical details, even when the XML is valid.
3. **Canonicalized representation:** output of a specific transformation designed to stabilize serialization for defined comparison purposes. Its scope and options are essential to interpreting equality.

[Python's ElementTree documentation](https://docs.python.org/3.12/library/xml.etree.elementtree.html#xml.etree.ElementTree.canonicalize) describes `canonicalize` as a C14N 2.0 transformation, returning text when an output stream is not supplied. The supplied options include whether comments are retained, whether text boundaries have whitespace stripped, whether namespace prefixes are rewritten and various QName-aware or exclusion settings. These settings are not interchangeable. Hashes of canonicalized data should identify the encoding used to convert that text back to bytes.

The [W3C Canonical XML 2.0 Working Group Note](https://www.w3.org/TR/xml-c14n2/) (April 11, 2013, informative rather than a W3C Recommendation; XML 1.0 scope and no Working Group interoperability testing) describes the canonicalization model; the particular function, not a claim to universal cross-tool interoperability, is the scope tested here. The report and Python versioned documentation are the primary references for the exercise. Different XML signature profiles can specify different canonicalization algorithms and transforms. The exercise does not validate any signature algorithm, key, certificate, trust or signed node selection.

## 2. Define differences that a transform may preserve or remove

The first pair differs in attribute order and in the presence of a comment:

```xml
<r xmlns:p="urn:fixture" b="2" a="1"><p:item> x </p:item><!--note--></r>
<r a="1" b="2" xmlns:p="urn:fixture"><p:item> x </p:item></r>
```

Their raw UTF-8 bytes and SHA-256 digests differ. Default canonicalization produces equal strings in this fixture; enabling comments separates the two. It would be incorrect to infer that the comment was not originally present based only on the default normalized output.

The remaining controls start from B. C changes prefix spelling from p to q while retaining the same namespace URI; D strips the leading and trailing spaces in the item text; E changes the item text from x to y; F changes the namespace URI. The distinctions can be narrow but important:

| Pair | Default or stated comparison | Observed scope |
|---|---|---|
| A/B | Default | Equal transformed output; different raw bytes |
| A/B | Include comments | Different; comment preserved by that option |
| B/C | Default | Different prefix representation |
| B/C | Rewrite prefixes | Equal in this simple fixture |
| B/D | Default | Distinct text whitespace |
| B/D | Strip text | Equal in this fixture |
| B/E | Strip text | Changed text still differs |
| B/F | Rewrite prefixes | Changed namespace URI still differs |

Prefix rewriting must not be assumed appropriate for all XML. Some values are interpreted as qualified names according to a schema or application; their interpretation may depend on namespace bindings. The Python options include QName-aware tags and attributes for this reason. The sample has no such values. Treat whitespace according to the relevant data model: spaces can be meaningful in document text or other applications. Do not choose normalization merely to obtain a desired equivalence.

## 3. Execute a native, fixed-input test

Download the [fixture program](/assets/labs/xml-canonicalization-receipts/lab.py), [README](/assets/labs/xml-canonicalization-receipts/README.md), [actual observations](/assets/labs/xml-canonicalization-receipts/observations.txt) and [manifest](/assets/labs/xml-canonicalization-receipts/SHA256SUMS). The program uses only those embedded strings; no arguments, files, services, URLs or credentials are used. Verify the specified bytes, inspect the code and run it in a disposable Python 3.12 environment:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The recorded CPython 3.12.16 results:

```text
PASS original bytes differ
PASS canonical defaults reconcile A/B
PASS comment-inclusive comparison differs
PASS comment not present in default
PASS prefix difference remains by default
PASS prefix rewrite reconciles B/C
PASS text whitespace preserved by default
PASS strip_text reconciles B/D
PASS changed text still differs
PASS namespace URI still differs
PASS 10/10 known-answer checks
```

The observation file also preserves exact hashes for A and B before and after default normalization. The tests measure behavior of a specific function on six fixed values, not compliance of other XML processors, correctness of a business schema, resistance to hostile XML, or performance. For unknown XML, parser security and resource boundaries require a separately approved examination design. Do not feed real or untrusted objects to this classroom script.

## 4. Preserve an equivalence receipt, not just a digest

For an authorized source-to-derivative comparison, preserve source identities, sizes and hashes; document any enclosing archive and the selected part; then record tool/library build and configuration, canonicalization algorithm, all options (including defaults), text encoding of derived bytes, transformation errors and separately preserved normalized output. State the exact equality proposition: “these two values produced equal UTF-8 output under the stated tested transformation.” Do not shorten it to “both source files are identical.”

Maintain distinct negative controls where comments, whitespace, namespaces or text changes matter to the assigned technical question. If a source cannot be parsed, report the failure rather than silently comparing only parseable material. Preserve source order and parent/child relationships if extracting XML from packages. Source capture, parser output and a particular equivalence relation are different levels of review.

A signature workflow requires a separate, qualified validation of the stated signature, signed references, trust and policy; nothing about these comparison results verifies a real signature or establishes who produced a document. A qualified examiner and the authorized reviewer should determine which representation and interpretation are relevant, including any evidence from the application or collector that gives the data its meaning.
