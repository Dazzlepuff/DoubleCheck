# DoubleCheck roadmap

The plan contains **70 PR-sized tasks across six milestones**: 62 core tasks and
eight optional extensions. The application currently remains a minimal Python
package. A written specification does not mean its task is completed.

- [Detailed backlog](BACKLOG.md): every task's implementation, files, dependencies,
  acceptance criteria, tests, and demonstration evidence.
- [Implementation contracts](CONTRACTS.md): shared coordinates, data models,
  interfaces, ownership, unknown states, dataset rules, and tracking semantics.
- [Contribution workflow](../CONTRIBUTING.md): selecting, splitting, reviewing,
  and merging tasks.
- [GitHub publishing](GITHUB.md): create actual issues, milestones, and labels.

## Milestones and stopping points

| Milestone | Tasks | Functional deliverable | Exit task |
| --- | ---: | --- | --- |
| M0: independent development | 12 | CPU legal games, PGN/playback, mock observations, contracts and CI | [DC-012](BACKLOG.md#dc-012) |
| M1: static recognition | 22 | Audited synthetic data, trained detector, photo reconstruction/correction and real-photo evaluation | [DC-122](BACKLOG.md#dc-122) |
| M2: live reconstruction | 9 | Stationary-board video scan with valid geometry, fusion and uncertainty display | [DC-209](BACKLOG.md#dc-209) |
| M3: automatic recording | 11 | Verified physical moves, recovery, durable journal and PGN | [DC-311](BACKLOG.md#dc-311) |
| M4: analysis and submission | 8 | Stockfish, playback, unified application, evaluation report and release | [DC-408](BACKLOG.md#dc-408) |
| M5: optional extensions | 8 | Independently selectable experiments | DC-501 through DC-508 |

M1 is the first CNN submission stopping point. M3 is the primary product goal.
M4 is the target final product. M0 establishes development infrastructure and a
chess demo. Each release needs a reproducible demonstration, measured results,
and limitations. Predeclare numeric targets during evaluation planning rather
than promise unmeasured accuracy. Long render/training jobs require explicit
local launch; publishing an issue never launches a job.

## Categories

| Area label | Responsibility |
| --- | --- |
| `area:platform` | Packaging, configuration, contracts, CI, collaboration |
| `area:synthetic` | Scenes/assets, positions, labels, randomization, dataset release |
| `area:ml` | Export, training, inference artifacts, evaluation, model experiments |
| `area:vision` | Camera, calibration, geometry, observations, visibility |
| `area:tracking` | Fusion, movement, successor evidence, recovery |
| `area:game` | Confirmed state, PGN, playback, persistence, engine |
| `area:ui` | Photo/live/recording/playback views and corrections |
| `area:research` | Collection, benchmarks, controlled experiments, report |
| `area:integration` | Cross-module regression and release acceptance |

Each task also has a priority and type. P0 covers M0-M3, P1 covers M4, P2 covers
optional M5. Dependencies still take precedence. Types are feature, experiment,
and release. An experiment closes with reproducible scripts/configuration,
results, and a reviewed decision; it need not claim an improvement.

S/M size estimates are provisional: roughly up to one day or one to three
focused days, excluding compute jobs. Split larger work before starting.

## First tasks

1. **DC-008:** verify the issue/PR workflow and configure GitHub. Local templates
   and publishing tooling exist; live rules and Project setup still need work.
2. **DC-001:** establish the tested environment. CPU checks gate M0; record GPU
   verification separately and complete it before training.
3. **DC-002 / DC-003:** agree observation and game records. These share
   `contracts.py`; coordinate their review and merge the small PRs in order.
4. **DC-004:** freeze minimal protocols, enabling independent implementations.
5. **DC-005 / DC-007:** configuration/CLI and CPU CI.
6. Complete mocks and chess/PGN/playback, then **DC-012** proves M0 works.

## Suggested three-person streams

| Lane | Start after its explicit prerequisites | Continue toward |
| --- | --- | --- |
| A: data / ML | DC-101 schema, DC-102/103 scene/assets, DC-104 positions | DC-105/106 render/labels, DC-108/109 export/audit, DC-110/111 pilots, DC-112/120/121 training/data release |
| B: vision / tracking | DC-002/006 observations, DC-114/115 geometry/calibration | DC-113/116 inference/reconstruction, DC-201/203/204 live sources/geometry/visibility, DC-205/206 fusion, DC-301/303/305/307 tracking |
| C: game / UI | DC-003/009/010/011 state/PGN/playback | DC-117 photo UI, DC-207 live UI, DC-302/304/308/309 legal/durable state, DC-401 through DC-405 analysis/playback integration |

Lanes suggest expertise, not permanent assignments. Appoint an integrator for
shared files such as contracts, dependencies and entry points. Put algorithms
in their owned module files, and use mocks to avoid waiting for a camera/model.

## Dependency chains

- **Data/model:** contracts -> canonical schema -> scene/assets/positions ->
  rendering -> projections/visibility -> grouped export/audit -> tiny overfit
  -> resumable training -> audited full dataset -> evaluated model.
- **Static:** geometry/manual calibration + detector adapter -> conservative
  64-square reconstruction -> correction UI -> real-photo evaluation -> M1.
- **Live:** frame sources -> bounded scheduling + valid geometry/coverage ->
  bounded fusion -> multi-view scan/UI -> evaluation -> M2.
- **Recording:** legal backend + movement + successor scoring -> state machine
  -> versioned coordinator -> evidence invalidation -> recovery/corrections/
  journal -> real-game evaluation -> M3.
- **Analysis:** engine adapter can start after the M0 backend; versioned analysis
  -> analysis/playback UI -> unified app -> reliability report/release -> M4.

Milestones are acceptance gates, not global scheduling barriers. Any issue can
start when its listed dependencies have merged. For example, calibration,
playback, and photo collection need not wait for full training. An open PR does
not satisfy a dependency. No core milestone depends on M5.

## Scope decisions

Start with the defaults in CONTRACTS.md: one Python process, manual board
orientation, one base keypoint per piece, a lightweight local UI, and bounded
quality-weighted fusion. Finalize versions, rendering budgets, model choice and
thresholds in their specific pilot/evaluation issues using measurements.

Automatic board localization, square-classifier comparison, real fine-tuning,
extra ablations, phone streaming, simultaneous cameras, AR and exported inference
are M5. An academic requirement can promote an experiment via a roadmap PR.

Validate dependencies and regenerate the readable backlog after edits:

```powershell
py scripts/backlog.py validate
py scripts/backlog.py render
```

DC identifiers stay stable. GitHub assigns separate issue numbers. Use
`Closes #<actual-number>` in a PR; do not assume DC-114 means GitHub issue #114.
