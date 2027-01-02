"""Generate and parse inert synthetic notebook-shaped JSON bytes. Never execute cells."""
import hashlib, json, re, sys
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
def digest(data): return hashlib.sha256(data).hexdigest()
def enc(obj,**opts): return json.dumps(obj, ensure_ascii=False, **opts).encode()
def cell_source(cell):
    v=cell["source"]
    if isinstance(v,str): return v
    if isinstance(v,list) and all(isinstance(s,str) for s in v): return "".join(v)
    raise ValueError("unexpected source")
def inventory(obj):
    assert (obj["nbformat"],obj["nbformat_minor"]) == (4,5)
    cells=obj["cells"]
    ids=[c["id"] for c in cells]
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r"[A-Za-z0-9_-]{1,64}",i) for i in ids):
        raise ValueError("invalid or duplicate cell ID")
    return {c["id"]: (digest(cell_source(c).encode()), c.get("execution_count"), digest(enc(c.get("outputs",[]),sort_keys=True,separators=(",",":")))) for c in cells}
base={"nbformat":4,"nbformat_minor":5,"metadata":{},"cells":[
    {"id":"alpha","cell_type":"code","metadata":{},"source":"2 + 2\n","execution_count":7,"outputs":[{"output_type":"execute_result","execution_count":7,"metadata":{},"data":{"text/plain":"4"}}]},
    {"id":"beta","cell_type":"code","metadata":{},"source":"3 + 2\n","execution_count":3,"outputs":[{"output_type":"execute_result","execution_count":3,"metadata":{},"data":{"text/plain":"5"}}]}
]}
formatted=deepcopy(base); formatted["cells"][0]["source"]=["2 + 2","\n"]
edited=deepcopy(base); edited["cells"][0]["source"]="2 + 3\n"
output=deepcopy(base); output["cells"][0]["outputs"][0]["data"]["text/plain"]="9"
reordered=deepcopy(base); reordered["cells"].reverse()
duplicate=deepcopy(base); duplicate["cells"][1]["id"]="alpha"
variants={"baseline":base,"formatting":formatted,"source_changed":edited,"output_changed":output,"reordered":reordered,"duplicate":duplicate}
print("CPython", sys.version.split()[0])
with TemporaryDirectory(prefix="ww-notebook-") as d:
    root=Path(d)
    for name,obj in variants.items():
        (root/(name+".json")).write_bytes(enc(obj,indent=2 if name=="baseline" else None))
    raw={name:(root/(name+".json")).read_bytes() for name in variants}
    parsed={name:json.loads(data) for name,data in raw.items()}
    original=inventory(parsed["baseline"])
    assert digest(raw["baseline"]) != digest(raw["formatting"])
    assert inventory(parsed["formatting"]) == original
    print("formatting: file digest differs, extracted cell tuples match")
    altered=inventory(parsed["source_changed"])
    assert altered["alpha"][0] != original["alpha"][0]
    assert altered["alpha"][1:] == original["alpha"][1:]
    print("source_changed: source differs, stored count and output match")
    altered=inventory(parsed["output_changed"])
    assert altered["alpha"][:2] == original["alpha"][:2]
    assert altered["alpha"][2] != original["alpha"][2]
    print("output_changed: source and count match, output differs")
    assert inventory(parsed["reordered"]) == original
    assert list(inventory(parsed["reordered"])) != list(original)
    print("reordered: per-ID tuples match, cell order differs")
    assert [v[1] for v in original.values()] == [7,3]
    print("baseline: stored counts 7,3; not a verified execution history")
    try: inventory(parsed["duplicate"])
    except ValueError: print("duplicate: rejected by scoped ID check")
    else: raise AssertionError("duplicate ID accepted")
print("10 known-answer checks passed. No notebook runtime or code executed.")
