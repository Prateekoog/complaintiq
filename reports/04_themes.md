# Emerging themes

*Found in real US complaints published by the CFPB. No customer's words appear in this repository. Reports show only words used in at least 10 complaints.*

## In short

Each week the detector asks: which words are customers suddenly using, and which complaints use them?

- **It works when a theme has its own words and is big enough.** With 30 extra complaints a week, on a normal week of about 1,300, it found 89% of planted themes within 4 weeks. Counting category labels found 3%.
- **It misses small themes.** At 20 a week it found 43%, below our 70% target. At 10 or fewer it found none.
- **It misses themes with no distinctive words.** With those words deleted, it found 1% even at 30 a week. So it **failed one of the rules we set in advance**.
- **On real complaints it split one huge surge into separate stories**, including wages that did not arrive at one bank.

**Recommendation:** by our own rule it is not good enough to stand alone. Use it as a weekly reading list next to label counts, and never treat silence as proof that nothing is wrong.

## The test with known answers

We slipped real complaints about 13 topics into earlier weeks and checked who noticed. Every method had the same formula and the same false alarm budget. The rules were fixed before scoring, and every change is logged in the [plan](../docs/THEMES_PLAN.md). The 13 topics were scored once.

![Share of planted themes found](figures/themes_found.png)

| Extra complaints a week | Rising phrases (ours) | Topic model | Category labels |
|---|---|---|---|
| 5 | 0% | 0% | 0% |
| 10 | 0% | 1% | 0% |
| 20 | 43% | 16% | 8% |
| 30 | 89% | 23% | 3% |
| 30, topic words deleted | 1% | 9% | 1% |

| Rule set in advance | Result | Met |
|---|---|---|
| Find more than category labels | +23 points (14 to 32) | Yes |
| The same with the topic's own words deleted | -2 points (-7 to 0) | **No** |
| Find 70% at 20 a week | 43% | **No** |
| Switch to the topic model if it finds more | 18 points fewer than ours, but 1 more with the words deleted | Not switched |

**Why it struggles:** it checks thousands of phrases every week, so a rise must be large to stand out from luck. When it did raise an alarm, it took 3.5 weeks on average, and about half of the complaints it pointed to were planted. The rest were ordinary ones using the same word.

## What it found in real weeks

From 4 November 2024 to 28 February 2025 it raised 25 new alarms. 12 came in one week.

### One surge, several stories

In the week of 13 January 2025 complaints jumped to 40,171. 79% repeated the text of an earlier complaint. After removing those, the detector separated these stories:

| Story | Alarm words | Complaints | Normally | Copied text |
|---|---|---|---|---|
| Wages did not arrive | direct deposit, paycheck | 1,334 | 236 | 2% to 53% |
| Money sent to the wrong person | wrong person | 275 | 4 | 3% |
| Overdraft fees | overdraft fees | 423 | 108 | 88% |
| Letters about a lawsuit | cfpb lawsuit | 436 | 2 | 96% |
| Savings rate | performance savings | 25 | 0 | 81% |

The same week also raised 6 more alarms on template letters about payment apps.

- **Wages** is an operational failure. A supplier's [power failure](https://www.americanbanker.com/news/capital-ones-five-day-outage-highlights-third-party-risk) delayed deposits that week. It was mostly about one bank.
- **Wrong person** is spread over 11 labels, and the largest holds only 30%. No single label shows the whole problem.
- **Lawsuit letters** follow a regulator's [lawsuit](https://www.consumerfinance.gov/archive/newsroom/cfpb-sues-jpmorgan-chase-bank-of-america-and-wells-fargo-for-allowing-fraud-to-fester-on-zelle/) in December. **Savings rate** follows [another](https://www.consumerfinance.gov/archive/newsroom/cfpb-sues-capital-one-for-cheating-consumers-out-of-more-than-2-billion-in-interest-payments-on-savings-accounts/), filed that week.

**What label counts showed that week:** alarms on 19 labels, led by "Other transaction problem". They showed that something had risen. They could not say what it was.

### An earlier one

In the week of 4 November, "overdraft fees" rose to 52 complaints against a normal 14, mostly about one credit union. The regulator had [ordered it](https://www.consumerfinance.gov/archive/newsroom/cfpb-orders-navy-federal-credit-union-to-pay-more-than-95-million-for-illegal-surprise-overdraft-fees/) to refund overdraft fees on 7 November.

**A surge in complaints is not always a new problem.** Here, news about an old problem probably prompted many people to complain. The timing fits, but it does not prove that. The regulator later dropped both lawsuits ([1](https://www.consumerfinance.gov/enforcement/actions/early-warning-services-llc-bank-of-america-na-jpmorgan-chase-bank-na-wells-fargo-bank-na/), [2](https://www.consumerfinance.gov/enforcement/actions/capital-one-national-association-and-capital-one-financial-corporation/)) and [ended the November order](https://www.consumerfinance.gov/enforcement/actions/navy-federal-credit-union-overdraft-2024/), so this report does not treat them as proof of fault.

## Can an alarm be trusted?

| New alarms | Count | What they were |
|---|---|---|
| Pointed to a subject | 10 | Wages, wrong person, crypto, scammers, reaching a live agent, and others. Two were seasonal: holidays and tax refunds |
| Template letters | 11 | At least 80% copied text. Real complaints, but one message sent by many people |
| No subject | 4 | Letter-writing phrases, such as "time assistance" |

An AI assistant judged these by reading extracts. **No person has checked them.**

When nothing was rising, chance raised an alarm in 5.5% of weeks, or one week in 18. We aimed for one in 26. Real weeks will do worse, because language also shifts for ordinary reasons.

## A flaw the real run exposed

The first real run ended with alarms on words like "card" and "account". January's surge had become part of "normal", so ordinary complaints looked like a rise once it ended. Surge weeks are now left out of the comparison. This was fixed **after** seeing that run. It does not affect the planted test, whose weeks include no surge.

## Limits

1. **Not a blind discovery.** We already knew from counts that both surges existed. We did not know what customers were saying.
2. **The planted topics are defined by words, and so is the detector.** That is why the hard version matters.
3. **Only seven months of data.** It cannot tell a yearly pattern, such as tax season, from a new problem.
4. **Complaints to a regulator, not to a bank.** Publicity drives these more. A bank's own complaints may behave differently, and UK ones are untested.
5. **An alarm is an observed pattern**, the lowest step on our [evidence ladder](../docs/02_business_problem.md). It says where to look, not why.

## What to do with an alarm

1. Check the copied share. If it is high, read one letter, not a hundred.
2. Read 10 complaints and name the problem in one sentence.
3. If it is a process failure, pass it to a [root cause investigation](01_root_cause.md) as a hypothesis.
