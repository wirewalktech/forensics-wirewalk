def effective(rows, var):
    # Rows are already transcribed literal assignments in confirmed read order.
    value=None
    for mapping in rows:
        if var in mapping:
            value=mapping[var]
    if not isinstance(value,str):
        return "unknown"
    if value.lower() in {"yes","true","on","1"}:
        return "enabled"
    if value.lower() in {"no","false","off","0"}:
        return "disabled"
    return "unknown"
def process_receipt(pidfile, processes, expected):
    if pidfile is None or processes is None:
        return "scope unknown"
    if type(pidfile) is not int or pidfile < 1:
        return "invalid PID"
    if pidfile not in processes:
        return "no match in inventory"
    if processes[pidfile] != expected:
        return "different first argument"
    return "candidate process match"
tests=[
("default enabled",effective([{"labsvc":"YES"},{}],"labsvc"),"enabled"),
("local override",effective([{"labsvc":"YES"},{"labsvc":"NO"}],"labsvc"),"disabled"),
("service override",effective([{"labsvc":"YES"},{"labsvc":"NO"},{"labsvc":"on"}],"labsvc"),"enabled"),
("missing value",effective([{}],"labsvc"),"unknown"),
("unknown token",effective([{"labsvc":"maybe"}],"labsvc"),"unknown"),
("no PID record",process_receipt(None,{},"labsvc"),"scope unknown"),
("no process inventory",process_receipt(12,None,"labsvc"),"scope unknown"),
("different process",process_receipt(12,{12:"other"},"labsvc"),"different first argument"),
("missing process",process_receipt(12,{14:"labsvc"},"labsvc"),"no match in inventory"),
("candidate",process_receipt(12,{12:"labsvc"},"labsvc"),"candidate process match"),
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
