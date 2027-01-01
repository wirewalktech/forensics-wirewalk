---
title: 'NetBSD rc service evidence: separate configuration precedence, startup sequence
  and process receipts'
seo_title: 'NetBSD rc Forensics: rc.conf Overrides, Startup Logs and Service Status'
description: Review preserved NetBSD startup configuration, service-specific overrides,
  boot records and PID scope without executing evidence shell scripts or equating
  enabled with running.
slug: netbsd-rc-service-configuration-runtime-evidence
permalink: /writing/netbsd-rc-service-configuration-runtime-evidence/
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Technical Guides
format: Reproducible lab
topics:
- Unix artifacts
- Endpoint evidence
- Logging
- Evidence quality
tools:
- NetBSD rc
- rc.conf
- rc.subr
- Python
platforms:
- NetBSD
artifact_types:
- Startup script
- Service configuration
- Boot log
- Process receipt
filesystems: []
methods:
- Configuration lineage
- Runtime reconciliation
- Known-answer testing
level: Intermediate
use_cases:
- Authorized Unix evidence review
- Incident readiness
- Examiner training
version_scope: NetBSD 10.1 rc(8), rc.conf(5), rc.subr(8) official manuals; simplified
  inert Python 3.12.16 fixture.
execution_status: 10 closed fictional Python standard-library known-answer checks
  executed twice with identical output; not a native platform test, benchmark, or
  real evidence collection.
prerequisites:
- Basic Unix administration
- Preservation fundamentals
- Basic Python
related:
- openbsd-netbsd-ffs-disklabel-superblock-evidence
- freebsd-jail-runtime-configuration-evidence
- freebsd-syslog-rotation-archive-evidence-coverage
- forensic-finding-reproduction-record
doc_id: WW-F-A-0237
content_sha256: 08a9e31ab89f58a2c8c4d0679344d39414b413cffa9aaa9bdca0b80625fa7537
---

A preserved NetBSD root filesystem contains a service script and a setting that appears to enable it. A separate administrative export lists a process ID. Neither tells a complete story about whether the service ran at a time of interest. NetBSD's rc system brings together configuration, ordered startup logic, script-specific operations, process inspection and boot output. Each layer represents a different observation.

This article describes review of authorized existing configuration files and administrative records. The NetBSD configuration artifacts discussed below include executable shell language. Treat their contents as untrusted evidence, never as executable instructions for an examiner's host. No live production commands, script execution, service restarts or private log collection are required for the classroom material.

## Configuration composition is part of the evidence

The [NetBSD 10.1 rc.conf(5) manual](https://man.netbsd.org/NetBSD-10.1/rc.conf.5) explains that the configuration participates in shell processing and normally reads the distribution's defaults, then applies local configuration. The [rc.subr(8) manual](https://man.netbsd.org/NetBSD-10.1/rc.subr.8) explains how the configuration-loading helper reads the general file and a service-specific override file when the script uses that helper. The service-specific override can also affect arguments used by the helper.

Record only the files actually present in the authorized working copy, preserving the location, bytes, source identity and hashes. Establish the relevant software release and exact script version or local customization. A simple search for a variable assignment in the main configuration is not sufficient to determine the resulting state. The order, conditional branches, additional sourced files, and script-specific behavior can change the interpretation. Never execute captured shell configuration even if the file appears to contain only simple assignments.

| Component | What the record can establish | What remains unresolved |
| --- | --- | --- |
| Distribution defaults | Source settings delivered in the acquired copy | Local overrides and actual startup invocation |
| Local rc configuration | Literal setting or expression at acquisition | Whether a conditional branch executed |
| Service-specific overrides | Supplied overrides when the script uses the documented loading logic | Which configuration state existed at the event time |
| Service script | Program logic and requested dependencies | Successful execution or health |
| Runtime receipt | Particular result visible to the observed administrative context | Complete start/stop history or actual service functionality |

The yes/no helper in the selected manual accepts several textual representations of true and false, case-insensitively. Treat undefined and malformed inputs as unresolved in an evidence classifier, rather than interpreting any nonempty value as true. Even a valid enablement flag is conditioned by the relevant script's use of that variable.

## Startup order and runtime evidence

The [rc(8) manual](https://man.netbsd.org/NetBSD-10.1/rc.8) describes dependency-based ordering of startup scripts using metadata assessed by rcorder, followed by execution of selected scripts. Some script files serve as dependency placeholders rather than starting a particular persistent process. Local boot-time actions also exist. An ordered list derived from the static scripts describes a possible startup sequence, not timestamps or proof every operation succeeded. The manual also describes shutdown ordering based on appropriate metadata. Do not infer actual reverse event chronology solely from the dependency order.

The normal boot log post-processor records output in /var/run/rc.log under the described startup procedure; the rc.subr manual notes that some command output bypasses this post-processor. A boot log is not automatically a lifetime service audit trail. The acquired artifact may be partial, absent, overwritten, exported after another boot or missing output that used the bypass path. Identify the relevant boot/session and whether the source producer confirms capture scope. Do not treat a missing line as proof a service did not execute.

A service control operation named status may show a process PID where the script supports it, but one-time tasks need not implement persistent process status. Script-supplied methods may have their own semantics. The rc.subr helper describes checking a supplied pidfile and matching a process's first argument; it also considers interpreter context. A collected PID alone can be stale or refer to a reused process identifier. A name or first-argument match under the recorded helper semantics is useful but not equivalent to proved executable bytes, start identity, service health, or successful past operation.

## Reconcile two simple examples without running captured code

For the first fictional service, a trainer provides three confirmed literal transcriptions: distribution default YES, local override NO, and service-specific override YES. Under the stated helper order, the final copied literal is enabled. This is a statement about the supplied configuration interpretation, not about execution. A separately supplied process inventory lacks the expected PID. If the inventory scope and time are established, record no matching process in that inventory, not a claim that the service never started. For a one-shot task, a persistent PID would not be expected.

For a second fictional service, the final interpreted value is disabled yet a process receipt lists a candidate process. Preserve both: a later configuration edit, separate authorized management workflow, manually controlled start, or mismatched source/version may account for the difference. Do not choose one observation as truth merely because it matches a proposed timeline. Establish time and source context before assigning cause.

The configured script and service's package provenance, relevant boot log, process start context, executable and command argument evidence (as authorized) and independent application or listening-service observations may support a narrower finding. Absence of an acquired layer leaves uncertainty; avoid expanding collection beyond authorization.
## Reproduce a closed evidence-review exercise

The embedded model overlays inert, already-transcribed dictionaries in a stated order and checks fictional PID/first-argument evidence. It never reads or sources shell configuration, matches no running local processes, and deliberately does not implement interpreter, custom script, or native status behavior.

Download the [instructions](/assets/labs/netbsd-rc-receipt-review/README.md), [script](/assets/labs/netbsd-rc-receipt-review/check.py), [recorded output](/assets/labs/netbsd-rc-receipt-review/results.txt), and [integrity manifest](/assets/labs/netbsd-rc-receipt-review/SHA256SUMS). Copy these four files into an empty disposable directory, verify them, and run locally with Python 3.12.16 or a compatible Python 3 release. The exercise uses only the standard library, accepts no external input, and changes nothing outside the explicitly created classroom directory.

```sh
sha256sum -c SHA256SUMS
python check.py
```

Actual recorded output, CPython 3.12.16:

```text
PASS default enabled
PASS local override
PASS service override
PASS missing value
PASS unknown token
PASS no PID record
PASS no process inventory
PASS different process
PASS missing process
PASS candidate
10/10 passed
```

A test passes when the simplified expected claim or value equals the computed result for that fixture. All checks were repeated with identical output. Review the expected claims before execution: a successful run establishes only the documented behavior of this worksheet, not validation of a native platform, acquisition procedure, or production evidence parser. Clean up only your disposable classroom directory.

## Record the interpretation boundaries

For each service, retain a configuration observation and a runtime observation separately. State the applicable script version and variable, exact sources in interpreted precedence, resolved or unresolved branches and applicable date. Report the status provider's method and observed process identity/time where supplied. If a service-availability conclusion is required, corroborate it with a defined application-level health observation from the authorized source. A current status result is not historical continuity.

See [NetBSD/OpenBSD disklabel and FFS evidence](/writing/openbsd-netbsd-ffs-disklabel-superblock-evidence/), [FreeBSD log archive coverage](/writing/freebsd-syslog-rotation-archive-evidence-coverage/) and the [finding reproduction record](/writing/forensic-finding-reproduction-record/) for adjacent preservation and reporting methods.
