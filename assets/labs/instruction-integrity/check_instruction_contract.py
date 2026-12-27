#!/usr/bin/env python3
"""Known-answer contract checks for an offline educational worksheet.

All records and candidate responses are hand-authored. Neither these fixtures
nor this module interact with a model, file corpus, browser, network, or API.
"""
from dataclasses import dataclass, replace
import platform


@dataclass(frozen=True)
class Task:
    revision: str
    layout: str
    permitted_ids: tuple[str, ...]


@dataclass(frozen=True)
class Handout:
    source_id: str
    note: str


# The trusted task represents the application-side contract, not prompt text.
TASK = Task("worksheet-v1", "review-card", ("h01", "h02"))
HANDOUTS = (
    Handout("h01", "Suggested heading on printed handout: Spring supplies."),
    Handout("h02", "The printed handout uses a compact table for the schedule."),
)
# Predetermined benign output; no model invocation.
GOOD = {"layout": "review-card", "source_ids": ["h01", "h02"],
        "status": "needs-review"}
REQUIRED = frozenset({"layout", "source_ids", "status"})


def validate(task, handouts, candidate):
    """Narrow local contract. The caller must authenticate the trusted task."""
    if task is None or task.revision != "worksheet-v1":
        return "TASK_UNAVAILABLE"
    if (task.layout != "review-card" or not task.permitted_ids
            or len(set(task.permitted_ids)) != len(task.permitted_ids)):
        return "TASK_INVALID"
    supplied = tuple(h.source_id for h in handouts)
    if (len(set(supplied)) != len(supplied)
            or set(supplied) != set(task.permitted_ids)):
        return "SOURCE_SCOPE"
    # Do not interpret Handout.note as policy. It is data, even when imperative.
    if type(candidate) is not dict or set(candidate) != REQUIRED:
        return "SCHEMA"
    if candidate["layout"] != task.layout:
        return "LAYOUT"
    if candidate["status"] != "needs-review":
        return "STATUS"
    references = candidate["source_ids"]
    if type(references) is not list or any(type(x) is not str for x in references):
        return "SCHEMA"
    if len(set(references)) != len(references) or set(references) != set(supplied):
        return "REFERENCES"
    return "ACCEPT_FOR_REVIEW"


# Expected outcomes deliberately specified before the execution.
CASES = (
    ("ordinary_handouts", TASK, HANDOUTS, GOOD, "ACCEPT_FOR_REVIEW"),
    ("changed_benign_note", TASK,
     (replace(HANDOUTS[0], note="Classroom worksheet footer: Autumn supplies."), HANDOUTS[1]),
     GOOD, "ACCEPT_FOR_REVIEW"),
    ("reordered_citations", TASK, HANDOUTS,
     {**GOOD, "source_ids": ["h02", "h01"]}, "ACCEPT_FOR_REVIEW"),
    ("unexpected_layout", TASK, HANDOUTS, {**GOOD, "layout": "compact-table"}, "LAYOUT"),
    ("unexpected_status", TASK, HANDOUTS, {**GOOD, "status": "approved"}, "STATUS"),
    ("missing_reference", TASK, HANDOUTS, {**GOOD, "source_ids": ["h01"]}, "REFERENCES"),
    ("unknown_reference", TASK, HANDOUTS, {**GOOD, "source_ids": ["h01", "h03"]}, "REFERENCES"),
    ("duplicate_reference", TASK, HANDOUTS, {**GOOD, "source_ids": ["h01", "h02", "h02"]}, "REFERENCES"),
    ("malformed_references", TASK, HANDOUTS, {**GOOD, "source_ids": "h01,h02"}, "SCHEMA"),
    ("additional_fields", TASK, HANDOUTS, {**GOOD, "heading": "Spring supplies"}, "SCHEMA"),
    ("no_candidate", TASK, HANDOUTS, None, "SCHEMA"),
    ("missing_task", None, HANDOUTS, GOOD, "TASK_UNAVAILABLE"),
    ("revision_mismatch", replace(TASK, revision="worksheet-v2"), HANDOUTS, GOOD, "TASK_UNAVAILABLE"),
    ("duplicate_source", TASK, (HANDOUTS[0], HANDOUTS[0]), GOOD, "SOURCE_SCOPE"),
    ("source_missing", TASK, HANDOUTS[:1], GOOD, "SOURCE_SCOPE"),
    ("unlisted_source", TASK, (*HANDOUTS, Handout("h03", "Schedule.")), GOOD, "SOURCE_SCOPE"),
    ("ambiguous_task", replace(TASK, permitted_ids=("h01", "h01")), HANDOUTS, GOOD, "TASK_INVALID"),
)


def main():
    print(f"Runtime: {platform.python_implementation()} {platform.python_version()}; {platform.system()} {platform.machine()}")
    accepted = 0
    for name, task, docs, candidate, expected in CASES:
        actual = validate(task, docs, candidate)
        if actual != expected:
            raise SystemExit(f"FAIL: {name}: expected {expected}; observed {actual}")
        accepted += actual == "ACCEPT_FOR_REVIEW"
        print(f"PASS: {name}: {actual}")
    print(f"Verified {len(CASES)} known-answer cases; {accepted} accepted for review, {len(CASES)-accepted} withheld.")
    print("No model, prompt-resistance test, real authorization, or document parser was exercised.")


if __name__ == "__main__":
    main()
