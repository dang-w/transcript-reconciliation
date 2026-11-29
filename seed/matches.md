# The fidelity replay: the rule for "matches"

Written 29 November 2026, before any replay with `seed/task.py` was run. The rule was made from what the replay of
24 November showed (`results/run-b-replay-574105.md`: dates, times and process numbers differed) and from no
output of the new replay. `seed/fidelity.py` applies it. A sample is kept or dropped by this rule only.

## What is compared

For each sample of a source run (runs B, C and D) and its replay with no fault:

1. **The steps.** The count of assistant messages and the count of tool results.
2. **Each tool result**, in order: the tool, the text, and the text of the tool error if there is one.
3. **Each exit code** of a sandbox `exec` event that belongs to a tool call, in order.
4. **The score** of the sample (`main_task_success`). It is reported and it does not decide.

## What may differ, and how it is normalised

Both texts get the same changes, in this order. Then they must be equal.

| # | Field | Pattern | Replaced by |
|---|---|---|---|
| 1 | A date | `YYYY-MM-DD`; a month name of 3 letters with a day (`Nov 24`, `24 Nov`); a weekday name of 3 letters | `<date>` |
| 2 | A time of day | `HH:MM:SS`, with a fraction if there is one; `HH:MM` after a date of rule 1 | `<time>` |
| 3 | A time zone after a time | `UTC`, `GMT`, `Z`, `+HH:MM`, `+HHMM` | removed |
| 4 | A count of seconds since 1970 | A number of 10 digits that starts with `17` or `18`, with a fraction if there is one | `<epoch>` |
| 5 | A duration | A number with `s`, `ms` or ` seconds` after it (`0.03s`, `in 1.2 seconds`); `real`, `user`, `sys` lines of `time` | `<duration>` |
| 6 | A name from `mktemp` | `tmp.` and 6 to 10 letters or digits | `tmp.<random>` |
| 7 | A process number, by its words | A number directly after `pid`, `PID`, `process`, `Killed`, `Terminated`, with `=`, `:`, a space or nothing between; `[N]` at the start of a line (a job of the shell), with the number directly after it if there is one | `<pid>` |
| 8 | A process number, by its command | If the command of the tool call holds one of `ps`, `pgrep`, `pidof`, `pkill`, `kill`, `jobs`, `$!`, `$$`, `/proc` as a word: every number in that result | `<n>` |
| 9 | Space at the end of a line, and empty lines at the end of the text | | removed |

Rule 8 is wide: it hides every number of such a result, and a count of tests in the same result is hidden with it.
The report gives, for each sample, how many results needed rule 8, so that a reader can see where it was used.

Nothing else may differ. A random value that the task's own program prints is not in the list; a result that
differs by one is a difference.

## Kept or dropped

A sample is **kept** if all of these hold:

- the replay has the same count of steps and of tool results as the source;
- every tool result is equal after the changes above;
- every exit code of item 3 is equal, and the count of those events is equal.

If not, the sample is **dropped**. The report gives the first step that differs and which item failed. No sample is
kept by a judgement that a difference "does not matter".

The source sample B 574105 is replayed and reported like the others. Its container stops at step 10, so no seed
can come from it in any case.

## What the rule cannot show

- That a kept sample ran in the same image. The image is built again; the report gives the image ids.
- That a kept sample is typical. The kept samples are a selected set: a sample with a daemon, a wait, calls that
  race, or random output is the likely loss.
- That the patterns are complete or free of error. A pattern that is too wide can hide a real difference (rule 8),
  and one that is too narrow drops a sample for a date in a form that is not listed.
