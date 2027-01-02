"""Closed Linux exercise; observes only the temporary directory it creates."""
import ctypes
import os
import pathlib
import platform
import struct
import tempfile

CREATE, MODIFY, FROM, TO = 0x100, 0x2, 0x40, 0x80
libc = ctypes.CDLL(None, use_errno=True)
libc.inotify_init1.argtypes = [ctypes.c_int]
libc.inotify_init1.restype = ctypes.c_int
libc.inotify_add_watch.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_uint32]
libc.inotify_add_watch.restype = ctypes.c_int
header = struct.Struct("=iIII")

def check(ok, description):
    assert ok, description
    print("PASS", description)

def checked_call(value):
    if value < 0:
        errno = ctypes.get_errno()
        raise OSError(errno, os.strerror(errno))
    return value

def events(fd):
    rows = []
    while True:
        try:
            data = os.read(fd, 65536)
        except BlockingIOError:
            return rows
        if not data:
            raise RuntimeError("unexpected EOF")
        offset = 0
        while offset < len(data):
            if offset + header.size > len(data):
                raise ValueError("truncated header")
            wd, mask, cookie, size = header.unpack_from(data, offset)
            offset += header.size
            if offset + size > len(data):
                raise ValueError("truncated name field")
            raw = data[offset:offset+size]
            offset += size
            rows.append((wd, mask, cookie, raw.split(b"\x00",1)[0]))
def present(rows, w, m, n):
    return [(i,c) for i,(wd,mask,c,name) in enumerate(rows)
            if wd == w and mask & m and name == n]

def main():
    print("Python", platform.python_version(), "Linux", platform.release())
    with tempfile.TemporaryDirectory(prefix="ww-inotify-") as raw:
        root = pathlib.Path(raw)
        left = root/"left"; right = root/"right"; hidden = left/"nested"
        hidden.mkdir(parents=True); right.mkdir()
        fd = checked_call(libc.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC))
        try:
            wl = checked_call(libc.inotify_add_watch(fd, os.fsencode(left), CREATE|MODIFY|FROM|TO))
            wr = checked_call(libc.inotify_add_watch(fd, os.fsencode(right), CREATE|MODIFY|FROM|TO))
            p=left/"record.txt"
            with p.open("wb", buffering=0) as f:
                f.write(b"alpha")
                f.write(b"beta")
                f.write(b"gamma")
            (hidden/"child.txt").write_bytes(b"local fixture only")
            p.rename(right/"renamed.txt")
            rows=events(fd)
            created=present(rows,wl,CREATE,b"record.txt")
            changes=present(rows,wl,MODIFY,b"record.txt")
            origin=present(rows,wl,FROM,b"record.txt")
            dest=present(rows,wr,TO,b"renamed.txt")
            check(wl != wr, "two directory watch descriptors")
            check(len(created)==1, "creation visible inside watched directory")
            check(0 < len(changes) < 3, "three writes produce fewer unread MODIFY notifications")
            check(not any(n==b"child.txt" for _,_,_,n in rows), "nested child excluded from nonrecursive watch")
            check(len(origin)==len(dest)==1, "paired cross-directory rename events present")
            check(origin[0][1]!=0 and origin[0][1]==dest[0][1], "rename pair has matching nonzero cookie")
            check(origin[0][0]<dest[0][0], "FROM precedes TO in one event queue")
            check((right/"renamed.txt").read_bytes()==b"alphabetagamma", "renamed object's content independently matches")
            check(not p.exists(), "old pathname absent after rename in local fixture")
            check(events(fd)==[], "same queue drained")
        finally:
            os.close(fd)
    print("10 native checks; no external directory watched")
if __name__=="__main__":
    main()
