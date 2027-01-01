"""Generate a local synthetic raster; use Tesseract TSV only on that raster."""
import csv, hashlib, io, os, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
def sha(data): return hashlib.sha256(data).hexdigest()
def read_tsv(data):
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8")), delimiter="\t"))
    assert rows and all(c in rows[0] for c in ("level","left","top","width","height","conf","text"))
    return [r for r in rows if r["level"] == "5" and r["text"]]
def run_ocr(file):
    proc = subprocess.run(["tesseract", str(file), "stdout", "-l", "eng", "--psm", "6", "tsv"], check=True, capture_output=True, env={**os.environ, "OMP_THREAD_LIMIT":"1"})
    return proc.stdout
def box(row): return tuple(int(row[k]) for k in ("left","top","width","height"))
def mapped(row, x, y):
    a,b,c,d = box(row)
    return a+x,b+y,c,d
def contains(bounds, extent):
    x,y,w,h = extent
    l,t,r,b = bounds
    return l<=x and t<=y and w>0 and h>0 and x+w<=r and y+h<=b
count=0
def check(label, result):
    global count
    assert result,label
    count+=1
    print(label + ": PASS")
with tempfile.TemporaryDirectory(prefix="ocr-classroom-") as d:
    base=Path(d)
    img = Image.new("L",(800,400),255)
    dr = ImageDraw.Draw(img)
    font=ImageFont.truetype(str(FONT),60)
    dr.text((100,60),"ALPHA",font=font,fill=0)
    dr.text((100,210),"BRAVO",font=font,fill=0)
    crop=(60,180,440,320)
    full=base/"page.png"; derivative=base/"crop.png"
    img.save(full); img.crop(crop).save(derivative)
    fullbytes, cropbytes = full.read_bytes(), derivative.read_bytes()
    ft,ct = run_ocr(full),run_ocr(derivative)
    fr,cr = read_tsv(ft),read_tsv(ct)
    print("page SHA256",sha(fullbytes))
    print("crop SHA256",sha(cropbytes))
    print("page TSV SHA256",sha(ft))
    print("crop TSV SHA256",sha(ct))
    print("page word rows",[(r["text"],box(r)) for r in fr])
    print("crop word rows",[(r["text"],box(r)) for r in cr])
    check("full text inventory", [r["text"] for r in fr] == ["ALPHA","BRAVO"])
    check("crop text inventory", [r["text"] for r in cr] == ["BRAVO"])
    check("distinct raster identities",sha(fullbytes)!=sha(cropbytes))
    check("all full words inside page",all(contains((0,0,800,400),box(r)) for r in fr))
    check("crop word inside crop",all(contains((0,0,380,140),box(r)) for r in cr))
    check("mapped word belongs to crop region",all(contains(crop,mapped(r,60,180)) for r in cr))
    # Do not assume independently segmented word boxes necessarily agree.
    print("mapped words",[(r["text"],mapped(r,60,180)) for r in cr])
    check("mapped BRAVO below page midpoint",mapped(cr[0],60,180)[1]>200)
    check("unmapped crop coordinates would refer to upper page",box(cr[0])[1]<140)
print(f"PASS {count} synthetic-image/TSV checks; no AI model, case, or production OCR")
