---
title: 'IMAP mailbox evidence: reconcile UIDVALIDITY, UID and changing sequence numbers'
seo_title: 'IMAP Forensics: UIDVALIDITY, UID and Mailbox Identity'
description: Distinguish durable mailbox-generation message identity from changing
  sequence position, delivery counters and exported message bytes with a closed teaching
  exercise.
slug: imap-uidvalidity-mailbox-identity-evidence
permalink: /writing/imap-uidvalidity-mailbox-identity-evidence/
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0257
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Email evidence
- Evidence quality
- Digital preservation
tools:
- IMAP
- Python
- Evidence worksheet
platforms:
- Cross-platform
- Mail server
artifact_types:
- UIDVALIDITY receipt
- UIDNEXT receipt
- Message sequence map
- Mailbox export
filesystems: []
methods:
- Identity reconciliation
- Known-answer validation
- Provenance documentation
level: Intermediate
use_cases:
- Authorized email evidence review
- Examiner training
- Migration evidence
version_scope: RFC 9051 (IMAP4rev2, August 2021), §§2.3.1.1–2.3.1.2 and 7.5.1; fixed
  CPython 3.12.16 cases.
execution_status: 10 closed synthetic known-answer checks passed twice with identical
  output in CPython 3.12.16. No native service, real account, network, hardware, performance
  or production operation tested.
prerequisites:
- Mailbox identity and server scope
- Immutable evidence copies
- Disposable local Python environment
related:
- email-mime-attachment-integrity
- smtp-received-trace-transport-responsibility-evidence
- exchange-online-message-trace-evidence
- build-an-evidence-preservation-record
content_sha256: a104fb69ea4015a53b446ff179b2642edf1d07304102cb0c1a2df2d6603ad871
---

Two mailbox exports made an hour apart may assign different relative positions to the same underlying message. A comparison that pairs their row numbers can silently substitute one message for another. Pairing only the IMAP UID has a different failure: a new mailbox generation or a different mailbox can legitimately use the same integer. The artifact examined here is a previously authorized export or normalized receipt from an IMAP4rev2 environment, not a method to access a mailbox, search someone's correspondence, or make changes to a service.

The protocol distinction is in [RFC 9051](https://www.rfc-editor.org/rfc/rfc9051.html), especially §2.3.1. Read the applicable server and exporter version documentation as well: an export column named "ID" is not necessarily the protocol UID. A proprietary API message ID may have different lifetime and scope.

## 1. Establish the namespace before comparing values

The review begins with the account and service identity from the approved collection record. Preserve a stable case pseudonym for the server and the account or mailbox namespace, the mailbox as reported by that source, the selection or equivalent receipt and the reported UIDVALIDITY. The sender's address, recipient's address, Message-ID header and display folder name are not safe substitutes for these fields. An organization may migrate services while keeping the same visible address and folder names. Document the connection or endpoint provenance from the original collection record; a displayed server label alone may not distinguish a restored instance.

The IMAP specification defines UID with a nonzero unsigned 32-bit representation. UIDVALIDITY is another mailbox value. The UID is intended to persist across sessions; otherwise a change in UIDVALIDITY distinguishes the new numbering generation. In the same mailbox namespace on the same server, the tuple consisting of mailbox name, UIDVALIDITY and UID refers to a single message (which may subsequently have been removed). Across servers or accounts, no such equivalence follows. Preserve the integers as integers, not spreadsheet rounded values or strings sorted lexicographically.

A report should retain separate rows for the selection receipt and the subsequent message attributes; the latter may have been captured in another session. A valid UID with an absent selection generation is an incomplete identity comparison. If the supplied records disagree about the generation or instance, retain both rather than choosing whichever agrees with a screenshot.

## 2. Separate message identity, relative position and mutable attributes

Message sequence number is a position in the current mailbox, not the UID. As RFC 9051 §2.3.1.2 describes, when a message is expunged, subsequent message positions decrease; a later message can occupy a position that previously identified a different item. The resulting shift is not an example of UID reuse within a generation.

In a classroom export with four messages, the positions 1 through 4 initially refer to UIDs 11, 15, 41 and 44. Removing the second position makes position 2 refer to UID 41, not 15. If a subsequent already recorded removal also names position 2, its referred UID is now 41. This is why the original chronological order of sequence-map updates matters. RFC 9051 §7.5.1 describes the immediate renumbering after a server EXPUNGE response. The exercise below models the received position updates only; it does not issue any mailbox command.

Mutable attributes such as flags are time-specific observations and can change while the identifier remains stable. An observed flag is not person attribution. In contrast, the protocol identity is meant to preserve message text and certain immutable attributes within that specific scope. A mismatching body digest attached to the same scoped identifier warrants examining byte representation, export conversion or inconsistent receipts rather than declaring the contents equivalent solely from the UID.

## 3. Interpret delivery indicators without claiming missing messages

UIDNEXT is the predicted UID for a new arrival; within an unchanged UIDVALIDITY generation a changed value can indicate UID allocation or additions, even if added messages were subsequently expunged. RFC 9051 section 6.3.12 also allows UIDNEXT to change after a failed APPEND whose mailbox state was otherwise restored; the receipt alone does not establish completed delivery. UID assignment is increasing but not necessarily contiguous. If a received export contains UIDs 41 and 44, this does not establish that the mailbox previously contained exactly two additional messages with UIDs 42 and 43. Nor does a UIDNEXT value guarantee a message with exactly that UID will exist.

A meaningful coverage review compares the authorized collection's selection criteria and intervals, observed generations, source pagination or response inventory, exporter transformations and missing/error states. A selected folder's export does not represent another folder, another account, server queues, removed messages or backups. An absent row after migration cannot establish destruction; a complete export of a chosen interval still may not capture historical removals.

| Observed comparison | Narrow conclusion | Additional evidence needed |
| --- | --- | --- |
| Same server, namespace, generation and UID | Same scoped message identifier | Original bytes and collection provenance |
| Same UID, differing generation | Separate identifier scope | Mapping through export or migration receipts |
| Same position, different UID | Position is not stable identity | Received position-map sequence |
| Higher UIDNEXT within same generation | Allocation or addition indication, not proof of completed delivery; failed APPEND is a documented exception | Delivery logs or other preserved records |
| No generation receipt | Durable identifier matching not assessable | Approved generation and source namespace record |

## 4. Preserve the comparison worksheet

An examiner may receive a full message export, individual MIME sections, normalized metadata or a display printout. Record which representation each hash covers; do not compare a raw message digest against an attachment digest. Keep the original bytes and audit the exported representation as a derived artifact, as discussed in the [MIME attachment integrity reference](/writing/email-mime-attachment-integrity/). Retain any collection time and server-reported time separately with their clock limitations.

For the closed exercise, compare each pair with the four scoped fields first, then evaluate the position map independently. The script deliberately ignores position during identity comparison; it accepts no network source and does not parse wire records. It assumes the first two fields are already established stable pseudonyms covering both service and account/mailbox namespace. The removal list is an ordered known map, not a partial response capture. A missing generation is explicitly unresolved, and the out-of-range case rejects rather than manufacturing an unseen message.

In a real report attach the two identified receipt references, scope keys, original and derived values, any mutable attribute, and the status of independent byte comparison. Distinguish a matching identity from agreement of displayed text, a delivery event, attribution, legal authenticity or completeness. Refer preservation decisions to the authorized examiner or counsel where appropriate and do not repeat collection merely to remove an inconvenient gap.

## Reproduce the closed teaching exercise

- [Teaching script](/assets/labs/imap-mailbox-identity/check_receipts.py)
- [Observed output](/assets/labs/imap-mailbox-identity/observed-run.txt)
- [Instructions and scope](/assets/labs/imap-mailbox-identity/README.md)
- [SHA-256 manifest](/assets/labs/imap-mailbox-identity/SHA256SUMS)

Save the four linked files together in a new classroom directory, inspect the script, check the listed byte hashes and execute only the local teaching script. It uses fixed synthetic values and Python's standard library.

```sh
sha256sum --check SHA256SUMS
python3 check_receipts.py
```

Actual captured stdout from CPython 3.12.16, repeated identically:

```text
position changed: same-scoped-identifier
same position different UID: uid-differs
generation changed: generation-differs
different mailbox: mailbox-scope-differs
different server: mailbox-scope-differs
missing generation: identity-not-assessable
missing UID: identity-not-assessable
remove position 2: [11, 41, 44]
remove new position 2: [11, 44]
out-of-range position: rejected
PASS 10 known-answer checks
```

No vendor service, production data or native protocol implementation was tested. These known answers check the defined classroom method only. A passing manifest confirms the delivered bytes listed in it, not their origin or completeness. Preserve the script, fixture version and exact output separately from the original evidence in any documentation-only review.

## Sources

- IETF, [RFC 9051: Internet Message Access Protocol (IMAP) Version 4rev2](https://www.rfc-editor.org/rfc/rfc9051.html), August 2021, §§2.3.1.1–2.3.1.2, 2.3.2 and 7.5.1.

Primary documentation reviewed January 1, 2027 ET.
