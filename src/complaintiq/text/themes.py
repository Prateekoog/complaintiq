"""Find what customers have started writing about, even when no label shows it.

Take the word that rose most, set aside every complaint that uses it, then look again.
"""
import re

import numpy as np
import pandas as pd
from scipy.special import xlogy
from sklearn.feature_extraction.text import CountVectorizer

from .load import OUT
from .prepare import clean_text, drop_copies

CLEAN = OUT.with_name("themes.csv.gz")
BASE_WEEKS = 8
SPANS = (1, 4)      # look at this week alone, and at the last 4 weeks together for themes that build slowly
SURGE = 1.5         # a week this many times larger than usual is not a normal week
MIN_COUNT = 10      # smaller groups are ignored, and never shown in a report
FIRST_WEEK = pd.Timestamp("2024-08-05")
# Month and day names rise every month for no useful reason.
CALENDAR = re.compile(r"\b(?:(?:jan|febr)uary|march|april|may|june|july|august|september|october|november|december"
                      r"|jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec|(?:mon|tues|wednes|thurs|fri|satur|sun)days?"
                      r"|moneyamount|xx+)\b")
SMALL_WORDS = """a about after again all also am an and any are as at be because been before being both but by can could
did do does each even for from further get got had has have he her here him his how i if in into is it its just me more
most my myself no nor not now of off on once only or other our out over own s same she should so some such t than that
the their them then there these they this those through to too under until up us very was we were what when where which
while who whom why will with would you your""".split()


def surprise(now, week_total, before, base_total):
    """How surprising is the rise? Square root of the likelihood ratio, negative for a fall."""
    now, before = np.asarray(now, float), np.asarray(before, float)
    p1, p0 = now / week_total, before / base_total
    p = (now + before) / (week_total + base_total)
    g = 2 * (xlogy(now, p1) + xlogy(week_total - now, 1 - p1) + xlogy(before, p0) + xlogy(base_total - before, 1 - p0)
             - xlogy(now + before, p) - xlogy(week_total + base_total - now - before, 1 - p))
    return np.sign(p1 - p0) * np.sqrt(np.maximum(g, 0))


def _count(matrix, rows):
    return np.asarray(matrix[rows].sum(axis=0)).ravel()


def scores(matrix, now, before):
    x = _count(matrix, now)
    s = surprise(x, len(now), _count(matrix, before), len(before))
    return np.where(x >= MIN_COUNT, s, 0)


def find_themes(matrix, now, before, level, limit=15):
    """`matrix` has a row per complaint and a column per group: a phrase, a label or a topic.

    `now` and `before` are row numbers. Returns the groups that rose more than chance allows.
    """
    themes = []
    while len(themes) < limit and len(now) and len(before):
        s = scores(matrix, now, before)
        best = int(s.argmax())
        if s[best] < level:
            break
        inside = np.zeros(matrix.shape[0], bool)
        inside[matrix[:, [best]].nonzero()[0]] = True
        expected = inside[before].sum() * len(now) / len(before)
        themes.append({"group": best, "score": float(s[best]), "rows": now[inside[now]], "expected": float(expected)})
        now, before = now[~inside[now]], before[~inside[before]]
    return themes


def ordinary_weeks(week, before):
    """Weeks earlier than `before`, leaving out surges.

    If a surge counts as normal, everyday words look like they are rising once it ends.
    """
    ordinary, size = [], []
    for w in range(before):
        n = int((week == w).sum())
        if not size or n <= SURGE * np.median(size[-BASE_WEEKS:]):
            ordinary.append(w)
            size.append(n)
    return ordinary


def windows(week, t, span):
    """Row numbers for the last `span` weeks up to t, and for the 8 ordinary weeks before those."""
    start = t - span + 1
    base = ordinary_weeks(week, start)[-BASE_WEEKS:]
    return np.flatnonzero((week >= start) & (week <= t)), np.flatnonzero(np.isin(week, base))


def phrase_matrix(texts):
    """1 where a complaint uses a word or pair of words. Repeats inside a complaint do not count.

    Phrases in fewer than MIN_COUNT complaints overall can never reach MIN_COUNT in one week,
    so dropping them here uses no knowledge of the future.
    """
    v = CountVectorizer(ngram_range=(1, 2), min_df=MIN_COUNT, binary=True, stop_words=SMALL_WORDS,
                        token_pattern=r"[a-z']{2,}", dtype=np.float32)
    return v, v.fit_transform(texts).tocsr()


def load(copies=False):
    """Complaints with copied text removed, or only the copies."""
    df = pd.read_csv(CLEAN, dtype={"complaint_id": str}, keep_default_na=False)
    df = df[df.copied == copies].reset_index(drop=True)
    df["week"] = (pd.to_datetime(df.received) - FIRST_WEEK).dt.days // 7
    return df


def main():
    df = pd.read_csv(OUT, dtype=str).fillna({"sub_issue": "", "company": ""})
    df = df[df.received >= str(FIRST_WEEK.date())]
    df["clean"] = [CALENDAR.sub(" ", clean_text(t, c)) for t, c in zip(df.text, df.company)]
    df = df[df.clean.str.split().str.len() >= 10]
    df = df.sort_values("received", kind="stable")
    df["copied"] = ~df.index.isin(drop_copies(df).index)
    df["category"] = df.issue + " / " + df.sub_issue
    df[["complaint_id", "received", "product", "category", "company", "copied", "clean"]].to_csv(CLEAN, index=False)
    week = (pd.to_datetime(df.received) - FIRST_WEEK).dt.days // 7
    print(pd.crosstab(week, df.copied).to_string())


if __name__ == "__main__":
    main()
