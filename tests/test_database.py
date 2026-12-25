"""Need the database. Skipped when PostgreSQL or the data is not there."""
import json
from pathlib import Path

import pytest

from complaintiq import db, score
from complaintiq.config import Config
from complaintiq.generate import simulate

TRUTH = Path("data/truth/ground_truth.json")

try:
    db.read("core.settings")
    READY = TRUTH.exists()
except Exception:
    READY = False
pytestmark = pytest.mark.skipif(not READY, reason="run `make data db` first")


def one(sql):
    return db.read(f"({sql}) q").iloc[0, 0]


def test_cleaning_finds_every_planted_fault():
    truth, log = json.loads(TRUTH.read_text()), db.read("core.quality_log").set_index("check_name").rows_found
    assert log["Duplicate complaint rows"] == truth["defects"]["duplicate_rows"]
    assert log["Closed before received"] == truth["defects"]["closed_before_received"]
    assert one("SELECT COUNT(*) FROM core.complaints") == truth["clean_complaints"]


def test_payment_deadline_counted_by_hand():
    # Received Fri 19 Dec 2025. Skipping weekends, 25 and 26 Dec and 1 Jan, day 15 is 14 Jan 2026.
    due = one("SELECT MIN(due_date) FROM core.complaints WHERE clock_type = '15 business days' "
              "AND received_date = DATE '2025-12-19'")
    assert str(due) == "2026-01-14"


def test_each_complaint_is_linked_at_most_once():
    assert one("SELECT COUNT(*) - COUNT(DISTINCT complaint_id) FROM analysis.complaint_refund") == 0


def test_sql_and_python_link_complaints_identically():
    cfg = Config()
    r, c, _ = simulate(cfg)
    _, py = score.weekly_from_memory(cfg, r, c)
    sql = db.read("analysis.refund_weekly", ["week"])
    both = py.merge(sql, on=["week", "band"], how="outer", suffixes=("_py", "_sql"))
    assert (both.refunds_py == both.refunds_sql).all()
    assert (both.complaints_py == both.complaints_sql).all()
