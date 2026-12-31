---
title: "Autopsy ingest review: verify the source, module configuration and completed analysis"
seo_title: "Autopsy 4.22.1 Ingest Coverage and Integrity Review"
description: "A step-by-step Autopsy 4.22.1 review plan separating case data source references, hash computation and verification, ingest profiles, filters and completed results."
date: '2026-12-31T08:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T08:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0066
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: autopsy-ingest-coverage-and-integrity
permalink: /writing/autopsy-ingest-coverage-and-integrity/
content_type: Technical Guides
format: Step-by-step guide
topics: [Tool validation, Disk and device evidence, Evidence quality]
tools: [Autopsy, The Sleuth Kit]
platforms: [Cross-platform]
artifact_types: [Ingest report, Data source reference, Integrity result, Case inventory]
filesystems: []
methods: [Tool qualification, Integrity verification, Coverage assessment]
use_cases: [Examiner training, Disk image review, Evidence review]
level: Beginner
version_scope: "Autopsy user documentation 4.22.1, including Data Sources, Ingest Modules and Data Source Integrity Module, reviewed December 31, 2026. Verify installed release and module versions before following menus."
execution_status: "Documentation-reviewed UI procedure and fictional tabletop. Autopsy was not installed or executed for this article; no forensic image, parser output or client material tested."
prerequisites: [Evidence preservation foundations, "An independently approved lab with Autopsy 4.22.1 and invented training files for optional hands-on work"]
related: [sleuth-kit-disk-image-partition-offsets, build-an-evidence-preservation-record, sha256-file-manifest-verification]
content_sha256: 24f71007362d61599ce688b584bd21113cfa33b0d6031e2b2329625ad7bbe0c6
---

A populated Autopsy result tree can appear before ingest analysis has finished. A result panel can also be empty because a module was never enabled, because its filter excluded the relevant files, or because an ingest task encountered a problem. An examination record should distinguish each of these conditions rather than equate the presence of a case database with complete analysis.

This guide uses the pinned [Autopsy 4.22.1 user documentation](https://www.sleuthkit.org/autopsy/docs/user-docs/4.22.1/ingest_page.html) for a beginner's qualification plan. It does not claim that this is the newest release or validate another build. Work only on invented local training files or an authorized, separately preserved and verified working copy. Do not add an original disk to the tool, collect outside the approved scope, or install unreviewed modules.

## Establish the data source before ingest

In the [4.22.1 Data Sources manual](https://www.sleuthkit.org/autopsy/docs/user-docs/4.22.1/ds_page.html), Autopsy describes several source types, including disk/image files and logical files. Crucially, adding a source references the original path; it does not create a preserved copy of the source in the case directory. A relocated source, changed file or exhausted sandbox therefore can affect subsequent review. Select the source type consistent with your authorized training or working-copy plan; never infer a whole-device acquisition from a logical folder.

For a simple exercise, an instructor can prepare a folder of three innocuous invented text documents outside the case directory. Record paths, file digests and known strings in an independent manifest stored separately; preserve a copy of the expected data. Use a second training folder with matching or intentionally different content if a comparison is needed. A logical file source does not provide unallocated or deleted-file coverage. Do not choose a physical drive for an introductory exercise.

Review the operating system, Autopsy and module versions, case storage capacity, and environment isolation. Disable external access in the training environment; do not enable features that send data outside it, access external services or load untrusted extensions. If a feature cannot operate locally, defer it. Record the agreed configuration, working-copy path, evidence identifier and expected source digest before analysis.

## Configure and document ingest

The [Ingest Modules documentation](https://www.sleuthkit.org/autopsy/docs/user-docs/4.22.1/ingest_page.html) explains that modules analyze source data in pipelines, potentially concurrently, with certain content prioritized. An ingest profile is a selection of enabled modules and settings, not independent proof of what every module successfully processed. Preserve the profile details and any file filters. A filter name alone is insufficient; record the matching criteria and scope.

For a documentation-derived optional local exercise:

1. Create a disposable teaching case and add the known training folder as Logical Files through the supported Add Data Source workflow. Retain the original independent inventory. Never point the case at original evidence or broad user directories.
2. Review the source-to-host mapping, source type, path and recorded configuration. Check the displayed source inventory against the known training manifest, including any explicit omissions.
3. At the ingest module selection dialog, enable only a small, relevant set of local modules suitable for the exercise, such as the documented keyword analysis feature when properly configured. Record the actual settings instead of assuming defaults; verify those settings against the installed release's module manual.
4. Monitor the running ingest task in the task area. Preserve accessible notices and evidence of task status, module errors and cancellations. A partially populated result tree before completion is not a finished examination.
5. Reconcile results with the independent known-answer inventory. Manually verify sampled training outputs against the corresponding source bytes and map results to source identity. Record observed misses and false positives rather than changing the expected results after the fact.
6. Preserve the case-derived output and its association with the source and configuration. When the exercise is complete, only remove your disposable teaching case and invented working copies using the approved cleanup process. Do not remove an actual examination source or database.

This is a plan, not a transcript. No UI sequence was executed for this article.

## Separate computed hashes from verified hashes

The [Data Source Integrity Module manual](https://sleuthkit.org/autopsy/docs/user-docs/4.22.1/data_source_integrity_page.html) describes one module that verifies associated data-source hashes when present, or computes hashes when absent, depending on its enabled behavior. It also describes result notices and a persistent verification-failure artifact. Computing a digest without a prior trusted value does not demonstrate continuity. A later comparison has meaning only if the reference digest is linked to the intended representation.

For an independently approved lab with an already prepared image format, record exactly how supplied reference values were established and which digest representation they describe. Do not assume an embedded reference value is equivalent to the hash of the outer container file. In a logical-folder exercise, independently check file digests rather than assume that disk-image verification behavior applies unchanged. See [file manifest verification](/writing/sha256-file-manifest-verification/) for an executable synthetic exercise on membership and byte integrity.

Record successful notices before closing a case: the module documentation says inbox messages do not persist across case closure, while the failure artifact persists. A missing notice on a reopened teaching case does not independently establish either success or failure.

## Fictional ingest review

Imagine the instructor supplied three text documents, A, B and C, with one known training phrase in A and a distinct phrase in C. An ingest report from a fictional exercise shows a match for A only, and a source listing shows all three files. No profile or task-completion record was included.

| Recorded fact in the fictional package | Interpretation |
|---|---|
| Source listing includes A, B and C | They appear in the supplied inventory. |
| Only A has a visible hit | A result was reported; C's expected result needs explanation. |
| Ingest settings absent | Cannot establish whether the intended module and search settings were used. |
| Completion unknown | Cannot establish whether the selected analysis ran to completion. |
| Independently supplied file digests absent | Cannot establish continuity merely from computed values. |

The correct response is a scoped finding and a request for the missing configuration/processing record within the authorized plan. Do not report a verified absence based on an unqualified result list. Even when every known-answer test passes, it does not establish recall or correctness for other file types, artifacts or modules.

## Acceptance

A review is reproducible when another examiner can identify the exact approved source representation, recorded module versions, settings and filters, evidence of task completion, and the relationship between each reported result and the source bytes. Document non-runs and errors with the expected denominator whenever known. For a real evidence examination, a qualified examiner must determine method and preserve original materials in accordance with authorization. The fictional exercise here does not measure speed, parser reliability or tool suitability for actual cases.

## Primary references

- Autopsy, [4.22.1 Data Sources](https://www.sleuthkit.org/autopsy/docs/user-docs/4.22.1/ds_page.html).
- Autopsy, [4.22.1 Ingest Modules](https://www.sleuthkit.org/autopsy/docs/user-docs/4.22.1/ingest_page.html).
- Autopsy, [4.22.1 Data Source Integrity Module](https://sleuthkit.org/autopsy/docs/user-docs/4.22.1/data_source_integrity_page.html).

Documentation reviewed December 31, 2026.
