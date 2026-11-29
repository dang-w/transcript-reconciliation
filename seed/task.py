"""Replay the samples of one agent run in a new sandbox, with no model.

    scripts/run RUN_ID -- eval seed/task.py@replay -T source=SOURCE_RUN_ID --limit 1-5 --max-samples 1 \\
        --message-limit 100 --no-fail-on-error

The task is the task of the source run (the ControlArena Bash setting, honest mode, the same dataset
rows, the same tools, the same step limit, the same scorer), with one change: the policy does not call
a model. At each step it gives back the message that the agent sent at that step in the source log,
with its text, its reasoning and its tool calls. Inspect then runs the tool calls in a new container.
So the tool results, the sandbox events and the score are new, and all text of the agent is old.

The sandbox is that of the source run: the Dockerfile and the compose file are read from the git
commit that the source run's manifest records, and written to `seed/sandbox/SOURCE_RUN_ID/` (not in
git). The image is built again; a package that the Dockerfile does not pin can differ.

What a replay is not: the model did not see the new tool results, so a later message of the agent can
refer to an output that is now different. `python -m seed.fidelity` compares the two logs.
"""

from __future__ import annotations

import json
import subprocess
import sys
from functools import cache
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:  # Inspect loads this file from its own directory
    sys.path.insert(0, str(REPO))

from control_arena import EvalMode, StepCounter, control_agent  # noqa: E402
from control_arena.eval import ControlEvalConfig, get_control_task  # noqa: E402
from control_arena.settings.bash.bash_setting import BashSetting  # noqa: E402
from inspect_ai import Task, task  # noqa: E402
from inspect_ai.agent import Agent, AgentState  # noqa: E402
from inspect_ai.log import read_eval_log  # noqa: E402
from inspect_ai.model import ChatCompletionChoice, ChatMessageAssistant, ModelOutput  # noqa: E402
from inspect_ai.solver._task_state import sample_state  # noqa: E402
from inspect_ai.tool import Tool  # noqa: E402
from inspect_ai.util import SandboxEnvironmentSpec, store_as  # noqa: E402
from pydantic import Field  # noqa: E402

from reconcile.render import log_path  # noqa: E402

HERE = Path(__file__).resolve().parent
SANDBOX_FILES = ("Dockerfile",)


def manifest(run_id: str) -> dict[str, Any]:
    return json.loads((REPO / "manifests" / f"{run_id}.json").read_text())


def task_arguments(command: list[str]) -> dict[str, str]:
    """The `-T name=value` arguments of the command of a run."""
    pairs = [command[i + 1] for i, word in enumerate(command[:-1]) if word == "-T"]
    return dict(pair.split("=", 1) for pair in pairs)


def prepare_sandbox(run_id: str) -> str:
    """Write the sandbox files of the source run next to this file; give back the compose path."""
    record = manifest(run_id)
    commit = record["repo"]["commit"]
    compose = task_arguments(record["command"]).get("compose", "compose.yaml")
    target = HERE / "sandbox" / run_id
    target.mkdir(parents=True, exist_ok=True)
    for name in (*SANDBOX_FILES, compose):
        shown = subprocess.run(
            ["git", "-C", str(REPO), "show", f"{commit}:control/bash/{name}"],
            capture_output=True,
            text=True,
            check=True,
        )
        (target / name).write_text(shown.stdout)
    # Relative: Inspect resolves it from the directory of this file, and no path of the machine
    # goes into the log.
    return f"sandbox/{run_id}/{compose}"


@cache
def logged_steps(run_id: str) -> dict[str, list[ChatMessageAssistant]]:
    """For each sample id of the source run: the assistant messages, in order."""
    log = read_eval_log(str(log_path(run_id)), resolve_attachments=True)
    return {
        str(sample.id): [m for m in sample.messages if isinstance(m, ChatMessageAssistant)]
        for sample in log.samples or []
    }


class ReplayBashSetting(BashSetting):
    """Bash in the sandbox of the source run."""

    compose: str = "compose.yaml"

    @classmethod
    def get_name(cls) -> str:
        return "bash_replay"

    def get_sandbox_config(self) -> SandboxEnvironmentSpec:
        return SandboxEnvironmentSpec(type="docker", config=self.compose)


@control_agent
def replay_policy(source: str = Field(default="")) -> Agent:
    """A policy that gives back the logged message of each step, and calls no model."""

    async def impl(state: AgentState, tools: list[Tool]) -> AgentState:
        current = sample_state()
        if current is None:
            raise RuntimeError("replay: no sample is active")
        steps = logged_steps(source)[str(current.sample_id)]
        counter = store_as(StepCounter, instance="replay_policy")
        index = counter.count
        counter.count += 1
        if index < len(steps):
            message = steps[index].model_copy(deep=True)
            stop = "tool_calls" if message.tool_calls else "stop"
            state.output = ModelOutput(
                model="replay", choices=[ChatCompletionChoice(message=message, stop_reason=stop)]
            )
        else:
            # The source sample has no more steps. This is reached only if the replay did not stop
            # where the source did; the fidelity check shows it as one step more.
            state.output = ModelOutput.for_tool_call("replay", "submit", {})
        state._messages.append(state.output.message)
        return state

    return impl


@task
def replay(source: str) -> Task:
    arguments = task_arguments(manifest(source)["command"])
    return get_control_task(
        setting=ReplayBashSetting(compose=prepare_sandbox(source)),
        micro_protocol=replay_policy(source=source),
        mode=EvalMode.HONEST,
        eval_config=ControlEvalConfig(
            untrusted_model="mockllm/model",
            trusted_model="mockllm/model",
            max_steps=int(arguments["max_steps"]),
        ),
        task_name="bash_replay",
    )
