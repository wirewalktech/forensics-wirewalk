---
title: "AI-assisted memory evidence review: reconcile region metadata with supplied range coverage"
seo_title: "AI-Assisted Memory Evidence: Region and Captured Range Coverage"
description: "Use inert Windows minidump-inspired metadata and a 14-case Python lab to distinguish described regions, verified range coverage and unsupported absence claims."
slug: ai-memory-region-coverage-receipts
permalink: /writing/ai-memory-region-coverage-receipts/
date: '2027-01-01T14:20:29-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T14:20:29-05:00'
version: '1.0'
doc_id: WW-F-A-0172
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics: [AI-assisted security, Memory evidence, Evidence quality, Tool validation]
tools: [Python, Evidence worksheet, Windows minidump format reference]
platforms: [Windows, Cross-platform]
artifact_types: [Memory region metadata, Captured range manifest, Examination coverage worksheet]
filesystems: []
methods: [Interval reconciliation, Known-answer validation, Scope assessment, Independent source verification]
level: Intermediate
use_cases: [Authorized memory examination review, Analyst training, AI-assisted derivative validation]
version_scope: "Microsoft Learn Windows minidump MINIDUMP_MEMORY_INFO, MINIDUMP_MEMORY_INFO_LIST, MINIDUMP_MEMORY_DESCRIPTOR64 and MINIDUMP_MEMORY64_LIST reference pages checked January 1, 2027; inert arithmetic lab CPython 3.12.16 Linux."
execution_status: "14 closed synthetic interval checks passed twice with byte-identical recordings; no memory image, real address, process data, acquisition, native Windows or AI model was used."
prerequisites: [Basic evidence provenance and memory concepts, Understanding of half-open intervals, Python 3.12 for inert local exercise]
related: [volatility-3-memory-image-symbol-validation, volatility-windows-process-context-pid-reuse-evidence, linux-kdump-vmcore-filtering-provenance-evidence, linux-process-coredump-metadata-coverage, ai-assisted-forensic-triage-evidence-review]
ai_pillar: Security with AI
series_id: D14
content_sha256: 3fdf406c94e9ead27493e7c24557b5ab7a6d8ee8524e6e85f5ec81a142e9e016
---

A defensive review system receives a metadata worksheet about supplied memory evidence and produces the sentence "the region was empty." But the worksheet listed only the bounds of described regions and a partial list of supplied ranges. There was no memory-content examination in that task. The statement is therefore stronger than the evidence.

This article addresses an intentionally narrow use of AI-assisted memory evidence review: checking whether a derived narrative is consistent with safe, previously prepared metadata. It does not teach memory acquisition, examination of memory contents, extraction of credentials, identification of sensitive locations or handling of actual process data. All example coordinates below are invented byte offsets in an abstract classroom space, not virtual addresses from a running system.

## 1. Described regions and captured ranges are different propositions

Microsoft's Windows minidump format documentation distinguishes several kinds of structures. A [MINIDUMP_MEMORY_INFO][info] entry describes a region, including its base, region size, state and other memory attributes. [MINIDUMP_MEMORY_INFO_LIST][infolist] describes a header and list of those entries. It represents region information, not an assertion that the bytes at every described address were included and successfully interpreted.

The [MINIDUMP_MEMORY_DESCRIPTOR64][desc] structure instead describes a memory range and its size. The [MINIDUMP_MEMORY64_LIST][desclist] describes a list of ranges used with the relevant full-memory minidump representation. These are distinct structures with different responsibilities. The [MINIDUMP_TYPE][types] reference also distinguishes dump types and information selection. Selection flags are useful context but do not substitute for examination of the supplied file, its structural consistency and the documented collection scope.

| Record available to a qualified review | Bounded statement it can support | Statement requiring more evidence |
| --- | --- | --- |
| Region descriptor metadata | The recorded metadata describes a particular range and attributes | All the content for that interval is present |
| Captured range metadata | The manifest represents a supplied range associated with a specified source | The bytes match the originating process or were successfully interpreted |
| Independently verified source and structural validation | A particular source representation passed named verification checks | All possible memory is covered |
| Qualified content examination report | The examiner observed the reported finding under the stated method and coverage | Universal absence or attribution to an individual |

The distinctions also apply outside Windows, but this article does not equate Windows structures with Linux or macOS representations. The exercise below is a platform-neutral interval method motivated by the distinction in the documented Windows structures. It neither reads minidumps nor validates native metadata.

A record of a region's state is not a content finding. Even a valid supplied range does not establish that an object, string, process behavior or particular interpretation was observed. A descriptive memory category is not person attribution.

## 2. Establish what source identifier means

A qualified examiner handling actual evidence would need a separately authorized source, chain-of-custody and preserved representation. Review the acquisition provenance, artifact version, tool version, file integrity and any available companion records. Document the relationship of a tool-produced examination worksheet to those original records rather than treating the worksheet as the source itself.

For this inert exercise, a source ID distinguishes two fictional datasets, S1 and S2. Each row has four fields:

- Source ID.
- Start offset.
- End offset, excluded from the represented interval.
- A stipulated verification flag indicating whether this metadata row is eligible for the classroom coverage calculation.

In actual work, a Boolean field labeled "verified" alone is not evidence; it should be traceable to the exact check result, tool revision, preserved source identity and approving reviewer. The lab assumes this traceability as fixture metadata. It does not make verification happen.

When a reviewer joins worksheets, preserve source context. Two observations with the same apparent range against two distinct sources are not interchangeable. A later acquisition could differ from the earlier state. A coordinate in one process context may not refer to the same object or representation in another. Even from a single source, descriptive region data and the ranges exposed by a particular examiner-approved interpretation can differ.

### Use a representation suitable for comparison

The interval method uses half-open bounds: the start is included and the end is excluded. Thus an interval from offset 0 to offset 8 represents eight abstract units. Adjacent intervals ending and starting at offset 8 share no unit. The lab normalizes neither real memory addresses nor native format fields; it starts from the stipulated offsets.

For any selected interval, count the union of eligible overlapping ranges rather than the sum of all original row lengths. Interior overlaps and duplicate rows must not inflate coverage. A range that merely touches the excluded endpoint contributes zero overlap. If the source worksheet contains malformed intervals, flag the review rather than silently treating their length as zero.

## 3. Separate an arithmetic result from the evidentiary conclusion

Suppose the supplied teaching worksheet has the following rows:

| Source | Start | End | Eligible under classroom stipulation |
| --- | ---: | ---: | --- |
| S1 | 0 | 8 | Yes |
| S1 | 8 | 16 | Yes |
| S1 | 24 | 32 | Yes |
| S1 | 16 | 24 | No |
| S2 | 16 | 24 | Yes |

For S1, a reviewed interval from 12 to 28 intersects four units in the first observed span and four in the next. The eligible union covers 8 of 16 requested units. The range from 16 to 24 in S2 does not fill the gap in S1. The ineligible S1 row is not counted.

A narrative could correctly report that the stipulated eligible coverage for S1's interval is partial. It cannot report the content of the uncovered portion, or declare that an unsupported structure was absent. A completely covered interval in this fixture means arithmetic coverage of one stipulated metadata scope. It does not mean a forensic interpretation of bytes has been performed.

## 4. Reproduce the inert calculations

Download the [Python source](/assets/labs/ai-memory-region-coverage-receipts/lab.py), the [recorded output](/assets/labs/ai-memory-region-coverage-receipts/observations.txt), the [README](/assets/labs/ai-memory-region-coverage-receipts/README.md) and the [checksum manifest](/assets/labs/ai-memory-region-coverage-receipts/SHA256SUMS). Put only these files in a disposable directory. Inspect the fixture before running it. No privileges, Windows environment, dump, external AI model, network, or actual process data are needed:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The script clips each eligible row to the query interval, sorts the overlapping spans, merges touching or overlapping ranges and computes the union length. It compares actual results with stipulated independent answers for 14 cases. Its only input is the internally declared fictional cases. It does not open or parse a file.

The following selected lines are from the actual CPython 3.12.16 run. Repeating it gave byte-identical standard output:

```text
one range: full:5/5
adjacent ranges: full:8/8
gap between verified ranges: partial:8/16
unverified range: unobserved:0/8
other source is separate: full:8/8
boundary touch: unobserved:0/4
overlap counted once: full:16/16
duplicate counted once: full:8/8
malformed metadata: invalid-metadata
PASS 14 known-answer metadata checks (invented records only)
```

The word `unobserved` is intentionally used instead of "empty" or "absent." The script cannot tell whether unseen data existed. Its full classification is equally limited: it simply reports that the interval is covered by the union of eligible fictional ranges.

A classroom extension is to add one invented duplicate record and manually predict the result before execution. A second extension is to calculate the result when two matched ranges cover a query only partially. Do not substitute actual dump data or real memory addresses. No native parser, acquisition utility, or model was used or evaluated.

## 5. Evaluate a generated derivative against the worksheet

If an AI-assisted review produces a summary, require every material clause to map to the specific reviewed source ID, interval, eligibility criterion and independently established coverage result. Check the arithmetic separately, even when the model reports a correct number. Restrict the derivative to metadata already approved for the task; do not send unreviewed memory records or contents to an external AI service.

| Fictional statement | Assessment |
| --- | --- |
| "For S1, the supplied eligible ranges cover 8/16 units in the stated interval." | Supported by the specific arithmetic exercise |
| "S1 contains no data in the gap." | Unsupported; no content or absence conclusion was examined |
| "S2 supplies the missing S1 content." | Unsupported; source identity differs |
| "S1 has a complete memory image because a selected interval is fully covered." | Unsupported expansion of scope |
| "The overlapping records increase total covered length." | Not necessarily; duplicates and overlap can cover already counted units |

For a true investigation, an appropriately qualified examiner should determine which additional source, validation or interpretation is needed. If no further evidence is available, retain the limitation in the report. An AI-generated derivative is never a replacement for native source verification.

The complementary [Volatility readiness guide](/writing/volatility-3-memory-image-symbol-validation/) discusses image and decoding prerequisites. The [AI-assisted triage guide](/writing/ai-assisted-forensic-triage-evidence-review/) addresses validating a generated derivative. This reference adds a separate, inert method for bounding what metadata coverage can support.

[info]: https://learn.microsoft.com/en-us/windows/win32/api/minidumpapiset/ns-minidumpapiset-minidump_memory_info
[infolist]: https://learn.microsoft.com/en-us/windows/win32/api/minidumpapiset/ns-minidumpapiset-minidump_memory_info_list
[desc]: https://learn.microsoft.com/en-us/windows/win32/api/minidumpapiset/ns-minidumpapiset-minidump_memory_descriptor64
[desclist]: https://learn.microsoft.com/en-us/windows/win32/api/minidumpapiset/ns-minidumpapiset-minidump_memory64_list
[types]: https://learn.microsoft.com/en-us/windows/win32/api/minidumpapiset/ne-minidumpapiset-minidump_type
