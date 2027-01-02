---
title: 'Apple property-list evidence: keep original serialization, typed logical values
  and archive references distinct'
seo_title: 'Apple Plist Evidence: XML, Binary and Typed Values'
description: Reproduce a controlled XML and binary property-list comparison; preserve
  source bytes and type distinctions before reporting decoded values and archival
  references.
slug: apple-plist-binary-xml-representation-evidence
permalink: /writing/apple-plist-binary-xml-representation-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0281
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Mobile evidence
- Filesystem evidence
- Evidence quality
tools:
- Python plistlib
- SHA-256
platforms:
- iOS
- macOS
- Cross-platform
artifact_types:
- XML property list
- Binary property list
- Typed decoded values
- Serialization digest
filesystems: []
methods:
- Representation comparison
- Source digest verification
- Known-answer validation
level: Intermediate
use_cases:
- Examiner training
- Structured artifact interpretation
- Parser provenance review
version_scope: Apple Foundation PropertyListSerialization documentation and Python
  3.12 plistlib reference; executed CPython 3.12.16 standard-library specimens.
execution_status: Fifteen native plistlib known-answer assertions passed twice with
  identical observations, including generated XML/binary digests. No actual Apple
  device, application preference store, keyed archive or native Foundation implementation
  examined.
prerequisites:
- Evidence preservation
- Basic structured data and hashes
- Disposable Python teaching environment
related:
- json-object-member-evidence
- sha256-file-manifest-verification
- macos-launchd-configuration-registration-runtime-evidence
content_sha256: 8a42678f9538881c489511920e539717a93d0cd2b7192e939ca153aba57f7d5d
---

Property lists can describe application preferences, configuration records and serialized data in Apple environments. An examiner might receive an XML property list while a second tool renders a binary one as a neatly formatted JSON-like display. A visual match is not necessarily an exact match of evidence representation. Conversely, mismatched native-file hashes need not mean every decoded value differs. This article distinguishes original byte identity, bounded comparison of logical values and application-specific interpretation using only small generated specimens.

Apple's [PropertyListSerialization documentation](https://developer.apple.com/documentation/foundation/propertylistserialization) describes serialization of supported Foundation value classes. Its [archiving guide](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/Archiving/Articles/serializing.html) explains important limits on preservation of object identity and class/mutability relationships in basic property-list serialization. The [CPython 3.12 plistlib reference](https://docs.python.org/3.12/library/plistlib.html) documents Python's XML and binary readers/writers and the separate UID token type. The local experiment tests the latter implementation, not every Apple parser or all configuration formats.

## 1. Preserve the native representation first

Calculate a digest on the unchanged authorized input before decoding it. Keep the native bytes, length, source path context or supplied archive member identifier, producer identity where established, and any source filesystem metadata separately. If the input is itself an exported logical record, do not claim the digest represents the original device file. It represents the bytes actually received.

For a derivative export, record the exact decoder version, options, input digest and output representation. A tool that reserializes a binary property list to XML has created a distinct artifact even when the displayed logical values match. Formatting, dictionary key emission order, binary object encoding and other serialization choices can affect byte identity. Hashing the XML derivative cannot stand in for hashing the binary source.

The reverse inference is equally important. If the two hashes differ, do not immediately report a material preference or configuration change. Establish that they refer to comparable source intervals and application contexts, then compare the supported typed logical values and record the specific differences. Only a documented comparison contract should define which representational variations are ignored.

A file extension does not establish valid content or even a supported representation. The original source and parser disposition need to be recorded. Do not feed arbitrary unreviewed archives or untrusted files into an unconstrained parser in a case review. The companion exercise is deliberately input-free and contains only fixed tiny byte arrays.

## 2. Treat type boundaries as evidence, not decoration

A boolean and an integer can be visually close in output and can even compare equal under Python's usual value equality. A string containing the characters “1” and a numeric integer are also easily conflated when a worksheet imports both as untyped cells. The underlying representation matters if the consuming application expects a particular field type.

| Native decoded value in the classroom | Review distinction |
| --- | --- |
| Boolean true | Boolean category, not numeric count |
| Integer 1 | Integer category |
| String “1” | Text category, not a parsed integer |
| Data byte array | Exact opaque bytes at this layer; not automatically a text string |
| Date object | Parser's returned date representation; record its time basis |
| UID token | A distinct token associated with archival encoding, not an automatically resolved object |

Python 3.12's plistlib uses ordinary Python data structures for the supported values. For this classroom we add explicit type tags to a limited comparison projection. This prevents boolean and integer equality from masking a type difference. The contract also sorts dictionary keys for logical comparison while preserving array order. It is intentionally not a general-purpose property-list canonical format and it cannot be substituted for the original digest.

Retain date values as their documented native type, along with the software's representation and time assumptions. The local Python 3.12.16 fixture decodes its generated date to a datetime without attached timezone information. That observation should not be used to infer the timezone settings of an Apple device or a real event. Separate the serializer's date rules, decoder's display semantics and any external time context. If comparing actual timestamps from heterogeneous artifacts, record a justified normalization independently and retain original values.

## 3. A successfully decoded dictionary is not necessarily a complete representation

The version-specific plistlib documentation notes its XML parser can ignore unknown elements. A generated fictional XML specimen with an unrecognized empty element demonstrates that behavior in the local version: the accepted logical result retains the supported dictionary entry and omits the extra element. That does not validate the input's suitability for another consumer or prove there were no unsupported elements in the original bytes. A parser success flag is narrower than complete semantic preservation.

Likewise, binary property lists can contain UID tokens in the context of keyed archives. The fixture generates a standalone token and verifies the decoder returns its distinct type. It does not implement keyed-object graph traversal or reconstruction. A reported UID token alone does not identify a natural person, prove membership in an object graph or establish the object's application meaning. If an exhibit requires that interpretation, use an independently validated archive-specific method on a suitable authorized copy, with explicit evidence of object references and producer/version scope.

Even in an ordinary dictionary, sorting keys can erase the original emission order from a derivative. In this exercise key order is ignored only for the defined logical comparison while array order remains meaningful. If the evidence question concerns original order, duplicate or invalid constructs, graph references or byte-level artifacts, this logical comparison cannot answer it. Keep failed or unsupported parses as distinct outcomes and retain their original bytes.

## 4. Reproduce the bounded native parser comparison

Save the [teaching script](/assets/labs/apple-plist-representation/lab.py), [instructions](/assets/labs/apple-plist-representation/README.md), [observations](/assets/labs/apple-plist-representation/observations.txt) and [SHA-256 manifest](/assets/labs/apple-plist-representation/SHA256SUMS). Verify their listed digests, then run the script with Python 3.12 in an empty disposable teaching folder. It generates both encodings in memory and accepts no paths or other external specimens.

Fifteen predefined known-answer checks ran twice with identical output in CPython 3.12.16:

- Difference of generated XML and binary bytes and SHA-256 digests, with equal type-tagged common values.
- Difference of dictionary key order at the byte level, while the bounded projection is equal.
- Retention of array order, opaque data, boolean and integer types.
- A decoded date with no attached timezone in this version and fixture.
- A separately typed binary UID token and the documented ignored-element behavior of the XML parser.

The companion file records the two actual generated-byte digests. Their values identify these deterministic classroom byte strings and are not a benchmark, test of actual system artifacts or proof about a Foundation implementation. A different serializer or configuration may produce different bytes even when the fixture's logical values survive.

For a review exercise compare the two generated file representations, then explain why neither digest can replace the other in a chain-of-custody manifest. Explain why the comparison projection must label boolean and integer types separately even though Python considers the corresponding simple values equal. The exercise's projection should remain distinct from the original outputs.

## 5. Document the interpretation boundary in reports

Name the original specimen and digest, decoding implementation/version, unsupported constructs, logical comparison scheme and exact affected fields. Record whether a value represents text, opaque data, an integer, a boolean, a timestamp representation or a distinct archival token. Link a derivative to the original with its own digest and reproduction instructions.

Do not infer an application's runtime behavior from a configuration value alone. The separate [launchd configuration and runtime evidence reference](/writing/macos-launchd-configuration-registration-runtime-evidence/) illustrates why persistent definitions and actual running state differ. A value stored in an Apple artifact likewise does not prove who changed it or whether it was acted on. If the native serialization is missing, the producer is uncertain, or only a flattened derivative is available, explicitly limit the finding to that representation. The [JSON parser evidence guide](/writing/json-object-member-evidence/) addresses another structured-data ambiguity and can be used to build a broader parser-validation plan.
