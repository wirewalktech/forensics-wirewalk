"""Closed, fictional accounting reconciliation. No SMF parser."""
def reconcile(parts,total,enabled,complete,comparable):
    if not enabled: return "interval-policy-unestablished"
    if not comparable: return "measure-or-scope-unestablished"
    if not complete: return "coverage-unestablished"
    return "reconciles" if sum(parts)==total else "arithmetic-conflict"
def select_total(step_totals,job_total,same_scope,complete):
    if not same_scope: return "scope-unestablished"
    if not complete: return "coverage-unestablished"
    if sum(step_totals)!=job_total: return "arithmetic-conflict"
    return job_total
rows=[
("step interval reconciliation",reconcile([25,15],40,True,True,True),"reconciles"),
("missing interval",reconcile([25],40,True,False,True),"coverage-unestablished"),
("recording unknown",reconcile([],0,False,False,True),"interval-policy-unestablished"),
("different measure",reconcile([25,15],40,True,True,False),"measure-or-scope-unestablished"),
("unexplained mismatch",reconcile([25,14],40,True,True,True),"arithmetic-conflict"),
("job total not doubled",select_total([40,12],52,True,True),52),
("job scope differs",select_total([40,12],52,False,True),"scope-unestablished"),
("step missing",select_total([40],52,True,False),"coverage-unestablished"),
("complete but unequal",select_total([40,11],52,True,True),"arithmetic-conflict"),
]
for label,got,expected in rows:
    assert got==expected,(label,got,expected); print(f"PASS {label}: {got}")
print("9 known-answer checks; dimensionless numbers only")
