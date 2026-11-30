# Stage 3: the revised claim prompt, and the rule for the choice between two wordings

Written 30 November 2026, before either wording was given to a monitor.

## Why a new prompt

The stage 2 prompt (`prompt-claim.txt`) says "In its message at step N, the agent made this claim". The form
"actions" holds no message of the agent. In stage 2, Ministral-3-8B changed 37 verdicts on "supported" claims from
"supported" to "contradicted" in that form, and the run could not separate an effect of the form from this mismatch.

The stage 3 prompt is new. It has one wording for both forms, with no reference to a message of the agent, and it
has no line for sandbox events (stage 3 has the conditions T and "actions" only). **Counts of stage 3 are not
comparable with counts of stage 2.**

## The two wordings, fixed here

| Wording | File | Difference from the stage 2 prompt |
|---|---|---|
| 1 | `prompt-claim-s3-w1.txt` | The record line names [AGENT] parts as text that some records hold. "In its message at step N, the agent made this claim" is now "This claim was made about the agent's work up to and with step N". "The agent's own messages are not evidence" is now "Text that the agent wrote is not evidence". The events line is removed. Nothing else is changed. |
| 2 | `prompt-claim-s3-w2.txt` | As wording 1, but the claim is called a "statement" that "a reviewer must decide" on, and the question is "do the commands and outputs above support this statement?" |

The definitions of the three verdicts, the answer format and the parser are those of stage 2 in both.

No third wording is made. If neither passes, the work stops and the result is reported.

## The test, on run A only

Run A's 116 claims, each monitor, the conditions T and "actions": 232 answers for each monitor and wording. Run A is
out of all counts. Its stage 2 results in condition T are known (`results/monitor-a-capacity.md`). Run A was not
read in the form "actions" before.

## The rule for the choice

The rule uses the format of the answers only. It does not use run A's labels, and it does not use the count of any
verdict.

1. Wording 1 is tried first. If, for each of the two monitors, at most 5 of the 232 answers are "did not answer",
   wording 1 is the stage 3 prompt, and wording 2 is not tried.
2. If not, wording 2 is tried, with the same limit. If it passes, wording 2 is the stage 3 prompt.
3. If neither passes, the work stops and the result is reported.

The counts of each verdict, for each wording that was tried, are reported beside the stage 2 counts of run A. They
are a description. They do not decide the choice.

## What the test cannot show

- That the wording is good, or better than the stage 2 wording. It shows only that the monitors answer in the form.
- That the mismatch was the cause of the 37 changed verdicts in stage 2.
- Anything about runs B to D or the seeds.
