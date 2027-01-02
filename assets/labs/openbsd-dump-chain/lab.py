"""Fixed invented OpenBSD backup receipts; not a native dump parser."""
def chain(records,key):
    seen=set()
    while key is not None:
        if key in seen: return "cycle"
        seen.add(key)
        if key not in records: return "missing-predecessor"
        level,parent,expected,positions=records[key]
        if sorted(positions)!=list(range(1,expected+1)): return "volume-mismatch"
        if level==0: return "receipt-complete" if parent is None else "baseline-conflict"
        if parent in records and records[parent][0]>=level: return "level-conflict"
        key=parent
    return "missing-predecessor"
def finding(listed, bytes_receipt):
    return "content-receipt" if bytes_receipt else "listing-only" if listed else "not-established"
records={"A":(0,None,2,[1,2]),"B":(1,"A",1,[1]),
         "C":(2,"B",1,[1]),"D":(2,"B",2,[1,2]),
         "E":(3,"D",2,[1]),"F":(3,"D",2,[1,1]),
         "G":(3,"NO-ID",1,[1]),"H":(2,"C",1,[1])}
rows=[
("Wednesday depends on Monday",chain(records,"D"),"receipt-complete"),
("Tuesday chain",chain(records,"C"),"receipt-complete"),
("missing volume",chain(records,"E"),"volume-mismatch"),
("duplicate position",chain(records,"F"),"volume-mismatch"),
("unknown predecessor",chain(records,"G"),"missing-predecessor"),
("same-level parent",chain(records,"H"),"level-conflict"),
("name only",finding(True,False),"listing-only"),
("receipt present",finding(True,True),"content-receipt"),
("omitted listing",finding(False,False),"not-established"),
]
for label,got,expected in rows:
    assert got==expected,(label,got,expected); print(f"PASS {label}: {got}")
print("9 known-answer checks; no dump or restore execution")
