# Instruction-integrity worksheet

The fixture checks an application-side output contract on fabricated classroom handouts, not a model's behavior. Save the script and transcript to a new disposable local directory. The program contains every input and known answer as constants, requires only Python standard-library modules, and makes no network or filesystem requests. Read it before running.

```sh
python3 check_instruction_contract.py
python3 check_instruction_contract.py > new-run.txt
diff -u observed-run.txt new-run.txt
```

Use a fresh transcript filename; remove the directory when done. Executed on December 27, 2026, CPython 3.12.16, Linux x86_64. Two author executions produced matching stdout, with 17 known-answer checks (3 accepted for review and 14 withheld). Other runtimes can change the header. No actual language model, prompt attacks, parser, real authorization, product or network behavior was evaluated. The task record and handouts assume already-authenticated application metadata; this program is not an authorization, parser or general output-security library.

SHA-256 of the exact supplied fixture and recorded stdout:
```text
978788751b73d6b770cf2a99df866d6d6ac6c87624cfabd8e4626be0bd1d87e1  check_instruction_contract.py
0d2942fae4b398e7350bcaaa27c8b207d0ae58db8290c8262ae0a9ffc1774876  observed-run.txt
```
