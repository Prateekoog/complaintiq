"""Run the detector week by week on the real complaints, using only what was known at the time."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import themes
from .themes_score import RESULT, one_hot

ALARMS = Path("reports/themes_alarms.json")
REAL = range(13, 30)        # 4 November 2024 to 28 February 2025
SURGE_WEEK = 23             # 13 January 2025, compared with what label counts would have shown
REMEMBER = 4                # weeks before a returning theme counts as new again


def describe(df, matrix, phrases, now, theme, copied):
    """What an analyst needs to decide whether to look: other words, and spread over labels, firms and copied text."""
    rows, lead = theme["rows"], phrases[theme["group"]]
    s = themes.scores(matrix, rows, np.setdiff1d(now, rows)) if len(rows) < len(now) else np.zeros(len(phrases))
    others = [phrases[i] for i in s.argsort()[::-1][:40] if s[i] > 0 and not set(phrases[i].split()) & set(lead.split())]
    part = df.iloc[rows]
    kept = int(matrix[now][:, [theme["group"]]].sum())
    labels, firms = part.category.value_counts(normalize=True), part.company.value_counts(normalize=True)
    return {"lead": lead, "also": others[:6], "score": round(theme["score"], 1), "complaints": len(rows),
            "expected": round(theme["expected"], 1), "labels": int((part.category.value_counts() >= 3).sum()),
            "largest_label": round(float(labels.iloc[0]), 2), "largest_firm": round(float(firms.iloc[0]), 2),
            "copied": round(copied / (copied + kept), 2)}


def run(df, matrix, phrases, levels, copied_week, copied_matrix, weeks=REAL):
    week, out, seen = df.week.to_numpy(), [], {}
    for t in weeks:
        covered, fresh, leads = np.zeros(len(df), bool), set(), set()
        for span, level in zip(themes.SPANS, levels):
            now, before = themes.windows(week, t, span)
            for theme in themes.find_themes(matrix, now, before, level):
                if covered[theme["rows"]].mean() > 0.5:      # the other view already showed these complaints
                    continue
                covered[theme["rows"]] = True
                same_weeks = np.flatnonzero((copied_week > t - span) & (copied_week <= t))
                a = describe(df, matrix, phrases, now, theme, int(copied_matrix[same_weeks][:, [theme["group"]]].sum()))
                stem = {w.rstrip("s") for w in a["lead"].split()}
                old = bool(stem & leads) or any(t - seen.get(w, -99) <= REMEMBER for w in stem)
                leads |= stem
                fresh |= stem | {w.rstrip("s") for w in a["also"]}
                start = themes.FIRST_WEEK + pd.Timedelta(weeks=int(t))
                out.append({"week": str(start.date()), "view": span, "new": not old, **a})
        seen |= dict.fromkeys(fresh, t)
    return out


def main():
    df, copies = themes.load(), themes.load(copies=True)
    vocabulary, matrix = themes.phrase_matrix(df.clean)
    levels = json.loads(RESULT.read_text())["levels"]
    out = run(df, matrix, vocabulary.get_feature_names_out(), levels["Rising phrases"],
              copies.week.to_numpy(), vocabulary.transform(copies.clean).tocsr())
    weeks = [{"week": str((themes.FIRST_WEEK + pd.Timedelta(weeks=t)).date()), "own_words": int((df.week == t).sum()),
              "copied": int((copies.week == t).sum())} for t in range(30)]
    label, names = pd.factorize(df.category)
    by_label = themes.find_themes(one_hot(label, len(names)), *themes.windows(df.week.to_numpy(), SURGE_WEEK, 1),
                                  levels["Category labels"][0], limit=len(names))
    ALARMS.write_text(json.dumps({"weeks": weeks, "alarms": out,
                                  "surge_labels": [names[t["group"]].strip(" /") for t in by_label]}, indent=1))
    t = pd.DataFrame(out)
    t["also"] = t.also.str.join(", ").str.slice(0, 70)
    print(t.to_string(index=False, max_colwidth=70))


if __name__ == "__main__":
    main()
