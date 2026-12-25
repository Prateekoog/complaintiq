"""Three static charts for the reports."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from . import db, fix_check

INK, MUTED, GRID = "#191919", "#666666", "#e3e3e3"
BLUE, ORANGE = "#257de0", "#f47230"
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 11,
    "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.axisbelow": True, "xtick.major.size": 0, "ytick.major.size": 0, "figure.dpi": 150,
})


def _finish(fig, title, subtitle, path, note="Synthetic data. Not real bank customers."):
    fig.text(0.02, 0.965, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 0.905, subtitle, fontsize=10.5, color=MUTED, va="top")
    fig.text(0.02, 0.015, note, fontsize=8.5, color=MUTED)
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def labels(path):
    t = db.read("analysis.increase_by_label")
    t["other"] = t.change - t.change_refund_linked
    t = t.sort_values("change_refund_linked", ascending=False)
    top = t.head(5)[["label", "change_refund_linked", "other"]]
    rest = t.iloc[5:]
    top.loc[len(t)] = [f"{len(rest)} other labels", rest.change_refund_linked.sum(), rest.other.sum()]
    top = top.iloc[::-1].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 5))
    y = top.index.to_numpy()
    for offset, col, color, name in ((0.17, "change_refund_linked", BLUE, "Customer had a recent refund request"),
                                     (-0.17, "other", ORANGE, "No recent refund request")):
        ax.barh(y + offset, top[col], height=0.30, color=color, label=name)
        for yy, v in zip(y + offset, top[col]):
            ax.text(v + 10, yy, f"{v:+,.0f}", va="center", fontsize=9.5)
    ax.set_yticks(y, top.label, color=INK)
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    ax.set_xlabel("Change in complaints, 3 Mar to 5 Oct 2025 against the same dates in 2024")
    ax.legend(frameon=False, loc="lower right", fontsize=10)
    fig.subplots_adjust(left=0.25, right=0.96, top=0.83, bottom=0.17)
    _finish(fig, "One refund problem was spread across five complaint labels",
            "No single label shows it. Linking complaints to refund records does.", path)


def step(path):
    t = db.read("analysis.amount_step")
    fig, ax = plt.subplots(figsize=(9, 5))
    for period, color, name in (("2 Limit lowered", ORANGE, "While the limit was £100"),
                                ("1 Before", BLUE, "Before, when it was £250")):
        s = t[t.period == period]
        ax.plot(s.amount_from + 12.5, s.complaints_per_1000, color=color, lw=2, marker="o", ms=7,
                mec="white", mew=1.5, label=name)
    ax.axvline(100, color=MUTED, lw=1.5, ls=(0, (6, 4)))
    ax.text(97, 74, "£100 limit", color=MUTED, fontsize=10, ha="right")
    ax.set_ylim(0, 80)
    ax.set_xlim(0, 400)
    ax.xaxis.set_major_formatter(lambda v, _: f"£{v:,.0f}")
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_xlabel("Refund amount, in £25 steps")
    ax.set_ylabel("Complaints per 1,000 refunds")
    ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, 0.33), fontsize=10)
    fig.subplots_adjust(left=0.09, right=0.96, top=0.83, bottom=0.17)
    _finish(fig, "Complaints jump at exactly £100, and only while the limit was £100",
            "Refunds just either side of £100 should be very similar. The main known difference is the review rule.", path)


def fix(path):
    w = db.read("analysis.refund_weekly", ["week"])
    k = db.read("analysis.key_dates", ["limit_cut", "limit_restored"]).iloc[0]
    w = w[(w.week >= "2024-09-01") & (w.refunds > 100)]
    w = w.assign(rate=1000 * w.complaints / w.refunds)
    fig, ax = plt.subplots(figsize=(9, 5))
    after = k.limit_restored + pd.Timedelta(weeks=fix_check.SKIP_WEEKS)
    ax.axvspan(k.limit_restored, after, color="#efefef", lw=0)
    ax.text(k.limit_restored + (after - k.limit_restored) / 2, 3, "Skipped", ha="center", fontsize=9, color=MUTED)
    for band, color, name in ((fix_check.AFFECTED, ORANGE, "£100 to £249 (affected)"),
                              (fix_check.COMPARISON, BLUE, "Under £100 (comparison)")):
        s = w[w.band == band]
        ax.plot(s.week, s.rate, color=color, lw=2, label=name, solid_joinstyle="round")
    for d, text in ((k.limit_cut, "Limit lowered"), (k.limit_restored, "Limit restored")):
        ax.axvline(d, color=MUTED, lw=1.5, ls=(0, (6, 4)))
        ax.text(d - pd.Timedelta(days=4), 84, text, ha="right", color=MUTED, fontsize=10)
    ax.set_ylim(0, 90)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 4, 7, 10)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_ylabel("Complaints per 1,000 refunds")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0, 0.88), fontsize=10)
    fig.subplots_adjust(left=0.09, right=0.96, top=0.83, bottom=0.12)
    _finish(fig, "Affected refunds returned to normal after the fix",
            "By week the refund was requested. The comparison group drifted down slightly on its own.", path)


def draw_all():
    labels("reports/figures/labels.png")
    step("reports/figures/step.png")
    fix("reports/figures/fix.png")
