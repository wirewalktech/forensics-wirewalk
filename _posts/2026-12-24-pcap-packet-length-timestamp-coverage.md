---
title: 'PCAP and PCAPNG evidence: packet lengths, timestamps and capture coverage'
description: 'A reproducible offline packet evidence lab distinguishing captured and original byte counts, interface snapshot lengths, timestamp resolution, file order and unknown network coverage.'
slug: pcap-packet-length-timestamp-coverage
date: '2026-12-24T10:49:46-05:00'
author: Wirewalk Forensics Editorial
content_type: Technical Guides
topics:
- Network evidence
- Evidence quality
- Timestamps
- Evidence preservation
tools:
- Python
- Wireshark
- TShark
platforms:
- Cross-platform
- Linux
filesystems: []
level: Beginner
prerequisites:
- Basic command-line use
- Python 3.12
- New isolated local training directory
layout: article
editorial: true
issued: '2026-12-24'
revised: '2026-12-24'
version: '1.0'
format: Reproducible lab
artifact_types:
- PCAP
- PCAPNG
- JSON
methods:
- Capture coverage assessment
- Timestamp interpretation
- Working-copy verification
use_cases:
- Network evidence quality review
- Capture scope documentation
- Parser validation
version_scope: 'Classic PCAP 2.4 and limited PCAPNG 1.0 fixture; IETF drafts PCAP-09 and PCAPNG-06; CPython 3.12.16; Wireshark Frame reference through 5.0.1.'
execution_status: 'Two synthetic files generated and parsed locally on Linux; eight tests passed and second run matched bytes. Wireshark/TShark commands are documentation-reviewed, not executed.'
permalink: /writing/pcap-packet-length-timestamp-coverage/
doc_id: WW-F-A-0007
related:
- build-an-evidence-preservation-record
- normalize-timestamps-without-inventing-a-timeline
- preserve-windows-event-logs
figure: /assets/publication/pcap-packet-length-timestamp-coverage.svg
figure_alt: 'The third classic PCAP record stores 64 of 96 declared bytes, while the third PCAPNG record stores all 96 at another interface with a larger snapshot length.'
figure_caption: 'Original comparison of the measured synthetic fixture records. Capture settings differ; whole-network observation was not tested.'
last_modified_at: '2026-12-24T10:49:46-05:00'
content_sha256: 35bbd244427cd60bc58a03474b8682f1efa7baa80bc57fb7b506ac9017f3b4e8
---

A packet capture can contain the right number of records but omit the part of a packet that would answer the question. It can also contain nanosecond timestamps without an accurate clock. Before interpreting protocol behavior from a capture, establish which bytes and time indications are actually present, then consider what the capture system may never have recorded.

This tutorial generates two tiny, artificial capture files and examines their container metadata. No interface is opened, no frame is transmitted, and no real address, device or person is investigated. Only approved training data is in scope. The examples do not establish authority to intercept or disclose anyone's traffic.

**Validation:** the Python lab ran on December 24, 2026 using CPython 3.12.16 on Linux x86_64. The article also gives a separate documentation-reviewed Wireshark/TShark check, not a measured Wireshark compatibility result. The format references are the September 2026 IETF [PCAP draft revision 09](https://datatracker.ietf.org/doc/html/draft-ietf-opsawg-pcap-09) and [PCAPNG draft revision 06](https://datatracker.ietf.org/doc/draft-ietf-opsawg-pcapng/06/); both are works in progress, not final standards.

## 1. Distinguish three different quantities

Capture evidence can be counted by file size, by records and by packet data. These quantities answer different questions.

| Quantity | What it means for this exercise |
|---|---|
| File size | Total bytes on disk, including format headers and packet record data. |
| Captured packet length | Packet-data bytes stored for a record, excluding its container metadata and any PCAPNG alignment padding. |
| Original packet length | The producer's declared length before capture slicing or other capture-length limits. This is a metadata field, not independent proof of a physical frame's size. |
| Snapshot length (snaplen) | The upper limit on the bytes a capture configuration retains per packet. |
| Record count | Number of stored packet records, not the number of packets traversing the entire monitored network. |

Classic PCAP 2.4 stores one link type and snaplen for the file. Its record headers contain both length fields and a timestamp with separate seconds and fractional parts. PCAPNG can describe multiple interfaces. Its Enhanced Packet Block identifies an interface within the current section and carries both length fields; its timestamp must be interpreted using that interface description. A capture with multiple sections needs section-aware interface identifiers, not a global assumption that interface 0 always means the same thing. See [PCAP-09, §§4–5](https://datatracker.ietf.org/doc/html/draft-ietf-opsawg-pcap-09) and [PCAPNG-06, §§4.1–4.3](https://datatracker.ietf.org/doc/draft-ietf-opsawg-pcapng/06/).

A saved record with 64 captured bytes and 100 original bytes has a 36-byte difference. That is evidence of a length discrepancy in the file; the omitted bytes cannot be reconstructed merely from those lengths. It does not mean 36 separate packets were lost.

Conversely, equal length fields indicate no truncation according to those fields. They cannot certify that every frame on the network was recorded, that all relevant paths were visible or that the exporter reported lengths correctly. Historical files can have inconsistent lengths; the PCAP draft discusses reader and writer behavior for a recorded original length smaller than the captured length. Treat such inconsistencies as review items rather than silently repairing the preserved source.

## 2. Generate fixed training files in a new directory

Download these files:

- [Fixture generator and limited metadata reader](/assets/labs/packet-evidence/packet_fixture.py)
- [Known-answer and negative-control tests](/assets/labs/packet-evidence/test_packet_fixture.py)
- [Lab instructions and scope](/assets/labs/packet-evidence/README.md)
- [Observed JSON record inventory](/assets/labs/packet-evidence/observed-report.json)
- [Captured local terminal validation](/assets/labs/packet-evidence/verification.txt)

Read both Python files before running them. No package installation, administrator privileges or network connection is needed. The command accepts an output directory, not a supplied capture. It creates new files and refuses an existing directory.

From the directory containing the downloaded scripts:

```sh
python3 --version
python3 packet_fixture.py lab-output
python3 -m unittest -v test_packet_fixture.py
```

On Windows, use the installed Python 3.12 interpreter command instead if necessary. That execution environment was not tested here.

The generator makes three inert Ethernet-format frames with declared lengths of 60, 100 and 96 bytes. The classic PCAP file retains at most 64 bytes from each. The PCAPNG file has two synthetic interface descriptions: interface 0 limits retained bytes to 64 with microsecond timestamp resolution; interface 1 has a 128-byte limit and nanosecond resolution. The third PCAPNG record belongs to interface 1. No actual interfaces were used.

The third record is deliberately recorded with a time earlier than the second. This lets the exercise distinguish order in the file from order by timestamp.

## 3. Inspect the measured fixture results

The local script printed the following record inventory. The epoch numbers are invented timestamp fields written by the fixture generator, not historical observations.

```text
pcap: records=3 captured=188 original=256 truncated=2 omitted=68 time_regressions=1
  #1 interface=file-scope epoch=1704067200.100000 captured=60 original=60
  #2 interface=file-scope epoch=1704067200.300000 captured=64 original=100
  #3 interface=file-scope epoch=1704067200.200000 captured=64 original=96
pcapng: records=3 captured=220 original=256 truncated=1 omitted=36 time_regressions=1
  #1 interface=0 epoch=1704067200.100000 captured=60 original=60
  #2 interface=0 epoch=1704067200.300000 captured=64 original=100
  #3 interface=1 epoch=1704067200.200000123 captured=96 original=96
Capture loss and clock accuracy: not measured (synthetic fixture)
```

The excerpt omits only the two file-size/hash lines, retained in the downloadable validation log. The complete file and record totals are:

| Measurement | Classic PCAP | PCAPNG |
|---|---:|---:|
| File bytes | 260 | 408 |
| Stored packet records | 3 | 3 |
| Sum of captured packet lengths (bytes) | 188 | 220 |
| Sum of declared original lengths (bytes) | 256 | 256 |
| Records reporting truncation | 2 | 1 |
| Sum of omitted record bytes | 68 | 36 |
| Timestamp regressions in file order | 1 | 1 |

The two captured-byte totals differ because the generator deliberately uses different settings for the third record. PCAPNG's additional interface metadata is useful, but its file format does not guarantee greater capture quality. These are deterministic fixture results, not a network benchmark. No packets-per-second, network rate, loss fraction or acquisition throughput was measured.

Eight known-answer and negative-control tests passed. The tests check metadata values, deterministic fixture generation, shortened classic PCAP data, an out-of-range microsecond fraction, an invalid PCAPNG closing block length and an unknown PCAPNG interface ID. A second clean run produced identical capture files and JSON. The known outcomes are a check of our small teaching implementation, not a validation of arbitrary captures or commercial forensic software. The parser deliberately refuses unsupported variants rather than claiming a general PCAPNG implementation.

## 4. Preserve timestamp representation before interpreting chronology

The synthetic classic PCAP timestamp for record 3 is `1704067200.200000`: seconds since the Unix epoch plus a six-digit fraction. The corresponding PCAPNG record uses the nanosecond-resolution interface and has value `1704067200.200000123`. That difference is 123 nanoseconds in the written fixture; it says nothing about the accuracy of a capture clock.

The PCAP file's magic number identifies endianness and the timestamp unit. The PCAPNG Enhanced Packet Block's high and low words represent a count of time units; the interface's `if_tsresol` describes the unit and `if_tsoffset` can specify an offset. The fixture uses decimal resolutions and no offset. Real PCAPNG sources can use binary resolutions, offsets or additional packet block types, including records without timestamps. See [PCAPNG-06, §§4.2–4.4](https://datatracker.ietf.org/doc/draft-ietf-opsawg-pcapng/06/) and the [Wireshark timestamp guide](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvTimestamps.html).

The earliest written time in each fixture is record 1. The latest is record 2. The written times therefore span 200 milliseconds, even though record 3 appears last in file order. Neither this interval nor the last-record time proves when collection started or stopped.

For a lawful working copy, retain the original timestamp value and record number, interface and units. Store normalized times as a derivative alongside clock calibration or uncertainty records. If two sources cannot be reliably aligned, report the uncertainty rather than forcing a total ordering. The article [Normalize timestamps without inventing a timeline](/writing/normalize-timestamps-without-inventing-a-timeline/) provides a complementary method for documenting the transformation.

## 5. Optional independent viewer check

The official [Wireshark Frame field reference](https://www.wireshark.org/docs/dfref/f/frame.html), listing versions through 5.0.1 when checked, documents `frame.number`, `frame.len`, `frame.cap_len`, `frame.interface_id` and `frame.time_epoch`. On an isolated workstation with a maintained, approved local installation of TShark, these documented commands request only metadata from the generated files. The `-r` input is a local fixture and `-n` disables name resolution. Do not substitute a live interface or a real case capture.

```sh
tshark --version

tshark -n -r lab-output/synthetic.pcap -T fields \
  -e frame.number -e frame.time_epoch -e frame.len -e frame.cap_len

tshark -n -r lab-output/synthetic.pcapng -T fields \
  -e frame.number -e frame.interface_id -e frame.time_epoch \
  -e frame.len -e frame.cap_len
```

These commands were reviewed against the [TShark manual](https://www.wireshark.org/docs/man-pages/tshark.html) but not executed during this lab. The intended observations are the three records, matching lengths, and correct per-interface timestamp interpretation. Do not copy the Python output into a Wireshark report as if it were TShark output. If an approved viewer disagrees, record its installed version, actual output and affected field before reaching a conclusion.

A useful documented companion is [Capinfos](https://www.wireshark.org/docs/man-pages/capinfos.html). The tool's packet-size total describes original lengths, whereas physical file size includes metadata. Its earliest and latest times can differ from first and last record order; it also reports timestamp ordering and file hashes. Those are file-level checks, not proof of complete network coverage.

Wireshark's [Capture File Properties](https://www.wireshark.org/docs/wsug_html_chunked/ChStatSummary.html) view distinguishes the captured and displayed record populations. A display filter hides some records in the viewer; a capture-time filter may prevent those records from being saved in the first place. Clear display filters for an inventory, and record any exclusions or exported subset separately. See the [display filtering guide](https://www.wireshark.org/docs/wsug_html_chunked/ChWorkDisplayFilterSection.html).

## 6. What a genuine capture preservation record needs

File format validation cannot replace capture provenance. For a separately authorized evidence package, keep these questions explicit:

| Record | What it helps establish | What it does not establish alone |
|---|---|---|
| Capture source and position | The specific collector, interface, direction where known and observation boundary. | Visibility into every other path or endpoint. |
| Start/stop and rotation history | Intended collection interval and supplied files. | Continuous operation throughout that interval. |
| Capture settings and changes | Snaplen, link type, selection filters and configuration that may explain scope. | What omitted packet bytes contained. |
| Dropped-record statistics | Collector-reported counters, where supplied, with their definitions and coverage. | Zero loss at other collection stages. |
| Clock documentation | Source time basis, calibration checks, available resolution, potential adjustment. | Exact time of an independently unobserved event. |
| Format and file inventory | Byte count, file hash, section/interface metadata and processing history. | Correctness of every declared field or provenance claim. |

PCAPNG can carry optional Interface Statistics Blocks with collector-reported counters. Their absence is not evidence of no loss. A recorded zero applies only to the supplied counter and its defined observation boundary. Preserve counter provenance and obtain other evidence of capture continuity before relying on gaps. [PCAPNG-06, §4.6](https://datatracker.ietf.org/doc/draft-ietf-opsawg-pcapng/06/).

Keep master files under appropriate access control and examine verified working copies. Hash before and after copying, but remember that matching hashes verify byte identity, not whether every relevant packet was captured. Capture files and associated names, comments or optional data can expose sensitive material; limit access and never upload case captures to this publication or unapproved services. Document any conversion, export, merge, redaction or timestamp transformation as a derivative; retain the original format and source metadata.

The [Evidence preservation record](/writing/build-an-evidence-preservation-record/) supplies a practical inventory method. For actual investigations, use a qualified examiner and counsel to resolve authority, scope, privacy and disclosure constraints.

## 7. Reproduce, verify and report only supportable findings

For the training files only, rerun into a new directory:

```sh
python3 packet_fixture.py second-output

# On Linux, verify hashes independently of the teaching script:
sha256sum lab-output/synthetic.pcap lab-output/synthetic.pcapng
cmp lab-output/synthetic.pcap second-output/synthetic.pcap
cmp lab-output/synthetic.pcapng second-output/synthetic.pcapng
cmp lab-output/report.json second-output/report.json
```

The measured SHA-256 values are:

| File | SHA-256 |
|---|---|
| synthetic.pcap | `4bddf5582aaf46f7fb80cb0a705c0d1d4951553da821bfa6c6f1ae955bbf8223` |
| synthetic.pcapng | `e559dbd2250e5de4129aace4b4b456dede7ca65a7eae7556c570a883d541ac16` |

The local `cmp` checks found no differences. A version or source mismatch warrants investigating the reproducibility difference, not editing a result to match the expectation. When finished, keep the scripts and synthetic results only if useful for training; clean up just the newly created fixture directories after checking their paths. The lab neither modifies capture configuration nor requires restoring a system.

A bounded conclusion from this exercise is that both files contain three synthetic records, with two records showing capture-length truncation in the PCAP file and one in the PCAPNG file. Each file contains one timestamp regression in recorded order. No actual network coverage, loss, route, application event, clock accuracy or person attribution has been established.

That separation is the central forensic lesson: a complete set of saved records, a complete representation of those packets, and a complete record of network activity are three different propositions.
