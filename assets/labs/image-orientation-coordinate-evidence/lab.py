"""Fixed generated image only, no arguments or external input."""
import io, hashlib, sys
from PIL import Image, ImageOps, __version__
def digest(x):
    return hashlib.sha256(x).hexdigest()
def check(name, actual, expected):
    assert actual == expected, (name, actual, expected)
    print(f"{name}: {actual!r} PASS")
print(f"Python {sys.version.split()[0]}; Pillow {__version__}")
# Solid-color stripes make the test insensitive to small JPEG codec loss.
img = Image.new("RGB", (48, 24))
img.paste((240, 0, 0), (0,0,24,24))
img.paste((0, 0, 240), (24,0,48,24))
exif = Image.Exif(); exif[274] = 6
buf = io.BytesIO()
img.save(buf, format="JPEG", quality=95, subsampling=0, exif=exif)
original = buf.getvalue()
before = digest(original)
with Image.open(io.BytesIO(original)) as native:
    check("stored dimensions", native.size, (48,24))
    check("stored orientation", native.getexif().get(274), 6)
    displayed = ImageOps.exif_transpose(native)
    check("display dimensions", displayed.size, (24,48))
    check("derivative orientation absent", displayed.getexif().get(274), None)
    check("source object retains orientation", native.getexif().get(274), 6)
    def dominant(im, position):
        r,g,b=im.getpixel(position)
        return "red" if r>200 and b<30 else "blue" if b>200 and r<30 else "other"
    check("stored left/right", [dominant(native,p) for p in [(12,12),(36,12)]], ["red","blue"])
    check("display top/bottom", [dominant(displayed,p) for p in [(11,12),(11,36)]], ["red","blue"])
    out=io.BytesIO(); displayed.save(out, format="PNG")
    with Image.open(io.BytesIO(out.getvalue())) as reopened:
        check("derivative reopened dimensions", reopened.size, (24,48))
        check("PNG digest equals original", digest(out.getvalue())==before, False)
check("original unchanged", digest(original)==before, True)
print("10 checks passed; generated JPEG and PNG in memory only")
