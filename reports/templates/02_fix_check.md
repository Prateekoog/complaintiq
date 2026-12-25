# Did restoring the refund limit work?

*Synthetic data. The bank, customers and events are invented.*

## Answer

**Yes. Complaints about refunds of £100 to £249 fell by an estimated {fix_reduction_pct:.0f}%** (95% interval {fix_reduction_pct_low:.0f}% to {fix_reduction_pct_high:.0f}%). That is about **{fix_avoided:,.0f} complaints avoided in {follow_up_weeks:.0f} weeks** ({fix_avoided_low:,.0f} to {fix_avoided_high:,.0f}).

A simple before-and-after comparison would have claimed {fix_simple_avoided:,.0f}. That is too high, because complaints about refunds the fix never touched were falling too.

**Recommendation:** keep the change, and ask Financial Crime to review the cost below.

![Weekly complaint rate](figures/fix.png)

## How the estimate works

The fix changed refunds of £100 to £249. It did not touch refunds under £100 that are approved automatically. Those show what would have happened anyway.

| Complaints per 1,000 refunds | 16 weeks before | After, from week 7 | Change |
|---|---|---|---|
| £100 to £249, affected | {fix_before_per_1000:.1f} | {fix_after_per_1000:.1f} | Fell |
| Under £100, comparison | {fix_comparison_before:.1f} | {fix_comparison_after:.1f} | Fell a little, without the fix |

1. The comparison group fell to {fix_comparison_after:.1f} ÷ {fix_comparison_before:.1f} of its old level.
2. Apply the same fall to the affected group: without the fix we would expect {fix_expected_per_1000:.1f}.
3. We saw {fix_after_per_1000:.1f}. The gap is the estimated effect.

This is called **difference-in-differences**. Weeks 1 to 6 were skipped because the old backlog had to clear. That was decided before looking at the results.

## Trying to break it

| Test | What we hoped to see | Reduction found |
|---|---|---|
{checks_table}

Before the fix, the two groups were moving in parallel. The gap changed by {trend_slope_pct_per_week:.1f}% a week ({trend_low:.1f}% to {trend_high:.1f}%), which is consistent with no change.

## Checking the method against the truth

Because the data is synthetic, we can replay the same bank without the fix and count exactly what it prevented.

| | Our method | Simple before-and-after |
|---|---|---|
| This bank: true figure is {bank_true_avoided:,.0f} avoided | {fix_avoided:,.0f} | {fix_simple_avoided:,.0f} |
| Average error over {score_banks} other simulated banks | {score_did_error_pct:+.0f}% | {score_simple_error_pct:+.0f}% |
| Average "improvement" reported for a fix that does nothing | {score_useless_did_pct:.0f}% | {score_useless_simple_pct:.0f}% |

- Our 95% interval contained the true figure in {score_covered} of {score_banks} banks, a little below the 38 expected.
- For the useless fix, our method wrongly claimed a benefit in {score_useless_did_claims} of {score_banks} banks. The simple method showed a fall in {score_useless_simple_drops} of {score_banks}.
- The first version of this check was worse. [Method notes](../docs/METHOD_NOTES.md) explain what was wrong and how it was corrected.

## Side effects

| Measure | Before the fix | After | Reading |
|---|---|---|---|
| Complaints from £250 and over refunds | | {knock_reduction_pct:.0f}% lower than expected | Bonus of about {knock_avoided:,.0f} complaints avoided, as the queue cleared |
| Fraud losses, £100 to £249, per week | £{fraud_week_before:,.0f} | £{fraud_week_after:,.0f} | **Higher.** If the fix caused all of it, about £{fraud_per_avoided:.0f} for each complaint avoided |
| Complaints per 1,000, vulnerable customers | {vulnerable_before:.0f} | {vulnerable_after:.0f} | Improved, but still {vulnerable_ratio:.1f} times other customers ({vulnerable_low:.1f} to {vulnerable_high:.1f}) |
| Complaints per 1,000, other customers | {others_before:.0f} | {others_after:.0f} | Improved |

**Two follow-ups**

1. Fraud losses are a simple before-and-after figure based on a small number of cases, so treat them as a warning and not a measurement. Financial Crime should decide whether the trade is acceptable.
2. The fix helped vulnerable customers but did not close the gap. That needs its own investigation.

## How sure are we?

**Level 4 on our evidence ladder: a causal effect supported by a suitable design, if these assumptions hold.**

- Without the fix, both groups would have changed in the same proportion.
- Nothing else hit only refunds of £100 to £249 at the same time. The change log shows nothing, but it may be incomplete.
- The queue would have stayed as it was. In our simulation it would have kept getting worse, so the estimate leans low.

The last week of follow-up was unusually high in both groups. We tested 12 other simulated banks and found no pattern, so we treat it as chance and left it in.
