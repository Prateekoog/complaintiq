# Industry research

All sources were read on 25 December 2026. Rules change, so check the live page before quoting one.

**Evidence labels**

| Label | Meaning |
|---|---|
| RULE | Binding FCA Handbook rule (suffix R) |
| GUIDANCE | FCA Handbook guidance (suffix G) or published FCA review findings |
| PUBLISHED | Statistic or statement published by a regulator, the Ombudsman or a bank |
| DERIVED | Our arithmetic on published figures |

Project assumptions and synthetic data are kept out of this file. They are in [ASSUMPTIONS.md](ASSUMPTIONS.md).

## 1. The rules that shape the design

| Topic | What it says | Label | Effect on ComplaintIQ |
|---|---|---|---|
| Root causes, [DISP 1.3.3R](https://handbook.fca.org.uk/handbook/disp1/disp1s3) | Firms must take reasonable steps to find and fix recurring or systemic problems, for example by analysing causes, checking whether they affect other products or processes, and correcting them where reasonable | RULE | Core purpose of Modules B and C |
| Supporting processes, DISP 1.3.3BG | Collect cause data, prioritise root causes, report to senior staff, and record the decisions taken | GUIDANCE | We need an action log, not only charts |
| Learning from the Ombudsman, DISP 1.3.2AG | Procedures should apply lessons from Ombudsman decisions, for example by analysing patterns in them | GUIDANCE | Overturn analysis is its own view |
| Customers who did not complain, DISP 1.3.6G | When a systemic problem is found, consider customers who were affected but stayed silent | GUIDANCE | Complaints understate harm |
| Standard time limit, [DISP 1.6.2R](https://handbook.fca.org.uk/handbook/disp1/disp1s6) | A final response, or a written explanation of the delay, by the end of 8 weeks | RULE | One of two clocks |
| Payment services time limit, DISP 1.6.2AR | A final response within 15 business days, or 35 in exceptional circumstances with a holding response | RULE | The second clock, and it is much shorter |
| Early resolution, [DISP 1.5](https://handbook.fca.org.uk/handbook/disp1/disp1s5) | Complaints resolved by close of the third business day are exempt from the time limit rules and get a summary resolution communication | RULE | Natural moment to score the remaining cases |
| Going to the Ombudsman, [DISP 2.8](https://handbook.fca.org.uk/handbook/disp2/disp2s8) | Possible after the firm's final response or once its time limit has passed. The customer then normally has 6 months from that response | RULE | Referral labels arrive months late |
| Record keeping, [DISP 1.9.1R](https://handbook.fca.org.uk/handbook/disp1/disp1s10) | Most complaint records are kept for 3 years | RULE | Realistic limit on history |
| Consumer Duty monitoring, [PRIN 2A.9](https://handbook.fca.org.uk/handbook/prin2a/prin2as9) | Monitor customer outcomes, spot groups getting worse outcomes, have processes to find root causes of failures, and take appropriate action | RULE | Results must be split by customer group |

A **PSD complaint** is one about rights and obligations under Parts 6 and 7 of the Payment Services Regulations where the customer alleges loss, material distress or material inconvenience ([Glossary](https://handbook.fca.org.uk/glossary/G3512p)). Whether a given complaint qualifies is a compliance judgement. The system can flag a likely case but must not decide it.

## 2. A reporting change is about to happen

From 1 January 2027 a single return, **COM001**, replaces five existing complaint returns. The first reporting period is 1 January to 30 June 2027 ([FCA](https://www.fca.org.uk/firms/regulatory-reporting/reporting-complaints)). The rule text itself takes effect on 31 December 2026.

The new [DISP 1 Annex 1](https://handbook.fca.org.uk/handbook/disp1/disp1s8?timeline=true&date=01-01-2027) lists 12 complaint focuses for banking and savings and 38 for payment services. It separates items such as delays, errors, fraud, and administration. Firms must also report complaints from customers identified as vulnerable.

Each complaint is still reported once, under its **primary** cause. Secondary causes do not appear in the return.

**Effect:** we base our categories on the 2027 list, not the outgoing one.

## 3. What the FCA found when it reviewed firms

The FCA reviewed [complaints and root cause analysis at 40 firms](https://www.fca.org.uk/publications/good-and-poor-practice/complaints-and-root-cause-analysis-good-practice-and-areas-improvement) (published December 2024, updated July 2026). Most had a root cause framework. It named three areas for improvement:

1. Data was not always detailed enough to show outcomes for different customer groups.
2. It was not always clear that insight led to action.
3. Firms did not always measure whether their changes worked.

**Effect:** remediation monitoring (Module F) covers a weakness the regulator has named, so it is a core module and not an add-on.

## 4. Published figures

### Industry, January to June 2026 ([FCA](https://www.fca.org.uk/data/complaints-data-2026-h1))

| Measure | Value |
|---|---|
| Complaints received | 1.85 million, up 6.3% on H2 2025 |
| Upheld by firms | 54.8% of closed complaints |
| Redress paid | £240 million |
| Closed within 3 days | 44.8% |
| Closed after 3 days but within 8 weeks | 49.7% |
| Took longer than 8 weeks | 5.5% |

| Banking product ([FCA tables](https://www.fca.org.uk/data/aggregate-level-complaints-data-sortable-tables-2026-h1)) | H1 2025 | H2 2025 | H1 2026 |
|---|---|---|---|
| Current accounts | 541,493 | 492,149 | 525,653 |
| Credit cards | 211,903 | 218,456 | 219,131 |
| Savings including ISAs | 89,919 | 82,466 | 87,204 |
| Overdrafts | 16,188 | 26,456 | 26,629 |
| Packaged accounts | 15,944 | 15,065 | 18,796 |

### Barclays Bank UK PLC, January to June 2026 ([FCA firm-level data](https://www.fca.org.uk/data/firm-level-complaints-data-sortable-table))

| Measure | Value | Label |
|---|---|---|
| Complaints opened, all product groups | 90,678 | PUBLISHED |
| of which banking and credit cards | 85,021 (93.8%) | PUBLISHED, share DERIVED |
| Complaints closed | 90,156 | PUBLISHED |
| Closed within 3 days | 56.40% | PUBLISHED |
| Closed after 3 days but within 8 weeks | 42.85% | PUBLISHED |
| Took longer than 8 weeks | 0.75%, about 680 complaints | DERIVED |
| Upheld by the firm | 58.06% | PUBLISHED |
| Banking complaints per 1,000 accounts | 2.14 | PUBLISHED |

These figures exclude consumer credit complaints, which are reported in a separate table.

Barclays' [own H1 2026 page](https://home.barclays/who-we-are/reporting/uk-complaints-data/january-to-june-2026/) adds two useful points (PUBLISHED):

- Most complaints were classed as general administration and customer service.
- Volumes were 40% lower than in H1 2025. Yet banking complaints at Barclays Bank UK PLC rose from [80,470 in H2 2025](https://home.barclays/who-we-are/reporting/uk-complaints-data/july-to-december-2025/) to 85,021, an increase of 5.7% (DERIVED). Both statements are true, because they use different baselines.

### Financial Ombudsman Service (FOS)

| Measure | Value | Source |
|---|---|---|
| New complaints, 2025/26 | 214,600, down almost 30% | [Annual data](https://www.financial-ombudsman.org.uk/businesses/resolving-complaint/our-insight/annual-complaints-data-and-insight-2025-26) |
| Overall uphold rate, 2025/26 | 30% | Same |
| Current account cases, 2025/26 | 32,907, uphold rate 28% | Same |
| of which fraud and scams | About 18,900 (57%, DERIVED) | Same |
| Credit card cases, 2025/26 | 22,783, uphold rate 28% | Same |
| Overdraft cases, 2025/26 | 5,863, uphold rate 29% | Same |
| New cases about Barclays Bank UK PLC, 1 Jul 2025 to 31 Mar 2026 | 6,826 | [Business data](https://www.financial-ombudsman.org.uk/businesses/resolving-complaint/our-insight/half-yearly-complaints-data-h2-2025) |
| Overall uphold rate, Apr to Jun 2026 | 26%, or 30% excluding motor finance commission | [Quarterly data](https://www.financial-ombudsman.org.uk/who-we-are/data-insight/news/financial-ombudsman-received-53600-cases-first-quarter-202627) |

FOS counts a case as upheld when it changes the outcome in the customer's favour. This is often called an overturn.

**Rough referral rate (DERIVED):** 6,826 cases over nine months, against about 131,300 complaints opened (85,996 in H2 2025 plus half of the 90,678 in H1 2026), is around 5%. Treat this as an order of magnitude only. Referrals lag the original complaint, and the two datasets have different product scopes.

## 5. Root cause analysis methods

| Method | Question it answers | Use here |
|---|---|---|
| Pareto analysis | Which few causes create most of the harm? | First cut of volume and harm |
| Five Whys | What sits behind the symptom? | Structure for each hypothesis. The FCA review cites one firm using it as good practice |
| Fishbone diagram | Have we considered people, process, system, policy and external causes? | Checklist before testing |
| Change analysis | What changed just before performance shifted? | Link to anomaly alerts |
| Barrier analysis | Which control should have caught this? | Link to operational risk |

[ASQ](https://asq.org/quality-resources/root-cause-analysis) stresses that root cause analysis produces nothing by itself. It has to feed a wider improvement effort. That matches the FCA's second and third findings.

**Operational risk:** the [Basel Framework](https://www.bis.org/committees/bcbs/basel-framework/standard/ope?allChapters=true) defines it around loss from failures in processes, people and systems, or from external events. We use those four groups as the top level of our cause taxonomy. The definition excludes reputational risk, so complaints are a signal of operational risk and not a measure of all the harm.

**Evaluating a fix:** interrupted time series is an established design for judging a change that starts at a known date ([Bernal and others, 2017](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5407170/)). It suits outcomes that respond quickly, and it asks you to state the expected shape of the effect before looking at the results. The paper was corrected in 2020, so read the correction with it in Stage 9.

**Model governance:** [PRA SS1/23](https://www.bankofengland.co.uk/prudential-regulation/publication/2023/may/model-risk-management-principles-for-banks-ss) sets five model risk principles covering identification, governance, development, independent validation and mitigants. It is aimed at firms with internal model approval for capital. We borrow its structure and do not claim compliance.

## 6. Public data: what is usable

| Source | Contents | Case-level? | Verdict |
|---|---|---|---|
| FCA complaints data | Product, firm, volume, speed, upheld, redress | No | **Use** to calibrate and sense-check |
| FOS business and product data | Cases and uphold rates | No | **Use** to calibrate |
| FOS ombudsman decisions | Full written UK decisions since April 2013 | Yes | **Read only.** [Site terms](https://www.financial-ombudsman.org.uk/legal-policy) limit use to personal extracts and bar storing content in a retrieval system without permission. The text is also written by ombudsmen, not customers |
| CFPB complaint database (US) | Real complaints with product, issue and company response | Yes | **Use** for text, with care. See below |
| [BANKING77](https://huggingface.co/datasets/PolyAI/banking77) | 13,083 short banking queries with 77 intents, CC BY 4.0 | Yes | **Supplementary.** Queries, not complaints. [One study](https://aclanthology.org/2022.insights-1.19) flags about 14% of training labels as possibly wrong |
| Case-level UK bank complaints with operational data | None found | n/a | **Must be synthetic** |

**CFPB caveats**

- The CFPB now offers narratives as an [archive](https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/) covering complaints received from December 2011 to 14 August 2026. [ProPublica reports](https://www.propublica.org/article/cfpb-consumer-complaint-database) that it has stopped publishing new ones. Many online tutorials predate this.
- The CFPB itself says the database is [not a statistical sample](https://www.consumerfinance.gov/data-research/consumer-complaints/).
- US products, law and vocabulary differ from the UK.

## 7. Known gaps

- FOS uphold rates for Barclays by product were not extracted. The web table shows only new cases.
- UK data protection rules on automated decisions have not been researched yet. This is scheduled for Stage 10, before any claim is made about them.
- FOS reforms are in progress. A policy statement was published in August 2026, but only law-firm summaries were seen.
