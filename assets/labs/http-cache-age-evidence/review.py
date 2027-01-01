#!/usr/bin/env python3
# Closed integer-second classroom model of the RFC 9111 age calculation.
# No sockets, file access, HTTP parser, cache server or wall-clock dependence.
def age(date_value, age_value, request_time, response_time, now):
    if not request_time <= response_time <= now or age_value < 0:
        raise ValueError('invalid observation order or age')
    apparent = max(0, response_time - date_value)
    corrected = age_value + (response_time - request_time)
    return max(apparent, corrected) + (now - response_time)

cases = [
    ('origin-date dominates', (100, 0, 112, 114, 118), 18),
    ('prior cache age dominates', (103, 20, 112, 114, 118), 26),
    ('future date clamped', (130, 0, 112, 114, 118), 6),
    ('age equals freshness lifetime', (100, 0, 110, 110, 120), 20),
    ('resident time', (100, 4, 104, 105, 150), 50),
]
for name, args, expected in cases:
    result = age(*args)
    assert result == expected, (name, result, expected)
    print(f'{name}: {result} seconds')
for args in [(100, -1, 110, 111, 112), (100, 0, 112, 111, 113)]:
    try:
        age(*args)
    except ValueError:
        continue
    raise AssertionError('negative control accepted')
print('PASS: 5 known-answer calculations, 2 invalid-input rejections')
