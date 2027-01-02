"""Native cosine/dot-product comparison on invented two-coordinate rows."""
import platform
import numpy as np
import sklearn
from sklearn.metrics.pairwise import cosine_similarity, linear_kernel
from sklearn.preprocessing import normalize

n = 0
def check(name, observed, expected):
    global n
    assert observed == expected, (name, observed, expected)
    n += 1
    print(f"{name}: {observed!r}")

def rounded(x):
    return np.round(x, 6).tolist()

def order(scores, ids):
    return sorted(ids, key=lambda k: (-scores[ids.index(k)], k))

print(f"Python {platform.python_version()}, NumPy {np.__version__}, scikit-learn {sklearn.__version__}")
q = np.array([[1., 0.]])
rows = np.array([[5., 5.], [2., 0.], [-2., 0.], [0., 0.], [0., 3.], [4., 0.]])
ids = ["large-diagonal","small-aligned","opposite","zero","orthogonal","large-aligned"]
cos = cosine_similarity(q, rows)[0]
dot = linear_kernel(q, rows)[0]
check("cosine scores in declared row order", rounded(cos), [0.707107,1.,-1.,0.,0.,1.])
check("raw inner products in declared row order", rounded(dot), [5.,2.,-2.,0.,0.,4.])
check("raw score ranks", order(dot.tolist(),ids), ["large-diagonal","large-aligned","small-aligned","orthogonal","zero","opposite"])
check("cosine ranks with lexical tie break", order(cos.tolist(),ids), ["large-aligned","small-aligned","large-diagonal","orthogonal","zero","opposite"])
normed = normalize(rows, norm="l2")
check("normed linear kernel equals cosine", bool(np.allclose(linear_kernel(normalize(q),normed)[0],cos)), True)
check("zero remains zero after normalization", rounded(normed[3]), [0.,0.])
check("zero row and nonzero orthogonal share numeric score", float(cos[3]) == float(cos[4]), True)
check("zero and orthogonal are different input states", bool(np.linalg.norm(rows[3]) == 0 and np.linalg.norm(rows[4]) > 0), True)
check("positive scaling preserves aligned cosine", bool(np.isclose(cos[1],cos[5])), True)
check("positive scaling changes aligned inner product", float(dot[5]-dot[1]), 2.)
permutation = [1,0,2,3,4,5]
swapped_scores = cosine_similarity(q,rows[permutation])[0]
check("permuted result differs against old row slots", bool(not np.allclose(swapped_scores,cos)), True)
check("reconcile permuted row identity", rounded(swapped_scores[np.argsort(permutation)]), rounded(cos))
print(f"PASS {n} fixed known-answer checks")
