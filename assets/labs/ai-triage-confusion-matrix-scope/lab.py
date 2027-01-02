"""Hand-authored mutually exclusive defensive review labels; no estimator."""
import sklearn
import numpy as np
from sklearn.metrics import confusion_matrix
print(f"scikit-learn={sklearn.__version__} numpy={np.__version__}")
checks=0
def check(label,actual,expected):
    global checks
    assert actual==expected,(label,actual,expected)
    checks+=1
    print(f"{label}: {actual}")
truth=["close","close","close","close","review","review","review","escalate","escalate","escalate"]
pred =["close","close","review","escalate","review","close","review","escalate","review","escalate"]
order=["close","review","escalate"]
C=confusion_matrix(truth,pred,labels=order)
check("explicit_order",C.tolist(),[[2,1,1],[1,2,0],[0,1,2]])
check("full_scope",int(C.sum()),10)
check("truth_denominator",C.sum(axis=1).tolist(),[4,3,3])
check("predicted_denominator",C.sum(axis=0).tolist(),[3,4,3])
check("default_sorted_order",confusion_matrix(truth,pred).tolist(),[[2,1,1],[0,2,1],[1,0,2]])
S=confusion_matrix(truth,pred,labels=["close","review"])
check("selected_matrix",S.tolist(),[[2,1],[1,2]])
check("selected_denominator",int(S.sum()),6)
check("row_normalization",confusion_matrix(truth,pred,labels=order,normalize="true").round(6).tolist(),
      [[0.5,0.25,0.25],[0.333333,0.666667,0.0],[0.0,0.333333,0.666667]])
check("column_normalization",confusion_matrix(truth,pred,labels=order,normalize="pred").round(6).tolist(),
      [[0.666667,0.25,0.333333],[0.333333,0.5,0.0],[0.0,0.25,0.666667]])
extended=confusion_matrix(truth,pred,labels=order+["defer"],normalize="true")
check("absent_class_zero_row",extended[-1].tolist(),[0.0,0.0,0.0,0.0])
check("absent_class_raw_support",int(confusion_matrix(truth,pred,labels=order+["defer"])[-1].sum()),0)
weights=[1]*9+[5]
weighted=confusion_matrix(truth,pred,labels=order,sample_weight=weights)
check("weighted_total",int(weighted.sum()),14)
check("weighted_escalate_diagonal",int(weighted[2,2]),6)
print(f"{checks} known-answer checks passed.")
