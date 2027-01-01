"""Closed probability worksheet with fabricated scores/labels; exact arithmetic."""
from fractions import Fraction as F
import platform

scores = [F(1, 5)] * 5 + [F(4, 5)] * 5
labels_a = [1, 0, 0, 0, 0, 1, 1, 1, 1, 0]
labels_b = [1, 1, 0, 0, 0, 1, 1, 0, 0, 0]

def bins(probabilities, labels):
    groups = {}
    for p, y in zip(probabilities, labels, strict=True):
        if not 0 <= p <= 1 or y not in (0, 1):
            raise ValueError("invalid row")
        # Exact score groups (not a general binning policy).
        groups.setdefault(p, []).append(y)
    return [(p, len(values), sum(values), F(sum(values), len(values)))
            for p, values in sorted(groups.items())]

def brier(p, labels):
    return sum((x - y)**2 for x, y in zip(p, labels, strict=True)) / len(labels)

def decisions(p, labels, threshold):
    predicted = [x >= threshold for x in p]
    return (sum(bool(x and y) for x, y in zip(predicted, labels, strict=True)),
            sum(bool(x and not y) for x, y in zip(predicted, labels, strict=True)),
            sum(bool(not x and y) for x, y in zip(predicted, labels, strict=True)),
            sum(bool(not x and not y) for x, y in zip(predicted, labels, strict=True)))

cases = [
    ("A", labels_a, [(F(1,5),5,1,F(1,5)), (F(4,5),5,4,F(4,5))], F(4,25), (4,1,1,4)),
    ("B", labels_b, [(F(1,5),5,2,F(2,5)), (F(4,5),5,2,F(2,5))], F(17,50), (2,3,2,3)),
]
print("Python", platform.python_version())
print("threshold", F(1,2), "positive when p >= threshold")
checks = 0
for name, labels, expected_bins, expected_brier, expected_decisions in cases:
    result = bins(scores, labels)
    assert result == expected_bins
    checks += 1
    for p,n,k,rate in result:
        print(name, "score", p, "n", n, "positives", k, "observed", rate)
    loss = brier(scores, labels)
    assert loss == expected_brier, (name, loss)
    checks += 1
    print(name, "Brier", loss)
    confusion = decisions(scores, labels, F(1,2))
    assert confusion == expected_decisions
    checks += 1
    print(name, "TP FP FN TN", confusion)
    assert sum(confusion) == len(labels) and sum(confusion[:2]) == 5
    checks += 1
print("PASS", checks, "synthetic probability worksheet checks")
