---
title: 'RIFF/WAVE evidence: compare chunk boundaries, silent PCM frames and actual
  read coverage'
seo_title: 'WAV Forensics: RIFF Chunk Bounds, PCM Frames and Truncated Reads'
description: Verify classic RIFF/WAVE byte and frame scope with a generated silent
  PCM fixture, an odd-size ancillary chunk and a truncated-read negative control.
slug: riff-wave-chunk-frame-coverage-evidence
permalink: /writing/riff-wave-chunk-frame-coverage-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0248
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- File formats
- Evidence quality
- Digital preservation
- Integrity verification
tools:
- Python
- RIFF
- WAVE
- SHA-256
platforms:
- Cross-platform
artifact_types:
- RIFF chunks
- PCM frame bytes
- Media export receipts
filesystems: []
methods:
- Byte-range reconciliation
- Known-answer validation
- Integrity verification
level: Intermediate
use_cases:
- Media evidence review
- Examiner training
- Digital preservation
version_scope: Microsoft RIFF and XAudio2 format documentation; CPython 3.12.16 wave
  module; little-endian classic RIFF/WAVE with fixed mono uncompressed 16-bit PCM
  fixtures only.
execution_status: Twelve native Python wave, generated-byte and digest assertions
  passed on silent frames constructed in memory. No recording, playback, general media
  decoder validation, actual evidence or benchmark.
prerequisites:
- Basic binary structure
- SHA-256 digest scope
- Authorized classroom environment
related:
- png-chunk-inventory-evidence
- forensic-finding-reproduction-record
- sha256-file-manifest-verification
- text-exhibit-byte-span-evidence
content_sha256: 66a1a661d0f5c1625865e3edcf14b1ece3b238b97c9bbf4a430da50691b06f8b
---
A media decoder can return its declared duration and a readable set of sample bytes while providing no assurance about the complete container. The technical question should determine the representation compared. A delivered recording may be identified by its complete file bytes, by a specific stream, or by a separately produced derivative. These are not interchangeable.

This guide uses only a manufactured classic RIFF/WAVE object with eight silent PCM frames. It contains no speech, music, external recording, person information or actual evidence. It does not offer authenticity, voice attribution, tampering detection, content recovery or enhancement methods; its purpose is to qualify the scope of a limited byte and parser comparison.

## Establish the representation before reading duration

The [Microsoft RIFF reference](https://learn.microsoft.com/en-us/windows/win32/xaudio2/resource-interchange-file-format--riff-) describes the enclosing RIFF structure, including the form type and child chunks. For ordinary RIFF the outer size excludes the first eight bytes; the WAVE form identifier is inside that declared extent. A child chunk contains an identifier, byte length and data, with padding to the required word boundary. The length identifies the data, not the alignment byte.

For WAV audio, the [Microsoft XAudio2 description](https://learn.microsoft.com/en-us/windows/desktop/xaudio2/how-to--load-audio-data-files-in-xaudio2) distinguishes the format information from the audio data chunk. In this narrow fixture, the format is one channel, two bytes per sample, uncompressed PCM with an 8,000 Hz sampling rate. One frame therefore occupies two bytes and eight complete frames occupy sixteen. Do not apply this calculation indiscriminately to compression blocks or other forms.

A whole-file SHA-256 digest authenticates no speaker or event. It supports a current byte comparison against an independently identified comparator. A hash of only returned sample bytes answers a different question about the derivative returned by the named implementation. Include format parameters, order, interpretation and excluded container content before calling two sample representations comparable.

## Closed experiment and reproducibility record

Download these four files into a new isolated teaching folder. Read the code before running it. All binary objects are manufactured in memory, without arbitrary input paths, network access, device access, recording or playback.

- [Lab script](/assets/labs/riff-wave-chunk-frame-coverage-evidence/lab.py)
- [Instructions and scope](/assets/labs/riff-wave-chunk-frame-coverage-evidence/README.md)
- [Recorded output](/assets/labs/riff-wave-chunk-frame-coverage-evidence/observations.txt)
- [SHA-256 manifest](/assets/labs/riff-wave-chunk-frame-coverage-evidence/SHA256SUMS)

Using GNU coreutils and Python 3.12.16 in the disposable folder:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The script first uses Python's native wave writer to construct a classic uncompressed byte object. It independently adds a three-byte ancillary JUNK payload in a second object; the object contains the required extra alignment byte and a corresponding enlarged outer size. Both retain identical format and sample bytes. The test then makes a deliberately shortened in-memory variant of the first object by excluding its final two bytes. The original is not modified. The strict teaching extent checker and native Python read are separate tests.

The [Python 3.12 wave documentation](https://docs.python.org/3.12/library/wave.html) states that the module reads supported uncompressed WAV and that readframes returns at most the requested number of frames. The native API is not by itself a container-completeness verifier. Retain both declared metadata and the actual returned byte count; do not replace one with the other.

The actual local execution of the closed script produced these selected lines:

```text
PASS plain container length: 60
PASS annotated container length: 72
PASS decoded results equal: True
PASS whole-file hashes differ: True
PASS sample-byte hashes match: True
PASS truncated header-reported frame count: 8
PASS truncated bytes actually read: 14
PASS strict extent failure: RIFF extent disagrees with supplied byte length
12 known-answer checks passed
```

The full output identifies offsets as well as values. Rerun and compare it separately. This is a correctness demonstration using CPython 3.12.16 on Linux, not a speed or interoperability measurement.

## Reconcile offsets and the frame denominator

The offset table uses zero-origin half-open ranges, which include the starting byte and exclude the ending byte. The additional chunk's three data bytes occupy [20,23); byte 23 is padding. Reading through 24 as if it were a four-byte payload would misstate the source extent. In the annotated object the original PCM bytes have moved twelve bytes, even though the decoded samples remain the same.

| Object | File bytes | Format data scope | Sample data scope | Additional information |
|---|---:|---|---|---|
| Plain | 60 | [20,36) | [44,60) | No JUNK in fixture |
| Annotated | 72 | [32,48) | [56,72) | JUNK data [20,23), pad [23,24) |
| Shortened | 58 | Header still present | Only fourteen available bytes | Declared outer extent 60; fail scoped size check |

The shortened copy still reports eight frames from its header. Fourteen bytes were actually returned, corresponding to seven complete frames of this specific format. Neither value should silently replace the other in a report. Record the requested frame count, native reported frame count, returned length, the frame-width basis and any structural inconsistency. A downstream selection may remain useful when identified as partial: it cannot establish full acquisition or completeness.

## Technical examiner review worksheet

For an authorized retained output, document the source ID, saved bytes and independently recorded digest first. For each noticed structural unit, retain the chunk identifier, header offset, declared payload length, byte interval, padding and whether its declared bounds are physically present. Note unknown structures instead of treating unparsed fields as absent or benign. For a reported sample result, record the code and decoder version, format interpretation, frame width, requested selection and actual count returned. Keep integrity checks on each representation distinct.

If a media derivative is generated by an authorized examiner, preserve its relation to the source: exact conversion tool/options, source and result digests, time/sample coordinates and declared omissions. These checks do not independently establish the conditions in which an original recording was made, timing calibration, recorder configuration, whether a file was edited upstream, the identity of any person, or the meaning of the content. Counsel or the qualified examiner may need to resolve questions outside the bounded technical comparison.

## Acceptance criteria and limits

Repeat the experiment, retain all twelve outputs including the negative control, and explain why the two objects have equal sample-byte digests but different complete-file digests. For the incomplete copy, explain why the header count differs from available frame bytes. Do not open or convert actual audio. The exercise covers only simple RIFF/WAVE little-endian fixtures with one fmt and data chunk and optional JUNK. It does not cover RF64, RIFX, Wave64, arbitrary LIST nesting, codecs, multiple streams, malformed-file-safe production parsing, timing or audio authenticity. A positive test of these fixed values does not validate another program or version. For the more general distinction between source and result, use the [finding reproduction record](/writing/forensic-finding-reproduction-record/).
