#!/usr/bin/env python3
"""Exact arithmetic on closed, hand-authored outcomes; no classifier or inputs."""
from fractions import Fraction as F

P = "positive"
N = "negative"
D = "defer"
X = "error"


def ratio(num, den):
    return F(num, den) if den else None


def evaluate(rows):
    """Each row is a known truth (P/N) and planned outcome (P/N/D/X)."""
    if any(truth not in (P, N) or outcome not in (P, N, D, X)
           for truth, outcome in rows):
        raise ValueError("unknown label")
    cells = {(truth, outcome): 0 for truth in (P, N) for outcome in (P, N, D, X)}
    for row in rows:
        cells[row] += 1
    total = len(rows)
    tp, tn = cells[P, P], cells[N, N]
    fp, fn = cells[N, P], cells[P, N]
    dp, dn = cells[P, D], cells[N, D]
    ep, en = cells[P, X], cells[N, X]
    covered = tp + tn + fp + fn
    return {
        "total": total, "covered": covered, "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "defer": dp + dn, "error": ep + en, "defer_positive": dp, "error_positive": ep,
        "coverage": ratio(covered, total),
        "conditional_accuracy": ratio(tp + tn, covered),
        "conditional_error": ratio(fp + fn, covered),
        "correct_automatic_fraction": ratio(tp + tn, total),
        "positive_precision": ratio(tp, tp + fp),
        "covered_positive_recall": ratio(tp, tp + fn),
        "automatic_positive_capture": ratio(tp, tp + fn + dp + ep),
    }


def run():
    # 6 positives and 6 negatives: two false decisions, four unresolved.
    mixed = [(P, P)] * 3 + [(P, N), (P, D), (P, X)] + [(N, N)] * 3 + [(N, P), (N, D), (N, X)]
    r = evaluate(mixed)
    # Two difficult strata have no automated answer; do not silently drop them.
    easy = [(P, P)] * 2 + [(N, N)] * 2
    selective = evaluate(easy + [(P, D), (N, D), (P, X), (N, X)])
    all_defer = evaluate([(P, D), (N, D)])
    zero = evaluate([])
    no_pos = evaluate([(N, N), (N, D)])
    tests = [
        ("all eight outcome cells reconcile to the 12-row denominator",
         r["covered"] + r["defer"] + r["error"] == r["total"] == 12),
        ("coverage", r["coverage"] == F(2, 3)),
        ("conditional accuracy", r["conditional_accuracy"] == F(3, 4)),
        ("conditional error", r["conditional_error"] == F(1, 4)),
        ("correct automatic fraction", r["correct_automatic_fraction"] == F(1, 2)),
        ("positive precision", r["positive_precision"] == F(3, 4)),
        ("covered-positive recall", r["covered_positive_recall"] == F(3, 4)),
        ("all-positive automatic capture", r["automatic_positive_capture"] == F(1, 2)),
        ("deferral and processing-error outcomes remain distinct",
         (r["defer"], r["error"], r["defer_positive"], r["error_positive"]) == (2, 2, 1, 1)),
        ("perfect conditional score still only half coverage",
         (selective["conditional_accuracy"], selective["coverage"]) == (F(1), F(1, 2))),
        ("all deferred yields zero coverage and undefined conditional accuracy",
         all_defer["coverage"] == F(0) and all_defer["conditional_accuracy"] is None),
        ("zero denominator is undefined, not a perfect score",
         zero["coverage"] is None and zero["correct_automatic_fraction"] is None),
        ("no true or predicted positives makes positive metrics undefined",
         no_pos["positive_precision"] is None and no_pos["automatic_positive_capture"] is None),
    ]
    try:
        evaluate([(P, "unknown")])
    except ValueError:
        rejected = True
    else:
        rejected = False
    tests.append(("unrecognized result rejected, not silently dropped", rejected))
    for i, (label, ok) in enumerate(tests, 1):
        if not ok:
            raise AssertionError(label)
        print(f"{i:02d}: {label}")
    print(f"{len(tests)}/{len(tests)} known-answer metric checks passed")


if __name__ == "__main__":
    run()
