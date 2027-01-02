"""Fixed synthetic MAT v5 arrays only; no path arguments or external files."""
import io, hashlib, sys
import numpy as np
import scipy
from scipy.io import savemat, loadmat, whosmat
def check(name, actual, expected):
    assert actual==expected,(name,actual,expected)
    print(f"{name}: {actual!r} PASS")
print(f"Python {sys.version.split()[0]}; NumPy {np.__version__}; SciPy {scipy.__version__}")
b=io.BytesIO()
savemat(b,{'row':np.array([[4,5,6]],dtype=np.int16),'col':np.array([[4],[5],[6]],dtype=np.int16),'flag':np.array([[True]])},format='5',do_compression=True)
raw=b.getvalue(); before=hashlib.sha256(raw).digest()
inventory=sorted(whosmat(io.BytesIO(raw)))
check("inventory",inventory,[('col',(3,1),'int16'),('flag',(1,1),'logical'),('row',(1,3),'int16')])
default=loadmat(io.BytesIO(raw), verify_compressed_data_integrity=True)
check("default row shape", default['row'].shape,(1,3))
check("default column shape", default['col'].shape,(3,1))
check("default flag shape", default['flag'].shape,(1,1))
reduced=loadmat(io.BytesIO(raw),squeeze_me=True,verify_compressed_data_integrity=True)
check("squeezed row shape",reduced['row'].shape,(3,))
check("squeezed column shape",reduced['col'].shape,(3,))
check("squeezed values compare equally",np.array_equal(reduced['row'],reduced['col']),True)
selection=loadmat(io.BytesIO(raw), variable_names=['row'],verify_compressed_data_integrity=True)
check("selected variable names",sorted(k for k in selection if not k.startswith('__')),['row'])
check("selection does not remove source col",any(e[0]=='col' for e in whosmat(io.BytesIO(raw))),True)
check("preserved byte identity",hashlib.sha256(raw).digest()==before,True)
print("10 checks passed; no MATLAB installation or external data used")
