import pandas as pd
import pytest

from complaintiq import fix_check as f


def weekly(affected, comparison, start, weeks=8, n=1000):
    rows = []
    for w in pd.date_range(start, periods=weeks, freq="W-MON"):
        rows += [(w, f.AFFECTED, n, affected), (w, f.COMPARISON, n, comparison)]
    return pd.DataFrame(rows, columns=["week", "band", "refunds", "complaints"])


def test_worked_example_by_hand():
    # Comparison falls 20 -> 16, so 60 should fall to 48. We saw 15.
    e = f.estimate(weekly(60, 20, "2025-01-06"), weekly(15, 16, "2025-06-02"))
    assert e["expected_per_1000"] == pytest.approx(48)
    assert e["reduction_pct"] == pytest.approx(68.75)
    assert e["avoided"] == pytest.approx((48 - 15) * 8)
    assert e["simple_avoided"] == pytest.approx((60 - 15) * 8)


def test_no_effect_when_both_groups_fall_together():
    e = f.estimate(weekly(60, 20, "2025-01-06"), weekly(48, 16, "2025-06-02"))
    assert e["reduction_pct"] == pytest.approx(0)
    assert e["simple_reduction_pct"] == pytest.approx(20)   # the trap


def test_windows_skip_the_backlog_weeks():
    w = weekly(10, 10, "2025-01-06", weeks=52)
    before, after = f.windows(w, "2025-07-07", baseline=16, skip=6)
    assert before.week.nunique() == 16 and before.week.max() < pd.Timestamp("2025-07-07")
    assert after.week.min() == pd.Timestamp("2025-08-18")
