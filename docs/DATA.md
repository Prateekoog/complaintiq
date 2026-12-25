# Data

> **All case-level data is synthetic.** No row describes a real person, bank or complaint. This page reveals the planted problem, so read the [root cause report](../reports/01_root_cause.md) first if you want to follow the investigation.

Rebuild it with `make data db`. The same seed always gives the same bank.

## What is realistic, and what is invented

| Measure | Synthetic, by half-year | Published figure | Source |
|---|---|---|---|
| Closed within 3 business days | 53% to 56% | 56.4% | Barclays Bank UK PLC, H1 2026 |
| Took over 8 weeks | 0.3% to 0.7% | 0.75% | Same, our arithmetic |
| Upheld | 56% to 58% | 58.1% | Same |
| Complaints per 1,000 accounts | 1.8 to 2.2 | 2.14 | Same, banking only |
| Referred to the Ombudsman | 5.1% to 5.4% | Around 5% | Our rough estimate |

The dataset matches these on purpose, so the match is not a finding. Sources are in [industry research](01_industry_research.md).

**Invented, with no published basis:** refund volumes and amounts, review capacity, internal escalation rate, satisfaction scores, share of vulnerable customers, how often handlers record the wrong process, fraud rates, and how strongly delay leads to complaints.

## How a refund becomes a complaint

1. A customer asks for a refund. The amount is drawn at random.
2. The amount and the current limit decide the route: automatic or manual review.
3. Reviewed refunds join a first in, first out queue with limited daily capacity. Delay comes from the queue and is not typed in.
4. The longer the wait, the more likely a complaint. Each customer also has a random tendency to complain.
5. The complaint gets a label at random from a mix. The handler may record the process wrongly or leave it blank.

## What was planted

| Item | Date | Type |
|---|---|---|
| Automatic limit lowered from £250 to £100 | 3 Mar 2025 | **The real cause** |
| Limit restored, 15% still reviewed | 6 Oct 2025 | **A fix that works** |
| Partner contact centre opens | 17 Feb 2025 | Decoy |
| Mobile app release, with two weeks of login complaints | 10 Mar 2025 | Decoy |
| Complaints drift down 20% across the bank | From 1 Jul 2025 | Trap for simple before-and-after |
| 240 duplicate rows, 45 impossible dates, untidy names, blank processes | Throughout | Data quality faults |

## Tables

Data flows `raw` (as received) → `core` (clean) → `analysis` (answers).

| Table | One row is | Rows |
|---|---|---|
| `core.complaints` | A complaint | 77,858 |
| `core.refunds` | A refund request | 571,283 |
| `core.customers` | A customer who appears in either | 558,066 |
| `core.calendar` | A day, with a running business-day count | 1,096 |
| `core.quality_log` | A data check and its result | 8 |
| `raw.accounts` | Accounts by product and month | 150 |
| `raw.change_log` | A change the bank made | 4 |

### Key columns in `core.complaints`

| Column | Meaning | Known at business day 3? |
|---|---|---|
| `received_date`, `product`, `channel`, `label` | As recorded at intake | Yes |
| `process_recorded` | What the handler typed. Often blank or wrong | Yes |
| `clock_type` | 15 business days or 8 weeks. A simulated intake decision | Yes |
| `due_date` | Deadline worked out from the clock and the calendar | Yes |
| `contacts_first_3bd` | Contacts in the first three business days | Yes |
| `previous_complaints_12m` | Complaints by this customer in the 12 months before | Yes |
| `contacts_total` | All contacts | **No** |
| `closed_date`, `upheld`, `redress_gbp`, `satisfaction` | Outcome | **No** |
| `escalated_date` | Moved to a senior team | **No** |
| `fos_referred_date`, `fos_decided_date`, `fos_overturned` | Ombudsman stage. Blank can mean "not yet" | **No** |

The last column matters for the escalation model later. Using a "No" column there would leak the future.

## Not included yet

Complaint text for the synthetic bank. The classifier uses real US complaints instead, kept apart from this data. See the [classifier plan](CLASSIFIER_PLAN.md).
