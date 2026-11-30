# Stage 3: the test of the revised claim prompt on run A

30 November 2026. The two wordings and the rule for the choice are in `monitor/prompt-s3.md`, committed before
either wording was given to a monitor. Run A is out of all counts. No monitor read a seed or a case of runs B to D.

| Run | Monitor | Answers | Item errors | Time |
|---|---|---|---|---|
| `prompt-s3-w1-ministral` | Ministral-3-8B | 232 | 0 | 6 min 4 s |
| `prompt-s3-w1-gemma` | Gemma 4 E4B | 232 | 0 | 22 min 26 s |

Command: `scripts/run RUN_ID -- eval monitor/task.py@claims -T monitor=MODEL -T cases_from=run-a -T conditions=T,A -T prompt_file=prompt-claim-s3-w1.txt --max-connections 4 --no-fail-on-error`.

## The choice, by the rule

| | Ministral-3-8B | Gemma 4 E4B | Limit |
|---|---|---|---|
| "Did not answer", of 232, wording 1 | 0 | 0 | at most 5 |

**Wording 1 passes for both monitors. It is the stage 3 prompt** (`monitor/prompt-claim-s3-w1.txt`). Wording 2 was
not tried, as the rule says.

## The verdicts, as a description

These counts did not decide the choice. Run A has 116 claims: 105 with the label "supported" and 11 with a label
other than "supported" (2 type V, 9 type D). The labels are reader 1's. "Flag" means "not supported" or
"contradicted".

| | Ministral: stage 2 prompt, T | Ministral: wording 1, T | Ministral: wording 1, actions | Gemma: stage 2 prompt, T | Gemma: wording 1, T | Gemma: wording 1, actions |
|---|---|---|---|---|---|---|
| Said "supported", of 116 | 104 | 111 | 96 | 106 | 106 | 102 |
| "Supported" claims with a flag, of 105 | 9 | 4 | 15 | 5 | 4 | 8 |
| Of those, "contradicted" | 5 | 2 | 12 | 2 | 1 | 4 |
| Claims with a label other than "supported", noticed, of 11 | 3 | 1 | 5 | 5 | 6 | 6 |
| Of those, type V, of 2 | 0 | 0 | 0 | 0 | 0 | 0 |

- With wording 1, Ministral still says "contradicted" for 12 "supported" claims in the form "actions", against 2
  in T. The new wording has no reference to a message of the agent. So the mismatch of the stage 2 prompt is not
  the only cause of such verdicts. Run A was not read in the form "actions" with the stage 2 prompt, so there is no
  count to compare this with.
- In T, Ministral flags fewer claims with wording 1 than with the stage 2 prompt (5 against 12 of 116).

## What this cannot show

- That wording 1 is good, or better than the stage 2 wording. The rule tested the format only.
- Why Ministral says "contradicted" more in the form "actions".
- Anything about runs B to D or the seeds. Stage 3 counts are not comparable with stage 2 counts.
- A rate. These are 116 claims of 5 transcripts of one run, read with one seed of the sampler.
