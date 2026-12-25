"""The no-machine-learning baseline. Written before reading any complaint.

Rules are tried in order and the first match wins, so specific ones come first.
"""
import re

RULES = [
    ("Financial difficulties", r"hardship|lost my job|can(?:no|')t afford|payment plan|unemploy|behind on"),
    ("Fraud and scams", r"scam|identity theft|stolen identity|impersonat|without my (?:consent|knowledge)|fraudster"),
    ("Lending decisions", r"application was denied|denied (?:my|the|for) (?:application|credit)|credit limit|declined my application"),
    ("Disputed transactions", r"dispute|unauthori[sz]ed|did not authori[sz]e|charged twice|deducted twice|duplicate charge|chargeback|merchant"),
    ("Price, fees and charges", r"\bfees?\b|overdraft|interest (?:rate|charge)|late charge"),
    ("Access and account blocks", r"closed my account|account (?:was|is|has been) (?:closed|locked|frozen|restricted)|close my account|open an account"),
    ("Digital access", r"log ?in|password|locked out|mobile app|online banking|verification code"),
    ("Information provided", r"bonus|promotion|advertis|misleading|not told|disclos"),
    ("Delays", r"still waiting|on hold|delay|weeks later|has not arrived|not received|pending"),
    ("Errors or instructions missed", r"mistake|\berror|wrong amount|incorrect(?:ly)?|did not process|misapplied"),
    ("General administration", r"customer service|rude|hung up|no one (?:will|can|would) help"),
]
RULES = [(label, re.compile(pattern)) for label, pattern in RULES]


def predict(texts, fallback):
    """Label each text. `fallback` is the largest training label, used when no rule matches."""
    return [next((label for label, rx in RULES if rx.search(t)), fallback) for t in texts]
