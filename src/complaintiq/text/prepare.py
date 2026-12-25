"""Turn raw complaints into a fair training and test set.

Expects columns: received, issue, sub_issue, company, text.
"""
import re
import zlib
from pathlib import Path

import pandas as pd

LABEL_MAP = Path(__file__).with_name("label_map.csv")
PHRASE = 8                  # words
MAX_REPEATED = 0.5          # share of phrases already seen
TRAIN_END, VALID_END = "2024-12-01", "2025-01-01"
# Words too common in bank names to remove from a complaint.
ORDINARY = {"bank", "banks", "national", "association", "financial", "credit", "card", "services", "service",
            "american", "first", "company", "trust", "federal", "union", "holdings", "group", "savings", "money",
            "account", "payment", "payments", "transfer", "america", "united", "states", "corporation", "inc", "llc"}
# Payment brands name a company without using its registered name.
BRANDS = re.compile(r"\b(?:venmo|zelle|cash ?app|pay ?pal|square|coinbase|chime|wise|robinhood|credit karma)\b")


def add_labels(df):
    """Attach our label and drop every category the map excludes."""
    m = pd.read_csv(LABEL_MAP).fillna({"sub_issue": ""})
    m = m[m.status == "use"]
    df = df.assign(sub_issue=df.sub_issue.fillna(""))
    return df.merge(m[["issue", "sub_issue", "label"]], on=["issue", "sub_issue"], how="inner")


def clean_text(text, company=""):
    """Lower-case, hide amounts and redactions, and remove the company's own name."""
    t = re.sub(r"\{?\$\s?[\d,.]+\}?", " moneyamount ", text.lower())
    t = re.sub(r"\bx{2,}\b|\bx{2}/x{2}/\S*", " ", t)
    t = BRANDS.sub(" ", t)
    name = re.findall(r"[a-z]{3,}", company.lower())
    t = t.replace(" ".join(name[:2]), " ") if len(name) > 1 else t      # "harbor federal" goes as a pair
    for word in name:
        if word not in ORDINARY:
            t = re.sub(rf"\b{word}\b", " ", t)
    return re.sub(r"[^a-z' ]+", " ", t).replace("  ", " ").strip()


def drop_copies(df):
    """Keep the earliest version of copied text, so it cannot sit in both training and test."""
    seen, keep = set(), []
    df = df.sort_values("received", kind="stable")
    for text in df.clean:
        words = text.split()
        phrases = {zlib.crc32(" ".join(words[i:i + PHRASE]).encode())
                   for i in range(max(1, len(words) - PHRASE + 1))}
        keep.append(len(phrases & seen) / len(phrases) <= MAX_REPEATED)
        seen |= phrases
    return df[keep]


def split_by_date(df):
    d = pd.to_datetime(df.received)
    return (df[d < TRAIN_END], df[(d >= TRAIN_END) & (d < VALID_END)], df[d >= VALID_END])


def prepare(df, min_words=10):
    df = add_labels(df)
    df["clean"] = [clean_text(t, c) for t, c in zip(df.text, df.company.fillna(""))]
    df = df[df.clean.str.split().str.len() >= min_words]
    return split_by_date(drop_copies(df))


def main():
    from .load import OUT
    parts = prepare(pd.read_csv(OUT, dtype=str))
    for name, part in zip(("train", "valid", "test"), parts):
        part[["complaint_id", "received", "company", "issue", "sub_issue", "label", "clean"]].to_csv(
            OUT.with_name(f"{name}.csv.gz"), index=False)
    print(pd.DataFrame({n: p.label.value_counts() for n, p in zip(("train", "valid", "test"), parts)}).to_string())
    print({n: len(p) for n, p in zip(("train", "valid", "test"), parts)})


if __name__ == "__main__":
    main()
