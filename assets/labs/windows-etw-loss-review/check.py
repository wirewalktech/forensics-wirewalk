def review(mode, events, file_buffers, realtime_buffers, scope, decode):
    counters=[events]
    if mode=="file": counters.append(file_buffers)
    elif mode=="realtime": counters.append(realtime_buffers)
    elif mode=="both": counters.extend([file_buffers,realtime_buffers])
    else: return "unknown-mode"
    if any(type(n) is not int or n<0 for n in counters):
        return "missing-or-invalid-counter"
    if any(counters):
        return "loss-reported"
    if not scope: return "provider-or-window-unproven"
    if not decode: return "export-coverage-unproven"
    return "no-loss-reported-in-scoped-receipt"

cases=[
("file receipt",("file",0,0,None,True,True),"no-loss-reported-in-scoped-receipt"),
("event count nonzero",("file",3,0,None,True,True),"loss-reported"),
("file buffer loss",("file",0,1,None,True,True),"loss-reported"),
("realtime buffer loss",("realtime",0,None,1,True,True),"loss-reported"),
("both modes missing field",("both",0,0,None,True,True),"missing-or-invalid-counter"),
("missing event count",("file",None,0,None,True,True),"missing-or-invalid-counter"),
("negative count",("file",0,-1,None,True,True),"missing-or-invalid-counter"),
("wrong type boolean",("file",False,0,None,True,True),"missing-or-invalid-counter"),
("unknown mode",("other",0,0,0,True,True),"unknown-mode"),
("provider coverage absent",("file",0,0,None,False,True),"provider-or-window-unproven"),
("decoder coverage absent",("file",0,0,None,True,False),"export-coverage-unproven"),
("realtime receipt",("realtime",0,None,0,True,True),"no-loss-reported-in-scoped-receipt"),
]
for label,args,expected in cases:
    actual=review(*args)
    assert actual==expected,(label,actual,expected)
    print(f"{label}: {actual}")
print(f"PASS {len(cases)} closed checks")
