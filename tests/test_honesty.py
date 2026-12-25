"""The analysis must not peek at the answers, and the prose must match the numbers."""
import json
import re
from pathlib import Path

import pytest

BLIND = ["src/complaintiq/db.py", "src/complaintiq/root_cause.py", "src/complaintiq/fix_check.py",
         "src/complaintiq/charts.py", "src/complaintiq/report.py", *map(str, Path("sql").glob("*.sql"))]


@pytest.mark.parametrize("path", BLIND)
def test_analysis_never_reads_the_planted_answers(path):
    text = Path(path).read_text()
    assert not re.search(r"\bconfig\b|data/truth|from_refund|true_process|complained_no_fix", text)


def test_reports_are_fully_filled_in():
    for p in Path("reports").glob("0*.md"):
        assert not re.search(r"\{[a-z_]+", p.read_text()), p


def test_readme_numbers_match_the_results():
    m, readme = json.loads(Path("reports/metrics.json").read_text()), Path("README.md").read_text()
    for expected in (f"{m['linked_share']:.0f}%", f"{m['fix_reduction_pct']:.0f}%", f"{m['fix_avoided']:,.0f}",
                     f"{m['fix_avoided_low']:,.0f} to {m['fix_avoided_high']:,.0f}",
                     f"{m['fix_simple_avoided']:,.0f}", f"{m['recorded_as_refunds']:.0f}%"):
        assert expected in readme, expected


def test_readme_classifier_numbers_match_the_test_scores():
    t, readme = json.loads(Path("reports/classifier_test.json").read_text())["both_months"], Path("README.md").read_text()
    assert f"macro F1 {t['macro_f1']:.2f} against {t['rules_macro_f1']:.2f}" in readme
    assert f"only {t['accepted']:.0%} of complaints" in readme


def test_no_complaint_text_or_downloads_can_be_committed():
    assert "data/" in Path(".gitignore").read_text().split()


def test_readme_theme_numbers_match_the_test_scores():
    found, readme = json.loads(Path("reports/themes_test.json").read_text())["found"]["easy"], Path("README.md").read_text()
    ours, labels = "Rising phrases", "Category labels"
    assert f"found {found['30'][ours]:.0%} at 30 extra complaints a week, against {found['30'][labels]:.0%}" in readme
    assert f"found {found['20'][ours]:.0%} at 20 a week" in readme


def test_reports_never_show_words_from_a_handful_of_people():
    assert min(a["complaints"] for a in json.loads(Path("reports/themes_alarms.json").read_text())["alarms"]) >= 10
