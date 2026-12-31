---
title: "Debian package forensics: distinguish dpkg status, installed payload and transaction history"
seo_title: "Debian dpkg Package Status and History Evidence"
description: "Interpret dpkg status records with an isolated native query of three fictional packages; distinguish retained configuration, unpacked state, installed payload and dated history."
slug: debian-dpkg-status-history-evidence
date: '2026-12-31T15:15:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T15:15:00-05:00'
version: '1.0'
doc_id: WW-F-A-0091
author: Wirewalk Forensics Editorial
layout: article
editorial: true
permalink: /writing/debian-dpkg-status-history-evidence/
content_type: Technical Guides
format: Reproducible lab
topics: [Linux artifacts, Endpoint evidence, Evidence quality, Incident response]
tools: [dpkg-query, dpkg]
platforms: [Linux, Debian]
artifact_types: [dpkg status record, Package version, Package transaction log, Package-owned file inventory]
filesystems: []
methods: [State interpretation, Inventory reconciliation, Known-answer validation]
level: Beginner
use_cases: [Examiner training, Endpoint inventory review, Defensive incident response]
version_scope: "Debian trixie dpkg/ dpkg-query manpages reviewed December 31, 2026. Native dpkg-query 1.22.22 amd64 used only against a synthetic status database. Not a claim about every Debian-derived distribution or package state."
execution_status: "Two native local dpkg-query 1.22.22 runs read the three known fictional status paragraphs in a temporary admin directory, producing identical output. Three exact expected records checked. No system package database, package installation, package payload, real logs or endpoint was examined."
prerequisites: [Evidence preservation foundations, Basic Linux package concepts, Local unprivileged training shell with dpkg-query]
related: [systemd-journal-native-export-json-evidence, linux-audit-event-assembly-and-loss-evidence, build-an-evidence-preservation-record, sha256-file-manifest-verification]
content_sha256: 8be031291e119cc01b970a49a18157b01dc80d3ade9d558f377109e1c7ab84a0
---

A package inventory often begins an endpoint investigation, vulnerability assessment or recovery review. A line containing a package name and a version looks definitive. But a package manager's database may retain configuration after removal, record a package that was unpacked but not configured, or describe the recorded installed state without proving which bytes existed or were running at a particular time.

This guide focuses on the Debian dpkg administrative record and a bounded native query against three invented package paragraphs. It does not inspect the local host's actual package database, identify a vulnerable package, execute package maintenance scripts or modify any deployed software.

## Identify what a package record actually represents

Debian's [dpkg-query reference](https://manpages.debian.org/trixie/dpkg/dpkg-query.1.en.html) describes querying the dpkg database and its configurable administration directory. Its formatted output includes separate virtual fields for the requested status, recorded state and error flag. The [dpkg reference](https://manpages.debian.org/trixie/dpkg/dpkg.1.en.html) describes the package states and selections. These are related but separate concepts.

For example, the desired action may be installation while the state indicates unpacked files not yet configured. A deinstall selection with a config-files state can represent remnants of removed software rather than a currently installed executable package. An error flag is additional context, not a timestamp. The exact package identity should include architecture and recorded version; do not collapse records solely on a base name.

There are at least four separate questions:

| Question | Relevant representation | Limitation |
|---|---|---|
| What state did the acquired database record? | Specific preserved status database and query | Not independent filesystem verification |
| What packaged files were recorded? | Relevant administrative inventory records | Does not by itself prove their bytes or completeness |
| What changed and when? | Preserved transaction histories and log-retention context | Logs may be absent, incomplete or differently timed |
| What was actually deployed or executing? | Authorized filesystem/process/service evidence with identity and time | State and execution cannot be inferred from package name alone |

Report the question before selecting a tool. An inventory used for a recovery checklist may not answer the same historical question as a timeline of installation events.

## Preserve the context before making a derivative

In a separately authorized examination, record the provenance and acquisition time of the administrative database that was actually supplied. Modern systems can have different filesystem roots, images, containers or snapshots; a database from one root does not describe all other roots. Record whether the material is a source image, copied administrative directory, exported list or a reconstructed working copy.

A current package database and a historical log set can have different coverage. If the latter has rotated or is incomplete, a current-state record cannot supply the missing times. Similarly, a package log line is not proof that a later state persisted unchanged. Preserve both representations when within scope and label the coverage boundary.

Do not run package repair, installation, removal, upgrade or cleanup actions for an evidence review. Reconstructing a package database from an original would change its representation; if a qualified examiner needs reconstruction, use an authorized working derivative and document exactly what was changed. The present lab avoids reconstruction entirely.

## Native query of three synthetic paragraphs

The provided text is intentionally formatted like a dpkg status file. It contains three fictional packages; there are no package archives or scripts. This makes the meaning of each result independently checkable without any installed software corresponding to those names.

| Fixture identity | Desired action | Recorded state |
|---|---|---|
| training-alpha, amd64, 1.2-3 | install | installed |
| training-beta, all, 2.0-1 | deinstall | config-files |
| training-gamma, amd64, 3.1-4 | install | unpacked |

Download the [status fixture](/assets/labs/dpkg-status-review/status-fixture.txt), [bounded shell script](/assets/labs/dpkg-status-review/review.sh), [instructions](/assets/labs/dpkg-status-review/README.md) and [captured result](/assets/labs/dpkg-status-review/results.txt). Place the script and fixture together in a new user-owned training folder. Inspect the script before running it. The only package-manager command in it is a dpkg-query operation explicitly directed at the temporary directory holding the synthetic status file, not the normal host database. No elevated privileges are needed.

```sh
sh review.sh
```

The command inside the script requests the binary package identity, architecture, version and three specific status components; the pipe character separates fields. Output is first written to the temporary folder, and only sorted after the native command succeeds. The temporary folder is removed on exit.

The observed output below came from Debian dpkg-query 1.22.22 (amd64). Two separate local executions returned identical bytes. Three independently specified expected lines matched exactly; no fourth package appeared.

```text
training-alpha|amd64|1.2-3|install|ok|installed
training-beta|all|2.0-1|deinstall|ok|config-files
training-gamma|amd64|3.1-4|install|ok|unpacked
```

A report that counts all three rows as installed packages would disagree with their recorded state. Counting just the first row as having the recorded state installed agrees with the fixture, but still does not show that any package-owned files exist: the exercise has none. The third row demonstrates why requested action and state should remain distinct columns.

Do not silently reinterpret a failed native query as no packages. Record its return status and any diagnostics. Check the expected row count against an independent fixture specification. This exercise validates a single version's behavior on three well-formed records only. It does not validate arbitrary damaged databases, multi-architecture resolution, package file inventory, installation histories, dpkg log parsing, package integrity or vulnerability applicability.

## Reconcile inventory with the historical question

Suppose a fictional report needs to assess a claim that training-alpha was installed at a particular earlier time. The current status row alone is insufficient. A review plan should identify the relevant retained transaction log segment, its time convention and acquisition scope, the affected package identity and architecture, and the observed later state. If log coverage cannot establish the time of installation, say so instead of using the database capture time as the installation time.

If the report instead asks whether a file was present, the database supplies an inventory lead. An authorized examination of the relevant image or working copy can compare the independently expected path and bytes. A matching name alone does not establish a file's integrity; a matching package version in a database does not establish the provenance of an executable outside the package manager's control. Record the verified byte-level result separately from the inventory observation.

For vulnerability work, preserve the distinction between an inventory record and applicability evidence. Distribution-specific security advisories, backported changes, the actual deployed component and operational context may affect applicability. No vulnerability or patch recommendation is inferred from this synthetic inventory.

## Acceptance checklist

- Identify the acquired root, administrative dataset, source hash and acquisition boundary.
- Preserve the exact query and tool version, status fields and query return code.
- Distinguish desired action, recorded state and error flag. Keep architecture and version in the key.
- Record the applicable history window, any missing logs and the relationship to the state snapshot.
- If relevant, corroborate package-owned-file presence or executable state through independently scoped evidence.
- Keep inventory claims, historical conclusions and unknowns separate in the report.

A second examiner should be able to repeat the same three-row fixture and explain what each row supports without asserting installation time, actual file presence, execution or attribution. Those stronger conclusions require other authorized evidence.
