"""Did the fix work? Compare affected refunds with unaffected ones.

Affected:    refunds of £100 to £249. The limit change moved these in and out of review.
Comparison:  refunds under £100 that were approved automatically. Same bank, same weeks, and
             they never entered the review queue. The 2% pulled for a random spot check are
             excluded: they shared the queue, so the fix helped them too.
Left out:    £250 and over. Always reviewed, but they shared the clogged queue, so they are
             not a clean comparison. They are reported separately as a knock-on benefit.

The plan below was written before looking at any result (decision D13):
the backlog must drain first, so six weeks are skipped and a step change is expected.
"""
import numpy as np
import pandas as pd

AFFECTED, COMPARISON, KNOCK_ON = "£100 to £249", "Under £100, automatic", "£250 and over"
BASELINE_WEEKS, SKIP_WEEKS, BLOCK = 16, 6, 2


def windows(weekly, fix_date, baseline=BASELINE_WEEKS, skip=SKIP_WEEKS, follow_up=None):
    """Split the weekly table into the weeks just before the fix and the weeks after it settled."""
    fix = pd.Timestamp(fix_date)
    full = weekly.groupby("week")["refunds"].sum()
    last = full.index.max() if full.iloc[-1] > 0.6 * full.iloc[-5:-1].mean() else full.index[-2]
    start = fix + pd.Timedelta(weeks=skip)
    if follow_up:
        last = min(last, start + pd.Timedelta(weeks=follow_up - 1))
    before = weekly[(weekly.week >= fix - pd.Timedelta(weeks=baseline)) & (weekly.week < fix)]
    after = weekly[(weekly.week >= start) & (weekly.week <= last)]
    return before, after


def _rate(frame, band):
    f = frame[frame.band == band]
    return f.complaints.sum() / f.refunds.sum()


def estimate(before, after, affected=AFFECTED, comparison=COMPARISON):
    """Difference-in-differences on rates, using ratios because the drift is proportional."""
    a0, a1 = _rate(before, affected), _rate(after, affected)
    c0, c1 = _rate(before, comparison), _rate(after, comparison)
    expected = a0 * c1 / c0                      # what we would have seen without the fix
    n = after.loc[after.band == affected, "refunds"].sum()
    return {
        "before_per_1000": 1000 * a0, "after_per_1000": 1000 * a1,
        "comparison_before": 1000 * c0, "comparison_after": 1000 * c1,
        "expected_per_1000": 1000 * expected,
        "reduction_pct": 100 * (1 - a1 / expected),
        "avoided": (expected - a1) * n,
        "simple_reduction_pct": 100 * (1 - a1 / a0),
        "simple_avoided": (a0 - a1) * n,
    }


def _resample(frame, rng):
    """Redraw whole two-week blocks, keeping both bands of a week together."""
    weeks = np.sort(frame.week.unique())
    starts = rng.integers(0, len(weeks) - BLOCK + 1, int(np.ceil(len(weeks) / BLOCK)))
    chosen = np.concatenate([weeks[s: s + BLOCK] for s in starts])[: len(weeks)]
    count = pd.Series(chosen).value_counts()
    f = frame[frame.week.isin(count.index)].copy()
    k = f.week.map(count)
    f["refunds"], f["complaints"] = f.refunds * k, f.complaints * k
    return f


def with_interval(before, after, draws=1000, seed=0, **bands):
    rng = np.random.default_rng(seed)
    point = estimate(before, after, **bands)
    boot = [estimate(_resample(before, rng), _resample(after, rng), **bands) for _ in range(draws)]
    for key in ("reduction_pct", "avoided"):
        point[f"{key}_low"], point[f"{key}_high"] = np.percentile([b[key] for b in boot], [2.5, 97.5])
    return point


def checks(weekly, fix_date, limit_cut):
    """Four attempts to break the result."""
    rows = []
    # 1. Pretend the fix happened when nothing did.
    fake = pd.Timestamp(limit_cut) - pd.Timedelta(weeks=26)
    calm = weekly[weekly.week < pd.Timestamp(limit_cut)]
    b, a = windows(calm, fake)
    rows.append(("Fake fix date, six months before the problem", "About 0%", with_interval(b, a)))
    # 2. Different, equally reasonable, analysis choices.
    for base, skip in [(12, 6), (20, 6), (16, 4), (16, 10)]:
        b, a = windows(weekly, fix_date, base, skip)
        rows.append((f"{base} baseline weeks, {skip} skipped", "Similar to main result", with_interval(b, a)))
    return rows


def pre_trend(before):
    """Weekly drift in affected / comparison before the fix. Near zero supports the comparison."""
    p = before.pivot(index="week", columns="band", values=["complaints", "refunds"])
    ratio = np.log((p["complaints"][AFFECTED] / p["refunds"][AFFECTED])
                   / (p["complaints"][COMPARISON] / p["refunds"][COMPARISON]))
    x = np.arange(len(ratio)) - (len(ratio) - 1) / 2
    slope = (x * ratio).sum() / (x ** 2).sum()
    resid = ratio - ratio.mean() - slope * x
    se = np.sqrt((resid ** 2).sum() / (len(x) - 2) / (x ** 2).sum())
    return {"slope_pct_per_week": 100 * slope, "low": 100 * (slope - 2.14 * se), "high": 100 * (slope + 2.14 * se)}
