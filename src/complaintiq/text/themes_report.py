"""Fill the themes report from the saved results and draw its chart. Needs no complaint data."""
import json
from pathlib import Path

from ..charts import BLUE, GRID, INK, MUTED, ORANGE, _finish, plt

R = Path("reports")
OURS, LABELS, TOPICS = "Rising phrases", "Category labels", "Topic model"
JANUARY = "2025-01-13"
STORIES = [("Wages did not arrive", ("direct deposit", "paycheck")), ("Money sent to the wrong person", ("wrong person",)),
           ("Overdraft fees", ("overdraft fees",)), ("Letters about a lawsuit", ("cfpb lawsuit",)),
           ("Savings rate", ("performance savings",))]
LETTERS = 0.8       # share of copied text that marks a template letter
NO_SUBJECT = {"financial emotional", "information", "filing formal", "time assistance"}   # judged by an AI assistant


def chart(found, path):
    sizes = [int(s) for s in found]
    fig, ax = plt.subplots(figsize=(9, 5))
    for method, name, color in ((OURS, "Rising phrases (ours)", BLUE), (TOPICS, "Topic model", ORANGE),
                                (LABELS, "Category labels", MUTED)):
        y = [100 * found[str(s)][method] for s in sizes]
        ax.plot(sizes, y, color=color, lw=2, marker="o", ms=8, mec="white", mew=1.5, clip_on=False)
        ax.text(sizes[-1] + 0.7, y[-1], f"{name}, {y[-1]:.0f}%", va="center", fontsize=10.5, color=INK)
    ax.set_xticks(sizes)
    ax.set_xlim(4, 30)
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_xlabel("Extra complaints planted each week, on a normal week of about 1,300")
    fig.subplots_adjust(left=0.08, right=0.74, top=0.83, bottom=0.17)
    _finish(fig, "Rising phrases catch what labels miss, once a theme is big enough",
            "Share of planted themes found within 4 weeks, when the theme has its own words", path,
            note="Real US complaints from the CFPB, moved into earlier weeks. Larger sizes use fewer topics: 13, 13, 11 and 9.")


def january(alarms):
    by, rows = {a["lead"]: a for a in alarms if a["week"] == JANUARY and a["new"]}, []
    for story, leads in STORIES:
        parts = [by[w] for w in leads]
        copied = sorted({f"{p['copied']:.0%}" for p in parts}, key=lambda s: int(s[:-1]))
        rows.append(f"| {story} | {', '.join(leads)} | {sum(p['complaints'] for p in parts):,} | "
                    f"{sum(p['expected'] for p in parts):.0f} | {' to '.join(copied)} |")
    return by, "\n".join(rows)


def main():
    t, r = (json.loads((R / f"themes_{n}.json").read_text()) for n in ("test", "alarms"))
    easy, hard, new = t["found"]["easy"], t["found"]["hard"], [a for a in r["alarms"] if a["new"]]
    by, january_rows = january(r["alarms"])
    letters = [a for a in new if a["copied"] >= LETTERS]
    empty = [a for a in new if a["lead"] in NO_SUBJECT]
    assert not {a["lead"] for a in letters} & NO_SUBJECT and len(empty) == len(NO_SUBJECT)
    jan, nov = next(w for w in r["weeks"] if w["week"] == JANUARY), new[0]
    values = {
        "normal": round(sum(w["own_words"] for w in r["weeks"][:12]) / 12, -2),
        "easy20": easy["20"][OURS], "easy30": easy["30"][OURS], "labels30": easy["30"][LABELS], "hard30": hard["30"][OURS],
        "topics_scored": len(t["by_topic"]["easy"]),
        "size_rows": "\n".join(f"| {s} | {v[OURS]:.0%} | {v[TOPICS]:.0%} | {v[LABELS]:.0%} |" for s, v in easy.items())
        + f"\n| 30, topic words deleted | {hard['30'][OURS]:.0%} | {hard['30'][TOPICS]:.0%} | {hard['30'][LABELS]:.0%} |",
        "weeks_easy": t["weeks_to_find"]["easy"][OURS], "new": len(new), "jan_new": len(by),
        "surge_labels": len(r["surge_labels"]), "surge_label": r["surge_labels"][0],
        "jan_total": jan["own_words"] + jan["copied"], "jan_copied": jan["copied"] / (jan["own_words"] + jan["copied"]),
        "january_rows": january_rows, "jan_letters": len(by) - sum(len(leads) for _, leads in STORIES),
        "wrong_labels": by["wrong person"]["labels"], "wrong_largest": by["wrong person"]["largest_label"],
        "nov": nov["complaints"], "nov_normal": nov["expected"], "letters": len(letters), "empty": len(empty),
        "subject": len(new) - len(letters) - len(empty), "example": "time assistance",
        "false_rate": t["false_alarm_rate_fresh"][OURS], "false_weeks": 1 / t["false_alarm_rate_fresh"][OURS],
        "tgain": 100 * t["gain"]["easy"][TOPICS][0],
    }
    for name, version in (("gain", "easy"), ("hgain", "hard")):
        values |= dict(zip((name, f"{name}_low", f"{name}_high"), (100 * x for x in t["gain"][version][LABELS])))
    (R / "04_themes.md").write_text((R / "templates/text/04_themes.md").read_text().format(**values))
    chart(easy, R / "figures/themes_found.png")


if __name__ == "__main__":
    main()
