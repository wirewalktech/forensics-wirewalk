def stage_state(staged, committed, ready, applied, failed):
    if staged is not True:
        return "not staged or unknown"
    if any(type(x) is not bool for x in (committed,ready,applied,failed)):
        return "missing state"
    if (applied and failed) or ((applied or failed or ready) and not committed):
        return "conflict"
    if applied:
        return "reported applied"
    if failed:
        return "reported failed"
    if committed and ready:
        return "ready, not applied"
    if committed:
        return "committed, not applied"
    return "uncommitted"

def claim(callback, preapproval):
    if type(preapproval) is not bool:
        return "unknown callback scope"
    if preapproval:
        return "preapproval only"
    if callback == "STATUS_SUCCESS":
        return "reported commit success"
    if callback == "STATUS_PENDING_USER_ACTION":
        return "pending user action"
    return "no positive completion receipt"

tests=[
("non-staged",stage_state(False,True,False,False,False),"not staged or unknown"),
("staged ready",stage_state(True,True,True,False,False),"ready, not applied"),
("staged applied",stage_state(True,True,True,True,False),"reported applied"),
("staged failed",stage_state(True,True,False,False,True),"reported failed"),
("uncommitted",stage_state(True,False,False,False,False),"uncommitted"),
("pending verification",stage_state(True,True,False,False,False),"committed, not applied"),
("contradictory outcome",stage_state(True,True,True,True,True),"conflict"),
("missing outcome",stage_state(True,True,False,None,False),"missing state"),
("preapproval success",claim("STATUS_SUCCESS",True),"preapproval only"),
("callback scope missing",claim("STATUS_SUCCESS",None),"unknown callback scope"),
("commit success",claim("STATUS_SUCCESS",False),"reported commit success"),
("pending user action",claim("STATUS_PENDING_USER_ACTION",False),"pending user action"),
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
