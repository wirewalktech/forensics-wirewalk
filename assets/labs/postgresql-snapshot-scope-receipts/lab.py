import sys
from dataclasses import dataclass, replace

# Worksheet only: no PostgreSQL server/configuration or connection, no SQL execution.
@dataclass(frozen=True)
class Receipt:
    database: str
    transaction: str
    statement: str
    isolation: str
    snapshot: str | None
    known_success: bool
    read_only: bool

def compare(a,b,*,import_verified=False):
    if not (a.known_success and b.known_success):
        return "query-completion-unestablished"
    if a.database != b.database:
        return "database-scope-different"
    if not (a.read_only and b.read_only):
        return "own-write-scope-review"
    stable=("repeatable-read","serializable")
    if a.transaction == b.transaction:
        if a.isolation != b.isolation:
            return "isolation-disagreement"
        if a.statement == b.statement:
            if a.snapshot is not None and b.snapshot is not None and a.snapshot != b.snapshot:
                return "same-statement-snapshot-receipt-disagrees"
            return "same-statement-receipt"
        if a.isolation in stable:
            if a.snapshot is not None and b.snapshot is not None and a.snapshot != b.snapshot:
                return "stable-snapshot-receipt-disagrees"
            return "same-transaction-stable-view"
        return "separate-statement-view"
    if import_verified and a.snapshot and a.snapshot==b.snapshot and b.isolation in stable:
        return "documented-shared-snapshot"
    return "separate-transaction-view-unestablished"

a=Receipt("db-fixture","TX-A","Q1","repeatable-read","SN-A",True,True)
b=replace(a,statement="Q2")
cases=[
    ("same-repeatable-transaction",a,b,False,"same-transaction-stable-view"),
    ("same-serializable-transaction",replace(a,isolation="serializable"),replace(b,isolation="serializable"),False,"same-transaction-stable-view"),
    ("read-committed-two-queries",replace(a,isolation="read-committed"),replace(b,isolation="read-committed"),False,"separate-statement-view"),
    ("snapshot-disagreement",a,replace(b,snapshot="SN-B"),False,"stable-snapshot-receipt-disagrees"),
    ("separate-tx-same-label",a,replace(b,transaction="TX-B"),False,"separate-transaction-view-unestablished"),
    ("documented-import",a,replace(b,transaction="TX-B"),True,"documented-shared-snapshot"),
    ("inconsistent-import-label",a,replace(b,transaction="TX-B",snapshot="SN-B"),True,"separate-transaction-view-unestablished"),
    ("db-different",a,replace(b,database="db-other"),True,"database-scope-different"),
    ("own-write-unknown",a,replace(b,read_only=False),False,"own-write-scope-review"),
    ("query-failed",a,replace(b,known_success=False),False,"query-completion-unestablished"),
    ("isolation-mismatch",a,replace(b,isolation="read-committed"),False,"isolation-disagreement"),
    ("same-query",a,a,False,"same-statement-receipt"),
    ("same-query-isolation-mismatch",a,replace(a,isolation="read-committed"),False,"isolation-disagreement"),
    ("same-query-snapshot-disagreement",a,replace(a,snapshot="SN-B"),False,"same-statement-snapshot-receipt-disagrees"),
]
print("CPython", ".".join(map(str, sys.version_info[:3])))
for name,first,second,verified,want in cases:
    got=compare(first,second,import_verified=verified)
    assert got==want,(name,got,want)
    print(name+":",got)
print("PASS",len(cases),"known-answer worksheet checks")
