---
title: 'Linux smaps evidence: reconcile RSS and PSS without overstating memory coverage'
seo_title: 'Linux smaps Forensics: RSS, PSS and Process Mapping Scope'
description: Interpret Linux 6.12 smaps mapping memory and proportional accounting
  receipts without treating summed RSS, PSS or snapshots as a memory image.
slug: linux-smaps-rss-pss-accounting-evidence
permalink: /writing/linux-smaps-rss-pss-accounting-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0278
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Linux artifacts
- Memory evidence
- Evidence quality
- Incident response
tools:
- Linux procfs
- Python
- Evidence worksheet
platforms:
- Linux
artifact_types:
- smaps
- smaps_rollup
- Memory mapping counters
filesystems: []
methods:
- Coverage assessment
- Provenance documentation
- Known-answer validation
level: Intermediate
use_cases:
- Technical evidence review
- Examiner training
- Evidence preservation
version_scope: Linux kernel 6.12 proc filesystem documentation; fixed closed page-accounting
  model (not native smaps output).
execution_status: 14 closed synthetic known-answer checks repeated byte-identically
  using CPython 3.12.16; no actual process, procfs capture, kernel memory collector
  or benchmark.
prerequisites:
- Evidence preservation fundamentals
- Linux process and virtual memory basics
- Disposable Python environment
related:
- linux-kdump-vmcore-filtering-provenance-evidence
- linux-process-coredump-metadata-coverage
- ai-memory-region-coverage-receipts
- forensic-finding-reproduction-record
content_sha256: 76e627870c7a4b24777812e9cbc2d447c9e2225d8b333a2b6e7714431c1ee505
---

A process memory-accounting receipt may show how memory was attributed to mappings at an observed time. It does not preserve the bytes inside those mappings. A second process's receipt can include some of the same resident pages as the first, and measurements taken at different instants may not describe the same mappings at all. Those distinctions matter when an incident review compares process memory totals or attempts to reconcile inventory with an application crash-dump artifact.

This method reviews previously supplied authorized summaries. It is not a collection guide for another process, and does not access live memory, inspect credentials or alter kernel reference accounting. All process labels and page identities in the companion are fictional.

## Know what is being measured

The [Linux 6.12 proc filesystem documentation](https://www.kernel.org/doc/html/v6.12/filesystems/proc.html) describes memory mapping information in smaps. For each mapping it reports a set of counters including virtual range size, resident memory and a proportional share of resident memory. The distinction between a virtual extent and its resident pages is fundamental. A mapping's address range can be larger than its currently resident allocation. A pathname from the mapping header provides context; it does not imply the process read every byte of that file or that all mapped data is present in RAM.

The kernel describes PSS as attributing a share of a mapped resident page to each process using it. The classroom model below imposes exact sharing knowledge and no multiple mappings of a page within one process. Under these assumptions, a process using a 4 KiB page alone receives 4 KiB of both RSS and PSS; a second 4 KiB page shared with another participant contributes 4 KiB RSS but only 2 KiB PSS for each participant. Thus a simple sum of resident counts across participants double-counts the shared page.

Neither counter includes the complete contents of a core image. Some memory resides outside the counted mapping set. The same kernel documentation explicitly describes separate Shared_Hugetlb and Private_Hugetlb fields whose values were historically excluded from RSS/PSS and from private/shared clean and dirty counts. Do not assume a process RSS comparison covers those fields or automatically add them to an unrelated metric. The swap and proportional swap fields represent distinct scopes described in the documentation; they cannot be combined into a RAM total without a defined question and accounting basis.

## Do not equate a mapping flag with resident sharing

A nominally shared mapping can still have pages currently attributed as private under the documented accounting behavior. A file-associated mapping can have anonymous pages as a result of private modifications. This means mapping flags, backing object labels and accounting categories deserve separate columns rather than a single mutually exclusive label.

An analyst may wish to determine whether a change in anonymous memory corresponds to an operational fault. The receipt by itself can support a statement that the Anonymous field changed between two observations with a stated collection scope. It cannot establish the reason for that change, the content of an allocation, the identity of a human who caused it or whether the application retained a particular data object. Correlate with separately documented, authorized performance and application records if needed.

The kernel release and implementation matter. Match the producing kernel, architecture and configuration before interpreting optional fields, page sizes and flags. Absence of a field in an export can reflect kernel configuration or format version, exporter selection or actual missing records. It is not automatically a numeric zero. Preserve original units on the receipt and normalize them explicitly; the exercise uses KiB by definition.

## Keep sampling and aggregation scope explicit

The [6.12 proc documentation](https://www.kernel.org/doc/html/v6.12/filesystems/proc.html) describes smaps_rollup as an aggregate view of per-mapping fields for the process, not an extra disjoint mapping. Adding a rollup and the underlying individual mapping counters would repeat represented contributions. A difference between separately sampled smaps and smaps_rollup can arise from changing process maps, rounding or incomplete read scope; do not diagnose failed collection just from differing totals.

The kernel also documents race conditions during reading of maps and smaps when mappings are changing. A long-lived process identifier can identify a different instance later if the numeric PID is reused. Preserve the process-instance context, sampling start and completion, collector and kernel release, namespace or container context when known, field units, error state and completeness of the actual export. A collection window across processes is not a single globally atomic observation, even if every receipt has the same printed date.

The table below uses fictional equal-sized pages. Every participant shown is known by stipulation:

| Page | Size (KiB) | Mappers |
| --- | ---: | --- |
| private-A | 4 | A |
| shared | 4 | A, B |
| private-B | 4 | B |

Under the model, each process's resident count is 8 KiB and proportional count is 6 KiB. The two resident counts sum to 16 KiB, although only 12 KiB of distinct represented pages exist. If a third unobserved participant shares a 4 KiB page, proportional shares for two selected participants total 8/3 KiB, not the entire 4 KiB. Therefore even exact selected-process PSS is not a count of unique pages in the selected set if outside participants share them. The synthetic union is known only because the model includes explicit page identities. A real smaps summary alone does not supply those identities.

## Reproduce the bounded arithmetic and receipt tests

Download the [closed classroom script](/assets/labs/linux-smaps-accounting/lab.py), [README](/assets/labs/linux-smaps-accounting/README.md), [recorded observations](/assets/labs/linux-smaps-accounting/observations.txt), and [SHA-256 manifest](/assets/labs/linux-smaps-accounting/SHA256SUMS). In a disposable copy of that directory run:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Actual CPython 3.12.16 output, repeated with identical bytes:

```text
A RSS PSS union KiB: (Fraction(8, 1), Fraction(6, 1), Fraction(8, 1))
B RSS PSS union KiB: (Fraction(8, 1), Fraction(6, 1), Fraction(8, 1))
A+B RSS PSS union KiB: (Fraction(16, 1), Fraction(12, 1), Fraction(12, 1))
unobserved participant: (Fraction(0, 1), Fraction(0, 1), Fraction(0, 1))
outside mapper remains denominator: (Fraction(8, 1), Fraction(8, 3), Fraction(4, 1))
all three mappers: (Fraction(12, 1), Fraction(4, 1), Fraction(4, 1))
duplicate page: rejected
multiple same-process mapping outside model: rejected
no records: no records
same scope subtotal: 12
duplicate mapping row: duplicate mapping
different sampling epoch: incomparable
different process source: incomparable
different field: incomparable
PASS 14 known-answer checks (closed page accounting and receipt model)
```

The script performs no live acquisition and accepts no external input. The output records the known answers for its own bounded fixtures, not actual system observations. The manifest authenticates no author identity; compare it to a trusted copy and retain digest receipts separately. This requires no privileged operation and writes no source evidence.

The first eight checks use exact rational arithmetic and complete fictional relationships. The six receipt checks reject duplicated mapping identifiers and mixed process, epoch or field scope before subtotaling a single metric. Passing them establishes correct behavior for the stated input tuples, not the exact kernel implementation. The script intentionally rejects repeated same-process mappers and makes no attempt to model huge pages, multiple page-table aliases, kernel counter rounding, missing membership or collector behavior.

A useful analytical worksheet records the source identity, time range, process instance, mapping address extent and original field name, unit and value. Keep a separate status for absent, unsupported, truncated and non-comparable. For rollups, identify whether the data is native aggregate output or a reviewer-calculated subtotal.

## Report the supported conclusion

Prefer a statement identifying the supplied process-instance receipt and observed accounting fields over claims about physical memory contents. Describe which fields are outside the accounting comparison, how sampling relates to the target incident interval and whether the original export is complete. Keep source hashes and the derived calculation distinct. The [Linux crash-dump coverage guide](/writing/linux-kdump-vmcore-filtering-provenance-evidence/) explains why an actual retained image has independent coverage limits. Neither this exercise nor any numeric sum verifies acquisition or proves lack of malicious activity.

## Primary reference

Reviewed January 1, 2027: [Linux kernel 6.12, proc filesystem documentation](https://www.kernel.org/doc/html/v6.12/filesystems/proc.html) (mapping fields, PSS, memory categories, reading races and rollup scope). No actual kernel or process accounting measurement was taken.
