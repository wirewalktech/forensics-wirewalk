"""Closed fictional dump-type review: not a memory parser."""
def review(kind, region, identity, retained):
    if not identity:
        return "identity-unresolved"
    if kind not in {"active", "complete", "kernel", "automatic", "small"}:
        return "class-unresolved"
    if kind == "active" and region == "guest":
        return "policy-excludes"
    if kind in {"kernel", "automatic"} and region == "user":
        return "policy-excludes"
    if kind == "complete" and region == "firmware" and not retained:
        return "firmware-not-established"
    if kind == "small" and region != "selected-stack":
        return "scope-not-established"
    return "retained-observation-stipulated" if retained else "location-unavailable"
rows = [
    ("active guest", ("active","guest",True,False), "policy-excludes"),
    ("automatic user", ("automatic","user",True,False), "policy-excludes"),
    ("small selected stack", ("small","selected-stack",True,True), "retained-observation-stipulated"),
    ("small unrelated", ("small","unrelated",True,False), "scope-not-established"),
    ("complete firmware", ("complete","firmware",True,False), "firmware-not-established"),
    ("complete missing page", ("complete","user",True,False), "location-unavailable"),
    ("wrong crash", ("kernel","kernel",False,True), "identity-unresolved"),
    ("unknown type", ("unknown","kernel",True,True), "class-unresolved"),
]
for label,args,expected in rows:
    got=review(*args); assert got==expected,(label,got,expected); print(f"PASS {label}: {got}")
print("8 known-answer checks; fictional receipts only")
