---
title: 'HTTP cache evidence: distinguish response age, variant selection and conditional
  validation'
seo_title: 'HTTP Cache Forensics: Age, Vary and 304 Evidence'
description: Interpret HTTP cache metadata and conditional validation under RFC 9110
  and 9111, and repeat an offline seven-check age arithmetic exercise.
slug: http-cache-age-vary-validation-evidence
date: '2027-01-01T09:17:55-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T09:17:55-05:00'
version: '1.0'
doc_id: WW-F-A-0114
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/http-cache-age-vary-validation-evidence/
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Network evidence
- Web and application server evidence
- Evidence quality
- Timestamps
tools:
- HTTP headers
- Python
platforms:
- Cross-platform
artifact_types:
- Cache metadata
- HTTP response headers
- Request selection record
- Conditional validation record
filesystems: []
methods:
- Age calculation
- Variant comparison
- Source scope assessment
- Known-answer testing
level: Intermediate
use_cases:
- Web evidence interpretation
- Incident response
- Examiner training
version_scope: IETF RFC 9110 and RFC 9111 (June 2022), inspected January 1, 2027;
  CPython 3.12.16 on Linux for the closed arithmetic lab.
execution_status: Five closed synthetic integer-second age calculations and two invalid-input
  rejection checks executed twice in distinct local Python processes with byte-identical
  output. No HTTP implementation, cache, browser, endpoint or live traffic tested.
prerequisites:
- Basic HTTP request and response terminology
- Timestamp interpretation
- Python 3.12 for optional arithmetic exercise
related:
- correlate-nginx-apache-application-logs
- chromium-history-url-visit-schema-evidence
- pcap-packet-length-timestamp-coverage
- normalize-timestamps-without-inventing-a-timeline
content_sha256: 5e813932b60eecaec82256aeef5599ba0ea1193cecb27d057805ca6aaf593eaf
---

An edge server can respond successfully using a stored representation without consulting its origin for that particular request. A conditional validation may produce a response without transferring the representation again. A browser's display may therefore differ in time and observation scope from an origin log even when the systems behave as designed.

This reference concerns the evidence meaning of HTTP cache records, not cache manipulation, endpoint probing or browser inspection. Only use already lawfully acquired and scope-approved metadata, or the isolated arithmetic exercise here. The [web log correlation guide](/writing/correlate-nginx-apache-application-logs/) addresses cross-server event matching; this article addresses an additional reason those event sets may differ.

## 1. Establish the observation boundary

[RFC 9111 section 2](https://www.rfc-editor.org/rfc/rfc9111.html#section-2) distinguishes HTTP caches and their use of stored responses to reduce network work. A shared cache and a private cache occupy different observation points. A log can concern a cache-facing request, origin-facing request, validation exchange, stored object or final response. Do not equate any of those by name alone.

Construct a boundary worksheet for approved specimens:

| Observation | Preserve where authorized | Does not alone establish |
| --- | --- | --- |
| Request received by edge | Request ID, method, selected representation metadata, time and observer identity | Origin request or delivered bytes |
| Origin response | Origin identity, request correlation, response status and metadata, time semantics | Every subsequent cache reuse |
| Cache object | Variant and validator metadata, policy, preserved object identity and acquisition time | Which user received or viewed it |
| Validation exchange | Conditional request and response context, validator, observation point | Transfer of a full representation |
| Browser or client record | Acquisition scope, timing and response representation context | Identity or intent of the person using the device |

Exclude credentials, session tokens, raw personal browsing data and identifiers not needed for the specific authorized question. A fictional resource and invented response metadata are sufficient for this lesson.

## 2. Identify the selected variant

Under [RFC 9111 section 4.1](https://www.rfc-editor.org/rfc/rfc9111.html#section-4.1), the Vary response field indicates which original request header fields must be compared before a stored response can satisfy another request without validation. That comparison can involve permitted normalization; a simplistic character-by-character comparison is not a complete implementation. A Vary wildcard prevents a match under that rule.

Forensic use: a request-target match alone does not demonstrate that two responses represented the same variant. If a stored artifact carries a Vary field naming Accept-Language and the later request selected a different language, the original response cannot establish the later served bytes. Record the dimension, not unnecessary header values.

Provider logs may also show proprietary cache keys or hit/miss labels. Their meanings depend on the configured product and its version; RFC 9111 is not a specification for those vendor labels. An origin-log absence may be consistent with cache reuse, but missing origin coverage, other paths or unmatched request IDs remain alternatives.

## 3. Age is an estimate, not a source-event timestamp

[RFC 9111 section 4.2.3](https://www.rfc-editor.org/rfc/rfc9111.html#section-4.2.3) describes age computation using the response Date, incoming Age when available, request and response times, and time spent resident in a cache. Its purpose is freshness evaluation. Do not subtract an observed Age from an arbitrary wall-clock receipt time and assign the result as a precise resource creation time.

The following classroom arithmetic uses a single common integer-second time axis without jitter or parsing uncertainty. It takes the conservative maximum of apparent age derived from Date and corrected Age derived from the incoming Age plus response delay, then adds residence time. The RFC discusses conditions where a cache may instead use the corrected-age value directly when it can rely on the age information. This exercise deliberately implements the maximum form, not a full conformant cache.

Separate age computation from freshness lifetime, which depends on response directives and possibly other policy. The standard describes permitted reuse and validation under further conditions; an age comparison alone cannot determine whether a cache was permitted under the protocol to serve a particular stale response.

## 4. Offline known-answer exercise

This original closed Python specimen takes no inputs and has no network operations, HTTP parser, cache server, external files or actual response data. Copy it into a local scratch file named cache_age_fixture.py and use Python 3.12. The cases are intentionally small integer-second values. The assertion uses predetermined expected values, not measurements of web traffic. For the fourth case only, stipulate a fictional freshness lifetime of 20 seconds; the function calculates age, not freshness or permitted reuse.


Download the [standalone exercise](/assets/labs/http-cache-age-evidence/review.py), [recorded output](/assets/labs/http-cache-age-evidence/results.txt) and [fixture scope and SHA-256 digests](/assets/labs/http-cache-age-evidence/README.md). The downloaded code is the same closed exercise shown below (a script may also have a Python shebang).

~~~python
# Closed integer-second classroom model of the RFC 9111 age calculation.
# No sockets, file access, HTTP parser, cache server or wall-clock dependence.
def age(date_value, age_value, request_time, response_time, now):
    if not request_time <= response_time <= now or age_value < 0:
        raise ValueError('invalid observation order or age')
    apparent = max(0, response_time - date_value)
    corrected = age_value + (response_time - request_time)
    return max(apparent, corrected) + (now - response_time)

cases = [
    ('origin-date dominates', (100, 0, 112, 114, 118), 18),
    ('prior cache age dominates', (103, 20, 112, 114, 118), 26),
    ('future date clamped', (130, 0, 112, 114, 118), 6),
    ('age equals freshness lifetime', (100, 0, 110, 110, 120), 20),
    ('resident time', (100, 4, 104, 105, 150), 50),
]
for name, args, expected in cases:
    result = age(*args)
    assert result == expected, (name, result, expected)
    print(f'{name}: {result} seconds')
for args in [(100, -1, 110, 111, 112), (100, 0, 112, 111, 113)]:
    try:
        age(*args)
    except ValueError:
        continue
    raise AssertionError('negative control accepted')
print('PASS: 5 known-answer calculations, 2 invalid-input rejections')
~~~

Local output recorded January 1, 2027, CPython 3.12.16 on Linux. Two fresh processes yielded byte-identical output. Do not use Python's optimized mode, which removes assertions. The output confirms these closed cases only.

~~~text
origin-date dominates: 18 seconds
prior cache age dominates: 26 seconds
future date clamped: 6 seconds
age equals freshness lifetime: 20 seconds
resident time: 50 seconds
PASS: 5 known-answer calculations, 2 invalid-input rejections
~~~

For the first case, apparent age is 14 seconds and corrected prior age is two seconds; adding four seconds of resident time gives 18. The second demonstrates how the incoming age may dominate. The final invalid-input cases reject a negative age and a backwards observation order as worksheet errors; this is a classroom input constraint, not an RFC error-recovery implementation.

No server, browser, network traffic or real-world cache was evaluated. After completing the exercise, discard the scratch script or preserve it separately as a teaching artifact, not as case evidence.

## 5. Conditional responses and the meaning of 304

[RFC 9110 section 15.4.5](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.4.5) defines the 304 status for a conditional GET or HEAD exchange when the client can reuse a retained representation. It does not carry the full response content. A 304 line in a log is therefore not evidence of fresh transfer of the file body, nor is it a record of a person viewing the representation.

Under [RFC 9111 section 4.3.4](https://www.rfc-editor.org/rfc/rfc9111.html#section-4.3.4), validation can update metadata on eligible stored responses. A later client-side cache metadata snapshot need not be a byte-for-byte record of the original network header block. Preserve an original approved capture if the exact earlier exchange matters; preserve and describe any later derived record separately.

A fictional edge record reports 304 at 10:00, an independently retained metadata record contains an opaque validator, and an application owner supplies a later saved representation. Determine whether these objects can be related by the exact variant and validator history before drawing a connection. A validator alone is not necessarily a cryptographic digest, and a saved object obtained later does not prove what any earlier observer received.

## 6. Acceptance and limitations

Report the observed cache or origin boundary, selected variant where established, exact conditional or unconditional request context, age/freshness policy if known, and the preserved source locators. Separate a recorded status, representation availability, actual transfer and a human viewing event. If any join depends on a proprietary cache label, validate its exact deployed semantics before asserting the relationship.

A bounded conclusion might identify a specific edge response and a documented cache-reuse interpretation with stated assumptions. It cannot establish a complete request history, origin modification event or human attribution from metadata alone.

## Source notes

- [IETF RFC 9111, HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111.html), June 2022; sections 2, 4.1, 4.2.3 and 4.3.4.
- [IETF RFC 9110, HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html), June 2022; section 15.4.5.

Both standards reviewed January 1, 2027. Native implementations may differ and must be evaluated against their actual versions and configurations.
