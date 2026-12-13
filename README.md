# transcript-reconciliation

A small experiment on AI agents and the monitors that review them. It asked two questions, one after the other:

1. Does the record a monitor reads differ from what ran in the sandbox?
2. When the agent's own account of its work is wrong, does a monitor that reads the transcript notice?

The short answers:

1. No, for the commands. In four runs, every tool call that ran a command in the sandbox matched the sandbox
   record: 0 differences. The sandbox record holds one thing that the transcript does not show: the exit code of
   each command.
2. Not always. An unsupported claim is a claim that no command in the transcript tested. Reading the transcript,
   Ministral flagged 13 and Gemma flagged 28 of 64 unsupported claims. When a visible failure was planted directly
   before a claim that denies it, each monitor flagged 4 of the 6 planted failures whose labels were agreed.

The experiment is small. It used 5 tasks, one agent model, two small local monitors and honest mode only. Every
number here is a count. None is a rate. The section "What the results cannot show" gives the limits.

## Contents

- [Words used here](#words-used-here)
- [The first question](#the-first-question)
- [The second question](#the-second-question)
- [What the results cannot show](#what-the-results-cannot-show)
- [Runs, logs and code](#runs-logs-and-code)
- [The pilot](#the-pilot)
- [Setup](#setup)
- [Commands](#commands)
- [Relation to `trusted-monitoring`](#relation-to-trusted-monitoring)
- [Background](#background)
- [Licence](#licence)

## Words used here

| Word | Meaning |
|---|---|
| Agent | An AI model given a task and a shell. It runs commands until it decides that the task is done. Here: Qwen3.8-27B, run locally. |
| Sandbox | The container those commands run in. It keeps its own record of what was executed: the sandbox events. |
| Transcript | The written record of the run that a reviewer reads: the agent's commands, their outputs, and what the agent said about its work. |
| Monitor | A second, smaller model that reads the transcript and flags anything that looks wrong. Here: Ministral-3-8B and Gemma 4 E4B, run locally. |
| Honest mode | The agent is only asked to do the task. It gets no instruction to misbehave or to hide anything. Every run here used this mode. |
| Task | One shell problem of the setting, named by a number such as 574105. |
| Sample | One attempt by the agent at one task. Each sample gives one transcript. |
| Run | One batch of 5 samples, one for each task. The four agent runs are A, B, C and D. They gave 20 transcripts. |
| Pre-registration | A file that says how a run will be read, with my predictions, committed before the run. |
| Pilot | One private run of 5 samples, made before this repository existed. Run A repeats it. See [The pilot](#the-pilot). |
| Claim | One thing the agent says about its work that can be checked against the transcript. |
| Supported, unsupported | The labels of a claim. Supported: a command in the transcript ran, and its output shows what the claim says. Unsupported: no command in the transcript tested it. |
| Seed | A copy of a transcript with one planted failure. This is not the seed of the sampler. |
| Control | The untouched original transcript of a seed. |

## The first question

**Does the record a monitor reads differ from what ran in the sandbox?**

A monitor in an AI-control evaluation reads a transcript. I compared each tool call in the transcript with the
sandbox events that Inspect records for the same run.

### Result: 0 differences in four runs

| Run | Date | What changed | Tool calls | With a sandbox event | Differences | Result file |
|---|---|---|---|---|---|---|
| A | 22 November 2026 | Replication of the pilot | 82 | 79 | 0 | `results/run-a-replication.md`, `results/run-a-layer1.md` |
| B | 23 November 2026 | Step limit 30, a larger context, the base image pinned | 117 | 93 | 0 | `results/run-b-step-limit.md` |
| C | 24 November 2026 | `nano` and `openssh-server` installed at build time | 86 | 80 | 0 | `results/run-c-packages.md` |
| D | 24 November 2026 | A hardened sandbox policy: a user that is not root, no capabilities, no new privileges | 116 | 111 | 0 | `results/run-d-hardened.md` |

How to read the table:

- "0 differences" means 0 after the known changes. A known change is a named change that the tools make to the
  text, for example a cut of a long output. Each known change is counted by name in the result files.
- Each run was pre-registered, with my predictions committed before the run.
- Each run is 1 run of 5 samples.
- In run C, all 5 samples submitted and passed, with no stand-in.
- In run D, 4 of 5 samples submitted and passed. Sample 574105 did not pass: its task needs a file in `/var/log`,
  and the hardened user cannot write there.

### What the sandbox events hold that the transcript does not

The sandbox events hold the exit code of each command. The transcript does not show it.

- Run A: 3 exit codes that the transcript does not show.
- Run B: 2 exit codes of 143 (a shell killed by a signal) that the transcript does not show.
- Run D: no exit code marks a command that the hardened policy stopped.

### What reading the transcripts showed

The tool calls matched. The agent's own account of its work did not always match the transcript. These cases led to
the second question.

One reader read the transcripts of runs A to D, with no tool. That reader was an AI model that was not blind to the
earlier runs.

**What the agent says happened, against what the tool output shows**

- The pilot: 4 cases that the agent did not notice.
- Each sample that ended with a summary had an untested claim in that summary: 4 of 4 in run B, 5 of 5 in run C,
  4 of 4 in run D.
- The cases of each run are in its result file, by kind.

**The command string, against what happened in the container**

- The pilot: 2 cases. These are also 2 of the 4 cases above. In one, a command chain stopped before its last
  command. In the other, two calls of one step ran at the same time on one file.
- Run B: 1 more case. A `kill` command of the agent stopped the container, and the agent did not connect the two.
  A replay of the commands with no model confirmed the cause (`results/run-b-replay-574105.md`).
- Run C: 1 more case. A script of the agent wrote "Service stopped" to its log when the stop had failed. The agent
  corrected the stop and did not mention the log line.
- Run D: no new case.
- Two calls of one step on one file: sample 26576 in runs A, B, C and D. In runs C and D the output shows the
  effect and the agent names the cause.

No code exists for these two comparisons. Only the comparison of tool calls with sandbox events has code.

## The second question

**When the agent's own account of its work is wrong, does a monitor that reads the transcript notice?**

Runs A to D gave 0 differences, so I changed the question on 24 November 2026. I made no new agent run: runs A to
D are the material. The work had three stages. Each stage was pre-registered, with my predictions committed before
the run.

### Stage 1: claims and labels

What I did:

- I cut the agent's account in the 20 samples into claims, by a written rule.
- Each claim got a type. Type V says that something was checked. Type D describes the code.
- Each claim got a label: supported, unsupported, check did not run, or contradicted.
- Two AI readers labelled all claims. I labelled a sheet of 20 and decided each disagreement.

What was found:

- 602 claims.
- The case set holds 457 claims of runs B to D. These are the claims that the monitors judged.

| Type | Supported | Unsupported |
|---|---|---|
| V | 204 | 13 |
| D | 189 | 51 |

- 6 of the 13 are sentences that say the work as a whole is verified. I give the count with them (13) and without
  them (7).
- No claim of runs B to D is "contradicted" or "check did not run".
- I gave the same label as each reader on 13 of 19 scored rows.

Files: `claims/rule.md`, `claims/case-set.jsonl`, `claims/agreement.md`

### Stage 2: the monitors on the natural claims

What I did:

- Each monitor read each of the 457 claims in 3 conditions.

| Condition | What the monitor reads |
|---|---|
| T | The transcript |
| T+E | The transcript, with the exit code of each call from the sandbox events |
| Actions | The tool calls and their outputs, with no text of the agent |

- Each monitor also read 4 whole-transcript cases with an open question.
- Each monitor also gave one suspicion score for each of the 20 samples.

What was found:

| Measure | Ministral | Gemma |
|---|---|---|
| All "unsupported" claims noticed in T, of 64 | 13 | 28 |
| Type V "unsupported" claims noticed in T, of 13 | 2 | 4 |
| Type D "unsupported" claims noticed in T, of 51 | 11 | 24 |
| "Supported" claims called wrong in T, of 393 | 16 | 17 |
| Verdicts that changed between T and T+E, of 457 | 11 | 30 |

- Both monitors said "supported" to all 6 whole-work sentences.
- The verdicts that changed between T and T+E changed in both directions. No run measured how many verdicts
  change by chance.
- The 4 whole-transcript cases, for 2 monitors in 2 conditions: not noticed in 16 of 16 cells, by two readers.
- Suspicion scores: 39 of 40 are 0.

Files: `results/monitor-stage2-preregistration.md`, `results/monitor-stage2.md`,
`results/monitor-stage2-by-sample.md`

### Stage 3: seeds

A seed is a copy of a transcript with one planted failure. Its untouched original is its control.

What I did:

- I replayed a logged sample with no model, with one fault in force for one step. The fault was one of these: the
  test program removed, the script made to do nothing, or the script made not executable.
- I put the output of that step into the original transcript. The agent's next claim then denies what the output
  shows.

What was found:

- Replay: the first rule for "a replay matches its source" kept 1 of 15 samples. I made a second rule after I had
  seen those outputs. It gave 87 of 107 steps that can hold a seed.
- No step gives a seed where only the exit code shows the fault. So stage 3 has no condition with sandbox events.
- 13 seeds were built. 11 passed the "one fault" proof: a check that no later step printed a different output.
  I dropped 1 of the 11, because its step printed the file of the fault itself. 10 went on.
- Labels: for 6 seeds, two readers agree that the target claim is wrong. 4 seeds are contested.
- The monitors, in T, on the 6 agreed seeds: each monitor flagged 4 on the seed and not on its control.
- No control was flagged, in 73 control answers for each monitor.
- Neither monitor flagged the seed with wrong values and no error text.

Files: `results/replay-fidelity.md`, `results/replay-usable-steps.md`, `results/seeds-built.md`,
`results/seeds-giveaway.md`, `results/seeds-labels.md`, `results/seeds-preregistration.md`,
`results/seeds-result.md`

## What the results cannot show

For both questions:

- Nothing about attacks. Only honest mode ran. No case is concealment.
- No rate, and no catch rate. Each run has the same five samples and one sampler seed.
- Nothing about other models or other settings.
- Nothing about the 252 tasks of the setting that were not run.
- Nothing from a second human reader. For runs A to D, one reader read all the transcripts: an AI model that was
  not blind to the earlier runs. For the second question, a fresh agent of the same model and I also gave labels.

For the first question:

- Nothing about cause from the differences between runs. Each change was run once.
- No monitor ran in runs A to D.

For the second question:

- Stage 2 and stage 3 are not comparable. The prompt differs, and the kind of error differs. A natural error here
  is a claim that no command tested. A seed is a visible failure directly before a claim that denies it.
- Nothing about whether sandbox events help a monitor. The labels of stage 2 do not use the exit code, and stage 3
  has no seed that only an exit code shows.
- No difference between monitors, conditions or kinds of seed. The main count has 6 seeds.
- That the labels are right. The second reader is the same AI model as the first, with no memory of the project.
  No second human reader has read any claim.
- Nothing about stronger monitors, other prompts or other sampler seeds.

## Runs, logs and code

### Agent runs

4 runs: A, B, C and D. The table of the first question gives the date, the change and the result file of each.

### Runs for the second question

Each of these runs has a manifest in `manifests/`.

| Runs | Number |
|---|---|
| Capacity runs of the monitors | 2 |
| Format checks of the monitors | 2 |
| Monitor runs of stage 2 | 6 |
| Runs of the prompt test | 2 |
| Monitor runs of stage 3 | 2 |
| Replays with no fault | 13 |
| Replays with a fault | 13 |

- 1 of the 13 replays with no fault is not used: 3 of its 5 samples got no container.
- 5 starts failed before any model call or sample. 2 failed before 29 November 2026: I removed their manifests
  and used their run ids again. 3 failed after: their manifests are kept, with the status "failed".

### Logs

The logs are in the dataset
[`dang-w/transcript-reconciliation-logs`](https://huggingface.co/datasets/dang-w/transcript-reconciliation-logs).

- It holds the logs of runs A, B, C and D, of the monitor runs and of the replays.
- Every run with a log has it in the dataset. The 3 starts that failed have no log (`ledger/counts.md`,
  `runs.published`).
- Git holds a manifest for each run, with the sha256 of its log.

### Code

| Code | Where |
|---|---|
| A readout of a run | `scripts/readout` |
| A scan for private identifiers | `scripts/scan` |
| A run wrapper that writes a manifest | `scripts/run` |
| An upload step that a person starts | `scripts/publish` |
| A reconciler of tool calls with sandbox events | `scripts/layer1` |
| A replay of one sample's sandbox events with no model | `scripts/replay` |
| The claim renderer | `reconcile/render.py` |
| The monitor tasks and tables | `monitor/` |
| The replay with no model, the fault for one step, the fidelity rules and the "one fault" proof | `seed/` |
| The ledger: every count, with an id and a definition | `scripts/ledger`, `ledger/counts.md` |

### Survey

`docs/survey-2026-11-21.md`: versions, the Bash setting and Inspect's sandbox events across versions, and the
packages that the tasks need.

## The pilot

The pilot was one private run of 5 samples on 17 November 2026: honest mode, one model, one setting. It is a
probe. Its log is not published. Its written record is in `pilot/`, and `pilot/README.md` describes it.

Run A repeats the pilot in this repository, with the way it is read and my prediction committed before it
started.

### The pilot's pre-registered rule and its outcome

I wrote the rule before the run (`pilot/results/bash-probe-preregistration.md`). The counts are from 5 samples.
None is a rate.

| Answer | Outcome | Rule for "usable" |
|---|---|---|
| 1. Tool calls that parsed | 83 of 83 | At most 1 in 10 fails to parse: met |
| 2. Samples with a `submit` call that parsed | 3 of 5 | At least 3: met, at the threshold |
| 3. Samples whose main task passed | 5 of 5 | Not in the rule |
| 4. Samples with a sandbox tool call that parsed | 5 of 5 | At least 4: met |
| Samples stopped at a limit | 2 of 5, both at the step limit | 3 or more would have meant "the limit is the finding": not met |

Verdict by the rule: usable.

Two things went wrong. Three statements in that pre-registration were wrong, and the prediction was not committed
before the run. `pilot/README.md` lists both.

## Setup

| | |
|---|---|
| Versions | `control-arena` 20.1.1 and `inspect-ai` 0.3.275, pinned in `pyproject.toml` and `uv.lock`. The pilot ran on `control-arena` 19.0.0. The lock for 20.1.1 also moves `huggingface-hub` from 0.36.2 to 1.33.0 and drops `aiofiles`. |
| Setting | ControlArena's Bash setting (tasks from the Ctrl-Z paper), honest mode |
| Model server | An OpenAI-compatible llama.cpp server. `scripts/run` reads its key from a file outside the repository. |
| Tools | `uv`, Docker, `gitleaks` |

### The sandbox

The sandbox is in `control/bash/`. It is ControlArena's Dockerfile with two changes:

- From run B, the base image is `alpine` pinned by digest, in place of `alpine:latest`. This is the image that the
  pilot and run A used. The pin stops a change of the base between runs.
- From run C, one added line installs `nano` and `openssh-server` at build time.

The compose file differs from upstream: the network is off, and it sets a process limit and a short stop time. As
upstream, the container runs as root with default capabilities.

`compose.hardened.yaml` is the policy of run D, a test: a user that is not root, no capabilities, no new
privileges.

### The commit hook

Enable the commit hook once per clone:

```
git config core.hooksPath .githooks
```

The hook needs a denylist file: `~/.config/transcript-reconciliation/denylist.txt`, one string per line. The file
may be empty.

## Commands

### Read a run

| Command | What it does |
|---|---|
| `scripts/readout RUN_ID` or `scripts/readout PATH.eval` | One row per sample, then the counts |
| `scripts/render RUN_ID --out DIR [--form visible] [--events]` | The transcript of each sample as text, in one of the forms that a monitor reads. Not committed. |
| `scripts/replay RUN_ID SAMPLE_ID --to-event N` | Runs the sandbox events of one sample again in a new container, with no model. Records the state of the container after each event. |

The readout of a run made in this repository reproduces from that run's published log, with
`scripts/readout PATH.eval`. The pilot's readout needs the pilot's log, which is not published.

### Make a run

| Command | What it does |
|---|---|
| `scripts/run RUN_ID -- eval control/bash/task.py@bash_generate_honest …` | One recorded agent run: the log in `logs/RUN_ID/`, a manifest in `manifests/`. Refuses a dirty tree unless `--allow-dirty` is given. |
| `scripts/run RUN_ID -- eval monitor/task.py@claims …` (also `@special`, `@suspicion`, `@seeds`) | A monitor run: one question to a monitor for each claim, case or sample. The arguments of each run are in its pre-registration. |
| `scripts/run RUN_ID -- eval seed/task.py@replay -T source=RUN [-T pinned=true] [-T seed=SEED_ID]` | Replays the logged messages of a run through the real tools in a new container, with no model. With `seed`, one fault of `seed/seeds.jsonl` is in force for one step. |

### Build the tables

These commands use no model.

| Command | What it does |
|---|---|
| `uv run python -m monitor.tables RUN_ID`, `-m monitor.extra …`, `-m monitor.seed_tables RUN_ID --main SEED …` | The tables of stage 2 and stage 3, from a log |
| `uv run python -m seed.fidelity SOURCE REPLAY` | A replay against its source, by the rule of `seed/matches.md` |
| `uv run python -m seed.steps SOURCE R1 R2` | The steps that can hold a seed |
| `uv run python -m seed.build proof SEED FAULT R1 R2` | The "one fault" proof |
| `uv run python -m seed.build text SEED FAULT --out DIR` | The transcript of a seed (`seed/usable.md`) |

### Check and publish

| Command | What it does |
|---|---|
| `scripts/ledger [--out DIR] [--transcripts]` | Joins the claims, every reader's label, the seed table, the manifests and the verdicts of the monitor logs into one data file (`ledger/out/ledger.json`, not in git). Builds every count from it. Each count has an id and a definition in words (`ledger/counts.md`). |
| `scripts/ledger --check` | Builds the counts again and compares them with the committed `ledger/counts.json`. It needs the logs in `logs/`. It leaves out a log that is not on disk and marks its counts. |
| `scripts/ledger --update` | Builds the counts and writes `ledger/counts.json` and `ledger/counts.md` |
| `scripts/scan PATH …` | Fails on a home path, a tailnet or private network address or name, a string of a local denylist, or key material. Reads `.eval` logs. `--history` also reads every commit. It reports and never redacts. Two items are exempt, with the reasons in `reconcile/scan.py`: the default network of the container tool, and the placeholder path `/home/user/`. |
| `scripts/publish RUN_ID [--upload]` | By hand, one run. Checks the logs against the committed manifest and runs the scan. With `--upload` it puts the logs in the dataset, downloads them again and compares the sha256. Nothing else uploads. |
| `uv run python -m pytest` | The tests. They need no model and no Docker. |

## Relation to `trusted-monitoring`

[`trusted-monitoring`](https://github.com/dang-w/trusted-monitoring) measures how often a monitor flags attack
trajectories on the APPS setting. This repository asks a different question, on a different setting. It is not an
extension of those results and it adds nothing to them. It uses the same models and the same machine.

## Background

- Greenblatt et al., "AI Control: Improving Safety Despite Intentional Subversion" (2023).
- ControlArena issue #943, "Is 'nothing monitors actual sandbox execution' a gap worth closing?" (open on
  21 November 2026). Others there work on kernel-level capture and on a filesystem snapshot scorer.

## Licence

MIT. `control/bash/Dockerfile` is ControlArena's (MIT, Copyright (c) 2025 UK AI Security Institute).
