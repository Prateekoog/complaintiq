# Classifier plan

Written on 25 December 2026, **before any complaint text was downloaded or read**. Changes after that date go in the log at the bottom.

## The job

Read what a customer wrote and suggest one of our complaint labels, with a confidence score. When confidence is low, send it to a person.

It suggests. It does not decide outcomes, deadlines or redress.

## The data

Real complaints from the US Consumer Financial Protection Bureau (CFPB) archive, received August 2024 to February 2025. Customers chose the category themselves, and the CFPB removed personal details.

| Set | Received | Used for |
|---|---|---|
| Train | August to November 2024 | Teaching the model |
| Validation | December 2024 | Choosing settings and the confidence cut-off |
| Test | January to February 2025 | **Opened once, at the end** |

The split is by date because the model would be used on future complaints. A random split would let it learn from the same week it is tested on.

## Known problems, and what we will do

| Problem | Evidence | Action |
|---|---|---|
| Mass campaigns | One category has 47,599 complaints, and 95% are about two companies | Excluded |
| Copied text | Campaigns and templates put the same words in training and test | Drop a complaint if more than half of its 8-word phrases appeared in an earlier one |
| Company names give the answer away | Some companies sell only one product | Remove the company's name from its own complaints |
| Unclear categories | 10 categories, about 26% of usable volume, have ambiguous names | Read 50 of each before training, then keep, move or drop the whole category |
| Very uneven labels | About 19,300 disputed transactions against 550 financial difficulties | Judge on macro F1, which counts every label equally |
| Customers mislabel | They pick from a menu while upset | Two people label the same 100 complaints. Their agreement shows a realistic ceiling. *So far only an AI assistant has done this: 61% agreement with customers* |
| US text, UK use | "Checking account", "Zelle" and US law | State it in the model card. UK performance stays unknown |

The files are `CCDB_Export_7`, `_8` and `_9` from the [CFPB narratives archive](https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/). Results are in the [model card](../reports/03_classifier.md).

The full mapping, with a reason for every exclusion, is in [label_map.csv](../src/complaintiq/text/label_map.csv). Its volumes count all complaints, including those without text.

## What we will compare

| Step | Method | Why |
|---|---|---|
| 1 | Always guess the largest label | Shows what zero skill looks like |
| 2 | Keyword rules | What a team would do without machine learning |
| 3 | TF-IDF with logistic regression | Fast, explainable, gives probabilities |
| 4 | TF-IDF with naive Bayes and a linear SVM | Fair comparison at almost no cost |
| 5 | Sentence embeddings | **Only if** step 3 leaves clear errors about meaning |

## Decisions fixed in advance

1. **Main measure:** macro F1 on the test set, with a 95% interval.
2. **Machine learning is worth it** only if it beats the keyword rules and the interval for the difference stays above zero.
3. **Embeddings are worth it** only if they add at least 0.03 macro F1 on validation. They need far larger downloads and are harder to explain.
4. **Confidence cut-off:** the lowest one where accepted suggestions are at least 90% right on validation. We then report how many complaints go to a person.
5. **Every label is reported**, including the ones that do badly.

## Privacy

The text is public, but it describes real people's money troubles. It stays in the ignored `data/` folder. The repository holds totals and scores only, never a customer's words.

## Changes since writing

All of these were made before the test set was opened. The payment brands change came after the first model was scored on the validation month. The rest came before any model was scored.

| Date | Change | Why |
|---|---|---|
| 25 Dec 2026 | January and February 2025 are also reported separately. The headline stays both months together | Counts showed a surge in January: one company accounts for 5,813 of 6,027 overdraft complaints, and another for 2,687 of 3,423 deposit complaints. January is a stress test, February is a normal month |
| 25 Dec 2026 | Prepaid cards removed | Outside the scope in the business problem |
| 25 Dec 2026 | 30 samples read per unclear category, not 50 | Enough to apply the rule below |
| 25 Dec 2026 | Payment brands and two-word company names are also removed | The first model leaned on "federal" and "venmo". Found on validation, before the test was opened |
| 25 Dec 2026 | Rule for unclear categories: keep if at least 70% fit the planned label, move if at least 70% fit another single label, otherwise drop | Fixed before reading |

## What reading the unclear categories showed

An AI assistant read the opening of 30 complaints per category, from the training months only. No person has checked these verdicts yet.

| Category | Fit one label | Verdict |
|---|---|---|
| Can't close your account (bank) | 21 of 30 | Kept |
| Can't close your account (card) | 16 of 30 | Dropped |
| Can't use card to make purchases | 18 of 30 | Dropped |
| Problem using a debit or ATM card | 24 of 30 | Kept |
| Problem accessing account | 9 of 30 | Dropped |
| Trouble accessing funds in your mobile or digital wallet | 21 of 30 | **Moved** to Access and account blocks |
| Deposits and withdrawals | 8 of 30 | Dropped |
| Cashing a check | 9 of 30 | Dropped |
| Confusing or missing disclosures | 6 of 30 | Dropped |
| Problem with rewards from credit card | 14 of 30 | Dropped |

- **Category names mislead.** "Deposits and withdrawals", the largest, mixes held money, frozen accounts, cash machine errors and fraud.
- **Digital access has no usable examples left.** This model cannot suggest that label. A login complaint will be given another label or, ideally, low confidence.
- The categories with clear names were not read in advance, so some of their labels may be wrong too.
