# HTTP cache evidence: distinguish response age, variant selection and conditional validation — closed synthetic exercise

Companion canonical article: https://forensics.wirewalk.com/writing/http-cache-age-vary-validation-evidence/
Fixture version: 1.0 (2027-01-01). CPython 3.12.16. No inputs, device paths or network access. The script is limited to the fixed invented observations in its source; inspect it before executing in a disposable directory.

Run `python3 review.py` and compare stdout byte for byte with `results.txt`. 5 integer-second age calculations plus 2 invalid-input rejections; no cache or HTTP implementation. The author's two local runs and the managing editor's independent repeat produced the recorded output. A matching result is narrow fixture evidence, not validation of a native system or claim of field performance.

SHA-256:
- review.py: abb639f68ede2cb48649fb2c08650038475ef32d291aefcc01ebad58e8ea0eb0
- results.txt: 8dfb2a9dd6ae66e213fd5b74f5a22bfe052efdf556cec732731f1c1648821560

Read the companion article for specific assumptions, negative controls, provenance and limitations. No live systems or real evidence are needed.
