---
title: 'AI inference security: verify request, concurrency and reservation limits independently'
seo_title: 'AI API Security: Inference Limits and Reservation Evidence'
description: Review inference admission, token reservations, concurrency and budget accounting with a bounded offline known-answer
  exercise.
slug: ai-inference-request-budget-evidence
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0098
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-inference-request-budget-evidence/
content_type: Technical Guides
format: Reproducible lab
topics:
- AI security
- Application security
- Logging and monitoring
- Evidence quality
tools:
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Admission decision
- Budget ledger
- Request receipt
- Usage reconciliation
filesystems: []
methods:
- Scope assessment
- Resource accounting
- Known-answer validation
level: Intermediate
use_cases:
- Defensive security engineering
- Evidence review
- Examiner training
version_scope: OWASP API Security Top 10 2023, API4, reviewed December 31, 2026. Platform-neutral teaching policy; CPython
  3.12.16 (no inference runtime).
execution_status: Ten arithmetic known-answer checks executed in two local CPython processes with byte-identical output. No
  inference API, model, tokenizer, scheduler, account, traffic generation, cost, performance or live system tested.
prerequisites:
- Basic API architecture
- Resource limit concepts
- Python 3.12 for the closed exercise
related:
- ai-application-threat-model-trust-boundaries
- ai-workload-identity-access-review-kubernetes
- ai-agent-least-privilege-approval-controls
- build-an-evidence-preservation-record
ai_pillar: Security of AI
series_id: A12
content_sha256: b99dacf967aece8e058daa2ed67b436b613eb07f16a4ab40c3aef4760d102dfc
---

A service may authenticate every inference request correctly and still lack a dependable resource boundary. A chatbot request is not a constant-cost operation: one call may contain several items, reserve response capacity, enter a queue or create a downstream task. A successful admission response proves only that one boundary accepted the request. It does not establish that memory, a tenant's reservation allowance or service cost was independently controlled.

This reference concerns evidence for a protective admission design. It does not assess an external model provider, estimate cost or prescribe an operational load test. The exercise models an intentionally simplified token-equivalent reservation ledger in memory, with no network or model access.

## 1. Identify independently enforced limits

OWASP's [API4:2023 Unrestricted Resource Consumption](https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption/) identifies several resource-control dimensions, including time, memory, operation counts and service-provider spending. It is broader than an inference service specification. Use that guidance to identify where your service's own accounting has to exist.

| Boundary | Evidence to reconcile |
| --- | --- |
| API authentication | Independently established calling identity, approved tenant and invoked route |
| Request admission | Received request size and item count, input-unit measurement method, output reservation and policy revision |
| Tenant allowance | Authoritative reservation state and the atomic admission decision, not the assistant's reported usage |
| Executor | Accepted work identity, lifecycle status, cancellation receipt and actual resource counters where available |
| Completion | Measured usage, reservation adjustments, “unknown” amounts awaiting reconciliation and final decision identity |

Request count, token count, elapsed time and accelerator occupancy have different units. Keep them separate. Model, tokenizer, batching implementation and output limits affect what a token allowance means; tokens are not an interchangeable measure of cost or accelerator time. A request that consumes no tokens might still incur other work. An authorization control cannot depend on a language model claiming that its own output is short or cheap.

Define hard limits and advisory thresholds separately. A UI warning may help human reviewers but is not proof of enforcement at the admission or execution boundary. A queue policy might protect worker capacity but fail to bound tenant demand if there is no reservation before enqueuing.

## 2. Plan for work that is admitted but unfinished

Consider a fictional local policy that admits at most two active requests per tenant, four items per request, 1,000 input units per item, 500 reserved output units per item and 5,000 total outstanding-plus-used units per window. The teaching policy accepts only positive inputs and output reservations; check your actual service semantics, which may differ. Every item in this tiny model has identical unit counts. The numbers are invented, not recommended production limits.

The calculus is deliberately conservative: a new request reserves the number of items times its sum of input and prospective output units. A trusted reservation ledger has to reserve the full amount before dispatch; otherwise overlapping decisions can both read a stale available balance and oversubscribe the same allowance. The exercise tests a single decision against an immutable snapshot. It cannot verify concurrent updates.

For any deployed design, document what counts against an active-work limit: queued, executing, awaiting cancellation confirmation, or only some of those states. Define when a reservation can be released, who reports amount consumed and how unknown completion affects future decisions. Never infer zero consumption from a missing receipt.

If the accounting store is unavailable, decide and explicitly authorize a documented safe fallback mode. A hold/reject disposition may be appropriate for an elevated-risk route. Do not silently replace missing accounting state with an unbounded allowance. User-facing failure status and internal diagnostic records should distinguish a limit decision, malformed input, accounting unavailability and actual execution failure.

## 3. Reproducible arithmetic check

For the closed exercise, copy the following complete Python program into a disposable working directory. Run it with Python 3.12. It performs no file, network or model operation. The values are trusted typed fixture fields only; it is not an input-validation or concurrency implementation.

```python
# Local arithmetic model only. No network, API call, model, credentials or scheduler.
from dataclasses import dataclass
@dataclass(frozen=True)
class Request:
    inputs: int
    reserved_output: int
    batch: int
    already_reserved: int
    active: int
    budget_known: bool = True

def admit(r):
    if not r.budget_known:
        return "unknown"
    if min(r.inputs, r.reserved_output, r.batch) < 1 or min(r.already_reserved, r.active) < 0:
        return "invalid"
    if r.batch > 4:
        return "batch-limit"
    if r.inputs > 1000 or r.reserved_output > 500:
        return "per-item-limit"
    if r.active >= 2:
        return "concurrency-limit"
    if r.already_reserved + r.batch * (r.inputs + r.reserved_output) > 5000:
        return "window-budget"
    return "admissible-in-model"

cases = [
    ("single-under-budget", Request(800, 200, 1, 0, 0), "admissible-in-model"),
    ("exact-window", Request(500, 500, 4, 1000, 1), "admissible-in-model"),
    ("over-window-by-one", Request(500, 500, 4, 1001, 1), "window-budget"),
    ("unknown-budget", Request(500, 100, 1, 0, 0, False), "unknown"),
    ("batch-cap", Request(100, 100, 5, 0, 0), "batch-limit"),
    ("input-cap", Request(1001, 100, 1, 0, 0), "per-item-limit"),
    ("output-cap", Request(100, 501, 1, 0, 0), "per-item-limit"),
    ("two-active", Request(100, 100, 1, 0, 2), "concurrency-limit"),
    ("invalid-negative-reservation", Request(100, 100, 1, -1, 0), "invalid"),
    ("invalid-zero", Request(100, 0, 1, 0, 0), "invalid"),
]
for name, request, expected in cases:
    observed = admit(request)
    assert observed == expected, (name, observed, expected)
    print(f"{name}: {observed}")
print(f"{len(cases)}/{len(cases)} synthetic known-answer checks passed")
```

Actual local output from both invocations on CPython 3.12.16:

```text
single-under-budget: admissible-in-model
exact-window: admissible-in-model
over-window-by-one: window-budget
unknown-budget: unknown
batch-cap: batch-limit
input-cap: per-item-limit
output-cap: per-item-limit
two-active: concurrency-limit
invalid-negative-reservation: invalid
invalid-zero: invalid
10/10 synthetic known-answer checks passed
```

The exact-window case reserves four groups of 1,000 units on top of the existing 1,000, yielding 5,000. In the next case, a single additional outstanding unit changes the reference verdict to a budget hold. The case with an unknown budget cannot be classified as under the limit. Case ordering affects the reported first reason if several limits are exceeded; the teaching function does not assert that later reasons are absent.

An independent reviewer can change one small integer in a copy of the fixture, calculate the expected result on paper first and run the test. Keep the expected verdict separate from implementation. A failed assertion calls for inspecting arithmetic or policy definitions, not modifying the expected result merely to get a green check.

## 4. Qualify the production evidence separately

For an authorized review of existing deployment records, request a minimized export of the route configuration, active policy version, counter/queue scope, accepted and rejected decision receipts, reservation ledger and completion accounting. Exclude payloads, secrets, customer content and unnecessary identities. Reconcile per-window accounting using common identifiers and the source time basis; do not join only on a displayed model name.

| Reported state | What must additionally be established |
| --- | --- |
| Request rejected before dispatch | Correlate rejection with independent dispatch evidence covering the same request |
| Request admitted | Verify reservation was recorded for the right tenant/window and matched that request |
| Client saw a timeout | Distinguish request timeout from confirmed executor cancellation |
| Allowance returned to ledger | Confirm the corresponding completed or reconciled work state and actual adjustment |
| Usage dashboard below threshold | Establish what was counted and whether pending and unreported quantities were excluded |

A missing record might result from retention, incomplete export or a different correlation boundary. Preserve the original record and its limitations rather than synthesizing success. The [AI application trust-boundary guide](/writing/ai-application-threat-model-trust-boundaries/) and [timestamp guide](/writing/normalize-timestamps-without-inventing-a-timeline/) describe two related foundations.

A defensible release acceptance record identifies the exact policy, resource units, enforcement layers, exception authority, retention scope and permitted fallback. An independent engineering team should validate real tokenizer semantics, atomic updates, queue and cancellation races and resource limits in a separately authorized controlled environment before making reliability claims. This lesson has not run any of those tests. Do not load test an external endpoint using these examples.

## Sources and boundary

- [OWASP API4:2023](https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption/) (resource-boundary risk and prevention guidance, reviewed December 31, 2026).
- [Evidence preservation record](/writing/build-an-evidence-preservation-record/) (related local documentation method).

Only the ten closed, deterministic arithmetic expectations above were executed twice. They do not demonstrate API access control, distributed consistency, throughput, model behavior, operational resilience or cost savings. Preserve the known-answer result as a teaching artifact, not proof that a particular service implements the policy.
