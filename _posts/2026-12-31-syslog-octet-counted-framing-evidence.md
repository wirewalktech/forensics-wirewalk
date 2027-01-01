---
title: 'Syslog evidence: distinguish transport framing, message parsing and received records'
seo_title: 'Syslog Framing Forensics: Octet Counts, Truncation and Message Evidence'
description: Reproduce eleven closed synthetic octet-framing checks and distinguish message boundaries, parser scope and collector
  completeness.
slug: syslog-octet-counted-framing-evidence
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0107
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/syslog-octet-counted-framing-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- Logging
- Network evidence
- Evidence quality
- Incident response
tools:
- Python
- Syslog evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Octet-counted byte stream
- Syslog message
- Collector export
- Frame parser result
filesystems: []
methods:
- Byte-level fixture validation
- Source scope assessment
- Parser boundary review
level: Intermediate
use_cases:
- Collector evidence quality review
- Defensive logging readiness
- Examiner training
version_scope: RFC 5424, RFC 5425 and RFC 5426 (March 2009), RFC 6587 (Historic; April 2012) source-reviewed December 31,
  2026. CPython 3.12.16 closed byte-string exercise, not native syslog processing.
execution_status: Two local Python executions reproduced 11 known-answer checks with identical stdout. Only invented bytes
  were processed; no native syslog system, transport, actual log, parser implementation validation or performance metric was
  exercised.
prerequisites:
- Basic byte/string and logging concepts
- Evidence preservation foundations
- Python 3.12 for offline fixture
related:
- pcap-packet-length-timestamp-coverage
- systemd-journal-native-export-json-evidence
- normalize-timestamps-without-inventing-a-timeline
- linux-audit-event-assembly-and-loss-evidence
content_sha256: bb44a3232247507a0c8c0dc6e869c14069943c7fa19ec2631ecc9e39148da4eb
---

A text file displayed by a log viewer is not necessarily equivalent to the original stream received by a syslog collector. Transport framing, character encoding, relay transformations, parser rejection, rotation and downstream export selection can each alter the representation. An apparent extra line may be part of one message; a successful parse of some records does not prove that all expected records reached the collector.

This reference explains the connection between message format and transport framing, then executes a closed known-answer exercise using synthetic bytes. No sockets, capture files, real logs or network service are used. The exercise is for already assembled local teaching bytes, not a collector implementation.

## Message semantics and transport semantics are separate

[RFC 5424](https://www.rfc-editor.org/rfc/rfc5424.html), March 2009, defines a syslog message representation that includes a priority/version header, timestamp and source-related fields, structured data and optional message text. Individual fields can have a permitted representation for unavailable values. The header's host, application, process and message identifiers have different intended purposes; a host label is not itself authenticated identity and a missing timestamp is not midnight.

Preserve the original fields and record any interpreted time or source identity as a derivative. Use the [timestamp uncertainty guide](/writing/normalize-timestamps-without-inventing-a-timeline/) when normalizing an already preserved observation.

The message representation is distinct from how messages are transported. The April 2012 historical record [RFC 6587](https://www.rfc-editor.org/rfc/rfc6587.html), explicitly classified Historic rather than an Internet Standards Track specification, documents legacy syslog over TCP in practice. Its sections 3.4.1 and 3.4.2 describe two different framing conventions:

- In octet-counted framing a decimal length and a space identify the following payload's byte count. The boundary does not depend on the appearance of a newline inside the payload.
- In non-transparent framing a delimiter marks message boundaries. The document describes the difficulty when that delimiter also occurs inside the message.

The separate standards-track TLS transport mapping is specified in [RFC 5425](https://www.rfc-editor.org/rfc/rfc5425.html); the UDP transport mapping is defined in [RFC 5426](https://www.rfc-editor.org/rfc/rfc5426.html). This exercise is not TLS or UDP parsing and does not recommend legacy TCP transport as a security design. Preservation questions should identify the actual transport and its implementation-specific behavior before interpreting a byte stream.

## Build a provenance map across record transformations

A collector may receive a transport representation, recognize a message boundary, parse message fields, enrich those fields, write a storage record and export a selected set. Each of these stages has separate semantics.

| Stage | Record for evidence review |
|---|---|
| Transport and source | Origin/relay context, connection or packet source, framing policy and transport identity |
| Receive representation | Exact source artifact, assembled bytes or documented message representation, scope and capture limits |
| Message selection | Boundary decisions, rejected/truncated fragments and any decoding behavior |
| Storage | Original arrival context, retention, transformations and integrity of stored objects |
| Export | Query scope, pagination, filtered rows, derived fields and raw-source locators |

A connection may be reliable at its transport layer while the application or storage layer loses or rejects a message. Equally, a storage index may contain a valid record even though its parent capture or source provenance is unavailable. Neither situation justifies claiming complete historical coverage. For a packet-level artifact, consult the [packet capture coverage reference](/writing/pcap-packet-length-timestamp-coverage/) instead of assuming its payloads were already assembled correctly.

Record the message's source timestamp, collector arrival time, pipeline processing time and export time as different observations. A relay-generated timestamp is not an independent corroboration of the claimed origin time. Likewise, preserve structured data and raw message bytes where supplied; do not present a decoded or enriched row as an unmodified original.

## Known-answer local exercise: count bytes, not displayed characters

The following closed Python exercise implements only a bounded octet-counted teaching parser. Its input is an in-memory byte string built inside the script, and it returns completed payloads plus the offset and status at the first unresolved boundary. An application that receives arbitrary chunks over a transport would need additional buffering and validation, and no such behavior is exercised here. The 4,096-byte specimen policy is a deliberate lab boundary, not an RFC 6587 protocol maximum. Only the generated fixture is used.

Run the literal script in a disposable local folder with Python 3.12, without network access. Its only imported module is the standard-library digest utility. No files are read or written by the script. The records use reserved .invalid labels.

```python
import hashlib

def split_counted(raw):
    """Closed, bounded teaching parser: one complete byte string, no network."""
    frames = []
    offset = 0
    while offset < len(raw):
        stop = raw.find(b' ', offset, min(offset + 6, len(raw)))
        if stop < 0:
            return frames, offset, "bad-prefix"
        token = raw[offset:stop]
        if not token or token[0] == 48 or not token.isdigit():
            return frames, offset, "bad-prefix"
        length = int(token)
        if length > 4096:
            return frames, offset, "lab-limit"
        end = stop + 1 + length
        if end > len(raw):
            return frames, offset, "short-payload"
        frames.append(raw[stop + 1:end])
        offset = end
    return frames, offset, "complete"

def frame(payload):
    return str(len(payload)).encode("ascii") + b' ' + payload

first = b'<14>1 - lab.invalid demo - A - one'
second = b'<14>1 - lab.invalid demo - B - caf\xc3\xa9\nend'
wire = frame(first) + frame(second)
case_list = [
    ("two frames", wire, [first, second], len(wire), "complete"),
    ("embedded LF", frame(second), [second], len(frame(second)), "complete"),
    ("byte length", b"6 caf\xc3\xa9!", [b"caf\xc3\xa9!"], 8, "complete"),
    ("character length incorrect", b"5 caf\xc3\xa9!", [b"caf\xc3\xa9"], 7, "bad-prefix"),
    ("truncated second", wire[:-2], [first], len(frame(first)), "short-payload"),
    ("leading zero", b"03 abc", [], 0, "bad-prefix"),
    ("missing separator", b"123abc", [], 0, "bad-prefix"),
    ("size policy", b"4097 " + b"x" * 4097, [], 0, "lab-limit"),
    ("empty", b"", [], 0, "complete"),
]
for label, raw, expected, expected_offset, status in case_list:
    result = split_counted(raw)
    assert result == (expected, expected_offset, status), (label, result)
    print(f"PASS {label}: {len(result[0])} frame(s), offset {result[1]}, {result[2]}")
assert len(second.split(b"\n")) == 2
print("PASS LF split disagrees with one counted frame")
assert hashlib.sha256(wire).hexdigest() == "dbb48498479dece74732ae712dbc4ad2c420eb684f10aa59da96e5e3752ecd78"
print("PASS specimen digest matches fixed known answer")
print("11/11 synthetic known-answer checks passed")
```

The actual transcript from CPython 3.12.16 on this local environment was reproduced in two independent processes. Script SHA-256: `6eb1c8ef7391545644f874e90639b2f0175afd928d216204037adcfbc489d2f6`.

```text
PASS two frames: 2 frame(s), offset 80, complete
PASS embedded LF: 1 frame(s), offset 43, complete
PASS byte length: 1 frame(s), offset 8, complete
PASS character length incorrect: 1 frame(s), offset 7, bad-prefix
PASS truncated second: 1 frame(s), offset 37, short-payload
PASS leading zero: 0 frame(s), offset 0, bad-prefix
PASS missing separator: 0 frame(s), offset 0, bad-prefix
PASS size policy: 0 frame(s), offset 0, lab-limit
PASS empty: 0 frame(s), offset 0, complete
PASS LF split disagrees with one counted frame
PASS specimen digest matches fixed known answer
11/11 synthetic known-answer checks passed
```

The closed cases yield different observations: the second message contains an embedded line feed, but counted framing retains it in one payload. The UTF-8 character requires two bytes; a length calculated from displayed characters can stop inside a payload or leave a residual byte. The deliberately truncated specimen preserves the first complete frame and reports the unresolved offset of the second. It does not silently count that trailing fragment as a complete event.

The checks use independently specified expected payload lists, stopping offsets and status values, and a fixed digest of the byte specimen. The empty case establishes that zero parsed messages can be correct for a zero-byte provided artifact; it cannot establish that nothing occurred at an actual source. This lab does not examine RFC 5424 structured-data escaping, malformed-message acceptance, streaming TCP reassembly, alternative delimiter conventions, UDP delivery, TLS authentication or collector sustainability. It also does not prove that the toy splitter is a complete compliant parser.

## Review and acceptance

The objective is to make interpretation repeatable without modifying original evidence. If supplied records may have passed through framing or decoding transformations, preserve the exact representation and its hash, identify the documented method and version used, then reproduce only in an approved isolated working context. Record any prefix parse failure, truncation, size policy, undecoded byte or unsupported representation; do not overwrite an original or repair the first parse error in place.

An appropriate narrow statement might be: “The offline supplied octet-counting specimen yielded one complete message before an unresolved short payload at offset X. The extracted message list is not a complete history.” If the documented framing mode was not available in a real case, state that uncertainty. A successful derivation establishes only the meaning and repeatability of the identified input and method.

RFC 5424, RFC 6587 and the cited transport-mapping standards were source-reviewed December 31, 2026. Two closed synthetic executions reproduced 11 known-answer assertions. No real syslog implementation, network session, production log, collection endpoint, customer data, transmission, parser benchmark or performance measurement was tested.
