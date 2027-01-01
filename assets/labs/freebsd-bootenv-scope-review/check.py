from pathlib import PurePosixPath
def states(value):
    if not isinstance(value,str) or not value or any(ch not in "NRT" for ch in value) or len(set(value))!=len(value):
        return None
    return tuple(ch in value for ch in "NRT")
def dataset_for(path,mounted):
    target=PurePosixPath(path)
    if not target.is_absolute() or ".." in target.parts:
        return None
    matches=[]
    for mount,dataset in mounted.items():
        m=PurePosixPath(mount)
        if target == m or m in target.parents:
            matches.append((len(m.parts),dataset))
    return max(matches)[1] if matches else None
mounts={"/":"pool/ROOT/active","/home":"pool/home","/usr/src":"pool/usr/src","/var/log":"pool/var/log"}
tests=[
("NR",states("NR"),(True,True,False)),
("N plus T",states("NT"),(True,False,True)),
("temporary only",states("T"),(False,False,True)),
("invalid flag",states("NX"),None),
("repeat flag",states("NN"),None),
("shared log",dataset_for("/var/log/service.log",mounts),"pool/var/log"),
("root config",dataset_for("/etc/rc.conf",mounts),"pool/ROOT/active"),
("source tree",dataset_for("/usr/src/a.c",mounts),"pool/usr/src"),
("path prefix boundary",dataset_for("/usr/src-old/a.c",mounts),"pool/ROOT/active"),
("shared home",dataset_for("/home/student/note.txt",mounts),"pool/home"),
("reject ambiguous parent traversal",dataset_for("/var/../home/a",mounts),None),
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
