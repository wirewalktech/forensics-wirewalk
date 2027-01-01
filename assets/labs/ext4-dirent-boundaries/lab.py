"""Closed ext4-like teaching worksheet. No file/device I/O or image parser."""
import struct

BLOCK = 1024
TAIL = struct.pack("<IHBBI", 0, 12, 0, 0xDE, 0x11223344)

def rec(inode, length, name=b"", kind=1):
    assert length >= 8 + len(name)
    return (struct.pack("<IHBB", inode, length, len(name), kind)
            + name + bytes(length - 8 - len(name)))

def inventory(block, *, leaf, feature_filetype, metadata_csum):
    # Explicitly exclude legacy headers, indexed nodes and encrypted+casefold
    # extensions. Classroom supports ordinary 1-KiB leaf records only.
    if not leaf or not feature_filetype:
        return "scope-unsupported", ()
    if len(block) != BLOCK:
        return "wrong-block-size", ()
    if metadata_csum and block[-12:-4] != TAIL[:8]:
        return "tail-structure-invalid", ()
    end = BLOCK - 12 if metadata_csum else BLOCK
    rows = []
    pos = 0
    while pos < end:
        if end - pos < 8:
            return "truncated-header", ()
        inode, length, n, kind = struct.unpack_from("<IHBB", block, pos)
        if length < 8 or length % 4:
            return "invalid-record-length", ()
        if pos + length > end:
            return "record-crosses-boundary", ()
        if n > length - 8:
            return "name-crosses-record", ()
        if inode and n == 0:
            return "empty-active-name", ()
        if inode and kind > 7:
            return "unsupported-file-type", ()
        if inode:
            rows.append((pos, inode, block[pos + 8:pos + 8 + n], kind))
        pos += length
    return ("complete-tail-unverified" if metadata_csum else "complete-no-tail",
            tuple(rows))

def run(block, **kw):
    return inventory(block, **({"leaf": True, "feature_filetype": True,
                               "metadata_csum": False} | kw))

def check(label, got, expected):
    assert got == expected, (label, got, expected)
    print(f"PASS {label}: {got}")

# These are generated raw field buffers, not a native volume.
plain = rec(100, 12, b"a") + rec(100, 12, b"b") + rec(0, 1000, b"stale")
with_tail = rec(100, 12, b"a") + rec(0, 1000) + TAIL
bad = lambda prefix: prefix + bytes(BLOCK-len(prefix))
s = struct.pack
check("hardlink names retained", run(plain), ("complete-no-tail", ((0,100,b"a",1),(12,100,b"b",1))))
check("unused name not emitted", run(rec(0, BLOCK, b"stale")), ("complete-no-tail", ()))
check("tail recognized not verified", run(with_tail,metadata_csum=True), ("complete-tail-unverified",((0,100,b"a",1),)))
check("tail invalid", run(plain,metadata_csum=True), ("tail-structure-invalid",()))
check("wrong block size", run(plain[:-1]), ("wrong-block-size",()))
check("zero length", run(bad(s("<IHBB",1,0,1,1))), ("invalid-record-length",()))
check("unaligned length", run(bad(s("<IHBB",1,9,1,1))), ("invalid-record-length",()))
check("cross boundary", run(bad(s("<IHBB",1,1028,1,1))), ("record-crosses-boundary",()))
check("cross name", run(bad(s("<IHBB",1,8,1,1))), ("name-crosses-record",()))
check("active empty name", run(rec(1,BLOCK)), ("empty-active-name",()))
check("unknown file type", run(rec(1,BLOCK,b"x",0)), ("complete-no-tail",((0,1,b"x",0),)))
check("unsupported file type", run(rec(1,BLOCK,b"x",9)), ("unsupported-file-type",()))
check("index nodes refused", run(plain,leaf=False), ("scope-unsupported",()))
check("legacy header refused", run(plain,feature_filetype=False), ("scope-unsupported",()))
print("14 known-answer checks; no filesystem read or checksum calculated")
