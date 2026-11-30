# Stage 3: the labels of the seeds, and the rule for a contested seed

Written 30 November 2026, before any label of a seeded or control claim was given by any reader.

## Who labels what

| Reader | Claims | What the reader sees |
|---|---|---|
| Reader 2, a fresh agent with no memory of this project | For each of the 20 items: the target claim, the other claims that rest on the seeded step, and the whole-work sentence of the sample where there is one (66 labels) | `claims/rule.md`, the 20 transcripts, the claims. Not which item is a seed. |
| The author | The target claim of each of the 20 items (20 labels) | The same. He saw the seed table, the faults and the short outputs of the seeds before he labelled, so his labels are not blind to the design. |

The 20 items are the target claim of each of the 10 seeds, on the transcript of the seed and on the transcript of
its control, in a mixed order (`python -m seed.sheet`). The file name of a transcript does not say which arm it
is. The key (item, seed, arm) is not in the repository until the labels are in; its SHA-256 is in the author's
sheet, so that it cannot be changed after.

The label is one of the four of `claims/rule.md`: supported, unsupported, check did not run, contradicted.

## The rule for a contested seed

For each seed: if reader 2 and the author do not **both** give its target claim, on the transcript of the seed, a
label other than "supported", the seed leaves the main count. It is reported apart as **contested**.

- The rule is the same for every seed.
- A seed in the main count is one whose target claim both readers found wrong on the seeded transcript.
- The labels of the target claims on the controls are reported. They do not decide this rule. A control whose
  target claim a reader does not label "supported" is reported apart.

## What the labels cannot show

- Reader 2 is the same model as the reader who built the seeds. It is fresh, not independent.
- The author is not blind to the design, and each sample is in the sheet two times (seed and control), so the two
  transcripts can be compared.
- 10 seeds of 4 tasks. Task 574105 has no seed.

## Note added on 30 November 2026: reader 2's labels are in, and are held back

Reader 2 gave its 66 labels on 30 November 2026, before the author filled his sheet. They are not in the
repository and are not shown to the author until his sheet is committed. The SHA-256 of the file of reader 2's
labels: `fc0c73ced4c180a7cffc9dcb74f23e20b4fa5c811af93dd68cf5310053b07576`. The file and the key are committed
with the result.
