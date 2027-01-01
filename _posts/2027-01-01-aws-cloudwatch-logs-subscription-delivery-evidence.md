---
title: 'CloudWatch Logs subscription evidence: forwarding counts do not establish
  durable destination coverage'
seo_title: 'CloudWatch Logs Forensics: Forwarding and Destination Coverage'
description: Reconcile a scoped CloudWatch Logs source inventory with normalized destination
  receipts; identify missing, repeated and unexpected keys using ten synthetic cases.
slug: aws-cloudwatch-logs-subscription-delivery-evidence
permalink: /writing/aws-cloudwatch-logs-subscription-delivery-evidence/
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
doc_id: WW-F-A-0238
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Cloud evidence
- AWS
- Logging
- Evidence quality
tools:
- Amazon CloudWatch Logs
- Amazon Kinesis Data Streams
- Python
platforms:
- AWS
- Cloud
artifact_types:
- Subscription filter record
- Source log inventory
- Forwarding metrics
- Destination receipt
filesystems: []
methods:
- Inventory reconciliation
- Scope verification
- Known-answer fixture validation
level: Intermediate
use_cases:
- Cloud logging incident review
- SIEM ingestion quality
- Examiner training
version_scope: AWS CloudWatch Logs subscription documentation and metric definitions,
  read January 1, 2027; traditional log-group subscription to Kinesis Data Streams,
  excluding OTLP. CPython 3.12.16 offline.
execution_status: 10 closed synthetic known-answer checks passed twice with identical
  output in CPython 3.12.16. No native vendor service, network, actual record, performance
  or production operation tested.
prerequisites:
- Log ingestion and filtering basics
- Authorized source and destination exports
- Disposable local Python environment
related:
- aws-vpc-flow-log-evidence-scope
- google-cloud-audit-log-coverage
- kafka-compacted-log-offset-evidence
- sqlite-join-cardinality-evidence
content_sha256: ac1133034a179f612d6bff3700dd2150201d13713422e667cb04a4e2d9efeaa9
---

When an investigator requests a log event from a destination index that is populated by a CloudWatch Logs subscription, an empty search result can mean that the source never recorded the event, the filter excluded it, forwarding was delayed or failed, destination processing changed or discarded it, or the index query excluded it. The architecture requires more than a chart of forwarded-event volume to establish coverage.

This guide focuses on traditional CloudWatch Logs group-level subscriptions to Kinesis Data Streams as documented in AWS's [subscription filter guide](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/SubscriptionFilters.html). It does not generalize the same failure handling to every destination, especially OTLP-specific subscriptions whose documented handling differs. It reviews already authorized exports only and performs no requests to AWS, changes to filters, live data collection or delivery replays.

## 1. Establish the actual subscription scope for the interval

Retain the approved source inventory with the correct AWS account and Region context, log group and stream identity, event and ingestion timestamp fields available, source retention and export scope. Separately preserve applicable subscription filter definitions and their time-bounded change history. Current filter presence says nothing by itself about whether that version applied when the event was ingested. Where centralized logging or metadata transformation is present, retain the associated fields and mapping evidence, and do not assume arbitrary event ID strings are globally unique across all source namespaces.

AWS documentation describes selecting eligible events with a subscription filter and forwarding them to a destination. With log transformations, filter behavior can depend on whether matching is against the transformed version. Review actual configuration and documented feature behavior rather than selecting matches based on the shape of the final parsed index document.

The evidence chain should identify these stages independently:

| Stage | Typical evidence to request within authorized scope | Limitation |
| --- | --- | --- |
| Source ingestion | Approved native event export and scope/retention metadata | Does not prove all activity was logged |
| Filter eligibility | Versioned filter and relevant transformation state | Cannot establish the historical result if state or inputs are absent |
| Subscription forwarding | Relevant service diagnostics and aggregate metrics | Does not uniquely identify every received event |
| Destination receipt | Authorized stream-consumer receipts or preserved destination records | Does not establish permanent indexing or exact payload equality |
| Durable indexed artifact | Destination document identity, transformation lineage and approved query/export receipts | Contains only the searched and retained projection |

A source event and a transformed destination document can differ byte-for-byte by design. Keep both when possible and record the match basis and transformations. A derivative inventory must link back to original authorized record references rather than replace them.

## 2. Qualify error windows, not just overall health

The [AWS subscription overview](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Subscriptions.html) documents a bounded retry interval for retryable destination-service errors, and different handling for non-retryable errors such as missing destination resources or access errors. For conventional destination errors in scope here, a retryable delivery can remain pending for up to 24 hours; certain non-retryable errors can disable forwarding temporarily for up to ten minutes and events during that disabled period can be skipped. In the Kinesis example, throttled deliveries that remain unsuccessful after the documented retry window are discarded. These service semantics are not evidence that a given incident had exactly that sequence or duration; actual error class, destination and historical receipts are required.

A metric period with errors may include retries and outcomes that are not yet terminal. Likewise, a metric period without errors may be outside the desired filter, account, Region or observation interval. Preserve time basis and collection completeness. Extend the review window appropriately to include potentially delayed delivery and destination processing, without assuming a delay alone caused a specific missing record.

This review avoids modifying a subscription, re-sending any data or altering retention. A production configuration change would create a new state not interchangeable with the historical evidence.

## 3. Do not subtract unrelated aggregate counters

The [CloudWatch Logs metric documentation](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CloudWatch-Logs-Monitoring-CloudWatch-Metrics.html) distinguishes source-upload events, events forwarded, forwarding errors and throttling. It also specifies dimensions including log group, filter and destination types and a separate account-policy level context. Source bytes and forwarded bytes even use different compressed versus uncompressed representations.

An evidence inventory cannot compute a per-message loss count merely by subtracting uploaded events from forwarded events or subtracting errors from the forwarded total. Filter eligibility changes the denominator; different metric dimensions and periods need reconciliation. Retries and batching further limit inferences from aggregate counts. An incoming count of 100 versus a forwarded count of 80 does not by itself imply 20 lost records. Similarly, matching aggregate totals could conceal different key membership, repeat receipt observations or unrelated scope.

Use authorized metric data as a bounded time-window health and discrepancy signal to guide review of event-level evidence. Keep metric namespace, dimensions, period, statistic, retrieval time, scope and missing periods with the report. A dashboard plot must not be presented as an event-level lineage table.

## 4. Compare actual identity sets if available

Assume a fictional scope A has source keys a and b, with b not eligible for the filter, while another source scope B has a separate record with identifier a. The intended comparison keys are (A,a) and (B,a). A destination inventory containing (A,a) and (A,b) has the same row count as the expected set of two, but it contains an unexpected filtered record and lacks the record from B.

Use the composite source identity, verify whether retransmitted batches create repeated destination observations, distinguish unique event identity from document identity, and report ambiguous mappings. Repeat keys can reflect duplicates, retries or repeated export capture; they do not by themselves identify the cause. Define the destination cutoff time and retained/indexed projection separately. Where event identity is transformed or absent, the reconciliation may require corroborating field comparisons or remain unqualified; a hash of arbitrary text is not guaranteed to identify a unique event.

## Reproduce the closed teaching exercise

- [Teaching script](/assets/labs/cloudwatch-subscription-reconcile/check_coverage.py)
- [Observed output](/assets/labs/cloudwatch-subscription-reconcile/observed-run.txt)
- [Instructions and scope](/assets/labs/cloudwatch-subscription-reconcile/README.md)
- [SHA-256 manifest](/assets/labs/cloudwatch-subscription-reconcile/SHA256SUMS)

In a disposable local directory, save the four linked files, inspect the script, and verify the three listed hashes. The script uses only the Python standard library and fixed in-memory synthetic inputs.

```sh
sha256sum --check SHA256SUMS
python3 check_coverage.py
```

Actual captured stdout from CPython 3.12.16 (repeated identically):

```text
match with filtered source: ('inventories-match', (), (), ())
missing one: ('review-required', (('B', 'item-1'),), (), ())
unexpected filtered row: ('review-required', (), (('A', 'item-2'),), ())
repeat destination: ('review-required', (), (), (('A', 'item-1'),))
equal counts unequal membership: ('review-required', (('B', 'item-1'),), (('A', 'item-2'),), ())
same label other namespace: ('review-required', (('A', 'item-1'),), (), ())
partial source: ('scope-incomplete', (), (), ())
partial destination: ('scope-incomplete', (), (), ())
ambiguous source key: ('ambiguous-source-identity', (), (), ())
empty admitted set: ('inventories-match', (), (), ())
PASS 10 known-answer checks
```

The script does not use real records, credentials, networks or a running service. Matching its known answers checks the stated educational normalization and reconciliation logic, not the correctness of a vendor's implementation, a specific policy deployment or the completeness of any real evidence. The manifest verifies the listed file bytes; it is not itself proof of origin.


The script takes source records with stipulated eligibility and complete-inventory flags plus a synthetic destination list. It reports missing, additional and repeated normalized identity keys. Partial inventories yield a scope-incomplete result; their empty tuples do not establish completeness. Equal key membership does not establish payload equality, filter correctness or permanent availability. No CloudWatch request, Kinesis delivery, CloudWatch metric query or SIEM indexing operation was performed.

## Record a bounded finding

Retain exact source and destination export hashes, source identity construction, filter and transformation versions, eligibility basis, time windows, metrics and errors. Distinguish a missing key **in the scoped destination inventory** from failure to log, failure to forward or failure to persist. If relevant payload and processing receipts are absent, leave the causal assignment unresolved. Do not equate an absent destination row with absence of user or system activity.

## Sources

- AWS, [Real-time processing of log data with subscriptions](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/Subscriptions.html), destination-specific error and filtering scope.
- AWS, [Log group-level subscription filters](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/SubscriptionFilters.html), Kinesis delivery and retry context.
- AWS, [Monitoring with CloudWatch metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CloudWatch-Logs-Monitoring-CloudWatch-Metrics.html), event and byte counts and dimensions.

Primary documentation reviewed January 1, 2027; only the inert normalized inventory exercise was executed.
