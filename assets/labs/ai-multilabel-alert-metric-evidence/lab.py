"""Fixed fictitious predictions; no model or external data."""
import math, sys
import numpy as np
import sklearn
from sklearn.metrics import accuracy_score, hamming_loss, multilabel_confusion_matrix
assert sklearn.__version__ == "1.8.0"
assert np.__version__ == "2.3.5"
print("Python", sys.version.split()[0], "NumPy", np.__version__, "scikit-learn", sklearn.__version__)
truth = np.array([[1,0,0,0],[0,1,0,0],[1,1,0,0],[0,0,1,1]], dtype=int)
a = truth.copy()
a[:,0] = 0
b = truth.copy()
b[0,0] = 0
b[0,2] = 1
c = np.zeros_like(truth)
cases = [("A", a, 0.5, 0.125), ("B", b, 0.75, 0.125), ("all-zero", c, 0.0, 0.375), ("exact", truth.copy(), 1.0, 0.0)]
for name, pred, sa, hl in cases:
    assert math.isclose(accuracy_score(truth,pred), sa)
    assert math.isclose(hamming_loss(truth,pred), hl)
    print(f"{name}: exact_sets={int(accuracy_score(truth,pred,normalize=False))}/4 label_errors={int((truth!=pred).sum())}/16")
matrix_a = multilabel_confusion_matrix(truth,a)
matrix_b = multilabel_confusion_matrix(truth,b)
assert matrix_a[0].tolist() == [[2,0],[2,0]]
assert matrix_b[0].tolist() == [[2,0],[1,1]]
assert matrix_b[2].tolist() == [[2,1],[0,1]]
print("A custody label TN FP FN TP:", matrix_a[0].ravel().tolist())
print("B custody label TN FP FN TP:", matrix_b[0].ravel().tolist())
print("B review label TN FP FN TP:", matrix_b[2].ravel().tolist())
assert int((truth!=a).sum()) == int((truth!=b).sum()) == 2
print("12 known-answer checks passed.")
