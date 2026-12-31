#!/usr/bin/env python3
"""Closed synthetic OOXML-shaped ZIP lesson; no inputs or extraction."""
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile, ZipInfo, ZIP_STORED
from xml.etree import ElementTree as ET

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
CT = b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/></Types>'
RELS = b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
DOC = f'<w:document xmlns:w="{W}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><w:body><w:p><w:r><w:t>Training note</w:t></w:r></w:p><w:sectPr><w:headerReference w:type="default" r:id="rId1"/></w:sectPr></w:body></w:document>'.encode()
DRELS = b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/></Relationships>'

def build(header, year):
    hdr = f'<w:hdr xmlns:w="{W}"><w:p><w:r><w:t>{header}</w:t></w:r></w:p></w:hdr>'.encode()
    files = {"[Content_Types].xml": CT, "_rels/.rels": RELS,
             "word/document.xml": DOC, "word/_rels/document.xml.rels": DRELS,
             "word/header1.xml": hdr}
    buf = BytesIO()
    with ZipFile(buf, "w") as z:
        for name, data in sorted(files.items()):
            info = ZipInfo(name, (year, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_STORED
            z.writestr(info, data)
    return buf.getvalue()

def examine(blob):
    with ZipFile(BytesIO(blob)) as z:
        infos = z.infolist()
        parts = {i.filename: sha256(z.read(i)).hexdigest() for i in infos}
        assert len(parts) == len(infos) == 5  # closed known fixture only
        def story(name):
            return " ".join(e.text or "" for e in ET.fromstring(z.read(name)).iter(f"{{{W}}}t"))
        return sha256(blob).hexdigest(), parts, story("word/document.xml"), story("word/header1.xml"), z.testzip()

a = examine(build("Draft A", 2024))
b = examine(build("Draft B", 2024))
c = examine(build("Draft A", 2025))
checks = [
    ("same main story in A and B", a[2] == b[2] == "Training note"),
    ("header story changed", a[3] == "Draft A" and b[3] == "Draft B"),
    ("only header member digest changed", {k for k in a[1] if a[1][k] != b[1][k]} == {"word/header1.xml"}),
    ("whole archive digest changed with different header", a[0] != b[0]),
    ("all member digests equal after ZIP metadata change", a[1] == c[1]),
    ("whole archive digest changed with ZIP metadata", a[0] != c[0]),
    ("all ZIP CRC checks passed", a[4] is None and b[4] is None and c[4] is None)
]
for label, ok in checks:
    if not ok:
        raise AssertionError(label)
    print("PASS:", label)
print(f"{len(checks)}/{len(checks)} known-answer checks passed")
