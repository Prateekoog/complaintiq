# Business problem

## Problem statement

A retail bank can count its complaints but struggles to explain them. Broad categories hide the failing process, each complaint is reported under one primary cause, and fixes are often not checked afterwards. As a result the same failure keeps producing complaints under different labels, serious cases wait in the same queue as simple ones, and nobody can show whether a change helped.

**ComplaintIQ helps a complaints analyst move from "volumes are up" to "this process is the likely driver, here is the evidence, and here is whether the fix worked".**

## Who uses it, and for which decision

| User | Decision | How often | Modules |
|---|---|---|---|
| Complaints analyst | Which theme do I investigate next? | Weekly | A, B, C, E |
| Case manager | Which open complaints need senior attention first? | Daily | D |
| Process or product owner | Is my process the likely driver, and what should change? | Monthly | C |
| Risk and governance lead | Did the action work, and for every customer group? | Monthly | F |

If a chart or model does not change one of these decisions, it does not go in.

## Three words we must not mix up

| Term | Meaning here | When it is known |
|---|---|---|
| **Internal escalation** | The case moves to a senior or specialist team | During handling |
| **FOS referral** | The customer takes the case to the Ombudsman | After the final response or missed deadline, then up to about 6 months |
| **Overturn** | FOS changes the outcome in the customer's favour | Months after referral |

They have different causes, different timing and different base rates, so they cannot share one "escalated" flag.

## Module priorities

| Priority | Module | Reason |
|---|---|---|
| Core | C: root cause investigation | The centre of DISP 1.3.3R |
| Core | F: remediation monitoring | A weakness the FCA found across firms |
| Supporting | A: classification | Gives C cleaner input than broad labels |
| Supporting | D: escalation risk | Direct operational use, and tests leakage discipline |
| Light | B: emerging themes | Feeds hypotheses to C |
| Light | E: anomaly detection | Triggers investigations |

## How we will judge success

Baselines are fixed now, before any modelling, so we cannot move the goalposts later.

| Module | Baseline to beat | Main measure |
|---|---|---|
| A | Keyword rules | Macro F1, plus F1 on the smallest categories and accuracy at a chosen human-review rate |
| B | Existing category labels | Share of planted cross-category issues recovered, and analyst-readable clusters |
| C | Pareto chart alone | Planted drivers found, **and planted decoys correctly rejected** |
| D | Oldest case first | Share of later escalations found in the top 10% of the queue, PR-AUC, calibration |
| E | Fixed 3-sigma limit | Planted incidents caught, days to detect, false alerts per month |
| F | Simple before-and-after | Error against the known planted effect, including fixes that did nothing |

## In scope

UK retail banking complaints: current accounts, cards, payments, savings, overdrafts and digital access.

## Out of scope

- Deciding whether to uphold a complaint, pay redress or contact a customer.
- Deciding whether a complaint is legally a PSD complaint.
- Insurance, pensions, investments and motor finance.
- Any claim of real-world savings or complaint reductions.

## The evidence ladder

Every finding in the product carries one of these labels.

| Level | Claim | Example wording |
|---|---|---|
| 1. Observed pattern | It happened | "Refund complaints rose 30% in March" |
| 2. Predictive relationship | It helps forecast | "Long processing time is linked to higher escalation risk" |
| 3. Root cause hypothesis | It is a plausible driver, with evidence and rivals listed | "The refund batch change is the leading explanation. Two others remain open" |
| 4. Supported causal effect | A suitable design supports it, with assumptions stated | "Relative to comparison processes, complaints fell by X" |

SHAP values and feature importance reach level 2 at most. They explain the model, not the world.
