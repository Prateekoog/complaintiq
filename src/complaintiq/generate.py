"""Generate the synthetic bank.

Order of events for a refund:
    amount -> route (automatic or manual review) -> queue -> delay -> complaint

Each refund's random draws are made once and reused. That lets us replay the
same bank without the fix and count exactly what the fix prevented.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from .config import BANK_HOLIDAYS, LABELS, PROCESSES, PRODUCTS, Config

HOLIDAYS = np.array(BANK_HOLIDAYS, dtype="datetime64[D]")
DAY = np.timedelta64(1, "D")


def d64(x):
    return np.datetime64(x, "D")


def busday_add(dates, n):
    return np.busday_offset(dates, n, roll="forward", holidays=HOLIDAYS)


def seasonal(dates):
    """Weekday rhythm and a December to January peak."""
    s = pd.DatetimeIndex(dates)
    weekday = np.array([1.15, 1.10, 1.05, 1.0, 1.0, 0.85, 0.85])[s.dayofweek]
    yearly = 1 + 0.10 * np.cos(2 * np.pi * (s.dayofyear.to_numpy() - 5) / 365.25)
    return weekday * yearly


def drift(cfg, dates):
    """Bank-wide fall in the tendency to complain. Nothing to do with the fix."""
    span = (d64(cfg.extract) - d64(cfg.drift_start)) / DAY
    progress = np.clip((dates - d64(cfg.drift_start)) / DAY / span, 0, 1)
    return 1 - cfg.drift_total * progress


# ---------------------------------------------------------------- refunds
def draw_refunds(cfg, rng):
    days = np.arange(d64(cfg.start), d64(cfg.extract) + DAY)
    growth = np.linspace(1.0, 1.08, len(days))
    lam = cfg.refunds_per_day * seasonal(days) * growth * rng.gamma(200, 1 / 200, len(days))
    requested = np.repeat(days, rng.poisson(lam))
    n = len(requested)
    band = rng.choice(3, n, p=[0.62, 0.22, 0.16])
    amount = np.select(
        [band == 0, band == 1],
        [5 + 95 * rng.beta(1.3, 1.6, n), 100 + 150 * rng.beta(1.0, 1.4, n)],
        250 + rng.exponential(280, n),
    ).round(2)
    return pd.DataFrame({
        "requested": requested,
        "customer_id": rng.integers(1, cfg.customer_pool + 1, n),
        "product": rng.choice(["Current account", "Credit card"], n, p=[0.68, 0.32]),
        "amount": amount,
        # one set of draws per refund, shared by every "world"
        "u_route": rng.random(n),
        "u_complain": rng.random(n),
        "u_fraud": rng.random(n),
        "u_catch": rng.random(n),
        "u_site": rng.random(n),
        "u_lag": rng.uniform(0.6, 1.2, n),
        "frailty": rng.gamma(2.0, 0.5, n),
        "auto_days": 1 + rng.poisson(1.0, n),
        "settle_days": 1 + rng.poisson(0.8, n),
    })


def review_queue(cfg, requested, manual):
    """First in, first out queue. Returns the business day each review finishes."""
    first = np.busday_offset(d64(cfg.start), 0, roll="forward", holidays=HOLIDAYS)
    arrive = np.busday_count(first, busday_add(requested[manual], 0), holidays=HOLIDAYS)
    horizon = arrive.max() + 400
    arrivals = np.bincount(arrive, minlength=horizon)
    backlog, done_so_far, cumulative = 0.0, 0.0, np.empty(horizon)
    for t in range(horizon):
        backlog += arrivals[t]
        done = min(backlog, cfg.review_capacity + cfg.overtime_per_backlog * backlog)
        backlog -= done
        done_so_far += done
        cumulative[t] = done_so_far
    position = np.arange(1, manual.sum() + 1)
    finish = np.searchsorted(cumulative, position - 1e-6)
    return np.maximum(finish, arrive), arrive


def process_refunds(cfg, r, with_fix=True):
    """Route, queue and settle every refund under one version of history."""
    requested = r["requested"].to_numpy().astype("datetime64[D]")
    amount = r["amount"].to_numpy()
    limit = np.full(len(r), cfg.limit_high)
    limit[requested >= d64(cfg.limit_cut)] = cfg.limit_low
    after = requested >= d64(cfg.limit_restored)
    if with_fix:
        limit[after] = cfg.limit_high
    middle = (amount >= cfg.limit_low) & (amount < cfg.limit_high)
    manual = amount >= limit
    manual |= (amount < cfg.limit_low) & (r["u_route"].to_numpy() < cfg.random_review)
    if with_fix:
        manual |= after & middle & (r["u_route"].to_numpy() < cfg.still_reviewed)

    days = r["auto_days"].to_numpy().astype(float).copy()
    finish, arrive = review_queue(cfg, requested, manual)
    days[manual] = (finish - arrive) + 2 + r["settle_days"].to_numpy()[manual]

    delay = 1 / (1 + np.exp(-(days - cfg.delay_midpoint) / cfg.delay_spread))
    p = (cfg.complaint_floor + cfg.complaint_from_delay * delay)
    p = p * drift(cfg, requested) * r["frailty"].to_numpy()
    p = p * np.where(r["vulnerable"].to_numpy(), cfg.vulnerable_multiplier, 1.0)
    return manual, days.astype(int), r["u_complain"].to_numpy() < np.minimum(p, 0.9)


# ------------------------------------------------------------- customers
def customer_traits(cfg, ids):
    """Traits depend only on the ID, so a customer always looks the same."""
    rng = np.random.default_rng(cfg.seed + 1)
    pool = cfg.customer_pool + 1
    return pd.DataFrame({
        "customer_id": ids,
        "segment": np.array(["Personal", "Premier", "Small business"])[
            rng.choice(3, pool, p=[0.86, 0.08, 0.06]).astype(np.int8)[ids]],
        "tenure_years": rng.gamma(2.2, 4.0, pool).round(1)[ids],
        "vulnerable": (rng.random(pool) < 0.12)[ids],
        "uses_app": (rng.random(pool) < 0.72)[ids],
    })


# ------------------------------------------------------------- complaints
def background_complaints(cfg, rng):
    days = np.arange(d64(cfg.start), d64(cfg.extract) + DAY)
    lam = cfg.background_per_day * seasonal(days) * np.linspace(1.0, 1.06, len(days))
    lam = lam * drift(cfg, days) * rng.gamma(60, 1 / 60, len(days))
    received = np.repeat(days, rng.poisson(lam))
    n = len(received)
    b = pd.DataFrame({
        "received": received,
        "customer_id": rng.integers(1, cfg.customer_pool + 1, n),
        "product": rng.choice(list(PRODUCTS), n, p=[v[1] for v in PRODUCTS.values()]),
        "label": rng.choice(list(LABELS), n, p=[v[0] for v in LABELS.values()]),
        "true_process": rng.choice(list(PROCESSES), n, p=[v[1] for v in PROCESSES.values()]),
        "from_refund": False, "slow": False,
    })
    again = np.flatnonzero((rng.random(n) < cfg.repeat_complainer_share) & (np.arange(n) > 9000))
    earlier = again - rng.integers(1, 9000, len(again))
    b.loc[again, ["customer_id", "product"]] = b.loc[earlier, ["customer_id", "product"]].to_numpy()
    # Decoy: two weeks of login trouble after the app release.
    extra = np.arange(d64(cfg.app_release), d64(cfg.app_release) + 14 * DAY)
    extra = np.repeat(extra, rng.poisson(12, len(extra)))
    app = pd.DataFrame({
        "received": extra, "customer_id": rng.integers(1, cfg.customer_pool + 1, len(extra)),
        "product": "Current account", "label": "Digital access",
        "true_process": "Digital channels", "from_refund": False, "slow": False,
    })
    return pd.concat([b, app], ignore_index=True)


def refund_complaints(cfg, rng, r):
    hit = r[r["complained"]]
    wait = np.ceil(np.maximum(2, hit["days"] * hit["u_lag"])).astype(int).to_numpy()
    received = busday_add(hit["requested"].to_numpy().astype("datetime64[D]"), wait)
    c = pd.DataFrame({
        "received": received, "customer_id": hit["customer_id"].to_numpy(),
        "product": hit["product"].to_numpy(),
        "label": rng.choice(list(LABELS), len(hit), p=[v[1] for v in LABELS.values()]),
        "true_process": "Refunds and adjustments", "from_refund": True,
        "slow": hit["days"].to_numpy() > 7,
    })
    return c[c["received"] <= pd.Timestamp(cfg.extract)]


def handle_complaints(cfg, rng, c):
    """Everything that happens after a complaint arrives. Rates are invented."""
    n = len(c)
    received = c["received"].to_numpy().astype("datetime64[D]")
    sig = lambda x: 1 / (1 + np.exp(-x))
    hard = rng.normal(0, 1, n) + 0.25 * c["vulnerable"].to_numpy()
    slow = c["slow"].to_numpy(dtype=bool)

    c["severity"] = np.array(["Low", "Medium", "High"])[
        np.digitize(hard + rng.normal(0, 0.8, n), [0.4, 1.7])]
    c["contacts_first_3bd"] = 1 + rng.poisson(np.exp(-0.9 + 0.35 * hard), n)
    payment = c["label"].isin(["Disputed transactions", "Fraud and scams"]).to_numpy()
    p_short = np.select([payment, c["from_refund"].to_numpy()], [0.80, 0.60], 0.05)
    short = rng.random(n) < p_short
    c["clock_type"] = np.where(short, "15 business days", "8 weeks")

    quick = rng.random(n) < sig(0.32 - 1.0 * hard)
    escalated = ~quick & (rng.random(n) < sig(-2.5 + 0.8 * hard + 0.5 * slow))
    length = np.exp(rng.normal(2.75, 0.52, n) + 0.12 * hard + 0.35 * escalated - 0.45 * short)
    days = np.where(quick, 0, np.maximum(5, np.round(length))).astype(int)
    closed = np.where(quick, busday_add(received, rng.integers(0, 4, n)),
                      received + days * DAY).astype("datetime64[D]")
    esc_day = received + np.maximum(5, (days * rng.uniform(0.2, 0.7, n)).astype(int)) * DAY
    esc_day = np.minimum(esc_day, closed)
    c["contacts_total"] = c["contacts_first_3bd"] + rng.poisson(0.05 * days + 0.6 * escalated)

    upheld = rng.random(n) < sig(0.12 + 0.75 * c["from_refund"].to_numpy() + 0.2 * slow - 0.5 * payment + 0.12)
    redress = np.where(upheld & (rng.random(n) < 0.55), rng.lognormal(3.9, 0.8, n).round(2), 0.0)
    late = (closed - received) / DAY > 56
    referred = rng.random(n) < sig(-3.75 + 1.3 * ~upheld + 1.2 * escalated + 1.0 * late)
    ref_date = closed + np.minimum(180, 5 + rng.exponential(55, n)).astype(int) * DAY
    dec_date = ref_date + rng.integers(60, 240, n) * DAY
    overturned = rng.random(n) < 0.29
    score = np.clip(np.round(3.1 + 0.9 * upheld - 0.05 * np.minimum(days, 40)
                             - 0.5 * escalated + rng.normal(0, 1.0, n)), 1, 5)

    end = d64(cfg.extract)
    is_closed = closed <= end
    c["escalated_date"] = np.where(escalated & (esc_day <= end), esc_day, np.datetime64("NaT", "D"))
    c["closed_date"] = np.where(is_closed, closed, np.datetime64("NaT", "D"))
    c["upheld"] = pd.array(np.where(is_closed, upheld, None), dtype="boolean")
    c["redress"] = np.where(is_closed, redress, np.nan)
    c["satisfaction"] = np.where(is_closed & (rng.random(n) < 0.25), score, np.nan)
    c["fos_referred_date"] = np.where(is_closed & referred & (ref_date <= end), ref_date,
                                      np.datetime64("NaT", "D"))
    decided = is_closed & referred & (dec_date <= end)
    c["fos_decided_date"] = np.where(decided, dec_date, np.datetime64("NaT", "D"))
    c["fos_overturned"] = pd.array(np.where(decided, overturned, None), dtype="boolean")

    # What the handler records is not always what happened.
    names = np.array(list(PROCESSES))
    u = rng.random(n)
    refund = c["from_refund"].to_numpy()
    wrong = np.where(refund, rng.choice(["Account maintenance", "Card payments"], n), rng.choice(names, n))
    c["process_recorded"] = np.select(
        [u < np.where(refund, 0.23, 0.20), u < np.where(refund, 0.38, 0.28)],
        [None, wrong], c["true_process"].to_numpy())
    c["channel"] = np.where(
        c["uses_app"], rng.choice(["Phone", "App", "Web", "Branch"], n, p=[0.45, 0.32, 0.17, 0.06]),
        rng.choice(["Phone", "App", "Web", "Branch"], n, p=[0.66, 0.0, 0.16, 0.18]))
    return c


def add_defects(rng, c):
    """Plant data quality faults for the cleaning step to catch. Returns the counts."""
    n = len(c)
    pick = rng.permutation(n)
    k_dup, k_date = 240, 45
    closed = np.flatnonzero(c["closed_date"].notna().to_numpy())
    swap = rng.choice(closed, k_date, replace=False)
    c.loc[swap, "closed_date"] = c.loc[swap, "received"] - pd.offsets.Day(7)
    messy = pick[: int(0.06 * n)]
    c.loc[messy, "channel"] = c.loc[messy, "channel"].map(
        lambda s: s.lower() if len(s) % 2 else f" {s.upper()} ")
    alias = pick[int(0.06 * n): int(0.09 * n)]
    c.loc[alias, "product"] = c.loc[alias, "product"].replace(
        {"Current account": "Curr Acct", "Credit card": "CreditCard"})
    out = pd.concat([c, c.iloc[rng.choice(n, k_dup, replace=False)]], ignore_index=True)
    return out, {"duplicate_rows": k_dup, "closed_before_received": k_date}


# ---------------------------------------------------------------- build
def simulate(cfg):
    """One bank: refunds with traits, complaints, and the hidden truth."""
    rng = np.random.default_rng(cfg.seed)
    r = draw_refunds(cfg, rng)
    r = r.merge(customer_traits(cfg, r["customer_id"].to_numpy()).drop(columns="customer_id"),
                left_index=True, right_index=True)
    _, _, r["complained_no_fix"] = process_refunds(cfg, r, with_fix=False)
    r["manual"], r["days"], r["complained"] = process_refunds(cfg, r)

    c = pd.concat([background_complaints(cfg, rng), refund_complaints(cfg, rng, r)], ignore_index=True)
    c = c.sort_values("received", kind="stable").reset_index(drop=True)
    c = c.merge(customer_traits(cfg, c["customer_id"].to_numpy()).drop(columns="customer_id"),
                left_index=True, right_index=True)
    return r, c, rng


def write(cfg, out):
    out = Path(out)
    (out / "raw").mkdir(parents=True, exist_ok=True)
    (out / "truth").mkdir(exist_ok=True)
    r, c, rng = simulate(cfg)
    c = handle_complaints(cfg, rng, c)
    c["complaint_id"] = [f"C{i:06d}" for i in range(1, len(c) + 1)]
    clean_rows = len(c)
    raw, defects = add_defects(rng, c.copy())

    requested = r["requested"].to_numpy().astype("datetime64[D]")
    completed = busday_add(requested, r["days"].to_numpy())
    partner = np.where(requested >= d64(cfg.partner_site_open), np.where(r["manual"], 0.45, 0.10), 0)
    site = np.where(r["u_site"] < partner, "Partner", np.where(r["u_site"] < partner + (1 - partner) / 2, "North", "South"))
    fraud = r["u_fraud"].to_numpy() < 0.004
    loss = np.where(fraud & ~(r["manual"].to_numpy() & (r["u_catch"].to_numpy() < 0.70)), r["amount"], 0.0)
    pd.DataFrame({
        "refund_id": [f"R{i:07d}" for i in range(1, len(r) + 1)],
        "customer_id": r["customer_id"], "product": r["product"],
        "requested_date": requested, "amount_gbp": r["amount"],
        "route": np.where(r["manual"], "Manual review", "Automatic"), "service_site": site,
        "completed_date": np.where(completed <= d64(cfg.extract), completed, np.datetime64("NaT", "D")),
        "fraud_loss_gbp": np.where(completed <= d64(cfg.extract), loss, 0.0),
    }).to_csv(out / "raw/refunds.csv", index=False)

    cols = ["complaint_id", "customer_id", "received", "product", "label", "process_recorded", "channel",
            "severity", "clock_type", "contacts_first_3bd", "contacts_total", "escalated_date",
            "closed_date", "upheld", "redress", "satisfaction", "fos_referred_date",
            "fos_decided_date", "fos_overturned"]
    raw[cols].rename(columns={"received": "received_date", "redress": "redress_gbp"}).to_csv(
        out / "raw/complaints.csv", index=False)

    ids = np.unique(np.concatenate([r["customer_id"], c["customer_id"]]))
    customer_traits(cfg, ids).to_csv(out / "raw/customers.csv", index=False)

    months = pd.date_range(cfg.start, cfg.extract, freq="MS")
    pd.DataFrame([
        {"month": m.date(), "product": p, "accounts": int(base * (1 + 0.002 * i))}
        for i, m in enumerate(months) for p, (base, _) in PRODUCTS.items()
    ]).to_csv(out / "raw/accounts.csv", index=False)

    pd.DataFrame([(p, u) for p, (u, _) in PROCESSES.items()], columns=["process", "business_unit"]
                 ).to_csv(out / "raw/processes.csv", index=False)
    pd.DataFrame([
        (cfg.partner_site_open, "Customer Operations", "Partner contact centre site opened"),
        (cfg.limit_cut, "Refunds and adjustments", "Automatic approval limit lowered from GBP 250 to GBP 100"),
        (cfg.app_release, "Digital channels", "Mobile app major release"),
        (cfg.limit_restored, "Refunds and adjustments",
         "Corrective action: limit restored to GBP 250, with risk-flagged refunds still reviewed"),
    ], columns=["change_date", "area", "description"]).to_csv(out / "raw/change_log.csv", index=False)
    pd.DataFrame({"holiday": BANK_HOLIDAYS}).to_csv(out / "raw/bank_holidays.csv", index=False)

    truth = {
        "seed": cfg.seed, "clean_complaints": clean_rows, "defects": defects,
        "cause": "Automatic approval limit lowered", "cause_date": str(cfg.limit_cut),
        "fix_date": str(cfg.limit_restored),
        "decoys": ["Partner contact centre site", "Mobile app release", "Refund volume growth"],
        "refund_complaints": int(c["from_refund"].sum()),
    }
    (out / "truth/ground_truth.json").write_text(json.dumps(truth, indent=2))
    r[["requested", "amount", "complained", "complained_no_fix"]].to_pickle(out / "truth/refund_worlds.pkl")
    return truth


if __name__ == "__main__":
    print(json.dumps(write(Config(), sys.argv[1] if len(sys.argv) > 1 else "data"), indent=2))
