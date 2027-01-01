"""Offline known-answer exercise. Only creates blank in-memory PDF bytes."""
from io import BytesIO
from hashlib import sha256
import sys
import pypdf
from pypdf import PdfReader, PdfWriter

def sample(labelled):
    w = PdfWriter()
    for n in range(5):
        # Distinct page widths are inert markers, not visible printed page numbers.
        w.add_blank_page(width=300+n, height=400)
    if labelled:
        w.set_page_label(0,1,style="/r",start=1)
        w.set_page_label(2,2,prefix="Exhibit-",style="/D",start=1)
        w.set_page_label(3,3,prefix="Appendix")
        w.set_page_label(4,4,prefix="Exhibit-",style="/D",start=1)
    b=BytesIO(); w.write(b); return b.getvalue()

def examine(raw):
    r=PdfReader(BytesIO(raw), strict=True)
    return [(i, i+1, r.page_labels[i], int(p.mediabox.width))
            for i,p in enumerate(r.pages)]

def main():
    print("Python",sys.version.split()[0],"pypdf",pypdf.__version__)
    original=sample(True); fallback=sample(False)
    labelled=examine(original); default=examine(fallback)
    expected=[(0,1,"i",300),(1,2,"ii",301),
              (2,3,"Exhibit-1",302),(3,4,"Appendix",303),
              (4,5,"Exhibit-1",304)]
    cases = {
      "five indexed records": len(labelled)==5,
      "zero-based indexes": [r[0] for r in labelled]==[0,1,2,3,4],
      "one-based positions": [r[1] for r in labelled]==[1,2,3,4,5],
      "explicit mixed label ranges": labelled==expected,
      "ambiguous label": [r[0] for r in labelled if r[2]=="Exhibit-1"]==[2,4],
      "absent label": not [r for r in labelled if r[2]=="Exhibit-2"],
      "distinct page markers": len({r[3] for r in labelled})==5,
      "fallback decimal numbering": [r[2] for r in default]==["1","2","3","4","5"],
      "same physical marker sequence": [r[3] for r in default]==[r[3] for r in labelled],
      "different document hashes": sha256(original).digest()!=sha256(fallback).digest(),
      "same-byte reread stable": examine(original)==labelled,
    }
    for r in labelled: print(*r,sep=" | ")
    for name,passed in cases.items(): print(("PASS" if passed else "FAIL"),name)
    print(f"{sum(cases.values())}/{len(cases)} passed")
    return 0 if all(cases.values()) else 1

if __name__=="__main__": raise SystemExit(main())
