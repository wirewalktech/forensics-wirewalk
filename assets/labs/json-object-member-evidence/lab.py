"""Closed in-memory JSON representation exercise. No file/network input."""
import json
import platform
import hashlib

# These invented sample labels have no security or account semantics.
CASES = (
    ('unique', '{"label":"blue","sample":3}', None),
    ('repeated', '{"label":"blue","label":"green"}', 'label'),
    ('nested', '{"specimen":{"label":"blue","label":"green"}}', 'label'),
    ('same-value', '{"label":"blue","label":"blue"}', 'label'),
    ('escaped-name', r'{"label":"blue","\u006cabel":"green"}', 'label'),
    ('separate-objects', '[{"label":"blue"},{"label":"green"}]', None),
    ('array-values', '{"label":["blue","green"]}', None),
)

class RepeatedName(ValueError):
    pass

def unique_members(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise RepeatedName(key)
        obj[key] = value
    return obj

def main():
    print(f"Python {platform.python_version()}")
    n = 0
    for name, raw, duplicate in CASES:
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        plain = json.loads(raw)
        try:
            checked = json.loads(raw, object_pairs_hook=unique_members)
        except RepeatedName as exc:
            assert duplicate is not None and str(exc) == duplicate, (name, exc)
            result = "duplicate:" + str(exc)
        else:
            assert duplicate is None and checked == plain, name
            result = "unique"
        n += 1
        print(f"{name}: {result}; SHA-256={digest}")
    assert json.loads(CASES[1][1])['label'] == 'green'
    assert json.loads(CASES[2][1])['specimen']['label'] == 'green'
    assert json.loads(CASES[4][1])['label'] == 'green'
    print(f"{n+3} known-answer assertions passed.")

if __name__ == "__main__":
    main()
