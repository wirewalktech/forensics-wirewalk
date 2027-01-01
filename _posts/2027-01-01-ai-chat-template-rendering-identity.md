---
title: 'AI chat-template evidence: distinguish message records from rendered input
  identity'
seo_title: 'AI Chat Template Evidence: Rendering, Tokenization and Input Identity'
description: Examine why identical chat messages do not prove identical model input,
  and build a qualified rendering receipt using a closed inert framing experiment.
slug: ai-chat-template-rendering-identity
permalink: /writing/ai-chat-template-rendering-identity/
date: '2027-01-01T15:18:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T15:18:00-05:00'
version: '1.0'
doc_id: WW-F-A-0189
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI security
- Evidence quality
- Documentation
tools:
- Transformers
- Python
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- Message record
- Template configuration
- Rendered input receipt
- Token sequence
filesystems: []
methods:
- Version reconciliation
- Known-answer validation
- Hash verification
- Provenance review
level: Intermediate
use_cases:
- AI release review
- Configuration change review
- Independent reproduction
version_scope: Hugging Face Transformers v4.55.4 chat templating documentation; CPython
  3.12.16 closed inert framing lab.
execution_status: 13 known-answer assertions in an inert ASCII formatter passed twice
  with byte-identical output; no Transformers tokenizer, actual template, model, inference
  or external service executed.
prerequisites:
- Distinction between input message records and serialization
- Digest verification basics
- Offline sandbox
related:
- ai-instruction-integrity-output-contract
- ai-execution-replay-reproducibility-evidence
- ai-opentelemetry-genai-trace-coverage-evidence
- verify-ai-model-bundle-membership-and-digests
- ai-privacy-retention-disposition-evidence
ai_pillar: Security of AI
series_id: A03
content_sha256: d95369c803e9368554dde9913c232ff775e97b537b2a3989b69ffc821445adc8
---

A team investigating a change in model behavior receives two exported chat histories. The messages, order and content appear identical. It concludes that identical input has been supplied to the model before and after a dependency update. That conclusion may be too broad. A chat system can serialize the same structured messages differently before tokenization and inference. A visible transcript, the rendered representation and the resulting sequence of token IDs are different evidence objects.

The distinction is especially useful for change review and forensic reconstruction. This article addresses authorized defensive preservation of configuration and receipt metadata. It neither teaches manipulating a model's instructions nor demonstrates an attack, and no model is invoked.

## 1. Identify the transformation boundary

The [Transformers v4.55.4 chat templating documentation][hf] describes model-specific chat formatting, template application, generation prompts and continuation of a final message. The template converts messages to a format expected by the selected model; that format may include control tokens marking message boundaries or roles. The documented `add_generation_prompt` option concerns starting the assistant's response when supported by the template. The distinct `continue_final_message` option continues an existing final message. The documentation describes differences in formatting and special-token handling; those concerns must not be reduced to a fixed universal delimiter.

The following layers deserve separate identities:

| Evidence layer | What can differ | What a match does not establish |
| --- | --- | --- |
| Conversation export | Record order, fields shown, omitted metadata, source export format | Completeness of actual intake |
| Structured message input | Exact record order, roles, content representation and supported additional fields | Identical template behavior |
| Template and configuration | Selected template bytes, tokenizer assets, call options, library release | Identical effective rendering if runtime path differs |
| Rendered input | Exact byte representation, encoding, applicable normalization | Identical numeric token sequence under a different tokenizer |
| Token sequence receipt | Token IDs, order and explicitly recorded serialization for a digest | Identical model weights, inference settings or generation behavior |

A configuration repository containing a template does not prove that a deployment selected that template. An exported interaction may be a derivative produced at a different layer. If a review depends on the exact representation, identify where the receipt was made, which application path produced it, and how it was preserved.

## 2. Record what an identity hash covers

A digest of message content is not necessarily a digest of all message fields. A digest of rendered bytes can distinguish changes in framing, whitespace or encoding if those bytes are inside the digest scope. A digest of token IDs must specify how the sequence of integers was serialized; a count alone is not an identity. An exact tokenizer output should be recorded with its transformation configuration and artifact identity.

In an actual forensic engagement, content or token sequences may expose sensitive or restricted information even without a conventional readable transcript. Apply approved privacy and authorization boundaries to collection and storage. A digest is not encryption or an anonymization guarantee; inputs from small or predictable domains can be guessed and compared. Do not log raw prompt contents or token sequences solely to make a report convenient. A minimal approved receipt can instead refer to previously authorized preserved artifacts and explicitly state which layers were not gathered.

For a lab or pre-release review, deliberately create harmless synthetic inputs whose bytes are known, and compare the representation under two approved configurations. This yields controlled observations without collecting customer prompts. Repeat the procedure with relevant version identities and do not introduce production changes. A successful synthetic test supports only the exercised path.

## 3. Run a closed framing experiment

Download the [inert Python formatter](/assets/labs/ai-chat-template-rendering-identity/lab.py), [actual observations](/assets/labs/ai-chat-template-rendering-identity/observations.txt), [README](/assets/labs/ai-chat-template-rendering-identity/README.md) and [SHA-256 manifest](/assets/labs/ai-chat-template-rendering-identity/SHA256SUMS).

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The script is deliberately not a model template and supports only a fixed set of classroom roles and single-character contents. It renders two neutral records using one of two toy formatting styles; an explicit classroom option adds an empty subsequent-record prefix. It does not support real model control tokens, continuation behavior, tool calls or inference. A separate canonical JSON serialization provides the identity of the toy message list for the experiment.

Actual observations from the local CPython 3.12.16 run include:

```text
compact: b'user=A|assistant=B'
lines: b'user=A\nassistant=B'
new-record: b'user=A|assistant=B|assistant='
reverse: b'assistant=B|user=A'
same-input digest: True
newlines change rendered digest: True
new-record option changes digest: True
ordering changes digest: True
same settings reproduce bytes: True
PASS 13 inert framing checks; no tokenizer or model
```

The first two renderings differ while the source message sequence has not changed. Another option changes the representation to include a subsequent-record marker. Reversing records also changes bytes. The experiment explicitly rejects unknown style and incorrectly typed options. It tests deterministic classroom representation under its own rules and no behavior of any model-specific template or inference system.

Notice the identical 18-byte count that the compact and line-framed outputs have in this example. A byte count can match although the representation differs. A digest of the earlier message list cannot distinguish between these two representations. For a real review, hashes of actual authorized artifacts and configuration receipts narrow that gap, but the experiment makes no claim that a particular difference changes a real model's output.

## 4. Investigate approved configuration drift

Suppose release A and release B share an approved synthetic message fixture. The two message receipts match while their rendered input receipts differ. A disciplined review should compare the pinned template/configuration bytes, the selected template identity, formatting options, exact library and tokenizer release, transformation steps and collection point. If token-count or token-sequence receipts exist, compare them separately using the same serialization definitions.

If the rendered receipts match but token sequences differ, the investigation should pause at the tokenization boundary rather than treating the transcript as sufficient proof. Artifact and configuration identity for the tokenizer itself matters. If all three layers match, the findings narrow the scope of the input comparison; they do not establish identical execution, model weights, randomness, scheduling or outputs. The [AI execution replay guide](/writing/ai-execution-replay-reproducibility-evidence/) discusses that further boundary.

When logs capture only a sanitized message export, say that explicitly. Do not quietly normalize whitespace in the sole preserved copy; record original and transformed bytes separately. Review redaction and retention requirements before creating new collection. No inference request is necessary for the toy fixture; actual native template evaluations require a separately approved version-specific environment and harmless fixtures. Avoid downloading or executing unknown artifact packages.

## 5. Prepare a review-ready input receipt

| Receipt field | Example scope, not a real event |
| --- | --- |
| Fixture identity | Approved synthetic input, digest and serializer identity |
| Processing path | Component ID and release, collection location |
| Template/configuration | Exact selected version, artifact identity and relevant call options |
| Rendered representation | Scoped digest/encoding/length, if authorized |
| Tokenization | Config and artifact identity, sequence digest specification where approved |
| Exclusions | No production contents, no inference verification, no unauthorized raw data |

The template receipt is useful only if the source artifact and configuration are properly tied to the observed path. Where that tie is not shown, qualify the result as an apparent configuration match, not confirmed effective input. Preserve exceptions and publication history. In a real incident, coordinate with the responsible authorized incident-response and evidence-handling personnel rather than experimenting with production prompts or changing live templates.

## References

- [Hugging Face Transformers v4.55.4 chat templates — message formatting, generation prompts, continuation and special-token handling][hf].
- [Wirewalk's AI execution replay evidence guide](/writing/ai-execution-replay-reproducibility-evidence/) for the distinct runtime boundary.

[hf]: https://huggingface.co/docs/transformers/v4.55.4/en/chat_templating
