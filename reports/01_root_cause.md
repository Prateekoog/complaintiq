# Why did complaints rise in spring 2025?

*Synthetic data. The bank, customers and events are invented. Written as the investigation would have stood before the fix.*

## Answer

**Lowering the automatic refund limit from £250 to £100 on 3 March 2025 is the leading explanation.** It sent every refund of £100 to £249 into manual review. The review queue clogged, the typical wait went from 2 to 14 business days, and those customers complained at about 3.5 times the rate we would expect.

We estimate about **1,924 extra complaints over 31 weeks**, or 62 a week. "Extra" means above what small refunds, whose handling did not change, suggest.

**Recommendation:** restore the £250 limit and keep manual review only for refunds flagged as risky.

## Why the normal report missed it

Complaints were up 15% on the same dates a year earlier (2,588 more). The increase was spread over several labels, so no label pointed to refunds.

![Change in complaints by label](figures/labels.png)

- 74% of the rise came from customers who had asked for a refund in the previous 45 days.
- Only 58% of those complaints were recorded against the refunds process. The rest were blank or filed elsewhere.

## Evidence

**1. The timing and the mechanism fit.**

| Refund amount | Sent to review, before | Sent to review, after | Typical days, before | Typical days, after | Complaints per 1,000, before | Complaints per 1,000, after |
|---|---|---|---|---|---|---|
| Under £100 | 2% | 2% | 2 | 2 | 16 | 17 |
| £100 to £249 | 0% | 100% | 2 | 14 | 16 | 59 |
| £250 and over | 100% | 100% | 4 | 14 | 22 | 57 |

Refunds of £250 and over were always reviewed. They got worse too, because they now shared a crowded queue.

**2. The jump sits exactly at the new limit.** Refunds of £75 to £99 and £100 to £124 should be very similar. Before the change their complaint rates matched (ratio 0.95, 95% interval 0.80 to 1.13). While the limit was £100, the higher group complained 3.4 times as often (2.9 to 4.0).

![Complaint rate by refund amount](figures/step.png)

**3. Slower refunds draw more complaints.** The rate is 16 per 1,000 for refunds done within 3 business days, and 62 for those taking 13 or more.

## Other explanations we tested

| Explanation | Why it looked possible | What we found | Verdict |
|---|---|---|---|
| New partner contact centre | Opened two weeks earlier. Its refund customers complained 1.7 times as often | It was given more of the slow, reviewed refunds. Comparing the same route, the odds of a complaint are about equal (1.02, interval 0.95 to 1.10) | Rejected |
| New mobile app | Released one week later | Refund complaints grew about the same for app users (1.9 times) and customers without the app (1.9 times) | Rejected |
| More refunds | Volumes were growing | Refund requests rose only 4% on the year before | Too small to explain it |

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
