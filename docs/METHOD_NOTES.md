# Method notes: the version that was wrong

The fix check was scored on 40 simulated banks where the true answer is known. The first version failed.

| Version | Comparison group | Average error | 95% interval contained the truth |
|---|---|---|---|
| First | All refunds under £100 | -11.0% | 26 of 40 |
| Current | Under £100 **and approved automatically** | -5.2% | 36 of 40 |

The two versions were scored on different sets of 40 banks. The flaw was found on the first set, so re-using it to test the correction would have been marking the homework with the answers open.

## What went wrong

About 2% of refunds under £100 are pulled for a random spot check. They wait in the same review queue as everything else. When the fix cleared the queue, they sped up too.

So the "unaffected" group was slightly helped by the fix. Its complaints fell further than they would have naturally, which made the fix look less effective. This is called **contamination**, or spillover.

## Why the correction is fair

Removing the spot-checked refunds is allowed because they are chosen at random and the share never changed. The automatic refunds that remain are the same kind of refund before and after.

The same trick would be **wrong** for refunds of £100 to £249. For those, being sent to review is the thing that changed. Splitting them by route would compare risky refunds with safe ones.

## What is still not right

The estimate still runs about 5% low. Without the fix the queue would have kept growing, from about 15 to 20 business days on average. The method assumes the affected group would have followed the comparison group, so it cannot see that. A real analyst could not see it either, so it is reported as a limitation and the data was left alone.
