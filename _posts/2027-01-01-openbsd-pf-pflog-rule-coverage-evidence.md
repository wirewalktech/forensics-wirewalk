---
doc_id: WW-F-A-0155
slug: openbsd-pf-pflog-rule-coverage-evidence
title: 'OpenBSD PF and pflog evidence: relate logged packets to state and rule scope'
seo_title: 'OpenBSD PF Forensics: pflog Packet and Rule Coverage'
description: 'Review OpenBSD PF log captures and policy provenance: distinguish a
  recorded firewall decision from full connection history, parser coverage and retained
  packet bytes.'
content_type: Research & Evidence Methods
format: Technical reference and firewall evidence worksheet
topics:
- Network evidence
- Evidence quality
- Unix artifacts
- Log analysis
tools:
- OpenBSD PF
- pflog
- pflogd
- tcpdump
platforms:
- OpenBSD
artifact_types:
- PF rule context
- Packet logging header
- PCAP capture
- Rotation record
filesystems: []
methods:
- Packet-log coverage review
- Policy provenance
- Timeline qualification
level: Intermediate
use_cases:
- Authorized firewall evidence review
- Network incident response
- Independent review
version_scope: OpenBSD 7.5 pf.conf(5), pflog(4), and pflogd(8) official manual pages.
  Not assumed applicable to newer OpenBSD or PF-derived systems.
execution_status: Documentation-reviewed version-pinned reference and fictional worksheet;
  no OpenBSD instance, native packet decoding, firewall, log collection or live traffic
  tested.
prerequisites:
- Basic networking
- Packet capture concepts
- Evidence preservation
related:
- pcap-packet-length-timestamp-coverage
- freebsd-syslog-rotation-archive-evidence-coverage
- wireshark-display-filter-export-evidence
- normalize-timestamps-without-inventing-a-timeline
date: '2027-01-01T13:15:03-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T13:15:03-05:00'
version: '1.0'
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/openbsd-pf-pflog-rule-coverage-evidence/
content_sha256: 9434a4e34a33af145f7cf581e9c3e017bf379f646f6d66742bcd016e997e24b6
---
A firewall packet record often answers a narrower question than an investigator initially asks. One recorded packet might be sufficient to support a decision about an address, direction and rule at a particular observation point. It cannot automatically establish the number of packets in a connection, every action the firewall performed, or whether a remote application processed a request.

This reference uses the official OpenBSD **7.5** manuals as a deliberately pinned historical implementation reference. It covers review of already exported PF logs, configuration and administrative evidence; it is not a firewall configuration or traffic-generation guide. Later OpenBSD versions and other PF-derived implementations require separate documentation review. Do not start packet capture, inspect a live firewall, generate network traffic, reload rules or change logging during an investigation without explicit authorization and a reviewed plan.

## Distinguish forwarding state and observation state

The [OpenBSD 7.5 pf.conf(5) manual](https://man.openbsd.org/OpenBSD-7.5/pf.conf.5) describes the packet filter's rule mechanisms, stateful filtering and logging controls. Stateful logging under ordinary per-rule logging can record the packet creating a state without recording the other packets of the connection; additional logging options can change that coverage. A separate matching configuration can also result in multiple records of one packet. Therefore neither count of records nor absence of a subsequent row is automatically a count of packets that crossed the firewall.

The [pflog(4) manual](https://man.openbsd.org/OpenBSD-7.5/pflog.4) describes the logging pseudo-device and per-packet metadata, including interface, rule numbering, reason, action and direction. This metadata is not identical to the enclosed packet header. Preserve both the native artifact bytes and parser interpretation. A record's displayed interface and action help describe the firewall observation, but not the downstream application outcome.

Consider the separate stages of an authorized evidence packet:

| Stage | Relevant retained evidence | Question the stage cannot settle alone |
|---|---|---|
| Firewall decision | Rule context, action, direction and reason | Whether an application accepted a connection |
| Logged packet representation | Per-record header and supplied packet bytes | Full connection or payload when only a subset was recorded |
| Logging interface | Source interface and channel identity | Whether all selected records reached disk |
| Persistent log | Native capture, capture parameters and rotations | Firewall behavior not selected for logging |
| Export or report | Parent digest, parser and filter parameters | Unobserved packets or omitted metadata |

This distinction keeps different kinds of negative observations from being silently combined.

## Preserve source configuration and log identity

A saved configuration file captures the intended or stored configuration at acquisition, not necessarily what the device was enforcing at an earlier time. PF rules may include other files, macros and anchors, as documented in pf.conf(5). A rule number is meaningful only in the applicable configuration context. A numbered rule in a later exported ruleset is not a validated join to a historical logged record just because both use the same integer. Keep the actual authorized ruleset representation and revision/deployment evidence; identify whether included files and referenced rule contexts were captured. If unavailable, mark rule attribution unresolved.

For each log member, record the source device and acquisition IDs, interface/daemon origin, preserved path/rotation label, sizes, SHA-256 and collection method. Keep original captures untouched. The [pflogd(8) manual](https://man.openbsd.org/OpenBSD-7.5/pflogd.8) describes the binary logging daemon, appending and rotation behavior. The standard 7.5 daemon buffers writes (the documented default flush interval is 60 seconds), can append to an existing log and may temporarily retain that log's previous capture-length setting. Consequently, a recent file acquisition may omit records still buffered at the source, and a rotated or appended file may not reflect the current daemon setting. An I/O error or invalid log file can suspend logging. Review available daemon status and error records before assigning a continuity conclusion.

A sound review records:

- Actual capture representation, data-link and record metadata, and parser recognition. Do not force an Ethernet interpretation onto a capture with a PF logging header.
- Acquisition and local timestamp meaning, observed record time range, clock basis and uncertainty. Rotation timestamps are filesystem observations, not substitutes for per-packet observation time.
- File class, parent digest, reference policy version, configured collection scope, snapshot/rotation coverage and known gaps.
- The observed retained packet length and parser warnings compared with the original-length field when represented. Preserve any truncated or unparseable record as a limit; do not fabricate omitted bytes.

The documented 7.5 default capture length is 160 bytes. An investigator must inspect the actual acquired capture and applicable daemon configuration rather than treating the default as a fact about a specimen. Even a complete retained packet does not prove the whole transport exchange was present. See [packet length and timestamp coverage](/writing/pcap-packet-length-timestamp-coverage/) for complementary capture review.

## Review only authorized derivatives

First inventory the original log and policy members, compare the authorized acquisition manifest with the supplied collection, and create working derivatives under the case procedure. Use a version-appropriate, bounded capture decoder in an approved offline environment. The pflogd manual specifically discusses offline review with tcpdump and notes the possibility of parser defects. Do not feed untrusted captures into a privileged or network-connected tool, and do not access live interfaces. The goal is documentary reconstruction of the supplied record, not collection of further communication.

For each relevant native record, create a derived row with the packet record number or offset, capture ID, time and uncertainty, direction, interface, recorded action/reason and rule context. Preserve the packet-header interpretation and length evidence separately from the control metadata. Keep unknown values unknown. If the decoder cannot recognize a field, retain relevant raw record provenance rather than translating it using an assumed definition from another PF version.

Then reconcile rows by record identity and independently substantiated packet attributes where appropriate. Multiple logging actions may have recorded the same packet, so a duplicate-like timestamp and tuple should be reviewed rather than automatically deduplicated. Conversely, two records with equal addresses or ports can belong to distinct packets. Where translation or rewriting is relevant to the investigative question, preserve the documented original/rewritten context exposed by the version-compatible decoder and corroborate it with authorized independent observations. Do not assume an address at one interface is the same identifier at every observation point.

## Worksheet: separate observation from explanatory hypothesis

These are deliberately fictional evidence summaries, not generated pf records or a substitute for a tested capture decoder:

| Supplied evidence statement | Strongest qualified conclusion | Remaining question |
|---|---|---|
| One recorded pass action in capture A; no later records of that exchange | One observed decision at the represented point | Were later packets outside the logging selection or retention? |
| Two candidate rows with the same packet attributes and close times | Two supplied records; their relationship is unresolved | Same logged packet or distinct packets? |
| Rule number 12 in capture A and rule 12 in next day's policy file | Numbers coincide but attribution is unverified | Which loaded rule and anchor context existed when A was recorded? |
| Capture contains less than the reported original packet length | Captured representation is truncated | Which protocol/application fields were not retained? |
| Rotation boundary falls inside a documented service failure | Potential coverage discontinuity | Which intervals and capture members can be demonstrated complete? |

The worksheet should be repeated by a second authorized reviewer using the preserved derivatives and source-version documentation. A result of "unresolved" is an explicit finding about interpretation quality. It should not be converted into a confirmed packet count or a person attribution merely to populate a timeline.

## Report the supported result

A fictional finding could state: "The supplied capture A contained a native PF logging record at the represented UTC interval, parsed as a pass action at interface I. The retained header information supported the recorded flow identifiers as interpreted by decoder version V. The historical ruleset association and subsequent application result were not established from the supplied materials." Add the raw evidence reference, acquisition digest, decoder/tool version, relevant filter and selection, timing qualifications and any contradictory records. Such language is materially narrower than asserting the firewall allowed every packet or that a particular user established a successful application session.

No OpenBSD instance, native PF capture, packet decoder, firewall rule or actual traffic was tested for this article. The manual references and worksheet are documentation-reviewed only, scoped to OpenBSD 7.5 and defensive authorized review. Other PF versions and third-party implementations may differ. Additional native procedure testing requires an isolated approved lab and benign fixed traffic, with the native logging and policy evidence independently preserved. Where the right to collect packet contents, identities or other sensitive fields is unclear, obtain appropriate authorization and counsel before further examination.
