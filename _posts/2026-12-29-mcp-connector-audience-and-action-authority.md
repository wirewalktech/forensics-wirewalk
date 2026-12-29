---
title: "MCP connector security: token audience is not authority to perform an action"
seo_title: "MCP Connector Security: Token Audience, Scope and Action Authorization"
description: "Separate MCP transport authorization, application action grants and downstream identity. Includes a reproducible offline policy-review exercise and an evidence checklist."
slug: mcp-connector-audience-and-action-authority
date: '2026-12-29T10:15:00-05:00'
issued: '2026-12-29'
revised: '2026-12-29'
last_modified_at: '2026-12-29T10:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0035
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/mcp-connector-audience-and-action-authority/
content_type: Technical Guides
format: Reproducible lab
topics: [AI security, Identity and access management, Evidence quality]
tools: [Model Context Protocol, OAuth, Python]
platforms: [Cross-platform, Linux]
artifact_types: [Authorization policy, Connector inventory, Decision record, Approval record]
filesystems: []
methods: [Trust-boundary review, Known-answer comparison, Evidence correlation]
level: Intermediate
use_cases: [AI application security review, Connector acceptance, Defensive security engineering]
version_scope: "MCP specification revision 2026-07-28, HTTP transport authorization only; CPython 3.12.16 on Linux for the offline fixture. Verify the actual negotiated revision and integration with its own documentation."
execution_status: "Two local Python process executions produced byte-identical transcripts with 16/16 known-answer decisions. No authorization server, access token, MCP client/server, downstream API, tool call or live model was used."
prerequisites:
- Basic OAuth roles and application trust-boundary concepts
- Familiarity with least privilege and approval records
- Python 3.12 for the offline exercise
ai_pillar: Security of AI
series_id: A06
related:
- ai-agent-least-privilege-approval-controls
- ai-application-threat-model-trust-boundaries
- rag-document-permissions-tenant-isolation
- ai-incident-evidence-action-reconstruction
content_sha256: 418b6c6b1418d5f4cbba87abc693a7e4003ef609793b00f1b26920bf6eaf6c8c
---

An AI client may be permitted to connect to an enterprise service without being permitted to perform every operation the integration exposes. A connector that can list the available reference documents might also support preparing a draft or changing a record. An access token that is valid for the connector is not in itself evidence that a particular action, on a particular object, was authorized by the organization.

This distinction matters for both control design and subsequent incident reconstruction. A record of successful transport authentication cannot establish that the application evaluated the correct policy, that an independent approval existed or that the downstream operation occurred under the intended identity.

This guide uses the HTTP authorization provisions in the **2026-07-28 MCP specification**. It is an engineering reference, not an MCP interoperability or OAuth implementation guide. The accompanying exercise evaluates invented decision inputs locally. It has no OAuth tokens, credentials, URLs, network calls, external connectors or model. Do not run acceptance experiments against real connectors without the appropriate owner authorization and an isolated test environment.

## 1. Separate the authority boundaries

The Model Context Protocol (MCP) can provide a standard integration interface between a client and tools or resources offered by a server. The versioned [MCP authorization specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) defines an authorization flow for HTTP transports; its treatment of stdio integrations is different. Do not apply this HTTP-specific flow to a local stdio connector or infer equivalent protections from protocol compatibility alone.

For HTTP-based MCP implementations that support this authorization scheme, the specification assigns distinct roles to the OAuth authorization server, the MCP client and the protected MCP server. The authorization server issues the access token; the MCP server receives authorized resource requests. A separate downstream API may have its own trust relationship and authorization rules.

| Boundary | Evidence to establish | Question still unanswered |
| --- | --- | --- |
| Authorized MCP server | Reviewed resource identifier, protocol revision, trusted authorization-server relationship | Was a particular request authenticated successfully? |
| Inbound credential | Trusted validation result, intended recipient, expiry/validity and relevant permissions | Can this subject operate on this particular object? |
| Application policy | Principal and tenant binding; tool and target permitted under an effective policy revision | Was separate approval required and current? |
| Specific action grant | Action and target scope, permitted duration, grant/approval identity and state | Was the request dispatched? |
| Downstream operation | Separate downstream identity and permissions, correlated status and receipt | Did the requested effect actually occur? |

A genuine authorization system must establish the credential's validity with appropriate issuer-specific mechanisms before trusting claims. Credentials need not be JWTs; an opaque access token may have to be evaluated through a trusted, provider-supported interface. Neither reading a decoded token nor relying on a value supplied by the caller is equivalent to validation.

The later rows in the table represent additional application and evidence controls. They are not all requirements imposed by the MCP protocol itself.

## 2. Keep the intended recipient distinct from the allowed operation

The [MCP security considerations for authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations) require the protected MCP server to verify that a presented token was issued for that server. The client identifies its targeted resource in its authorization and token requests according to the specification's resource-indicator rules. These build on [RFC 8707](https://www.rfc-editor.org/rfc/rfc8707), which addresses the intended resource for an OAuth token.

This requirement concerns the recipient of the credential. In an application authorization policy, scopes and additional access checks constrain which operations are available, rather than changing that recipient into a universal permission grant. Scope semantics are defined by the applicable authorization service and resource server. Tool names and example scope strings in the lab are invented; do not assume other servers use them or that comparing strings implements a real scope hierarchy.

For a connector that acts on a separate system, record the downstream authorization model as a distinct trust boundary and establish its intended identity and permissions. Do not forward an inbound token unchanged as a substitute for that design. The [MCP security best practices](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices) identify cross-resource token acceptance and passthrough as unsafe because they defeat recipient separation and undermine control accountability.

A design review should ask these questions before any use of a connector with real data:

- Is the server/resource relationship independently approved and unambiguous?
- Is inbound credential validation performed at the protected boundary rather than inferred by the model?
- Is the action's accessible tenant or object derived from trusted identity and authorization state, independently of user-supplied parameters?
- Does the application distinguish tool discoverability from tool authorization?
- Are potentially consequential operations separately reviewed, with a current approval binding action, target and authorized scope?
- Does a denial prevent dispatch, rather than silently retrying with a more privileged identity?
- Is the downstream authorization independently constrained and attributable?

The MCP specification describes scope challenges and step-up authorization. Support for obtaining a new credential under that flow does not authorize an application to request access outside approved business scope. A local policy can require independent approval or stop a request. The model's recommendation, a tool description and a successful connection are not substitutes for those checks.

## 3. Reproduce the offline decision checks

The supplied [Python file](/assets/labs/mcp-connector-authority/check_authority.py) has an illustrative policy with two fictional actions: reading a training checklist and preparing a training draft. The latter is subject to an explicit approval check. Preparing a draft here means only returning an allow/deny label; the script does not create a draft or call a tool.

The records are immutable dataclass values representing **already normalized synthetic metadata**. In an actual system, trustworthy credential and grant validation is separate and substantially more complex. The field representing validation is intentionally a Boolean stand-in for the result of that security boundary; never accept such a field from a model or a caller as sufficient authorization.

1. Save the Python file in an empty, local lab directory. Examine it first; it does not need additional packages.
2. Confirm the local interpreter version. This release was executed under Python 3.12.16 on Linux.
3. Run the exercise twice and compare the observed transcripts.

```console
python3 check_authority.py > run-one.txt
python3 check_authority.py > run-two.txt
cmp run-one.txt run-two.txt
```

The published [observed run](/assets/labs/mcp-connector-authority/observed-run.txt) contains the actual first execution. These are selected output lines, not imagined events from a connector:

```text
Python 3.12.16
PASS | approved read: allow_simulated
PASS | approved draft: allow_simulated
PASS | validation not established: unvalidated_metadata
PASS | recipient mismatch: wrong_audience
PASS | resource in another team: tenant_mismatch
PASS | grant revision stale: policy_revision_mismatch
PASS | draft absent approval: approval_required
PASS | credential forwarding: credential_passthrough_forbidden
PASS | audience and scope correct, grant absent: grant_missing_or_stale
16/16 known-answer cases matched
```

The full transcript includes the remaining seven cases. Every expected value is explicitly labelled in the source; both permitted controls and isolated denial reasons are present. The two local executions produced identical output, and the SHA-256 identifiers below describe the published files.

| File | SHA-256 |
| --- | --- |
| Python source | `266764193e91b6f74cf7dd4b9e661ba6207ba49af9e82929de625b265020fd4d` |
| Observed transcript | `356e5682a0a5c437bf64d908bcf7161d8365edadbafb47466719ed39dd5ed31c` |

A rerun may identify a different Python version; compare the per-case decisions rather than expecting an identical interpreter header in that situation. A failed case causes a nonzero exit and means the educational model's known answers did not match. No state is changed by the program; delete your locally generated transcripts when no longer needed.

The fixture checks only simple single-fault cases in a finite model, not cryptography, issuer trust, real OAuth flows, replay protection, token lifetimes, real grant construction or revocation propagation, system concurrency, error handling under partial failures, or a connector's effective authorization. Its hard-coded identifiers and exact scope comparison are deliberate simplifying assumptions, not production controls. The approval and downstream identity facts are simulated, not authenticated. A passing result cannot certify an application or establish the security of any deployed integration.

## 4. Turn acceptance into evidence for later incident review

For a real, authorized integration acceptance review, define what events are necessary to correlate each boundary. Establish retention/access rules and the visibility limitations before deployment. Do not collect or log complete credentials, session secrets, prompts, business records, or downstream response bodies merely to prove authorization.

| Record | Minimum useful provenance | Review question |
| --- | --- | --- |
| Connector inventory | Approved connector identifier, deployed build, enabled operations, protocol revision, reviewed identity policy | Was this the version authorized to act? |
| Validation decision | Safe correlation ID, identity-provider reference and validation outcome, applicable permission class, event time | Was validation recorded or merely inferred? |
| Application decision | Approved principal reference, scoped target reference, policy revision, decision reason, grant/approval reference if needed | Did the intended policy allow this exact operation? |
| Dispatch and result | Correlated request reference, separately established downstream identity class, dispatch status, outcome or unknown | Was a downstream request issued and independently acknowledged? |
| Review/exception record | Reviewer role, authorized change or exception reference, review interval and limitations | What must be resolved before reliance? |

Use the [evidence preservation record](/writing/build-an-evidence-preservation-record/) to record provenance and handoffs for material lawfully supplied to an examiner. A success message from an AI client is a derivative observation, not an independent downstream receipt. Where a denial lacks dispatch telemetry, absence of a corresponding receipt is not by itself proof that no action occurred; check the relevant logging coverage and any other authorized dispatch paths before drawing that conclusion. For a more general incident chronology, see [AI incident action reconstruction](/writing/ai-incident-evidence-action-reconstruction/).

In a controlled acceptance environment, include valid-but-unapproved action requests and isolated identity, tenant, policy-revision and approval mismatches with inert records. Observe both the decision and the absence of unintended side effects using independent local instrumentation. Predefine recovery criteria, disable the candidate integration if a gate fails, preserve the synthetic evidence and repeat after review. No authorized production credentials or client evidence are needed for the method described here.

## Primary references and scope

Reviewed December 29, 2026:

- [MCP 2026-07-28 authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization): HTTP authorization roles, resource indicator and scope behavior.
- [MCP 2026-07-28 authorization security considerations](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations): audience binding and credential security requirements.
- [MCP 2026-07-28 security best practices](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices): recipient separation, token handling and connector boundary risks.
- [RFC 8707 — Resource Indicators for OAuth 2.0](https://www.rfc-editor.org/rfc/rfc8707): target-resource semantics.

The application-level acceptance checklist, fictional action names and local decision model are original Wirewalk educational material, distinct from normative protocol requirements. Consult the actual connector, authorization provider, downstream service and negotiated specification version for implementation details. This is educational control-design guidance, not a finding about any specific connector or incident.
