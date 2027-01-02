"""Closed native exercise: fitted categorical-encoding receipts."""
import warnings
import sklearn
from sklearn.preprocessing import OneHotEncoder
import numpy as np
print(f"scikit-learn={sklearn.__version__} numpy={np.__version__}")
X = [["audit"], ["audit"], ["audit"], ["review"], ["review"], ["pending"]]
labels = np.array([["audit"], ["pending"], ["review"], ["other"]])
checks = 0
def check(label, actual, expected):
    global checks
    assert actual == expected, (label, actual, expected)
    checks += 1
    print(f"{label}: {actual}")
strict = OneHotEncoder(sparse_output=False).fit(X)
check("strict_categories", strict.categories_[0].tolist(), ["audit", "pending", "review"])
try:
    strict.transform([["other"]])
except ValueError:
    check("strict_unknown", "rejected", "rejected")
else:
    raise AssertionError("strict accepted unknown")
ignore = OneHotEncoder(sparse_output=False,handle_unknown="ignore").fit(X)
z = ignore.transform(labels).astype(int)
check("ignore_rows", z.tolist(), [[1,0,0],[0,1,0],[0,0,1],[0,0,0]])
check("ignore_inverse", ignore.inverse_transform(z).ravel().tolist(), ["audit","pending","review",None])
group = OneHotEncoder(sparse_output=False,min_frequency=2,handle_unknown="infrequent_if_exist").fit(X)
check("infrequent_categories",group.infrequent_categories_[0].tolist(), ["pending"])
check("group_columns",group.get_feature_names_out(["kind"]).tolist(), ["kind_audit","kind_review","kind_infrequent_sklearn"])
g = group.transform(labels).astype(int)
check("group_rows", g.tolist(), [[1,0,0],[0,0,1],[0,1,0],[0,0,1]])
check("group_inverse",group.inverse_transform(g).ravel().tolist(),["audit","infrequent_sklearn","review","infrequent_sklearn"])
dropped = OneHotEncoder(sparse_output=False,handle_unknown="ignore",drop=["audit"]).fit(X)
with warnings.catch_warnings(record=True) as received:
    warnings.simplefilter("always")
    d = dropped.transform(labels).astype(int)
check("dropped_rows", d.tolist(),[[0,0],[1,0],[0,1],[0,0]])
check("warning_emitted", any(issubclass(w.category,UserWarning) for w in received), True)
check("dropped_inverse", dropped.inverse_transform(d).ravel().tolist(),["audit","pending","review","audit"])
check("dropped_index", dropped.drop_idx_.tolist(),[0])
print(f"{checks} known-answer checks passed.")
