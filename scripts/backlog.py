"""Validate, render, and optionally publish the DoubleCheck issue backlog.

Local commands use only Python's standard library. Publishing uses an already
authenticated GitHub CLI; no credentials are read or stored by this script.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "backlog.json"
OUTPUT = ROOT / "docs" / "BACKLOG.md"


def validate(data: dict) -> list[dict]:
    """Validate metadata and return a stable dependency-first issue order."""
    if data.get("schema_version") != 1:
        raise ValueError("Unsupported backlog schema")
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", data["repository"]):
        raise ValueError("Repository must be OWNER/REPO")
    milestone_ids = [m["id"] for m in data["milestones"]]
    if len(set(milestone_ids)) != len(milestone_ids):
        raise ValueError("Duplicate milestone IDs")
    issues = data["issues"]
    by_id = {i["id"]: i for i in issues}
    if len(by_id) != len(issues):
        raise ValueError("Duplicate issue IDs")
    for issue in issues:
        key = issue["id"]
        if not re.fullmatch(r"DC-\d{3}", key):
            raise ValueError(f"Invalid issue ID: {key}")
        for field in ("title", "objective", "demo", "area"):
            if not isinstance(issue[field], str) or not issue[field].strip():
                raise ValueError(f"{key}: missing {field}")
        for field in ("implementation", "acceptance", "tests", "files"):
            if not issue[field] or not all(isinstance(x, str) and x.strip() for x in issue[field]):
                raise ValueError(f"{key}: missing {field}")
        if issue["milestone"] not in milestone_ids:
            raise ValueError(f"{key}: unknown milestone")
        if issue["priority"] not in ("P0", "P1", "P2"):
            raise ValueError(f"{key}: invalid priority")
        if issue["lane"] not in ("A", "B", "C", "shared"):
            raise ValueError(f"{key}: invalid lane")
        if issue["kind"] not in ("feature", "experiment", "release", "maintenance"):
            raise ValueError(f"{key}: invalid kind")
        if issue["size"] not in ("S", "M", "L"):
            raise ValueError(f"{key}: invalid size")
        if len(issue["dependencies"]) != len(set(issue["dependencies"])):
            raise ValueError(f"{key}: duplicate dependency")
        for dependency in issue["dependencies"]:
            if dependency not in by_id:
                raise ValueError(f"{key}: unknown dependency {dependency}")
            if milestone_ids.index(by_id[dependency]["milestone"]) > milestone_ids.index(issue["milestone"]):
                raise ValueError(f"{key}: depends on a later milestone")
    ordered, visiting, visited = [], set(), set()

    def visit(key: str) -> None:
        if key in visiting:
            raise ValueError(f"Dependency cycle at {key}")
        if key in visited:
            return
        visiting.add(key)
        for dependency in by_id[key]["dependencies"]:
            visit(dependency)
        visiting.remove(key)
        visited.add(key)
        ordered.append(by_id[key])

    for issue in issues:
        visit(issue["id"])
    return ordered


def labels(issue: dict) -> list[str]:
    return [f"area:{issue['area']}", f"priority:{issue['priority']}", f"type:{issue['kind']}"]


def issue_body(issue: dict, numbers: dict[str, int] | None = None) -> str:
    numbers = numbers or {}
    dependencies = ", ".join(
        f"{key} (#{numbers[key]})" if key in numbers else key
        for key in issue["dependencies"]
    ) or "None"
    lines = [
        f"<!-- doublecheck:{issue['id']} -->",
        issue["objective"], "",
        f"**Milestone:** {issue['milestone']} | **Area:** {issue['area']} | "
        f"**Suggested lane:** {issue['lane']} | **Priority:** {issue['priority']} | **Size:** {issue['size']}", "",
        f"**Blocking dependencies:** {dependencies}", "",
        "Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.", "",
        "## Files / modules", "",
        *[f"- `{path}`" for path in issue["files"]], "",
    ]
    for title, field, checkbox in (
        ("Implementation", "implementation", False),
        ("Acceptance criteria", "acceptance", True),
        ("Verification", "tests", True),
    ):
        lines.extend([f"## {title}", ""])
        lines.extend(f"- {'[ ] ' if checkbox else ''}{item}" for item in issue[field])
        lines.append("")
    lines.extend([
        "## Demonstration / PR evidence", "", issue["demo"], "",
        "## Definition of done", "",
        "- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.",
        "- [ ] Documentation/configuration and shared contracts reflect the implementation.",
        "- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.",
        "- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.", "",
        "An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.", "",
        "See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.",
    ])
    return "\n".join(lines) + "\n"


def render(data: dict) -> str:
    lines = [
        "# DoubleCheck issue backlog", "",
        "Generated from `docs/backlog.json` by `py scripts/backlog.py render`. Edit the JSON, then regenerate this file.", "",
        "These are issue specifications, not completed work or evidence that GitHub issues already exist. See [ROADMAP.md](ROADMAP.md) for sequencing and [CONTRACTS.md](CONTRACTS.md) for conventions.", "",
        "Lane A = synthetic data / ML; B = vision / tracking; C = game / UI. Lanes are suggestions, not GitHub assignees. S = roughly up to one focused day; M = roughly one to three; split any larger task before starting. Estimates exclude long compute jobs and are provisional.", "",
    ]
    for milestone in data["milestones"]:
        lines.extend([f"## {milestone['title']}", "", milestone["description"], "",
                      "| Task | Area | Lane | Dependencies |", "| --- | --- | --- | --- |"])
        selected = [i for i in data["issues"] if i["milestone"] == milestone["id"]]
        for issue in selected:
            deps = ", ".join(issue["dependencies"]) or "None"
            lines.append(f"| [{issue['id']} - {issue['title']}](#{issue['id'].lower()}) | {issue['area']} | {issue['lane']} | {deps} |")
        lines.append("")
    for issue in data["issues"]:
        lines.extend([f'<a id="{issue["id"].lower()}"></a>', "",
                      f"## {issue['id']} - {issue['title']}", "", issue_body(issue), ""])
    return "\n".join(lines).rstrip() + "\n"


class GitHub:
    def __init__(self, repository: str):
        if not shutil.which("gh"):
            raise ValueError("GitHub CLI (gh) is not installed. Install it and run gh auth login first.")
        self.prefix = f"repos/{repository}"

    def request(self, path: str, payload: dict | None = None, paginated: bool = False):
        command = ["gh", "api", "--hostname", "github.com", f"{self.prefix}/{path}",
                   "--method", "POST" if payload is not None else "GET"]
        if paginated:
            command.extend(["--paginate", "--slurp"])
        if payload is not None:
            command.extend(["--input", "-"])
        result = subprocess.run(
            command, input=json.dumps(payload, ensure_ascii=False) if payload is not None else None,
            text=True, encoding="utf-8", capture_output=True, check=False,
        )
        if result.returncode:
            raise RuntimeError(f"GitHub request failed ({path}). {result.stderr.strip()}\n"
                               "Stopped without retrying a write. Inspect GitHub, then rerun; existing tasks are skipped. "
                               "For rate limiting, respect GitHub's retry/reset interval before rerunning.")
        response = json.loads(result.stdout)
        if payload is not None:
            time.sleep(1.1)
        return [item for page in response for item in page] if paginated else response


def existing_tasks(rows: list[dict], ids: set[str]) -> dict[str, int]:
    found = {}
    for row in rows:
        if "pull_request" in row:
            continue
        matches = set(re.findall(r"<!-- doublecheck:(DC-\d{3}) -->", row.get("body") or ""))
        title_match = re.match(r"^(DC-\d{3})(?:\s|:|$)", row.get("title", ""))
        if title_match:
            matches.add(title_match[1])
        matches &= ids
        if len(matches) > 1:
            raise ValueError(f"Issue #{row['number']} has conflicting DC identifiers")
        for key in matches:
            if key in found:
                raise ValueError(f"Multiple existing issues identify as {key}; resolve before publishing")
            found[key] = row["number"]
    return found


def publish(data: dict, selected: list[dict], api: GitHub) -> None:
    numbers = existing_tasks(api.request("issues?state=all&per_page=100", paginated=True),
                             {i["id"] for i in data["issues"]})
    selected_ids = {i["id"] for i in selected}
    for issue in selected:
        for dep in issue["dependencies"]:
            if dep not in numbers and dep not in selected_ids:
                raise ValueError(f"{issue['id']} needs unpublished {dep}; publish its milestone first")
    remote_milestones = api.request("milestones?state=all&per_page=100", paginated=True)
    milestones = {m["title"]: m["number"] for m in remote_milestones}
    remote_labels = {x["name"] for x in api.request("labels?per_page=100", paginated=True)}
    needed_milestones = {i["milestone"] for i in selected}
    for milestone in data["milestones"]:
        if milestone["id"] in needed_milestones and milestone["title"] not in milestones:
            result = api.request("milestones", {"title": milestone["title"], "description": milestone["description"]})
            milestones[milestone["title"]] = result["number"]
    colors = {"area": "1d76db", "priority": "d93f0b", "type": "5319e7"}
    for name in sorted({label for i in selected for label in labels(i)} - remote_labels):
        api.request("labels", {"name": name, "color": colors[name.split(":")[0]]})
    milestone_titles = {m["id"]: m["title"] for m in data["milestones"]}
    for issue in selected:
        key = issue["id"]
        if key in numbers:
            print(f"Skip {key}: #{numbers[key]} already exists (open or closed); preserve edits.", flush=True)
            continue
        created = api.request("issues", {
            "title": f"{key} - {issue['title']}", "body": issue_body(issue, numbers),
            "milestone": milestones[milestone_titles[issue["milestone"]]], "labels": labels(issue),
        })
        numbers[key] = created["number"]
        print(f"Created {key}: {created['html_url']}", flush=True)
    print("Publishing complete. Configure the Project board and review rules separately in DC-008.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "render", "publish"))
    parser.add_argument("--milestone", action="append", help="Limit publishing to an M0..M5 milestone; repeat to select more")
    parser.add_argument("--apply", action="store_true", help="Actually publish; otherwise publish only prints an offline plan")
    args = parser.parse_args()
    try:
        data = json.loads(SOURCE.read_text(encoding="utf-8"))
        ordered = validate(data)
        if args.command == "validate":
            print(f"Validated {len(ordered)} tasks: all required fields, known dependencies, no cycles.")
        elif args.command == "render":
            OUTPUT.write_text(render(data), encoding="utf-8", newline="\n")
            print(f"Rendered {OUTPUT.relative_to(ROOT)}")
        else:
            milestones = set(args.milestone or [m["id"] for m in data["milestones"]])
            if milestones - {m["id"] for m in data["milestones"]}:
                raise ValueError("Unknown selected milestone")
            selected = [i for i in ordered if i["milestone"] in milestones]
            print(f"Repository: {data['repository']}; selected tasks: {len(selected)}", flush=True)
            if not args.apply:
                for issue in selected:
                    print(f"{issue['id']} [{issue['milestone']}] {issue['title']}")
                print("Offline plan only; no GitHub requests. Add --apply to create missing milestones, labels and issues.")
            else:
                publish(data, selected, GitHub(data["repository"]))
    except (ValueError, KeyError, OSError, RuntimeError) as error:
        parser.exit(1, f"Error: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
