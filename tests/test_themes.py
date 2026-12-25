"""Hand-written examples only. No real complaint text belongs in this repository."""
import re

import numpy as np
import pytest

from complaintiq.text import themes, themes_score

ORDINARY = "the branch was slow and nobody helped"


def found_words(texts, week, t, span=1, level=4.0):
    v, m = themes.phrase_matrix(texts)
    names = v.get_feature_names_out()
    return [(names[x["group"]], len(x["rows"])) for x in themes.find_themes(m, *themes.windows(np.array(week), t, span), level)]


def test_surprise_by_hand():
    # 10 of 100 this week against 40 of 800 before: 10% against 5%, and 50 of 900 overall.
    by_hand = 2 * (10 * np.log(.1 / (50 / 900)) + 90 * np.log(.9 / (850 / 900))
                   + 40 * np.log(.05 / (50 / 900)) + 760 * np.log(.95 / (850 / 900)))
    assert themes.surprise(10, 100, 40, 800) == pytest.approx(np.sqrt(by_hand))
    assert themes.surprise(5, 100, 40, 800) == pytest.approx(0, abs=1e-6)     # same rate, no surprise
    assert themes.surprise(1, 100, 40, 800) < 0                                # a fall is not an alarm


def test_a_big_surge_does_not_hide_a_small_one():
    texts = [ORDINARY] * 800 + [ORDINARY] * 60 + ["wages missing today"] * 80 + ["parcel locker jammed"] * 15
    week = [w for w in range(8) for _ in range(100)] + [8] * 155
    words = " ".join(w for w, _ in found_words(texts, week, 8))
    assert re.search("wages|missing", words) and re.search("parcel|locker|jammed", words)


def test_quiet_weeks_raise_nothing():
    assert found_words([ORDINARY] * 900, [w for w in range(9) for _ in range(100)], 8) == []


def test_a_surge_does_not_become_normal():
    week = np.repeat(np.arange(12), [100] * 9 + [900, 100, 100])
    assert themes.ordinary_weeks(week, 12) == [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11]
    _, before = themes.windows(week, 11, 1)
    assert set(week[before]) == {2, 3, 4, 5, 6, 7, 8, 10}


def test_a_week_is_judged_only_on_what_was_known_then():
    week = np.repeat(np.arange(20), 5)
    now, before = themes.windows(week, 12, 4)
    assert set(week[now]) == {9, 10, 11, 12} and week[before].max() == 8


def test_topic_words_are_really_deleted_in_the_hard_version():
    rx = re.compile(rf"\b(?:{themes_score.TOPICS['Gift cards']})\b")
    assert rx.sub(" ", "they sold me a gift card and two giftcards").split() == "they sold me a and two".split()
