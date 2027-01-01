---
title: 'TPM and UEFI boot evidence: reconcile measurement-log continuity with PCR
  replay'
seo_title: 'TPM Measured Boot Forensics: UEFI Event Logs and PCR Replay'
description: Review measured-boot event log provenance, PCR bank and ordering, handoff
  gaps and attestation limitations using closed SHA-256 chain arithmetic.
slug: tpm-uefi-event-log-pcr-replay-evidence
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/tpm-uefi-event-log-pcr-replay-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Enterprise security
- Evidence quality
- Endpoint evidence
tools:
- TPM 2.0
- UEFI
- Python
platforms:
- Linux
- Windows
- Cross-platform
artifact_types:
- TPM event log
- PCR values
- Attestation receipt
filesystems: []
methods:
- Known-answer validation
- Source verification
- Evidence reconciliation
level: Advanced
use_cases:
- Endpoint evidence review
- Defensive security engineering
- Examiner training
version_scope: TCG PC Client Platform Firmware Profile 1.06 rev 52, TPM 2.0 Library
  Architecture rev 1.62, Linux v6.12 TPM event log; CPython 3.12.16 fixed SHA-256
  arithmetic.
execution_status: 9 closed known-answer checks repeated with byte-identical output;
  no actual TPM, firmware, event-log parser, boot, quote or attestation service assessed.
prerequisites:
- Evidence preservation fundamentals
- Basic hash and boot sequence concepts
- Disposable Python environment
related:
- windows-authenticode-catalog-signature-evidence
- macos-apfs-volume-group-boot-evidence
- linux-dm-verity-root-integrity-coverage-evidence
- forensic-finding-reproduction-record
doc_id: WW-F-A-0182
content_sha256: 3f87ec82211aac6400d3634c7efbaaf2edd71938cc4fce90c5e781f1a1ebfa68
---

A measured-boot export often arrives with an event log, several digest strings and a platform health assessment. The log can provide a useful account of measurements made during startup, but an event log on its own is not an independent trust anchor. 

The [Trusted Computing Group's PC Client Platform Firmware Profile 1.06 revision 52](https://www.trustedcomputinggroup.org/resources/documents/pc-client-specific-platform-firmware-profile-specification) distinguishes the measurement log from the platform configuration register (PCR) state used to validate its consistency. Its architecture discusses attestation and sealed-storage uses of measurements. For forensic review, matching a log-derived digest to an independently authenticated PCR observation is only one step: the origin and scope of each supplied artifact and the semantics of each event matter as well.

This article provides a defensive interpretive reference and an inert arithmetic lab. It does not extract platform secrets, change firmware configuration, disable protections, retrieve TPM material or test attestation on a device.

## Separate four evidence questions

| Question | Required evidence | Remaining limitation |
| --- | --- | --- |
| What did the log report? | Preserved native event bytes, format revision, parser record and event fields | A log file need not be authentic merely because it parses |
| What state was observed? | PCR bank, index, observation time and separately identified source | A digest string without authenticated context is insufficient for attestation |
| Does the selected log reconcile? | Correct initial state and bank, ordered qualifying events, documented replay procedure | Arithmetic consistency is not independent evidence of correct event descriptions |
| Does that state meet an approved policy? | Trust context and applicable reference integrity values/configuration | A match to a selected reference does not establish absence of every runtime threat |

A collection might contain different TPM banks or boot episodes. An examiner should not concatenate, substitute or compare digests just because their display widths are similar. Record platform identity, boot episode, acquisition sequence, algorithm identifiers, PCR index, log format and parser version. For an authenticated attestation, independently retain the validation information appropriate to the protocol, including signed assertion scope and freshness; an unauthenticated local readback is not equivalent to a freshness-bound attestation.

The TPM Library [Architecture, revision 1.62](https://medias.cdn.trustedcomputinggroup.org/production/TCG_TPM_2_r1p62_Part1_Architecture_7july2020_0dc69812c0.pdf) defines extending a PCR value with a digest under the hash algorithm of the relevant PCR instance. Each update uses the old PCR value followed by the supplied digest as the hash input. A PCR index can have instances in different algorithm banks. A replay requires the algorithm and initial condition that actually apply, not a guess based on the length of a formatted string.

## Handoff context can affect observed log continuity

The [Linux kernel v6.12 TPM event log documentation](https://www.kernel.org/doc/html/v6.12/security/tpm/tpm_event_log.html) describes an important UEFI handoff issue. Before exit from UEFI boot services, the Linux EFI stub copies the log to a configuration table. Events generated during the transition may require the final events table instead. The documentation explains why overlap handling matters: final-event mirroring can start before the Linux stub itself obtains the log, so the copied and final regions can overlap. The implementation tracks where that overlap occurs to construct the later concatenated representation.

Consequently, a raw early log and a later operating-system export can be different acquired representations without proving that an adversary deleted entries. Conversely, identical presented records alone do not establish complete coverage; the parser may omit unsupported records or select only one bank. The pinned Linux description is specific to that implementation and its UEFI handoff. It is not a statement about the behavior of every firmware, operating system or event-log collector.

For already acquired material, document the source and boundary of the native records: which provider or export supplied them, what phase of boot it describes, whether a documented concatenation occurred, which table ranges were included, and whether the export is complete for the claimed coverage. If the raw tables are absent, label the reconstruction scope unverified rather than invent missing measurements.

Also distinguish an event record from a PCR extend. The firmware profile documents informative log events that do not result in a PCR extension. Event-type semantics and algorithm selection must be understood before replay. Counted records, event data payloads and digest values are not interchangeable. A digest accompanying an event is not necessarily computed by hashing the visible payload text; consult the specific defined measurement semantics.

## Closed known-answer arithmetic

The [worksheet](/assets/labs/pcr-chain-order/lab.py) is a deliberately tiny implementation of the ordered SHA-256 chain operation with one supplied base value and two inert digest operands. The classroom label bytes are not boot code, event payloads, firmware measurements or reference integrity manifests. The code never accesses a physical or virtual TPM, reads an event log or performs an attestation.

Download the [README](/assets/labs/pcr-chain-order/README.md), [recorded observations](/assets/labs/pcr-chain-order/observations.txt) and [SHA-256 manifest](/assets/labs/pcr-chain-order/SHA256SUMS) with the worksheet. In a disposable teaching directory:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Selected actual output from CPython 3.12.16:

```text
PASS reference matches: match
PASS order changed: mismatch
PASS missing second: mismatch
PASS extra duplicate: mismatch
PASS wrong initial state: mismatch
PASS wrong operand width: unsupported-width
PASS wrong target width: unsupported-width
PASS explicit replay value: db95f97f45c8a891c1b5f6eec6bab9129ca936a41132537f62910d6aae86f672
9 known-answer checks; no TPM, event log, quote, PCR read or boot measured
```

The expected digest is independently expressed as nested SHA-256 functions for these two operands. Matching this classroom digest verifies only the worksheet's narrow arithmetic case. The zero base is supplied by the fixture; actual PCR initialization may depend on register, platform and startup condition. The script does not model multiple banks, resets, locality, TPM marshaling, event types, or selective PCR reads. It accepts no external logs. It is not an attestation verifier.

Order, duplication, missing input and starting state all affect the arithmetic in these known examples. If a real replay fails, these classes of discrepancy are reasonable hypotheses, not findings of compromise. A reviewer must localize the mismatch using supported parsers and authorized original records rather than edit the supplied log until a digest matches.

## Scope the final review record

For an authorized defensive review, keep a worksheet linking each conclusion to evidence:

1. Preserve native event-log bytes and the separately acquired PCR or attestation receipt, with hashes and acquisition timing. Record boot identities and limitations.
2. Document the selected bank and PCR indices and source of initial-condition assumptions. Confirm parser support for the supplied format and event types.
3. Preserve the record ordering, unknown types, truncated ranges and provider-specific transformations. Identify which events were included or excluded, and why.
4. Compare the arithmetic result only to the appropriate supplied reference. For trusted attestation conclusions verify signature, freshness and reference identity within the authorized protocol; a plain string comparison is not that verification.
5. Report separately whether reconstruction matched, whether the observation was authenticated, whether the approved reference policy matched, and what was not observed.

For example, a supported statement could be that a particular supplied ordered set of qualifying digest values reconciles with an identified SHA-256 PCR observation, subject to the stated initial condition and parser. A stronger assertion about platform trust requires the appropriate independently validated attestation context and trustworthy reference.

No conclusion about an actual boot, malware absence, user identity, historical application execution or the security of a current running system follows from the synthetic replay. For an incident, preserve available evidence without changing the platform state solely for this exercise.

## Primary references

- Trusted Computing Group, [PC Client Platform Firmware Profile 1.06 revision 52](https://www.trustedcomputinggroup.org/resources/documents/pc-client-specific-platform-firmware-profile-specification), December 2023, architecture and event logging sections.
- Trusted Computing Group, [TPM 2.0 Library Part 1 Architecture revision 1.62](https://medias.cdn.trustedcomputinggroup.org/production/TCG_TPM_2_r1p62_Part1_Architecture_7july2020_0dc69812c0.pdf), July 2020, PCR Extend equation and bank semantics.
- Linux kernel v6.12, [TPM Event Log](https://www.kernel.org/doc/html/v6.12/security/tpm/tpm_event_log.html), UEFI handoff discussion. All references retrieved January 1, 2027.
