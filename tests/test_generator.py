from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from complaintiq import generate
from complaintiq.config import Config


@pytest.fixture(scope="module")
def bank():
    return generate.simulate(Config())


def test_same_seed_gives_the_same_bank():
    small = replace(Config(), refunds_per_day=20, background_per_day=20)
    a, b = generate.simulate(small), generate.simulate(small)
    pd.testing.assert_frame_equal(a[0], b[0])
    pd.testing.assert_frame_equal(a[1], b[1])


def test_review_rule_is_followed(bank):
    r, cfg = bank[0], Config()
    low = r.requested.between(pd.Timestamp(cfg.limit_cut), pd.Timestamp(cfg.limit_restored) - pd.Timedelta(days=1))
    assert r[low & (r.amount >= 100)].manual.all()
    assert not r[(r.requested < pd.Timestamp(cfg.limit_cut)) & r.amount.between(100, 249.99)].manual.any()
    assert r[r.amount >= 250].manual.all()


def test_queue_is_first_in_first_out():
    cfg = Config()
    days = np.repeat(np.arange(np.datetime64("2024-01-01"), np.datetime64("2024-04-01")), 400)
    finish, arrive = generate.review_queue(cfg, days, np.ones(len(days), dtype=bool))
    assert (finish >= arrive).all()
    assert (np.diff(finish) >= 0).all()


def test_replayed_history_only_differs_after_the_fix(bank):
    r = bank[0]
    earlier = r[r.requested < pd.Timestamp(Config().limit_restored) - pd.Timedelta(days=60)]
    assert (earlier.complained == earlier.complained_no_fix).all()
    assert r.complained_no_fix.sum() > r.complained.sum()
