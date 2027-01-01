---
title: 'RabbitMQ evidence: separate publisher confirmation, consumer acknowledgment
  and durable effects'
seo_title: 'RabbitMQ Forensics: Confirm, Acknowledgment and Commit Scope'
description: Qualify RabbitMQ AMQP 0-9-1 confirms, channel-scoped delivery tags and
  application effect receipts with eleven offline checks.
slug: rabbitmq-publisher-consumer-ack-evidence
permalink: /writing/rabbitmq-publisher-consumer-ack-evidence/
date: '2027-01-01T23:06:00Z'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T23:06:00Z'
version: '1.0'
doc_id: WW-F-A-0242
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Application evidence
- Message queues
- Evidence quality
- Logging
tools:
- RabbitMQ
- AMQP 0-9-1
- Python
platforms:
- Cross-platform
artifact_types:
- Publisher confirm
- Mandatory return
- Consumer acknowledgment
- Application effect receipt
filesystems: []
methods:
- Receipt-chain reconciliation
- Identity correlation
- Known-answer fixture validation
level: Intermediate
use_cases:
- Message pipeline incident review
- Business transaction reconciliation
- Examiner training
version_scope: RabbitMQ 4.2 documentation, AMQP 0-9-1 consumer acknowledgments and
  publisher confirms; CPython 3.12.16 offline.
execution_status: 11 closed synthetic known-answer checks passed twice with identical
  output in CPython 3.12.16. No native vendor service, network, actual record, performance
  or production operation tested.
prerequisites:
- Messaging broker basics
- Authorized exported receipts
- Disposable local Python environment
related:
- kafka-compacted-log-offset-evidence
- postgresql-logical-replication-projection-evidence
- smtp-delivery-status-recipient-action-evidence
- sqlite-join-cardinality-evidence
content_sha256: 1f139f34819f10ac797533accff6eabce9a107b4ae6b7e46ab307a865b777eba
---

A publisher receives a positive broker confirmation; a consumer logs an acknowledgment; a downstream database shows no corresponding business record. These are distinct boundaries rather than contradictory evidence by default. RabbitMQ messaging receipt evidence can establish narrow outcomes at each interface, but an application effect must be verified against its own authorized record.

This guide uses RabbitMQ 4.2's documented AMQP 0-9-1 semantics. It does not connect to a broker, publish an event, alter a queue or replay an operation. Work from preserved, approved receipt exports, with identifiers reduced to authorized scope. The examples and downloadable worksheet contain invented rows.

## 1. Identify the interaction before interpreting the acknowledgment

The [RabbitMQ 4.2 confirmations guide](https://www.rabbitmq.com/docs/4.2/confirms) distinguishes broker-to-publisher confirmations from consumer-to-broker delivery acknowledgments. Even where an exported representation uses the same method name, the two directions refer to different operations and number sequences. A TCP connection state is a third, still narrower kind of evidence.

| Evidence source | Supported receipt interpretation | It does not independently establish |
| --- | --- | --- |
| Publishing application called its publishing API | Local submission attempt | Broker receipt or acceptance |
| Positive publisher confirmation in confirm mode | Broker handled the publication under applicable routing and queue semantics | A consumer got the message |
| Consumer delivery receipt | A specified delivery was reported to a consumer | Durable business processing |
| Consumer positive acknowledgment | Consumer-to-broker settlement instruction | Correct ordering of commit and acknowledgment or business success |
| Downstream transaction receipt | A specified operation/effect in the destination source | Which precise delivery produced it without an independent join |

A confirmation has qualified persistence semantics. For example, the documentation ties positive confirmation for persistent messages routed to durable queues to persistence and describes quorum queue acceptance in terms of replica confirmation to a leader. However, the fact that a message was **confirmed** is not proof that it was **routed**. For unroutable publications, the broker can also confirm after the routing result is empty. For mandatory unroutable messages the return is sent before the confirmation. Preserve both records and the publishing configuration, especially when attempting to explain a missing downstream row. A return receipt from that particular publication supports the routing outcome without erasing the observed positive confirmation.

A consumer using automatic acknowledgment differs from one sending explicit settlement after its processing. The receipt export must state the mode. A broker considers the delivery handled upon sending it in automatic mode; in manual mode a client can send an explicit acknowledgment. Do not infer how a consumer is coded from the configured acknowledgment mode alone.

## 2. Join delivery tags within an instance, not across the estate

The delivery identifier in this protocol is scoped to the channel. Distinguish the connection instance or reconnect epoch, channel instance, and direction. A channel number alone can be reused as connections change. Consumer identifier, virtual host and queue may further contextualize delivery rows; their names are not substitutes for instance identity.

The positive acknowledgment can cover one delivery or outstanding deliveries through a specified tag when its multiple flag is set. Retain the original tag, flag and known outstanding-delivery scope. A common retrospective error is to assign a batch acknowledgment to every stored message with a small numeric tag, across several channels. This is invalid even when the timestamps seem close. Acknowledgments lacking their necessary channel or outstanding-delivery context may remain ambiguous.

For instance, two invented consumers both have channel index 7 and delivery tag 3, but one is on connection epoch A and one is on B. A positive acknowledgment for A must not mark B settled. A batch acknowledgment through tag 5 on A can cover its already identified outstanding tag 3, but a tag-5 single acknowledgment does not. This toy case excludes the separate tag-zero convention and does not model the broker's actual outstanding-set state transitions.

## 3. Preserve rejection, redelivery and application effects separately

A negative acknowledgment or rejection can indicate requeueing, rejection without requeue, or downstream dead-letter behavior depending on the receipt and configuration. Preserve the requeue flag and relevant configured behavior, rather than labeling every failure a dropped message. When a channel or connection closes with unsettled manually acknowledged deliveries, requeueing can occur; repeated deliveries need correlation to application-level identifier evidence. A redelivery marker is a delivery-history clue, not a reliable count of processing attempts. RabbitMQ's [4.2 reliability guide](https://www.rabbitmq.com/docs/4.2/reliability) describes the role of application-level safety and retransmission.

In an approved data pipeline investigation, preserve application identifiers from independent records, hashes or exact field comparisons as appropriate, and a downstream commit or effect result. An application-provided message ID may be reused or absent. A repeated payload may legitimately describe repeated operations. Establish the intended identity and versioning scheme before deduplicating.

Imagine a receipt shows a consumer produced a commit for fictional business key B7, but the corresponding acknowledgment is missing. Do not infer just from this absence that the consumer did not process B7, or from the commit that the broker received settlement. There may be multiple consumers, delayed logging or coverage gaps. In a different classroom example the consumer acknowledged a message but the transaction rolled back; this may indicate application logic or receipt association warrants review, not that a particular person acted incorrectly.

## 4. Build a defensible review table

For authorized exports, preserve per-source clock coverage and filter scope. Construct immutable input references and a derivative table containing:

- Publishing interaction identity: local submission ID, connection/channel epoch, confirm sequence, return status and known routing context.
- Consumer interaction identity: connection/channel epoch, queue, delivery tag, mode, outstanding membership and acknowledgment type, flag and requeue status if present.
- Application outcome identity: operation reference, commit or rollback scope, durable destination, correlation evidence and output hash.
- Unmatched rows, ambiguous joins, missing boundaries and contradictory observations.

The table should show one-to-many relationships where batch confirms, multiple settlements or independently repeated business effects occur. Avoid a left join that hides unmatched destination entries, and examine [join cardinality](/writing/sqlite-join-cardinality-evidence/) when producing a normalized derivative. Cross-source timestamps need independent clock interpretation; no column intrinsically supplies a global transaction order.

## Reproduce the closed teaching exercise

- [Teaching script](/assets/labs/rabbitmq-receipt-scope/check_receipts.py)
- [Observed output](/assets/labs/rabbitmq-receipt-scope/observed-run.txt)
- [Instructions and scope](/assets/labs/rabbitmq-receipt-scope/README.md)
- [SHA-256 manifest](/assets/labs/rabbitmq-receipt-scope/SHA256SUMS)

In a disposable local directory, save the four linked files, inspect the script, and verify the three listed hashes. The script uses only the Python standard library and fixed in-memory synthetic inputs.

```sh
sha256sum --check SHA256SUMS
python3 check_receipts.py
```

Actual captured stdout from CPython 3.12.16 (repeated identically):

```text
publish-only: positive-confirm / unobserved / unobserved
return-and-confirm: unroutable-return-observed+positive-confirm / unobserved / unobserved
consumer-only: unobserved / positive-ack / unobserved
separate-effect: positive-confirm / positive-ack / commit-receipt
wrong-epoch: unobserved / ack-not-correlated / unobserved
wrong-single-tag: unobserved / ack-not-correlated / unobserved
covered-range: unobserved / positive-ack / unobserved
range-below-delivery: unobserved / ack-not-correlated / unobserved
already-settled: unobserved / ack-not-correlated / unobserved
negative-requeue: unobserved / negative-requeue / unobserved
effect-without-ack: unobserved / unobserved / commit-receipt
PASS 11 known-answer checks
```

The script does not use real records, credentials, networks or a running service. Matching its known answers checks the stated educational normalization and reconciliation logic, not the correctness of a vendor's implementation, a specific policy deployment or the completeness of any real evidence. The manifest verifies the listed file bytes; it is not itself proof of origin.


The fixture receives pre-normalized evidence rows, not AMQP frames. It evaluates one stipulated outstanding nonzero delivery per case. It distinguishes a mandatory return with a positive confirm, wrong connection epoch, single versus ranged settlement, and separate effect receipt. It cannot infer actual queue membership, native message persistence, redelivery count or transactional execution from its inputs.

## Report limits

Retain the exact broker/client versions, mode, route evidence, acknowledgment scope and independent effect receipt provenance. A suitable finding can describe which publication was confirmed, which delivery settlement was reported, and which separately verified effect receipt was associated under the documented identity method. It cannot guarantee exactly-once application execution, that every message was retained, or that one individual performed an action based on a channel label. Scope unknowns explicitly; do not make new broker operations to resolve them within a read-only examination.

## Sources

- RabbitMQ, [4.2 Consumer Acknowledgements and Publisher Confirms](https://www.rabbitmq.com/docs/4.2/confirms), sections on acknowledgment identity, range settlement, requeueing and publisher-confirm receipt timing.
- RabbitMQ, [4.2 Reliability and Data Safety](https://www.rabbitmq.com/docs/4.2/reliability), application-level data safety and failure boundaries.

Documentation reviewed January 1, 2027. No native broker or client behavior was tested.
