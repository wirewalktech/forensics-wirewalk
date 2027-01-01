# FreeBSD GEOM evidence: invented provider coverage exercise

These eight fixed records are invented classroom data, not FreeBSD tool output,
disk metadata or case evidence. The standard-library Python program only reads
its own constants; it accepts no paths, opens no devices and does not mount,
repair, modify or reconstruct storage.

Run `python3 review.py` in this directory with Python 3.10 or newer. Compare
its complete text output against `observations.txt`; `sha256sum -c SHA256SUMS`
checks the distributed source, README and transcript bytes (not publisher trust).

Expected outcomes were specified separately in the program. A length-consistent
record means the copy length agrees with the declared fictional partition range.
It is **not** evidence of correct bytes, a real partition, complete acquisition
or actual FreeBSD semantics. Invalid, short, oversized, wrong-parent and
out-of-range cases are deliberately present.

See the article for the observed Python execution version and scope. No FreeBSD VM or native GEOM utility ran.
