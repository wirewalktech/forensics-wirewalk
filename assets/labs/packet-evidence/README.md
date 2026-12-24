# Synthetic packet evidence exercise

Wirewalk Forensics Editorial, 2026-12-24.

The script writes two deterministic capture-shaped files (classic PCAP 2.4 and a limited single-section PCAPNG 1.0) and a JSON record inventory. Data consists of artificial Ethernet-format frames with locally administered addresses and inert marker bytes. The timestamps are constants, not observations of actual traffic. No network capture, interface enumeration, packet transmission, name resolution, credentials, or elevated privileges are involved.

Read and download `packet_fixture.py` and `test_packet_fixture.py` to a new directory. Use a local Python 3.12 interpreter without client or production data:

```sh
python3 --version
python3 packet_fixture.py lab-output
python3 -m unittest -v test_packet_fixture.py
python3 packet_fixture.py second-output
```

The named output directories must not already exist. The script refuses to overwrite. It accepts no source capture path. Keep the generated output distinct from the scripts.

Expected outputs (verified December 24, 2026 with CPython 3.12.16 on Linux x86_64):

- `synthetic.pcap`: 260 bytes, SHA-256 `4bddf5582aaf46f7fb80cb0a705c0d1d4951553da821bfa6c6f1ae955bbf8223`
- `synthetic.pcapng`: 408 bytes, SHA-256 `e559dbd2250e5de4129aace4b4b456dede7ca65a7eae7556c570a883d541ac16`
- `report.json`: exact observed reference in `observed-report.json`.
- Eight unit tests pass, including intentionally corrupted in-memory fixture records.
- Second clean run produced byte-identical capture files, report and terminal output.
- Existing output directory was refused with FileExistsError; capture hashes remained unchanged.

The parser intentionally recognizes only the teaching subset generated in this source. It is **not** a production-safe general-purpose reader, packet dissector, capture validation product, or evidence collection tool. Unsupported formats/options, arbitrary malformed files, compression, multiple sections, non-decimal timestamps and most packet variants are outside scope. No Wireshark/TShark execution or compatibility test was performed. Use maintained tools in an isolated, authorized analysis environment for independent validation of any real capture.

Reference: IETF Internet-Drafts [PCAP-09](https://datatracker.ietf.org/doc/html/draft-ietf-opsawg-pcap-09) and [PCAPNG-06](https://datatracker.ietf.org/doc/draft-ietf-opsawg-pcapng/06/). These drafts are work in progress, not final standards.
