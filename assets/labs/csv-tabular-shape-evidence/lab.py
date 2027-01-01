#!/usr/bin/env python3
"""Closed exercise: generated CSV strings only. No file input or network."""
import csv
import io
import platform

cases = [
    ("regular", "item,color\r\na,blue\r\n", "ok"),
    ("duplicate_header", "item,color,color\r\na,blue,red\r\n", "duplicate_header"),
    ("extra_cell", "item,color\r\na,blue,red\r\n", "row_width"),
    ("missing_cell", "item,color\r\na\r\n", "row_width"),
    ("explicit_empty", "item,color\r\na,\r\n", "ok"),
    ("quoted_comma", 'item,color\r\na,"blue,red"\r\n', "ok"),
    ("quoted_newline", 'item,color\r\na,"blue\r\nred"\r\n', "ok"),
    ("empty_header", "item,\r\na,blue\r\n", "empty_header"),
]
def records(raw):
    return list(csv.reader(io.StringIO(raw, newline=""), dialect="excel", strict=True))

def check_shape(raw):
    rows = records(raw)
    if not rows or not rows[0] or any(x == "" for x in rows[0]):
        return "empty_header"
    header = rows[0]
    if len(header) != len(set(header)):
        return "duplicate_header"
    if any(len(row) != len(header) for row in rows[1:]):
        return "row_width"
    return "ok"

def as_dict(raw):
    return list(csv.DictReader(io.StringIO(raw, newline="")))[0]

def main():
    print("CPython", platform.python_version())
    for name, raw, expected in cases:
        got = check_shape(raw)
        if got != expected:
            raise AssertionError((name, got, expected))
        print(f"PASS {name}: {got}")
    controls = [
        ("duplicate mapping retains one color", as_dict(cases[1][1]) == {"item": "a", "color": "red"}),
        ("extra cell has None key", as_dict(cases[2][1])[None] == ["red"]),
        ("missing cell is None", as_dict(cases[3][1])["color"] is None),
        ("explicit empty is empty string", as_dict(cases[4][1])["color"] == ""),
        ("multiline cell preserved", records(cases[6][1])[1][1] == "blue\r\nred"),
    ]
    for desc, passed in controls:
        if not passed:
            raise AssertionError(desc)
        print("PASS", desc)
    print("13/13 known-answer checks passed")

if __name__ == "__main__":
    main()
