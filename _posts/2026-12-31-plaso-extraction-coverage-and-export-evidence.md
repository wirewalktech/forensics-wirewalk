---
title: "Plaso timeline extraction: establish source scope, parser coverage and export lineage"
seo_title: "Plaso log2timeline, pinfo and psort Coverage Review"
description: "A version-scoped Plaso method for checking selected source representations, parser presets, warnings, storage sessions and downstream timeline exports against independent known answers."
date: '2026-12-31T10:43:00-05:00'
issued: '2026-12-31'
revised: '2026-12-31'
last_modified_at: '2026-12-31T10:43:00-05:00'
version: '1.0'
doc_id: WW-F-A-0068
author: Wirewalk Forensics Editorial
layout: article
editorial: true
slug: plaso-extraction-coverage-and-export-evidence
permalink: /writing/plaso-extraction-coverage-and-export-evidence/
content_type: Technical Guides
format: Step-by-step guide
topics: [Tool validation, Timelines, Evidence quality]
tools: [Plaso, log2timeline, pinfo, psort, Python]
platforms: [Cross-platform, Linux]
artifact_types: [Plaso storage file, Processing log, Filesystem metadata, Timeline export]
filesystems: []
methods: [Source inventory, Parser qualification, Coverage assessment, Derivative reconciliation]
use_cases: [Examiner training, Timeline extraction, Independent review]
level: Intermediate
version_scope: "Plaso 20261229 release and documentation labeled 20261229; verify installed tool, dependencies, options and source support. The optional fixture uses Python 3 on a local disposable Linux filesystem."
execution_status: "Documentation-reviewed Plaso procedure. Local CPython 3.12.16 fixture generation and two known-answer timestamp assertions executed; no Plaso native tools, actual evidence, images, forensic metadata extraction or timeline exports were tested."
prerequisites: [Evidence preservation foundations, Basic shell and Python use, An independently approved isolated lab with Plaso installed]
related: [normalize-timestamps-without-inventing-a-timeline, build-an-evidence-preservation-record, sha256-file-manifest-verification]
content_sha256: ac12cada5a0050a52316f46f335313b4346aea805f1c341d1dc89e58f87c19b2
---

A timeline file may contain hundreds of thousands of events yet lack the only record needed to answer an examination question. The number of rows is not a denominator for how much evidence was examined. With Plaso, a reviewer has to resolve three different questions: which source representation was processed, which extraction stages were actually used, and which extracted events survived conversion into an analyst's export.

This reference uses [Plaso's December 29, 2026 release](https://github.com/log2timeline/plaso/releases/tag/20261229) and the associated user guide. It concerns authorized offline analysis of an independently preserved working copy, or the wholly invented local training directory below. It does not cover live collection, encrypted-volume access, or recovering credentials. Plaso itself was not run for this article.

## Treat the three products differently

| Layer | Product to retain | Question for independent review |
|---|---|---|
| Source | Authorized working copy, inventory, digest and acquisition description | Which files, partitions, snapshots, or other representations were available? |
| Extraction | Plaso storage file, processing records and environment manifest | Which sessions, selected parsers, inputs and warnings are represented? |
| Presentation | Sorted or filtered export and its generation record | Which events and fields appear here, and what transformation or selection occurred? |

The [log2timeline guide](https://plaso.readthedocs.io/en/stable/sources/user/Using-log2timeline.html) explains how source files and directories or supported storage-image formats are processed into a storage file. That file contains extracted events and information about the extraction. The [pinfo guide](https://plaso.readthedocs.io/en/stable/sources/user/Using-pinfo.html) describes its inspection interface. The [psort guide](https://plaso.readthedocs.io/en/stable/sources/user/Using-psort.html) describes sorting, filtering and output conversion.

These are derivative products, not substitutes for the source. A working folder copied from an image can have different timestamps from the original filesystem representation. Access to a directory does not supply deleted records, unallocated storage, or omitted volumes. Record that boundary before comparing results.

## 1. Establish an independent known-answer inventory

For a small optional lab, prepare two harmless files in a new working directory with known modification times, separate from output. This is a controlled filesystem-stat exercise, not a forensic image. Run these command blocks in order in the same fresh, unprivileged dedicated shell, only in the approved isolated teaching environment with sufficient disk space. Stop if any command fails. The script does not touch any pre-existing file.

```sh
set -eu
lab="$(mktemp -d)"
test -n "$lab"
mkdir "$lab/source" "$lab/output"
python3 - "$lab/source" > "$lab/output/fixture-inventory.txt" <<'PY'
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import os, sys

root = Path(sys.argv[1])
known = [
    ("alpha.txt", b"synthetic alpha\n", 1706933100),
    ("beta.txt", b"synthetic beta\n", 1706936700),
]
for name, data, t in known:
    p = root / name
    p.write_bytes(data)
    os.utime(p, (t, t))
    actual = p.stat().st_mtime_ns
    assert actual == t * 1_000_000_000
    expected_utc = datetime.fromtimestamp(t, timezone.utc).isoformat()
    print(name, expected_utc, actual, sha256(data).hexdigest())
PY
```

The fixture-generation block above was executed locally in a new temporary directory with CPython 3.12.16 on December 31, 2026. Both timestamp assertions completed; the inventory contained the following two lines. This records only file creation and verification of assigned timestamps, not Plaso extraction or export.

```console
alpha.txt 2024-02-03T04:05:00+00:00 1706933100000000000 1e3a83efc01836573bb7a8120e5ca6215b7fbf4f3cc9ac8bf2986564d8ed0d75
beta.txt 2024-02-03T05:05:00+00:00 1706936700000000000 be3ebb92140987d338771eedf9834ecb1f842d2e534fe68d9a8f28f983ee2f26
```

The two intended modification instants differ by one hour. The printed values describe the new lab files, not their contents before acquisition or a real file-history scenario. The assertion requires the filesystem to represent the assigned whole-second timestamp accurately. Record a failure instead of changing your known answer. The inventory includes only the two deliberate file modifications: directory metadata, access times affected by subsequent reads and inode-change time may differ. A row count of precisely two is therefore **not** the acceptance criterion.

Reserve a fresh output path for each execution. Preserve the inventory and verify the source-copy digests and relevant stat observations after review; record any changes to source metadata separately. For actual evidence, an approved examiner chooses a qualified preservation method with suitable write protection.

## 2. Record what could be parsed

Record the installed environment and the available parsers before running. In the cited release, `filestat` is the name of the filesystem-stat parser ([parser API reference](https://plaso.readthedocs.io/en/stable/sources/api/plaso.parsers.html)). Confirm it appears in the installed parser list.

```sh
log2timeline.py --info > "$lab/output/environment.txt"
log2timeline.py --parsers list > "$lab/output/parser-list.txt"
log2timeline.py --parsers filestat \
    --logfile "$lab/output/extraction.log" \
    --storage-file "$lab/output/stat-only.plaso" \
    "$lab/source"
```

These are documentation-derived commands, not a recorded execution. Save stdout, stderr, exit status and all process-specific logs when actually running the exercise. Do not continue if extraction fails, the source scope differs or any unexpected prompt expands the authorization boundary.

A parser is not an inventory of every artifact. The log2timeline documentation distinguishes individual parsers, format-specific plugins and grouped presets. Without an explicit parser selection, preprocessing can choose presets based on characteristics of a detected operating system, or fall back to broader parser selection. An explicit expression overrides that behavior. Both runs with the same tool version can therefore use different parsers.

For scope-sensitive work, preserve the exact version of the parser expression, artifact definitions, applicable file filter, time-zone policy, selected source representation and any preprocessing decisions. Source-selection filters reduce what is supplied for parsing; parser selection changes what interpreters operate. The [collection filter reference](https://plaso.readthedocs.io/en/stable/sources/user/Collection-Filters.html) notes important limitations for nested or composite inputs. Never infer coverage of an archive's members from a path-level rule alone.

## 3. Audit extraction before exporting

Inspect the storage file using the documented information interface.

```sh
pinfo.py "$lab/output/stat-only.plaso" \
    > "$lab/output/storage-summary.txt"
pinfo.py --sections events,warnings "$lab/output/stat-only.plaso" \
    > "$lab/output/events-and-warnings.txt"
```

The storage summary can identify sessions, source counts, events by parser or data type, and warnings. Preserve it alongside the file. When warnings show failed extraction or timestamp interpretation, record the affected input and parser, not merely a grand total.

For this fixture, establish whether the storage reports filesystem-stat observations associated with the intended lab source. Verify that the observed extraction matches the narrow parser configuration and account for any unexpected session, input or abandoned processing. A warning-free report is useful but insufficient: an excluded file might never have reached the parser, and unsupported formats may have no recognized events.

## 4. Keep the export conditional on its transformation

Work from a separately identified derivative copy of the retained storage file. The documented output module named `json_line` produces JSON lines. Confirm availability with the installed version before processing.

```sh
cp "$lab/output/stat-only.plaso" "$lab/output/review-copy.plaso"
psort.py -o json_line -w "$lab/output/review.jsonl" \
    "$lab/output/review-copy.plaso"
```

Record the exact command and format, time-zone policy, filter expression (including none), duplicate handling and output digest. The psort manual notes that its ordinary export merges detected duplicates. Do not silently equate exported row counts with storage event counts. Different timestamp descriptions can refer to one source file, while independent records can share an instant. Confirm field semantics and match by source reference and timestamp type rather than sorting order alone.

Acceptance observations for the planned lab:

| Independent fact | Expected review observation, not measured |
|---|---|
| Alpha and beta files each have a known modification timestamp | A corresponding filesystem modification observation for each, attributable to the intended file |
| Their known modification times differ by one hour | UTC values reconcile to the independent inventory; unrelated timestamps do not invalidate this relationship |
| Extraction selected only the documented stat parser | A result report consistent with that narrow method; no assertion about arbitrary text-log parsing |
| Storage and export are separate derivatives | Both are identified, retained and link to the same source and execution record |

On discrepancy, check installed versions, source path, timestamp description, time-zone policy, warnings and output conversion before rerunning. Use fresh output filenames; never silently replace prior failed results.

## Report negative findings within the method boundary

A defensible report might state that no qualifying record was identified in a named export generated from a specified storage session, under a specified parser and source scope. It must add whether extraction warnings or missing representations limit the observation. That is not the same statement as no event occurred.

For real work, preserve the original source independently, document authorization and seek qualified examiner review where the stakes require it. The synthetic procedure tests one narrow known-answer relationship if executed; it does not validate every Plaso parser, recover anything, or measure performance. Keep evidence and analysis products separate, and retain approved records before removing only your disposable lab directory.

## Primary references

- Plaso, [release 20261229](https://github.com/log2timeline/plaso/releases/tag/20261229).
- Plaso, [Using log2timeline.py](https://plaso.readthedocs.io/en/stable/sources/user/Using-log2timeline.html).
- Plaso, [Using pinfo.py](https://plaso.readthedocs.io/en/stable/sources/user/Using-pinfo.html).
- Plaso, [Using psort.py](https://plaso.readthedocs.io/en/stable/sources/user/Using-psort.html).
- Plaso, [collection filters](https://plaso.readthedocs.io/en/stable/sources/user/Collection-Filters.html) and [parser API reference](https://plaso.readthedocs.io/en/stable/sources/api/plaso.parsers.html).

Documentation reviewed December 31, 2026.
