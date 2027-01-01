---
title: 'Linux kdump evidence: distinguish crash context, vmcore representation and
  filtered memory'
seo_title: 'Linux Kdump Forensics: Vmcore Provenance and Filtered Memory'
description: Evaluate a previously supplied Linux crash dump by capture kernel, vmcore
  format, memory filtering and matching kernel metadata before interpreting a missing
  page or crash observation.
slug: linux-kdump-vmcore-filtering-provenance-evidence
permalink: /writing/linux-kdump-vmcore-filtering-provenance-evidence/
date: '2027-01-01T10:15:37-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T10:15:37-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Memory evidence
- Linux artifacts
- Evidence quality
- Incident response
tools:
- kdump
- makedumpfile
- Crash utility
- Evidence worksheet
platforms:
- Linux
- Red Hat Enterprise Linux
artifact_types:
- Kernel crash dump
- VMCOREINFO
- Kernel debug metadata
- Collection receipt
filesystems: []
methods:
- Coverage assessment
- Artifact structure validation
- Source reconciliation
level: Advanced
use_cases:
- Memory evidence review
- Crash investigation
- Report reproducibility
version_scope: Upstream Linux kernel 6.12 kdump and VMCOREINFO documentation and Red
  Hat Enterprise Linux 9 kdump reference reviewed January 1, 2027; actual kernel architecture,
  build, capture policy and collector versions must be established.
execution_status: Documentation-reviewed crash-dump qualification and invented tabletop;
  no live kernel, native vmcore, crash event, collector or Crash analysis session
  accessed or executed.
prerequisites:
- Linux kernel and virtual-memory concepts
- Memory image provenance foundations
- Authorized supplied records or fictional training materials
related:
- volatility-3-memory-image-symbol-validation
- linux-audit-event-assembly-and-loss-evidence
- build-an-evidence-preservation-record
- forensic-finding-reproduction-record
doc_id: WW-F-A-0125
content_sha256: a49c250f2f8970edf95b889aa8cb0190c05d14e19f33571fb8aa240c0af8a9bc
---

A Linux system may leave a crash dump after a fatal software or hardware event. The dump can be essential to understanding kernel state near that event, but file size, successful loading by a debugger, and the presence of familiar process structures do not establish that every byte of pre-crash memory was retained. A crash diagnostic is produced by a capture mechanism with format and policy choices that matter for forensic interpretation.

This reference concerns already-created, lawfully supplied crash dumps, their collection receipts and synthetic classroom records. It is not an acquisition procedure. Do not trigger a crash, load a crash kernel, change a boot parameter, restart a service, or search a live production system to apply this method. Crash dumps may contain highly confidential information, including memory-resident business data. Restrict access, use isolated offline copies and only examine authorized kernel structures relevant to the question.

## 1. Understand the capture boundary

The [Linux 6.12 kernel kdump documentation][kdump] describes a crash-capture mechanism in which a reserved memory region accommodates a separate capture kernel, and the prior kernel's memory image can be presented to that capture kernel through a vmcore interface. A collector may write a copy or produce a transformed dump. This is different from collecting the ordinary running kernel's current state.

A useful inventory distinguishes five roles:

| Identifier | What it refers to | Why it matters |
|---|---|---|
| K1 | Kernel executing before the crash | Determines the structures and layout to interpret |
| K2 | Capture kernel | Produces the capture environment; not necessarily the same build as K1 |
| C1 | Collector and its effective settings | Controls persisted data representation and any intentional filtering |
| D1 | Received dump artifact | Holds the retained bytes that the examiner can actually inspect |
| S1 | Debug and metadata material for K1 | Supports layout and structure interpretation |

Do not assign K2's reported version to K1 without independent evidence. The fact that the machine rebooted to a newer kernel, or that an administrator has a newer debug package, does not identify the kernel whose structures are represented in D1. Likewise, a later configuration snapshot is not proof that those exact settings produced a historical dump.

Record architecture, kernel build/release evidence, capture start and finish if retained, collector package and effective parameters, destination receipt, original filename, length, digest, and any errors or partial-write notices. If a supplied log records when the system failed, preserve that event separately from file creation or transfer timestamps. A dump can be copied, compressed or transferred long after the failure.

## 2. Distinguish representation from retained page scope

The upstream documentation identifies an ELF-exported vmcore interface and also discusses use of a utility that can produce filtered output. A filename alone is not sufficient to establish persisted representation: an offline program must support the actual format in the supplied artifact. Document where the representation was established, what parser identified it, and any warnings. Use tool-specific support documentation applicable to the version installed in the analysis environment.

The [RHEL 9 kdump reference][rhel] lists filtering levels for its documented core collector. This is an example where space-saving intent directly affects evidence: page categories may be excluded according to collector options. The RHEL reference lists bit values associated with zero-filled, cached, private cache, user and free pages. Treat this as version-specific filtering information, not a generic guarantee for arbitrary collectors or formats.

Before interpreting a page-oriented result, create a separate coverage matrix:

- Is the documented page category expected to have been retained under the evidenced effective settings?
- Can the parser actually address it?
- Was a relevant stored region malformed, incomplete or unsupported?
- Is the page required for the proposed finding, or is the question limited to a retained kernel structure?

Compression and filtering should not be conflated. Lossless compression can transform the stored representation while restoring the included bytes when correctly decoded. Filtering removes classes of data from the recorded representation by design. Neither property can be established from the ratio of file size to installed memory. A smaller file could reflect exclusion, compression, another format, or a failed collection; a large file may also lack important pages.

When reading a dump, classify an unavailable location separately from a stored sequence of zero bytes. A parser might represent absent data differently across versions or formats. Validate reporting conventions on compatible synthetic inputs before relying on them. A message such as "page unavailable" is not equivalent to "the original RAM contained zeros," and a completed dump write is not proof of complete source-memory coverage.

## 3. Qualify kernel metadata and debugging compatibility

The upstream [VMCOREINFO documentation][vmcoreinfo] explains that the kernel can supply an ELF note with layout information useful to postmortem tooling. Among its documented data are release identity, page size, structure information and offsets. These details matter because postmortem interpretation depends on the structures compiled into the crashing kernel and the architecture's memory model.

A review record should include:

- Evidence of the kernel represented by the dump, including architecture and exact release/build where independently supported.
- Hashes and provenance for the supplied debugging objects, and the result of checking their compatibility with that kernel.
- Format and parser versions, any reported mismatch or unsupported architecture, and the result of a non-sensitive structural sanity check.
- Any ranges that the parser could not access, including whether the original inclusion policy is known.
- Each original output's identifiers, time semantics, and source dependencies.

The metadata note is itself an artifact within a capture representation, not a signed proof of the source system. Corroborate its values with independently supplied kernel package records where available, and do not treat version strings alone as evidence of exact build identity. An analysis tool reporting coherent output is useful, but cannot prove that every offset, symbol or inferred structure is correct. If only a near-match debugging package is available, stop rather than silently interpreting the image as an exact match.

## 4. Separate missing dump from missing crash

RHEL's documentation also describes responses when persisting a crash dump fails. A system can reboot without saving the expected artifact, or the capture process can have an alternate storage policy. The absence of a dump at a particular destination is not proof that no crash occurred.

A defensible examination therefore requests existing authorized records about the crash time, archive destination, failure policy, transfer receipt and host or cluster recovery events. Compare their evidence ranges and relevant clocks. A reboot log can corroborate a recovery interval without proving the cause of a crash; a received dump can corroborate a capture artifact without proving that every earlier failure generated one.

Use existing source-system documentation and records rather than changing capture policy or intentionally repeating the incident. A separate future controlled test would require express authorization, an expendable environment and a risk-reviewed test plan. It should never be performed on a suspected evidentiary host simply to obtain a better example.

## 5. Invented tabletop: three different negative findings

The rows below are entirely fictional. They model a decision record rather than a real Linux test or terminal output.

| Classroom input | Evidence in supplied packet | Review decision |
|---|---|---|
| D1 | Receipt declares a filtered core collector and explicit exclusion of user pages | Do not use D1 alone to report absence of a user-space buffer |
| S1 | Debug package has a similar release label, but exact crashing build not verified | Hold structural findings requiring exact layout |
| L1 | Earlier recovery note describes reboot after a failed dump | Missing file at expected destination does not negate the earlier failure |
| C1 | Archive copy digest verifies against receipt | Received copy matches those bytes; coverage is still limited by capture and collection |

A reviewer who claims a user-space datum was absent because D1 did not contain it has confused exclusion with observation. A reviewer who claims a kernel structure is absent when S1 is incompatible has confused a parser result with the underlying bytes. A reviewer who claims no preceding crash occurred because L1 has no accompanying dump has confused failure to collect with failure to occur.

An acceptable classroom response is a written row for each of these uncertainties, the dependent finding it affects, and the evidence required to resolve the uncertainty. Do not simulate numeric output or label the exercise an empirical benchmark. This tests the reasoning chain, not Linux crash-collector accuracy.

## 6. Write a finding that survives a second review

A crash-dump finding should identify the precise retained artifact, provenance and compatibility steps, verified source or page scope, time represented, analysis method, and pointer to the retained observation. If another examiner would need a matching debug file or collection receipt, identify the exact dependency. Preserve copies of those artifacts and their integrity records separately.

Prefer language like "Within the supplied filtered dump, and with this verified kernel-layout material, the following retained structure was reported" over "the entire memory image showed." Identify the conditions under which interpretation remains unresolved. The [finding reproduction record](/writing/forensic-finding-reproduction-record/) provides a useful structure for maintaining this distinction.

This is an educational, documentation-reviewed method. No actual vmcore, native parser, operating system, crash failure response or specific memory page was tested, and this article claims no empirical capture completeness or crash cause.

## Primary references

Reviewed January 1, 2027. Recheck the exact distribution and collector version before applying a format- or policy-dependent finding.

- [Linux 6.12 kernel documentation, Kdump][kdump] — capture architecture, vmcore presentation, collector transformations.
- [Linux 6.12 kernel documentation, VMCOREINFO][vmcoreinfo] — kernel-originated layout metadata used for postmortem analysis.
- [Red Hat Enterprise Linux 9, Supported kdump configurations and targets][rhel] — collector filtering and capture-failure response categories.

[kdump]: https://docs.kernel.org/6.12/admin-guide/kdump/kdump.html
[vmcoreinfo]: https://docs.kernel.org/6.12/admin-guide/kdump/vmcoreinfo.html
[rhel]: https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/managing_monitoring_and_updating_the_kernel/supported-kdump-configurations-and-targets_assembly_managing-kernel-command-line-parameters-with-uki
