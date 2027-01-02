---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T20:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0271
content_type: Research & Evidence Methods
format: Reproducible lab
title: 'Solaris sectioned crash dump evidence: reconcile image identity, section scope
  and representation'
seo_title: 'Solaris Dump Evidence: Kernel and ZFS Section Scope'
description: Review Solaris 11.4 crash dump section receipts and distinguish expected
  coverage, image identity, compressed originals and expanded derivatives.
slug: solaris-sectioned-crash-dump-receipt-evidence
permalink: /writing/solaris-sectioned-crash-dump-receipt-evidence/
topics:
- Enterprise Unix
- Memory evidence
- File systems
tools:
- Solaris MDB
- savecore
- Python
platforms:
- Solaris
artifact_types:
- Crash dump section receipt
- Image identity receipt
- Derivative representation
filesystems:
- ZFS
methods:
- Membership reconciliation
- Provenance review
- Known-answer validation
level: Intermediate
use_cases:
- Forensic evidence review
- Defensive investigation methodology
- Examiner training
version_scope: Oracle Solaris 11.4 Modular Debugger Guide and ZFS management documentation;
  Solaris 11.2 onward section organization. CPython 3.12.16 synthetic receipts.
execution_status: Eleven deterministic synthetic receipt checks repeated twice with
  identical output. No native Solaris, crash, kernel memory, actual dump or debugger
  operation.
prerequisites:
- Crash artifact concepts
- Digest provenance
- Disposable Python environment
related:
- solaris-zfs-boot-environments-smf-evidence
- linux-kdump-vmcore-filtering-provenance-evidence
- windows-kernel-crash-dump-scope-evidence
content_sha256: bd44fb7e10407188e71700b8f9a332c598f80f642acac79a56f4569baf530e77
---

A crash artifact from an enterprise Solaris host may arrive as several similarly named files, some compressed and some already expanded. It is tempting to treat the biggest file as the memory image, or regard every companion file as another independent capture. On Oracle Solaris, the configured dump content, operating-system image identity, section and saved representation determine a more precise scope. Missing a section, or joining the wrong generation of section files, can invalidate a diagnosis assembled from apparently plausible output.

This guide concerns Oracle Solaris 11.4 as documented in the [Modular Debugger Guide, crash dump sections](https://docs.oracle.com/en/operating-systems/solaris/oracle-solaris/11.4/mdb-guide/forcing-crash-dump.html), [Saving a Crash Dump](https://docs.oracle.com/en/operating-systems/solaris/oracle-solaris/11.4/mdb-guide/saving-crash-dump.html), and [Managing ZFS Swap and Dump Devices](https://docs.oracle.com/en/operating-systems/solaris/oracle-solaris/11.4/manage-zfs/managing-zfs-swap-dump-devices.html). The first reference demonstrates a destructive system operation as part of vendor training; it is cited solely for the format and default section behavior. Do not initiate a crash, change the dump configuration, alter a device or run recovery commands on a production host or an evidence original. The article reviews only previously and lawfully preserved receipts.

## 1. Ask which dump was expected before evaluating what survives

Solaris 11.2 introduced separation of dump content into sections; the 11.4 guide describes the default core-kernel and ZFS metadata components. Configuration can differ, so a single section might reflect the intended capture rather than data loss. Conversely, a combined section expectation cannot be satisfied merely by a core file having a large logical byte length.

Obtain the event's dated dump-configuration receipt, exact Solaris release and service update, host or zone context, boot/image identity, and evidence establishing the declared content. Record the saving and compression modes and expected dump device and archive location as metadata. A configuration display obtained after a subsequent reboot or administrative change is not a verified historical configuration. If no contemporaneous record establishes the intended content, mark expectation unknown instead of substituting the vendor default.

The manual distinguishes crash dumping to a configured device from the subsequent preservation of dump data in files. A collector may have evidence that the first operation succeeded but not the second. Separately obtain the archive-generation result, including any storage errors and incomplete save indicators. The documented dump-device behavior also covers situations where the save directory has insufficient space or automatic saving was disabled. A directory that currently appears empty is therefore not proof that nothing was initially captured.

## 2. Bind identity before joining filenames

The vendor guide shows a numbered crash-dump view and an underlying archive path incorporating an operating-system image UUID. It also shows separate section names for compressed forms, such as `vmdump.n` and `vmdump-zfs.n`, and expanded counterparts such as `vmcore.n` and `vmcore-zfs.n`.

Treat those name families as hints to representation and section, not global capture IDs. Join only when the originating image identity, established capture event, generation and section are supported by contemporaneous receipts. A capture number can recur across machines or installations. A directory may contain prior reports, different captures or supplementary files. Its current name or modification time is not sufficient proof of a shared event.

When building a review worksheet, use an independently established capture key and preserve every supplied file's path and role. A symbolic link to an archive is a reference, not another independently captured file. Deduplicate only after path, endpoint and identity are resolved; if the archive target was never supplied, describe the missing target rather than guessing its contents.

The vendor's example uses compressed and decompressed forms. Treat an expansion as a derivative with its own hash, byte length, generating software version and command receipt, input digest and outcome. Do not require bytewise equality between distinct representations. Equally, a derivative alone cannot prove that the original compressed file was separately preserved. Match the section and capture identity, validate the conversion using suitable tooling on an approved working copy, and record what evidence ties the output to its input.

## 3. Report saved content rather than physical-memory total

A sectioned kernel dump is not automatically a full physical-memory acquisition or a complete process-memory record. Its declared capture content determines what it is designed to contain. An examiner should not attribute an absent page to an absent process or deleted object when the required memory coverage was never established.

Solaris documentation notes that from 11.2 the kernel symbol information is embedded within the expanded core representation rather than requiring a separately generated `unix.n` file. Record debugger and module version and any reported symbol or interpretation problems. A plausible symbol name is not independently verified context for the whole dump. A debugger's reported success should be assessed against the supplied capture, section scope and decoding receipts, not a matching program filename alone.

The same source illustrates save reporting that includes page totals and a count of zero pages not written. Such information makes it important to distinguish byte length, logical coverage and physically stored bytes; do not infer absent pages solely from storage allocation, or extrapolate the manual's example counts to another machine. A report should reconcile the actual acquisition receipts for its specific capture and representation. No measured size or compression ratio is asserted here.

## 4. Closed section-membership lab

The [worksheet program](/assets/labs/solaris-crash-dump-sections/lab.py) creates fictional rows with capture keys, image IDs, section labels, representation types, byte lengths and digests of short static labels. It has no Solaris dependencies or input filenames, never reads memory and performs no conversion or debugger operation. It checks whether a specified set of original compressed representations matches the supplied declaration within one explicitly identified capture. It distinguishes unknown expectation, mixed identities, duplicate rows and unbound derivative sections.

Read the [README](/assets/labs/solaris-crash-dump-sections/README.md), verify the [manifest](/assets/labs/solaris-crash-dump-sections/SHA256SUMS) and execute `python3 lab.py` in an isolated local environment. The [recorded observations](/assets/labs/solaris-crash-dump-sections/observations.txt) show eleven known-answer checks, repeated twice with identical output in CPython 3.12.16. A kernel-only collection can satisfy a declared kernel-only expectation; it cannot satisfy a kernel-plus-ZFS declaration. A same-number capture from a different image and a different capture from the same image are both rejected as mixed context. An expanded representation is never counted as another independent section.

This deliberately strict exercise assumes a declared requirement for compressed original receipts. An appropriately justified native workflow that preserves another original representation needs its own criteria, source evidence and validation rather than silently adopting this rule. The script does not decompress, verify any native section, test actual Solaris behavior, or prove a cryptographic association between derivatives.

## 5. Construct a bounded crash-artifact report

Record release and architecture, event and image identity, exact content declaration and its timestamp, source archive membership, original and derivative digests, captured and saved status, available section-specific page counts, error and omission boundaries, and debugger version and interpretation failures. A physical acquisition or service diagnostic may need independent comparison to support a broader claim. Preserve the original section set and all transformation logs; avoid moving or collecting real dump archives unless a qualified examiner has established lawful scope and protection. Memory artifacts may include confidential material and demand controlled storage.

Use the related [Solaris boot-environment evidence guide](/writing/solaris-zfs-boot-environments-smf-evidence/) for distinguishing image and boot context, and the [Linux kdump provenance guide](/writing/linux-kdump-vmcore-filtering-provenance-evidence/) and [Windows crash dump scope guide](/writing/windows-kernel-crash-dump-scope-evidence/) for comparison of analogous, not interchangeable, concepts. An accurate conclusion identifies which sections and representations were supplied, which checks established membership, and which memory questions remain unanswerable.
