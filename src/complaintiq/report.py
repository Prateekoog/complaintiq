"""Work out every number once, save it, and fill the report templates with it."""
import json
from pathlib import Path

from . import charts, db, fix_check, root_cause

OUT = Path("reports")


def fix_metrics(weekly, dates):
    before, after = fix_check.windows(weekly, dates.limit_restored)
    m = {f"fix_{k}": v for k, v in fix_check.with_interval(before, after).items()}
    knock = fix_check.with_interval(before, after, affected=fix_check.KNOCK_ON)
    m |= {f"knock_{k}": knock[k] for k in ("reduction_pct", "avoided", "avoided_low", "avoided_high")}
    m |= {f"trend_{k}": v for k, v in fix_check.pre_trend(before).items()}
    m["follow_up_weeks"] = after.week.nunique()
    for when, frame in (("before", before), ("after", after)):
        f = frame[frame.band == fix_check.AFFECTED].sum(numeric_only=True)
        weeks = frame.week.nunique()
        m[f"fraud_week_{when}"] = f.fraud_loss / weeks
        m[f"vulnerable_{when}"] = 1000 * f.complaints_vulnerable / f.refunds_vulnerable
        m[f"others_{when}"] = 1000 * (f.complaints - f.complaints_vulnerable) / (f.refunds - f.refunds_vulnerable)
        if when == "after":
            r = root_cause.rate_ratio(f.complaints_vulnerable, f.refunds_vulnerable,
                                      f.complaints - f.complaints_vulnerable, f.refunds - f.refunds_vulnerable)
            m["vulnerable_ratio"], m["vulnerable_low"], m["vulnerable_high"] = r
    extra_fraud = (m["fraud_week_after"] - m["fraud_week_before"]) * m["follow_up_weeks"]
    m["fraud_per_avoided"] = extra_fraud / (m["fix_avoided"] + m["knock_avoided"])
    rows = fix_check.checks(weekly, dates.limit_restored, dates.limit_cut)
    m["checks_table"] = "\n".join(
        f"| {name} | {expect} | {e['reduction_pct']:.0f}% ({e['reduction_pct_low']:.0f}% to {e['reduction_pct_high']:.0f}%) |"
        for name, expect, e in rows)
    return m


def main():
    weekly = db.read("analysis.refund_weekly", ["week"])
    for col in ("refunds", "complaints", "fraud_loss", "refund_value", "refunds_vulnerable", "complaints_vulnerable"):
        weekly[col] = weekly[col].astype(float)
    dates = db.read("analysis.key_dates", ["limit_cut", "limit_restored", "extract_date"]).iloc[0]
    m = (root_cause.where_it_rose() | root_cause.step_at_limit() | root_cause.rivals()
         | root_cause.size_of_problem(weekly, dates) | root_cause.process_change() | fix_metrics(weekly, dates))
    d = db.read("analysis.deadlines").set_index("clock_type")
    m["hidden_late"] = d.late_but_hidden_by_8w["15 business days"]
    m["own_deadline"] = d.pct_within_own_deadline["15 business days"]
    m = {k: v if isinstance(v, str) else float(v) for k, v in m.items()}
    (OUT / "metrics.json").write_text(json.dumps(m, indent=2, ensure_ascii=False))

    score = json.loads((OUT / "method_check.json").read_text())
    bank = score.pop("main_bank")
    values = m | {f"score_{k}": v for k, v in score.items()} | {f"bank_{k}": v for k, v in bank.items()}
    for template in sorted((OUT / "templates").glob("*.md")):
        (OUT / template.name).write_text(template.read_text().format(**values))
    charts.draw_all()
    print("Reports written:", ", ".join(p.name for p in sorted(OUT.glob("*.md"))))


if __name__ == "__main__":
    main()
