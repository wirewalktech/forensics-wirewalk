from dataclasses import dataclass, replace
@dataclass(frozen=True)
class Receipt:
    connection: str="conn-a"
    stream: int=0
    source_verified: bool=True
    server_rejection: bool=False
    client_cancellation: bool=False
    server_cancellation: bool=False
    complete_response_observed: bool=False
    app_processing_observed: bool=False
    app_commit_receipt: bool=False
    commit_join_verified: bool=False

def assess(r):
    if not r.source_verified or r.stream<0 or r.stream%4:
        return "request-scope-unverified"
    if r.server_rejection:
        if r.app_processing_observed or (r.app_commit_receipt and r.commit_join_verified) or r.complete_response_observed:
            return "contradictory-rejection"
        if r.app_commit_receipt:
            return "rejection-unlinked-commit"
        return "server-rejection-reported"
    if r.app_commit_receipt:
        if r.commit_join_verified:
            return "linked-commit-receipt"
        return "unlinked-commit-receipt"
    if r.complete_response_observed:
        return "response-observed-effect-unverified"
    if r.client_cancellation or r.server_cancellation:
        return "cancelled-effect-unverified"
    if r.app_processing_observed:
        return "processing-observed-effect-unverified"
    return "insufficient-receipts"
a=Receipt()
cases=[
 ("rejection",replace(a,server_rejection=True),"server-rejection-reported"),
 ("rejection-and-processing",replace(a,server_rejection=True,app_processing_observed=True),"contradictory-rejection"),
 ("rejection-and-response",replace(a,server_rejection=True,complete_response_observed=True),"contradictory-rejection"),
 ("rejection-unlinked-commit",replace(a,server_rejection=True,app_commit_receipt=True),"rejection-unlinked-commit"),
 ("client-cancel",replace(a,client_cancellation=True),"cancelled-effect-unverified"),
 ("server-cancel",replace(a,server_cancellation=True),"cancelled-effect-unverified"),
 ("complete-response",replace(a,complete_response_observed=True),"response-observed-effect-unverified"),
 ("complete-then-cancel",replace(a,complete_response_observed=True,client_cancellation=True),"response-observed-effect-unverified"),
 ("linked-commit",replace(a,app_commit_receipt=True,commit_join_verified=True),"linked-commit-receipt"),
 ("unlinked-commit",replace(a,app_commit_receipt=True),"unlinked-commit-receipt"),
 ("cancel-with-commit",replace(a,client_cancellation=True,app_commit_receipt=True,commit_join_verified=True),"linked-commit-receipt"),
 ("processing",replace(a,app_processing_observed=True),"processing-observed-effect-unverified"),
 ("unknown-source",replace(a,source_verified=False),"request-scope-unverified"),
 ("nonrequest-stream",replace(a,stream=2),"request-scope-unverified"),
 ("no-receipt",a,"insufficient-receipts"),
]
for label,r,want in cases:
    got=assess(r)
    assert got==want,(label,got,want)
    print(f"{label}: {got}")
assert (a.connection,a.stream)!=(replace(a,connection="conn-b").connection,a.stream)
print("equal stream number, different connection: distinct keys")
print(f"PASS {len(cases)+1} known-answer checks")
