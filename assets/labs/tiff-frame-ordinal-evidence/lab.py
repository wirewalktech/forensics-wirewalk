"""Fixed generated TIFF images in memory only."""
import io, hashlib, sys
from PIL import Image, __version__
def check(name, actual, expected):
    assert actual==expected,(name,actual,expected)
    print(f"{name}: {actual!r} PASS")
print(f"Python {sys.version.split()[0]}; Pillow {__version__}")
imgs=[Image.new('L',(12,9),v) for v in (17,105,221)]
buf=io.BytesIO(); imgs[0].save(buf,format='TIFF',save_all=True,append_images=imgs[1:],compression='raw')
raw=buf.getvalue(); before=hashlib.sha256(raw).digest()
with Image.open(io.BytesIO(raw)) as im:
    check("format", im.format, "TIFF")
    check("Pillow frame count", im.n_frames, 3)
    check("initial zero-origin ordinal", im.tell(), 0)
    check("initial pixel sample", im.getpixel((2,2)),17)
    observed=[]
    for i in range(im.n_frames):
        im.seek(i)
        observed.append((im.tell(), im.size, im.mode, im.getpixel((2,2))))
    check("ordered inventory",observed,[(0,(12,9),'L',17),(1,(12,9),'L',105),(2,(12,9),'L',221)])
    try: im.seek(3)
    except EOFError: missing=True
    else: missing=False
    check("out-of-range ordinal raises EOFError",missing,True)
    im.seek(1)
    out=io.BytesIO(); im.copy().save(out,format='TIFF')
with Image.open(io.BytesIO(out.getvalue())) as one:
    check("derivative frame count",one.n_frames,1)
    check("derivative source ordinal sample",one.getpixel((2,2)),105)
    check("derivative starts at zero",one.tell(),0)
check("source digest unchanged",hashlib.sha256(raw).digest()==before,True)
check("derivative digest equals source",hashlib.sha256(out.getvalue()).digest()==before,False)
print("11 checks passed; no external TIFF opened")
