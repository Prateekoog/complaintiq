"""Mark our own homework. This is the only analysis file allowed to read the hidden truth.

For each simulated bank we know how many complaints the fix prevented, because the
generator replays the same customers without the fix. We then ask how close each method got.
"""
import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from . import fix_check
from .config import Config
from .generate import simulate

LINK_DAYS = 45


def weekly_from_memory(cfg, r, c):
    """The same linking rule as sql/06_root_cause.sql, in pandas, so many banks can be tested quickly."""
    r = r.reset_index(names="refund_row")
    left = c[["received", "customer_id"]].sort_values("received")
    right = r[["requested", "customer_id", "refund_row"]].sort_values(["requested", "refund_row"])
    left["received"], right["requested"] = (left["received"].astype("datetime64[ns]"),
                                            right["requested"].astype("datetime64[ns]"))
    linked = pd.merge_asof(left, right, left_on="received", right_on="requested", by="customer_id",
                           tolerance=pd.Timedelta(days=LINK_DAYS))["refund_row"].dropna().unique()
    r["linked"] = r["refund_row"].isin(linked)
    r = r[r["requested"] <= pd.Timestamp(cfg.extract) - pd.Timedelta(days=LINK_DAYS)]
    r["band"] = np.select(
        [(r.amount < 100) & ~r.manual, r.amount < 100, r.amount < 250],
        [fix_check.COMPARISON, "Under £100, spot-checked", fix_check.AFFECTED], fix_check.KNOCK_ON)
    r["week"] = r["requested"].dt.to_period("W-SUN").dt.start_time
    return r, r.groupby(["week", "band"], as_index=False).agg(refunds=("linked", "size"), complaints=("linked", "sum"))


def true_effect(r, after):
    f = r[(r.band == fix_check.AFFECTED) & r.week.isin(after.week.unique())]
    return {"avoided": int(f.complained_no_fix.sum() - f.complained.sum()),
            "reduction_pct": 100 * (1 - f.complained.sum() / f.complained_no_fix.sum())}


def one_bank(seed, draws=400, **changes):
    cfg = replace(Config(), seed=seed, **changes)
    r, c, _ = simulate(cfg)
    r, weekly = weekly_from_memory(cfg, r, c)
    before, after = fix_check.windows(weekly, cfg.limit_restored)
    est, truth = fix_check.with_interval(before, after, draws=draws, seed=seed), true_effect(r, after)
    return {"seed": seed, "true_avoided": truth["avoided"], "true_pct": truth["reduction_pct"],
            "did_avoided": est["avoided"], "did_pct": est["reduction_pct"],
            "simple_avoided": est["simple_avoided"], "simple_pct": est["simple_reduction_pct"],
            "low": est["avoided_low"], "high": est["avoided_high"],
            "covered": est["avoided_low"] <= truth["avoided"] <= est["avoided_high"],
            "excludes_zero": est["avoided_low"] > 0}


def main(n=40):
    # Seeds 1 to 140 exposed a flaw in the first design (see docs/METHOD_NOTES.md),
    # so the corrected design is scored on banks it has not seen.
    real = pd.DataFrame([one_bank(s) for s in range(201, 201 + n)])
    # A fix that does nothing: every £100 to £249 refund is still sent to review.
    dud = pd.DataFrame([one_bank(s, still_reviewed=1.0) for s in range(301, 301 + n)])
    real.to_csv("reports/method_check.csv", index=False, float_format="%.2f")
    dud.to_csv("reports/method_check_no_effect.csv", index=False, float_format="%.2f")
    err = {m: 100 * (real[f"{m}_avoided"] / real.true_avoided - 1) for m in ("did", "simple")}
    summary = {
        "banks": n,
        "did_error_pct": err["did"].mean(), "simple_error_pct": err["simple"].mean(),
        "covered": int(real.covered.sum()),
        "useless_did_pct": dud.did_pct.mean(), "useless_simple_pct": dud.simple_pct.mean(),
        "useless_did_claims": int(dud.excludes_zero.sum()),
        "useless_simple_drops": int((dud.simple_pct > 0).sum()),
        "main_bank": one_bank(Config().seed, draws=1000),
    }
    text = json.dumps(summary, indent=2, default=lambda v: v.item())
    Path("reports/method_check.json").write_text(text)
    print(text)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
