def class_scope(record, target):
    keys=("device","service","identifier_type","identifier","requirement")
    if any(k not in record or k not in target or not isinstance(record[k],str) or not isinstance(target[k],str) or not record[k] or not target[k] for k in keys):
        return "identity incomplete"
    return "candidate exact match" if all(record[k]==target[k] for k in keys) else "different applicability"
def policy_claim(rows, target):
    if any(class_scope(r,target)=="identity incomplete" for r in rows):
        return "review incomplete identities"
    applicable=[r for r in rows if class_scope(r,target)=="candidate exact match"]
    if not applicable:
        return "no matching supplied row"
    if any(r.get("installed") is not True or type(r.get("decision")) is not str or r["decision"] not in {"allow","deny"} for r in applicable):
        return "installation or decision unresolved"
    if any(r["decision"]=="deny" for r in applicable):
        return "documented deny candidate"
    return "documented allow candidate"
target={"device":"classroom-1","service":"conceptual class","identifier_type":"bundleID","identifier":"test.example.app","requirement":"opaque requirement A"}
allow={**target,"installed":True,"decision":"allow"}
deny={**target,"installed":True,"decision":"deny"}
tests=[
("exact stored descriptors",class_scope(allow,target),"candidate exact match"),
("different service",class_scope({**allow,"service":"other"},target),"different applicability"),
("different app id type",class_scope({**allow,"identifier_type":"path"},target),"different applicability"),
("different requirement",class_scope({**allow,"requirement":"opaque requirement B"},target),"different applicability"),
("other device",policy_claim([{**allow,"device":"classroom-2"}],target),"no matching supplied row"),
("allow candidate",policy_claim([allow],target),"documented allow candidate"),
("restrictive conflict",policy_claim([allow,deny],target),"documented deny candidate"),
("unknown installation",policy_claim([{**allow,"installed":None}],target),"installation or decision unresolved"),
("unknown decision",policy_claim([{**allow,"decision":"unspecified"}],target),"installation or decision unresolved"),
("missing descriptor",policy_claim([{k:v for k,v in allow.items() if k!="requirement"}],target),"review incomplete identities"),
]

passed=0
for label,actual,expected in tests:
    if actual == expected:
        print("PASS",label)
        passed += 1
    else:
        print("FAIL",label,repr(actual),repr(expected))
print(f"{passed}/{len(tests)} passed")
raise SystemExit(passed != len(tests))
