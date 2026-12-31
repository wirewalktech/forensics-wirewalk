---
title: "Tomcat Access Log Valve evidence: distinguish proxy identity, response and application outcome"
seo_title: "Tomcat 10.1 Access Logs: Valve Scope and Proxy Evidence"
description: "Review Tomcat 10.1 Access Log Valve records by placement, configured fields, timing units, effective proxy identity and response boundaries using a fictional request worksheet."
slug: tomcat-access-log-valve-request-boundary
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0083
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/tomcat-access-log-valve-request-boundary/
content_type: Research & Evidence Methods
format: Method and checklist
topics: [Web and application server evidence, Logging and monitoring, Digital identity, Evidence quality]
tools: [Apache Tomcat]
platforms: [Cross-platform]
artifact_types: [Access log, Valve configuration, Proxy log, Request timing, Application outcome record]
filesystems: []
methods: [Coverage assessment, Configuration qualification, Request correlation, Evidence interpretation]
level: Intermediate
use_cases: [Web application incident analysis, Evidence readiness, Examiner training]
version_scope: "Apache Tomcat 10.1.63 Valve configuration documentation, dated December 4, 2026 and reviewed December 31, 2026. Review the exact installed release before interpreting timing units, configuration or log behavior."
execution_status: "Documentation-reviewed planning method and fictional worksheet. No Tomcat runtime, application, request, proxy, access log, deployment, configuration change or latency test was exercised."
prerequisites: [HTTP response concepts, Reverse proxy architecture, Log preservation fundamentals]
related: [iis-w3c-log-field-coverage-evidence, correlate-nginx-apache-application-logs, normalize-timestamps-without-inventing-a-timeline, build-an-evidence-preservation-record]
content_sha256: 2cf61ee9277ad38030ca9c7fdaa89acfa55f0a6db2b9b7ab343eeeaed935aa16
---

An HTTP request recorded in a Tomcat access log can be associated with a reverse proxy rather than the original client. A successful response can coexist with a failed business operation. An elapsed duration may describe a server-side interval rather than what the requester experienced. These distinctions become important when a security review combines proxy, container and application records into an apparently unified timeline.

This worksheet concerns Apache Tomcat 10.1.63, with the [Valve configuration reference](https://tomcat.apache.org/tomcat-10.1-doc/config/valve.html) published for that version on December 4, 2026. It does not specify an access logging configuration to deploy. Use only synthetic records or approved pre-existing evidence; do not test an external service, configure a live valve, send diagnostic HTTP requests, or access client data.

## 1. Determine where the observation was made

A Tomcat Valve participates in its Catalina request-processing pipeline. The Access Log Valve can be associated with different container levels—Engine, Host or Context. Placement matters because the relevant records may refer to distinct processing scopes. The documentation also explains that a request handled or rejected before reaching a container can be assigned to an applicable AccessLog implementation under specific rules. The absence of a row from one context's file therefore cannot exclude the existence of a corresponding request to another level or source.

An authorized source owner should supply historical configuration evidence, version and deployment identity, valve placement, output paths, record patterns, rotation assumptions and logs or configuration updates relevant to the request period. If multiple valves were enabled, collect the relationship among their represented scopes rather than presuming each row describes a unique network event.

Retain each original log as a separate source item. File names and rotation dates should not replace explicit event timestamps. Record collection window, known delays, completeness and missing portions. The Valve reference also discusses buffering and rotation; an archive's visible file size at acquisition time may not establish every expected row. If the application had multiple instances, inventory each instance and reverse proxy that could have handled the matching traffic. Make unrepresented instances visible in an exceptions list.

## 2. Read configured fields and their units

An access record does not carry a universal self-describing format: the Valve supports configurable patterns. Read a relevant source configuration or trustworthy historical representation before deciding what each delimited field means. Avoid anonymous parsing guesses for records containing quoting or punctuation, and preserve unparsed lines.

For this documented Tomcat version, notable pattern fields include:

| Pattern field | Documented observation | Do not substitute |
|---|---|---|
| %a | Remote address under applicable configuration | A named human or independently authenticated account |
| %m | HTTP request method | The success of a business operation |
| %s | HTTP response status | Transaction commit or business acceptance |
| %D | Processing duration in microseconds | A browser round-trip timer |
| %F | Duration to response commit in milliseconds | Proof all response bytes arrived |
| %B | Response body bytes as reported by the valve | Independent proof of full client receipt |

Use the actual pattern and exact release, rather than assuming units from another web server or historical Tomcat version. For example, a fictional value of 150000 in the documented microsecond-duration field equals 150 milliseconds. The same value in a field measured in milliseconds would denote a radically different duration. The label can prevent an arithmetic mistake, but it cannot recover an unknown clock or source processing boundary.

For response byte counts, the official reference notes a special case for asynchronous sendfile use: the Valve records the amount passed for writing because it does not observe the final actual write count in that situation. A response-byte field should not be elevated to definitive delivery evidence even if it appears exact.

## 3. Trace the provenance of the apparent client address

The [same Valve reference's Remote IP Valve section](https://tomcat.apache.org/tomcat-10.1-doc/config/valve.html#Remote_IP_Valve) describes a mechanism that uses trusted proxy-derived request information to represent an apparent client address, protocol and related properties. The original values can be restored before access logging. The relevant values are exposed as request attributes for an appropriately configured Access Log Valve to use. Merely discovering a Remote IP Valve in a configuration does not establish which address representation appears in a specific historical access line.

Review documentation and authorized historical configuration showing which proxy tiers were expected, which representation was used by the access logger and the relationship to the supplied proxy log. Address fields presented directly by a requester are not independently trustworthy merely because they occur in a header. Do not publicly disclose real addresses, forwarded headers, tokens or cookies. The address is an observation tied to a trust and network boundary, not a person attribution.

Keep the as-recorded address and inferred address context separate. Record unknown trust or configuration scope as unknown; do not retrospectively apply a present-day configuration to a prior deployment without evidence. A downstream request correlated with the proxy requires stronger linkage than a coincidence in time and path alone.

## 4. Reconcile a fictional multi-layer request

The following rows are a teaching representation only, not emitted access logs. Request tokens are invented; they represent a hypothetical mapped identifier retained by each supplied source rather than a claim that Tomcat automatically produces such a field.

| Row | Source | Token | Address/context | Response or outcome | Time or duration |
|---|---|---|---|---|---|
| O1 | Training reverse proxy | R17 | Received from approved synthetic client C | HTTP 200 | T1 |
| O2 | Tomcat host valve | R17 | Immediate proxy P | HTTP 200 | 152000 us |
| O3 | Tomcat context valve | R17 | Apparent client C | HTTP 200 | 152000 us |
| O4 | Application audit derivative | R17 | Training service account | Business outcome not committed | T2 |
| O5 | Tomcat default host valve | R18 | Immediate proxy P | HTTP 400 | 9000 us |

Assume the exercise explicitly establishes the token mapping, one proxy hop, a documented difference in effective address representation and known valve scopes. O2 and O3 are two compatible observations of a candidate single request, not proof of either two separate requests or two independent networks. The duration 152000 microseconds corresponds to 152 milliseconds, not 152 seconds. O4 states a distinct application-level outcome. It is compatible with an HTTP 200 response because an HTTP status does not establish an application's business rules. O5 does not establish entry into a specific application context; review the exact processing-boundary evidence.

Now remove the historical configuration showing that O3 used the appropriate proxy-derived attributes. The matching address string becomes insufficient for a claim about the original client. Next, suppose the log contains O2 and O3 but no request-token linkage. A time and path match alone should become a candidate correlation, not a definitive association. The worksheet answers are expected paper interpretations, not results of a Tomcat execution or measurement.

## 5. Establish a defensible denominator

If asked how many requests elicited an error, specify the source, scope, time basis, rotation coverage and duplicate policy. An aggregate of several valve levels may count a single request more than once. A single context can omit requests attributed to other contexts or early handling paths. Count malformed rows and missing configuration separately rather than excluding them without a record.

When analyzing request durations, distinguish the population actually represented from the service as a whole. If no trusted unit metadata exists, report the raw number and the missing unit evidence; do not fabricate a latency estimate. Where multiple sources represent different processing intervals, do not subtract them unless the relationship, unit and clock assumptions justify it.

Acceptance checklist:

- Preserve original source files and provenance, including their recorded instance and valve level.
- Qualify historical pattern, timezone, timing units, rotation and retention.
- Record effective remote address semantics and proxy trust evidence.
- Keep route correlation, HTTP outcome, application/business outcome and delivery distinct.
- Preserve ambiguities and source-row links in each normalized derivative.
- Obtain independent review before asserting a specific operation succeeded or a client was responsible.

No production request or native Tomcat test was run. This method is an educational review plan; it does not authorize logging sensitive fields or making configuration changes on any real service.
