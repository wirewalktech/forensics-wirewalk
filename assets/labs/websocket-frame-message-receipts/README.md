# WebSocket normalized frame receipts

This closed, inert worksheet uses already-decoded data and control-frame labels and lengths. It does not implement any networking, WebSocket byte parser, compression, masking, connection, traffic capture or receiver. All rows are invented; the sequence is a classroom receipt sequence, not a WebSocket wire counter. Close and unsupported structures are explicitly deferred.

Save the four companion files in a new disposable local teaching directory. Inspect the entire small script, then verify the listed hashes and reproduce the output. Python standard library, CPython 3.12.16 tested.

```sh
sha256sum --check SHA256SUMS
python3 lab.py
```

The captured stdout is in observations.txt. No input is accepted; the program uses fixed generated objects only, changes no system setting, uses no real evidence and requires no cleanup outside this teaching directory. Do not repurpose it as a production forensic parser or security control.
