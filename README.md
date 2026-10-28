# DoubleCheck

Recognize pieces on a physical chessboard and reconstruct the position digitally.
The first goal is reconstruction from a single image. Video tracking and game
recording can follow later.

## Structure

```text
DoubleCheck/
  src/doublecheck/   Python package
  docs/             Roadmap, detailed task backlog, and shared contracts
  scripts/          Backlog validation and GitHub publication
  tests/            Offline checks for backlog tooling
  .github/          Issue and pull request templates
  pyproject.toml    Package configuration and development dependencies
  CONTRIBUTING.md   Issue and PR workflow
  .gitignore        Excludes local environments and generated data
  README.md
```

Add modules inside `src/doublecheck/` and their tests as they are implemented.
No recognition or training code is implemented yet.

## Setup

Use Python 3.11 or newer. In PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Check the package installation:

```powershell
.\.venv\Scripts\python.exe -c "import doublecheck; print(doublecheck.__file__)"
```

The development dependencies include pytest. Run tests with:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

The existing backlog-tool tests also run without installing dependencies:

```powershell
py -m unittest discover -s tests -v
```

Keep generated datasets in `data/` and model weights in `models/`. Both folders
are ignored by Git. Add machine learning dependencies when their modules need them.

## Task plan and collaboration

The [roadmap](docs/ROADMAP.md) organizes the project into 70 tasks across six
milestones. Each [task specification](docs/BACKLOG.md) includes implementation
steps, dependencies, acceptance criteria, tests and demonstration evidence.
Read the [shared contracts](docs/CONTRACTS.md) and
[PR workflow](CONTRIBUTING.md) before implementing a task.

To validate the plan or preview GitHub publication without network access:

```powershell
py scripts/backlog.py validate
py scripts/backlog.py publish
```

See [GitHub setup](docs/GITHUB.md) to publish the tasks as actual issues.
