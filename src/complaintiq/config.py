"""Every invented number behind the synthetic data, in one place.

Only the generator and the scoring step may import this file. The SQL and the
analysis code must not: they have to find the planted problem from the data.
"""
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Config:
    seed: int = 20261225
    start: date = date(2024, 1, 1)
    extract: date = date(2026, 6, 30)      # nothing after this date is visible
    customer_pool: int = 2_500_000

    # --- the planted problem -------------------------------------------------
    limit_cut: date = date(2025, 3, 3)     # auto-approval limit falls 250 -> 100
    limit_restored: date = date(2025, 10, 6)
    limit_high: float = 250.0
    limit_low: float = 100.0
    still_reviewed: float = 0.15           # share of 100-250 still reviewed after the fix

    # --- refunds and the manual review queue ---------------------------------
    refunds_per_day: float = 600.0
    random_review: float = 0.02            # small refunds pulled for a spot check
    review_capacity: float = 245.0         # refunds per business day
    overtime_per_backlog: float = 0.02     # extra capacity as the backlog grows

    # --- how delay turns into complaints --------------------------------------
    complaint_floor: float = 0.012
    complaint_from_delay: float = 0.050
    delay_midpoint: float = 8.0            # business days
    delay_spread: float = 2.0
    vulnerable_multiplier: float = 1.3

    # --- a bank-wide decline unrelated to the fix ------------------------------
    drift_start: date = date(2025, 7, 1)
    drift_total: float = 0.20              # complaint propensity 20% lower by extract

    # --- decoys: they coincide with the problem but do not cause it ------------
    partner_site_open: date = date(2025, 2, 17)
    app_release: date = date(2025, 3, 10)

    # --- everything else -------------------------------------------------------
    background_per_day: float = 74.0
    repeat_complainer_share: float = 0.12


# England and Wales bank holidays, 2024 to 2026.
BANK_HOLIDAYS = [
    "2024-01-01", "2024-03-29", "2024-04-01", "2024-05-06", "2024-05-27", "2024-08-26",
    "2024-12-25", "2024-12-26", "2025-01-01", "2025-04-18", "2025-04-21", "2025-05-05",
    "2025-05-26", "2025-08-25", "2025-12-25", "2025-12-26", "2026-01-01", "2026-04-03",
    "2026-04-06", "2026-05-04", "2026-05-25", "2026-08-31", "2026-12-25", "2026-12-28",
]

# Reporting labels, grouped from the 2027 COM001 lists.
# background = label mix of ordinary complaints, refund = mix of refund complaints
LABELS = {
    #                                 background, refund
    "General administration":          (0.30, 0.38),
    "Delays":                          (0.08, 0.22),
    "Errors or instructions missed":   (0.10, 0.14),
    "Information provided":            (0.07, 0.11),
    "Disputed transactions":           (0.06, 0.10),
    "Fraud and scams":                 (0.12, 0.00),
    "Price, fees and charges":         (0.08, 0.02),
    "Access and account blocks":       (0.07, 0.00),
    "Digital access":                  (0.05, 0.00),
    "Lending decisions":               (0.04, 0.00),
    "Financial difficulties":          (0.02, 0.00),
    "Other":                           (0.01, 0.03),
}

PROCESSES = {  # process: (business unit, share of background complaints)
    "Refunds and adjustments": ("Payments Operations", 0.00),
    "Card payments": ("Payments Operations", 0.15),
    "Transfers and direct debits": ("Payments Operations", 0.15),
    "Account maintenance": ("Customer Operations", 0.22),
    "Security checks and blocks": ("Financial Crime Operations", 0.10),
    "Fraud claims": ("Financial Crime Operations", 0.12),
    "Lending decisions": ("Lending Operations", 0.07),
    "Collections": ("Lending Operations", 0.03),
    "Digital channels": ("Digital", 0.08),
    "Fees and interest": ("Products", 0.08),
}

PRODUCTS = {  # product: (accounts at start, share of background complaints)
    "Current account": (2_600_000, 0.58),
    "Credit card": (1_200_000, 0.25),
    "Savings": (2_600_000, 0.11),
    "Overdraft": (600_000, 0.03),
    "Packaged account": (300_000, 0.03),
}
