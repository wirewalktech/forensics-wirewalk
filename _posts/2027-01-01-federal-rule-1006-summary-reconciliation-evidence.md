---
layout: article
editorial: true
author: Wirewalk Forensics Editorial
title: 'Federal evidence summaries: reconcile Rule 1006 source records and distinguish
  Rule 107 illustrative aids'
seo_title: 'Federal Rules 1006 and 107: Digital Evidence Summary Reconciliation'
description: Build a reproducible source-to-cell reconciliation for a fictional evidence
  summary, including exclusions, record identities and a denominator change.
slug: federal-rule-1006-summary-reconciliation-evidence
permalink: /writing/federal-rule-1006-summary-reconciliation-evidence/
date: '2027-01-01T21:07:00-05:00'
issued: '2027-01-01'
revised: '2027-01-01'
last_modified_at: '2027-01-01T21:07:00-05:00'
version: '1.0'
doc_id: WW-F-A-0289
content_type: Research & Evidence Methods
format: Reproducible lab
topics:
- Evidence quality
- Legal process
- Reporting
- Data validation
tools:
- Python
- SHA-256
platforms:
- Cross-platform
artifact_types:
- Fictional ledger
- Summary table
- Source-to-cell mapping
- Exclusion register
filesystems: []
methods:
- Source reconciliation
- Selection audit
- Known-answer validation
level: Intermediate
use_cases:
- Counsel education
- Examiner training
- Independent review
version_scope: U.S. federal evidence rules 1006 and 107 as amended effective December
  1, 2024; CPython 3.12.16 synthetic integer-cent worksheet. No jurisdiction-specific
  legal determination.
execution_status: 11 known-answer checks executed on a closed fictional ledger; no
  real transaction, case, party or legal admissibility test.
prerequisites:
- Evidence preservation
- Basic tabular data
- Authorized classroom exercise
related:
- federal-rules-1001-1003-electronic-exhibit-identity
- forensic-finding-reproduction-record
- csv-tabular-shape-evidence
- federal-rule-902-electronic-authentication-evidence
content_sha256: 91c423721947e08170836bffd9279c7747863552e4d9ff739c649d399ff6da38
---

A chart with three numbers may be the most visible component of a review involving thousands of electronic records. But the visible cells are downstream products, not a substitute for defining the source universe, examining the selection logic and tracking all contributions. An examiner can reproduce every printed number while still addressing the wrong question. A useful technical record makes that possibility testable.

This article concerns technical documentation for reviewing a fictional summary in a U.S. federal evidence education setting. It does not determine whether a real exhibit is admissible, whether underlying material is discoverable, or what obligations apply in a particular court. Those decisions require counsel and the relevant rules, orders and circumstances.

## 1. Name the purpose of the proposed exhibit

The current federal framework distinguishes two roles. [Federal Rule of Evidence 1006](https://www.govinfo.gov/content/pkg/USCODE-2024-title28/html/USCODE-2024-title28-app-federalru-dup2-rule1006.htm) concerns summaries offered as evidence of the content of admissible underlying writings, recordings or photographs too voluminous to be conveniently examined in court. The 2024 amendment clarifies that admission of the underlying items themselves is not a prerequisite to admitting a properly supported summary. It also requires availability of the underlying originals or duplicates for review or copying by other parties at a reasonable time and place; the court may order production in court.

[Rule 107](https://www.govinfo.gov/content/pkg/USCODE-2024-title28/html/USCODE-2024-title28-app-federalru-dup2-rule107.htm), added effective the same date, concerns illustrative aids that assist comprehension of evidence or argument and are not themselves evidence. The rule limits use when the stated dangers substantially outweigh the aid’s utility, requires entry into the record when practicable, and permits jury access during deliberations only with all parties’ consent or a good-cause court order. Whether a given presentation falls in one category or the other is not decided by its file extension, the software that generated it or a heading such as “summary.” Consult the [U.S. Courts current evidence rules page](https://www.uscourts.gov/forms-rules/current-rules-practice-procedure/federal-rules-evidence) for amendments and the relevant court's rules. The [December 2026 Supreme Court amendment order](https://www.supremecourt.gov/orders/courtorders/frev26_da3i.pdf#page=3) amends Rule 801, not Rules 1006 or 107. Our references were checked January 1, 2027; state and non-U.S. rules are not addressed. Rule 1006 does not guarantee admission; counsel must address all applicable evidentiary requirements.

The technical method below can support review of either kind of representation. It does not establish the legal prerequisites of either. Ask counsel to identify the assigned question and the authorized scope before working with real material.

## 2. Freeze both the input and the question

Preserve the exact authorized input bytes or export and their provenance, not just a spreadsheet created by an analyst. Record the export filter, upstream retention, inaccessible sources, and the date or version of each input. Preserve the transformation source, version, field dictionary, units, grouping rules, treatment of nulls, repeated keys, negative values and exclusions. The input may not represent all transactions from a system or all records within the legal scope. A verified digest cannot fill in that gap.

The fictional question in this exercise is: what is the sum in integer cents of rows whose recorded status is `settled`, grouped by fictional account label? It does not ask for net activity across every status, cash actually transferred, or the state of any real account.

| Row | Group | Status | Cents |
|---|---|---|---:|
| R01 | A | settled | 1000 |
| R02 | A | settled | 1000 |
| R03 | A | reversed | -1000 |
| R04 | B | settled | 2500 |
| R05 | B | pending | 2500 |
| R06 | B | settled | 500 |

Two distinct retained records carry equal selected-field values. Dropping one because the projection looks duplicated silently changes the question. The exercise does not decide whether a real pair represents duplicate transactions; that requires source-specific identity and business rules.

## 3. Produce a source-to-cell receipt

A reproducible summary should retain contribution membership and exclusions separately from the displayed results.

| Display cell | Contribution IDs | Integer cents |
|---|---|---:|
| A | R01, R02 | 2000 |
| B | R04, R06 | 3000 |
| Total | R01, R02, R04, R06 | 5000 |

The excluded records are R03 (reversed) and R05 (pending). The inclusion and exclusion counts partition the six-row fixture. The sum including every status is 6500 cents, a different statistic; it is not a correction to the settled-only number. A projected value deduplication gives 4000 cents and fails the intended record membership rule.

A reviewable receipt identifies each original row by its stable row ID and exact source object, rather than by a printed line number that may shift after sorting. In a real authorized workflow, include versioned mappings from presentation cells to source keys, protect the substantive source material with appropriate access controls, and preserve an explicit rule for representing unmatched, null, excluded and rejected records. Do not put case data on a public site.

## 4. Run the closed reconciliation

Download the [lab.py](/assets/labs/rule-1006-summary-reconciliation/lab.py), [README](/assets/labs/rule-1006-summary-reconciliation/README.md), [observations](/assets/labs/rule-1006-summary-reconciliation/observations.txt) and [SHA-256 manifest](/assets/labs/rule-1006-summary-reconciliation/SHA256SUMS) to a disposable local directory. Inspect the source, compare the checksums and run:

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

The script uses fixed rows, Python integer arithmetic and no external data. It reports the digest of its specific compact JSON encoding of the in-memory rows; it is not a digest of a real file or a canonical JSON standard. The recorded Python 3.12.16 run includes:

```text
selected cell totals in cents: {'A': 2000, 'B': 3000}
cell source IDs: {'A': ['R01', 'R02'], 'B': ['R04', 'R06']}
excluded rows: [('R03', 'reversed'), ('R05', 'pending')]
naive projected dedup cents: 4000
all-status cents: 6500
PASS 11/11 known-answer checks
```

Eleven checks cover count, exclusions, partition, exact contributions, equal-valued distinct rows and a negative control. The test deliberately uses integer cents; it does not validate currency conversion, interest, decimal rounding, exchange rates or a financial ledger.

## 5. Review the exact rendered version

A correct intermediate calculation may still be displayed incorrectly. Confirm titles, units, labels, period, logarithmic or truncated axes if a chart is used, subtotal handling and the mapping between each cell and the declared population. A visual aid may omit context that the underlying technical reconciliation preserves. Conversely, a description of underlying records should not assume a visualization faithfully represents all of them. Retain the version actually reviewed, the transformation receipts and any changes between versions.

A compact review record should answer:

- Which source objects were frozen, and what source coverage remains unverified?
- What exactly was counted or summed, with which selection, group and unit?
- Which records contributed to each cell, and which were excluded and why?
- Can an independent reviewer reproduce the reported values and inspect negative or ambiguous controls?
- Did a later change affect the underlying selection, computation or display?
- What distinct legal and factual questions remain for counsel and a qualified examiner?

A technically reproducible chart supports a limited statement about the declared input and transformations. It does not show that all original records are true or complete, meet the rules of evidence, or establish anyone's liability, activity or intent. No actual legal or financial conclusion was tested by this classroom fixture.
