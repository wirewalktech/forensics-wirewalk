---
title: 'Jupyter notebook evidence: separate serialized cell source, stored output
  and execution chronology'
seo_title: 'Jupyter Notebook Evidence: Cell IDs, Stored Outputs and Execution Counts'
description: Review notebook 4.5 JSON evidence without executing code; distinguish
  bytes, cell order, source and persisted outputs using generated fictional notebooks.
slug: ai-jupyter-notebook-cell-output-evidence
permalink: /writing/ai-jupyter-notebook-cell-output-evidence/
layout: article
editorial: true
author: Wirewalk Forensics Editorial
date: '2027-01-01T19:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T19:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0244
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- AI security
- Digital preservation
- Evidence quality
- File formats
tools:
- Jupyter Notebook documentation
- Python
- JSON
platforms:
- Cross-platform
artifact_types:
- Notebook JSON
- Cell ID
- Code source
- Persisted output
- Execution count
filesystems: []
methods:
- Provenance documentation
- Representation reconciliation
- Known-answer validation
level: Intermediate
use_cases:
- AI research evidence review
- Reproducibility review
- Data science artifact preservation
version_scope: Jupyter nbformat 5.10 documentation, Notebook JSON schema 4.5 cell-ID
  rules; CPython 3.12.16 standard-library local fixture.
execution_status: Ten known-answer checks repeated twice on generated notebook-shaped
  JSON files using Python, not nbformat or a Jupyter runtime. All stored result strings
  are invented; no cell execution, notebook application, model or real research data
  tested.
prerequisites:
- JSON objects and arrays
- Byte digests
- Authorized offline working copies
related:
- ai-execution-replay-reproducibility-evidence
- ai-report-citation-resolution-and-support
- ai-training-dataset-lineage-release-evidence
- build-an-evidence-preservation-record
ai_pillar: Security of AI
series_id: A16
content_sha256: f57e282df66cd4c0044ec30f7857e98b22becba54c5f48714ccdd22aacc72bbe
---

A research evaluator receives a Jupyter notebook containing a model evaluation, several reassuring tables and an execution count next to each code cell. A subsequent version has the same cell IDs and displayed results, but a changed line of source. Does this show that the changed code produced those results?

The notebook is a structured document containing separate representations of source and stored outputs. The presence of both in one file creates a useful association, not a verified execution receipt. This guide addresses that distinction in an authorized offline review of research artifacts. Inspecting notebook JSON does not require running its code, rendering active output or connecting to a kernel.

## 1. Read the appropriate document-format rules

In the official [nbformat 5.10 file-format documentation][nbformat], a notebook has a top-level cell list, format-major and minor numbers, and metadata. Code cells separately contain source, an execution count and a list of persisted output objects. Execution count can be an integer or null. The notebook may contain multiple forms of output, including stream records, rich MIME representations and errors.

For format 4.5, cell IDs have a limited permitted character set and length, and must be unique within that notebook. They are useful for locating a logical cell within a version, but they are not global authenticated identities or execution identifiers. IDs may be reused across notebook revisions. The documentation also notes that common multiline text values can be serialized as either one string or an array of strings whose concatenation represents that text.

The file-format requirements establish the document structure. They do not establish which code actually ran, whether displayed output is correct, the user responsible for edits, whether inputs were complete or that the kernel ran under claimed dependencies.

| Notebook layer | Review scope |
| --- | --- |
| Whole document bytes | Preserve original acquired bytes, digest, source identity, custody and acquisition times |
| Cell structure | Document format, position, ID, type and the schema/extraction version applied |
| Source | Recursively relevant code and text, derived representation, content hash |
| Stored output | Output type, preserved serialized representation, metadata and all relevant output data |
| Execution information | Stored cell and result execution counters, kernel metadata and separately acquired approved execution records |
| External dependencies | Data release, configuration, packages, kernel/environment identities and any authorized replay receipts |

Notebook metadata is generally optional. If a field is absent, state that absence within the examined copy; do not infer that a missing field proves a particular kernel or operation did not exist.

## 2. Preserve before using a viewer

Use the evidence-handling procedure approved for the scope. Establish the exact notebook object and version from the authorized repository or archival source, preserve its original serialization, and hash the working copy separately. Record the format interpretation and whether the evidence includes only a notebook export or also approved, separately preserved execution and dependency records.

Do not start a notebook server or open active rich representations to perform this review. Treat unfamiliar notebook sources, HTML/JavaScript output, attachments and external references as untrusted data. Use approved, constrained extraction methods on isolated copies. Do not execute unknown cells, install libraries demanded by a document, fetch external URLs found in output, or disclose sensitive cells to external services. In real examinations, preserve necessary source artifacts using qualified tools and separately authorized handling procedures.

Distinguish the raw whole-file digest from any derived cell hashes. A normalized source digest over the concatenation of multiline strings is useful for that specific comparison. The digest does not identify the original serialized bytes or normalize language semantics; seemingly trivial edits can affect behavior. A derived output digest must declare its serialization and selected fields. A notebook may represent one output in several media formats, each needing appropriate treatment when relevant.

## 3. Compare identity and chronology separately

Suppose cell alpha contains a result string and stored count 7, followed by cell beta with count 3. This could reflect the document's current order rather than kernel chronology, reruns, edits, imported results or other histories. Counts alone do not establish what happened. Even when counts increase monotonically, they are recorded properties of the notebook, not a complete runtime event sequence.

A changed cell source with unchanged output is a provenance question. It is not sufficient evidence of deliberate misrepresentation and it does not establish the output came from the edited code. Likewise, identical cell source and count with changed output cannot establish the cause of the difference.

For a review packet, compare source and output independently and retain a cell-order record rather than using an ID mapping alone. IDs may align cells across the two versions under review, but an ID collision or absent ID in an applicable format requires resolution. In formats before 4.5, the later required cell-ID convention should not be imposed retroactively.

## 4. Reproduce source and stored-result comparisons

Download [lab.py](/assets/labs/ai-jupyter-notebook-cell-output-evidence/lab.py), [README](/assets/labs/ai-jupyter-notebook-cell-output-evidence/README.md), [observations](/assets/labs/ai-jupyter-notebook-cell-output-evidence/observations.txt) and [SHA-256 manifest](/assets/labs/ai-jupyter-notebook-cell-output-evidence/SHA256SUMS) into a disposable folder. Review the source. It generates six tiny notebook-shaped files in a private temporary directory, parses the JSON with CPython 3.12.16, and compares selected fixed fields. Python never evaluates any string contained in a generated cell.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Observed results from the repeated local run:

```text
formatting: file digest differs, extracted cell tuples match
source_changed: source differs, stored count and output match
output_changed: source and count match, output differs
reordered: per-ID tuples match, cell order differs
baseline: stored counts 7,3; not a verified execution history
duplicate: rejected by scoped ID check
10 known-answer checks passed. No notebook runtime or code executed.
```

These are invented persisted output strings in generated JSON, not computed results of the code cells. The program deliberately hashes a source representation after joining string segments and hashes output objects after a deterministic JSON serialization. It does not claim that this serialization is a general canonicalization standard or that the notebook is valid against the complete schema. The scope check rejects duplicate IDs under the 4.5 fixture assumptions; it is not a general notebook validator, forensic tool or content-sanitizer.

The temporary fixture files are removed when the process completes. No original artifact is edited. On another environment, record the actual dependency and execution versions; do not reuse the supplied transcript as the new run result.

## 5. Report an extraction result, not a reconstructed execution

A careful finding might say: "The two provided notebook copies have different raw digests. Using the documented scoped source extraction, cell alpha retains its within-document ID, stored count and extracted stored output while its source text differs. The available records do not establish which source produced the stored output."

An approved repeatability evaluation is a separate task. It needs frozen inputs, model and software versions, an authorized execution environment, and a comparison predicate, as discussed in the [execution replay evidence reference](/writing/ai-execution-replay-reproducibility-evidence/). It should use an appropriately prepared working copy and not execute the received original. This fixture does not conduct such an evaluation.

**Source scope:** the primary nbformat format description, documentation edition 5.10.0, was reviewed January 1, 2027 ET. The local experiment tests selected properties of generated JSON only, not a Jupyter implementation or a model.

[nbformat]: https://nbformat.readthedocs.io/en/v5.10.0/format_description.html
