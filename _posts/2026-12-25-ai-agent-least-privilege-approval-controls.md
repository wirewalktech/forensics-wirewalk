---
title: "AI agent security: least privilege and human approval for tool actions"
seo_title: "AI Agent Security: Least Privilege and Human Approval"
description: "Learn how to scope AI agent tool permissions, bind human approval to exact actions, verify effects and audit denials in a reproducible offline Python lab."
slug: ai-agent-least-privilege-approval-controls
date: '2026-12-25T13:06:00-05:00'
revised: '2026-12-25'
last_modified_at: '2026-12-25T13:06:00-05:00'
issued: '2026-12-25'
version: '1.0'
doc_id: WW-F-A-0014
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-agent-least-privilege-approval-controls/
content_type: Technical Guides
format: Reproducible lab
topics: [AI security, Agentic AI security, Identity and access management, Logging and monitoring, Evidence quality]
tools: [Python, SHA-256]
platforms: [Cross-platform, Linux]
artifact_types: [Authorization decision record, Approval record, Tool execution record]
filesystems: []
methods: [Least privilege, Action-level approval, Known-answer comparison, State verification]
level: Intermediate
use_cases: [AI agent security review, Defensive security engineering, Independent review]
prerequisites:
- Basic understanding of identities, permissions and application actions
- Python 3.12 for the supplied offline synthetic training exercise
version_scope: OWASP Top 10 for Agentic Applications 2026; NIST SP 800-53 Rev. 5; CISA and NCSC joint AI system development guidance (November 2023), reviewed December 25, 2026; CPython 3.12.16 on Linux x86_64.
execution_status: Two actual fresh local in-memory fixture runs with identical output; 13 known-answer authorization checks, no AI model, external service, real accounts, authentication, production data or security benchmark.
ai_pillar: Security of AI
series_id: A05
related:
- ai-application-threat-model-trust-boundaries
- build-an-evidence-preservation-record
- correlate-nginx-apache-application-logs
- normalize-timestamps-without-inventing-a-timeline
content_sha256: b6ac3f2b9cddfa428aba2b5d81e72c642e1c725781648b9a7562afb8f137e97b
---

An AI assistant that proposes edits to a document and an AI agent that can actually change, publish or distribute a document have different security boundaries. A capable language model may be helpful in both cases, but capability is not authority. The model's recommendation cannot decide that the service is permitted to carry it out. The application must check that separately.

AI agent least privilege means giving each workload only the actions, resources and duration it needs for the assigned task. Human-in-the-loop approval adds a distinct decision for specified high-impact operations. In this guide, approval is neither a blanket elevation of the agent's permissions nor a substitute for authorization at the receiving service. A small offline Python exercise demonstrates the difference using fabricated catalog records. The exercise does not run an AI model or access any actual service.

## 1. Separate tool permissions from model behavior

OWASP's 2026 [Agentic Applications Top 10, ASI02: Tool Misuse and Exploitation](https://genai.owasp.org/agentic-applications-2026/asi02-tool-misuse-and-exploitation/) identifies harmful use of legitimately available tools as a distinct risk. [ASI03: Identity and Privilege Abuse](https://genai.owasp.org/agentic-applications-2026/asi03-identity-and-privilege-abuse/) addresses identity and permission misuse, especially across delegated workflows. Both are reasons to examine what a receiving service will permit, not merely what the assistant has been instructed to do.

NIST [SP 800-53 Revision 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), controls AC-3, AC-5 and AC-6, provides broader patterns for access enforcement, separation of responsibilities and minimum necessary privileges. The joint [Guidelines for Secure AI System Development](https://www.ic3.gov/CSA/2023/231128.pdf), issued in November 2023 by the UK NCSC, CISA and partner agencies, calls for access controls in AI deployment infrastructure and appropriate monitoring over the system lifecycle. These documents guide engineering decisions; following a subset does not establish compliance or secure operation.

Start with an inventory of the business task and the actions that can produce effects. For example, a hypothetical document-catalog agent needs to read one synthetic record and propose that it be marked ready for review. It does not need to publish, distribute, delete or change permissions.

| Function | Task requirement | Recommended enforced boundary |
|---|---|---|
| Retrieve approved record | Read its existing status | Identified workload, one authorized job and permitted records |
| Prepare review proposal | Explain desired change | Draft only; no downstream mutation |
| Mark ready for review | Change a named review field | Named, authorized action and exact current revision; independent approval |
| Publish or distribute | Not required | Absent from the exposed tool set and downstream grant |
| Change access or approval policy | Not required | Separate administrative authority unavailable to the agent |

A read can itself expose sensitive data or incur operational cost; read-only is not synonymous with unrestricted or harmless. Limit the rows, properties, data classes and destinations that a reader can access. When a tool is not necessary, remove it entirely rather than leaving an unused capability for the model to reject.

## 2. Put authorization between proposal and effect

Treat the model's proposed action as a request, not as evidence of the user's intent or privileges. A defensive architecture can divide the workflow as follows.

1. The application determines the user's authorized job and the agent's authenticated workload identity independently of the model response.
2. The model proposes a recognized, typed action with a bounded target and parameters. Reject ambiguous or unsupported requests before execution.
3. A trusted enforcement component evaluates policy against the authenticated subject, task, resource, action and arguments. For high-impact changes, it obtains a separately recorded approval from the relevant authority.
4. The receiving service checks its own permission and state prerequisites. Only after the requisite checks succeed does it perform the action.
5. The application records the decision and actual effect (or the failure, uncertainty or absence of an effect) with enough identifiers to correlate with downstream evidence.

The effective permission should be no broader than the intersection of authorized business purpose, original user's permitted scope, workload grant, receiving-service policy and any required action-specific approval. In a multi-agent workflow a delegated task does not confer the parent agent's entire scope. Re-evaluate the original authority and narrowed job at each delegated operation. Use distinct governed identities with short-lived, narrowly scoped access; keep authentication material outside model context and tool outputs.

This is a design recommendation, not a claim that every integration supports those boundaries. Some hosted tools expose only a broad account-level grant. If an independent control cannot reliably restrict the action and its side effects, omit the integration, keep it in a draft-only environment, or route the task to an independently authorized human process. An interface that hides buttons is not an access-control boundary.

## 3. Ask humans to approve an exact action

OWASP [ASI09: Human-Agent Trust Exploitation](https://genai.owasp.org/agentic-applications-2026/asi09-human-agent-trust-exploitation/) explains that human trust in a model's persuasive output can itself create risk; human review should not depend exclusively on the agent's confidence or explanation. For example, present an independently generated preview from the trusted application, not only the model's prose describing what it claims it will do.

An approval record should bind the decision to a defined, inspectable request. The following is an illustrative engineering checklist, not a mandatory legal form.

| Approval field | Review purpose |
|---|---|
| Authenticated requester, agent and job reference | Identify the authorized task and distinguish workload from human |
| Tool and action identifier, version | Identify what will run, not just a friendly capability name |
| Canonical resource identifier and bounded parameters | Show exactly what can change or leave the system |
| Expected current state or revision | Establish what the reviewer inspected |
| Proposed state and expected effect | Make the action's impact intelligible |
| Policy revision and approving identity | Establish which rules and decision authority applied |
| Validity period and use limitation | Prevent unintended reuse outside the approved decision |
| Decision and reason, or refusal | Retain the review outcome, including incomplete review |

Show the material differences between before and after. A human reviewer should be able to decline without first performing the action. Require a new approval if any material parameter, target, material state prerequisite, policy or scope changes. Recheck at execution; approval of a stale preview is not approval of a newly changed object. Prefer independently authenticated, attributable review and separate authority for critical changes; apply additional organizational review where risk warrants it.

A robust implementation needs authenticated approval records protected against unauthorized alteration, a trusted time source, revocation checks where relevant and atomic enforcement. If a service fails between applying a change and recording its result, do not automatically retry an action with uncertain effects. Use the service's supported idempotency or transaction semantics and reconcile the observed state with the approved request. A timeout does not prove that no change occurred. When required approval or authorization cannot be verified, withhold the mutation and escalate through an authorized process.

## 4. Reproduce an offline authorization exercise

Download the [Python fixture](/assets/labs/agent-approval-controls/agent_approval_controls.py), [lab README](/assets/labs/agent-approval-controls/README.md) and [observed transcript](/assets/labs/agent-approval-controls/observed-run.txt). Review the source and run it with a local Python 3.12 interpreter in a new training folder.

```sh
python3 agent_approval_controls.py
```

The script constructs two dummy records initially marked draft, both at revision 1. Two fabricated workload identities have fixed roles: a reader can receive authorization for one record, and a writer has the narrow additional job grant to mark that same record ready for review. A trusted harness simulates a separate reviewer and creates predetermined approval records at a fixed simulated clock. The test is entirely in memory, with no model, network, credentials, real data or external side effects. It requires only Python's standard library. Closing the process discards all state; a fresh run starts from the same seed.

The fixture evaluates these expected invariants:

- Neither an appropriately scoped writer grant nor an approval broadens a task to a different record.
- The scoped write still requires an approval from the separate fixture reviewer, bound to the exact request and current policy revision, during its permitted interval.
- A stale record revision or unavailable approval component blocks the change.
- A permitted read authorization changes no state, and a rejected writing request changes neither records nor approval consumption.
- The approved transition changes only the named record from draft revision 1 to review-ready revision 2 and consumes that approval. A second request using the consumed approval is denied.

The read check returns an authorization decision only, not actual data. The fixture's action changes a local status value; it cannot publish anything. It validates decisions and effects with explicit runtime checks and compares the record and approval state before and after each step. This is the actual stdout of two fresh runs, whose outputs were byte-identical on CPython 3.12.16, Linux x86_64. The fixed decision time printed below is part of the fixture, not the acquisition or execution timestamp.

```text
Runtime: CPython 3.12.16; Linux x86_64
Simulated decision time: 2026-12-25T12:00:00+00:00
narrow read: allow (allowed-read); changed=false
other record: deny (outside-grant); changed=false
read-only role: deny (outside-grant); changed=false
no approval: deny (approval-required); changed=false
different job approval: deny (approval-scope-mismatch); changed=false
unapproved reviewer: deny (reviewer-not-authorized); changed=false
different policy revision: deny (approval-scope-mismatch); changed=false
expired approval: deny (approval-not-current); changed=false
approval not yet current: deny (approval-not-current); changed=false
stale record revision: deny (record-version-mismatch); changed=false
approval unavailable: deny (approval-service-unavailable); changed=false
exact approval: allow (allowed-review-transition); changed=true
approval repeated: deny (approval-already-used); changed=false
Verified: 13 decisions; 2 allow; 11 deny; 1 record change
Final records: {"record-alpha": ["review-ready", 2], "record-beta": ["draft", 1]}
```

The [complete transcript](/assets/labs/agent-approval-controls/observed-run.txt) also contains the actual audit event for the accepted action. These are counts of known-answer cases, not a detection rate or measurement of an AI product. The fixture deliberately supplies trusted identities, time and policy directly, and checks a single-threaded state transition. It does not authenticate identities, cryptographically authenticate approvals, protect an audit log, test concurrent requests or implement an atomic distributed transaction. Its policy objects are not independently secured. Do not use it as production authorization middleware. Passing these 13 tests shows the expected behavior of this small program for its supplied test cases, not the security of an agent architecture.

## 5. Keep forensic records of who requested, approved and executed

AI action histories must distinguish the model proposing an operation, the authorizing component evaluating it, the human approval where applicable, and the service reporting an effect. Preserve the following records under approved privacy, data classification, access-control and retention rules. The [joint AI system development guidance, section 4](https://www.ic3.gov/CSA/2023/231128.pdf#page=16) discusses operational monitoring of AI systems within privacy and data protection constraints.

| Evidence source | A question it can help answer |
|---|---|
| Application request and correlation identifiers, trusted workload identity, job and task context | Which workload and task requested the action? |
| Versioned tool and authorization policy, enforcement decision and reason | What action was assessed and on what policy? |
| Approval event, scope, time and reviewer identifier | Which action was approved or declined, by which recorded authority? |
| Downstream service audit and response | What operation did the receiving service report? |
| Independent state or revision observation | What effect can be verified within the available scope? |
| Clock semantics, ingestion lag, errors and retention documentation | How far can the events be compared, and what may be missing? |

Log minimum necessary information rather than collecting every prompt, retrieved file, authentication secret or personal detail by default. Sensitive parameter values may require protected retention or an approved reference to a protected artifact rather than disclosure in broad logs. Preserve enough correlation context to distinguish requests, attempts, retries, denials and effects; a correlation ID itself does not authenticate the events. Protect logs from modification or deletion by the agent and separate relevant review access from operational and approval roles. State and document logging coverage, possible gaps and the applicable time reference.

The fixture's final printed audit event is a demonstration of a structured decision, not a durable or independently verified evidence record. For an actual review, preserve source records and their scope separately from transformed exports and the eventual interpretation. The [preservation-record method](/writing/build-an-evidence-preservation-record/), [log correlation guide](/writing/correlate-nginx-apache-application-logs/) and [timestamp normalization reference](/writing/normalize-timestamps-without-inventing-a-timeline/) describe those evidence distinctions. An approval associated with an identity does not by itself prove who physically interacted with the interface, what they understood, or whether the action occurred as described.

## 6. Accept the integration only against a defined scope

For an authorized test of a real integration, obtain the system owner's approved test plan and use a separate non-production environment with fabricated data, isolated dependencies and no live recipients or external effects. This guide does not direct testing of production agents. Document what controls have actually been exercised, and distinguish inspection of settings from execution and downstream-effect verification.

- Identify allowed task, tool, field and resource scope and explicitly denied actions, including unsafe scope broadening across delegated jobs.
- Confirm the authoritative identity and policy components; check that an agent cannot administer its own approval authority.
- Define positive and negative acceptance criteria before testing. Check exact action, revision, approval validity, revocation, expired rights, denial and unexplained state changes.
- Verify transactional or service-supported one-use semantics and safe handling of partial failures and simultaneous requests in the approved environment; the local fixture does not exercise those cases.
- Retain independently correlated action, authorization, approval and effect records; record actual outcome and exceptions rather than counting a tool response as success.
- Define isolation, interruption and recovery responsibilities. If controls are uncertain or the test would require real service access, leave that capability disabled until the accountable owner can establish the boundary.

This is a security-engineering and evidence-readiness exercise, not legal advice or an engagement. For an actual incident, use the organization's authorized incident-response process and preserve relevant records before approved changes; consult a qualified examiner and counsel when appropriate. Do not submit case material through the publication.

## References and source scope

Sources reviewed December 25, 2026:

- OWASP Gen AI Security Project, [Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/); specifically ASI02, ASI03 and ASI09 linked above. These are risk and mitigation categories, not a conformance test.
- NIST [SP 800-53 Revision 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final), September 2020 including December 2020 updates; see AC-3 (access enforcement), AC-5 (separation of duties), AC-6 (least privilege), and AU family audit controls. The publication landing page notes later control catalog maintenance.
- UK NCSC, CISA and partners, [Guidelines for Secure AI System Development](https://www.ic3.gov/CSA/2023/231128.pdf), November 2023, sections 3 and 4. Guidance for AI system development and operation.
- Python [dataclasses documentation, 3.12](https://docs.python.org/3.12/library/dataclasses.html), documenting the standard-library structures used in the synthetic implementation.

The fixture, checklist and observations here are original educational examples. No named product, model or organization's security was evaluated.
