# Complaint classifier: model card

*Trained on real US complaints published by the CFPB. No customer's words appear in this repository.*

## In short

The model reads a complaint and suggests one of ten labels. It is clearly better than keyword rules, but it is **an assistant, not a replacement for a person**.

- Macro F1 is **0.55** (95% interval 0.54 to 0.57). Keyword rules score 0.32.
- When it is confident, it is right 91% of the time. That covers only **18%** of complaints. The rest go to a person, with the two best suggestions.
- The right label is among those two suggestions 79% of the time.

**Recommendation:** use it to suggest labels to handlers. Do not use it to label complaints alone.

## Results on the test months

The test set was opened once, after every choice was fixed.

| | Complaints | Macro F1 | Keyword rules | Accuracy |
|---|---|---|---|---|
| January and February 2025, the headline | 14,573 | 0.55 | 0.32 | 61% |
| January only, a surge at a few companies | 9,506 | 0.54 | 0.33 | 61% |
| February only, a normal month | 5,067 | 0.57 | 0.31 | 63% |

The gain over keyword rules is 0.23 (0.21 to 0.24), so it passes the rule set in the [plan](../docs/CLASSIFIER_PLAN.md).

![F1 by label](figures/classifier_labels.png)

| Label | Complaints | Of those suggested, share right | Of the real ones, share found | F1 |
|---|---|---|---|---|
| Price, fees and charges | 2,668 | 76% | 77% | 0.77 |
| Disputed transactions | 4,113 | 74% | 66% | 0.70 |
| Lending decisions | 229 | 61% | 72% | 0.66 |
| Information provided | 488 | 61% | 65% | 0.63 |
| Fraud and scams | 2,419 | 59% | 59% | 0.59 |
| Access and account blocks | 1,533 | 52% | 63% | 0.57 |
| Financial difficulties | 82 | 59% | 46% | 0.52 |
| Errors or instructions missed | 2,231 | 44% | 42% | 0.43 |
| Delays | 661 | 36% | 49% | 0.41 |
| General administration | 149 | 29% | 20% | 0.24 |

## Can the confidence be trusted?

Mostly, and it leans cautious.

| Model's confidence | Complaints | Average confidence | Actually right |
|---|---|---|---|
| Up to 0.30 | 1,918 | 25% | 34% |
| 0.30 to 0.50 | 5,084 | 40% | 47% |
| 0.50 to 0.70 | 3,317 | 59% | 67% |
| 0.70 to 0.90 | 2,767 | 80% | 83% |
| Above 0.90 | 1,487 | 95% | 95% |

Complaints at 0.82 or above are accepted. That cut-off was chosen on December 2024 and still held afterwards.

## Why it is not better

**The labels are noisy.** Customers choose a category from a menu. An AI assistant labelled 100 complaints without seeing the customer's choice, using only the opening lines. It agreed with the customer 61% of the time (roughly 51% to 71%, given only 100 examples). The model agrees 61% of the time. We expect better labels to help more than a bigger model, but we have not tested that.

**Some labels overlap.** "The bank reversed my payment by mistake" could be an error or a disputed transaction. Most mistakes fall between labels like these.

## Intended use

| Use it for | Do not use it for |
|---|---|
| Suggesting a label to a complaint handler | Deciding an outcome, a deadline or redress |
| Sorting a backlog for people to review | Acting on a complaint with no human check |
| Spotting themes across many complaints | Judging one customer |

## The model

- **Method:** TF-IDF word scores with logistic regression. Rare labels were given more weight in training.
- **Training data:** 16,785 complaints from August to November 2024. Choices were made on 4,666 from December 2024.
- **Compared with:** naive Bayes and a linear SVM. Neither beat it on validation.
- **Removed first:** copied complaints, company names and payment brands, dollar amounts, and categories whose names proved misleading.

## Limits

1. **It misses more than half of financial difficulty complaints** (finds 46%). These customers may need help most, so this label needs its own safety check, such as a keyword search, and not the model alone.
2. **US text.** Performance on UK complaints is unknown. It would need UK examples before any use.
3. **No "Digital access" label.** The source categories were too mixed to learn from, so a login complaint will be given some other label.
4. **"General administration" is not reliable** (F1 0.24). It has few examples and little wording of its own.
5. **Bias has not been tested.** The data has no reliable customer characteristics beyond two optional tags. How well it serves people who write less fluent English is unknown and needs checking.
6. **No person has checked the labels yet.** The unclear categories and the 100 examples were read by an AI assistant.
7. **It will age.** Products and wording change, so accuracy needs rechecking on new complaints.

## Human oversight

- A person confirms every suggestion below the cut-off.
- A sample of accepted suggestions should be checked each month. If accuracy falls below 85%, stop accepting automatically.
- Handlers can always change the label, and changes should be saved as better training data.
