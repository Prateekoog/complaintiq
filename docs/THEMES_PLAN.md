# Emerging themes plan

Written on 25 December 2026, **before any theme was searched for**. Changes after that go in the log at the bottom.

## The job

Each week, tell a complaints analyst what customers have started writing about, even when no existing label shows it.

It points to complaints worth reading. It does not say why they rose. On the project's [evidence ladder](02_business_problem.md) an alert is level 1, an observed pattern.

## The data

The same US complaints as the [classifier](CLASSIFIER_PLAN.md), with no new download. All categories are kept this time, because a new problem can appear anywhere. Copied complaints and company names are removed first, and so are month and day names, which rise every month for no useful reason.

## The method

1. Count how many complaints mention each word or pair of words this week, and in the 8 weeks before.
2. Score each phrase by how surprising its rise is (a likelihood ratio, so rare and common phrases are compared fairly).
3. Take the most surprising phrase. The complaints that mention it are one theme.
4. Set those complaints aside and look again, until nothing passes the alarm level.

Step 4 matters. Without it, one large surge hides everything else that week.

**Alarm level:** we shuffle complaints between weeks, which destroys any real trend, and record the highest score that chance produces. The level is set so chance raises about one false alarm every 26 weeks.

## What it must beat

| Method | Why it is here |
|---|---|
| Counting existing category labels | What a bank already has. The baseline fixed in the [business problem](02_business_problem.md) |
| Topic model (NMF, 40 topics) | The usual machine learning answer |
| Rising phrases | Our method |

All three get the same score formula, the same 8 weeks and their own alarm level at the same false alarm rate.

## The test

We need themes where we know the answer. So we take real complaints about one topic from November and December and slip them into 4 earlier weeks, on top of the normal flow.

- **Topics:** the 20 below, written before counting them. A topic is used if it has at least 120 complaints to plant and no single category holds more than half of them. The first three that qualify are for practice and are never scored.
- **Sizes:** 5, 10, 20 and 30 extra complaints a week, against a normal week of about 1,400.
- **Found** means an alarm within the 4 weeks where planted complaints make up at least half of the rise. The rule is the same for all three methods.
- **Hard version:** the words that define the topic are deleted from the planted complaints. Our method searches for phrases and our topics are defined by phrases, so the easy version favours us.

| # | Topic | Words that define it |
|---|---|---|
| 1 | Gift cards | gift card |
| 2 | Stolen or altered cheques | stolen, forged, washed, altered or counterfeit check |
| 3 | Mobile cheque deposit | mobile deposit, deposited by phone or app |
| 4 | Security codes | verification code, one-time code or password, two-factor |
| 5 | Changed phone number | new, old or changed phone number, SIM swap |
| 6 | Rental scams | apartment, landlord, rental |
| 7 | Job scams | job offer, fake job, remote job, employment scam |
| 8 | Cryptocurrency | bitcoin, crypto |
| 9 | Travel bookings | airline, flight, hotel, airbnb |
| 10 | Subscriptions | subscription, free trial |
| 11 | Deceased customers | deceased, passed away, probate |
| 12 | Balance transfers | balance transfer |
| 13 | Welcome bonuses | bonus |
| 14 | Cash machine errors | atm with dispense or cash |
| 15 | Wages | payroll, direct deposit |
| 16 | Automatic payments | autopay, automatic payment |
| 17 | Building work | contractor, roof, plumber |
| 18 | Older parents | my or elderly mother, father, parent |
| 19 | Identity documents | driver's license, passport, social security card |
| 20 | Wires | wire transfer, wired |

## Decisions fixed in advance

1. **Our method is worth it** only if it finds more planted themes than category labels, and the 95% interval for the difference stays above zero. Topics are redrawn for the interval, not single runs.
2. **Target:** at least 70% of themes found at 20 extra complaints a week.
3. The topic model replaces ours if it finds more.
4. The planted test is scored once, after practice. Then the detector runs once on the real weeks from November 2024 to February 2025.
5. No sentence embeddings or BERTopic. They need a download, and there is no evidence yet that we need them.

## What we already knew

This matters for the real run. While planning the classifier, and again today, we saw counts by company and category. So we already know that one company's complaints jumped in November 2024 and that January 2025 had a very large surge. Finding those is a check that the detector works. It is **not** a blind discovery.

## Privacy

As before: no complaint text in the repository. Reports show only words used in at least 10 complaints.

## Changes since writing

| Date | Change | When |
|---|---|---|
| 25 Dec 2026 | Decision 1 must hold on the hard version too. The first draft did not say which version counts | Before any topic was counted or scored |
| 25 Dec 2026 | Details filled in: 10 random draws for each topic and size. Normal weeks are 5 August to 27 October 2024, with planting in the last four | Same |
| 25 Dec 2026 | A topic needs 40 complaints to plant, not 120, and is tested at every size it can supply | After counting topics, before any score. Only 9 topics had 120, which left 6 to score |
| 25 Dec 2026 | The detector looks at this week alone **and** at the last 4 weeks together. The two views share one false alarm budget | During practice. Small themes were lost in the noise of a single week |
| 25 Dec 2026 | Surge weeks, over 1.5 times the usual volume, no longer count as normal | **After the first real run.** It ended with alarms on words like "card", because the surge had become normal. The planted test is unaffected: no week in it is a surge |
| 25 Dec 2026 | Each alarm shows how much of its text is copied, and an alarm counts as new only if its main word is new | After the first real run. Presentation only |

Results are in the [themes report](../reports/04_themes.md).
