def parse(line):
    fields=line.split()
    if fields.count("-")!=1:
        raise ValueError("separator")
    i=fields.index("-")
    if i<6 or len(fields)!=i+4:
        raise ValueError("row width")
    a,b,dev,root,target,opts=fields[:6]
    if not (a.isdecimal() and b.isdecimal()
            and len(dev.split(":"))==2 and all(x.isdecimal() for x in dev.split(":"))):
        raise ValueError("identity")
    return (int(a),int(b),dev,root,target,opts,tuple(fields[6:i]),*fields[i+1:])

def lookup(rows,target):
    at_target=[row for row in rows if row[4]==target]
    ids={row[1] for row in at_target if row[0]!=row[1]}
    return sorted(row[0] for row in at_target if row[0] not in ids)

base=parse("20 9 8:2 / / rw - ext4 /dev/classroom rw")
bind=parse("35 20 8:2 /project /exam rw shared:4 future:1 - ext4 /dev/classroom rw")
top=parse("40 35 0:22 / /exam ro master:2 - tmpfs none rw")
other=parse("41 20 8:2 /another /second rw - ext4 /dev/classroom rw")
raw=parse(r"42 20 8:2 /lab\040space /raw rw - ext4 /dev/classroom rw")
checks=[
("missing parent row retained",base[1]==9),
("mount root and target distinct",bind[3:5]==("/project","/exam")),
("optional fields variable",bind[6]==("shared:4","future:1")),
("filesystem and source retained",bind[7:9]==("ext4","/dev/classroom")),
("device does not identify mount",bind[2]==other[2] and bind[0]!=other[0]),
("local overmount candidate",lookup([base,bind,top,other],"/exam")==[40]),
("whole-snapshot scope needed",lookup([base,bind,other],"/exam")==[35]),
("per-mount and super options distinct",top[5]=="ro" and top[-1]=="rw"),
("raw escaping retained",raw[3]==r"/lab\040space"),
]
for label,test in checks:
    assert test,label
    print(f"{label}: PASS")
for label,line in [("no separator","42 20 8:2 / / rw ext4 none rw"),("truncated suffix","42 20 8:2 / / rw - ext4 none")]:
    try:
        parse(line)
    except ValueError:
        print(f"{label}: rejected")
    else:
        raise AssertionError(label)
print(f"PASS {len(checks)+2} closed checks")
