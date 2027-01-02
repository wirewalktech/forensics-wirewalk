"""Fixed fictional AIX audit receipt comparison."""
def review(enabled, producer_selected, transport, processing, report_selected, tail):
    if not enabled: return "producer-state-unestablished"
    if not producer_selected: return "producer-scope-gap"
    if not transport: return "retention-unestablished"
    if not processing: return "backend-unestablished"
    if not report_selected: return "report-scope-gap"
    return "tail-receipt" if tail else "tail-unestablished"
def occurrence_count(producer_ids):
    if any(x is None for x in producer_ids): return "correlation-unresolved"
    return len(set(producer_ids))
rows=[
("no historical state",review(False,True,True,True,True,True),"producer-state-unestablished"),
("event not selected",review(True,False,True,True,True,True),"producer-scope-gap"),
("missing segment",review(True,True,False,True,True,True),"retention-unestablished"),
("backend receipt absent",review(True,True,True,False,True,True),"backend-unestablished"),
("filtered report",review(True,True,True,True,False,False),"report-scope-gap"),
("tail not supplied",review(True,True,True,True,True,False),"tail-unestablished"),
("tail supplied",review(True,True,True,True,True,True),"tail-receipt"),
("two receipt views",occurrence_count(["P-1","P-1","P-2"]),2),
("unlinked repeat",occurrence_count(["P-1",None]),"correlation-unresolved"),
]
for label,got,expected in rows:
    assert got==expected,(label,got,expected); print(f"PASS {label}: {got}")
print("9 known-answer checks; no AIX I/O")
