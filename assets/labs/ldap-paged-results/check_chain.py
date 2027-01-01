#!/usr/bin/env python3
"""Review invented page receipts; not an LDAP client, query builder or collector."""
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Receipt:
    scope: str
    sent: str
    returned: str | None
    status: str
    entries: tuple[str, ...]
    estimate: int | None = None
    size: int = 2

def review(pages):
    if not pages:
        return "no-receipts"
    seen = set()
    duplicate = False
    expected = ""
    scope = pages[0].scope
    ended = False
    for p in pages:
        if ended:
            return "extra-after-terminal"
        if p.scope != scope or p.sent != expected:
            return "chain-mismatch"
        if p.status != "success":
            return "error"
        if p.returned is None:
            return "control-missing"
        if p.size == 0:
            return "abandoned"
        for row in p.entries:
            if row in seen:
                duplicate = True
            seen.add(row)
        expected = p.returned
        ended = expected == ""
    if not ended:
        return "open-chain"
    if duplicate:
        return "terminal-with-duplicates"
    return "terminal-receipt-chain"

def main():
    a=Receipt("scope-A","","opaque-x","success",("E1","E2"),8)
    b=Receipt("scope-A","opaque-x","","success",("E3",),0)
    tests=[
        ("no receipts",[],"no-receipts"),
        ("expected chain",[a,b],"terminal-receipt-chain"),
        ("estimate not count",[replace(a,estimate=500),b],"terminal-receipt-chain"),
        ("one complete page",[replace(a,returned="")],"terminal-receipt-chain"),
        ("nonempty final cookie",[a],"open-chain"),
        ("wrong cookie",[a,replace(b,sent="opaque-y")],"chain-mismatch"),
        ("wrong request scope",[a,replace(b,scope="scope-B")],"chain-mismatch"),
        ("missing first receipt",[b],"chain-mismatch"),
        ("server error final",[a,replace(b,status="size-limit")],"error"),
        ("missing response control",[a,replace(b,returned=None)],"control-missing"),
        ("abandon receipt",[a,replace(b,size=0,entries=())],"abandoned"),
        ("duplicate identity",[a,replace(b,entries=("E2","E3"))],"terminal-with-duplicates"),
        ("extra terminal receipt",[a,b,b],"extra-after-terminal"),
        ("changed page size",[a,replace(b,size=3)],"terminal-receipt-chain"),
    ]
    for label,pages,expected in tests:
        actual=review(pages)
        assert actual==expected,(label,actual,expected)
        print(f"{label}: {actual}")
    print(f"PASS {len(tests)} known-answer checks")

if __name__=="__main__":
    main()
