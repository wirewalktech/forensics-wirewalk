---
title: "Email MIME evidence: preserve message bytes, decoded attachments and parent-child relationships"
seo_title: "Email MIME Forensics: Attachment Integrity and Evidence Families"
description: "A reproducible synthetic EML exercise for reconciling raw messages, transfer encoding, decoded attachments and parent-child metadata without treating Message-ID as proof of authorship."
date: '2026-12-31T08:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T08:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0063
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: email-mime-attachment-integrity
permalink: /writing/email-mime-attachment-integrity/
content_type: Research & Evidence Methods
format: Reproducible lab
topics: [Email evidence, Evidence quality, eDiscovery, Evidence preservation]
tools: [Python, MIME]
platforms: [Cross-platform, Email]
artifact_types: [EML message, MIME body part, Attachment, Message identifiers]
filesystems: []
methods: [Format validation, Integrity verification, Evidence family inventory]
use_cases: [Litigation support, Email evidence review, Business email compromise]
level: Intermediate
version_scope: "RFC 5322 (2008), RFC 2045 and RFC 2046 (1996), Python 3.12 email documentation; reviewed December 31, 2026. Actual lab Python 3.12.16."
execution_status: "Eleven known-answer checks in two identical local synthetic runs. No actual mailbox, email server, attachments from outside the fixture, production export or legal matter examined."
prerequisites: [Evidence preservation foundations, Basic email message structure, "Python 3.12 for optional local exercise"]
related: [business-email-compromise-evidence-readiness, microsoft-365-audit-export-coverage, build-an-evidence-preservation-record]
content_sha256: 112df1f377f4eeff106c9c5432004096f71ff246864b32cea4022ad20119ada6
---

An email attachment can contain identical bytes in two separately preserved messages that have different transport headers, MIME layouts, or filenames. Conversely, two records with the same message identifier can contain different bytes. A review workflow that collapses either observation into “the same evidence” may destroy otherwise meaningful context.

This reference explains how to keep message, part and relationship identities distinct. It is suitable for an authorized electronic-discovery review, an incident evidence inventory or a synthetic classroom exercise. It is not a method to access a mailbox or infer who acted from a header. For collection and incident-response readiness see [business email compromise](/writing/business-email-compromise-evidence-readiness/) and [Microsoft 365 audit export scope](/writing/microsoft-365-audit-export-coverage/).

## Three identities, three comparisons

[RFC 5322](https://www.rfc-editor.org/rfc/rfc5322.html) describes the Internet Message Format, including originator, destination, identification, and trace fields. In section 3.6.4, Message-ID is defined as an identifier associated with a message; additions such as transport trace fields can leave it unchanged. Actual exported values are evidence observations rather than proof that the sender conformed to the specification. Treat missing, reused or inconsistent identifiers as observations to investigate, not reasons to invent identifiers.

[RFC 2045](https://www.rfc-editor.org/rfc/rfc2045.html) defines MIME-related headers and transfer encodings. [RFC 2046](https://www.rfc-editor.org/rfc/rfc2046.html) describes media types including multipart structures whose boundaries separate body parts. A transfer-encoded representation can be different from another encoding of the same decoded bytes. A MIME part's declared name and media type are metadata, not necessarily accurate descriptions of its bytes.

| Object | Preserve or derive | Comparison |
|---|---|---|
| Original export representation | Preserve exact received EML bytes and export context | Raw representation digest |
| MIME part | Record structural path, declared headers and applicable decoding process | Encoded representation where available; decoded payload digest separately |
| Review family | Record the parent message and occurrence of each part | Stable parent identity and part locator |
| Rendered review item | Derive only in a separate approved process | Record tool settings, transformations and output digest |

A raw message digest applies to the obtained representation; it does not establish that the representation is exactly what was present at every mail transport hop. A mailbox system may hold structured records or convert a message to EML for export. Record that distinction and preserve the native export package when appropriate.

Two matching decoded attachment digests may justify deduplicating a working review rendition, subject to the approved processing rules, but preserve every source occurrence and family association. Two messages with an attachment common to both may have different recipients, timestamps, or body representations. The attachment digest cannot describe those differences.

## Build a family inventory without rendering content

The safest first question is whether the export faithfully represents the records that were requested, not whether a viewer shows a convincing message.

1. Record collection authority, mailbox or source identifier, export method, software/version, scope, pagination, date range and any missing records. Preserve source documents, receipts and the export's exact bytes under appropriate access restrictions.
2. On verified working copies, inventory messages with local stable evidence identifiers independent of Message-ID. Record raw lengths and digest, filenames and the source mapping; keep the original untouched.
3. Use a format-aware parser under containment approved for untrusted data. Record parsing version and policy, errors, unknown fields and malformed content. Do not fetch remote resources, open HTML in an active renderer, execute macros, or unpack archives casually.
4. Enumerate hierarchy, retaining path positions and parent identity through nested multiparts and nested messages. Record declared content type, transfer encoding, content disposition and filename as claims made by the representation. Where a payload is not safely decoded, report that status.
5. If authorized and safe, decode payload bytes without automatically trusting file names or saving them to paths supplied by the message. Record the algorithm, decoding status and derivative digest. Inspect only with suitable safeguards.
6. Build a cross-reference from each review item to all contributing parents and part occurrences; count omissions and material not parsed. Keep the provenance of each occurrence even when payloads are byte-equal.

Malformed or ambiguous MIME requires judgment. Libraries can recover structure without fulfilling every interpretation expected by a particular viewing application. A parser's success is not a completeness guarantee. A declared attachment may lack a conventional filename, and a multipart may contain alternatives that are displayed differently by different clients. Do not count the number of leaf parts as the number of user-visible attachments. Keep encrypted or password-protected payloads and unresolved referenced resources distinct from inspected content; this article does not describe bypassing protection.

## Reproduce a closed synthetic comparison

Download [check_mime.py](/assets/labs/email-mime-parts/check_mime.py) and [recorded results](/assets/labs/email-mime-parts/results.txt). The short program contains four invented messages with reserved example identities. It parses only these embedded bytes, does not write attachments, open a viewer, access a mailbox, or use a network. Read it, run it in an approved local Python 3.12 environment, then remove your downloaded training copies if no longer needed.

```console
python3 check_mime.py
```

Each message contains plain text and one declared binary attachment. The baseline attachment decodes to the three bytes `abc`. The second changes formatting of the base64 representation, the third changes the filename, and the fourth changes the payload. The Message-ID is deliberately reused to model conflicting observations rather than to represent valid distinct mail creation.

Two independent executions produced identical results on December 31:

```text
PASS leaf count
PASS MIME order
PASS decoded known digest
PASS folded encoding raw bytes differ
PASS folded encoding same decoded bytes
PASS renamed attachment raw bytes differ
PASS renamed attachment same decoded bytes
PASS renamed attachment filename differs
PASS changed payload
PASS reused message id
PASS no defects in original
11/11 known answers; Python 3.12.16
```

The tests exercise Python's [BytesParser](https://docs.python.org/3.12/library/email.parser.html) with an explicit policy and selected [email.message operations](https://docs.python.org/3.12/library/email.message.html). They are not a general parser validation, do not test real export formats beyond the toy messages, and do not cover malformed multipart, attachments at arbitrary nesting depth, encrypted payloads, character-set recovery or every transport encoding.

## Interpretation and reporting

Report raw-message identity, decoded-payload identity and context separately. For instance: “In the tested fixture, the first two message representations differed by bytes while the decoded attachment bytes agreed. The common Message-ID did not establish raw-message equality.” This avoids both an unwarranted assertion of alteration and a false conclusion that separate byte representations are the same exhibit.

In a real review, retain the source record and method used to associate a derivative with each message. Preserve counts and explicitly excluded items, and record any supported transformation. Work with counsel and qualified examiners on the actual production protocol and scope; processing decisions can have consequences for completeness and disclosure. This reference is educational and provides no legal advice or admissibility guarantee.

## Primary references

- IETF/RFC Editor, [RFC 5322, Internet Message Format, section 3.6](https://www.rfc-editor.org/rfc/rfc5322.html).
- IETF/RFC Editor, [RFC 2045, MIME Part One](https://www.rfc-editor.org/rfc/rfc2045.html) and [RFC 2046, MIME Part Two](https://www.rfc-editor.org/rfc/rfc2046.html).
- Python Software Foundation, [Python 3.12 email.parser](https://docs.python.org/3.12/library/email.parser.html) and [email.message](https://docs.python.org/3.12/library/email.message.html).

Documentation reviewed December 31, 2026.
