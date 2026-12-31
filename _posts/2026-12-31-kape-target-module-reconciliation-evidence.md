---
title: 'KAPE evidence review: distinguish target collection from module processing'
seo_title: 'KAPE Targets vs Modules: Collection and Parser Evidence'
description: Reconcile KAPE target selection, acquired file inventories and module outputs in a controlled
  offline workflow without treating triage as complete imaging.
slug: kape-target-module-reconciliation-evidence
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0076
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/kape-target-module-reconciliation-evidence/
content_type: Research & Evidence Methods
format: Technical reference and tabletop
topics:
- Endpoint evidence
- Windows artifacts
- Tool validation
- Evidence quality
tools:
- KAPE
platforms:
- Windows
artifact_types:
- Target configuration
- Module configuration
- File manifest
- Parser report
- Collection log
filesystems: []
methods:
- Target expansion review
- Collection reconciliation
- Parser lineage
- Coverage assessment
level: Intermediate
use_cases:
- Examiner training
- Triage validation
- Investigation reporting
version_scope: Eric Zimmerman KapeDocs Getting Started and KAPE overview; public KapeFiles repository
  and module guide, living documentation reviewed December 31, 2026. No executable or configuration
  commit was exercised; record the actual versions for supplied outputs.
execution_status: Source-reviewed offline review method and fictional tabletop. No KAPE executable,
  target collection, module execution, Windows endpoint, real image or parser was accessed or run.
prerequisites:
- Evidence preservation foundations
- Windows file hierarchy concepts
- Supplied offline training manifests and outputs
related:
- build-an-evidence-preservation-record
- windows-registry-hive-transaction-log-evidence
- autopsy-ingest-coverage-and-integrity
- sha256-file-manifest-verification
- procmon-trace-filter-export-coverage
content_sha256: 429e5cb9d6b1e7ae3e20c727c389f71f58d39e0e949f6620d227d604010b6bb1
---

KAPE is a selective triage system, not an assurance that all artifacts on a drive were preserved. Review its target selection and its processing modules as two different transformations of evidence. The [KAPE documentation overview](https://github.com/EricZimmerman/KapeDocs/blob/master/index.md) explains the distinction: the tool uses configuration to acquire selected files and can run separate processors against inputs. A useful review of supplied KAPE material needs the actual collection plan and the identity of each analysis stage, not only the final reports.

This procedure is for existing authorized offline output or an invented training set. It does not describe how to acquire locked files, gain device access, run KAPE on a live endpoint, or execute third-party modules.

## 1. Build an evidence package inventory

The collection package should retain source-identification records, original KAPE logs, selected target configurations and dependent definitions, copies of acquired material, and associated file metadata. The processing package should separately retain module selection, configuration, actual processor executable version, input selection, execution records, and output files. An independently preserved read-once manifest should label the relationships.

Review the actual KAPE version and configuration identifiers recorded in that package. The author's [Getting Started guide](https://github.com/EricZimmerman/KapeDocs/blob/master/Pages/2.-Getting-started.md) describes separate directories for collection and processing configurations. The [community KapeFiles repository](https://github.com/EricZimmerman/KapeFiles) maintains those definitions independently of the KAPE executable. A package built from a newer definition may differ even with the same installed KAPE version. Conversely, the same definition can behave differently with a different helper binary or OS build. Record both identities rather than using a single tool-version string.

If the configuration was not preserved, establish that fact before trying to reconstruct scope from target names. A current copy of a public definition is not proof that an identically named version was used at collection time. Do not update old evidence packages or download alternative executable dependencies as part of an evidence review.

## 2. Review target expansion

A target defines what material is sought. Compound selections can refer to multiple target definitions. The [KapeFiles target organization](https://github.com/EricZimmerman/KapeFiles/blob/master/Targets/README.md) separates configurations for different groups of artifacts and includes compound selections. A human-readable category provides useful context but does not enumerate everything actually requested.

For each selected target, document the effective definition and child definitions, the supplied source scope, the original file identifiers in the acquisition record, and exceptions reported. Account for intersections between selected targets: a single file can qualify under more than one rule. A list of two definitions with one common source object does not necessarily imply two unique objects. Preserve aliases and original paths as contextual metadata; do not de-duplicate different files just because basenames match.

A complete review also separates files whose presence was expected from files that the target was configured to seek. A target might request optional material whose absence is ordinary on a given system. Establishing whether an artifact should exist requires platform and configuration context. An unreported file cannot be classified as deleted without further evidence.

## 3. Review module processing independently

A module tells the framework which processors to execute and what inputs or output format they specify. The community [module guide](https://github.com/EricZimmerman/KapeFiles/blob/master/Modules/ModuleGuide.guide) illustrates configurable processors and format-specific settings. The module output is therefore shaped both by the files received and by those settings and binaries. A successful processing record does not supply the bytes for an artifact that was never collected.

Establish actual input identity rather than assuming all acquired files were parsed. Record skipped files, unsupported formats, missing dependencies, parser errors, empty results, reported truncation, and filters. Separately preserve any execution configuration that changes the output columns or time representation. A CSV exported for human review may be smaller than the full native parser result. When field interpretation matters, use one independently approved test fixture to establish the relevant parser behavior. This article has not tested any such executable.

Some KAPE modules are intended for a different scope than offline processing. This is why their definitions must be reviewed before any authorized laboratory execution. A module name or community repository entry does not establish that executing it is safe or within scope. For this exercise, do not execute modules at all.

## 4. Use a file-to-row lineage sheet

For each material observation in a derived report, record which preserved input or inputs supported it. Reference the original file identifier, package member path, content hash, parser name and version, output record locator, and any normalization. Keep the original values alongside normalized display values. If the parser has discarded source offsets or does not expose a stable row identifier, record that limitation rather than generating an apparent source locator.

The lineage sheet also records negative findings. If a captured file was actually processed with verified parser support and no qualifying row was found, say exactly that. If no captured file was supplied, say the parser could not examine it. If a parser failed, preserve both the error and the original material; “no row” cannot establish absence of source evidence.

Do not add parser output to the acquisition manifest under the original artifact's identity. Assign a derivative identifier and record the transformation. A cryptographic digest of a report says nothing about whether the parser correctly interpreted the retained source.

## 5. A closed paper exercise

The following records are invented to teach reconciliation. No KAPE syntax or output schema is implied.

| Acquired-object ID | Target context | Delivered status | Module disposition |
|---|---|---|---|
| E01 | T01 and T02 select same path | Received, one manifest entry | M01 processed, two derived rows |
| E02 | T02 | Received | M01 unsupported input |
| E03 | T01 | Error recorded, no file delivered | No input |
| E04 | T03 | Received | M02 not selected |
| E05 | T03 | Received; duplicate basename of E04, distinct source path | M03 processed, zero matches |
| E06 | Unexplained acquired entry | Received | Processing history absent |

A complete answer to this worksheet identifies five delivered unique objects, one requested object for which acquisition failed, two module-processed objects with known outcomes (one with two matches, another with none), an unsupported input, one unprocessed input, and one object with unidentified processing history. It also marks the collection scope of E06 unknown rather than silently treating it as part of T03.

For E01, the duplicate target membership is not a duplicate file or two independent observations. For E02, collection succeeded but processing did not establish a usable result. For E04, nonselection of its module does not mean lack of interesting evidence. For E05, zero reported matches is not a statement about E04, the whole endpoint, or any content the parser could not interpret. E06 needs further provenance before use in a reported conclusion.

Try substituting an additional report whose filename says M01 but has no recorded version, input hash, or execution log. That report does not resolve the gaps. It is an additional derivative of uncertain lineage, to be preserved apart from accepted source evidence.

## 6. Reporting and handoff

Report two coverage statements: the selected collection scope, then the subset actually processed. Include counts with their denominator and clearly distinguish unique captured objects from target memberships or parsed rows. Preserve the limitation that selective triage does not provide a complete sector image or all potential historical artifacts. A later, separately authorized acquisition or parser run would be documented as new material with its own provenance.

Suitable report wording: “The supplied KAPE package contained five identifiable acquired objects; one further requested object had a recorded collection error. The two documented processing outcomes were restricted to E01 and E05. Additional package entries have unresolved processing lineage.” This narrow claim is more useful than describing the analysis as complete. Its independent review trail tells the next examiner exactly which configuration record or input evidence they need to establish.
