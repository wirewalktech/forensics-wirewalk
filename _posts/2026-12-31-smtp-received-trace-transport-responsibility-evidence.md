---
title: 'SMTP mail transport evidence: distinguish Received header order, acceptance and delivery'
seo_title: 'SMTP Received Headers: Mail Transport and Delivery Evidence'
description: Use a repeatable offline header exercise to distinguish represented mail handling, SMTP acceptance, clock disagreement
  and actual mailbox delivery.
slug: smtp-received-trace-transport-responsibility-evidence
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0105
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/smtp-received-trace-transport-responsibility-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- Email evidence
- Logging
- Evidence quality
- Incident response
tools:
- Python
- SMTP evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Received header
- Message-ID
- SMTP acceptance record
- Mail queue record
filesystems: []
methods:
- Header interpretation
- Timestamp normalization
- Known-answer fixture validation
level: Intermediate
use_cases:
- Business email compromise evidence review
- Examiner training
- Mail transport analysis
version_scope: RFC 5321 and RFC 5322 (October 2008) source-reviewed December 31, 2026; closed specimen parsed in CPython 3.12.16.
execution_status: Two local Python processes produced identical transcripts for six known-answer synthetic header-review assertions.
  No real message, email account, mail system, SMTP transport, identity test or general Received parser validation was exercised.
prerequisites:
- Evidence preservation foundations
- Basic email transport concepts
- Python 3.12 for closed local exercise
related:
- email-mime-attachment-integrity
- business-email-compromise-evidence-readiness
- normalize-timestamps-without-inventing-a-timeline
- microsoft-365-audit-export-coverage
content_sha256: e962ab84967aa2a118ba62ea2478d9b6e3cb85ce4e11d6336e64d2e19cd5a06e
---

An email transport investigation may begin with an exported message and its Received header fields. Those fields can help establish a sequence of recorded mail-handling observations. They are not automatically a verified end-to-end delivery history, authenticated sender identity or proof that someone opened a message. SMTP acceptance at one hop is a different observation from the message reaching a mailbox and from a person reading it.

This reference focuses on RFC 5321 SMTP transport semantics and a closed Python exercise that interprets invented Received header data. It complements the [MIME attachment evidence guide](/writing/email-mime-attachment-integrity/) and [business email compromise readiness guide](/writing/business-email-compromise-evidence-readiness/). No mail system, user inbox, account, real message or network endpoint is involved.

## Distinguish transport responsibility from message appearance

[RFC 5321](https://www.rfc-editor.org/rfc/rfc5321.html), October 2008, describes the SMTP transaction and the responsibility a receiving SMTP server takes on after accepting the message at completion of data transfer. Sections 4.1.1.4, 4.2.5 and 6.1 are particularly relevant. A positive completion reply in that context is not a guarantee of later delivery to a user's mailbox: a relay may still need to transfer it onward, and subsequent errors may occur and be reported by another mail message.

The message structure and header fields are separately described in [RFC 5322](https://www.rfc-editor.org/rfc/rfc5322.html). An address displayed in a From field is not the same data item as an SMTP envelope reverse path, and a To field is not a complete authoritative envelope recipient list. Distinguish a header Message-ID from a server's internal queue or delivery identifier, which must be interpreted within that server's documented scope.

Use a matrix rather than merging these observations into one “sent” or “received” timestamp.

| Observation | Narrow interpretation |
|---|---|
| Message Date header | A represented message date, not the server's receipt clock |
| Received trace field | A represented handling observation at a named component |
| SMTP completion response | Acceptance for responsibility at the responding hop, under the recorded transaction context |
| Queue or relay record | State reported by the particular mail system at its processing stage |
| Mailbox record | Observation about the identified mailbox or store |
| Account activity record | Separate authenticated application observation if within authorized evidence |

Mailbox state, queue state, message bytes and account activity may be captured at different times and may have different retention. A message's presence in one export cannot independently establish all of them.

## Read the trace in its preserved ordering

RFC 5321 section 4.4 describes the prepending of Received information during normal SMTP handling and the content of the source/receiving host observations. The topmost Received field in a conforming chain corresponds to a later receiving action than the lower fields. This is a statement about prepend order, not proof of chronological clock accuracy or historical authenticity.

An earlier, lower trace field can already have been part of a message when it crossed a boundary. A preserved copy proves what bytes were present in that copy, not automatically that every reported hop was genuine. Identify which boundaries are covered by independently trusted server evidence. At an authorized organization boundary, the receiving service's own retained transport record may provide stronger corroboration of the connection it actually observed than an uncorroborated text header farther down the chain.

Preserve both reported source name and connection-address information if present. The [RFC 5321 trace specification](https://www.rfc-editor.org/rfc/rfc5321.html#section-4.4) distinguishes reported greeting information and the observed source of an SMTP connection. An IP observation still does not identify a particular device owner or person: relays, intermediaries, translation and shared infrastructure can intervene.

Do not sort the original Received fields by their displayed date. Preserve their physical order and separately extract a time-derived table. Different source clocks may invert adjacent reported times, and normalization must retain timezone offsets. A missing or ambiguous timestamp should remain unresolved, rather than being assigned the next timestamp in a claimed sequence.

## Execute a closed header-preservation exercise

The script below generates one fictional RFC-style message in memory using reserved .invalid domains. It parses only that hardcoded specimen, extracts the repeated Received fields and compares offset-aware timestamp values. Its purpose is a known-answer interpretation lab, not general-purpose Received syntax parsing. The final semicolon split works for these deliberately simple fixture fields and must not be adopted uncritically for arbitrary headers.

Save the literal script in a disposable local directory and run it with Python 3.12. No third-party library, mail client, mail server, external URL, evidence file or credential is required. The script performs no delivery or network operation.

```python
from email.parser import BytesParser
from email import policy
from email.utils import parsedate_to_datetime

raw = (
    b"Received: from relay.invalid by inbox.invalid; Thu, 31 Dec 2026 11:00:01 -0500\r\n"
    b"Received: from edge.invalid by relay.invalid; Thu, 31 Dec 2026 16:00:03 +0000\r\n"
    b"Received: from origin.invalid by edge.invalid; Thu, 31 Dec 2026 15:59:58 +0000\r\n"
    b"From: training@origin.invalid\r\nTo: reader@inbox.invalid\r\n"
    b"Date: Thu, 31 Dec 2026 15:00:00 +0000\r\n"
    b"Message-ID: <fixture@origin.invalid>\r\nSubject: Lab\r\n\r\n"
    b"Received: body text is not a header.\r\n"
)
msg = BytesParser(policy=policy.default).parsebytes(raw)
received = msg.get_all("Received")
assert len(received) == 3
print("PASS three header Received fields")
assert str(received[0]).startswith("from relay.invalid by inbox.invalid")
assert str(received[-1]).startswith("from origin.invalid by edge.invalid")
print("PASS top-to-bottom order preserved")
times = [parsedate_to_datetime(str(value).rsplit(";", 1)[1].strip())
         for value in received]
# Differences compare aware datetimes, converting to compatible instants.
assert (times[0] - times[1]).total_seconds() == -2
print("PASS adjacent recorded times invert by 2 seconds")
assert (times[1] - times[2]).total_seconds() == 5
print("PASS earlier adjacent recorded times differ by 5 seconds")
assert "body text" in msg.get_payload()
assert all("body text" not in str(value) for value in received)
print("PASS body text excluded from headers")
assert str(msg["Message-ID"]) == "<fixture@origin.invalid>"
print("PASS message identifier retained as header only")
print("6/6 synthetic known-answer checks passed")
```

Two local CPython 3.12.16 process executions reproduced the following transcript. The script SHA-256 was `364520a5c6849cadb38d505f5084c1321100d779a028e4f77d0414e2268bb558`.

```text
PASS three header Received fields
PASS top-to-bottom order preserved
PASS adjacent recorded times invert by 2 seconds
PASS earlier adjacent recorded times differ by 5 seconds
PASS body text excluded from headers
PASS message identifier retained as header only
6/6 synthetic known-answer checks passed
```

The specimen's topmost field is recorded at 11:00:01 with a minus-five-hour offset. The next field is recorded at 16:00:03 UTC, so the reported times invert by two seconds after offset-aware comparison. The physical ordering is still retained. The two-second numerical difference is not a measured relay delay, and nothing identifies which of the hypothetical clocks is accurate.

The message body contains text beginning with Received:; it is not an additional enclosing header field. The test checks that this text does not enter the parsed header list. It also checks the fixture's Message-ID as a header value only, not as proof of globally unique delivery.

## Document a bounded transport question

For an authorized evidence assessment, preserve the message bytes, acquisition representation, source mailbox or export context and digest. An export format may rewrite line endings or serialize message structure differently; distinguish the original available representation from any parser-produced derivative.

Keep exact message identity and trace-field index, complete untouched field text, parser policy and version, normalized timestamp, recorded offset, clock uncertainty and source limitations. If independently supplied transport events are available, preserve their service and queue identifiers with the exact event locator and retention/export scope. A transformed dashboard cannot stand in for the original record when the difference matters to a finding.

Avoid joining solely on a Message-ID across unrelated systems. Require documented service instance, time context and other supporting transaction attributes before linking message representations. If email transport records show one hop accepted responsibility but lack the evidence for onward transfer or mailbox state, state the narrower fact rather than treating the chain as complete.

An acceptable fictional statement is: “The preserved specimen contains three Received fields in the listed byte-order-derived sequence; the normalized adjacent timestamps disagree by two seconds in the stated direction. The message's actual origin and delivery were not independently corroborated.” If applied to an actual authorized matter, mark unverified stages explicitly and seek qualified examination and counsel where required.

## Validation boundary

RFCs 5321 and 5322 were reviewed December 31, 2026, for the SMTP and message-field semantics applied in this exercise. Six known-answer checks ran twice with identical output. No native MTA, real message, mailbox, transport, SMTP transaction, full Received grammar parser, identity control or email authentication service was tested. The exercise makes no inference about a sender, recipient, delivery success or human activity.
