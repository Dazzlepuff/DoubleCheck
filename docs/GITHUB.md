# Publishing the issue backlog

Target repository: **Dazzlepuff/DoubleCheck**. The local plan defines 70 tasks
and six milestones. No live issues, milestones, Project, or repository rules have
been created by preparing these files.

## Local review

These commands need only Python's standard library and make no network calls:

```powershell
py scripts/backlog.py validate
py scripts/backlog.py render
py scripts/backlog.py publish
```

`publish` without `--apply` prints an offline plan. It does not inspect remote
state or claim every selected task would be new. Read [BACKLOG.md](BACKLOG.md)
and [CONTRACTS.md](CONTRACTS.md) before publishing.

## Publish

Install [GitHub CLI](https://cli.github.com/) and authenticate an account with
issue-write access. The script uses existing CLI authentication; do not paste
tokens into source files or chat.

```powershell
gh auth login --hostname github.com
gh auth status --hostname github.com
py scripts/backlog.py publish --apply
```

The script creates missing milestones, area/priority/type labels, then issues in
dependency order. It prints each returned URL. Issues get actual GitHub numbers
in prerequisite references. It does not assign teammates, change repository
rules, create a Project, push code, or open implementation PRs.

To publish only the foundation first:

```powershell
py scripts/backlog.py publish --milestone M0
py scripts/backlog.py publish --milestone M0 --apply
```

Repeat `--milestone` for several selections. Prerequisites must also be selected
or already exist remotely. Full publication includes M5; select M0-M4 explicitly
if the team wants to defer optional work. Creating tasks never launches jobs.

## Reruns and errors

All pages of open/closed issues are scanned; PRs are excluded. Existing stable
body markers or titles starting with a DC identifier are skipped. Existing edits,
closed state, labels and milestone state are preserved. Duplicate/conflicting
IDs stop publication for explicit resolution.

Writes are sequential with a pause. Any API failure stops the script without a
blind retry of an uncertain creation. Inspect GitHub, resolve the problem and
rerun after respecting any rate-limit/reset interval. Previously created tasks
are skipped even if an earlier process lost the response. Run one publisher at
a time; concurrent imports are unsupported.

The importer does not update existing issues when JSON changes. Keep published
scope and local specifications synchronized deliberately. Local Markdown does
not automatically track GitHub completion.

## GitHub workflow

DC-008 configures/verifies the Project (Backlog, Ready, In Progress, Review,
Done), task implementers/reviewers, and available branch rules. Milestones and
labels categorize issues independently of a Project.

Use real numbers for PR links: a DC-114 PR might say `Closes #37` if that is the
assigned GitHub number. Closing links apply when targeting the default branch;
see [GitHub's linking documentation](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/linking-a-pull-request-to-an-issue).

Publisher references: [gh api](https://cli.github.com/manual/gh_api), REST
[issues](https://docs.github.com/en/rest/issues/issues),
[milestones](https://docs.github.com/en/rest/issues/milestones),
[labels](https://docs.github.com/en/rest/issues/labels), and
[request pacing](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api).
