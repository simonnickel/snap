#!/usr/bin/env python3
"""Writes metrics.md for an item of a pipeline run, from the Claude Code transcripts and the item's documents.

Usage: metrics.py <item-folder> [--start <commit>] [--session <id> ...]

The sessions default to $CLAUDE_CODE_SESSION_ID. The start commit of the item's branch is needed for the size of
the change. Both are kept in metrics.md, so a later call or a resumed run can leave them out. The file is
regenerated as a whole on every call.

A step is assigned through the line `Pipeline step: <item-id>, <stage>, <step>` that starts the prompt or message
of each subagent. A subagent without the line counts toward the step that started it. In the main session, each
turn counts toward the stage of the latest step it started for the item, from the first pipeline skill call or step
line that names the item up to its latest call of this script for the item. A pipeline skill call, step line or call
of this script for another item stops the count until the item is named again.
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

STAGES = ["Start", "Task", "Plan", "Execution", "Handover"]
DOCUMENTS = {"Task": "1-task.md", "Plan": "2-plan.md", "Execution": "3-execution.md", "Handover": "4-handover.md"}
STAGE_SKILLS = {
    "snap-pipeline-1-task": "Task",
    "snap-pipeline-2-plan": "Plan",
    "snap-pipeline-3-execution": "Execution",
    "snap-pipeline-4-handover": "Handover",
}
TAG = re.compile(r"Pipeline step: ([\w.-]+), (\w+), (\w+)")
STEPS = ["make", "review", "resolve"]
WARNINGS = []
GIT_COMMIT = re.compile(r"^\s*(?:\w+=\S*\s+)*git(?:\s+-[Cc]\s+\S+)*\s+commit\b")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1.*?\n.*?^\s*\2\s*$", re.M | re.S)
QUOTED = re.compile(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", re.S)


def git_commits(command):
    """The new commits and the amends or fixups that a shell command makes, leaving out mentions in quoted text,
    such as a commit message or a search pattern."""
    command = QUOTED.sub("''", HEREDOC.sub("", command))
    commits, amends = 0, 0
    for segment in re.split(r"&&|\|\||;|\||\n", command):
        if GIT_COMMIT.match(segment):
            if "--amend" in segment or "--fixup" in segment:
                amends += 1
            else:
                commits += 1
    return commits, amends

# Price of each token kind relative to an input token, so steps can be compared by cost.
WEIGHTS = {"input": 1.0, "cache_write_5m": 1.25, "cache_write_1h": 2.0, "cache_read": 0.1, "output": 5.0}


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
        self.commit_calls = {}


def new_usage():
    return {"turns": 0, "input": 0, "cache_write_5m": 0, "cache_write_1h": 0, "cache_read": 0, "output": 0,
            "tools": {}, "failed": {}, "commits": 0, "amends": 0, "start": None,
            "models": set(), "efforts": set(), "first_context": None, "tool_ids": set(), "helpers": 0, "intervals": []}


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
            if name == "Bash":
                transcript.commit_calls[part.get("id")] = (usage, *git_commits(str(part.get("input", {}).get("command", ""))))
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
    usage["input"] += tokens.get("input_tokens", 0)
    usage["cache_write_1h"] += write_1h
    usage["cache_write_5m"] += write - write_1h
    usage["cache_read"] += tokens.get("cache_read_input_tokens", 0)
    usage["output"] += tokens.get("output_tokens", 0)
    if message.get("model"):
        usage["models"].add(message["model"])
    if entry.get("effort"):
        usage["efforts"].add(entry["effort"])


def add_results(usage, entry, transcript, resumes=False):
    content = entry["message"].get("content")
    if isinstance(content, list):
        for part in content:
            if not isinstance(part, dict) or part.get("type") != "tool_result":
                continue
            # A commit counts toward the step that made the call, once its result shows it succeeded.
            caller, commits, amends = transcript.commit_calls.pop(part.get("tool_use_id"), (usage, 0, 0))
            if not part.get("is_error"):
                caller["commits"] += commits
                caller["amends"] += amends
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
    for key in ("turns", "input", "cache_write_5m", "cache_write_1h", "cache_read", "output", "commits", "amends", "helpers"):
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


def context(usage):
    return usage["input"] + usage["cache_write_5m"] + usage["cache_write_1h"] + usage["cache_read"]


# MARK: - Steps

def read_meta(path):
    meta_path = path[:-len(".jsonl")] + ".meta.json"
    if not os.path.exists(meta_path):
        return {}
    with open(meta_path) as file:
        return json.load(file)


def subagent_steps(path, item):
    """Splits a subagent transcript at each message that starts a step of the item.

    Returns the steps, and the usage of the whole transcript if no message starts a step of any item.
    """
    agent_type = read_meta(path).get("agentType", "general-purpose")
    steps, current, transcript, tagged = [], None, Transcript(), False
    whole, whole_transcript = new_usage(), Transcript()
    for entry in read_entries(path):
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


METRICS_RUN = re.compile(r"^\s*(?:\w+=\S*\s+)*(?:(?:\S*/)?(?:env\s+)?python3?(?:\.\d+)?\s+(?:-\w+\s+)*)?\S*metrics\.py\b")
HELP = re.compile(r"\s(?:-h|--help)\b")


def metrics_calls(part):
    """The parts of a Bash command that run this script, empty for any other tool call. A command that only reads
    the script, such as `head metrics.py` to look up its usage, does not run it."""
    if part.get("type") != "tool_use" or part.get("name") != "Bash":
        return []
    command = str(part.get("input", {}).get("command", ""))
    # Separators inside quotes, such as in a commit message, do not split the command. The quoted text stays, since it can name the item.
    command = QUOTED.sub(lambda match: re.sub(r"[;&|\n]", " ", match.group(0)), HEREDOC.sub("", command))
    return [segment for segment in re.split(r"&&|\|\||;|\||\n", command) if METRICS_RUN.match(segment)]


def skill_stage(arguments, stage):
    """Returns the stage a call of a pipeline skill starts, or the current one for a skill outside the stages."""
    skill = arguments["skill"]
    if skill == "snap-pipeline-stage":
        # The stage leads the arguments, also when they are labeled, such as `Stage: Plan`.
        words = [word.strip(".,:;`'\"*").capitalize() for word in str(arguments.get("args", "")).split()[:3]]
        return next((word for word in words if word in DOCUMENTS), stage or "Start")
    return STAGE_SKILLS.get(skill, stage or "Start")


def main_steps(path, item):
    """Assigns each turn of the main session to the stage of the latest step it started for the item."""
    entries = read_entries(path)
    end = None
    for entry in entries:
        if entry.get("type") == "assistant" and any(
                isinstance(part, dict) and any(names(call, item) for call in metrics_calls(part))
                for part in entry["message"].get("content", [])):
            end = parse_time(entry)
    stages, stage, previous, transcript = {}, None, None, Transcript()
    for entry in entries:
        time = parse_time(entry)
        if end and time and time > end:
            break
        kind = entry.get("type")
        if kind == "assistant":
            for part in entry["message"].get("content", []):
                if not isinstance(part, dict) or part.get("type") != "tool_use":
                    continue
                arguments = part.get("input", {})
                if part["name"] == "Skill" and arguments.get("skill", "").startswith("snap-pipeline"):
                    stage = skill_stage(arguments, stage) if names(str(arguments.get("args", "")), item) else None
                # A call for another item stops the count. A call for help, such as `--help` to look up the usage, names no item.
                calls = [call for call in metrics_calls(part) if not HELP.search(call)]
                if calls and not any(names(call, item) for call in calls):
                    stage = None
                match = TAG.search(json.dumps(arguments).replace("\\n", "\n"))
                if match:
                    stage = stage_and_step(match)[0] if match.group(1) == item else None
            if stage:
                add_turn(stages.setdefault(stage, new_usage()), entry, transcript, resumes=stage != previous)
            previous = stage
        elif kind == "user" and stage:
            is_human = (entry.get("origin") or {}).get("kind") == "human"
            add_results(stages[stage], entry, transcript, resumes=is_human)
    return [{"stage": stage, "step": "run", "agent": "main session", "starts_agent": False, "usage": usage}
            for stage, usage in stages.items()]


def collect_steps(sessions, item):
    steps, untagged = [], []
    for session in sessions:
        path = find_session(session)
        if path is None:
            WARNINGS.append(f"no transcript of session `{session}`, such as one deleted after `cleanupPeriodDays`, so its usage is left out")
            continue
        steps += main_steps(path, item)
        for subagent in glob.glob(os.path.join(path[:-len(".jsonl")], "subagents", "*.jsonl")):
            subagent_step_list, whole = subagent_steps(subagent, item)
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
    """Counts the findings in `## Findings` of the stage's document, as recording-findings.md records them."""
    path = os.path.join(folder, DOCUMENTS[stage])
    if not os.path.exists(path):
        return None
    with open(path) as file:
        text = file.read()
    findings = {"sections": [], "reviews": [], "kinds": {}, "resolutions": {}, "repeats": 0, "other": 0, "iterations": 0, "limit": False}
    section = re.search(r"^## Findings\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not section:
        return findings
    parts = re.split(r"^### (?:Review|Iteration) (\d+).*$", section.group(1), flags=re.M)
    for number, review in zip(parts[1::2], parts[2::2]):
        kinds = [kind.strip().lower() for kind in re.findall(r"^\s*- \*\*Kind\*\*: ([^\n(,]+)", review, re.M)]
        for kind in kinds:
            findings["kinds"][kind] = findings["kinds"].get(kind, 0) + 1
        for resolution in re.findall(r"^\s*- \*\*Resolution\*\*: (\w+)", review, re.M):
            resolution = resolution.lower()
            findings["resolutions"][resolution] = findings["resolutions"].get(resolution, 0) + 1
        repeats = len(re.findall(r"^\s*- \*\*Repeats\*\*:", review, re.M))
        findings["repeats"] += repeats
        is_source = bool(re.search(r"^- \*\*Source\*\*:", review, re.M))
        is_scoped = bool(re.search(r"^- \*\*Scope\*\*:", review, re.M))
        findings["sections"].append({"number": number, "kinds": kinds, "source": is_source, "scoped": is_scoped})
        if is_source:
            findings["other"] += len(kinds)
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

def weighted(usage):
    return sum(usage[key] * weight for key, weight in WEIGHTS.items())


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
    share = weighted(usage) / weighted(total) * 100 if weighted(total) else 0
    return f"{tokens(weighted(usage))} ({share:.0f}%)"


def counts(values):
    return ", ".join(f"{name} {count}" for name, count in sorted(values.items(), key=lambda pair: -pair[1])) or "–"


def failures(usage):
    count = sum(usage["failed"].values())
    return f"{count} ({', '.join(sorted(usage['failed']))})" if count else "0"


def commit_counts(usage):
    """New commits, and amends or fixups of an earlier commit."""
    if not usage["amends"]:
        return str(usage["commits"])
    return f"{usage['commits']} (+{usage['amends']} amend{'s' if usage['amends'] > 1 else ''})"


def change_size(folder, start):
    """The diff since the start commit, split into the item's documents and the rest of the repository."""
    if not start:
        return "unknown, no start commit given"
    root = subprocess.run(["git", "-C", folder, "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    if not root:
        return "unknown, not in a git repository"
    relative = os.path.relpath(folder, root)
    parent, item = os.path.split(relative)
    other = os.path.dirname(parent) if os.path.basename(parent) == "done" else os.path.join(parent, "done")
    documents = [relative, os.path.join(other, item)]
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

    return f"{stat(['.', *[':(exclude)' + path for path in documents]])}. Item documents without `metrics.md`: {stat(documents + outputs)}."


def render(item, sessions, start, steps, folder):
    stages = sorted({step["stage"] for step in steps} | {stage for stage in DOCUMENTS if os.path.exists(os.path.join(folder, DOCUMENTS[stage]))}, key=stage_index)
    findings = {stage: document_findings(folder, stage) for stage in DOCUMENTS}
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
        if step["agent"] == "main session":
            merge(main, step["usage"])

    lines = [
        f"# Metrics: {item}",
        "",
        "Generated by `metrics.py` of `snap-pipeline` from the transcripts of the run. Do not edit.",
        "",
        "- **Sessions**: " + ", ".join(f"`{session}`" for session in sessions),
        *[f"- **Warning**: {warning}." for warning in WARNINGS],
        f"- **Start commit**: `{start}`" if start else "- **Start commit**: –",
        f"- **Change**: {change_size(folder, start)}",
        "- **Commits**: counted from the git commands of the run up to the call that wrote this file, so the commit that adds this file is not included.",
        "- **Time**: from the first to the last entry, without the time the run waits for the user or works on another stage.",
        "- **Cost**: tokens weighted by price relative to an input token: cache write ×1.25 (5 min) or ×2 (1 h), cache read ×0.1, output ×5.",
        f"- **Subagent start**: median context of {tokens(statistics.median(starts))} tokens in the first turn of {len(starts)} subagents." if starts else "- **Subagent start**: –",
        f"- **Main session context**: average {tokens(context(main) / main['turns'])} tokens per turn over {main['turns']} turns." if main["turns"] else "- **Main session context**: –",
        "- **Iterations**: the full reviews of a stage, each of which starts an iteration of its loop and counts toward its limit. `(limit)` marks a loop that stopped at its limit, `(limit, unreviewed)` one whose last review found something, so the resolution of those findings is not reviewed.",
        "",
        "## Summary",
        "",
        "| Stage | Steps | Iterations | Findings | Time | Cost | Commits | Failed tool calls |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for stage in stages:
        stage_findings = findings.get(stage)
        iterations = stage_findings["iterations"] if stage_findings else 0
        iterations_cell = iterations
        if stage_findings and stage_findings.get("limit"):
            iterations_cell = f"{iterations} (limit, unreviewed)" if stage_findings["unreviewed"] else f"{iterations} (limit)"
        found_count = sum(len(kinds) for kinds in stage_findings["reviews"]) + stage_findings["other"] if stage_findings else 0
        step_count = sum(1 for step in steps if step["stage"] == stage and step["step"] in STEPS)
        lines.append(f"| {stage} | {step_count} | {iterations_cell} | {found_count} | {duration(usages[stage])} | {cost(usages[stage], total)} | "
                     f"{commit_counts(usages[stage])} | {failures(usages[stage])} |")
    all_iterations = sum(value["iterations"] for value in findings.values() if value)
    all_found = sum(sum(len(kinds) for kinds in value["reviews"]) + value["other"] for value in findings.values() if value)
    lines.append(f"| **Total** | {sum(1 for step in steps if step['step'] in STEPS)} | {all_iterations} | {all_found} | {duration(total)} | {cost(total, total)} | "
                 f"{commit_counts(total)} | {failures(total)} |")

    lines += ["", "## Findings", "", "| Stage | Iterations | Findings | Repeats | Kinds | Resolutions |", "|---|---|---|---|---|---|"]
    for stage, value in findings.items():
        if value is not None:
            found_count = sum(len(kinds) for kinds in value["reviews"]) + value["other"]
            lines.append(f"| {stage} | {value['iterations']} | {found_count} | {value['repeats']} | "
                         f"{counts(value['kinds'])} | {counts(value['resolutions'])} |")

    lines += ["", "## Steps", "",
              "The time of a main session step spans its stage, including the wait for subagents, so it is left out. "
              "A review step that checks the changes of a resolve, recorded with a `Scope`, is listed as `check`. "
              "`#` is the number of the review or check in `## Findings` of the stage's document that the step records or answers.", "",
              "| Stage | Step | # | Agent | Model | Effort | Turns | Time | Cost | Found | Tool calls | Failed | Commits |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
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
            "–" if step["agent"] == "main session" else duration(usage), cost(usage, total), result,
            counts({name: count for name, count in usage["tools"].items() if not implied_tool(name)}),
            failures(usage), f"{commit_counts(usage)} |",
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
    parser.add_argument("--session", action="append", default=[], help="a session of the run, repeatable")
    arguments = parser.parse_args()

    folder = os.path.abspath(arguments.folder.rstrip("/"))
    item = os.path.basename(folder)
    if not os.path.isdir(folder):
        # The Handover stage moves the item's folder into `done/`, so a call with the folder before the move finds it there.
        parent = os.path.dirname(folder)
        moved = os.path.join(os.path.dirname(parent), item) if os.path.basename(parent) == "done" else os.path.join(parent, "done", item)
        if not os.path.isdir(moved):
            sys.exit(f"metrics.py: no folder {folder}, neither in nor outside `done/`")
        folder = moved
    output = os.path.join(folder, "metrics.md")
    current = arguments.session or [os.environ.get("CLAUDE_CODE_SESSION_ID", "")]
    start = arguments.start or next(iter(recorded(output, "Start commit")), None)
    sessions = list(dict.fromkeys(recorded(output, "Sessions") + [session for session in current if session]))
    if not sessions:
        sys.exit("metrics.py: no session given and $CLAUDE_CODE_SESSION_ID is not set")

    steps = collect_steps(sessions, item)
    # Rendered before the file is opened, since opening it clears the recorded sessions and start commit.
    content = render(item, sessions, start, steps, folder)
    with open(output, "w") as file:
        file.write(content)
    print(f"Wrote {output}: {len(steps)} steps from {len(sessions)} session(s).")
    for warning in WARNINGS:
        print(f"Warning: {warning}.")


if __name__ == "__main__":
    main()
