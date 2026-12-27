---
title: 'DNS resolver logs as evidence: observation points, caching and bounded negative findings'
description: 'Distinguish client DNS query logs, recursive upstream requests, responses and capture gaps when interpreting positive or absent records, with an offline synthetic evidence-review lab.'
slug: dns-resolver-logging-evidence-negative-findings
date: '2026-12-27T10:18:00-05:00'
revised: '2026-12-27'
author: Wirewalk Forensics Editorial
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Logging
- Evidence quality
- Evidence preservation
- Incident response
tools:
- BIND 9
- dnstap-read
- Python
platforms:
- Cross-platform
- Linux
- Unix
artifact_types:
- DNS query records
- DNS response records
- dnstap
- JSON
filesystems: []
methods:
- Observation scope assessment
- Known-answer fixture validation
- Log correlation
use_cases:
- Defensive monitoring validation
- DNS evidence readiness
- Bounded negative findings
level: Intermediate
prerequisites:
- Basic DNS and resolver concepts
- Understanding of preserved source records and timestamp normalization
- Python 3.12 for the supplied synthetic lab
layout: article
editorial: true
issued: '2026-12-27'
version: '1.0'
version_scope: 'BIND 9 Administrator Reference Manual 9.20.32, DNS RFC 1034, RFC 2308, RFC 9520 and RFC 8484. CPython 3.12.16, Linux x86_64; simplified invented normalized JSON records rather than native BIND/dnstap format.'
execution_status: 'Two deterministic local Python runs checked 14 known-answer synthetic review cases and unchanged fixture bytes. BIND, dnstap-read, DNS traffic, actual clients, network collection and ingestion were not runtime-tested; dnstap inspection is documentation-reviewed only.'
permalink: /writing/dns-resolver-logging-evidence-negative-findings/
doc_id: WW-F-A-0026
related:
- pcap-packet-length-timestamp-coverage
- normalize-timestamps-without-inventing-a-timeline
- correlate-nginx-apache-application-logs
- build-an-evidence-preservation-record
last_modified_at: '2026-12-27T10:18:00-05:00'
content_sha256: 3ea19d7caf86f3e065ff50d33cad2c95843e35e849f07d4ae1c473d58c52e639
---

A DNS record can support that a particular resolver received a particular question. It normally cannot establish who caused the request, whether the application successfully connected or whether every other relevant DNS observation was captured. An absent record is even more dependent on the observation boundary: a resolver's outgoing request stream does not describe all incoming client requests.

This distinction matters in incident response and evidence review. If a team investigates whether an infrastructure component looked up an address during a narrowly authorized incident window, it must establish which component, which observation stage, which request fields and which interval the dataset actually covers. A broad claim about browsing, connections or human behavior does not follow merely from a DNS question.

**Validation:** the article follows the [BIND 9.20.32 configuration reference](https://bind9.readthedocs.io/en/v9.20.32/reference.html) and IETF DNS standards. The accompanying Python 3.12.16 fixture was executed twice on December 27, 2026; all 14 known-answer cases matched. It contains only reserved training names and fictional labels. No network service, DNS lookup, BIND process, actual client or traffic was exercised; the dnstap documentation example below was not runtime-tested. Use this material for authorized defensive monitoring and education, not surveillance or collection beyond an approved scope.

## 1. Identify the observation point before counting records

These sources describe different events. Preserve the distinction when combining old logs or designing a lab acceptance test.

| Observation | What a matching record may support | Important limitation |
|---|---|---|
| Endpoint or application DNS telemetry | A stated component recorded a request or resolution event | Its event semantics can differ from an actual DNS message on the network |
| Recursive resolver's incoming client query | The resolver saw the recorded client-facing question at that stage | It may answer locally; address alone does not prove a person initiated it |
| Resolver's outgoing upstream query | The resolver sent a recorded question through the observed upstream mechanism | It is not a one-to-one record of clients or client requests |
| Resolver's client-facing response | The resolver produced the recorded response for a client-facing transaction | It does not establish a later application connection |
| Authoritative server query | The server received a recorded question for a name within its observed request scope | It may not see every recursive client lookup |
| Packet capture near a service | A message or part thereof was stored by the capture system | Capture interface, filters, loss, time and retained byte lengths determine what is visible |
| Application, proxy or flow record | The corresponding component recorded its own connection or request evidence | DNS identity, connection success, application use and human attribution remain distinct questions |

A forwarded stream can represent several logical observation types. The dataset description should name the type of record, producer, receiving collector, source system pseudonym, version and known collection policy. A file called `dns.log` is not an adequate dataset specification.

## 2. Understand caching and response semantics

DNS is a distributed naming system. The original [RFC 1034](https://www.rfc-editor.org/rfc/rfc1034.html) describes the delegation and resolution model and use of caches. A recursive resolver can resolve using cached data without an upstream lookup for each incoming question. A single request can also lead to more than one resolution step. Neither the number of upstream queries nor their absence is therefore a reliable count of the incoming client requests.

Keep these concepts distinct, especially when preparing a negative finding:

| Result | Interpretation within the recorded DNS response | What cannot be inferred |
|---|---|---|
| A positive answer | The response supplied data; retain type, name and relevant response context | Application reached the destination or a user visited anything |
| NXDOMAIN | The response reports a name error within that resolution context | The domain never existed anywhere or at any other time |
| NODATA | The response indicates absence of the requested data type; it need not mean absence of the name | No other record types exist |
| Resolution failure | The resolver did not obtain usable resolution information for that attempt | The name or requested data did not exist |
| No matching log entry | No matching row was found in the stated preserved dataset and search definition | Any universal conclusion about the underlying network or human behavior |

[RFC 2308](https://www.rfc-editor.org/rfc/rfc2308.html) specifies negative caching for name errors and absent data. [RFC 9520 (December 2023)](https://www.rfc-editor.org/rfc/rfc9520.html) updates negative caching requirements for resolution failures; absence of useful resolution information is different from an authoritative assertion of nonexistence. A cached negative response is not necessarily a newly observed upstream reply.

Transport also affects visibility. [RFC 8484](https://www.rfc-editor.org/rfc/rfc8484.html) specifies DNS queries carried over HTTPS. Evidence collectors must establish whether relevant stages and transports were in the approved coverage; a conventional DNS message capture at one point is not evidence of complete DNS observation. The appropriate response to a gap is documentation, independently authorized review and possibly revised future defensive coverage—not speculation or expansion into unrelated private communications.

## 3. Assess the existing BIND log configuration and preserved files

The [BIND 9.20.32 Administrator Reference Manual](https://bind9.readthedocs.io/en/v9.20.32/reference.html) distinguishes logging categories and event sources. The `queries` category describes the incoming client's address/port, requested name, class, type and other fields. It is a question record, not a complete end-to-end network history. Separate response or query-error categories carry different information. Determine which categories were active during the interval, where output was routed, and whether rotation, filtering or collection interrupted coverage.

The same manual describes dnstap message categories for client, authoritative, resolver, forwarder and update traffic, including query and response direction. Different views may have different configured categories. If a source is documented as dnstap, the event type and enabled view matter as much as the message content. dnstap support itself depends on the software build. Do not infer collection existed from the availability of a configuration keyword in the manual.

Review supplied configuration copies and deployment records rather than enabling or toggling live logging during an examination. Enabling query logging now does not recreate records absent from an earlier interval, and collection changes may expose sensitive material or affect operational capacity. Configuration files can contain unrelated secrets; use a narrowly scoped, custodian-authorized copy and limit what is retained or disclosed in the report.

For a dnstap file already supplied as an approved inert training artifact, the BIND [dnstap-read manual](https://bind9.readthedocs.io/en/v9.20.32/manpages.html#dnstap-read-print-dnstap-data-in-human-readable-form) documents a utility that reads a file and prints summaries, or more detailed YAML with its `-y` flag. Treat its results as derivatives, not replacements for the original framed data.

The following illustrative commands were checked against the 9.20.32 documentation only. They assume an existing verified local installation of the exact relevant dnstap-capable BIND build, a newly created analysis directory, a pre-authorized synthetic file `approved-training.dnstap` on a read-only source volume, and no network access. This article does not supply a native dnstap fixture or install/configure a resolver.

```sh
umask 077
set -eC
mkdir analysis-output
sha256sum /evidence-training/approved-training.dnstap \
  > analysis-output/dnstap-before.sha256
dnstap-read -y /evidence-training/approved-training.dnstap \
  > analysis-output/dnstap-training.yaml 2> analysis-output/dnstap-errors.txt
sha256sum --check analysis-output/dnstap-before.sha256
```

Verify the local release using the supplied software inventory and package/version records. Check command statuses and parse diagnostics; an empty derivative is not proof that the framed file had no records. Preserve the read-only source, output hash, error log, event type interpretation and actual tool version. Do not apply the illustrative command to unexplained production logs or data outside your authority.

## 4. Construct an explicit search and collection boundary

Before a review, write down the question in terms of fields that exist in the source. For the synthetic lab, the question is whether an incoming client-query record was observed for the A record of `files.training.test.` with class IN, on a designated training resolver, associated with an invented client label during the half-open UTC interval from 10:00 inclusive to 10:15 exclusive. It is not whether a human visited a website.

Collect only the minimum authorized reference data that is needed to evaluate the observation. A field-level inventory should identify:

- The originating resolver or observation point and exact artifact type, with original log and segment identifiers.
- The exact event stage, query name, query type and class, record times and their source clock semantics.
- Which source client identifier is actually present, and whether any authorized external mapping is reliable for the relevant interval. An IP address can be shared, reassigned or translated; a source label is not a person.
- Rotation and forwarding intervals, segment completeness, known collector failures, filter/include rules, relevant views, clock offset and uncertainty.
- Transformations, redactions or normalizations applied to the derived fields and how to trace them back to the immutable source.
- The exact written question, interval convention, normalization method, and any exclusions.

Test the collection and monitoring chain separately using an approved isolated fixture or lab. A working pipeline today is not proof that historical files were captured and retained as documented.

Logs contain potentially sensitive names and contextual records. Raw data should stay within the agreed access and retention boundary. A defensive health check can count expected synthetic marker records by event type without collecting or publishing actual subscriber names or unnecessary private DNS information.

## 5. Exercise: bounded negative findings on synthetic records

Download:

- [Invented normalized DNS cases](/assets/labs/dns-resolver-scope/scope-cases.json)
- [Known-answer review script](/assets/labs/dns-resolver-scope/review_dns_scope.py)
- [Scope and rerun instructions](/assets/labs/dns-resolver-scope/README.md)
- [Captured local result](/assets/labs/dns-resolver-scope/observed-run.txt)

The case names under `.test` use the reserved namespace discussed in [RFC 6761](https://www.rfc-editor.org/rfc/rfc6761.html). No lookup is performed. Rows use fictional resolver and client labels rather than addresses and are NOT native BIND or dnstap input. They represent a greatly simplified derived record, deliberately omitting transaction identifiers, EDNS and protocol-specific fields. The tool is not a DNS parser, monitoring system or attribution engine.

Put the script and JSON together in an isolated training directory. Inspect them and run:

```sh
python3 --version
python3 review_dns_scope.py
```

The script first checks the stated event and identity coverage and the source clock scope. It searches only the stipulated event type, resolver, client label, case-normalized simple ASCII name (with a final root-dot removed), query type/class and half-open time window. It deliberately rejects complex names outside its narrow fixture syntax; real DNS analysis requires appropriate parser and standard-aware handling rather than ad hoc string conversion. Offsets in complete timestamp strings are converted to UTC. This exercise does not measure clock accuracy or uncertainty.

A positive result states only that matching rows were recorded. When no matching row exists, the script distinguishes a supplied verified-coverage flag from gaps. These flags are synthetic assumptions, not facts inferred by the program from the absence of records. The script neither checks real pipeline health nor demonstrates that a negative assertion would be true of any production network.

Selected lines from the observed local run:

```text
client_query_present: MATCH_IN_RECORDED_ROWS; rows=1
different_record_type: NO_MATCH_WITHIN_DECLARED_TEST_SCOPE; rows=0
exclusive_window_end: NO_MATCH_WITHIN_DECLARED_TEST_SCOPE; rows=0
upstream_only_export: HOLD_OBSERVATION_SCOPE; rows=0
collection_gap_no_match: HOLD_COVERAGE; rows=0
duplicate_rows_with_collection_gap: MATCH_IN_RECORDED_ROWS; rows=2
PASS: 14/14 known-answer cases; 5 bounded negative results
```

Two repeat executions matched. The recorded SHA-256 identifies the fixture contents, not real evidence. Five cases demonstrate a bounded non-match; one case shows that two equal derived rows count as two records even when coverage is unknown. They might be repeated requests or duplicate records in an actual system, and this fixture does not decide which. Other cases hold an observation for clock, scope or collection reasons. The known-answer results are not a real incident, a throughput benchmark, or estimates of detection accuracy.

## 6. Write an observation that survives a skeptical review

Do not write that a person did not visit a domain simply because a search returned no rows. Record a bounded result: which artifact, which preserved interval, which exact matching conditions, and what was known about the observation point. If the window is incomplete, say that directly.

A fictional report sentence might read:

> For the synthetic client-query dataset from training resolver R1, no record matching the designated training client label, A/IN question and normalized training name was found in the specified UTC interval. This describes the tested dataset only. It does not establish whether a DNS resolution, connection or action occurred outside that observation scope.

This phrasing is a template rather than a report from a real matter. For real investigations, cite the native record and derivative identifiers, search and parser versions, evaluated time basis, coverage evidence, number of matching retained records and review limitations. Corroborate DNS observations with independently authorized application, network or endpoint evidence before reaching broader conclusions; a matching name alone is insufficient to prove application activity, causation or individual identity.

If the needed query stage, historical coverage, identity mapping or clock boundary cannot be established, the correct finding may be that the question remains unresolved. Any additional collection or review must remain within authority, purpose and privacy limits; involve counsel or a qualified examiner when the boundary or interpretation is in question. This article does not constitute legal advice.

## Primary references

- Internet Engineering Task Force, [RFC 1034: Domain Names — Concepts and Facilities](https://www.rfc-editor.org/rfc/rfc1034.html), November 1987.
- Internet Engineering Task Force, [RFC 2308: Negative Caching of DNS Queries](https://www.rfc-editor.org/rfc/rfc2308.html), March 1998.
- Internet Engineering Task Force, [RFC 9520: Negative Caching of DNS Resolution Failures](https://www.rfc-editor.org/rfc/rfc9520.html), December 2023.
- Internet Engineering Task Force, [RFC 8484: DNS Queries over HTTPS](https://www.rfc-editor.org/rfc/rfc8484.html), October 2018.
- Internet Engineering Task Force, [RFC 6761: Special-Use Domain Names](https://www.rfc-editor.org/rfc/rfc6761.html), February 2013.
- Internet Systems Consortium, [BIND 9.20.32 configuration reference](https://bind9.readthedocs.io/en/v9.20.32/reference.html) and [manual pages](https://bind9.readthedocs.io/en/v9.20.32/manpages.html).

References checked December 27, 2026. This article reproduces no captured third-party traffic; all supplied rows, fixture source and captured Python results were created for this training resource.
