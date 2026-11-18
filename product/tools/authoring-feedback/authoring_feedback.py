#!/usr/bin/env python3
"""Validate, append and aggregate Flexideo authoring feedback events."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from contextlib import closing
from datetime import date, datetime
import json
import os
from pathlib import Path
import re
import sqlite3
import sys


SCHEMA_VERSION = "1.1"
EVENT_ID_RE = re.compile(r"^AF-[A-Za-z0-9][A-Za-z0-9._-]{5,127}$")
GROUP_RE = re.compile(r"^[A-E]\.[1-6]$")
SHA_RE = re.compile(r"^[a-f0-9]{64}$")
BLOCK_RE = re.compile(
    r"(?ms)^### Authoring feedback\s*\n\s*```json\s*\n(?P<payload>.*?)\n```\s*$"
)
STAGES = {"selected", "loaded", "executed", "validated", "rated"}
OUTCOMES = {"success", "partial", "failed", "blocked", "cancelled", "unknown"}
ERROR_CATEGORIES = {
    "routing", "guidance", "tool_defect", "tool_contract", "input",
    "host_environment", "permission", "external_runtime", "validation",
    "executor_misuse", "expected_gate", "unknown",
}
ERROR_STATUSES = {"recovered", "unresolved", "expected_gate"}
ROLES = {"primary", "supplemental", "validator", "executor", "reference", "feedback_collector"}
FORBIDDEN_KEYS = {
    "password", "secret", "token", "authorization", "credentials", "prompt",
    "raw_output", "chat", "conversation",
}


class FeedbackError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise FeedbackError(message)


def require_string(value, path: str) -> None:
    require(isinstance(value, str) and bool(value.strip()), f"{path} must be a non-empty string")


def require_bounded_string(value, path: str, maximum: int, nullable: bool = False) -> None:
    if nullable and value is None:
        return
    require_string(value, path)
    require(len(value) <= maximum, f"{path} exceeds {maximum} characters")


def require_object_keys(value: dict, path: str, allowed: set[str], required: set[str]) -> None:
    require(isinstance(value, dict), f"{path} must be an object")
    missing = sorted(required - set(value))
    unexpected = sorted(set(value) - allowed)
    require(not missing, f"{path} is missing required fields: {', '.join(missing)}")
    require(not unexpected, f"{path} contains unexpected fields: {', '.join(unexpected)}")


def require_ref_list(value, path: str) -> None:
    require(isinstance(value, list), f"{path} must be an array")
    for index, item in enumerate(value):
        require_bounded_string(item, f"{path}[{index}]", 500)
    require(len(value) == len(set(value)), f"{path} must contain unique values")


def reject_forbidden_keys(value, path="event") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            require(key.casefold() not in FORBIDDEN_KEYS, f"{path}.{key} is forbidden")
            reject_forbidden_keys(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            reject_forbidden_keys(child, f"{path}[{index}]")


def validate_event(event: dict) -> dict:
    require(isinstance(event, dict), "event must be an object")
    reject_forbidden_keys(event)
    required = {
        "schema_version", "event_id", "run_id", "recorded_at", "project_ref",
        "task", "usages", "errors", "completion", "human_feedback",
        "evidence_refs", "privacy",
    }
    modern = event.get("schema_version") == "1.1"
    if modern:
        required |= {"checkpoint", "context", "observations"}
    require_object_keys(event, "event", required | {"resolution"}, required)
    require(event["schema_version"] in {"1.0", "1.1"}, "unsupported schema_version")
    require_bounded_string(event["event_id"], "event_id", 131)
    require(bool(EVENT_ID_RE.fullmatch(event["event_id"])), "invalid event_id")
    require_bounded_string(event["run_id"], "run_id", 160)
    require_bounded_string(event["recorded_at"], "recorded_at", 80)
    try:
        recorded_at = datetime.fromisoformat(event["recorded_at"].replace("Z", "+00:00"))
    except ValueError as exc:
        raise FeedbackError("recorded_at must be ISO 8601 with timezone") from exc
    require(recorded_at.tzinfo is not None, "recorded_at must include timezone")
    require_bounded_string(event["project_ref"], "project_ref", 300)
    if modern:
        checkpoint = event["checkpoint"]
        require_object_keys(checkpoint, "checkpoint", {"sequence", "final"}, {"sequence", "final"})
        require(type(checkpoint["sequence"]) is int and checkpoint["sequence"] > 0, "checkpoint.sequence must be a positive integer")
        require(type(checkpoint["final"]) is bool, "checkpoint.final must be boolean")
        context = event["context"]
        context_keys = {"task_type", "environment", "host", "runtime_version", "baseline_ref"}
        require_object_keys(context, "context", context_keys, context_keys)
        for key in context_keys:
            require_bounded_string(context[key], f"context.{key}", 500)
        require(isinstance(event["observations"], list), "observations must be an array")
        observation_ids = set()
        for observation in event["observations"]:
            keys = {"observation_id", "summary", "state", "requires_follow_up", "evidence_refs"}
            require_object_keys(observation, "observation", keys, keys)
            require_bounded_string(observation["observation_id"], "observation_id", 160)
            require(observation["observation_id"] not in observation_ids, "duplicate observation_id")
            observation_ids.add(observation["observation_id"])
            require_bounded_string(observation["summary"], "observation.summary", 1000)
            require(observation["state"] in {"confirmed", "hypothesis", "unknown"}, "observation.state is invalid")
            require(type(observation["requires_follow_up"]) is bool, "observation.requires_follow_up must be boolean")
            require_ref_list(observation["evidence_refs"], "observation.evidence_refs")

    task = event["task"]
    require_object_keys(task, "task", {"summary", "purpose_refs"}, {"summary", "purpose_refs"})
    require_bounded_string(task["summary"], "task.summary", 1000)
    require_ref_list(task["purpose_refs"], "task.purpose_refs")

    resolution = event.get("resolution")
    if resolution is not None:
        resolution_keys = {"assembly_id", "resolution_id", "capability_lock_ref", "map_version", "map_sha256"}
        require_object_keys(resolution, "resolution", resolution_keys, set())
        for key, maximum in (("assembly_id", 160), ("resolution_id", 160), ("capability_lock_ref", 500), ("map_version", 80)):
            if key in resolution:
                require_bounded_string(resolution[key], f"resolution.{key}", maximum, nullable=True)
        if "map_sha256" in resolution:
            digest = resolution["map_sha256"]
            require(digest is None or (isinstance(digest, str) and SHA_RE.fullmatch(digest)), "resolution.map_sha256 is invalid")

    usages = event["usages"]
    require(isinstance(usages, list) and usages, "usages must be a non-empty array")
    usage_ids = set()
    logical_usages = set()
    for index, usage in enumerate(usages):
        path = f"usages[{index}]"
        required_usage = {"usage_id", "kind", "id", "product", "group_id", "source", "role", "stages", "call_count", "retry_count", "outcome"}
        if modern:
            required_usage |= {"evidence_refs", "validation_state"}
        allowed_usage = required_usage | {"version", "sha256", "attribution_confidence"}
        require_object_keys(usage, path, allowed_usage, required_usage)
        for key in ("usage_id", "id", "product", "source"):
            maximum = {"usage_id": 160, "id": 200, "product": 120, "source": 500}[key]
            require_bounded_string(usage[key], f"{path}.{key}", maximum)
        require(usage["usage_id"] not in usage_ids, f"duplicate usage_id {usage['usage_id']}")
        usage_ids.add(usage["usage_id"])
        require(usage.get("kind") in {"skill", "tool", "validator"}, f"{path}.kind is invalid")
        group = usage.get("group_id")
        require(group is None or (isinstance(group, str) and GROUP_RE.fullmatch(group)), f"{path}.group_id is invalid")
        digest = usage.get("sha256")
        require(digest is None or (isinstance(digest, str) and SHA_RE.fullmatch(digest)), f"{path}.sha256 is invalid")
        if "version" in usage:
            require_bounded_string(usage["version"], f"{path}.version", 120, nullable=True)
        require(usage["role"] in ROLES, f"{path}.role is invalid")
        version_identity = digest or usage.get("version") or "unversioned"
        logical_key = (usage["product"], usage["kind"], usage["id"], version_identity, usage["role"])
        require(logical_key not in logical_usages, f"{path} duplicates one logical run/version/role use")
        logical_usages.add(logical_key)
        stages = usage.get("stages")
        require(isinstance(stages, list) and stages, f"{path}.stages must be non-empty")
        require(len(stages) == len(set(stages)) and set(stages) <= STAGES, f"{path}.stages is invalid")
        require(usage.get("outcome") in OUTCOMES, f"{path}.outcome is invalid")
        for key in ("call_count", "retry_count"):
            require(isinstance(usage.get(key), int) and not isinstance(usage[key], bool) and usage[key] >= 0, f"{path}.{key} is invalid")
        confidence = usage.get("attribution_confidence")
        require(confidence is None or (isinstance(confidence, (int, float)) and not isinstance(confidence, bool) and 0 <= confidence <= 1), f"{path}.attribution_confidence is invalid")
        if modern:
            require_ref_list(usage["evidence_refs"], f"{path}.evidence_refs")
            require(usage["validation_state"] in {"PASS", "FAIL", "PARTIAL", "NOT_RUN", "UNKNOWN"}, f"{path}.validation_state is invalid")
            require("validated" not in stages or usage["validation_state"] not in {"NOT_RUN", "UNKNOWN"}, f"{path}: validated requires a validation result")
            require("executed" not in stages or (usage["call_count"] > 0 and usage["evidence_refs"]), f"{path}: executed requires calls and evidence")
            require(usage["retry_count"] <= usage["call_count"], f"{path}: retries cannot exceed total calls")

    errors = event["errors"]
    require(isinstance(errors, list), "errors must be an array")
    error_ids = set()
    for index, error in enumerate(errors):
        path = f"errors[{index}]"
        required_error = {"error_id", "category", "status", "summary", "usage_ids", "evidence_refs"}
        if modern:
            required_error |= {"cause_status", "cause_summary"}
        allowed_error = required_error | {"detected_by_usage_id", "recovered_by_usage_id"}
        if modern:
            allowed_error.add("diagnostic_id")
        require_object_keys(error, path, allowed_error, required_error)
        require_bounded_string(error["error_id"], f"{path}.error_id", 160)
        require(error["error_id"] not in error_ids, f"duplicate error_id {error['error_id']}")
        error_ids.add(error["error_id"])
        require(error.get("category") in ERROR_CATEGORIES, f"{path}.category is invalid")
        require(error.get("status") in ERROR_STATUSES, f"{path}.status is invalid")
        require_bounded_string(error["summary"], f"{path}.summary", 1000)
        linked = error.get("usage_ids")
        require(isinstance(linked, list) and len(linked) == len(set(linked)) and set(linked) <= usage_ids, f"{path}.usage_ids contains duplicate or unknown usage")
        for key in ("detected_by_usage_id", "recovered_by_usage_id"):
            ref = error.get(key)
            require(ref is None or ref in usage_ids, f"{path}.{key} contains unknown usage")
        require_ref_list(error["evidence_refs"], f"{path}.evidence_refs")
        if modern:
            require(error["cause_status"] in {"confirmed", "hypothesis", "unknown"}, f"{path}.cause_status is invalid")
            require_bounded_string(error["cause_summary"], f"{path}.cause_summary", 1000)
            require(error["cause_status"] != "confirmed" or error["evidence_refs"], f"{path}: confirmed cause requires evidence")
            if "diagnostic_id" in error:
                require_bounded_string(error["diagnostic_id"], f"{path}.diagnostic_id", 200, nullable=True)

    completion = event["completion"]
    completion_keys = {"outcome", "validation_state", "successful_factors", "dead_ends"}
    require_object_keys(completion, "completion", completion_keys, completion_keys)
    require(completion.get("outcome") in OUTCOMES, "completion.outcome is invalid")
    require(completion.get("validation_state") in {"PASS", "FAIL", "PARTIAL", "NOT_RUN", "UNKNOWN"}, "completion.validation_state is invalid")
    require(isinstance(completion.get("successful_factors"), list), "completion.successful_factors must be an array")
    require(isinstance(completion.get("dead_ends"), list), "completion.dead_ends must be an array")
    for index, factor in enumerate(completion["successful_factors"]):
        require_bounded_string(factor, f"completion.successful_factors[{index}]", 1000)
    for index, dead_end in enumerate(completion["dead_ends"]):
        path = f"completion.dead_ends[{index}]"
        required_dead_end = {"summary", "reason_abandoned"}
        require_object_keys(dead_end, path, required_dead_end | {"replacement_ref"}, required_dead_end)
        require_bounded_string(dead_end["summary"], f"{path}.summary", 1000)
        require_bounded_string(dead_end["reason_abandoned"], f"{path}.reason_abandoned", 1000)
        if "replacement_ref" in dead_end:
            require_bounded_string(dead_end["replacement_ref"], f"{path}.replacement_ref", 500, nullable=True)

    human = event["human_feedback"]
    required_human = {"status", "scope"}
    require_object_keys(human, "human_feedback", required_human | {"usage_ids", "rating_1_5", "comment"}, required_human)
    require(human.get("status") in {"not_asked", "requested", "received", "declined", "not_provided"}, "human_feedback.status is invalid")
    require(human.get("scope") in {"run", "usage"}, "human_feedback.scope is invalid")
    rating = human.get("rating_1_5")
    if human["status"] == "received":
        require(type(rating) is int and 1 <= rating <= 5, "received human feedback requires rating_1_5")
    else:
        require(rating is None, "rating_1_5 is allowed only for received feedback")
    if "usage_ids" in human:
        linked = human["usage_ids"]
        require(isinstance(linked, list) and len(linked) == len(set(linked)) and set(linked) <= usage_ids, "human_feedback.usage_ids contains duplicate or unknown usage")
    if "comment" in human:
        require_bounded_string(human["comment"], "human_feedback.comment", 2000, nullable=True)

    require_ref_list(event["evidence_refs"], "evidence_refs")
    privacy = event["privacy"]
    privacy_keys = {"classification", "redacted"}
    require_object_keys(privacy, "privacy", privacy_keys, privacy_keys)
    require(privacy.get("classification") in {"internal", "client_confidential", "public"}, "privacy.classification is invalid")
    require(isinstance(privacy.get("redacted"), bool), "privacy.redacted must be boolean")
    if modern:
        pending = any(item["requires_follow_up"] for item in event["observations"])
        if pending:
            require(completion["outcome"] != "success" and completion["validation_state"] != "PASS", "pending material observations require partial or unresolved completion")
        require(all("rated" not in usage["stages"] or (human["status"] == "received" and human["scope"] == "usage" and usage["usage_id"] in human.get("usage_ids", [])) for usage in usages), "rated requires matching usage-scoped human feedback")
    return event


def load_event(path: Path) -> dict:
    try:
        event = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise FeedbackError(f"cannot read event: {exc}") from exc
    return validate_event(event)


def log_files(root: Path) -> list[Path]:
    logs = root / ".logs"
    return sorted(logs.glob("????/??/????-??-??.md")) if logs.is_dir() else []


def embedded_events(root: Path):
    seen = set()
    for path in log_files(root):
        text = path.read_text(encoding="utf-8", errors="strict")
        matches = list(BLOCK_RE.finditer(text))
        markers = len(re.findall(r"^### Authoring feedback\s*$", text, re.MULTILINE))
        require(markers == len(matches), f"{path}: malformed or unclosed Authoring feedback block")
        for match in matches:
            try:
                event = json.loads(match.group("payload"))
            except json.JSONDecodeError as exc:
                raise FeedbackError(f"{path}: invalid embedded JSON: {exc}") from exc
            event = validate_event(event)
            require(event["event_id"] not in seen, f"duplicate event_id across work logs: {event['event_id']}")
            seen.add(event["event_id"])
            yield path, event


def repository(value: str) -> Path:
    root = Path(value).resolve()
    if not root.is_dir():
        raise argparse.ArgumentTypeError(f"repository does not exist: {root}")
    if not (root / ".logs" / "README.md").is_file():
        raise argparse.ArgumentTypeError(f"repository has no .logs/README.md: {root}")
    return root


def event_status(outcome: str) -> str:
    return {"success": "done", "partial": "partial", "blocked": "blocked"}.get(outcome, "partial")


def record_event(root: Path, event: dict, selected_date: date | None = None) -> Path:
    event = validate_event(event)
    previous_events = []
    for path, existing in embedded_events(root):
        previous_events.append(existing)
        if existing["event_id"] == event["event_id"]:
            raise FeedbackError(f"duplicate event_id {event['event_id']} in {path}")
    snapshots(previous_events + [event])
    now = datetime.now().astimezone()
    day = selected_date or now.date()
    path = root / ".logs" / day.strftime("%Y") / day.strftime("%m") / f"{day.isoformat()}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        current = path.read_text(encoding="utf-8")
        require(current.startswith(f"# Pracovní log — {day.isoformat()}\n"), f"invalid work-log header: {path}")
    else:
        current = f"# Pracovní log — {day.isoformat()}\n\n"
        path.write_text(current, encoding="utf-8", newline="\n")
    timestamp = now.strftime("%H:%M") if day == now.date() else "00:00"
    products = sorted({usage["product"] for usage in event["usages"]})
    tags = ", ".join(["`authoring-feedback`", *[f"`{item}`" for item in products]])
    refs = list(dict.fromkeys(event["task"]["purpose_refs"] + event["evidence_refs"]))
    def display_ref(ref):
        if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", ref) and not re.match(r"^[A-Za-z]:[\\/]", ref):
            return f"- {ref}"
        local = root / ref.split("#", 1)[0]
        try:
            target = os.path.relpath(local, path.parent).replace("\\", "/")
        except ValueError:  # Windows evidence may live on another drive.
            target = local.as_posix()
        if "#" in ref:
            target += "#" + ref.split("#", 1)[1]
        return f"- [{ref}](<{target}>)"
    reference_lines = "\n".join(display_ref(item) for item in refs) if refs else "- Žádné."
    entry = (
        f"## {timestamp} — Authoring feedback: {event['task']['summary']}\n"
        f"- ID: `{event['event_id']}`\n"
        "- Typ: `investigation`\n"
        f"- Stav: `{event_status(event['completion']['outcome'])}`\n"
        f"- Témata: {tags}\n\n"
        "### Shrnutí\n\n"
        f"Authoring run `{event['run_id']}` skončil jako `{event['completion']['outcome']}`; "
        f"validace: `{event['completion']['validation_state']}`.\n\n"
        "### Změněné soubory\n\n"
        "- Neuvedeny; tento záznam eviduje průběh a účinnost authoringového běhu.\n\n"
        "### Ověření\n\n"
        "- Authoring Feedback Event prošel strukturální validací před zápisem.\n\n"
        "### Authoring feedback\n\n"
        "```json\n"
        f"{json.dumps(event, ensure_ascii=False, indent=2, sort_keys=True)}\n"
        "```\n\n"
        "### Odkazy\n\n"
        f"{reference_lines}\n"
    )
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        if current and not current.endswith("\n\n"):
            stream.write("\n")
        stream.write(entry)
    return path


def aggregate(root: Path) -> dict:
    return aggregate_events([event for _, event in embedded_events(root)])


def canonical(event: dict) -> str:
    return json.dumps(event, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def usage_identity(usage: dict) -> tuple:
    return (usage["product"], usage["kind"], usage["id"],
            usage.get("sha256") or usage.get("version") or "unversioned", usage["role"])


def snapshots(events: list[dict]) -> tuple[list[dict], list[str]]:
    """Select cumulative observations; never sum checkpoint counters."""
    unique = {}
    runs = defaultdict(list)
    warnings = []
    for event in events:
        validate_event(event)
        key = (event["project_ref"], event["event_id"])
        if key in unique:
            require(canonical(unique[key]) == canonical(event), f"conflicting event identity: {key}")
            continue
        unique[key] = event
        runs[(event["project_ref"], event["run_id"])].append(event)
    results = []
    for key, items in sorted(runs.items()):
        modern = [item for item in items if item["schema_version"] == "1.1"]
        if modern:
            modern.sort(key=lambda item: item["checkpoint"]["sequence"])
            prior = None
            for item in modern:
                if prior:
                    require(item["checkpoint"]["sequence"] != prior["checkpoint"]["sequence"], f"conflicting checkpoint sequence: {key}")
                    for section, id_key in (("usages", "usage_id"), ("errors", "error_id"), ("observations", "observation_id")):
                        before = {value[id_key]: value for value in prior[section]}
                        after = {value[id_key]: value for value in item[section]}
                        require(before.keys() <= after.keys(), f"checkpoint drops {section}: {key}")
                        if section == "usages":
                            for uid, value in before.items():
                                new = after[uid]
                                require(usage_identity(value) == usage_identity(new), f"checkpoint changes usage identity: {uid}")
                                require(set(value["stages"]) <= set(new["stages"]), f"checkpoint drops stages: {uid}")
                                require(new["call_count"] >= value["call_count"] and new["retry_count"] >= value["retry_count"], f"checkpoint counters decrease: {uid}")
                prior = item
            results.append(modern[-1])
            if len(modern) != len(items):
                warnings.append(f"{key}: legacy observations superseded by explicit cumulative snapshot")
        else:
            # v1.0 did not define delta versus snapshot. Union identity and use
            # maximum observed counters as a lower bound, with visible ambiguity.
            items.sort(key=lambda item: (datetime.fromisoformat(item["recorded_at"].replace("Z", "+00:00")), item["event_id"]))
            merged = json.loads(canonical(items[-1]))
            usages, errors = {}, {}
            for item in items:
                for usage in item["usages"]:
                    identity = usage_identity(usage)
                    previous = usages.get(identity)
                    value = dict(usage)
                    if previous:
                        value["stages"] = sorted(set(previous["stages"]) | set(usage["stages"]))
                        for counter in ("call_count", "retry_count"):
                            value[counter] = max(previous[counter], usage[counter])
                    usages[identity] = value
                for error in item["errors"]:
                    errors[error["error_id"]] = error
            merged["usages"], merged["errors"] = list(usages.values()), list(errors.values())
            results.append(merged)
            if len(items) > 1:
                warnings.append(f"{key}: legacy repeated run; counters are lower bounds, attribution may be incomplete")
    return results, warnings


def aggregate_events(events: list[dict]) -> dict:
    selected, warnings = snapshots(events)
    capabilities = {}
    unattributed = []
    quality = Counter()
    run_ratings = []
    cause_counts = Counter()
    diagnostic_counts = Counter()
    patterns = {}
    for event in selected:
        by_usage = {}
        context = event.get("context", {"task_type": "unknown", "environment": "unknown", "host": "unknown", "runtime_version": "unknown"})
        context_key = canonical({key: context[key] for key in ("task_type", "environment", "host", "runtime_version")})
        if event["schema_version"] == "1.0":
            quality["legacy_runs"] += 1
        elif not event["checkpoint"]["final"]:
            quality["unfinished_runs"] += 1
        human = event["human_feedback"]
        if human["status"] == "received" and human["scope"] == "run":
            run_ratings.append(human["rating_1_5"])
        for usage in event["usages"]:
            identity = usage_identity(usage)
            key = f"{identity[0]}:{identity[1]}:{identity[2]}@{identity[3]}#{identity[4]}"
            by_usage[usage["usage_id"]] = key
            if key not in capabilities:
                capabilities[key] = {
                    "logical_use_count": 0, "distinct_run_count": 0, "executed_use_count": 0,
                    "projects": set(), **{stage: 0 for stage in STAGES},
                    "call_count": 0, "retry_count": 0, "outcomes": Counter(),
                    "executed_outcomes": Counter(), "errors": Counter(), "cause_statuses": Counter(),
                    "recovered_errors": 0, "detected_errors": 0, "recovery_credit": 0,
                    "usage_ratings": [], "context_breakdown": {},
                }
            item = capabilities[key]
            item["logical_use_count"] += 1
            item["distinct_run_count"] += 1
            item["projects"].add(event["project_ref"])
            for stage in STAGES:
                item[stage] += int(stage in usage["stages"])
            for counter in ("call_count", "retry_count"):
                item[counter] += usage[counter]
            item["outcomes"][usage["outcome"]] += 1
            if "executed" in usage["stages"]:
                item["executed_use_count"] += 1
                item["executed_outcomes"][usage["outcome"]] += 1
                bucket = item["context_breakdown"].setdefault(context_key, Counter())
                bucket[usage["outcome"]] += 1
            if not usage.get("sha256"):
                quality["usages_without_digest"] += 1
            if not usage.get("evidence_refs"):
                quality["usages_without_direct_evidence"] += 1
            if human["status"] == "received" and human["scope"] == "usage" and usage["usage_id"] in human.get("usage_ids", []):
                item["usage_ratings"].append(human["rating_1_5"])
        for error in event["errors"]:
            cause = error.get("cause_status", "unknown")
            cause_counts[cause] += 1
            diagnostic_counts[error.get("diagnostic_id") or "unknown"] += 1
            pattern_key = canonical({"category": error["category"], "diagnostic_id": error.get("diagnostic_id"),
                                     "cause_status": cause, "cause_summary": error.get("cause_summary", "unknown")})
            pattern = patterns.setdefault(pattern_key, {"error_count": 0, "projects": set(), "runs": set(), "statuses": Counter(), "summaries": Counter()})
            pattern["error_count"] += 1
            pattern["projects"].add(event["project_ref"])
            pattern["runs"].add((event["project_ref"], event["run_id"]))
            pattern["statuses"][error["status"]] += 1
            pattern["summaries"][error["summary"]] += 1
            if cause == "unknown":
                quality["errors_without_confirmed_or_hypothesized_cause"] += 1
            if not error["usage_ids"]:
                unattributed.append({"project_ref": event["project_ref"], "run_id": event["run_id"], **error})
            for uid in error["usage_ids"]:
                key = by_usage.get(uid)
                if key is None:
                    quality["legacy_unresolved_usage_links"] += 1
                    continue
                item = capabilities[key]
                item["errors"][error["category"]] += 1
                item["cause_statuses"][cause] += 1
                item["recovered_errors"] += int(error["status"] == "recovered")
            for field, counter in (("detected_by_usage_id", "detected_errors"), ("recovered_by_usage_id", "recovery_credit")):
                key = by_usage.get(error.get(field))
                if key is not None and (counter != "recovery_credit" or error["status"] == "recovered"):
                    capabilities[key][counter] += 1
    def rating_summary(values):
        return {"count": len(values), "distribution": dict(sorted(Counter(values).items())),
                "mean": sum(values) / len(values) if values else None}
    for item in capabilities.values():
        item["project_count"] = len(item.pop("projects"))
        outcomes = item["executed_outcomes"]
        denominator = sum(value for outcome, value in outcomes.items() if outcome != "unknown")
        item["known_executed_outcome_count"] = denominator
        item["success_rate"] = outcomes["success"] / denominator if denominator else None
        item["usage_ratings"] = rating_summary(item["usage_ratings"])
    for pattern in patterns.values():
        pattern["project_count"] = len(pattern.pop("projects"))
        pattern["run_count"] = len(pattern.pop("runs"))
    return {
        "schema_version": SCHEMA_VERSION,
        "event_count": len({(event["project_ref"], event["event_id"]) for event in events}),
        "run_count": len(selected), "project_count": len({event["project_ref"] for event in selected}),
        "capabilities": dict(sorted(capabilities.items())), "unattributed_errors": unattributed,
        "cause_statuses": dict(cause_counts), "diagnostic_counts": dict(diagnostic_counts),
        "error_patterns": patterns,
        "quality": dict(quality), "warnings": warnings, "run_ratings": rating_summary(run_ratings),
        "interpretation": "Observed outcomes, not causal proof. Missing runs are not measurable without an independent trace. Legacy repeated counters are lower bounds. Compare context and sample size; no automatic ranking.",
    }


def check_completion(root: Path, run_id: str, expected=None, expected_usages=(), expected_errors=(), expected_observations=()) -> dict:
    events = [event for _, event in embedded_events(root) if event["run_id"] == run_id]
    require(bool(events), f"MISSING_EVENT: {run_id}")
    selected, warnings = snapshots(events)
    require(len(selected) == 1, "ambiguous project_ref for run")
    event = selected[0]
    require(event["schema_version"] == "1.1" and event["checkpoint"]["final"], "run has no final v1.1 checkpoint")
    if expected is not None:
        require(canonical(expected) == canonical(event), "recorded checkpoint differs from the current run draft")
    for section, id_key, requested in (("usages", "usage_id", expected_usages), ("errors", "error_id", expected_errors), ("observations", "observation_id", expected_observations)):
        require(set(requested) <= {item[id_key] for item in event[section]}, f"missing expected {section}")
    refs = list(event["evidence_refs"])
    for section in ("usages", "errors", "observations"):
        refs.extend(ref for item in event[section] for ref in item["evidence_refs"])
    external = set()
    for ref in set(refs):
        if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", ref) and not re.match(r"^[A-Za-z]:[\\/]", ref):
            external.add(ref)
            continue
        local = root / ref.split("#", 1)[0]
        require(local.exists(), f"missing local evidence: {ref}")
    return {"event_id": event["event_id"], "run_id": run_id,
            "compared_with_current_draft": expected is not None,
            "log": next(str(path.relative_to(root)) for path, item in embedded_events(root) if item["event_id"] == event["event_id"]),
            "external_refs_not_verified": sorted(external), "warnings": warnings}


def store_path(value: str) -> Path:
    candidate = Path(value).absolute()
    require(not any(parent.is_symlink() or (hasattr(parent, "is_junction") and parent.is_junction())
                    for parent in (candidate, *candidate.parents)), "store path must not traverse reparse points")
    path = candidate.resolve()
    require(path.suffix == ".sqlite", "store must be an explicit .sqlite file")
    require(not any(part.casefold() in {"product", ".logs", ".git", "credentials"} for part in path.parts), "store belongs outside product, logs, Git and credentials")
    require(not any((parent / "assembly.lock.json").is_file() for parent in path.parents), "store must be outside the installed assembly")
    return path


def collect(roots: list[Path], path: Path) -> dict:
    """Atomic, additive, offline cache. Source logs remain authoritative."""
    path = store_path(str(path))
    roots = [root.resolve() for root in roots]
    records = [(root, log, event) for root in roots for log, event in embedded_events(root)]
    # Reject invalid cumulative histories before touching the cache.
    snapshots([event for _, _, event in records])
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS metadata (version INTEGER NOT NULL)")
        versions = db.execute("SELECT version FROM metadata").fetchall()
        require(not versions or versions == [(1,)], "unsupported collection schema")
        if not versions:
            db.execute("INSERT INTO metadata VALUES (1)")
        db.execute("CREATE TABLE IF NOT EXISTS events (project_ref TEXT, event_id TEXT, digest TEXT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(project_ref,event_id))")
        db.execute("CREATE TABLE IF NOT EXISTS sources (project_ref TEXT, event_id TEXT, project_root TEXT, log_ref TEXT, PRIMARY KEY(project_ref,event_id,project_root,log_ref))")
        inserted = 0
        for root, log, event in records:
            payload = canonical(event)
            digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
            key = (event["project_ref"], event["event_id"])
            previous = db.execute("SELECT digest FROM events WHERE project_ref=? AND event_id=?", key).fetchone()
            require(previous is None or previous[0] == digest, f"conflicting stored event: {key}")
            source_roots = {row[0] for row in db.execute("SELECT DISTINCT project_root FROM sources WHERE project_ref=?", (event["project_ref"],))}
            require(not source_roots or str(root) in source_roots or previous is not None,
                    f"project_ref collision between source roots: {event['project_ref']}")
            if previous is None:
                db.execute("INSERT INTO events VALUES (?,?,?,?)", (*key, digest, payload))
                inserted += 1
            db.execute("INSERT OR IGNORE INTO sources VALUES (?,?,?,?)", (*key, str(root), log.relative_to(root).as_posix()))
        stored = [json.loads(row[0]) for row in db.execute("SELECT payload FROM events")]
        snapshots(stored)
    return {"inserted": inserted, "unchanged": len(records) - inserted, "event_count": len(stored), "store": str(path)}


def stored_events(path: Path) -> list[dict]:
    require(path.is_file(), "collection does not exist")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        require(db.execute("SELECT version FROM metadata").fetchall() == [(1,)], "unsupported collection schema")
        events = []
        for project_ref, event_id, digest, payload in db.execute("SELECT project_ref,event_id,digest,payload FROM events"):
            require(hashlib.sha256(payload.encode("utf-8")).hexdigest() == digest, "stored payload digest mismatch")
            event = json.loads(payload)
            require((event["project_ref"], event["event_id"]) == (project_ref, event_id), "stored identity mismatch")
            events.append(validate_event(event))
        return events


def command_validate_event(args) -> int:
    event = load_event(args.event)
    print(f"PASS: {event['event_id']}")
    return 0


def command_record(args) -> int:
    event = load_event(args.event)
    path = record_event(args.repository, event, args.date)
    print(path.relative_to(args.repository).as_posix())
    print(event["event_id"])
    return 0


def command_validate(args) -> int:
    events = list(embedded_events(args.repository))
    ids = [event["event_id"] for _path, event in events]
    require(len(ids) == len(set(ids)), "duplicate event_id across work logs")
    snapshots([event for _, event in events])
    print(f"PASS: {len(events)} authoring feedback event(s)")
    return 0


def command_scan(args) -> int:
    print(json.dumps(aggregate(args.repository), ensure_ascii=False, indent=2, sort_keys=True))
    return 0


def command_check_completion(args) -> int:
    expected = load_event(args.event) if args.event else None
    print(json.dumps(check_completion(args.repository, args.run_id, expected,
        args.expected_usage, args.expected_error, args.expected_observation), ensure_ascii=False, indent=2))
    return 0


def command_collect(args) -> int:
    print(json.dumps(collect(args.projects, store_path(args.store)), ensure_ascii=False, indent=2))
    return 0


def command_report(args) -> int:
    events = stored_events(store_path(args.store))
    # Filter snapshots, not checkpoints; a context change must not resurrect an
    # earlier observation of the same run.
    selected, _ = snapshots(events)
    selected = [event for event in selected if
        (not args.project_ref or event["project_ref"] == args.project_ref) and
        (not args.environment or event.get("context", {}).get("environment") == args.environment) and
        (not args.task_type or event.get("context", {}).get("task_type") == args.task_type)]
    selected_runs = {(event["project_ref"], event["run_id"]) for event in selected}
    result = aggregate_events([event for event in events if (event["project_ref"], event["run_id"]) in selected_runs])
    result["source_event_count"] = len(events)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


def parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("date must use YYYY-MM-DD") from exc


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    validate_event_parser = commands.add_parser("validate-event")
    validate_event_parser.add_argument("--event", type=Path, required=True)
    validate_event_parser.set_defaults(func=command_validate_event)
    record_parser = commands.add_parser("record")
    record_parser.add_argument("repository", type=repository)
    record_parser.add_argument("--event", type=Path, required=True)
    record_parser.add_argument("--date", type=parse_date)
    record_parser.set_defaults(func=command_record)
    validate_parser = commands.add_parser("validate")
    validate_parser.add_argument("repository", type=repository)
    validate_parser.set_defaults(func=command_validate)
    scan_parser = commands.add_parser("scan")
    scan_parser.add_argument("repository", type=repository)
    scan_parser.set_defaults(func=command_scan)
    check = commands.add_parser("check-completion", help="Verify a recorded final checkpoint against current run evidence")
    check.add_argument("repository", type=repository)
    check.add_argument("--run-id", required=True)
    check.add_argument("--event", type=Path, help="Current safe cumulative event draft; must match the recorded checkpoint")
    check.add_argument("--expected-usage", action="append", default=[])
    check.add_argument("--expected-error", action="append", default=[])
    check.add_argument("--expected-observation", action="append", default=[])
    check.set_defaults(func=command_check_completion)
    collection = commands.add_parser("collect", help="Import explicit project logs into an additive local SQLite cache")
    collection.add_argument("projects", type=repository, nargs="+")
    collection.add_argument("--store", required=True)
    collection.set_defaults(func=command_collect)
    report = commands.add_parser("report", help="Aggregate the local collection without contacting projects or the network")
    report.add_argument("--store", required=True)
    report.add_argument("--project-ref")
    report.add_argument("--environment")
    report.add_argument("--task-type")
    report.set_defaults(func=command_report)
    return root


def main() -> int:
    try:
        args = parser().parse_args()
        return args.func(args)
    except (FeedbackError, OSError, sqlite3.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
