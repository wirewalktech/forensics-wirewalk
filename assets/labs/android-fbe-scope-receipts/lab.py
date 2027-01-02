"""Closed synthetic policy/receipt classifications, no device operations."""
import sys
def classify(row, expected):
    if row["profile"] != expected["profile"] or row["epoch"] != expected["epoch"]:
        return "context-mismatch"
    if row["domain"] != expected["domain"]:
        return "domain-mismatch"
    if row["state"] == "unknown":
        return "state-unestablished"
    if row["domain"] == "CE" and row["state"] == "before-first-unlock":
        return "ce-not-available-in-declared-state"
    if row["result"] == "denied":
        return "denied-not-absence"
    if row["result"] == "error":
        return "collection-error"
    if row["result"] == "empty":
        return "empty-within-declared-scope"
    if row["result"] == "listed":
        return "listed-within-declared-scope"
    raise ValueError("unknown result")
def check(got,want,label):
    assert got==want,(got,want,label)
    print("PASS",label)
def main():
    print(sys.version.split()[0])
    ce=dict(profile="owner-a",epoch="boot-3",domain="CE",state="after-first-unlock",result="listed")
    de=dict(ce,domain="DE",state="before-first-unlock")
    check(classify(ce,ce),"listed-within-declared-scope","CE listing in stated available context")
    check(classify(dict(ce,state="before-first-unlock",result="empty"),ce),"ce-not-available-in-declared-state","pre-unlock CE is not empty evidence")
    check(classify(dict(ce,state="unknown"),ce),"state-unestablished","unknown profile access state")
    check(classify(de,de),"listed-within-declared-scope","DE scope before first unlock")
    check(classify(de,ce),"domain-mismatch","DE receipt cannot substitute for CE")
    check(classify(dict(ce,profile="work-b"),ce),"context-mismatch","profile separation")
    check(classify(dict(ce,epoch="boot-4"),ce),"context-mismatch","distinct boot context")
    check(classify(dict(ce,result="denied"),ce),"denied-not-absence","authorization failure not empty")
    check(classify(dict(ce,result="error"),ce),"collection-error","error not absence")
    check(classify(dict(ce,result="empty"),ce),"empty-within-declared-scope","bounded empty receipt after stated availability")
    print("10 closed synthetic scope checks; no Android device or credentials")
if __name__=="__main__":main()
