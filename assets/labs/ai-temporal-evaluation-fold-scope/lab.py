"""Fixed split receipts; no model, telemetry or network activity."""
import sklearn
import numpy as np
from sklearn.model_selection import TimeSeriesSplit
print(f"scikit-learn={sklearn.__version__} numpy={np.__version__}")
checks=0
def check(label,actual,expected):
    global checks
    assert actual==expected,(label,actual,expected)
    checks+=1
    print(f"{label}: {actual}")
X=np.zeros((12,1))
def splits(**kw):
    return [(a.tolist(),b.tolist()) for a,b in TimeSeriesSplit(n_splits=3,test_size=2,**kw).split(X)]
base=splits(gap=2)
base_expected=[([0,1,2,3],[6,7]),([0,1,2,3,4,5],[8,9]),([0,1,2,3,4,5,6,7],[10,11])]
for i,(got,want) in enumerate(zip(base,base_expected),1):
    check("expanding_"+str(i),got,want)
rolling=splits(gap=2,max_train_size=3)
for i,(got,want) in enumerate(zip(rolling,[([1,2,3],[6,7]),([3,4,5],[8,9]),([5,6,7],[10,11])]),1):
    check("bounded_"+str(i),got,want)
uniform=[i*10 for i in range(12)]
irregular=[0,10,20,30,40,50,60,61,62,100,101,300]
# Test sample start to final included sample, not end of a sampling period.
check("uniform_test_spans",[uniform[b[-1]]-uniform[b[0]] for a,b in base],[10,10,10])
check("irregular_test_spans",[irregular[b[-1]]-irregular[b[0]] for a,b in base],[1,38,199])
check("gap_rows",[b[0]-a[-1]-1 for a,b in base],[2,2,2])
check("irregular_train_test_separation",[irregular[b[0]]-irregular[a[-1]] for a,b in base],[30,12,40])
# Sample 3 has a label received at t=65; not available at test start 60.
availability=uniform.copy()
availability[3]=65
late=[[i for i in a if availability[i]>=uniform[b[0]]] for a,b in base]
check("late_training_label_ids",late,[[3],[],[]])
print(f"{checks} known-answer checks passed.")
