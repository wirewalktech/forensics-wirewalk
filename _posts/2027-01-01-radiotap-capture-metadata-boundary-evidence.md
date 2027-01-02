---
title: 'Radiotap capture evidence: distinguish metadata, captured frame bytes and
  radio coverage'
seo_title: 'Radiotap Evidence: Header Length, Flags and Signal Fields'
description: 'Review Radiotap metadata from authorized wireless capture receipts:
  bounded header length, field presence, alignment, signal units and limits on radio
  observations.'
slug: radiotap-capture-metadata-boundary-evidence
permalink: /writing/radiotap-capture-metadata-boundary-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0273
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Wireless evidence
- Evidence quality
tools:
- Radiotap
- Python
- Wireshark
platforms:
- Cross-platform
- Linux
artifact_types:
- Radiotap header
- Capture metadata
- Signal observation
- Packet receipt
filesystems: []
methods:
- Binary boundary reconciliation
- Field presence validation
- Known-answer validation
level: Intermediate
use_cases:
- Wireless capture review
- Defensive network investigation
- Examiner training
version_scope: Radiotap version-0 format, base header and fields 1, 3, 5 as documented
  at radiotap.org; Linux kernel radiotap header guidance reviewed Jan 1, 2027; CPython
  3.12.16.
execution_status: Twelve known-answer checks repeated identically in two native Python
  struct executions on generated metadata prefixes. No radio, 802.11 frames, captures,
  driver, calibration or performance measured.
prerequisites:
- Packet capture evidence scope
- Byte offsets and signed integers
- Authorized synthetic laboratory
related:
- pcap-packet-length-timestamp-coverage
- wireshark-display-filter-export-evidence
- ntp-offset-delay-exchange-evidence
content_sha256: ce671112c5bc512276006481825673a4e64ddbd4381901e028e7486459835e38
---

A wireless evidence export may show a frequency, an antenna power estimate and a captured frame length on one line. Those are not interchangeable observations. The frequency and antenna fields may be values supplied by the capture implementation; the captured bytes may contain only a prefix of the original frame; and there may be whole periods or channels that the receiver never observed. It is a reporting error to conclude that a particular transmitter was physically nearby solely because a numeric signal field looks strong.

This guide evaluates **previously authorized, preserved capture material**. The [Radiotap format introduction](https://radiotap.org/) and the [Linux kernel radiotap header documentation](https://docs.kernel.org/networking/radiotap-headers.html) establish the metadata representation reviewed here. This is not a tutorial on capturing wireless traffic, locating devices or listening to other users. The classroom exercise generates only inert metadata prefixes; it never constructs a real IEEE 802.11 frame or accesses an interface.

## 1. Preserve two independent length boundaries

Radiotap is metadata carried ahead of a captured 802.11 frame. Its version-0 base header has a declared header length and a presence bitmap, following the initial version and padding bytes. Header length includes the metadata header itself. The frame layer begins *after* the declared metadata span, provided the containing record actually includes that span and the layout is supported.

In an approved capture copy, first identify the container format, the particular interface and link-layer representation. A record described as wireless need not use the radiotap link-layer format. The containing capture's recorded and original lengths, interface snapshot length and record decoding provenance establish different limits from the radiotap header length. Preserve these byte counts individually, as described in our [packet-length evidence guide](/writing/pcap-packet-length-timestamp-coverage/). The frame length shown by an analyzer may refer to a different layer than the total saved record.

A declared 15-byte radiotap span in a 12-byte captured record is unavailable in full even if another display reports the intended channel. Equally, a field cannot be completed using bytes beyond the declared header merely because those bytes are present in the containing record. The next layer is not a continuation of a truncated metadata field.

Always retain the actual observed bytes of the stored artifact before generating derived summaries. A digest of the export file establishes a particular supplied byte representation, not that the receiver saw every emission or mapped observations to the correct device. Record the original collection and derived-copy receipts and all decoder-reported truncation.

## 2. Presence and alignment govern the interpretation

The format uses presence flags to identify fields; it does not place channel, signal or antenna information at universally fixed offsets. A further presence bitmap is indicated by the extension bit, and namespace and variable field definitions can complicate interpretation. Multi-byte values are little-endian; field alignment is measured relative to the metadata header's start, rather than the host's memory address. The Linux kernel guidance explicitly discusses these alignment concerns.

For a simple single-bitmap fixture with Flags present first, Channel next, and Antenna signal last, the byte after the one-byte flag may be padding because Channel requires two-byte alignment. Omitting that padding would misread fields even if the buffer is long enough. In the current [Channel field definition](https://radiotap.org/fields/Channel.html), the frequency is represented in MHz and is accompanied by a flags value. The [Antenna signal definition](https://radiotap.org/fields/Antenna%20signal.html) uses one signed byte for power in dBm, not an unsigned strength rank.

Our generated 15-byte prefix uses flags value 16, frequency 2412 MHz, channel flags 128 and signal -42 dBm. These are chosen bytes, not a laboratory radio measurement. The fixture appends three arbitrary marker bytes to demonstrate the distinction between the metadata boundary and remaining stored bytes. It does not attempt to decode those markers as a wireless frame.

| Received item | Review treatment |
| --- | --- |
| Signal field not present | Unavailable; no fabricated dBm value |
| Signal byte present with zero value | Numerically zero in this representation; accuracy not established |
| Header length extends beyond stored record | Do not report a complete metadata prefix |
| Header contains unsupported presence layout | Preserve original bytes and defer to a separately validated decoder |
| Additional stored bytes after the header | Next-layer coverage still needs separate examination |

The [Flags definition](https://radiotap.org/fields/Flags.html) distinguishes a reported inclusion of the frame check sequence from a reported FCS failure. Flag inclusion alone establishes neither integrity of the complete capture file nor the result of independent checksum verification. Conversely missing flags do not prove no FCS bytes are present in every possible source implementation. The classroom script prints only the numeric flag and does not verify any frame checksum.

## Reproduce the closed classroom exercise

- [Teaching script](/assets/labs/radiotap-metadata-boundaries/lab.py)
- [Observed output](/assets/labs/radiotap-metadata-boundaries/observations.txt)
- [Instructions and scope](/assets/labs/radiotap-metadata-boundaries/README.md)
- [SHA-256 manifest](/assets/labs/radiotap-metadata-boundaries/SHA256SUMS)

Save all four files in a disposable local teaching directory. Read the script, verify the listed hashes, and run only the supplied fixed fixture:

```sh
sha256sum --check SHA256SUMS
python3 lab.py
```

Observed stdout from CPython 3.12.16, repeated identically in two separate runs:

```text
CPython 3.12.16
all-fields: ('decoded-prefix', 16, (2412, 128), -42, 3)
signal-only: ('decoded-prefix', None, None, -67, 0)
zero-signal: ('decoded-prefix', None, None, 0, 0)
no-fields: ('decoded-prefix', None, None, None, 0)
short-base: ('header-short',)
cut-header: ('header-length-review',)
underdeclared-header: ('header-length-review',)
field-past-declared-end: ('field-beyond-header',)
extended-bitmap: ('unsupported-present-layout',)
unknown-present-bit: ('unsupported-present-layout',)
different-version: ('unsupported-version',)
unexplained-tail: ('unexplained-header-tail',)
PASS 12 known-answer prefix checks
```

The manifest commits the listed teaching material and observed output, not any actual incident or external artifact. The script accepts no external input and needs no network, credentials or production files. No system changes are made, so there is no operational rollback. Remove the disposable teaching copy when finished.


## 3. What the results do and do not establish

The native struct exercise intentionally implements only three fixed field layouts and a version-0 single bitmap. An extended bitmap, a different field, unsupported version or unexplained leftover bytes within the declared header causes a review status, not a guessed value. That narrow acceptance policy is a teaching choice, not a claim that other legitimate radiotap layouts are invalid. It distinguishes absent signal from a present zero and checks boundaries before interpreting field bytes. It also compares the number of remaining container bytes with the declared span, without declaring those bytes a valid captured frame.

A validated production decoder must support the relevant capture producer, applicable field definitions, namespace extensions, aggregate and padding semantics, and actual version. Preserve its version, any unsupported entries and an independent decode of representative authorized material. The teaching script does not parse a capture file, determine timestamp source or identify physical antenna calibration.

## 4. Keep signal interpretation within capture scope

Record the observer and configuration labels already received in the approved evidence, including known capture position, recorded channel coverage, start and end, missing periods, filtering, snapshot length, driver and hardware identities, and clock source. If the evidence lacks these receipts, list what could not be established. Radiotap signal field values alone do not identify range, location, transmitter ownership, or the person associated with a frame. Capture clock timestamps are not inherently synchronized event times; the [clock exchange evidence guide](/writing/ntp-offset-delay-exchange-evidence/) illustrates another source of uncertainty.

Compare only genuinely comparable observations. Multiple antenna records can represent different receiver paths; different reports may use signal units with different semantics. Do not average measurements across undocumented capture hardware and configurations and then present a distance inference. If the examination needs an RF characterization, that is a separate authorized, calibrated exercise with controlled conditions and explicit uncertainty.

A defensible conclusion might say that a specified archived interface record contained a version-0 metadata prefix with the indicated signal and frequency fields, and then report the independently observed remaining byte coverage. Separate this from hypotheses about devices and from the absence of observations outside the preserved interval. The [interpretation and export review guide](/writing/wireshark-display-filter-export-evidence/) explains why filtered derivatives do not establish the full source population.

**Source scope:** Radiotap version-0 introduction and field definitions, Linux kernel header guidance, reviewed January 1, 2027 ET. Native Python results apply to generated metadata prefixes only; no real capture, radio sensitivity, location or network performance was measured.
