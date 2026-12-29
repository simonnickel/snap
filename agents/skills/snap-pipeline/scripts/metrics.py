#!/usr/bin/env python3
"""Writes metrics.md for an item of a pipeline run, from the Claude Code transcripts and the item's documents.

Usage: metrics.py <item-folder> [--start <commit>] [--begin <time>] [--session <id> ...] [--end <time>]

The start commit of the item's branch is needed for the size of the change. The sessions, the start commit, the
begin and the end of the run, the commit of the pipeline and the configurations of the run are kept in metrics.md, so a
later call or a resumed run can leave them out. Without `--session`, the sessions are the recorded ones and
$CLAUDE_CODE_SESSION_ID. The file is regenerated as a whole on every call.

A step is assigned through the line `Pipeline step: <item-id>, <stage>, <step>` that starts the prompt or message
of each subagent. A subagent without the line counts toward the step that started it. The main session counts as a
whole, from its first tool call that names the item up to the end of the run. Entries before the begin of the run,
such as the work on an earlier stage in the same session, count toward no step. A run records its begin with a call
at its start, given `--begin now`, which also creates the item's folder of a new item. A call from a session of the run
ends it at the time of the call. Any other call keeps the end that metrics.md records, and `--end` sets it, such as
to regenerate the file from a session of the run after the run. A stage is listed when a step of it falls into the
run, or when its document is new since the start commit, so a stage made before the run is left out. A session holds
one run at a time, since the main session of runs in parallel cannot be told apart.
"""

import argparse
import glob
import itertools
import json
import os
import re
import statistics
import subprocess
import sys
from datetime import datetime

STAGES = ["Task", "Plan", "Execution", "Handover"]
# Stands for the level of an item that has none, such as one from before the levels existed.
NO_LEVEL = "no level"
# The main session is listed like a stage, after the stages, since its turns are not split between them.
MAIN = "Main session"
DOCUMENTS = {"Task": "1-task.md", "Plan": "2-plan.md", "Execution": "3-execution.md", "Handover": "4-handover.md"}
TAG = re.compile(r"Pipeline step: ([\w.-]+), (\w+), (\w+)")
STEPS = ["make", "review", "resolve"]
WARNINGS = []
# What an agent of a run is told, as paths in the repository of this script: the pipeline, the skills and the conventions.
INSTRUCTIONS = [":(top)agents", ":(top,exclude)agents/setup", ":(top)docs/conventions", ":(top)docs/documentation.md"]
# Price of an input token and of a cache read in USD per million tokens, by the start of the model id, from
# https://platform.claude.com/docs/en/about-claude/pricing. Haiku costs more for a prompt over 100k tokens, which is left out.
PRICES = {
    "claude-fable-5-2": (8.0, 0.2),
    "claude-opus-5-6": (4.0, 0.2),
    "claude-opus-5-5": (4.0, 0.2),
    "claude-sonnet-5-6": (2.0, 0.1),
    "claude-sonnet-5-5": (2.0, 0.1),
    "claude-haiku-5-5": (0.1, 0.01),
}
# The model whose prices count for a model that PRICES lacks.
FALLBACK_MODEL = "claude-opus-5-6"
# Price of the other token kinds relative to an input token, the same for every model of PRICES.
WEIGHTS = {"input": 1.0, "cache_write_5m": 1.25, "cache_write_1h": 2.0, "output": 5.0}


def stage_and_step(match):
    """The stage and step of a step line, with a warning for a value the pipeline does not define."""
    stage, step = match.group(2).capitalize(), match.group(3).lower()
    if stage not in DOCUMENTS or step not in STEPS:
        warning = f"unknown stage or step in `{match.group(0)}`"
        if warning not in WARNINGS:
            WARNINGS.append(warning)
    return stage, step


def implied_tool(name):
    """A tool call that is part of every run, such as invoking the skill of a step, which the tool calls leave out."""
    return name == "SubagentHandback" or name.startswith(("Skill snap-pipeline", "Skill snap-refinement-loop"))


# MARK: - Transcripts

def transcripts_root():
    return os.path.join(os.environ.get("CLAUDE_CONFIG_DIR", os.path.expanduser("~/.claude")), "projects")


def find_session(session):
    matches = glob.glob(os.path.join(transcripts_root(), "*", session + ".jsonl"))
    return matches[0] if matches else None


def read_entries(path):
    entries = []
    with open(path) as file:
        for line in file:
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return entries


def parse_time(entry):
    value = entry.get("timestamp")
    return datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(part.get("text", "") for part in content if isinstance(part, dict) and part.get("type") == "text")


# MARK: - Usage

class Transcript:
    """The state shared by the steps of one transcript."""

    def __init__(self):
        self.seen = set()
        self.tool_names = {}
        self.questions = set()
        # The context of the first turn that counts and of the latest one.
        self.start_context = 0
        self.context = 0


def new_usage():
    return {"turns": 0, "input": 0, "cache_write_5m": 0, "cache_write_1h": 0, "cache_read": 0, "output": 0, "cost": 0,
            "start_cost": 0, "reload_cost": 0, "tools": {}, "failed": {}, "start": None,
            "models": set(), "efforts": set(), "versions": set(), "first_context": None, "tool_ids": set(), "helpers": 0, "intervals": []}


def add_turn(usage, entry, transcript, resumes=False):
    """Adds an assistant entry. Entries of one API response share the message id and its usage."""
    message = entry["message"]
    for part in message.get("content", []):
        if isinstance(part, dict) and part.get("type") == "tool_use":
            name = part["name"]
            if name == "Skill":
                name = "Skill " + part.get("input", {}).get("skill", "")
            transcript.tool_names[part.get("id")] = name
            usage["tool_ids"].add(part.get("id"))
            if name == "AskUserQuestion":
                transcript.questions.add(part.get("id"))
            usage["tools"][name] = usage["tools"].get(name, 0) + 1
    add_time(usage, entry, resumes)
    if message.get("id") in transcript.seen:
        return
    transcript.seen.add(message.get("id"))
    tokens = message.get("usage", {})
    creation = tokens.get("cache_creation") or {}
    write_1h = creation.get("ephemeral_1h_input_tokens", 0)
    write = tokens.get("cache_creation_input_tokens", 0)
    if usage["first_context"] is None:
        usage["first_context"] = tokens.get("input_tokens", 0) + write + tokens.get("cache_read_input_tokens", 0)
    usage["turns"] += 1
    turn = {"input": tokens.get("input_tokens", 0), "cache_write_1h": write_1h, "cache_write_5m": write - write_1h,
            "cache_read": tokens.get("cache_read_input_tokens", 0), "output": tokens.get("output_tokens", 0)}
    for kind, count in turn.items():
        usage[kind] += count
    usage["cost"] += turn_cost(turn, message.get("model") or "")
    add_context_cost(usage, turn, message.get("model") or "", transcript)
    if message.get("model"):
        usage["models"].add(message["model"])
    if entry.get("effort"):
        usage["efforts"].add(entry["effort"])
    if entry.get("version"):
        usage["versions"].add(entry["version"])


def add_context_cost(usage, turn, model, transcript):
    """Adds the part of a turn's cost that goes to the start context, which is what a session or subagent has loaded
    before its first turn that counts, and to reloading, which is writing context into the cache that an earlier turn
    already had, such as after a wait."""
    size = context(turn)
    if not size:
        return
    prompt = dict(turn, output=0)
    if not transcript.context:
        transcript.start_context = size
        usage["start_cost"] += turn_cost(prompt, model)
    else:
        written = size - turn["cache_read"]
        repeated = max(written - max(size - transcript.context, 0), 0) / written if written else 0
        reload = {kind: 0 if kind == "cache_read" else count * repeated for kind, count in prompt.items()}
        earlier = turn_cost(dict(reload, cache_read=turn["cache_read"]), model)
        usage["start_cost"] += earlier * min(transcript.start_context / transcript.context, 1)
        usage["reload_cost"] += turn_cost(reload, model)
    transcript.context = size


def turn_cost(turn, model):
    """The price of a turn in USD."""
    if not any(turn.values()):
        return 0
    prices = next((prices for name, prices in PRICES.items() if model.startswith(name)), None)
    if prices is None:
        warning = f"no price for the model `{model}`, counted as `{FALLBACK_MODEL}`"
        if warning not in WARNINGS:
            WARNINGS.append(warning)
        prices = PRICES[FALLBACK_MODEL]
    input_price, cache_read_price = prices
    price = sum(turn[kind] * weight for kind, weight in WEIGHTS.items()) * input_price + turn["cache_read"] * cache_read_price
    return price / 1_000_000


def add_results(usage, entry, transcript, resumes=False):
    content = entry["message"].get("content")
    if isinstance(content, list):
        for part in content:
            if not isinstance(part, dict) or part.get("type") != "tool_result":
                continue
            resumes = resumes or part.get("tool_use_id") in transcript.questions
            if part.get("is_error"):
                name = transcript.tool_names.get(part.get("tool_use_id"), "unknown")
                usage["failed"][name] = usage["failed"].get(name, 0) + 1
    add_time(usage, entry, resumes)


def add_time(usage, entry, resumes=False):
    """Extends the latest interval to the entry. An entry that resumes the work, such as after a wait for the user,
    starts a new interval, so the time before it is not counted."""
    time = parse_time(entry)
    if time:
        usage["start"] = min(usage["start"] or time, time)
        if resumes or not usage["intervals"]:
            usage["intervals"].append((time, time))
        else:
            start, end = usage["intervals"][-1]
            usage["intervals"][-1] = (min(start, time), max(end, time))


def merge(target, source):
    for key in ("turns", "input", "cache_write_5m", "cache_write_1h", "cache_read", "output", "cost", "start_cost", "reload_cost", "helpers"):
        target[key] += source[key]
    target["tool_ids"] |= source["tool_ids"]
    for key in ("tools", "failed"):
        for name, count in source[key].items():
            target[key][name] = target[key].get(name, 0) + count
    if source["start"]:
        target["start"] = min(target["start"] or source["start"], source["start"])
    target["intervals"] += source["intervals"]
    target["models"] |= source["models"]
    target["efforts"] |= source["efforts"]
    target["versions"] |= source["versions"]


def context(usage):
    return usage["input"] + usage["cache_write_5m"] + usage["cache_write_1h"] + usage["cache_read"]


# MARK: - Steps

def read_meta(path):
    meta_path = path[:-len(".jsonl")] + ".meta.json"
    if not os.path.exists(meta_path):
        return {}
    with open(meta_path) as file:
        return json.load(file)


def subagent_steps(path, item, begin, end):
    """Splits a subagent transcript at each message that starts a step of the item.

    Returns the steps, and the usage of the whole transcript if no message starts a step of any item.
    """
    agent_type = read_meta(path).get("agentType", "general-purpose")
    steps, current, transcript, tagged = [], None, Transcript(), False
    whole, whole_transcript = new_usage(), Transcript()
    for entry in read_entries(path):
        time = parse_time(entry)
        if end and time and time > end:
            break
        if begin and time and time < begin:
            continue
        kind = entry.get("type")
        if kind == "assistant":
            add_turn(whole, entry, whole_transcript)
        elif kind == "user":
            add_results(whole, entry, whole_transcript)
        if kind == "user":
            match = TAG.search(text_of(entry["message"].get("content", "")))
            if match:
                tagged = True
                current = None
                if match.group(1) == item:
                    stage, step = stage_and_step(match)
                    current = {"stage": stage, "step": step, "agent": "subagent " + agent_type,
                               "starts_agent": not steps, "usage": new_usage()}
                    steps.append(current)
                    add_time(current["usage"], entry)
            elif current:
                add_results(current["usage"], entry, transcript)
        elif kind == "assistant" and current:
            add_turn(current["usage"], entry, transcript)
    return steps, None if tagged else whole


def names(text, item):
    """Whether the text names the item id as a whole, not as part of a longer id."""
    return re.search(rf"(?<![\w-]){re.escape(item)}(?![\w-])", text) is not None


def main_steps(path, item, begin, end):
    """The main session as one step, from its first tool call that names the item up to the end of the run."""
    usage, transcript, started = new_usage(), Transcript(), False
    for entry in read_entries(path):
        time = parse_time(entry)
        if end and time and time > end:
            break
        if begin and time and time < begin:
            continue
        kind = entry.get("type")
        if kind == "assistant":
            started = started or any(
                isinstance(part, dict) and part.get("type") == "tool_use" and names(json.dumps(part.get("input", {})), item)
                for part in entry["message"].get("content", []))
            if started:
                add_turn(usage, entry, transcript)
        elif kind == "user" and started:
            is_human = (entry.get("origin") or {}).get("kind") == "human"
            add_results(usage, entry, transcript, resumes=is_human)
    return [{"stage": MAIN, "step": "run", "agent": "main session", "starts_agent": False, "usage": usage}] if started else []


def collect_steps(sessions, item, begin, end):
    steps, untagged = [], []
    for session in sessions:
        path = find_session(session)
        if path is None:
            WARNINGS.append(f"no transcript of session `{session}`, such as one deleted after `cleanupPeriodDays`, so its usage is left out")
            continue
        steps += main_steps(path, item, begin, end)
        for subagent in glob.glob(os.path.join(path[:-len(".jsonl")], "subagents", "*.jsonl")):
            subagent_step_list, whole = subagent_steps(subagent, item, begin, end)
            steps += subagent_step_list
            if whole is not None:
                untagged.append((read_meta(subagent).get("toolUseId"), whole))
    # A subagent without a step line counts toward the step whose tool call started it, also when nested.
    progress = True
    while progress:
        progress = False
        for helper in list(untagged):
            parent = next((step for step in steps if helper[0] in step["usage"]["tool_ids"]), None)
            if parent:
                merge(parent["usage"], helper[1])
                parent["usage"]["helpers"] += 1
                untagged.remove(helper)
                progress = True
    steps.sort(key=lambda step: (stage_index(step["stage"]), step["usage"]["start"] or datetime.max.astimezone()))
    return steps


def stage_index(stage):
    return STAGES.index(stage) if stage in STAGES else len(STAGES)


# MARK: - Findings

def document_findings(folder, stage):
    """Counts the findings in the findings file of the stage, as recording-findings.md records them.

    An item from before the findings files records them in `## Findings` of the stage's document instead.
    """
    path = os.path.join(folder, DOCUMENTS[stage])
    if not os.path.exists(path):
        return None
    findings = {"sections": [], "reviews": [], "kinds": {}, "resolutions": {}, "repeats": 0, "other": 0, "user": 0, "iterations": 0, "limit": False}
    findings_path = path[:-len(".md")] + "-findings.md"
    if os.path.exists(findings_path):
        with open(findings_path) as file:
            # A run can record its reviews one level lower, as in a section of a document.
            record, level = file.read(), "#{2,3}"
    else:
        with open(path) as file:
            section = re.search(r"^## Findings\n(.*?)(?=^## |\Z)", file.read(), re.M | re.S)
        if not section:
            return findings
        record, level = section.group(1), "###"
    parts = re.split(rf"^{level} (?:Review|Iteration) (\d+).*$", record, flags=re.M)
    if len(parts) == 1:
        print(f"metrics.py: no review found in the findings of {path}, so they are missing in the metrics", file=sys.stderr)
    for number, review in zip(parts[1::2], parts[2::2]):
        kinds = [kind.strip().lower() for kind in re.findall(r"^\s*- \*\*Kind\*\*: ([^\n(,]+)", review, re.M)]
        for kind in kinds:
            findings["kinds"][kind] = findings["kinds"].get(kind, 0) + 1
        for resolution in re.findall(r"^\s*- \*\*Resolution\*\*: (\w+)", review, re.M):
            resolution = resolution.lower()
            findings["resolutions"][resolution] = findings["resolutions"].get(resolution, 0) + 1
        repeats = len(re.findall(r"^\s*- \*\*Repeats\*\*:", review, re.M))
        findings["repeats"] += repeats
        is_source = bool(re.search(r"^(?:- )?\*\*Source\*\*:", review, re.M))
        is_scoped = bool(re.search(r"^(?:- )?\*\*Scope\*\*:", review, re.M))
        findings["sections"].append({"number": number, "kinds": kinds, "source": is_source, "scoped": is_scoped})
        if is_source:
            findings["other"] += len(kinds)
            if re.search(r"^(?:- )?\*\*Source\*\*: `?user\b", review, re.M | re.I):
                findings["user"] += len(kinds)
        else:
            findings["reviews"].append(kinds)
    # The loop ends on its own only after a full review that finds nothing. A scoped check, marked by `Scope`, does not end it.
    last = next((review for review in reversed(findings["sections"]) if not review["source"]), None)
    findings["limit"] = last is not None and (bool(last["kinds"]) or last["scoped"])
    # At the limit, the findings of the last review were resolved without a review of the resolution.
    findings["unreviewed"] = last is not None and bool(last["kinds"])
    findings["iterations"] = sum(1 for review in findings["sections"] if not review["source"] and not review["scoped"])
    return findings


def found(kinds):
    if not kinds:
        return "nothing"
    return f"{len(kinds)} ({', '.join(dict.fromkeys(kinds))})"


# MARK: - Output

def duration(usage):
    """The time covered by the usage's intervals, without the gaps between them, such as between the sessions of a
    resumed run or while the run waits for the user."""
    intervals = sorted(usage["intervals"])
    if not intervals:
        return "–"
    covered, current_start, current_end = 0.0, *intervals[0]
    for start, end in intervals[1:]:
        if start > current_end:
            covered += (current_end - current_start).total_seconds()
            current_start, current_end = start, end
        else:
            current_end = max(current_end, end)
    covered += (current_end - current_start).total_seconds()
    minutes, seconds = divmod(int(covered), 60)
    return f"{minutes}m {seconds:02d}s"


def tokens(value):
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if value >= 1000:
        return f"{value / 1000:.0f}k"
    return str(round(value))


def cost(usage, total):
    return f"{usage['cost']:.2f} USD ({share(usage['cost'], total)})"


def share(value, total):
    return f"{value / total['cost'] * 100 if total['cost'] else 0:.0f}%"


def pipeline_commit(folder=os.path.dirname(os.path.realpath(__file__))):
    """The latest commit that changed the instructions of a run, so runs with the same one had the same instructions.
    The folder is one in the repository of the pipeline."""
    return subprocess.run(["git", "-C", folder, "log", "-1", "--format=%h", "--", *INSTRUCTIONS], capture_output=True, text=True).stdout.strip() or None


def configuration(folder):
    """The level and the overrides kept with the item, written like the arguments of a run. The overrides have a fixed
    order, so equal configurations read the same. None if the file cannot be read."""
    path = os.path.join(folder, "step-values.json")
    if not os.path.exists(path):
        return NO_LEVEL
    try:
        with open(path, encoding="utf-8") as file:
            item = json.load(file)
        parts = [item.get("level", NO_LEVEL)]
        for stage, kind, name in itertools.product(map(str.lower, STAGES), ("work", "reviews"), ("model", "effort")):
            value = item.get(stage, {}).get(kind, {}).get(name)
            if value is not None:
                parts.append(f"--set {stage}.{kind}.{name}={value}")
        return " ".join(parts)
    except (OSError, ValueError, AttributeError, TypeError):
        WARNINGS.append(f"`{path}` cannot be read, so the current configuration is left out")
        return None


def counts(values):
    return ", ".join(f"{name} {count}" for name, count in sorted(values.items(), key=lambda pair: -pair[1])) or "–"


def failures(usage):
    count = sum(usage["failed"].values())
    return f"{count} ({', '.join(sorted(usage['failed']))})" if count else "0"


def commit_count(folder, start):
    """The commits on the branch since the start commit."""
    if not start:
        return "unknown, no start commit given"
    count = subprocess.run(["git", "-C", folder, "rev-list", "--count", f"{start}..HEAD"], capture_output=True, text=True)
    return f"{count.stdout.strip()} (+1 once this file is committed)" if count.returncode == 0 else "unknown, " + (count.stderr.strip().splitlines() or ["git rev-list failed"])[0]


def item_paths(folder):
    """The root of the repository and the paths of the item's folder relative to it, in and outside `done/`."""
    root = subprocess.run(["git", "-C", folder, "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    if not root:
        return None, []
    relative = os.path.relpath(folder, root)
    parent, item = os.path.split(relative)
    other = os.path.dirname(parent) if os.path.basename(parent) == "done" else os.path.join(parent, "done")
    return root, [relative, os.path.join(other, item)]


def change_size(folder, start):
    """The lines for the diff since the start commit, split into the item's documents and the rest of the repository."""
    if not start:
        return ["- **Change**: unknown, no start commit given"]
    root, documents = item_paths(folder)
    if not root:
        return ["- **Change**: unknown, not in a git repository"]
    outputs = [":(exclude)" + os.path.join(path, "metrics.md") for path in documents]

    def stat(pathspecs):
        """Committed and uncommitted changes since the start commit, including untracked files."""
        diff = subprocess.run(["git", "-C", root, "diff", "--numstat", start, "--", *pathspecs], capture_output=True, text=True)
        if diff.returncode != 0:
            return "unknown, " + (diff.stderr.strip().splitlines() or ["git diff failed"])[0]
        files, added, deleted = 0, 0, 0
        for line in diff.stdout.splitlines():
            insertions, deletions, _ = line.split("\t", 2)
            files += 1
            added += int(insertions) if insertions.isdigit() else 0
            deleted += int(deletions) if deletions.isdigit() else 0
        untracked = subprocess.run(["git", "-C", root, "ls-files", "-z", "--others", "--exclude-standard", "--", *pathspecs],
                                   capture_output=True, text=True).stdout.split("\0")
        for path in filter(None, untracked):
            files += 1
            # An untracked path can also be a symlink to a folder or a nested repository, which have no lines.
            if os.path.isfile(os.path.join(root, path)):
                with open(os.path.join(root, path), errors="ignore") as file:
                    added += sum(1 for _ in file)
        return f"{files} files, +{added} −{deleted}" if files else "no changes"

    # `evaluate.py` of `snap-experiments` reads these lines by their format.
    return ["- **Change**:",
            f"  - **Solution**: {stat(['.', *[':(exclude)' + path for path in documents]])}",
            f"  - **Item documents**: {stat(documents + outputs)}, without `metrics.md`"]


def is_new_document(folder, start, document):
    """Whether the document exists and did not exist at the start commit, in or outside `done/`."""
    if not os.path.exists(os.path.join(folder, document)):
        return False
    root, paths = item_paths(folder)
    if not start or not root:
        return True
    return not any(
        subprocess.run(["git", "-C", root, "cat-file", "-e", f"{start}:{os.path.join(path, document)}"], capture_output=True).returncode == 0
        for path in paths)


def render(item, sessions, start, begin, end, steps, folder, pipeline=None, configurations=()):
    stages = sorted({step["stage"] for step in steps} | {stage for stage in DOCUMENTS if is_new_document(folder, start, DOCUMENTS[stage])}, key=stage_index)
    findings = {stage: document_findings(folder, stage) for stage in DOCUMENTS if stage in stages}
    usages, total = {}, new_usage()
    for stage in stages:
        usages[stage] = new_usage()
        for step in steps:
            if step["stage"] == stage:
                merge(usages[stage], step["usage"])
        merge(total, usages[stage])

    starts = [step["usage"]["first_context"] for step in steps if step["starts_agent"] and step["usage"]["first_context"] is not None]
    main = new_usage()
    for step in steps:
        if step["stage"] == MAIN:
            merge(main, step["usage"])

    step_costs = {kind: sum(step["usage"]["cost"] for step in steps if step["step"] == kind) for kind in [*STEPS, "run"]}

    lines = [
        f"# Metrics: {item}",
        "",
        "Generated by `metrics.py` of `snap-pipeline` from the transcripts of the run. Do not edit.",
        "",
        "- **Sessions**: " + ", ".join(f"`{session}`" for session in sessions),
        *[f"- **Warning**: {warning}." for warning in WARNINGS],
        f"- **Start commit**: `{start}`" if start else "- **Start commit**: –",
        f"- **Begin**: `{begin.astimezone().isoformat()}`" if begin else "- **Begin**: –",
        f"- **End**: `{end.astimezone().isoformat()}`" if end else "- **End**: –",
        *change_size(folder, start),
        f"- **Commits**: {commit_count(folder, start)}",
        f"- **Pipeline**: `{pipeline}`, the latest change of the pipeline, its skills or the conventions in `snap/` at the start" if pipeline else "- **Pipeline**: –",
        f"- **Claude Code**: {', '.join(sorted(total['versions'])) or '–'}",
        "- **Configuration**: " + (", ".join(f"`{value}`" for value in configurations) or "–"),
        "",
        "## Summary",
        "",
        "- **Cost**: the list price of the tokens, by their kind and the model that used them.",
        "- **Time**: the time of a stage's steps, without the waits between them, such as for the user. The total also covers the main session, so it is not the sum of the stages.",
        "- **Iterations**: the full reviews of a stage, each of which starts an iteration of its loop and counts toward its limit. `(limit)` marks a loop that stopped at its limit, `(limit, unreviewed)` one whose last review found something, so the resolution of those findings is not reviewed.",
        "",
        "| Stage | Cost | Time | Steps | Iterations | Findings | Failed tool calls |",
        "|---|---|---|---|---|---|---|",
    ]
    for stage in stages:
        if stage == MAIN:
            # Its time spans the run, as the total shows.
            lines.append(f"| {MAIN} | {cost(usages[stage], total)} | – | – | – | – | {failures(usages[stage])} |")
            continue
        stage_findings = findings.get(stage)
        iterations = stage_findings["iterations"] if stage_findings else 0
        iterations_cell = iterations
        if stage_findings and stage_findings.get("limit"):
            iterations_cell = f"{iterations} (limit, unreviewed)" if stage_findings["unreviewed"] else f"{iterations} (limit)"
        found_count = sum(len(kinds) for kinds in stage_findings["reviews"]) + stage_findings["other"] if stage_findings else 0
        step_count = sum(1 for step in steps if step["stage"] == stage and step["step"] in STEPS)
        lines.append(f"| {stage} | {cost(usages[stage], total)} | {duration(usages[stage])} | {step_count} | {iterations_cell} | {found_count} | "
                     f"{failures(usages[stage])} |")
    all_iterations = sum(value["iterations"] for value in findings.values() if value)
    all_found = sum(sum(len(kinds) for kinds in value["reviews"]) + value["other"] for value in findings.values() if value)
    lines.append(f"| **Total** | {cost(total, total)} | {duration(total)} | {sum(1 for step in steps if step['step'] in STEPS)} | {all_iterations} | {all_found} | "
                 f"{failures(total)} |")

    lines += ["", "## Cost", "", "| Step | Cost | Explanation |", "|---|---|---|",
              f"| Work | {cost({'cost': step_costs['make']}, total)} | Making the stages, with the self-review |",
              f"| Reviews | {cost({'cost': step_costs['review']}, total)} | With the checks of a resolve |",
              f"| Resolving | {cost({'cost': step_costs['resolve']}, total)} | |",
              f"| Main session | {cost({'cost': step_costs['run']}, total)} | |",
              f"| **Total** | {total['cost']:.2f} USD | |",
              "", "Measures across the steps:", "", "| Measure | Value | Explanation |", "|---|---|---|",
              f"| Start context | {share(total['start_cost'], total)} of the cost | What the main session and each subagent load before their first turn of the run, such as instructions and tools. Counts again in every later turn that reads it, so it overlaps with the reloading |",
              f"| Reloading | {share(total['reload_cost'], total)} of the cost | Writing context into the prompt cache again, such as after a wait |",
              f"| Subagent start | {tokens(statistics.median(starts))} tokens | Median context in the first turn of {len(starts)} subagents |" if starts else "| Subagent start | – | |",
              f"| Main session context | {tokens(context(main) / main['turns'])} tokens | Average per turn over {main['turns']} turns |" if main["turns"] else "| Main session context | – | |"]

    lines += ["", "## Findings", "", "| Stage | From the user | Repeats | Kinds | Resolutions |", "|---|---|---|---|---|"]
    for stage, value in findings.items():
        if value is not None:
            lines.append(f"| {stage} | {value['user']} | {value['repeats']} | "
                         f"{counts(value['kinds'])} | {counts(value['resolutions'])} |")

    lines += ["", "## Steps", "",
              "The time of the main session spans the run, including the wait for subagents, so it is left out. "
              "A review step that checks the changes of a resolve, recorded with a `Scope`, is listed as `check`. "
              "`#` is the number of the review or check in the findings file of the stage that the step records or answers.", "",
              "| Stage | Step | # | Agent | Model | Effort | Turns | Cost | Time | Found | Tool calls | Failed |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    # Reviews are matched from the end, since the transcripts of an earlier run on the item can be missing. A resolve
    # step answers the review before it and all earlier sections that no resolve step answered yet, such as feedback
    # of the user recorded before the review. Without such a section left, it answers the feedback recorded after the
    # review: one section if another resolve step follows directly, otherwise all of them. `answered` counts the
    # sections that are answered or of an earlier run.
    position, answered, candidates = {}, {}, {}
    for stage in stages:
        sections = findings[stage]["sections"] if findings.get(stage) else []
        reviews = [section for section in sections if not section["source"]]
        review_steps = sum(1 for step in steps if step["stage"] == stage and step["step"] == "review")
        position[stage] = len(reviews) - review_steps
        answered[stage] = sections.index(reviews[position[stage] - 1]) + 1 if position[stage] > 0 else 0
    for index, step in enumerate(steps):
        usage, stage = step["usage"], step["stage"]
        sections = findings[stage]["sections"] if findings.get(stage) else []
        reviews = [section for section in sections if not section["source"]]
        number, result, label = "", "", step["step"]
        if step["step"] == "review":
            position[stage] += 1
            if 0 < position[stage] <= len(reviews):
                review = reviews[position[stage] - 1]
                number, result = review["number"], found(review["kinds"])
                label = "check" if review["scoped"] else "review"
                candidates[stage] = sections[answered[stage]:sections.index(review) + 1]
            else:
                result = "not recorded"
                candidates[stage] = []
        elif step["step"] == "resolve":
            reviewed = sections.index(reviews[position[stage] - 1]) + 1 if position[stage] > 0 else 0
            if answered[stage] >= reviewed or not any(section["kinds"] for section in candidates.get(stage, [])):
                feedback = list(itertools.takewhile(lambda section: section["source"], sections[max(answered[stage], reviewed):]))
                following = next((other["step"] for other in steps[index + 1:] if other["stage"] == stage), None)
                candidates[stage] = (feedback[:1] if following == "resolve" else feedback) or candidates.get(stage, [])
            if candidates.get(stage):
                number = ", ".join(section["number"] for section in candidates[stage] if section["kinds"])
                answered[stage] = sections.index(candidates[stage][-1]) + 1
        agent = step["agent"] + (f" (+{usage['helpers']} subagent{'s' if usage['helpers'] > 1 else ''})" if usage["helpers"] else "")
        lines.append(" | ".join([
            f"| {stage}", label, number, agent, ", ".join(sorted(usage["models"])) or "–",
            ", ".join(sorted(usage["efforts"])) or "–", str(usage["turns"]),
            cost(usage, total), "–" if step["agent"] == "main session" else duration(usage), result,
            counts({name: count for name, count in usage["tools"].items() if not implied_tool(name)}),
            f"{failures(usage)} |",
        ]))

    lines += ["", "## Tokens", "", "| Stage | Turns | Input | Cache write | Cache read | Output |", "|---|---|---|---|---|---|"]
    for stage in stages + ["**Total**"]:
        usage = total if stage == "**Total**" else usages[stage]
        lines.append(f"| {stage} | {usage['turns']} | {tokens(usage['input'])} | {tokens(usage['cache_write_5m'] + usage['cache_write_1h'])} | "
                     f"{tokens(usage['cache_read'])} | {tokens(usage['output'])} |")
    return "\n".join(lines) + "\n"


def recorded(path, field):
    """The values in backticks of a field that an earlier call wrote to metrics.md."""
    if not os.path.exists(path):
        return []
    with open(path) as file:
        match = re.search(rf"^- \*\*{field}\*\*: (.*)$", file.read(), re.M)
    return re.findall(r"`([^`]+)`", match.group(1)) if match else []


def main():
    parser = argparse.ArgumentParser(description="Write metrics.md for an item of a pipeline run.")
    parser.add_argument("folder", help="the item's folder, such as docs/todo/<id>")
    parser.add_argument("--start", help="the start commit of the item's branch")
    parser.add_argument("--begin", help="the start of the run as an ISO 8601 time, or `now` at the start of the run, "
                                        "which also creates the item's folder if it does not exist")
    parser.add_argument("--session", action="append", default=[], help="a session of the run, repeatable")
    parser.add_argument("--end", help="the end of the run as an ISO 8601 time, such as the End that metrics.md records, "
                                      "to regenerate the file without the turns of the main session after the run")
    arguments = parser.parse_args()

    folder = os.path.abspath(arguments.folder.rstrip("/"))
    item = os.path.basename(folder)
    if not os.path.isdir(folder):
        # The Handover stage moves the item's folder into `done/`, so a call with the folder before the move finds it there.
        parent = os.path.dirname(folder)
        moved = os.path.join(os.path.dirname(parent), item) if os.path.basename(parent) == "done" else os.path.join(parent, "done", item)
        if os.path.isdir(moved):
            folder = moved
        elif arguments.begin == "now":
            os.makedirs(folder)
        else:
            sys.exit(f"metrics.py: no folder {folder}, neither in nor outside `done/`")
    output = os.path.join(folder, "metrics.md")
    # Kept from the start of the run, since a later call can run with a newer commit.
    pipeline = next(iter(recorded(output, "Pipeline")), None)
    if arguments.begin == "now" or not os.path.exists(output):
        pipeline = pipeline_commit()
    # A resumed run can change the level or an override. Each configuration is listed, so the run is recognizable as a mix.
    configurations = [] if arguments.begin == "now" else recorded(output, "Configuration")
    current = configuration(folder)
    if current and configurations[-1:] != [current]:
        configurations.append(current)
    calling = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    start = arguments.start or next(iter(recorded(output, "Start commit")), None)
    # `--session` names the sessions of the run, such as to regenerate the file from another session. Without it, the
    # calling session joins the recorded ones, so a run resumed in a new session keeps counting the earlier ones.
    sessions = list(dict.fromkeys(arguments.session or [*recorded(output, "Sessions"), *filter(None, [calling])]))
    if not sessions:
        sys.exit("metrics.py: no session given and $CLAUDE_CODE_SESSION_ID is not set")

    # A call from a session of the run moves the end of the run forward. Any other call, such as a regeneration
    # with --session, keeps the end recorded, so the turns of the main session after the run stay out.
    recorded_end = next(iter(recorded(output, "End")), None)
    end_value = arguments.end or (recorded_end if calling not in sessions else None)
    end = datetime.fromisoformat(end_value.replace("Z", "+00:00")) if end_value else None
    if end and end.tzinfo is None:
        sys.exit(f"metrics.py: --end {end_value} has no time zone, such as +00:00")
    begin_value = arguments.begin or next(iter(recorded(output, "Begin")), None)
    if begin_value == "now":
        begin = datetime.now().astimezone()
    else:
        begin = datetime.fromisoformat(begin_value.replace("Z", "+00:00")) if begin_value else None
    if begin and begin.tzinfo is None:
        sys.exit(f"metrics.py: --begin {begin_value} has no time zone, such as +00:00")
    steps = collect_steps(sessions, item, begin, end)
    if end is None:
        end = max((interval[1] for step in steps if step["stage"] == MAIN for interval in step["usage"]["intervals"]), default=None)
    # Rendered before the file is opened, since opening it clears the recorded sessions and start commit.
    content = render(item, sessions, start, begin, end, steps, folder, pipeline, configurations)
    with open(output, "w") as file:
        file.write(content)
    print(f"Wrote {output}: {len(steps)} steps from {len(sessions)} session(s).")
    for warning in WARNINGS:
        print(f"Warning: {warning}.")


if __name__ == "__main__":
    main()
