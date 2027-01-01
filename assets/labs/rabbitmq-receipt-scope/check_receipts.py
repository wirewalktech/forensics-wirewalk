"""Closed RabbitMQ receipt model, not AMQP parser or message client."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Evidence:
    publish_confirm: str = "unobserved"
    mandatory_return: bool = False
    consumer_ack: str = "unobserved"
    delivery_channel: str = "epoch-a:7"
    ack_channel: str = "epoch-a:7"
    delivery_tag: int = 3
    ack_tag: int = 3
    multiple: bool = False
    outstanding: bool = True
    durable_effect: str = "unobserved"

def classify(e):
    if e.mandatory_return:
        publication = "unroutable-return-observed+" + e.publish_confirm
    else:
        publication = e.publish_confirm
    same_scope = e.delivery_channel == e.ack_channel and e.outstanding
    # Closed fixture uses positive nonzero tags ONLY; no tag-0 all-outstanding case.
    covered = same_scope and (e.ack_tag == e.delivery_tag or
                              (e.multiple and e.ack_tag > e.delivery_tag))
    if not covered or not 0 < e.delivery_tag <= e.ack_tag:
        delivery = "ack-not-correlated"
    else:
        delivery = e.consumer_ack
    return publication, delivery, e.durable_effect

cases = [
 ("publish-only",Evidence("positive-confirm"),("positive-confirm","unobserved","unobserved")),
 ("return-and-confirm",Evidence("positive-confirm",True),("unroutable-return-observed+positive-confirm","unobserved","unobserved")),
 ("consumer-only",Evidence(consumer_ack="positive-ack"),("unobserved","positive-ack","unobserved")),
 ("separate-effect",Evidence("positive-confirm",consumer_ack="positive-ack",durable_effect="commit-receipt"),("positive-confirm","positive-ack","commit-receipt")),
 ("wrong-epoch",Evidence(consumer_ack="positive-ack",ack_channel="epoch-b:7"),("unobserved","ack-not-correlated","unobserved")),
 ("wrong-single-tag",Evidence(consumer_ack="positive-ack",ack_tag=5),("unobserved","ack-not-correlated","unobserved")),
 ("covered-range",Evidence(consumer_ack="positive-ack",ack_tag=5,multiple=True),("unobserved","positive-ack","unobserved")),
 ("range-below-delivery",Evidence(consumer_ack="positive-ack",ack_tag=2,multiple=True),("unobserved","ack-not-correlated","unobserved")),
 ("already-settled",Evidence(consumer_ack="positive-ack",outstanding=False),("unobserved","ack-not-correlated","unobserved")),
 ("negative-requeue",Evidence(consumer_ack="negative-requeue"),("unobserved","negative-requeue","unobserved")),
 ("effect-without-ack",Evidence(durable_effect="commit-receipt"),("unobserved","unobserved","commit-receipt")),
]
for name, e, expected in cases:
    observed = classify(e)
    if observed != expected:
        raise RuntimeError((name, observed, expected))
    print(f"{name}: {' / '.join(observed)}")
print(f"PASS {len(cases)} known-answer checks")
