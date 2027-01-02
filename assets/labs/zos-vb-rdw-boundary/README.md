# z/OS variable-block records: preserve RDW and BDW boundaries across evidence exports — classroom companion

In-memory generated ordinary RDW/BDW structures and tiny byte strings compare descriptor-inclusive representations with the same ordered payloads. The parser is narrow, rejects unsupported variants, and makes no claim about native z/OS access-method completeness.

Requires Python 3; executed using CPython 3.12.16 locally. No external dependencies, real evidence, native vendor system, credentials, production devices, network or privileged operation. The script accepts no external input. Run it only in a disposable local educational directory.

```sh
sha256sum -c SHA256SUMS
python3 lab.py
```

Compare the program's output against observations.txt. These are known-answer checks for a narrow synthetic classroom model, not an empirical benchmark or a general-purpose evidence parser. The article explains the documented source applicability and limitations. The companion creates no persistent artifacts; remove only the downloaded disposable copy when finished.
