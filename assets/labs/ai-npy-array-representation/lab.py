"""Generate small numeric NPY specimens in memory; never load external input."""
from io import BytesIO
import hashlib
import numpy as np
from numpy.lib import format
print(f"numpy={np.__version__}")
checks=0
def check(label,actual,expected):
    global checks
    assert actual==expected,(label,actual,expected)
    checks+=1
    print(f"{label}: {actual}")
def saved(a):
    f=BytesIO()
    np.save(f,a,allow_pickle=False)
    return f.getvalue()
def inspect(blob):
    f=BytesIO(blob)
    check("format_version",format.read_magic(f),(1,0))
    shape,is_fortran,kind=format.read_array_header_1_0(f)
    length=len(blob)-f.tell()
    return (shape,is_fortran,kind.str,length)
def loaded(blob):
    return np.load(BytesIO(blob),allow_pickle=False)
base=np.array([[1,2,3],[4,5,6]],dtype="<i2",order="C")
variants={
    "little_c":saved(base),
    "little_f":saved(np.array(base,dtype="<i2",order="F")),
    "big_c":saved(np.array(base,dtype=">i2",order="C")),
    "flat_c":saved(base.reshape(6)),
    "wide_c":saved(base.astype("<i4")),
}
expected={
    "little_c":((2,3),False,"<i2",12),
    "little_f":((2,3),True,"<i2",12),
    "big_c":((2,3),False,">i2",12),
    "flat_c":((6,),False,"<i2",12),
    "wide_c":((2,3),False,"<i4",24),
}
for name,blob in variants.items():
    check(name+"_header",inspect(blob),expected[name])
    check(name+"_values_equal",bool(np.array_equal(base,loaded(blob))),name!="flat_c")
check("five_distinct_file_digests",len({hashlib.sha256(b).hexdigest() for b in variants.values()}),5)
f=BytesIO(variants["little_c"]+b"extra")
check("appended_read_values",bool(np.array_equal(np.load(f,allow_pickle=False),base)),True)
check("remaining_bytes",f.read(),b"extra")
check("trailing_digest_differs",hashlib.sha256(f.getvalue()).digest()!=hashlib.sha256(variants["little_c"]).digest(),True)
print(f"{checks} known-answer checks passed.")
