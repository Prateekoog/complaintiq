# Assumptions and decisions

Facts with sources are in [01_industry_research.md](01_industry_research.md). This file holds what **we** chose.

## Decisions

| ID | Decision | Reason | Status |
|---|---|---|---|
| D01 | Keep internal escalation, FOS referral and overturn as separate fields | Different timing, causes and base rates | In use |
| D02 | Model D scores a complaint at close of the third business day, for cases still open | Simple cases have left by then, and only facts known at that point may be used | Proposed |
| D03 | **Remove final resolution time from the Module D features** | It is only known once the case closes, so using it leaks the future. Use age so far and time spent in the current step | Proposed change to the brief |
| D04 | Also exclude final interaction count, satisfaction score, upheld status and FOS fields from Module D | Same leakage reason. Count interactions up to scoring time only | Proposed |
| D05 | Use the 2027 COM001 categories as the base taxonomy, grouped to a workable number | The outgoing list is about to be replaced | In use, grouped to 12 labels |
| D06 | Store which complaint clock applies: 15 business days or 8 weeks | A payments case managed to 8 weeks would breach its limit | In use |
| D07 | Add a synthetic vulnerability flag, for outcome monitoring only | Firms must watch for groups with worse outcomes. It is not a Module D input without a separate fairness review | In use |
| D08 | Train and test the text classifier on real human-written complaints where possible | Text we generate ourselves is too easy to classify and would inflate results | In use. US text from the CFPB archive, see the [classifier plan](CLASSIFIER_PLAN.md) |
| D09 | Plant known issues, decoys and one ineffective fix in the synthetic data | Gives a ground truth, so we can measure misses and false alarms | Partly in use: one cause, three decoys. The useless fix is tested in simulation only |
| D10 | Do not store FOS decision text in the repository | Site terms | Agreed in Stage 1 draft |
| D11 | Use BERTopic, transformers or extra boosting libraries only if they beat a simpler option | Fewer models, better defended | Agreed in Stage 1 draft |
| D12 | Keep the project in `complaintiq/` so it can become its own repository | The current repository is a different project | Agreed in Stage 1 draft |
| D13 | For Module F, write down the expected effect (sudden step or gradual slope, and any delay) before analysing | Stops us choosing the shape that flatters the result | In use: a step, after six skipped weeks |
| D14 | Build a thin version first, then add models stage by stage | One complete, checked investigation is worth more than several unfinished models | In use |
| D15 | Link complaints to refunds by customer within 45 days, not by label or recorded process | Labels are broad and the process field is often blank or wrong | In use |
| D16 | Compare affected refunds with automatic refunds under £100 | Spot-checked refunds shared the queue. See [method notes](METHOD_NOTES.md) | In use, replaced the first design |
| D17 | Analysis code may not read the planted answers | Otherwise the result means nothing. Enforced by a test | In use |
| D18 | Exclude the CFPB category "Other transaction problem" | 95% of its 47,599 complaints are about two companies, which looks like a mass campaign | In use |
| D19 | Hold back 10 unclear categories until samples are read | Their names do not say what the problem was | Done: 2 kept, 1 moved, 7 dropped |
| D20 | Split text data by date and open the test set once | Matches real use and prevents tuning to the test | In use |
| D21 | Never store complaint text in the repository | Public, but about real people's money troubles | In use |
| D22 | No larger language model for now | Labels are noisy (an AI reader agreed with 61% of them), so we expect better labels to help more than a bigger model | In use |
| D23 | Find themes from rising phrases, not a topic model | It found 18 points more planted themes, and an analyst can see why each alarm fired | In use |
| D24 | Remove copied complaints first, but report how many there were | 79% of the January 2025 surge was copied text. It would drown everything else | In use |
| D25 | Set alarm levels by shuffling weeks, not by a textbook limit | Thousands of phrases are checked at once, so a normal significance level would raise constant false alarms | In use |
| D26 | Leave surge weeks out of what counts as normal | Otherwise ordinary words raise alarms once a surge ends. Added after the first real run showed this | In use |

## Assumptions

| ID | Assumption | Risk if wrong |
|---|---|---|
| A01 | A FOS referral rate near 5% of complaints is a sensible starting point for synthetic data | Class balance would be unrealistic. The estimate is rough |
| A02 | Internal escalation rates are not published, so any value we use is invented | Must never be quoted as an industry figure |
| A03 | US complaint text can stand in for UK text when testing the classification method | UK performance is unknown. State this in the model card |
| A04 | Work runs on an 8 GB Apple M1 with about 23 GB free disk | Limits embedding models and data size |
| A05 | Refund volumes, review capacity, fraud rates and the link from delay to complaints are invented | Effect sizes mean nothing outside this project |

## Change log

| Date | Change |
|---|---|
| 2026-12-25 | First version |
| 2026-12-25 | Theme detector built. D23 to D26 added |
| 2026-12-25 | Classifier planned before reading any text. D18 to D22 added, D08 settled |
| 2026-12-25 | Thin version built. D14 to D17 added, D16 after the first design failed its own test |
