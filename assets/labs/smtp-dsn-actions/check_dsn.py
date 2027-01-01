#!/usr/bin/env python3
"""Parse three fixed, wholly synthetic DSN recipient blocks; no mail/network/input."""
from email import policy
from email.parser import BytesParser

SPECIMEN = b"""From: notifier@example.invalid\r
To: sender@example.invalid\r
Subject: Synthetic delivery report\r
MIME-Version: 1.0\r
Content-Type: multipart/report; report-type=delivery-status; boundary=sample\r
\r
--sample\r
Content-Type: text/plain\r
\r
Fictional classroom report.\r
--sample\r
Content-Type: message/delivery-status\r
\r
Reporting-MTA: dns; relay.example.invalid\r
Original-Envelope-Id: specimen-01\r
\r
Final-Recipient: rfc822; alpha@example.invalid\r
Action: delayed\r
Status: 4.0.0\r
\r
Final-Recipient: rfc822; beta@example.invalid\r
Action: failed\r
Status: 4.0.0\r
\r
Original-Recipient: rfc822; gamma@example.invalid\r
Final-Recipient: rfc822; alias@example.invalid\r
Action: delivered\r
Status: 2.0.0\r
\r
--sample--\r
"""

def main():
    message=BytesParser(policy=policy.default).parsebytes(SPECIMEN)
    dsn=next(p for p in message.walk() if p.get_content_type()=="message/delivery-status")
    blocks=dsn.get_payload()
    checks=[
        ("outer media type", message.get_content_type(),"multipart/report"),
        ("report type", message.get_param("report-type"),"delivery-status"),
        ("machine-readable block count",len(blocks),4),
        ("reporting MTA",str(blocks[0]["Reporting-MTA"]),"dns; relay.example.invalid"),
        ("envelope ID",str(blocks[0]["Original-Envelope-Id"]),"specimen-01"),
        ("recipient count",len(blocks[1:]),3),
        ("status classes",tuple(str(b["Status"])[0] for b in blocks[1:]),("4","4","2")),
        ("actions",tuple(str(b["Action"]) for b in blocks[1:]),("delayed","failed","delivered")),
        ("same status, different action",str(blocks[1]["Status"])==str(blocks[2]["Status"]) and str(blocks[1]["Action"])!=str(blocks[2]["Action"]),True),
        ("absent optional field",blocks[1]["Original-Recipient"],None),
        ("final-recipient differs",str(blocks[3]["Original-Recipient"])!=str(blocks[3]["Final-Recipient"]),True),
    ]
    for label,actual,expected in checks:
        assert actual==expected,(label,actual,expected)
        print(f"{label}: {actual}")
    print(f"PASS {len(checks)} known-answer checks")

if __name__=="__main__":
    main()
