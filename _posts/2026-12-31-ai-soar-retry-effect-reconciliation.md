---
title: 'AI-assisted incident response: reconcile SOAR retries with independent outcome receipts'
seo_title: 'AI SOAR Evidence: Retry, Redrive and Outcome Reconciliation'
description: Review an AI-proposed incident workflow retry using version-bound approvals, independent outcome records and
  a closed seven-case known-answer exercise.
slug: ai-soar-retry-effect-reconciliation
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0101
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-soar-retry-effect-reconciliation/
content_type: Technical Guides
format: Reproducible lab
topics:
- AI-assisted security
- Incident response
- Evidence quality
- Logging and monitoring
tools:
- Python
- Evidence worksheet
platforms:
- Cross-platform
- AWS
artifact_types:
- Workflow execution record
- Approval record
- Attempt receipt
- Independent outcome evidence
filesystems: []
methods:
- State verification
- Outcome reconciliation
- Known-answer validation
level: Intermediate
use_cases:
- Defensive security engineering
- Evidence review
- Examiner training
version_scope: AWS Step Functions Standard workflow redrive and retry documentation, reviewed December 31, 2026, as one illustrative
  platform reference; NIST SP 800-61 Rev. 3 (April 2025); CPython 3.12.16 teaching model.
execution_status: Seven closed synthetic review decisions executed twice with byte-identical output. No workflow engine, cloud
  service, model, actual incident, action, replay, configuration change or service-side execution was performed.
prerequisites:
- Evidence preservation
- Basic workflow and timeout concepts
- Python 3.12 for the closed exercise
related:
- ai-agent-least-privilege-approval-controls
- ai-incident-evidence-action-reconstruction
- ai-soc-alert-enrichment-case-promotion-evidence
- forensic-finding-reproduction-record
ai_pillar: Security with AI
series_id: D11
content_sha256: 8268b46c575a685e6ad1c239358dde869cf224fe87656fa6d0abca259eb46868
---

A security orchestration, automation and response workflow receives an error. An AI assistant recommends retrying a task because it believes the task did not complete. The error, however, may have interrupted the acknowledgment rather than the work itself. A repeated request can create a duplicate effect; a revised workflow can also make an earlier approval inapplicable.

This lesson is about review and evidence reconciliation after an uncertain workflow outcome. It concerns fictional training records for a proposed documentary task; it does not perform containment, account actions, network operations or actual retries. Human approval and the receiving system's independent authorization remain necessary for any real action.

## 1. Separate the workflow from its target

[NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final) integrates incident response with the broader cybersecurity risk-management process. Its guidance is not a universal specification for orchestration execution semantics. Each workflow engine has its own behavior and so does each downstream receiving service.

For a concrete platform example, the [AWS Step Functions error-handling documentation](https://docs.aws.amazon.com/step-functions/latest/dg/concepts-error-handling.html) describes configurable retries for task and other state types. The [Standard workflow redrive documentation](https://docs.aws.amazon.com/step-functions/latest/dg/redrive-executions.html) describes retaining successful step results and resuming unsuccessful execution steps using the original execution's definition. State-specific behavior differs; some exceptional branches can rerun, and documented retry counts may reset on redrive. These are execution-engine facts, not proof that each downstream side effect occurred once or at all. Other engines can implement different semantics.

An approval associated with one workflow state may not authorize a replay under different inputs, effective policy, target scope, time or underlying service state. Conversely, the original workflow definition may remain in use after its alias points to a newer definition. A reviewer needs the definition associated with that execution, not simply the one currently displayed by the administrative interface.

Track at least four logically distinct identities:

| Identity | Example use |
| --- | --- |
| Approved intent and revision | Defines the documentary task, authorized scope and conditions |
| Workflow execution | Associates a particular workflow version and input set with an execution history |
| Attempt identity | Distinguishes each issued or repeated request within the execution |
| Independent outcome evidence | Identifies a validated receiving-side record of a completed, absent or unresolved effect |

An idempotency design may associate retries with one logical operation so a receiver can detect repeats, but merely putting a token in the workflow log does not prove receiver behavior. Review how the authorized receiver interprets and stores that identifier, how long its record is retained and how the final state is verified. The teaching exercise does not implement idempotency.

## 2. Review an uncertain receipt

Use an invented documentary task: add a reviewed classification to a synthetic catalog that contains no actual records. A task's request and its reported effect occupy separate rows. If the workflow logged a timeout, a reviewer should not conclude either "failed before effect" or "effect committed" from that row alone. Seek the independently available receiving-side receipt or authorized confirmation of state. Record the receipt's provenance, correlation identity, coverage and timestamp.

An observed desired state is not by itself proof that this task produced it. Other approved work might have created the same state. Likewise, an absent receipt does not establish no effect if the receipt export was incomplete or retained briefly. A reliable review should retain an indeterminate category.

When independent observations prove the actual effect and align with a trusted receipt, record the confirmed effect rather than replaying the task. When evidence is missing or conflicting, hold and escalate to an authorized owner. When the state and absence of effect are established and the exact approval still applies, the record may be eligible for human review of a retry; it is never automatically a new authorization.

## 3. Closed known-answer exercise

The following program is a deliberately narrow review-only logic model using synthetic approval revisions, state labels and receipts. It neither executes nor schedules a workflow; there is no target or external communication. Copy it into a disposable directory and run it with Python 3.12.

```python
# Review-only synthetic decisions. No workflow, target, API or side effect.
def decide(approval, revision, target_state, receipt):
    if approval != revision:
        return "re-review-revision"
    if receipt == "committed" and target_state == "confirmed":
        return "record-confirmed"
    if receipt != "none" or target_state != "unchanged-verified":
        return "hold-for-reconciliation"
    return "eligible-for-human-review"

cases = [
    ("same-revision-confirmed", "v2", "v2", "confirmed", "committed", "record-confirmed"),
    ("ack-lost-state-unknown", "v2", "v2", "unknown", "none", "hold-for-reconciliation"),
    ("ack-lost-effect-observed", "v2", "v2", "confirmed", "none", "hold-for-reconciliation"),
    ("receipt-conflicts", "v2", "v2", "unchanged-verified", "committed", "hold-for-reconciliation"),
    ("revision-changed", "v1", "v2", "unchanged-verified", "none", "re-review-revision"),
    ("explicit-indeterminate", "v2", "v2", "unchanged-verified", "indeterminate", "hold-for-reconciliation"),
    ("no-effect-verified", "v2", "v2", "unchanged-verified", "none", "eligible-for-human-review"),
]
for name, approval, revision, state, receipt, expected in cases:
    observed = decide(approval, revision, state, receipt)
    assert observed == expected, (name, observed, expected)
    print(f"{name}: {observed}")
print(f"{len(cases)}/{len(cases)} synthetic known-answer checks passed")
```

Actual output from each of two local CPython 3.12.16 runs:

```text
same-revision-confirmed: record-confirmed
ack-lost-state-unknown: hold-for-reconciliation
ack-lost-effect-observed: hold-for-reconciliation
receipt-conflicts: hold-for-reconciliation
revision-changed: re-review-revision
explicit-indeterminate: hold-for-reconciliation
no-effect-verified: eligible-for-human-review
7/7 synthetic known-answer checks passed
```

This policy is conservative. A mismatched revision always triggers re-review, even if a receipt seems to establish completion. That disposition does not erase the receipt or the observation of state; retain those facts while reviewing authorization. The labels "none" and "unchanged-verified" are controlled fixture states: the latter explicitly assumes independent positive evidence of unchanged state and adequate coverage. Missing state evidence must not be translated to this value.

In a separate exercise, write the expected disposition for a new fictional case before running a changed fixture. For example, a reviewed revision matches, but the receipt and independently observed state disagree. The disposition should hold pending independent reconciliation, not choose the most confident source. No code change or operational execution is necessary to reason about that result.

## 4. Build a review worksheet

A repeatable review distinguishes observed facts, the assistant's recommendation and the approval decision. Retain these fields for each proposed action from existing authorized records:

- Incident or training scope, approved task identity, exact policy and approval revision; note missing authorization.
- Workflow definition/execution identity, relevant state and attempt references; record the engine and version-specific retry/redrive settings.
- Original request representation or protected pointer, delivery and response status; preserve errors without converting them into effects.
- Trusted receiving-side outcome and state evidence, coverage intervals, independent timestamps and uncertainty.
- Proposed decision, analyst disposition, authorized reviewer and conditions for safe continuation, suspension or escalation.

Work on minimized copies. Redact confidential payloads as authorized and preserve the provenance of that transformation. Protect incident records; do not send them to a public AI service or expose credentials in logs. Use the [finding-level reproducibility guide](/writing/forensic-finding-reproduction-record/) to structure each review conclusion and its evidence references.

If the workflow platform or receiver cannot supply adequate receipts, the decision remains unresolved. A future automation design may improve the independent record, but it should not rewrite earlier history. Review changes through the authorized owner with a narrowly scoped rollback plan, testing only in a separately approved disposable environment. Do not execute or redrive production workflows for this lesson.

## Sources and limitations

- [AWS Step Functions: error handling](https://docs.aws.amazon.com/step-functions/latest/dg/concepts-error-handling.html) and [redrive behavior](https://docs.aws.amazon.com/step-functions/latest/dg/redrive-executions.html), reviewed December 31, 2026.
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final), April 2025 (risk-management context).

Seven scripted known answers were checked in two processes. No AI assistant, cloud state machine, replay semantics, concurrency, receiver, incident or protective action was tested. This logic is a teaching reference, not deployable workflow policy and not evidence of authorization or exactly-once effects.
