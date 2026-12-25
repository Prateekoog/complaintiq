# Complaint classifier: model card

*Trained on real US complaints published by the CFPB. No customer's words appear in this repository.*

## In short

The model reads a complaint and suggests one of ten labels. It is clearly better than keyword rules, but it is **an assistant, not a replacement for a person**.

- Macro F1 is **{both_macro_f1:.2f}** (95% interval {f1_low:.2f} to {f1_high:.2f}). Keyword rules score {both_rules_macro_f1:.2f}.
- When it is confident, it is right {both_accuracy_when_accepted:.0%} of the time. That covers only **{both_accepted:.0%}** of complaints. The rest go to a person, with the two best suggestions.
- The right label is among those two suggestions {both_right_in_top_two:.0%} of the time.

**Recommendation:** use it to suggest labels to handlers. Do not use it to label complaints alone.

## Results on the test months

The test set was opened once, after every choice was fixed.

| | Complaints | Macro F1 | Keyword rules | Accuracy |
|---|---|---|---|---|
| January and February 2025, the headline | {both_complaints:,} | {both_macro_f1:.2f} | {both_rules_macro_f1:.2f} | {both_accuracy:.0%} |
| January only, a surge at a few companies | {jan_complaints:,} | {jan_macro_f1:.2f} | {jan_rules_macro_f1:.2f} | {jan_accuracy:.0%} |
| February only, a normal month | {feb_complaints:,} | {feb_macro_f1:.2f} | {feb_rules_macro_f1:.2f} | {feb_accuracy:.0%} |

The gain over keyword rules is {gain:.2f} ({gain_low:.2f} to {gain_high:.2f}), so it passes the rule set in the [plan](../docs/CLASSIFIER_PLAN.md).

![F1 by label](figures/classifier_labels.png)

| Label | Complaints | Of those suggested, share right | Of the real ones, share found | F1 |
|---|---|---|---|---|
{label_rows}

## Can the confidence be trusted?

Mostly, and it leans cautious.

| Model's confidence | Complaints | Average confidence | Actually right |
|---|---|---|---|
{calibration_rows}

Complaints at {cutoff:.2f} or above are accepted. That cut-off was chosen on December 2024 and still held afterwards.

## Why it is not better

**The labels are noisy.** Customers choose a category from a menu. An AI assistant labelled 100 complaints without seeing the customer's choice, using only the opening lines. It agreed with the customer 61% of the time (roughly 51% to 71%, given only 100 examples). The model agrees {both_accuracy:.0%} of the time. We expect better labels to help more than a bigger model, but we have not tested that.

**Some labels overlap.** "The bank reversed my payment by mistake" could be an error or a disputed transaction. Most mistakes fall between labels like these.

## Intended use

| Use it for | Do not use it for |
|---|---|
| Suggesting a label to a complaint handler | Deciding an outcome, a deadline or redress |
| Sorting a backlog for people to review | Acting on a complaint with no human check |
| Spotting themes across many complaints | Judging one customer |

## The model

- **Method:** TF-IDF word scores with logistic regression. Rare labels were given more weight in training.
- **Training data:** {train:,} complaints from August to November 2024. Choices were made on {valid:,} from December 2024.
- **Compared with:** naive Bayes and a linear SVM. Neither beat it on validation.
- **Removed first:** copied complaints, company names and payment brands, dollar amounts, and categories whose names proved misleading.

## Limits

1. **It misses more than half of financial difficulty complaints** (finds {fd_recall:.0%}). These customers may need help most, so this label needs its own safety check, such as a keyword search, and not the model alone.
2. **US text.** Performance on UK complaints is unknown. It would need UK examples before any use.
3. **No "Digital access" label.** The source categories were too mixed to learn from, so a login complaint will be given some other label.
4. **"General administration" is not reliable** (F1 {ga_f1:.2f}). It has few examples and little wording of its own.
5. **Bias has not been tested.** The data has no reliable customer characteristics beyond two optional tags. How well it serves people who write less fluent English is unknown and needs checking.
6. **No person has checked the labels yet.** The unclear categories and the 100 examples were read by an AI assistant.
7. **It will age.** Products and wording change, so accuracy needs rechecking on new complaints.

## Human oversight

- A person confirms every suggestion below the cut-off.
- A sample of accepted suggestions should be checked each month. If accuracy falls below 85%, stop accepting automatically.
- Handlers can always change the label, and changes should be saved as better training data.
