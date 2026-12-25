# ComplaintIQ: finding out why bank customers complain

An independent portfolio project. It takes a rise in complaints, traces it to one process failure, and checks whether the fix worked.

> Not affiliated with any bank. **The bank, its customers and its refund records are synthetic.** The text classifier and theme detector use real, public US complaints, and none of their text is stored here. Published FCA and Financial Ombudsman Service figures were used to make it realistic.

## The problem

Banks report complaints under broad labels. In its H1 2026 disclosure, Barclays says most complaints it received were classed as general administration and customer service. A label like that shows customers are unhappy, but not which process failed.

## What this project shows

**1. The label hid the cause.** Complaints rose under five different labels. Linking complaints to refund records showed that 74% of the rise came from customers with a recent refund request. Only 58% of those complaints had been recorded against the refunds process.

**2. The cause was a rule change.** The bank lowered its automatic refund limit from £250 to £100. Reviews piled up, and complaints jumped at exactly £100. Three other explanations were tested and did not hold up.

![Complaint rate by refund amount](reports/figures/step.png)

**3. The fix worked, by less than it first appeared.** Restoring the limit cut complaints about affected refunds by an estimated 72%, or about 1,051 complaints (95% interval 914 to 1,220). A simple before-and-after would have claimed 1,297. Fraud losses rose after the fix, so the report puts that trade-off in front of the decision maker.

![Weekly complaint rate](reports/figures/fix.png)

**4. The method was tested, and the first version was wrong.** Scoring it on simulated banks with known answers exposed a flaw in the comparison group. [What went wrong and how it was corrected](docs/METHOD_NOTES.md).

**5. A classifier helps, with limits.** Trained on real US complaints, a simple model suggests labels far better than keyword rules (macro F1 0.55 against 0.32). It is confident enough to act alone on only 18% of complaints, so it assists people and does not replace them. [Model card](reports/03_classifier.md).

**6. New themes can be spotted without waiting for a label, if they are big enough.** In a test with planted themes, watching for rising phrases found 89% at 30 extra complaints a week, against 3% for label counts. It found 43% at 20 a week, and almost none when a theme had no words of its own. [Themes report](reports/04_themes.md).

## Read next

| If you want | Open |
|---|---|
| The investigation and recommendation | [Root cause report](reports/01_root_cause.md) |
| Whether the fix worked | [Fix check](reports/02_fix_check.md) |
| Where the data comes from | [Data](docs/DATA.md) |
| How the classifier was planned and tested | [Classifier plan](docs/CLASSIFIER_PLAN.md) |
| How theme detection was planned and tested | [Themes plan](docs/THEMES_PLAN.md) |
| UK complaint rules and published figures | [Industry research](docs/01_industry_research.md) |
| Users, decisions and measures of success | [Business problem](docs/02_business_problem.md) |
| What was assumed | [Assumptions and decisions](docs/ASSUMPTIONS.md) |

## How it works

```
generate.py  →  PostgreSQL: raw → core → analysis  →  root_cause.py, fix_check.py  →  reports
                                                              score.py marks the method against the truth
```

Cleaning, linking and headline measures are in [SQL](sql/). Statistics and charts are in [Python](src/complaintiq/). The analysis code is not allowed to read the planted answers, and a test enforces that.

## Run it

You need PostgreSQL, [uv](https://docs.astral.sh/uv/) and `make`.

```bash
make setup
```

```bash
make all
```

`make all` rebuilds the data, database and reports, then runs the tests. `make score` repeats the check on simulated banks and takes a few minutes. `make text` retrains the classifier and needs three public files, named in the [classifier plan](docs/CLASSIFIER_PLAN.md). `make themes` then reruns the theme detector.

## Limits

- The problem was planted by the same person who found it. This shows the method can recover a known problem. It does not show it would find an unknown one in a real bank.
- The size of every effect is invented. No figure here estimates savings at a real bank.
- Complaints are linked by customer and date, so a few links are coincidence.
- The classifier and theme detector use US complaints. How well they work on UK ones is unknown.
- Escalation risk, anomaly detection and a dashboard are still to come. See the [roadmap](docs/ROADMAP.md).
