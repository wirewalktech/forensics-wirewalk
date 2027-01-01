"""Exact classroom arithmetic for alert workload; no model, dataset or external input."""
from fractions import Fraction as F

def summarize(n, prevalence, tpr, fpr):
    if type(n) is not int or n <= 0 or any(not 0 <= v <= 1 for v in (prevalence,tpr,fpr)):
        raise ValueError("outside classroom domain")
    positives, negatives = n*prevalence, n*(1-prevalence)
    tp, fp = positives*tpr, negatives*fpr
    fn, tn = positives-tp, negatives-fp
    return tp, fp, fn, tn, (tp/(tp+fp) if tp+fp else None)

def rejected(n,p,t,f):
    try: summarize(n,p,t,f)
    except ValueError: return True
    return False

def main():
    high = summarize(10000,F(1,10),F(9,10),F(1,100))
    low = summarize(10000,F(1,1000),F(9,10),F(1,100))
    none = summarize(10000,F(1,10),F(0),F(0))
    allpos = summarize(10000,F(1),F(1),F(1))
    allneg = summarize(10000,F(0),F(1),F(1))
    cases = [
        ('high true positives', high[0],900),
        ('high false positives', high[1],90),
        ('high precision', high[4],F(10,11)),
        ('low true positives',low[0],9),
        ('low false positives',low[1],F(999,10)),
        ('low precision',low[4],F(10,121)),
        ('low expected queue',low[0]+low[1],F(1089,10)),
        ('high conservation',sum(high[:4]),10000),
        ('low conservation',sum(low[:4]),10000),
        ('undefined precision with no alerts',none[4],None),
        ('all positives expected precision',allpos[4],F(1)),
        ('all negatives expected precision',allneg[4],F(0)),
        ('negative prevalence refused',rejected(10,F(-1,2),F(1),F(1)),True),
        ('out-of-range rate refused',rejected(10,F(1,2),F(1),F(2)),True),
        ('zero population refused',rejected(0,F(1,2),F(1),F(1)),True),
    ]
    for label, actual, expected in cases:
        assert actual == expected,(label,actual,expected)
        print(f'{label}: {actual}')
    print(f'PASS {len(cases)} known-answer checks (hypothetical expectations, no model)')
if __name__=='__main__': main()
