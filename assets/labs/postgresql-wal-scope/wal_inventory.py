#!/usr/bin/env python3
"""Fixed synthetic WAL filename-inventory exercise; no file access or PostgreSQL."""
from collections import Counter
import platform
import sys

# Instructor-specified expected filename lists, not a backup_manifest parser.
# 16 MiB segment-size model; branch begins at a segment boundary in this fixture.
A = '000000010000000000000021'
B = '000000010000000000000022'
C = '000000010000000000000023'
D = '000000020000000000000024'
E = '000000020000000000000025'
H = '00000002.history'
REQUIRED = (A, B, C, D, E, H)


def compare(expected, observed):
    """Compare exact logical names, retaining duplicate-name ambiguity."""
    counts = Counter(observed)
    missing = tuple(name for name in expected if counts[name] == 0)
    ambiguous = tuple(name for name in expected if counts[name] > 1)
    extra = tuple(sorted(set(counts) - set(expected)))
    return missing, ambiguous, extra


def main():
    if len(sys.argv) != 1:
        raise SystemExit('This exercise accepts no arguments or external files.')
    rival = '000000010000000000000024'
    partial = E + '.partial'
    cases = (
        ('complete-label-list', REQUIRED, ((), (), ())),
        ('missing-middle', (A, C, D, E, H), ((B,), (), ())),
        ('wrong-timeline', (A, B, C, rival, E, H), ((D,), (), (rival,))),
        ('missing-history', (A, B, C, D, E), ((H,), (), ())),
        ('partial-label', (A, B, C, D, partial, H), ((E,), (), (partial,))),
        ('duplicate-label', REQUIRED + (D,), ((), (D,), ())),
    )
    print(f'Runtime: {platform.python_implementation()} {platform.python_version()}; {platform.system()} {platform.machine()}')
    print('Synthetic model: required 5 segment labels + 1 timeline-history label')
    for label, observed, expected_answer in cases:
        actual = compare(REQUIRED, observed)
        if actual != expected_answer:
            raise RuntimeError(f'{label}: expected {expected_answer!r}, got {actual!r}')
        missing, ambiguous, extra = actual
        fmt = lambda names: ','.join(names) if names else '-'
        result = 'label-set present' if not missing and not ambiguous else 'review required'
        print(f'{label}: {result}; missing={fmt(missing)}; ambiguous={fmt(ambiguous)}; extra={fmt(extra)}')
    print(f'PASS: {len(cases)}/{len(cases)} known-answer cases; no backup, WAL bytes or recoverability tested')


if __name__ == '__main__':
    main()
