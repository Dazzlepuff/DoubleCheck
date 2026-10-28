# Working on DoubleCheck

Choose work from [the roadmap](docs/ROADMAP.md), read its full
[specification](docs/BACKLOG.md), and follow [the contracts](docs/CONTRACTS.md).
Add application modules as their tasks are implemented; the current scaffold
does not contain the future features described by the backlog.

## One task, one reviewable PR

1. Choose an unassigned task whose dependencies have merged. Claim it and name
   a reviewer in GitHub before starting. Use mocks to work independently.
2. Branch from current `main`: `feature/DC-114-square-mapper`,
   `fix/DC-xxx-description`, or `docs/DC-xxx-description`.
3. Implement the behavior, relevant tests and documentation. Keep unrelated
   cleanup/future features in separate issues. Add dependencies when needed.
4. Open a PR with the DC identifier and `Closes #123` using the actual GitHub
   number. Explain behavior changed, verification commands/results and demo or
   experiment evidence.
5. Satisfy acceptance criteria, pass configured CI and obtain a teammate review.
   Squash merge into `main`, then mark the task Done.

Split work exceeding roughly three focused days into linked smaller issues
before implementation. Long compute runs may have an experiment issue, with
separate PRs for their tooling. If multiple PRs are necessary, list them and
close the issue only when every required deliverable merges.

## Integration and review

Keep `main` runnable and preserve earlier milestone demos. Coordinate edits to
contracts, dependencies and entry points before overlapping work. One person
implements a task and another reviews by default; lanes are suggestions.

Change interfaces in a small PR with consumers, tests, docs and affected issues
updated together. Use the established coordinate, square-order and event
conventions. Keep heavy model/UI/Blender imports outside shared data models and
chess services.

DC-008 configures/verifies the GitHub Project and supported review rules. DC-007
implements CI. These documents alone do not enforce repository rules or provide
an existing CI workflow.

## Project board

- **Backlog:** planned, unclaimed, or awaiting dependencies.
- **Ready:** scope agreed and dependencies merged.
- **In Progress:** claimed and being implemented.
- **Review:** PR ready with verification evidence.
- **Done:** required reviewed PRs merged.

Filter using milestones and area/priority/type labels. Keep blockers explicit in
the body. The importer writes dependency references; it does not configure
GitHub's native issue-dependency relations or Project fields.

## Verification and artifacts

CPU contracts, geometry, chess, PGN and replay tests must run without downloads,
camera, Blender, Stockfish or GPU. Mark optional hardware and long-running tests
and document invocation. Run checks appropriate to the change.

Experiment PRs include effective configuration, versions/seeds, manifest hashes,
measured results, and limitations, including failed hypotheses. Keep generated
images, checkpoints, credentials and local absolute paths out of Git. Store
bulk data under ignored `data/`, `models/`, `runs/`; commit small manifests under
`docs/datasets/` or `docs/models/` and reusable small fixtures under
`tests/fixtures/`. Record asset/data/model/engine licenses when applicable.

## Editing the plan

`docs/backlog.json` is the source for the generated readable backlog:

```powershell
py scripts/backlog.py validate
py scripts/backlog.py render
py -m unittest discover -s tests -v
```

Keep IDs stable. Each new task needs its objective, category, lane, milestone,
priority, dependencies, files, implementation, acceptance, tests, and demo.
Publishing creates missing issues and preserves existing remote edits; update
published GitHub issues and the local source together when scope changes.
