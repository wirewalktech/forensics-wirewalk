from uuid import UUID
from datetime import datetime

def image_key(image):
    return (UUID(image["uuid"]), image["arch"])
def candidate(report, symbol):
    return image_key(report) == image_key(symbol)
def elapsed(a,b):
    first,last=datetime.fromisoformat(a),datetime.fromisoformat(b)
    if first.tzinfo is None or last.tzinfo is None:
        raise ValueError("missing offset")
    seconds=(last-first).total_seconds()
    return seconds if seconds >= 0 else None
def exit_claim(note):
    if note == "NON-FATAL CONDITION":
        return "no exit from this condition"
    if note == "SIMULATED":
        return "no crash from this condition"
    return "mechanism review required"

image={"uuid":"11111111-2222-4333-8444-555555555555","arch":"arm64"}
tests=[
("matching UUID and architecture",candidate(image,{"uuid":"11111111222243338444555555555555","arch":"arm64"}),True),
("different UUID",candidate(image,{"uuid":"11111111-2222-4333-8444-555555555556","arch":"arm64"}),False),
("different architecture",candidate(image,{"uuid":image["uuid"],"arch":"x86_64"}),False),
("offset-aware interval",elapsed("2027-01-01T11:58:00-05:00","2027-01-01T17:00:00+00:00"),120),
("reversed interval",elapsed("2027-01-01T12:00:05-05:00","2027-01-01T17:00:00+00:00"),None),
("nonfatal marker",exit_claim("NON-FATAL CONDITION"),"no exit from this condition"),
("simulated marker",exit_claim("SIMULATED"),"no crash from this condition"),
("ordinary or absent note",exit_claim(None),"mechanism review required"),
]
try:
    elapsed("2027-01-01T12:00:00","2027-01-01T17:00:00+00:00")
except ValueError:
    tests.append(("missing offset rejected",True,True))
else:
    tests.append(("missing offset rejected",False,True))

passed=0
for label,actual,expected in tests:
    if actual == expected:
        print("PASS",label)
        passed += 1
    else:
        print("FAIL",label,repr(actual),repr(expected))
print(f"{passed}/{len(tests)} passed")
raise SystemExit(passed != len(tests))
