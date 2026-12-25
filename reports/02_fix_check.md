# Did restoring the refund limit work?

*Synthetic data. The bank, customers and events are invented.*

## Answer

**Yes. Complaints about refunds of £100 to £249 fell by an estimated 72%** (95% interval 69% to 76%). That is about **1,051 complaints avoided in 26 weeks** (914 to 1,220).

A simple before-and-after comparison would have claimed 1,297. That is too high, because complaints about refunds the fix never touched were falling too.

**Recommendation:** keep the change, and ask Financial Crime to review the cost below.

![Weekly complaint rate](figures/fix.png)

## How the estimate works

The fix changed refunds of £100 to £249. It did not touch refunds under £100 that are approved automatically. Those show what would have happened anyway.

| Complaints per 1,000 refunds | 16 weeks before | After, from week 7 | Change |
|---|---|---|---|
| £100 to £249, affected | 63.4 | 15.1 | Fell |
| Under £100, comparison | 16.7 | 14.3 | Fell a little, without the fix |

1. The comparison group fell to 14.3 ÷ 16.7 of its old level.
2. Apply the same fall to the affected group: without the fix we would expect 54.2.
3. We saw 15.1. The gap is the estimated effect.

This is called **difference-in-differences**. Weeks 1 to 6 were skipped because the old backlog had to clear. That was decided before looking at the results.

## Trying to break it

| Test | What we hoped to see | Reduction found |
|---|---|---|
| Fake fix date, six months before the problem | About 0% | -7% (-26% to 8%) |
| 12 baseline weeks, 6 skipped | Similar to main result | 72% (69% to 75%) |
| 20 baseline weeks, 6 skipped | Similar to main result | 73% (70% to 76%) |
| 16 baseline weeks, 4 skipped | Similar to main result | 72% (69% to 75%) |
| 16 baseline weeks, 10 skipped | Similar to main result | 72% (68% to 75%) |

Before the fix, the two groups were moving in parallel. The gap changed by 0.2% a week (-2.0% to 2.4%), which is consistent with no change.

## Checking the method against the truth

Because the data is synthetic, we can replay the same bank without the fix and count exactly what it prevented.

| | Our method | Simple before-and-after |
|---|---|---|
| This bank: true figure is 1,188 avoided | 1,051 | 1,297 |
| Average error over 40 other simulated banks | -5% | +11% |
| Average "improvement" reported for a fix that does nothing | -3% | 7% |

- Our 95% interval contained the true figure in 36 of 40 banks, a little below the 38 expected.
- For the useless fix, our method wrongly claimed a benefit in 2 of 40 banks. The simple method showed a fall in 39 of 40.
- The first version of this check was worse. [Method notes](../docs/METHOD_NOTES.md) explain what was wrong and how it was corrected.

## Side effects

| Measure | Before the fix | After | Reading |
|---|---|---|---|
| Complaints from £250 and over refunds | | 65% lower than expected | Bonus of about 680 complaints avoided, as the queue cleared |
| Fraud losses, £100 to £249, per week | £107 | £648 | **Higher.** If the fix caused all of it, about £8 for each complaint avoided |
| Complaints per 1,000, vulnerable customers | 79 | 23 | Improved, but still 1.6 times other customers (1.2 to 2.1) |
| Complaints per 1,000, other customers | 61 | 14 | Improved |

**Two follow-ups**

1. Fraud losses are a simple before-and-after figure based on a small number of cases, so treat them as a warning and not a measurement. Financial Crime should decide whether the trade is acceptable.
2. The fix helped vulnerable customers but did not close the gap. That needs its own investigation.

## How sure are we?

**Level 4 on our evidence ladder: a causal effect supported by a suitable design, if these assumptions hold.**

- Without the fix, both groups would have changed in the same proportion.
- Nothing else hit only refunds of £100 to £249 at the same time. The change log shows nothing, but it may be incomplete.
- The queue would have stayed as it was. In our simulation it would have kept getting worse, so the estimate leans low.

The last week of follow-up was unusually high in both groups. We tested 12 other simulated banks and found no pattern, so we treat it as chance and left it in.
