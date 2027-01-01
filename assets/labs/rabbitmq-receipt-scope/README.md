# Rabbitmq Receipt Scope teaching exercise

Synthetic normalized message, confirmation and acknowledgement rows. This is not an executable broker, AMQP frame parser or state machine. The channel label includes the connection epoch; the toy is scoped to nonzero tags and previously established outstanding membership. The separately stipulated commit receipt is never inferred from a broker event.

Executed locally with CPython 3.12.16. Save the four files into a disposable local directory. Inspect the script, then run:

```sh
sha256sum --check SHA256SUMS
python3 check_receipts.py
```

Compare stdout against observed-run.txt. It was captured from an actual invocation and repeated with identical output. It is not a performance measure, native service result, or a determination about any real evidence. The script has no input, external service, system writes, credentials, external dependencies or network operations. Remove the directory after training. Manifest checks the three listed files, not authenticity or source provenance.
