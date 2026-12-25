"""Plant real complaints about a known topic into earlier weeks and see who notices.

`practice` uses three topics for debugging. `final` scores the rest once and refuses to run again.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, vstack
from sklearn.decomposition import NMF
from sklearn.feature_extraction.text import TfidfTransformer

from . import themes

RESULT = Path("reports/themes_test.json")
CHECK = r"(?:check|cheque)s?"
TOPICS = {      # written before counting them, see docs/THEMES_PLAN.md
    "Gift cards": r"gift ?cards?",
    "Stolen or altered cheques": rf"(?:stolen|stole|forged|washed|altered|counterfeit)(?: \S+){{0,4}} {CHECK}\b|\b{CHECK}(?: \S+){{0,4}} (?:stolen|forged|washed|altered|counterfeit)",
    "Mobile cheque deposit": rf"mobile deposit\w*|deposit\w*(?: \S+){{0,3}} {CHECK}(?: \S+){{0,4}} (?:phone|mobile|app)",
    "Security codes": r"verification codes?|one time (?:code|password|passcode)s?|two factor|security codes?",
    "Changed phone number": r"(?:new|old|changed?|different|previous)(?: my| the)? (?:cell |mobile )?phone numbers?|sim swap\w*",
    "Rental scams": r"apartments?|landlords?|rentals?",
    "Job scams": r"job offers?|fake jobs?|remote jobs?|employment scams?",
    "Cryptocurrency": r"bitcoins?|crypto\w*",
    "Travel bookings": r"airlines?|flights?|hotels?|airbnb",
    "Subscriptions": r"subscriptions?|free trials?",
    "Deceased customers": r"deceased|passed away|probate",
    "Balance transfers": r"balance transfers?",
    "Welcome bonuses": r"bonus(?:es)?",
    "Cash machine errors": r"atm(?: \S+){0,6} (?:dispens\w*|cash)|dispens\w*(?: \S+){0,6} atm",
    "Wages": r"payroll|direct deposits?",
    "Automatic payments": r"auto ?pay|automatic payments?",
    "Building work": r"contractors?|roof\w*|plumbers?",
    "Older parents": r"(?:my|elderly) (?:elderly )?(?:mother|father|parents?|mom|dad)",
    "Identity documents": r"driver'?s? licen[sc]es?|passports?|social security cards?",
    "Wires": r"wire transfers?|wired",
}
NORMAL, PLANT, POOL = range(0, 12), range(8, 12), range(13, 21)     # week numbers from 5 August 2024
SIZES, DRAWS = (5, 10, 20, 30), 10
NO_WEEK = 10**6
SMALLEST_POOL = 40      # enough for the two smaller sizes
WEEKS_PER_FALSE_ALARM, SHUFFLES = 26, 100
METHODS = ("Rising phrases", "Category labels", "Topic model")


def one_hot(codes, width):
    return csr_matrix((np.ones(len(codes), np.float32), (np.arange(len(codes)), codes)), shape=(len(codes), width))


def qualifying(df):
    pool, keep = df[df.week.isin(POOL)], {}
    for name, rx in TOPICS.items():
        hit = pool[pool.clean.str.contains(rf"\b(?:{rx})\b", regex=True)]
        top = hit.category.value_counts(normalize=True).max() if len(hit) else 1
        keep[name] = {"complaints": len(hit), "largest_category": float(top), "used": bool(len(hit) >= SMALLEST_POOL and top <= 0.5),
                      "normal_week": float(df[df.week.isin(NORMAL)].clean.str.contains(rf"\b(?:{rx})\b").sum() / len(NORMAL))}
    return keep


class Bench:
    """One row per complaint, then one row per pool complaint again with its topic words deleted."""

    def __init__(self, df, names):
        self.n = len(df)
        self.pool, hidden, home = {}, [], []
        for name in names:
            rx = re.compile(rf"\b(?:{TOPICS[name]})\b")
            rows = np.flatnonzero(df.week.isin(POOL) & df.clean.str.contains(rx))
            start = self.n + len(hidden)
            hidden += [rx.sub(" ", t) for t in df.clean.iloc[rows]]
            home += list(rows)
            self.pool[name] = {"easy": rows, "hard": np.arange(start, start + len(rows))}
        vocabulary, seen = themes.phrase_matrix(df.clean)
        words = vstack([seen, vocabulary.transform(hidden)]).tocsr()
        label, names_ = pd.factorize(df.category)
        # Deleted-word copies belong to no week until they are planted.
        self.week = np.concatenate([df.week.to_numpy(), np.full(len(hidden), NO_WEEK)])
        base = np.flatnonzero(self.week < min(PLANT))
        weight = TfidfTransformer(sublinear_tf=True).fit(words[base])
        topics = NMF(40, init="nndsvd", random_state=0, max_iter=300).fit(weight.transform(words[base]))
        home = np.concatenate([np.arange(self.n), np.array(home, int)])
        self.matrix = {"Rising phrases": words, "Category labels": one_hot(label[home], len(names_)),
                       "Topic model": one_hot(topics.transform(weight.transform(words)).argmax(axis=1), 40)}
        self.phrases = vocabulary.get_feature_names_out()

    def chance(self, seed, shuffles=SHUFFLES):
        """Highest score each week when complaints are shuffled between weeks, so nothing is really rising."""
        rng, rows = np.random.default_rng(seed), np.flatnonzero(np.isin(self.week, NORMAL))
        best = {m: [] for m in METHODS}
        for _ in range(shuffles):
            week = np.full(len(self.week), NO_WEEK)
            week[rows] = rng.permutation(self.week[rows])
            for t in PLANT:
                views = [themes.windows(week, t, span) for span in themes.SPANS]
                for m in METHODS:
                    best[m].append([themes.scores(self.matrix[m], *v).max() for v in views])
        return {m: np.array(b) for m, b in best.items()}      # one column per span

    def plant(self, name, version, size, rng, levels):
        """Weeks until each method notices, or None. Also what share of its complaints were planted."""
        chosen = rng.choice(self.pool[name][version], (len(PLANT), size), replace=False)
        week = self.week.copy()
        for t, rows in zip(PLANT, chosen):
            week[rows] = t
        found = {}
        for m in METHODS:
            alarms = ((i + 1, theme) for i, t in enumerate(PLANT) for span, level in zip(themes.SPANS, levels[m])
                      for theme in themes.find_themes(self.matrix[m], *themes.windows(week, t, span), level))
            found[m] = next(((w, np.isin(theme["rows"], chosen).mean()) for w, theme in alarms
                             if np.isin(theme["rows"], chosen).sum() >= 0.5 * (len(theme["rows"]) - theme["expected"])),
                            (None, None))
        return found


def run(names, seed):
    df = themes.load()
    df = df[df.week.isin([*NORMAL, *POOL])].reset_index(drop=True)
    bench = Bench(df, names)
    chance = bench.chance(seed)
    # Two views share the false alarm budget.
    levels = {m: np.quantile(b, 1 - 1 / WEEKS_PER_FALSE_ALARM / len(themes.SPANS), axis=0).tolist() for m, b in chance.items()}
    fresh = {m: float((b >= levels[m]).any(axis=1).mean()) for m, b in bench.chance(seed + 1).items()}
    rng, rows = np.random.default_rng(seed + 2), []
    for name in names:
        for version in ("easy", "hard"):
            for size in (s for s in SIZES if s * len(PLANT) <= len(bench.pool[name][version])):
                for draw in range(DRAWS):
                    for m, (weeks, share) in bench.plant(name, version, size, rng, levels).items():
                        rows.append((name, version, size, draw, m, weeks, share))
        print("done:", name, flush=True)
    return bench, levels, fresh, pd.DataFrame(rows, columns=["topic", "version", "size", "draw", "method", "weeks", "share"])


def gain(results, version, against, draws=2000, seed=0):
    """How many more themes the phrases find. Whole topics are redrawn, because runs on one topic are alike."""
    r = results[results.version == version].assign(found=lambda d: d.weeks.notna())
    t = r.pivot_table(index="topic", columns="method", values="found", aggfunc="mean")
    d = (t["Rising phrases"] - t[against]).to_numpy()
    rng = np.random.default_rng(seed)
    low, high = np.percentile([rng.choice(d, len(d)).mean() for _ in range(draws)], [2.5, 97.5])
    return [float(d.mean()), float(low), float(high)]


def summary(results):
    r = results.assign(found=results.weeks.notna())
    table = r.pivot_table(index=["version", "size"], columns="method", values="found", aggfunc="mean")
    return {v: {str(s): table.loc[(v, s)].to_dict() for s in SIZES if (v, s) in table.index} for v in ("easy", "hard")}


def main(mode):
    if mode == "final" and RESULT.exists():
        sys.exit("The planted test has already been scored. See reports/themes_test.json.")
    topics = qualifying(themes.load())
    print(pd.DataFrame(topics).T.to_string())
    used = [n for n, t in topics.items() if t["used"]]
    if mode == "topics":
        return
    bench, levels, fresh, results = run(used[:3] if mode == "practice" else used[3:], seed=5 if mode == "practice" else 55)
    out = {"topics": topics, "practice": used[:3], "levels": levels, "false_alarm_rate_fresh": fresh,
           "found": summary(results), "gain": {v: {m: gain(results, v, m) for m in METHODS[1:]} for v in ("easy", "hard")},
           "weeks_to_find": results.dropna().groupby(["version", "method"]).weeks.mean().unstack(0).to_dict(),
           "share_planted": results.dropna().groupby(["version", "method"]).share.median().unstack(0).to_dict(),
           "by_topic": {v: g.assign(found=g.weeks.notna()).pivot_table(index="topic", columns="method", values="found").to_dict("index")
                        for v, g in results.groupby("version")}}
    results.to_csv(themes.CLEAN.with_name(f"themes_{mode}.csv"), index=False)
    if mode == "final":
        RESULT.write_text(json.dumps(out, indent=2))
    print(json.dumps({k: v for k, v in out.items() if k != "topics"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
