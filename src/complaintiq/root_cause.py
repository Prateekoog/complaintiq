"""Statistics behind the root cause report. Reads only the database."""
import numpy as np
from statsmodels.stats.contingency_tables import StratifiedTable

from . import db, fix_check


def rate_ratio(c1, n1, c0, n0):
    """How many times higher is rate 1 than rate 0, with a 95% interval."""
    ratio = (c1 / n1) / (c0 / n0)
    se = np.sqrt(1 / c1 + 1 / c0)
    return ratio, ratio * np.exp(-1.96 * se), ratio * np.exp(1.96 * se)


def where_it_rose():
    t = db.read("analysis.increase_by_label")
    total, linked = t.change.sum(), t.change_refund_linked.sum()
    recorded = db.read("analysis.recorded_process").set_index("process_recorded").pct
    return {"rise_total": total, "rise_pct": 100 * total / t.year_ago.sum(), "rise_linked": linked,
            "linked_share": 100 * linked / total, "labels_up_linked": int((t.change_refund_linked > 100).sum()),
            "biggest_label_share": 100 * t.change_refund_linked.max() / linked,
            "recorded_as_refunds": recorded["Refunds and adjustments"]}


def step_at_limit():
    """Refunds of £75 to £99 and £100 to £124 are near-identical, except for the review rule."""
    s = db.read("analysis.amount_step").set_index(["period", "amount_from"])
    out = {}
    for name, period in (("before", "1 Before"), ("lowered", "2 Limit lowered")):
        hi, lo = s.loc[(period, 100)], s.loc[(period, 75)]
        r = rate_ratio(hi.complaints, hi.refunds, lo.complaints, lo.refunds)
        out |= {f"step_{name}": r[0], f"step_{name}_low": r[1], f"step_{name}_high": r[2],
                f"just_under_{name}": lo.complaints_per_1000, f"just_over_{name}": hi.complaints_per_1000}
    return out


def rivals():
    site = db.read("analysis.rival_site")
    crude = site[site.route.isna()].set_index("site")
    c = rate_ratio(crude.complaints["Partner"], crude.refunds["Partner"],
                   crude.complaints["In-house"], crude.refunds["In-house"])
    tables = []
    for _, g in site.dropna(subset=["route"]).groupby("route"):
        g = g.set_index("site")
        tables.append([[g.complaints[s], g.refunds[s] - g.complaints[s]] for s in ("Partner", "In-house")])
    pooled = StratifiedTable([np.array(t, dtype=float) for t in tables])
    low, high = pooled.oddsratio_pooled_confint()

    app = db.read("analysis.rival_app").set_index(["uses_app", "period"])
    grew = {u: rate_ratio(app.complaints[u, "2 Limit lowered"], app.refunds[u, "2 Limit lowered"],
                          app.complaints[u, "1 Before"], app.refunds[u, "1 Before"])[0] for u in (True, False)}
    vol = db.read("analysis.rival_volume")
    return {"site_crude": c[0], "site_like_for_like": pooled.oddsratio_pooled, "site_low": low, "site_high": high,
            "app_users_growth": grew[True], "non_app_growth": grew[False],
            "volume_growth_pct": 100 * (vol.refunds_now.sum() / vol.refunds_year_ago.sum() - 1)}


def size_of_problem(weekly, dates):
    """Extra complaints while the limit was low, over what the unaffected refunds suggest."""
    before = weekly[weekly.week < dates.limit_cut]
    during = weekly[(weekly.week >= dates.limit_cut) & (weekly.week < dates.limit_restored)]
    out, weeks = {}, during.week.nunique()
    for key, band in (("affected", fix_check.AFFECTED), ("knock_on", fix_check.KNOCK_ON)):
        e = fix_check.with_interval(before, during, affected=band)
        out |= {f"extra_{key}": -e["avoided"], f"extra_{key}_low": -e["avoided_high"],
                f"extra_{key}_high": -e["avoided_low"],
                f"times_{key}": e["after_per_1000"] / e["expected_per_1000"]}
    out["extra_total"] = out["extra_affected"] + out["extra_knock_on"]
    out["extra_per_week"] = out["extra_total"] / weeks
    return out


def process_change():
    p = db.read("analysis.refund_process").set_index(["band", "period"])
    out = {}
    for key, band in (("mid", "£100 to £249"), ("high", "£250 and over"), ("low", "Under £100")):
        for when, period in (("before", "1 Before"), ("lowered", "2 Limit lowered"), ("restored", "3 Limit restored")):
            row = p.loc[(band, period)]
            out |= {f"{key}_{when}_manual": row.pct_manual, f"{key}_{when}_days": row.median_days,
                    f"{key}_{when}_rate": row.complaints_per_1000}
    d = db.read("analysis.delay_response").set_index("business_days").complaints_per_1000
    return out | {"fast_rate": d["01 to 03"], "slow_rate": d["13 or more"]}
