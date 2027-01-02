---
title: 'MAT file evidence: verify variable inventory before array shape normalization'
seo_title: 'MATLAB MAT Evidence: Variable Inventory and Array Shape'
description: Compare SciPy MAT v5 variable inventory, selected loading and singleton-dimension
  squeezing with native generated arrays; retain original shape, class and source
  representation.
slug: mat-variable-shape-evidence
permalink: /writing/mat-variable-shape-evidence/
date: '2027-01-01T20:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
version: '1.0'
doc_id: WW-F-A-0265
author: Wirewalk Forensics Editorial
layout: article
editorial: true
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Scientific data evidence
- File formats
- Evidence quality
tools:
- SciPy
- NumPy
- Python
- SHA-256
platforms:
- Cross-platform
artifact_types:
- MAT v5 file
- Array dimensions
- Variable inventory
- Derived dataset
filesystems: []
methods:
- Representation reconciliation
- Known-answer validation
- Inventory comparison
level: Intermediate
use_cases:
- Research data review
- Enterprise engineering evidence
- Examiner training
version_scope: Versioned SciPy 1.17.0 whosmat, loadmat and savemat; native SciPy 1.17.0,
  NumPy 2.3.5 and Python 3.12.16; generated compressed MAT v5 only, no MATLAB or HDF5
  7.3 implementation.
execution_status: 10 native SciPy/NumPy assertions on generated arrays executed twice
  with identical observation text; no actual research data, MATLAB, corrupt or v7.3
  file tested.
prerequisites:
- Basic arrays and dimensions
- Evidence preservation
- Disposable Python environment
related:
- fits-hdu-block-coverage-evidence
- ai-arrow-schema-metadata-evidence
- csv-tabular-shape-evidence
last_modified_at: '2027-01-01T20:07:00-05:00'
content_sha256: c0f07b04bc24caabcad7b2b8150ba766310dff261e93f6a8bb0f55219061039c
---

Research and engineering systems can deliver scientific arrays as a MAT file alongside an exported spreadsheet or visualization. A reviewer who compares only flattened numerical values can miss a difference in dimension semantics, and an export that loads a selected variable is not an inventory of the original file. Such differences can change what a reported measurement represents without any individual number changing.

This reference explains a specific review boundary in SciPy's MAT-file interface. It generates two arrays with equal numerical sequences but different original shapes and a third logical variable. The purpose is not to infer a research result or recover real data, but to verify and document what a loader and its configuration expose.

## 1. Identify the delivered representation

Preserve the received encoded object, its transfer context, source identifier, byte length and digest. Do not replace the original with a table exported from a notebook or a script. A MAT filename can refer to different format generations, and the supported versions of readers differ. Establish the source format by authorized technical examination and record the implementation and its support scope before selecting a parser.

The [SciPy 1.17.0 loadmat documentation](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.io.loadmat.html) describes support for v4, v6 and through v7.2 files via this interface; v7.3 uses an HDF5 interface outside this reader's implementation. This exercise creates format 5 with SciPy's own [savemat](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.io.savemat.html) writer. It is not a v7.3 or general scientific dataset examination. Record actual file-version evidence in a real review rather than assuming compatibility from the extension.

Assign a source ID to the preserved file and a separate derivative ID to the exact exported data. For each relied-on variable, record its name, original shape and class as exposed by the inventory tool, the reader options, resulting representation, and any selection or dimension reduction. Do not conflate a source's physical storage encoding, its declared class and a library's resulting dtype: record each for the question it answers.

## 2. Inventory before selecting and reshaping

The versioned [whosmat documentation](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.io.whosmat.html) describes listing variable names, shapes and classes. On this generated specimen the name-sorted reader inventory exposes row of shape (1, 3) and col of shape (3, 1), both declared int16, and flag, a (1, 1) logical variable. These shapes are not interchangeable when a dimension denotes a sensor, time interval or channel. The reader cannot determine the physical meaning of a dimension from shape alone; a producer schema or separately supported research protocol is needed.

SciPy's loadmat interface offers squeeze_me, which removes size-one dimensions, and variable_names, which limits the variables read. The test compares the original returned row and column shapes with the squeezed one-dimensional arrays. Both squeezed shapes become (3,) and their values compare equal. That is a meaningful positive control showing the loss of shape distinction under these chosen options, not proof that the original arrays represented the same thing.

The selective load asks only for row. An inventory of the preserved bytes still reports col and flag afterwards. The selected output is not a claim that either omitted variable was missing or deleted from the source. Library bookkeeping keys in the returned mapping are also not equivalent to the named source variables; the script omits its double-underscore bookkeeping keys when checking the selected result.

## 3. Reproduce the narrow test

Download the [source](/assets/labs/mat-variable-shape-evidence/lab.py), [README](/assets/labs/mat-variable-shape-evidence/README.md), [observations](/assets/labs/mat-variable-shape-evidence/observations.txt) and [manifest](/assets/labs/mat-variable-shape-evidence/SHA256SUMS) into a local isolated educational directory. Verify the listed file digests and retain the observed output. Use a locally available Python 3.12.16 environment with NumPy 2.3.5 and SciPy 1.17.0. Do not supply real data to the script; it accepts no filenames or external input and generates three fixed arrays in memory.

```sh
python lab.py
```

Observed output excerpt:

```text
inventory: [('col', (3, 1), 'int16'), ('flag', (1, 1), 'logical'), ('row', (1, 3), 'int16')] PASS
default row shape: (1, 3) PASS
default column shape: (3, 1) PASS
default flag shape: (1, 1) PASS
squeezed row shape: (3,) PASS
squeezed column shape: (3,) PASS
squeezed values compare equally: True PASS
selected variable names: ['row'] PASS
selection does not remove source col: True PASS
preserved byte identity: True PASS
```

The script enables the documented compressed-data-length integrity check during each load. This is a scoped reader check, not a source signature or proof of file provenance. All ten assertions passed in two executions with identical printed results. Generated MAT headers may contain creation information that changes between runs; the test compares the encoded object's digest within each run rather than asserting that different generated files have identical bytes. No MATLAB installation or external dataset was accessed.

## 4. Report a source-to-derived-variable mapping

When reviewing an authorized scientific export, start with a table keyed by the preserved object's ID and original variable name. Include the inventory-reported source class and dimensions, selection decision, requested decoder options, result dimensions and dtype, units and axis semantics from supported producer context, and any parsing error. Store absent or unknown values explicitly rather than substituting expected dimensions or a default unit.

A narrow classroom finding could state: “In the generated MAT v5 specimen, SciPy 1.17.0 reported row and col as different two-dimensional shapes. With singleton squeezing enabled, the two arrays had equal displayed values and shape (3,). The preserved file was unchanged.” This identifies the observed transformation without alleging that a scientist changed records or that the source variables share meaning.

For a downstream table, visualized curve or derived figure, record the exact variable(s) loaded, the transformation, and any selected indices or shape normalization. If a time axis was transposed or a channel dimension collapsed, preserve the original interval labeling and source-to-derivative coordinate mapping. If the producer's description does not establish axis meaning, mark it uncertain; do not silently infer it from the longer dimension.

## 5. Limits and acceptance

This experiment does not validate MATLAB interoperability, complex or sparse arrays, cells, structs, string encodings, repeated variable names, unknown file versions, raw compressed-block coverage, HDF5 internals, corrupt files or scientific accuracy. It does not establish units, attribution, experimental validity, authorship or chain of custody from the array metadata. No performance claims are made. Actual untrusted scientific data requires qualified and authorized processing using a safe environment.

To pass the classroom review, reproduce the known answers, preserve a name-sorted inventory of all three source variables, without claiming original on-disk order, correctly distinguish source shape from squeezed shape and explain why a single selected variable does not establish a complete source inventory. Record software versions and any unexpected results. A digest match of source bytes establishes the specific identity comparison, not the validity of the analysis or the completeness of the upstream experiment.
