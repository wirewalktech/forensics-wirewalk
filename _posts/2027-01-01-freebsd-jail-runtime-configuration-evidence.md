---
title: "FreeBSD jail evidence: reconcile configured intent, live jail state and process scope"
seo_title: "FreeBSD Jail Forensics: jail.conf, jls and Runtime State Evidence"
description: "Distinguish a FreeBSD jail definition from observed active or dying runtime jails, service state and path coverage using an annotated fictional record."
slug: "freebsd-jail-runtime-configuration-evidence"
date: '2027-01-01T14:20:26-05:00'
issued: "2027-01-01"
revised: "2027-01-01"
last_modified_at: '2027-01-01T14:20:26-05:00'
version: "1.0"
author: "Wirewalk Forensics Editorial"
layout: "article"
editorial: true
permalink: "/writing/freebsd-jail-runtime-configuration-evidence/"
content_type: "Technical Guides"
format: "Technical reference and tabletop"
topics: ["Unix artifacts", "Container evidence", "Evidence quality", "Incident response"]
tools: ["jls", "jail.conf", "FreeBSD"]
platforms: ["FreeBSD"]
artifact_types: ["Jail configuration", "Jail runtime inventory", "Jail root identity"]
filesystems: []
methods: ["Source verification", "Runtime/configuration reconciliation", "Evidence preservation"]
level: "Intermediate"
use_cases: ["Incident readiness", "Evidence review", "Examiner training"]
version_scope: "FreeBSD releng/14.4 jls(8), jail(8), jail.conf(5) source manuals; classroom worksheet, not a tested FreeBSD collection."
execution_status: "Official source documentation reviewed; fictional worksheet. No FreeBSD kernel, actual jail, runtime command, network or production system tested."
prerequisites: ["Authorized evidence review", "FreeBSD host and jail fundamentals", "Evidence preservation fundamentals"]
related: ["freebsd-geom-provider-topology-evidence", "freebsd-syslog-rotation-archive-evidence-coverage", "freebsd-ufs-zfs-evidence-inventory", "forensic-finding-reproduction-record"]
doc_id: "WW-F-A-0169"
content_sha256: 61e15c97a420838fb4c1da25780547430ffa313fccafccc04650daad6cc94c62
---

FreeBSD jails can be deployed as long-running service containers or as short-lived administrative environments. Their definitions, running kernel objects, process activity and filesystem content may provide distinct observations during a defensive review. Finding a jail configuration stanza or a retained jail root directory does not establish that the jail was active at a particular time. Likewise, a current inventory cannot reconstruct a complete history of jails.

This article focuses on reconciling the scope of ordinary administrative records acquired under authorization. It does not provide jail access, isolation bypass, credential access or a production collection procedure.

## Three layers, different producers

The FreeBSD source manuals maintained under the [releng/14.4 branch](https://github.com/freebsd/freebsd-src/tree/releng/14.4) are the version scope used here. The [jail.conf(5) manual](https://github.com/freebsd/freebsd-src/blob/releng/14.4/usr.sbin/jail/jail.conf.5) documents the configuration file, its parameters and substitution or inclusion mechanisms. The [jail(8) manual](https://github.com/freebsd/freebsd-src/blob/releng/14.4/usr.sbin/jail/jail.8) describes the parameters associated with kernel jails. The [jls(8) manual](https://github.com/freebsd/freebsd-src/blob/releng/14.4/usr.sbin/jls/jls.8) describes an administrative view of live jail objects.

| Layer | Retain | Interpretation |
| --- | --- | --- |
| Declared configuration | Exact source file, included material, version and invocation context | Configured intent for that definition |
| Runtime inventory | Host, scope, time interval, options, raw output, errors | Jail objects visible at the observation |
| Process/path/service evidence | Authorized linked observations and object identifiers | Particular process, path, or service claims under covered scope |

A configuration can be present even though no kernel jail exists. Some values may arise from defaults, substitution, included configuration or real runtime parameters. Conversely, a jail might have been started through an approved alternative workflow that does not have a matching stanza in the file the examiner received. Do not reconstruct the entire configuration merely by finding one text file.

Jail identifiers and configured names also deserve separate fields. The selected manual describes identifiers assigned at creation or explicitly set. Names are administrative identifiers, not independent historical instance identifiers. A numeric ID observed at two collection times is not sufficient proof that both observations concern the same uninterrupted jail instance. Use an examination-assigned source and observation ID, host identity, trustworthy lifecycle context, and independently corroborated start/stop records when available.

## Understand what runtime inventory covers

The selected jls manual documents several output choices. Its default listing provides a limited view with four fields such as identifier, IPv4 information, hostname and path. Explicit parameters can be selected, and additional options affect inclusion and formatting.

| Documented option | Scope consideration |
| --- | --- |
| default | Active jails visible to the invoking context |
| -d | Includes dying as well as active jails |
| -h | Header and chosen parameter representation |
| -n, -q | Labeled or quoted formatting, with implications for parsing |
| -v | Extended summary including state and cpuset information |
| --libxo | Selected machine or human readable representation where supported |

These are descriptions of the documented interface, not an instruction to access a production host. If a qualified, authorized operator has already collected a native administrative inventory, preserve command arguments and unmodified output, including errors and observation time. Prefer an unambiguous representation whose schema is verified against the applicable version rather than splitting a table blindly at whitespace. Values in some outputs can contain spaces or newlines; literal text parsing has to account for those cases.

The observation context matters. An inventory from a restricted environment may have different visibility than one from an authorized host administrative context. State whether dying jails were included. A jail whose state is dying may be transitioning during the observation; do not treat two sequential observations as one atomic snapshot. The jail manual also documents the persist parameter, which allows a jail object to exist without processes. Consequently, even a positive live inventory entry cannot prove that a service was operating within the jail or that a specific suspicious process was present.

Any path reported as the jail's root is an observation about the configured/root namespace. It is not a digest of directory contents, proof of a filesystem mount chain, or a mapping of every file the jail may access. When investigating an authorized copy, correlate the relevant storage inventory and acquired path information with the observation time. Use the storage provider and filesystem methodology appropriate to the host rather than treating a pathname alone as stable evidence.

## Fictional reconciliation exercise

The records in the following table are authored training observations, deliberately incomplete. They are not captured jls output, platform test results or a genuine case. Assume the trainer explicitly marks the two source inventories as from the same fictional host and supplies their recorded times.

| Source observation | Selected reported fields | What to record |
| --- | --- | --- |
| Configuration received as file C01 | name archive; root /training/archive; persist enabled | A definition exists inside the received coverage |
| Runtime inventory R01, time T1 | numeric ID 7; name review; root /training/review; active | One visible live object at T1 |
| Runtime inventory R02, time T2, dying included | numeric ID 7; name review; dying | A matching reported ID/name in a transitional state; continuity unproved |
| Received directory inventory D01 | /training/archive and /training/review are listed | Paths are reported by that directory inventory |
| Process record P01, time unspecified | process description refers to review | Insufficient linkage without identity and time |

The reviewer should answer four questions. Is archive known to be active at either runtime observation? No: the supplied runtime records contain only review, and coverage or collection errors might limit that negative result. Is review known to be the same continuous jail instance from T1 to T2? The repeated values support a possible association but do not establish uninterrupted continuity. Does archive's directory prove a jail process ran? No. Does a persist-enabled declaration show a service was running? No; even live persistence is compatible with a jail that has no processes.

If the runtime output came from a command that omitted dying objects, an absent result may simply reflect that filter. If the source record was generated from inside a constrained environment, qualify visibility. If a lifecycle record supplies an independent identity and trustworthy creation or removal time, it can strengthen the reconciliation. Keep the supplied records separate and explicitly state each inference.

## An examination-ready record

For each source, preserve its bytes, provenance and digest, version and source host, label the exact scope and authorizing context, note capture time and errors, and identify the record containing each claim. For configuration, retain any known inclusion chain and unresolved or environment-dependent values. For runtime, record jail identifier, name, state, namespace context, path and available parameters as observed. For service or process evidence, correlate only when timestamps and object identifiers allow it.

Report a negative observation as limited to the source and time actually examined. An example narrow claim is that archive was declared in C01, while the supplied R01 inventory showed review only within its recorded scope. Do not upgrade this to a finding that archive did not exist, had never run or was deliberately concealed. Persisted files may outlive a runtime, and a jail may exist without processes.

This is documentary guidance, not a native system test. No jail, command, network, dataset, client evidence or production host was accessed. Any live preservation decision involving a host and its jails needs appropriate authorization and assessment of change and volatility risks. A qualified examiner should decide whether additional permitted evidence is necessary; do not start, stop, enter or modify a jail in order to fill a gap in an evidence record.
