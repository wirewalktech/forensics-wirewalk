"""Fixed synthetic label receipts. No user input, trained model, or real alerts."""
import platform
import numpy as np
import sklearn
from sklearn.preprocessing import LabelEncoder

checks = 0
def check(name, observed, expected):
    global checks
    assert observed == expected, (name, observed, expected)
    checks += 1
    print(f"{name}: {observed!r}")

def bind(row, axis, requested):
    if len(row) != len(axis) or len(set(axis)) != len(axis) or requested not in axis:
        return "UNRESOLVED"
    return row[axis.index(requested)]

print(f"Python {platform.python_version()}, NumPy {np.__version__}, scikit-learn {sklearn.__version__}")
enc = LabelEncoder().fit(["review", "benign", "urgent", "review"])
expected_axis = ["benign", "review", "urgent"]
axis = [str(x) for x in enc.classes_]
check("old class axis", axis, expected_axis)
check("encode urgent, benign, review", enc.transform(["urgent", "benign", "review"]).tolist(), [2, 0, 1])
check("decode 2, 0, 1", [str(x) for x in enc.inverse_transform([2, 0, 1])], ["urgent","benign","review"])
new = LabelEncoder().fit(["urgent", "hold", "review", "benign"])
new_axis = [str(x) for x in new.classes_]
check("new class axis", new_axis, ["benign", "hold", "review", "urgent"])
check("same urgent label has new code", new.transform(["urgent"]).tolist(), [3])
check("old code 2 decoded by new mapping", [str(x) for x in new.inverse_transform([2])], ["review"])
# Fixed illustrative probability-like values; not outputs of any classifier.
row = [0.1, 0.2, 0.7]
check("correct urgent receipt", bind(row, axis, "urgent"), 0.7)
check("permuted same-width axis changes binding", bind(row, ["urgent","review","benign"], "urgent"), 0.1)
check("new-width map rejected", bind(row, new_axis, "urgent"), "UNRESOLVED")
check("duplicate label rejected", bind(row, ["urgent","review","urgent"], "urgent"), "UNRESOLVED")
check("absent target rejected", bind(row, axis, "hold"), "UNRESOLVED")
try:
    enc.transform(["hold"])
except ValueError:
    rejected = True
else:
    rejected = False
check("native encoder rejects unknown class", rejected, True)
print(f"PASS {checks} fixed known-answer checks")
