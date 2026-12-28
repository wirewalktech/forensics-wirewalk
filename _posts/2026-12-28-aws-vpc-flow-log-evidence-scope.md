---
title: 'AWS VPC Flow Logs as forensic evidence: interface scope, aggregation and delivery gaps'
description: 'Review AWS VPC Flow Logs without treating aggregate records as complete connection histories. Verify interface, action filter, record semantics and delivery coverage using a synthetic offline lab.'
slug: aws-vpc-flow-log-evidence-scope
date: '2026-12-28T10:44:00-05:00'
revised: '2026-12-28'
last_modified_at: '2026-12-28T10:44:00-05:00'
issued: '2026-12-28'
version: '1.0'
doc_id: WW-F-A-0032
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/aws-vpc-flow-log-evidence-scope/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Cloud evidence
- Logging
- Evidence quality
- Incident response
tools:
- AWS VPC Flow Logs
- Amazon CloudWatch Logs
- Amazon S3
- Python
platforms:
- AWS
- Cross-platform
artifact_types:
- Network flow records
- Flow log subscription metadata
- Log export
filesystems: []
methods:
- Observation scope assessment
- Log correlation
- Known-answer fixture validation
use_cases:
- Defensive cloud incident response
- Evidence readiness
- Bounded negative findings
level: Intermediate
prerequisites:
- Basic TCP/IP and cloud network concepts
- Understanding of authorized preservation and source timestamp semantics
- Python 3.12 for the offline synthetic exercise
version_scope: 'Amazon VPC Flow Logs default version 2 and selected custom fields introduced in later versions, AWS EC2 FlowLog API reference and current VPC documentation reviewed December 28, 2026. The exercise uses CPython 3.12.16 on Linux x86_64.'
execution_status: '18 known-answer synthetic cases ran twice locally with identical stdout and unchanged script SHA-256. No AWS accounts, VPCs, networking, native logs, delivery services, CLI or live APIs were accessed or tested.'
related:
- pcap-packet-length-timestamp-coverage
- dns-resolver-logging-evidence-negative-findings
- correlate-nginx-apache-application-logs
- normalize-timestamps-without-inventing-a-timeline
- build-an-evidence-preservation-record
content_sha256: 0931dce1a3e04107b22c53c26c35b20a05b4e5d7556e7d05517750e0fd24a082
---

An AWS VPC Flow Logs record and an application request are fundamentally different evidence. An accepted row can support an observation of network traffic at a recorded interface. It cannot independently establish that the destination service completed a request, returned a particular document or authenticated a particular user. An absent row is even harder to interpret if the subscription selected a different interface, filtered out the relevant action or delivered an incomplete archive.

The useful forensic deliverable is a bounded claim about the records and their known observation scope, not an assertion that the entire cloud network history has been reconstructed. This article concerns ordinary VPC Flow Logs, not the separately documented AWS Transit Gateway or Cloud WAN flow products. It is for authorized defensive evidence review; do not expand collection to unrelated accounts or communications.

**Validation boundary:** the AWS documentation was reviewed December 28, 2026. An offline Python exercise with 18 known-answer cases was actually executed twice. Native cloud collection and delivery were not tested.

## 1. Begin with the interface and interval

A normal flow record summarizes traffic by a network interface and a tuple of source, destination, transport protocol and ports. It aggregates packets within an interval rather than retaining the bytes and sequence of individual packets. The [AWS flow log record reference](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) defines the fields and their versions.

That means a forensic question should be closer to "Does the preserved collector export contain accepted traffic matching this tuple at this observed interface during this interval?" than "Did this person successfully visit this site?" A useful question specifies all of the following:

- The source account, region and interface, including the relationship of that interface to the resource at the relevant time.
- The permitted time range in UTC, with uncertainty about event time and delivery time.
- Which address representation is required, which direction if known, and the protocol and destination port.
- Whether the examination seeks accepted traffic, rejected traffic or both.
- The exact evidence export and source versions against which findings will be made.

An internal service behind a gateway may have two relevant observations: its workload interface and the gateway interface. They are not two independent proofs of two different connections merely because two rows exist. If a managed service or network translation changed the observed address, compare the actual resource topology and documented field semantics before correlating records. Preserve attribution uncertainty; private address reuse or managed interfaces may complicate identity over time.

The [packet capture evidence reference](/writing/pcap-packet-length-timestamp-coverage/) describes a different method that can retain individual packet metadata and potentially bytes. Flow log records are not a smaller capture file that can be reconstructed into original packets.

## 2. Establish the subscription's coverage

Obtain existing, authorized exports and historically applicable configuration records. Do not assume a newly created flow log can tell you what traffic occurred before it existed. The [EC2 FlowLog API data model](https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_FlowLog.html) is useful as a checklist for which subscription attributes to preserve.

| Configuration family | Record in the examination manifest |
|---|---|
| Scope | Account, region, flow log ID, monitored resource ID, interface inventory and examined dates |
| Lifetime | Creation time, any replacement or deactivation records, known configuration change times |
| Selection | Traffic type (accepted, rejected or both); explicit exclusions and observation question |
| Record format | Actual ordered custom field definition or confirmed default schema, text or Parquet representation |
| Aggregation | Configured maximum interval and relevant platform behavior |
| Delivery | Destination type and identifier, delivery status and errors, export time range, permissions and lost or unavailable material |

Delivery status is a contextual observation, not a certificate that every historical record arrived. Match the subscription identity and dates to the exported records; a current console screenshot cannot establish earlier configuration. AWS documents CloudWatch Logs, S3 and Data Firehose delivery in its [VPC Flow Logs overview](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html).

The [documented VPC limitations](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html) identify categories of traffic the service does not represent, including certain infrastructure services. Establish whether the question falls outside ordinary VPC Flow Logs coverage before examining a missing row. The defensive response to an uncovered question is to document the limitation and seek separately authorized corroborating evidence, **not** infer that the traffic never occurred.

## 3. Preserve original bytes and inspect the supplied format

Keep the supplied archive, log stream export and related metadata unchanged. Record received filenames, sizes, SHA-256 digests, transfer context, time of receipt and custody; keep examination copies separate. The [preservation record guide](/writing/build-an-evidence-preservation-record/) provides a reusable framework.

For example, if an approved export contains compressed files, preserve the compressed originals and hash them before inspection. Store decompressed and normalized records under different names with parent digest and tool version. Record the exact filter used to create a derivative. Do not feed untrusted log fields into executable commands.

The default subscription format corresponds to version 2. For custom formats preserve the actual ordering: a generic parser that treats a custom line as the default order can silently convert one field into another. An unavailable or non-applicable field may appear as a hyphen in text records. Do not convert it to numeric zero or silently remove the record.

| Field family | A defensible interpretation |
|---|---|
| Interface and direction | Observation point, interpreted with historical resource mapping |
| Source/destination and ports | A recorded tuple at that interface; selected address fields may represent translated or packet-level views |
| Action | Reported network treatment, accepted or rejected; not an application outcome |
| Bytes and packets | Aggregate transfer counts in the observed flow, not application-object contents |
| Start and end | Approximate bounding times for traffic within the observation, not exact session start/end |
| Logging status | Service's reported collection condition; separate from action |

When later-version custom formats include packet-level addresses, retain both those and ordinary source/destination fields. Do not infer a complete translation mapping from one address pair. A field version is schema provenance, not the version of a Linux host or a witness identity.

## 4. Separate traffic observations from collection quality

AWS uses capture intervals and then asynchronously transfers records to the destination. Its record documentation describes maxima of one or ten minutes depending on subscription configuration, shorter capture behavior for Nitro interfaces and typical but non-guaranteed delivery timing. It also explains the potential difference, up to roughly one minute, between record start/end values and packet observation timing.

For a review close to the requested interval boundary, use a documented collection margin based on those timing semantics, then keep the actual question interval separate. Do not rewrite record times to make adjacent flows align. Record export completion time and whether additional late records might arrive.

| Reported condition | Examination consequence |
|---|---|
| `OK` | The record reports normal logging; it is not proof of universal historic completeness. |
| `NODATA` | The service reports no traffic for that interface in the stated capture interval; preserve as a status observation, not a count of zero for every possible source. |
| `SKIPDATA` | The interval has an explicit missing-record warning; negative conclusions require particularly careful qualification. |
| Missing record or status | Establish whether the source had that field and interval, and whether export and retention were complete; otherwise an absence is unresolved. |

A positive observation can remain relevant while collection quality is poor. If a matching traffic record survives beside a skipped-record warning, preserve the positive record and explicitly qualify what cannot be enumerated. Do not discard all data merely because part of it is incomplete, and do not infer complete flow counts from the surviving rows.

## 5. Evaluate the synthetic decision fixture locally

Download the [training script](/assets/labs/vpc-flow-scope/review_flow_scope.py) and [observed transcript](/assets/labs/vpc-flow-scope/observed-run.txt). The self-contained script uses invented normalized fields, fictional interface labels, documentation-only IP ranges and artificial interval values. Its cases are a known-answer test of editorial decision categories, not actual AWS logs or a parser. The training query intentionally selects source and destination addresses, protocol, destination port and action without constraining the source port; it is not a complete five-tuple match.

From a new, local scratch directory containing only those downloads:

```sh
python3 --version
python3 review_flow_scope.py
```

The source script SHA-256 in the authoring run was:

```text
163579bbe0d283db993f23b89df3957b0754e48e8e3aedf6a1259a7fa40cee55
```

Actual selected output, December 28, 2026:

```text
Python 3.12.16 (Linux x86_64)
PASS matching_row: match_in_rows
PASS gap_with_positive: match_in_rows_scope_unresolved
PASS skipdata_only: absence_unresolved
PASS nodata_only: reported_nodata
PASS no_rows: absence_unresolved
PASS missing_destination: absence_unresolved
18/18 known-answer cases; no AWS requests
```

The paired runs returned byte-identical output. The SHA-256 of the script was unchanged. No production data, network traffic, credentials or cloud resources were used.

Two central assumptions are deliberately explicit in the fixture: the source scope has been independently reviewed and the supplied export is considered complete for the training task. The script cannot verify those assertions. It also uses a simplified overlap comparison, not the native AWS reconstruction of a capture window. The result `no_match_in_supplied_rows` asserts no more than the supplied training rows; it does not assert absence of a real flow.

To practice a review, copy the script under a different local filename, modify one invented training case and state the new expected result before running it. For instance, an added synthetic status warning should prevent an unqualified no-match conclusion. A discrepancy is a failed training check, not an instruction to change real monitoring equipment.

## 6. Report what can be supported

A concise scope-qualified finding might read as follows (illustrative wording, not case material):

> In the supplied export, one or more records met the stated address, interface, protocol, port and action criteria. These are aggregate network observations; the records do not establish an application response, a particular payload, or a person initiating the action.

For an unresolved negative finding, preserve the query definition and known collection gap. If another source is within approved scope, it may help answer a narrower question: a preserved load balancer or server request log can document application processing; resource inventory can document association at a point in time. Correlate with uncertainty rather than declaring sources independent when they originated in the same pipeline.

Before signing a technical review, record source files and their hashes, record interpretation, query definition, actual matched-row count, reviewed scope, known late/dropped material and corroboration. Clustered flow rows do not measure distinct users, sessions, actions or complete traffic volume. A missing record is not a universal negative.

## Primary references

Reviewed December 28, 2026:

- AWS, [VPC Flow Logs overview](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html) — purpose and delivery destinations.
- AWS, [Flow log records](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html) — format versions, aggregation, timestamp and field semantics.
- AWS, [Flow log limitations](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html) — observation limits and status coverage.
- AWS, [EC2 FlowLog API data model](https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_FlowLog.html) — subscription and delivery provenance.
