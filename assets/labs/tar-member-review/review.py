#!/usr/bin/env python3
"""Closed synthetic TAR exercise; no file arguments, extraction or network."""
import hashlib
import io
import sys
import tarfile


def make_archive(rows):
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode='w', format=tarfile.USTAR_FORMAT) as archive:
        for name, payload, timestamp in rows:
            member = tarfile.TarInfo(name)
            member.size = len(payload)
            member.mtime = timestamp
            member.mode = 0o644
            archive.addfile(member, io.BytesIO(payload))
    return buffer.getvalue()


def examine(raw):
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as archive:
        members = archive.getmembers()
        rows = [(m.name, m.offset, archive.extractfile(m).read()) for m in members]
        selected = archive.extractfile(archive.getmember('report.txt')).read()
    return rows, selected


def verify(label, condition):
    if not condition:
        raise SystemExit('FAIL: ' + label)
    print('PASS: ' + label)


fixture = [('report.txt', b'first\n', 100), ('notes.txt', b'note\n', 101), ('report.txt', b'second\n', 102)]
archive_a = make_archive(fixture)
archive_b = make_archive([fixture[2], fixture[1], fixture[0]])
rows_a, selected_a = examine(archive_a)
rows_b, selected_b = examine(archive_b)
print('Python', sys.version.split()[0])
for i, (name, offset, payload) in enumerate(rows_a, 1):
    print(i, name, 'header-offset='+str(offset), 'sha256='+hashlib.sha256(payload).hexdigest())
verify('three member records in archive order', [x[0] for x in rows_a] == ['report.txt', 'notes.txt', 'report.txt'])
verify('two distinct report records retain different bytes', rows_a[0][2] == b'first\n' and rows_a[2][2] == b'second\n')
verify('header offsets locate three distinct records', [x[1] for x in rows_a] == [0, 1024, 2048])
verify('name lookup selects final report in archive A', selected_a == b'second\n')
verify('reversing report order changes name-selected bytes', selected_b == b'first\n')
verify('member name and byte multiset unchanged by order reversal', sorted((x[0], x[2]) for x in rows_a) == sorted((x[0], x[2]) for x in rows_b))
verify('whole archive SHA-256 differs', hashlib.sha256(archive_a).digest() != hashlib.sha256(archive_b).digest())
print('7/7 known-answer checks passed')
