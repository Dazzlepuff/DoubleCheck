"""Offline checks for dependency safety and resumable GitHub publication."""

import contextlib
import copy
import importlib.util
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("backlog", ROOT / "scripts" / "backlog.py")
backlog = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(backlog)


class FakeGitHub:
    def __init__(self):
        self.rows = {"issues": [], "milestones": [], "labels": []}
        self.writes = []
        self.fail_after_issue_creation = False

    def request(self, path, payload=None, paginated=False):
        resource = path.split("?")[0]
        if payload is None:
            return copy.deepcopy(self.rows[resource])
        self.writes.append((resource, copy.deepcopy(payload)))
        created = dict(payload, number=len(self.rows[resource]) + 1)
        created["html_url"] = f"https://github.com/test/repo/{resource}/{created['number']}"
        self.rows[resource].append(created)
        if resource == "issues" and self.fail_after_issue_creation:
            self.fail_after_issue_creation = False
            raise RuntimeError("Simulated response lost after successful creation")
        return copy.deepcopy(created)


class BacklogTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(backlog.SOURCE.read_text(encoding="utf-8"))

    def test_graph_complete_acyclic_and_dependency_first(self):
        ordered = backlog.validate(self.data)
        position = {issue["id"]: index for index, issue in enumerate(ordered)}
        for issue in ordered:
            for dependency in issue["dependencies"]:
                self.assertLess(position[dependency], position[issue["id"]])
        self.assertEqual({i["id"] for i in ordered}, {i["id"] for i in self.data["issues"]})

    def test_rejects_cycle_missing_dependency_and_duplicate_id(self):
        for failure in ("cycle", "missing", "duplicate"):
            with self.subTest(failure=failure):
                data = copy.deepcopy(self.data)
                if failure == "cycle":
                    data["issues"][0]["dependencies"] = [data["issues"][0]["id"]]
                elif failure == "missing":
                    data["issues"][0]["dependencies"] = ["DC-999"]
                else:
                    data["issues"].append(copy.deepcopy(data["issues"][0]))
                with self.assertRaises(ValueError):
                    backlog.validate(data)

    def test_core_has_no_optional_dependencies(self):
        by_id = {i["id"]: i for i in self.data["issues"]}
        for issue in self.data["issues"]:
            if issue["milestone"] != "M5":
                self.assertTrue(all(by_id[d]["milestone"] != "M5" for d in issue["dependencies"]))

    def test_rendered_file_is_current(self):
        self.assertEqual(backlog.OUTPUT.read_text(encoding="utf-8"), backlog.render(self.data))

    def test_existing_closed_tasks_are_found_and_prs_are_ignored(self):
        rows = [
            {"number": 17, "title": "Renamed", "state": "closed", "body": "<!-- doublecheck:DC-001 -->"},
            {"number": 18, "title": "DC-002 - Manually created", "body": None},
            {"number": 19, "title": "DC-001 - PR", "body": None, "pull_request": {}},
        ]
        self.assertEqual(backlog.existing_tasks(rows, {"DC-001", "DC-002"}), {"DC-001": 17, "DC-002": 18})

    def test_duplicate_remote_identifiers_stop_publication(self):
        rows = [{"number": n, "title": "DC-001 - Task", "body": ""} for n in (1, 2)]
        with self.assertRaises(ValueError):
            backlog.existing_tasks(rows, {"DC-001"})

    def test_publish_links_dependencies_and_rerun_preserves_edits(self):
        api = FakeGitHub()
        ordered = backlog.validate(self.data)
        selected = [i for i in ordered if i["milestone"] == "M0"]
        with contextlib.redirect_stdout(io.StringIO()):
            backlog.publish(self.data, selected, api)
        by_key = {i["title"].split(" ")[0]: i for i in api.rows["issues"]}
        for issue in selected:
            for dep in issue["dependencies"]:
                self.assertIn(f"{dep} (#{by_key[dep]['number']})", by_key[issue["id"]]["body"])
        by_key["DC-001"]["body"] += "\nTeammate's notes"
        first_write_count = len(api.writes)
        with contextlib.redirect_stdout(io.StringIO()):
            backlog.publish(self.data, selected, api)
        self.assertEqual(len(api.writes), first_write_count)
        self.assertIn("Teammate's notes", by_key["DC-001"]["body"])

    def test_missing_prerequisite_aborts_before_any_write(self):
        api = FakeGitHub()
        selected = [i for i in self.data["issues"] if i["milestone"] == "M1"]
        with self.assertRaises(ValueError):
            backlog.publish(self.data, selected, api)
        self.assertEqual(api.writes, [])

    def test_rerun_after_lost_create_response_does_not_duplicate(self):
        api = FakeGitHub()
        selected = [backlog.validate(self.data)[0]]
        api.fail_after_issue_creation = True
        with self.assertRaises(RuntimeError):
            backlog.publish(self.data, selected, api)
        with contextlib.redirect_stdout(io.StringIO()):
            backlog.publish(self.data, selected, api)
        self.assertEqual(len(api.rows["issues"]), 1)

    def test_gh_pagination_flattens_pages_and_writes_preserve_newlines(self):
        responses = [
            subprocess.CompletedProcess([], 0, json.dumps([[{"number": 1}], [{"number": 2}]]), ""),
            subprocess.CompletedProcess([], 0, json.dumps({"number": 3}), ""),
        ]
        with patch.object(backlog.shutil, "which", return_value="gh"), \
             patch.object(backlog.subprocess, "run", side_effect=responses) as run, \
             patch.object(backlog.time, "sleep"):
            api = backlog.GitHub("test/repo")
            self.assertEqual(api.request("issues?state=all", paginated=True), [{"number": 1}, {"number": 2}])
            api.request("issues", {"body": "first\nsecond"})
        self.assertIn("--paginate", run.call_args_list[0].args[0])
        self.assertIn("--slurp", run.call_args_list[0].args[0])
        self.assertEqual(json.loads(run.call_args_list[1].kwargs["input"])["body"], "first\nsecond")

    def test_cli_dry_run_needs_no_gh_or_network(self):
        with patch.object(sys, "argv", ["backlog.py", "publish", "--milestone", "M0"]), \
             patch.object(backlog, "GitHub", side_effect=AssertionError("No network in dry run")), \
             contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(backlog.main(), 0)
        self.assertIn("Offline plan only", output.getvalue())


if __name__ == "__main__":
    unittest.main()
