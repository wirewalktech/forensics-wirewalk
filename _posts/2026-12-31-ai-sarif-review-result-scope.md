---
title: 'AI-assisted code scanning review: separate SARIF alert identity from source and scan scope'
seo_title: 'AI DevSecOps: Review SARIF Alert and Scan Evidence'
description: Qualify AI-assisted code-review summaries by reconciling SARIF tool and rule identity, source revision, location
  fingerprints, scan coverage and independent review.
slug: ai-sarif-review-result-scope
date: '2026-12-31T20:00:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T20:00:00-05:00'
version: '1.0'
doc_id: WW-F-A-0099
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/ai-sarif-review-result-scope/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- AI-assisted security
- Application security
- Software supply chain
- Evidence quality
tools:
- SARIF 2.1.0
- Evidence worksheet
platforms:
- Cross-platform
artifact_types:
- SARIF result
- Rule descriptor
- Source revision
- Analysis run
- Review decision
filesystems: []
methods:
- Scope assessment
- Result reconciliation
- Source verification
level: Intermediate
use_cases:
- Defensive security engineering
- Evidence review
- Examiner training
version_scope: SARIF 2.1.0 subset documented by GitHub code scanning; documentation reviewed December 31, 2026. Platform-neutral
  review principles; GitHub-specific behavior is labeled.
execution_status: Documentation-reviewed fictional tabletop only; no code scanner, SARIF validator, source repository, code-hosting
  API, vulnerability or AI model was exercised.
prerequisites:
- Basic source-control concepts
- Basic static analysis terminology
- Authorized synthetic report records
related:
- verify-ai-vulnerability-prioritization-kev
- ai-holdout-test-evidence-integrity
- forensic-finding-reproduction-record
- sha256-file-manifest-verification
ai_pillar: Security with AI
series_id: D09
content_sha256: a45c18eedf1f861e79e350a5795aa66766a7589de2b2c8adedaaf4ecf49c60ae
---

An AI assistant asked to summarize static-analysis results may say that a vulnerability was fixed because an alert disappeared, or count similarly worded findings as duplicates. A result log can supply important evidence for an engineering review, but the meaning of any result depends on the analyzed source, the effective rules, how results were identified and what actually completed. Disappearance from a dashboard is a narrower observation than removal of a vulnerable condition.

This method is a review of supplied, authorized analysis records. It uses invented report fragments in a paper exercise. Do not upload code, findings, configuration, confidential review material or real vulnerability details to an AI or third-party service for training.

## 1. Know the result-exchange format

The [GitHub code scanning documentation on SARIF files](https://docs.github.com/en/code-security/concepts/code-scanning/sarif-files) describes SARIF as a standard JSON representation for static-analysis output. GitHub accepts a subset of SARIF 2.1.0. Its [supported-property reference](https://docs.github.com/en/code-security/reference/code-scanning/sarif-files/sarif-support) describes tool components, results, rule references and source locations. A complete specification and one platform's supported subset are not identical.

A rule descriptor identifies a kind of check and may carry metadata used to interpret the result's message and severity. A result describes a particular analysis observation, such as a reported location. The same rule can trigger several results, and two rules can point to overlapping lines. A result identified by a rule ID alone is not unique; neither text equality nor a shared line number establishes that two results are the same defect.

GitHub documents using `partialFingerprints`, stable rule identifiers and consistent paths to correlate results across analyses. Such a fingerprint is an alert-matching aid in the platform, not a cryptographic proof of source identity. A reviewer still needs source revision and file identity, as well as tool and ruleset context. Preserve the original report and verify its integrity separately.

## 2. Establish analysis scope and provenance

Before interpreting an assistant's summary, identify which source revision and files were considered. For a pull-request review, the compared revision can differ from the latest default branch. A branch name is mutable; use an immutable commit identifier for each actual analysis when available. Preserve the approved rule configuration, language coverage, scan exclusions, report version, tool name and version, execution identity and completion status. Do not assume every one of these fields is guaranteed to exist in an ingested SARIF file: correlate independent build or scan receipts.

| Record | Key question |
| --- | --- |
| Immutable source revision | What exact source was reviewed, and is the named path valid for that revision? |
| Scan configuration | Which rules and exclusions were effective for that invocation? |
| Run receipt | Did the intended analysis complete; what errors or skipped inputs were reported? |
| SARIF result | Which tool, rule, path, location and matching properties actually support the observation? |
| Ingestion receipt | Did the platform accept the whole intended derivative; which alert identity is mapped to the raw result? |
| Analyst review | Was the source reviewed by an authorized reviewer; with what decision, rationale and limits? |

The relative paths represented by SARIF locations are especially important when analyzing multiple checkouts or modules. GitHub describes normalizing paths using an identified source root. Capture the exact relationship between scanner paths and the repository analyzed. Reject a guessed path translation when it would map results to a different file. Use working derivatives for normalization and do not overwrite the original report.

A scan may complete normally for one language while excluding another. A report might list zero results because no matching checks ran, a report was filtered, or there were genuinely no observations under that configuration. A complete run with zero reported findings still cannot establish absence of defects beyond the method's capabilities.

## 3. Forensic tabletop: reconcile three fictional runs

Assume two immutable but invented source revisions R1 and R2 and one scanner family called Training Scan. The identifiers below are labels, not genuine commit hashes. The source files and alert records are not real.

| Run | Source | Tool/rules | Scope and result evidence |
| --- | --- | --- | --- |
| run-a | R1 | Training Scan 1, policy p1 | Three authorized source modules scanned; rule CHECK-01 result F1 at module A, another CHECK-01 result F2 at module B |
| run-b | R2 | Training Scan 1, policy p1 | Three modules declared; execution receipt says module B skipped after parser error. CHECK-01 F1 now appears at a shifted line |
| run-c | R2 | Training Scan 2, policy p2 | Three modules processed; CHECK-01 disabled. No CHECK-01 results in supplied report |

An assistant claims that F1 is a new finding because the line number changed, F2 is fixed because run-b omitted it, and run-c eliminates all remaining issues.

Review each proposition independently.

1. Compare F1's recorded rule, fingerprint, path and source revision. A stable fingerprint under the declared matching method supports a candidate correlation; inspect the authorized source and change context for whether the observation still represents the same condition. The line movement alone establishes neither newness nor persistence.
2. The absence of F2 from run-b does not support remediation because module B did not complete analysis. Preserve the missing coverage and parser error as a separate result. Do not silently set its state to resolved.
3. Run-c changed both tool and effective rule policy. CHECK-01 did not run, so absence of a corresponding finding cannot demonstrate that the previously observed condition was absent. It also does not prove that the new tool is inferior; the exercise contains no effectiveness data.

The worksheet outcome is three qualified dispositions: candidate correlation requiring source review; unknown because coverage is missing; and non-comparable because the relevant rule was disabled. These are narrower than a scanner's severity classification and differ from a remediation decision. If an analyst wishes to prove remediation, they must define an authorized test of the specific condition and independently inspect the source change and equivalent or properly validated control coverage.

## 4. Use AI as a proposal layer, not the decision record

A model may help group report rows, draft source-review questions or identify inconsistencies. Each proposed result should have a pointer to the raw run identity, result record and source revision. Keep the input snapshot, instruction version, assistant output and reviewer disposition. Check result counts using deterministic parsing rather than the assistant's prose. Make sure counts distinguish raw results, correlated alerts and reviewed issues; these are different denominators.

Decide who is authorized to mark a finding false positive, duplicate, accepted exception, remediated or awaiting review. AI-generated advice does not itself change those states. Preserve triage reasons and approval scope for exceptions. If the assistant points to code that no longer exists in the identified revision, mark its proposal unresolved rather than adapting the citation to a similar file.

Do not test on real private repositories as part of the exercise. Use the paper records above and a blank copy of the worksheet. If you later build a local fixture, include skipped modules, rule-policy differences and duplicate records with deliberately similar messages. Compare known answers for those cases rather than claiming overall scanner performance.

## Sources and execution limits

- [GitHub: About SARIF files for code scanning](https://docs.github.com/en/code-security/concepts/code-scanning/sarif-files).
- [GitHub: SARIF support](https://docs.github.com/en/code-security/reference/code-scanning/sarif-files/sarif-support), particularly the supported subset, matching, rules/results, tool components and path handling sections.
- [NIST SP 800-218, SSDF v1.1](https://csrc.nist.gov/pubs/sp/800/218/final), February 2022, gives broader secure-development context; this article does not assert a compliance assessment.

Reviewed December 31, 2026. The tabletop is conceptual and manually reasoned, not a SARIF conformance test, scan, source-code examination or model evaluation. It cannot validate any particular fingerprint algorithm, code-scanning platform, quality of fixes or analysis effectiveness.
