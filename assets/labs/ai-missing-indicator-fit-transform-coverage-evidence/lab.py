"""Synthetic numeric arrays only, no data import or classifier."""
import numpy as np
import sklearn
from sklearn.impute import MissingIndicator

# Feature 0 is missing at fit; feature 1 becomes missing only in later input.
fit = np.array([[np.nan, 10.0, 20.0], [1.0, 11.0, 21.0]])
later = np.array([[5.0, np.nan, 22.0], [np.nan, 12.0, 23.0]])
strict = MissingIndicator(features="missing-only", error_on_new=True).fit(fit)
assert strict.features_.tolist() == [0]
try:
    strict.transform(later)
except ValueError:
    print("strict missing-only: new missing feature rejected")
else:
    raise AssertionError("expected ValueError")
permissive = MissingIndicator(features="missing-only", error_on_new=False).fit(fit)
mask = permissive.transform(later)
assert permissive.features_.tolist() == [0]
assert mask.tolist() == [[False], [True]]
assert mask.shape == (2, 1)
print("permissive features", permissive.features_.tolist(), "mask", mask.astype(int).tolist())
wide = MissingIndicator(features="all", sparse=False).fit(fit)
all_mask = wide.transform(later)
assert wide.features_.tolist() == [0, 1, 2]
assert all_mask.tolist() == [[False, True, False], [True, False, False]]
assert all_mask.sum(axis=0).tolist() == [1, 1, 0]
assert all_mask.shape == (2, 3)
print("all features", wide.features_.tolist(), "mask", all_mask.astype(int).tolist())
print("later missing counts", all_mask.sum(axis=0).tolist())
# Complete fit arrays do not imply complete later arrays either.
complete = MissingIndicator(features="all", sparse=False).fit(np.array([[1., 2.]]))
assert complete.transform(np.array([[np.nan, 2.]])).tolist() == [[True, False]]
print("versions", sklearn.__version__, np.__version__)
print("PASS 10 native MissingIndicator known-answer checks")
