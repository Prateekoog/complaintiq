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
