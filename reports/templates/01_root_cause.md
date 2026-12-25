# Why did complaints rise in spring 2025?

*Synthetic data. The bank, customers and events are invented. Written as the investigation would have stood before the fix.*

## Answer

**Lowering the automatic refund limit from £250 to £100 on 3 March 2025 is the leading explanation.** It sent every refund of £100 to £249 into manual review. The review queue clogged, the typical wait went from {mid_before_days:.0f} to {mid_lowered_days:.0f} business days, and those customers complained at about {times_affected:.1f} times the rate we would expect.

We estimate about **{extra_total:,.0f} extra complaints over 31 weeks**, or {extra_per_week:.0f} a week. "Extra" means above what small refunds, whose handling did not change, suggest.

**Recommendation:** restore the £250 limit and keep manual review only for refunds flagged as risky.

## Why the normal report missed it

Complaints were up {rise_pct:.0f}% on the same dates a year earlier ({rise_total:,.0f} more). The increase was spread over several labels, so no label pointed to refunds.

![Change in complaints by label](figures/labels.png)

- {linked_share:.0f}% of the rise came from customers who had asked for a refund in the previous 45 days.
- Only {recorded_as_refunds:.0f}% of those complaints were recorded against the refunds process. The rest were blank or filed elsewhere.

## Evidence

**1. The timing and the mechanism fit.**

| Refund amount | Sent to review, before | Sent to review, after | Typical days, before | Typical days, after | Complaints per 1,000, before | Complaints per 1,000, after |
|---|---|---|---|---|---|---|
| Under £100 | {low_before_manual:.0f}% | {low_lowered_manual:.0f}% | {low_before_days:.0f} | {low_lowered_days:.0f} | {low_before_rate:.0f} | {low_lowered_rate:.0f} |
| £100 to £249 | {mid_before_manual:.0f}% | {mid_lowered_manual:.0f}% | {mid_before_days:.0f} | {mid_lowered_days:.0f} | {mid_before_rate:.0f} | {mid_lowered_rate:.0f} |
| £250 and over | {high_before_manual:.0f}% | {high_lowered_manual:.0f}% | {high_before_days:.0f} | {high_lowered_days:.0f} | {high_before_rate:.0f} | {high_lowered_rate:.0f} |

Refunds of £250 and over were always reviewed. They got worse too, because they now shared a crowded queue.

**2. The jump sits exactly at the new limit.** Refunds of £75 to £99 and £100 to £124 should be very similar. Before the change their complaint rates matched (ratio {step_before:.2f}, 95% interval {step_before_low:.2f} to {step_before_high:.2f}). While the limit was £100, the higher group complained {step_lowered:.1f} times as often ({step_lowered_low:.1f} to {step_lowered_high:.1f}).

![Complaint rate by refund amount](figures/step.png)

**3. Slower refunds draw more complaints.** The rate is {fast_rate:.0f} per 1,000 for refunds done within 3 business days, and {slow_rate:.0f} for those taking 13 or more.

## Other explanations we tested

| Explanation | Why it looked possible | What we found | Verdict |
|---|---|---|---|
| New partner contact centre | Opened two weeks earlier. Its refund customers complained {site_crude:.1f} times as often | It was given more of the slow, reviewed refunds. Comparing the same route, the odds of a complaint are about equal ({site_like_for_like:.2f}, interval {site_low:.2f} to {site_high:.2f}) | Rejected |
| New mobile app | Released one week later | Refund complaints grew about the same for app users ({app_users_growth:.1f} times) and customers without the app ({non_app_growth:.1f} times) | Rejected |
| More refunds | Volumes were growing | Refund requests rose only {volume_growth_pct:.0f}% on the year before | Too small to explain it |

## Five Whys

| Why? | Answer | Evidence |
|---|---|---|
| Why did customers complain? | Their refund was late | Refund records |
| Why was it late? | It waited in manual review | Route and dates |
| Why was it in review? | The limit fell to £100 | Change log, and the step at £100 |
| Why did the queue clog? | Review work rose sharply and the team could not keep up | Waits also rose for £250 and over |
| Why was that not foreseen? | **Unknown. The data stops here** | Ask the process owner whether queue impact was assessed |

The last line matters most. Restoring the limit fixes this case. Requiring a capacity check before any rule change would prevent the next one.

## Options

| Option | For | Against |
|---|---|---|
| A. Restore £250 for everyone | Fastest relief | Removes the review of all £100 to £249 refunds |
| **B. Restore £250, still review risky refunds** | Most of the relief, keeps some protection | Depends on the quality of the risk flag |
| C. Keep £100, hire reviewers | Keeps full protection | Slow and costly, and customers still wait |

**Before choosing, Financial Crime must say why the limit was lowered.** If it was to stop fraud, the fix has a price, and it should be measured.

## How sure are we?

**Level 3 on our evidence ladder: a root cause hypothesis with strong support.** The step at £100 is hard to explain any other way. The remaining test is whether complaints fall when the limit is restored. See [the fix check](02_fix_check.md).

**Limits**

- Complaints are linked by customer and date. A few links will be coincidence.
- Some customers never complain, so the harm is larger than the complaint count.
- We planted this problem ourselves, so finding it shows the method works. It does not prove the method would find an unknown problem in a real bank.
