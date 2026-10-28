# DoubleCheck issue backlog

Generated from `docs/backlog.json` by `py scripts/backlog.py render`. Edit the JSON, then regenerate this file.

These are issue specifications, not completed work or evidence that GitHub issues already exist. See [ROADMAP.md](ROADMAP.md) for sequencing and [CONTRACTS.md](CONTRACTS.md) for conventions.

Lane A = synthetic data / ML; B = vision / tracking; C = game / UI. Lanes are suggestions, not GitHub assignees. S = roughly up to one focused day; M = roughly one to three; split any larger task before starting. Estimates exclude long compute jobs and are provisional.

## M0 - Contracts and independent development

CPU-only contracts, legal manual game/PGN replay, mock observations, and CI work without a model.

| Task | Area | Lane | Dependencies |
| --- | --- | --- | --- |
| [DC-001 - Choose and verify the development environment](#dc-001) | platform | shared | None |
| [DC-002 - Define frame, geometry, detection, and observation models](#dc-002) | vision | B | DC-001 |
| [DC-003 - Define confirmed state, transition, and engine result models](#dc-003) | game | C | DC-001 |
| [DC-004 - Freeze minimal module protocols and fake adapters](#dc-004) | platform | shared | DC-002, DC-003 |
| [DC-005 - Add validated configuration and command entry point](#dc-005) | platform | shared | DC-001 |
| [DC-006 - Implement deterministic mock observation sequences](#dc-006) | vision | B | DC-002, DC-004 |
| [DC-007 - Add CPU CI and optional integration test markers](#dc-007) | platform | shared | DC-001, DC-002, DC-003 |
| [DC-008 - Establish issue, PR, and repository review workflow](#dc-008) | platform | shared | None |
| [DC-009 - Implement authoritative legal game state](#dc-009) | game | C | DC-003, DC-004 |
| [DC-010 - Implement PGN export and strict import](#dc-010) | game | C | DC-009 |
| [DC-011 - Implement nonmutating game playback](#dc-011) | game | C | DC-010 |
| [DC-012 - Add a CPU-only foundation demonstration](#dc-012) | integration | shared | DC-005, DC-006, DC-007, DC-008, DC-010, DC-011 |

## M1 - Static photograph reconstruction

Audited synthetic data, trained base-keypoint detector, manual geometry, correction UI, and held-out real-photo evaluation.

| Task | Area | Lane | Dependencies |
| --- | --- | --- | --- |
| [DC-101 - Define canonical dataset annotations and manifest](#dc-101) | synthetic | A | DC-002 |
| [DC-102 - Create a canonical Blender board scene](#dc-102) | synthetic | A | DC-101 |
| [DC-103 - Prepare six piece assets with board-contact origins](#dc-103) | synthetic | A | DC-102 |
| [DC-104 - Generate legal and diverse chess positions](#dc-104) | synthetic | A | DC-001, DC-101 |
| [DC-105 - Implement reproducible headless render jobs](#dc-105) | synthetic | A | DC-005, DC-103, DC-104 |
| [DC-106 - Export accurate projections, boxes, and visibility](#dc-106) | synthetic | A | DC-105 |
| [DC-107 - Add bounded domain randomization](#dc-107) | synthetic | A | DC-106 |
| [DC-108 - Split grouped data and export one-keypoint pose labels](#dc-108) | ml | A | DC-104, DC-106 |
| [DC-109 - Implement dataset audit and contact-point overlays](#dc-109) | synthetic | A | DC-108 |
| [DC-110 - Benchmark the render pilot and select a scale budget](#dc-110) | research | A | DC-107, DC-109 |
| [DC-111 - Overfit a tiny custom pose dataset before full training](#dc-111) | ml | A | DC-001, DC-108, DC-109 |
| [DC-112 - Implement configurable training, checkpoints, and resume](#dc-112) | ml | A | DC-005, DC-111 |
| [DC-113 - Implement a model-independent piece detector adapter](#dc-113) | vision | B | DC-004 |
| [DC-114 - Implement planar geometry and square mapping](#dc-114) | vision | B | DC-002 |
| [DC-115 - Add manual board calibration and orientation selection](#dc-115) | vision | B | DC-005, DC-114 |
| [DC-116 - Assemble conservative 64-square observations](#dc-116) | vision | B | DC-006, DC-113, DC-114 |
| [DC-117 - Build a static image viewer with manual correction](#dc-117) | ui | C | DC-005, DC-006, DC-115, DC-116 |
| [DC-118 - Collect and freeze real-photo evaluation datasets](#dc-118) | research | shared | DC-101, DC-114 |
| [DC-119 - Implement piece, localization, and board evaluation](#dc-119) | ml | A | DC-108, DC-113, DC-116, DC-118 |
| [DC-120 - Generate the audited full synthetic dataset](#dc-120) | synthetic | A | DC-110, DC-111 |
| [DC-121 - Train and select the first full model](#dc-121) | ml | A | DC-112, DC-119, DC-120 |
| [DC-122 - Integrate and release static reconstruction milestone](#dc-122) | integration | shared | DC-007, DC-117, DC-121 |

## M2 - Live stationary-board reconstruction

Live/file frames, valid geometry reuse, conservative visibility, and measured multi-frame reconstruction.

| Task | Area | Lane | Dependencies |
| --- | --- | --- | --- |
| [DC-201 - Implement interchangeable webcam and video-file sources](#dc-201) | vision | B | DC-004, DC-005 |
| [DC-202 - Add bounded capture and inference scheduling](#dc-202) | vision | B | DC-113, DC-201 |
| [DC-203 - Track calibration validity across camera motion](#dc-203) | vision | B | DC-115, DC-201 |
| [DC-204 - Add conservative occlusion and clear-square coverage](#dc-204) | vision | B | DC-116, DC-201 |
| [DC-205 - Implement bounded quality-weighted temporal fusion](#dc-205) | tracking | B | DC-006, DC-202, DC-203, DC-204 |
| [DC-206 - Associate multiple views with one stationary board session](#dc-206) | tracking | B | DC-205 |
| [DC-207 - Add live stationary reconstruction and uncertainty UI](#dc-207) | ui | C | DC-117, DC-202, DC-205, DC-206 |
| [DC-208 - Evaluate single-frame and multi-view reconstruction](#dc-208) | research | shared | DC-119, DC-206, DC-207 |
| [DC-209 - Release live stationary-board reconstruction](#dc-209) | integration | shared | DC-122, DC-208 |

## M3 - Automatic move recording

Rule-constrained move verification, durable confirmed state, recovery, and valid PGN from a physical game.

| Task | Area | Lane | Dependencies |
| --- | --- | --- | --- |
| [DC-301 - Detect movement and board stabilization](#dc-301) | tracking | B | DC-006, DC-203, DC-204 |
| [DC-302 - Rank legal successors and the no-move candidate](#dc-302) | tracking | C | DC-004, DC-006, DC-009 |
| [DC-303 - Implement the move-tracking state machine](#dc-303) | tracking | B | DC-004, DC-301, DC-302 |
| [DC-304 - Coordinate versioned move commits](#dc-304) | game | C | DC-009, DC-010, DC-303 |
| [DC-305 - Invalidate stale square evidence after each transition](#dc-305) | tracking | B | DC-205, DC-304 |
| [DC-306 - Cover complete move semantics and game endings](#dc-306) | integration | shared | DC-305 |
| [DC-307 - Implement bounded missed-move recovery](#dc-307) | tracking | B | DC-303, DC-305 |
| [DC-308 - Add start-position metadata, takebacks, and rescan correction](#dc-308) | game | C | DC-011, DC-304 |
| [DC-309 - Persist an append-only game event journal](#dc-309) | game | C | DC-304, DC-308 |
| [DC-310 - Evaluate automatic recording on held-out real games](#dc-310) | research | shared | DC-119, DC-209, DC-306, DC-307, DC-308, DC-309 |
| [DC-311 - Release automatic physical game recording](#dc-311) | integration | shared | DC-310 |

## M4 - Analysis, playback, and submission

Versioned nonblocking engine analysis, unified local UI, reproducible evaluation, and final release.

| Task | Area | Lane | Dependencies |
| --- | --- | --- | --- |
| [DC-401 - Implement a local Stockfish UCI adapter](#dc-401) | game | C | DC-004, DC-009 |
| [DC-402 - Coordinate nonblocking versioned engine analysis](#dc-402) | game | C | DC-401, DC-304, DC-308 |
| [DC-403 - Display position evaluation, PV, and move arrows](#dc-403) | ui | C | DC-117, DC-402 |
| [DC-404 - Add PGN import and complete playback controls](#dc-404) | ui | C | DC-005, DC-011 |
| [DC-405 - Assemble one local application with separate modes](#dc-405) | ui | C | DC-311, DC-403, DC-404 |
| [DC-406 - Run end-to-end reliability and performance checks](#dc-406) | integration | shared | DC-405 |
| [DC-407 - Prepare research report and reproducible project release](#dc-407) | research | shared | DC-121, DC-208, DC-310, DC-406 |
| [DC-408 - Sign off the analysis and playback milestone](#dc-408) | integration | shared | DC-407 |

## M5 - Optional experiments and extensions

Independent optional research, automatic board finding, streaming, optimization, and AR; never blocks M0-M4.

| Task | Area | Lane | Dependencies |
| --- | --- | --- | --- |
| [DC-501 - Experiment with automatic board localization and orientation](#dc-501) | vision | B | DC-115, DC-118, DC-203 |
| [DC-502 - Build a square-classifier CNN research baseline](#dc-502) | ml | A | DC-108, DC-114, DC-118, DC-119 |
| [DC-503 - Fine-tune on a separate real-image training set](#dc-503) | ml | A | DC-118, DC-121 |
| [DC-504 - Run controlled domain-randomization and fusion ablations](#dc-504) | research | shared | DC-110, DC-121, DC-208, DC-310 |
| [DC-505 - Add local phone-camera video input](#dc-505) | vision | B | DC-201, DC-202, DC-406 |
| [DC-506 - Support synchronized multiple camera sessions](#dc-506) | tracking | B | DC-206, DC-305, DC-406 |
| [DC-507 - Prototype a board-relative AR analysis client](#dc-507) | ui | C | DC-402, DC-406 |
| [DC-508 - Benchmark exported inference and targeted optimization](#dc-508) | ml | A | DC-121, DC-406 |

<a id="dc-001"></a>

## DC-001 - Choose and verify the development environment

<!-- doublecheck:DC-001 -->
Make CPU development reproducible and establish a separately tested GPU environment.

**Milestone:** M0 | **Area:** platform | **Suggested lane:** shared | **Priority:** P0 | **Size:** S

**Blocking dependencies:** None

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `pyproject.toml`
- `docs/SETUP.md`

## Implementation

- Test a supported Python minor against the intended torch/CUDA, OpenCV, Ultralytics, and UI wheels; do not assume the locally installed Python 3.14 supports every stack component.
- Keep base installation small; introduce dev, vision, training, and ui extras only as used. Document Blender's separate Python and Stockfish's executable.
- Record tested versions and commands in constraints files or equivalent reproducible environment snapshots. Document Windows GPU setup and a CPU fallback.

## Acceptance criteria

- [ ] A fresh environment imports doublecheck without GPU/Blender/UI libraries.
- [ ] CPU setup is verified; documented GPU setup is explicitly marked tested or pending, with actual tested versions recorded as available.

## Verification

- [ ] Fresh editable-install/import smoke check.
- [ ] Record GPU environment availability separately; complete the tiny CUDA/precision check in DC-111 before full training. CPU setup gates M0.

## Demonstration / PR evidence

Follow docs/SETUP.md on a clean environment and produce the environment diagnostic.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-002"></a>

## DC-002 - Define frame, geometry, detection, and observation models

<!-- doublecheck:DC-002 -->
Give data generation, inference, geometry, and fusion one stable observation vocabulary.

**Milestone:** M0 | **Area:** vision | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-001

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/contracts.py`
- `tests/test_observation_contracts.py`

## Implementation

- Implement the observation dataclasses in CONTRACTS.md, stable 12-piece class ordering, square indexing, semantic corner order, RGB convention, and unknown state.
- Validate finite coordinates/confidences, 64 unique square records, normalized 13-entry distributions, IDs, timestamps, and geometry dimensions.
- Provide explicit JSON conversion for small observation fixtures; arrays are held in memory or referenced by paths, never embedded accidentally in JSON.

## Acceptance criteria

- [ ] Invalid records fail with useful errors; a valid full board round-trips through JSON.
- [ ] Unknown and confidently empty remain distinguishable.
- [ ] Importing models requires no training framework or Blender.

## Verification

- [ ] Reject duplicate squares, NaN, invalid probabilities and wrong image shapes.
- [ ] Test all 64 algebraic/index conversions and unknown serialization.

## Demonstration / PR evidence

Serialize and reload a board with one unknown square.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-003"></a>

## DC-003 - Define confirmed state, transition, and engine result models

<!-- doublecheck:DC-003 -->
Separate vision estimates from authoritative game history and versioned results.

**Milestone:** M0 | **Area:** game | **Suggested lane:** C | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-001

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/contracts.py`
- `tests/test_game_contracts.py`

## Implementation

- Add immutable state snapshots, move candidates including no-move, confirmed events, correction records, and engine result records.
- Carry game/event IDs, expected revision, initial/full FEN, before/after FEN, UCI, SAN, affected squares, and supporting evidence identities.
- Define monotonic revision semantics across moves, takebacks, reloads, and rescan corrections; distinguish score, mate distance, and uncertainty.

## Acceptance criteria

- [ ] Events and snapshots round-trip without losing history or revision.
- [ ] A result from a prior game/revision can be identified as stale.
- [ ] No mutable python-chess Board is exposed through a snapshot.

## Verification

- [ ] Serialization and validation of ordinary moves, no-move candidates, corrections, and mate results.
- [ ] Check that changing a returned value cannot mutate authoritative state.

## Demonstration / PR evidence

Print a state and corresponding confirmed-move event as JSON.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-004"></a>

## DC-004 - Freeze minimal module protocols and fake adapters

<!-- doublecheck:DC-004 -->
Allow independent implementation through the boundaries in CONTRACTS.md.

**Milestone:** M0 | **Area:** platform | **Suggested lane:** shared | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-002, DC-003

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/protocols.py`
- `tests/test_protocol_adapters.py`
- `docs/CONTRACTS.md`

## Implementation

- Agree concrete method signatures for frame/observation providers, board/piece detection, mapping, fusion, validation, tracker, recorder, and engine.
- Use typing.Protocol plus small deterministic fake implementations in test support; specify EOF, unknown, stale revision, and shutdown behavior.
- Keep sync observation and game APIs simple; explicitly isolate asynchronous engine coordination and resource cleanup.

## Acceptance criteria

- [ ] Two different observation providers can feed the same consumer unchanged.
- [ ] Protocol tests exercise meaningful input/output and close behavior.
- [ ] Document contract-change procedure and import boundaries.

## Verification

- [ ] Swap fake and JSON-recorded providers.
- [ ] Verify EOF differs from source failure and context-managed resources close after exceptions.

## Demonstration / PR evidence

Run a consumer against two interchangeable observation sources.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-005"></a>

## DC-005 - Add validated configuration and command entry point

<!-- doublecheck:DC-005 -->
Provide one documented place for runtime choices and reproducible commands.

**Milestone:** M0 | **Area:** platform | **Suggested lane:** shared | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-001

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/config.py`
- `src/doublecheck/cli.py`
- `configs/runtime.toml`
- `tests/test_config.py`

## Implementation

- Use argparse and TOML initially; resolve data/model/output paths relative to the config file and document CLI override precedence.
- Validate thresholds, paths, device selection and random seed; create only requested output directories.
- Add a diagnostic command with versions, paths, device availability, and a saved effective config; never start rendering/training on import.

## Acceptance criteria

- [ ] Bad configuration fails before opening a camera or long-running job.
- [ ] A documented doublecheck command is installed via pyproject.toml.
- [ ] Optional-dependency errors name the required extra.

## Verification

- [ ] Temporary-directory path resolution and CLI override tests.
- [ ] Invalid ranges and missing optional extras produce actionable nonzero exits.

## Demonstration / PR evidence

Run doublecheck diagnose with the sample config.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-006"></a>

## DC-006 - Implement deterministic mock observation sequences

<!-- doublecheck:DC-006 -->
Unblock tracking and UI before a detector exists.

**Milestone:** M0 | **Area:** vision | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-002, DC-004

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/vision/mock.py`
- `tests/fixtures/observations/`
- `tests/test_mock_observations.py`

## Implementation

- Generate observations from legal python-chess positions with configurable noise, missing squares, confidence, timestamps, and seeded repeatable frame IDs.
- Include initial position, e2e4, capture, both castles, en passant, each promotion, stationary repetition, occlusion, and camera-session restart scenarios.
- Save a small JSON fixture schema and ground-truth transitions; keep mocks independent from Blender and network downloads.

## Acceptance criteria

- [ ] Same seed yields identical records.
- [ ] An occluded piece is unknown rather than empty.
- [ ] Fixtures include expected initial FEN and UCI move list.

## Verification

- [ ] Replay every scenario and compare known squares with its ground-truth board.
- [ ] Verify repeated frames retain identity and newly captured frames receive a new identity.

## Demonstration / PR evidence

Run doublecheck mock --scenario occlusion --output <path>.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-007"></a>

## DC-007 - Add CPU CI and optional integration test markers

<!-- doublecheck:DC-007 -->
Keep every merged contribution installable and testable without local hardware.

**Milestone:** M0 | **Area:** platform | **Suggested lane:** shared | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-001, DC-002, DC-003

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `.github/workflows/ci.yml`
- `pyproject.toml`
- `tests/`

## Implementation

- Install the base/dev environment in GitHub Actions and run tests plus a package build/install smoke check.
- Add Windows and Linux coverage on the selected Python baseline; expand versions only when supported by the full dependency matrix.
- Mark gpu, blender, camera, engine, and slow tests; default PR checks exclude them and do not download datasets/weights.

## Acceptance criteria

- [ ] A deliberate failing unit test fails CI.
- [ ] Default checks pass on clean CPU runners without external executables.
- [ ] Optional integration commands and skips explain missing prerequisites.

## Verification

- [ ] Inspect a successful PR CI run and a controlled failed run.
- [ ] Verify the built wheel imports outside the source directory.

## Demonstration / PR evidence

Open a small PR and link the passing CPU workflow.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-008"></a>

## DC-008 - Establish issue, PR, and repository review workflow

<!-- doublecheck:DC-008 -->
Make task ownership and integration explicit for a small team.

**Milestone:** M0 | **Area:** platform | **Suggested lane:** shared | **Priority:** P0 | **Size:** S

**Blocking dependencies:** None

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `CONTRIBUTING.md`
- `.github/ISSUE_TEMPLATE/task.yml`
- `.github/pull_request_template.md`

## Implementation

- Use the prepared issue/PR templates, one DC identifier per task, and feature/DC-xxx-description branches targeting main.
- Create or verify GitHub milestones/area-priority-type labels and a Project with Backlog, Ready, In Progress, Review, Done.
- Configure available repository rules to require passing CI and a teammate review; document a limitation if the repository plan does not allow enforcement.
- Assign one implementer and one reviewer per ready issue; move an issue to Ready only after blocking dependencies merge.

## Acceptance criteria

- [ ] A sample issue links its PR using an actual GitHub issue number.
- [ ] The Project can filter by milestone and area.
- [ ] Repository rules or their documented limits are visible to contributors.

## Verification

- [ ] Walk through issue -> branch -> PR -> review -> merge -> closure.
- [ ] Verify no direct-main workflow is required for normal work.

## Demonstration / PR evidence

Use the workflow for the first foundation PR.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-009"></a>

## DC-009 - Implement authoritative legal game state

<!-- doublecheck:DC-009 -->
Support a legal game without camera observations.

**Milestone:** M0 | **Area:** game | **Suggested lane:** C | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-003, DC-004

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/game/manager.py`
- `tests/test_game_manager.py`

## Implementation

- Wrap python-chess; initialize standard play or an explicitly supplied valid six-field FEN and keep immutable snapshots.
- Apply UCI only after membership in legal_moves, expected-revision validation, and SAN calculation before push.
- Return deterministic before/after state and affected-square information; illegal/stale moves leave history and revision unchanged.
- Keep piece-placement-only scans separate until missing game metadata is supplied.

## Acceptance criteria

- [ ] Legal moves update all FEN fields, history, and revision exactly once.
- [ ] Illegal UCI, malformed/invalid FEN, wrong turn, and stale revision cannot mutate state.
- [ ] Snapshots do not leak a mutable Board reference.

## Verification

- [ ] Normal moves/captures, castling, en passant, promotion/underpromotion, checkmate/stalemate.
- [ ] Atomic rejection and full-FEN round-trip.

## Demonstration / PR evidence

Run a manual game command for e2e4 e7e5 g1f3 and export its state.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-010"></a>

## DC-010 - Implement PGN export and strict import

<!-- doublecheck:DC-010 -->
Record and reload legal games independently from vision.

**Milestone:** M0 | **Area:** game | **Suggested lane:** C | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-009

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/game/recorder.py`
- `tests/test_pgn.py`

## Implementation

- Build a python-chess PGN mainline from initial FEN plus validated events; deduplicate by event ID.
- Include standard headers, result, and SetUp/FEN for custom starts; serialize UCI internally and SAN for display.
- Import selected games explicitly and reject parser errors/illegal mainlines instead of silently accepting truncated history.

## Acceptance criteria

- [ ] Export/import reconstructs the exact intended position and mainline.
- [ ] Applying the same event twice adds one move.
- [ ] Custom starting positions and game result survive round-trip.

## Verification

- [ ] Ordinary and custom-FEN games, malformed/empty/multi-game PGN.
- [ ] Duplicate events, SAN for special moves, and result/header integrity.

## Demonstration / PR evidence

Save a short game to PGN, reload it, and compare final FEN.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-011"></a>

## DC-011 - Implement nonmutating game playback

<!-- doublecheck:DC-011 -->
Expose positions at each ply without altering the active game.

**Milestone:** M0 | **Area:** game | **Suggested lane:** C | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-010

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/game/playback.py`
- `tests/test_playback.py`

## Implementation

- Use initial board plus PGN mainline/UCI history; provide first, previous, next, last, and seek(ply).
- Return immutable positions and associated SAN; bound-check navigation and define ply zero as the initial state.
- Keep playback cursor and live-game revision separate; takeback mutations belong to later correction work.

## Acceptance criteria

- [ ] Every playback ply matches legal replay from initial FEN.
- [ ] Navigating an imported game cannot mutate a recording session.
- [ ] Empty and single-move games behave consistently.

## Verification

- [ ] All navigation boundaries and custom starts.
- [ ] Random seeks match sequential replay.

## Demonstration / PR evidence

Print each position while stepping through a short PGN.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-012"></a>

## DC-012 - Add a CPU-only foundation demonstration

<!-- doublecheck:DC-012 -->
Prove independent development can start before any model or scene is ready.

**Milestone:** M0 | **Area:** integration | **Suggested lane:** shared | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-005, DC-006, DC-007, DC-008, DC-010, DC-011

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/cli.py`
- `tests/test_foundation_demo.py`
- `docs/demos/M0.md`

## Implementation

- Wire manual new-game/apply/export/import/playback commands and mock-observation output into the minimal CLI.
- Write a reproducible demo that creates a game, rejects an illegal move, saves/reloads PGN, compares positions, and emits a mock occlusion.
- Document the actual installed dependencies, tested commands, and current limitations; do not claim any vision accuracy.

## Acceptance criteria

- [ ] The demonstration runs from a clean CPU installation with no camera, model, engine, or Blender.
- [ ] Main CI executes the short integration path.
- [ ] All M0 prerequisite issues satisfy their own completion checks.

## Verification

- [ ] End-to-end temporary-file test of game/PGN/mock flow.
- [ ] Bad move produces a useful error and leaves the saved game consistent.

## Demonstration / PR evidence

Follow docs/demos/M0.md and attach CLI output to the milestone PR.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-101"></a>

## DC-101 - Define canonical dataset annotations and manifest

<!-- doublecheck:DC-101 -->
Preserve enough ground truth to retrain different model families.

**Milestone:** M1 | **Area:** synthetic | **Suggested lane:** A | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-002

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/synthetic/annotations.py`
- `docs/DATASET.md`
- `tests/test_annotations.py`

## Implementation

- Implement versioned per-image JSON and manifest records following CONTRACTS.md, including full FEN, source/group IDs, class order, camera, seeds, renderer, config hash, dimensions, and per-object truth.
- Store amodal/visible boxes, base projection, square, object/base visibility, truncation, and semantic board corners separately.
- Validate annotations independently of Blender; write records atomically and keep assets relative to dataset root.

## Acceptance criteria

- [ ] Annotations can represent a fully hidden piece without inventing a visible detection.
- [ ] Loading rejects inconsistent dimensions/classes/FEN occupancy.
- [ ] A tiny committed fixture documents every field.

## Verification

- [ ] Schema round-trip, missing fields, nonfinite values, duplicate IDs, inconsistent FEN/object count.
- [ ] Manifest path resolution from another working directory.

## Demonstration / PR evidence

Validate and print one hand-authored annotated image record.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-102"></a>

## DC-102 - Create a canonical Blender board scene

<!-- doublecheck:DC-102 -->
Define a measured board coordinate system before generating labels.

**Milestone:** M1 | **Area:** synthetic | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-101

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `assets/blender/`
- `src/doublecheck/synthetic/scene.py`
- `tests/integration/test_blender_board.py`

## Implementation

- Generate an 8x8 playing surface in square units at z=0 with the origins/corner identities in CONTRACTS.md; keep frame geometry outside the playing area.
- Use parameterized square sizes/materials, a table/background, named collections, camera, and light.
- Export board metadata and a reference render annotated with corner names and all square centers; record Blender version.

## Acceptance criteria

- [ ] All 64 centers and four outer corners match the documented coordinates.
- [ ] a1 square coloring and orientation are checked visually and programmatically.
- [ ] Scene recreation is deterministic without opening the GUI.

## Verification

- [ ] Blender-headless geometry assertions and one reference render.
- [ ] Project a1/h8 and verify correspondence to the canonical board.

## Demonstration / PR evidence

Run a headless board-scene command and inspect the labeled reference.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-103"></a>

## DC-103 - Prepare six piece assets with board-contact origins

<!-- doublecheck:DC-103 -->
Make piece geometry and provenance suitable for trustworthy contact labels.

**Milestone:** M1 | **Area:** synthetic | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-102

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `assets/blender/`
- `src/doublecheck/synthetic/assets.py`
- `docs/ASSETS.md`

## Implementation

- Create simple recognizable meshes or import properly licensed meshes for pawn, knight, bishop, rook, queen, and king; record source/license and intended physical set.
- Normalize scale/origin so z=0 is the board-contact plane and origin x/y is the base center; expose two materials per type.
- Build a preview grid and asset checker for scale, object naming, base radius, origin, and linked instances.

## Acceptance criteria

- [ ] All 12 type/color combinations render distinctly and fit the intended squares.
- [ ] Contact centers remain correct after transforms/instancing.
- [ ] Asset licenses and synthetic-to-real appearance limitations are documented.

## Verification

- [ ] Programmatic asset bounds/origin checks.
- [ ] Human review of front/side/top previews including knight orientation.

## Demonstration / PR evidence

Render an asset sheet with base origins overlaid.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-104"></a>

## DC-104 - Generate legal and diverse chess positions

<!-- doublecheck:DC-104 -->
Sample realistic occupancy without leaking related positions across splits.

**Milestone:** M1 | **Area:** synthetic | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-001, DC-101

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/synthetic/positions.py`
- `tests/test_positions.py`

## Implementation

- Use seeded legal playouts and optional licensed PGN inputs to sample openings, middlegames, endgames, sparse boards, promotions, and targeted overlap cases.
- Retain source-game ID, ply, canonical piece-placement key, full FEN and generation seed; deduplicate repeated placement when allocating groups.
- Expose sampling quotas and length limits; keep deliberately non-game stress scenes explicitly separate from legal-position evaluation.

## Acceptance criteria

- [ ] Every ordinary position passes python-chess validity checks.
- [ ] Same seed/config/source inputs reproduce position manifests.
- [ ] Distribution report shows piece/count/stage coverage and identified rare cases.

## Verification

- [ ] Deterministic generation and valid legal transitions.
- [ ] Dedup/group IDs for repeated positions, FEN metadata variants, and multiple views.

## Demonstration / PR evidence

Generate a small position manifest and its distribution summary.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-105"></a>

## DC-105 - Implement reproducible headless render jobs

<!-- doublecheck:DC-105 -->
Render a small position manifest safely and resume interrupted work.

**Milestone:** M1 | **Area:** synthetic | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-005, DC-103, DC-104

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/synthetic/render.py`
- `configs/dataset.toml`
- `tests/integration/test_render_job.py`

## Implementation

- Support blender --background --python <script> -- <config arguments>, keeping Blender-only imports inside the render entry point.
- Clear/reuse only owned piece collections, place mesh origins at annotated contact points, seed per image, and set camera/light/render options explicitly.
- Write image and canonical metadata to temporary paths before finalizing a manifest entry; resume only validated completed outputs.
- Log per-render elapsed time, actual device/renderer, failures and configuration hash; support count limits and cancellation.

## Acceptance criteria

- [ ] A ten-image job runs without GUI interaction and produces matching image/metadata IDs.
- [ ] Restarting skips verified finished outputs and repairs incomplete work.
- [ ] Changing a config cannot silently append incompatible samples under an old run ID.

## Verification

- [ ] Headless two-image smoke and interruption/resume simulation.
- [ ] Same seed yields identical scene parameters even if pixel-level renderer results differ by hardware.

## Demonstration / PR evidence

Render ten small images, stop/restart, and inspect the completed manifest.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-106"></a>

## DC-106 - Export accurate projections, boxes, and visibility

<!-- doublecheck:DC-106 -->
Make the labels geometrically correct under perspective and occlusion.

**Milestone:** M1 | **Area:** synthetic | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-105

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/synthetic/projection.py`
- `src/doublecheck/synthetic/annotations.py`
- `tests/integration/test_projection.py`

## Implementation

- Project semantic board corners, actual transformed contact origins and evaluated mesh bounds using the render camera; convert Blender bottom-left projection to image x-right/y-down once.
- Use object-ID visibility masks and isolated/reference silhouettes where needed; retain visible/amodal bounds and fraction of visible pixels.
- Define base visibility using the base region and occluding objects, document self-occlusion handling, and flag off-frame/behind-camera projections.
- Preserve all truth; decide detector-training eligibility separately, never turn a fully hidden piece into an empty-square label.

## Acceptance criteria

- [ ] Contact projections map back to their known squares across several tilted cameras.
- [ ] Visible boxes match masks within a stated pixel tolerance.
- [ ] Full occlusion, truncation, and off-frame geometry are represented explicitly.

## Verification

- [ ] Top-down/oblique projection with known control points.
- [ ] Two overlapping pieces, hidden base, shifted piece origin, and partially cropped image.

## Demonstration / PR evidence

Export overlays showing every box, base point, corner, and visibility flag.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-107"></a>

## DC-107 - Add bounded domain randomization

<!-- doublecheck:DC-107 -->
Create controlled visual variation while retaining valid labels.

**Milestone:** M1 | **Area:** synthetic | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-106

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/synthetic/randomization.py`
- `configs/dataset.toml`
- `tests/test_randomization.py`

## Implementation

- Randomize physically plausible camera azimuth/elevation/distance/focal length, lighting, materials, background and within-square placement offsets using saved seed ranges.
- Apply noise/compression/color changes after rendering; any geometric transform must update image, corners, boxes, and keypoints together.
- Start with the full playing area in frame; save rejection reasons for invalid cameras. Add occlusion/truncation only as explicitly tagged stress subsets.
- Keep randomization switches independently configurable for controlled experiments; expensive motion blur/high-quality rendering is optional.

## Acceptance criteria

- [ ] Same seed reproduces parameters and transforms.
- [ ] Every accepted random scene satisfies projection/annotation validation.
- [ ] Contact targets follow placement offsets rather than hardcoded square centers.

## Verification

- [ ] Range and determinism tests.
- [ ] Sample-grid visual audit and geometric transform consistency checks.

## Demonstration / PR evidence

Render matched fixed/randomized examples and their saved parameter records.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-108"></a>

## DC-108 - Split grouped data and export one-keypoint pose labels

<!-- doublecheck:DC-108 -->
Produce leak-resistant training inputs from canonical truth.

**Milestone:** M1 | **Area:** ml | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-104, DC-106

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/training/export.py`
- `tests/test_dataset_export.py`

## Implementation

- Build connected split groups from source game, repeated canonical placement, render variants and views; persist the deterministic train/validation/test manifest before augmentation.
- Export 12-class YOLO pose data using kpt_shape [1,3] and flip_idx [0], normalized xywh boxes and one base point; document visibility mappings and exclusion thresholds.
- Keep fully hidden/off-frame objects in canonical annotations while excluding invalid training rows; use valid image/label pairs including deliberately empty training images.
- Record schema/class-map/export-config hashes so training can reject mismatched inputs.

## Acceptance criteria

- [ ] No group or repeated placement appears in multiple splits.
- [ ] Each exported pose row has eight finite values in valid ranges.
- [ ] Labels overlay the source images correctly after export.

## Verification

- [ ] Multi-view, repeated-position, same-game and transitive grouping leakage tests.
- [ ] Normalization, clipping, hidden targets, empty images and deterministic split tests.

## Demonstration / PR evidence

Export a tiny dataset and inspect the split/leakage report.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-109"></a>

## DC-109 - Implement dataset audit and contact-point overlays

<!-- doublecheck:DC-109 -->
Catch systematic label errors before using GPU time.

**Milestone:** M1 | **Area:** synthetic | **Suggested lane:** A | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-108

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/synthetic/audit.py`
- `tests/test_dataset_audit.py`

## Implementation

- Check readable dimensions, paired files, unique IDs, schema/class mapping, FEN/object agreement, finite coordinates, split groups and visibility policies.
- Draw boxes, contact points, square names, corners, projected grid and rejected labels; produce a sampled HTML or image report without a server.
- Fail validation on structural problems and separately summarize warning counts, class frequencies, square coverage and rare-case counts.

## Acceptance criteria

- [ ] A clean pilot dataset passes and deliberately corrupted examples fail with sample IDs.
- [ ] Overlay review verifies all 12 classes at multiple angles.
- [ ] The audit runs on CPU without Blender.

## Verification

- [ ] Corrupted dimensions, missing image/label, swapped axes, bad visibility and split overlap.
- [ ] Check report handles empty datasets and zero visible detections.

## Demonstration / PR evidence

Run doublecheck dataset audit on the pilot directory and save the report.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-110"></a>

## DC-110 - Benchmark the render pilot and select a scale budget

<!-- doublecheck:DC-110 -->
Choose dataset size from measured throughput and storage on the local machine.

**Milestone:** M1 | **Area:** research | **Suggested lane:** A | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-107, DC-109

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `docs/experiments/render-pilot.md`
- `configs/dataset.toml`

## Implementation

- Benchmark a few hundred images at selected resolutions/quality settings on the RTX 4070 Ti; record actual backend/device, memory, seconds/image and disk/image.
- Measure annotation/mask generation cost and failed-render rate, not just image rendering.
- Review label overlays and estimate attainable samples inside the separate roughly 24-hour rendering window; choose count/quality settings and reserve disk headroom.

## Acceptance criteria

- [ ] Report includes commands, environment/config hashes, sampled audits and measured extrapolation.
- [ ] No 50k-100k job starts before audit and training-smoke gates pass.
- [ ] Selected settings are recorded as a reproducible run config.

## Verification

- [ ] Re-run a short representative sample and compare its observed throughput with the estimate.
- [ ] Verify restart preserves completion counts.

## Demonstration / PR evidence

Attach the pilot timing table and audited sample sheet to the PR.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-111"></a>

## DC-111 - Overfit a tiny custom pose dataset before full training

<!-- doublecheck:DC-111 -->
Verify the chosen model actually learns 12 classes and one base point.

**Milestone:** M1 | **Area:** ml | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-001, DC-108, DC-109

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/training/smoke.py`
- `configs/training.toml`
- `docs/experiments/pose-smoke.md`

## Implementation

- Pin a compact maintained pose implementation compatible with the chosen environment; configure a one-keypoint head and transfer only compatible pretrained weights.
- Overfit roughly 8-32 audited examples; inspect predictions and losses rather than assuming a human-pose checkpoint uses the right output shape.
- Exercise CPU inference and a short CUDA/mixed-precision run; test visible/occluded/unlabeled target behavior in the pinned library.
- Check augmentation transforms including horizontal flip; disable mosaic/perspective transforms until the overlay audit proves consistency.

## Acceptance criteria

- [ ] Outputs have 12 class IDs and one keypoint per detection.
- [ ] Tiny-set loss/localization visibly improves under a documented check.
- [ ] Actual GPU memory, speed, label semantics and custom-head configuration are recorded.

## Verification

- [ ] Model output shape, image/label batch alignment and visibility-loss behavior.
- [ ] Inference letterbox undo on a nonsquare input.

## Demonstration / PR evidence

Show the before/after overlay sheet and exact smoke command.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-112"></a>

## DC-112 - Implement configurable training, checkpoints, and resume

<!-- doublecheck:DC-112 -->
Make a long local training run recoverable and traceable.

**Milestone:** M1 | **Area:** ml | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-005, DC-111

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/training/train.py`
- `configs/training.toml`
- `tests/integration/test_training_resume.py`

## Implementation

- Expose data/model/device/batch/image-size/epochs/seed/workers/precision through validated config; save effective config, manifest hashes, versions and model identity per run.
- Use the framework's supported checkpoint/resume path, preserving optimizer/scheduler/scaler and RNG state where supported; save last and best-validation checkpoints.
- Record validation metrics, epoch timing and peak VRAM; handle CPU mode, cancellation, disk errors and out-of-memory with actionable guidance.
- Separate resume from fine-tuning; reject changed class map/schema/split without an explicit new experiment.

## Acceptance criteria

- [ ] A short interrupted run resumes epoch/optimizer state and does not overwrite an unrelated run.
- [ ] Best selection uses validation only; test set is never used by train().
- [ ] Training is opt-in and absent from default CI.

## Verification

- [ ] Short hardware-marked checkpoint/reload/resume integration.
- [ ] Configuration incompatibility and missing/corrupt checkpoint errors.

## Demonstration / PR evidence

Interrupt a small training job, resume it, and compare run metadata.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-113"></a>

## DC-113 - Implement a model-independent piece detector adapter

<!-- doublecheck:DC-113 -->
Convert model outputs into the shared detection contract.

**Milestone:** M1 | **Area:** vision | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-004

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/vision/piece_detector.py`
- `tests/test_piece_detector.py`

## Implementation

- Load a configured checkpoint once, validate 12-class order and one-keypoint schema, and expose the PieceDetector protocol.
- Convert resize/letterbox/crop coordinates back to original RGB-image pixels; retain class and keypoint confidence separately.
- Apply documented thresholds/NMS policy; reject invalid boxes/keypoints and return no detections explicitly instead of guessing squares.
- Provide fake-model tests so adapter semantics run on CPU without downloading weights.
- Accept an injected fake model so mapping/UI work can merge before training. Keep the real-checkpoint smoke in DC-122 once DC-111/DC-121 produce artifacts.

## Acceptance criteria

- [ ] Model-specific tensors never escape the adapter.
- [ ] Non-square images and image resizing preserve original contact coordinates.
- [ ] A missing/incompatible checkpoint fails before streaming starts.

## Verification

- [ ] Synthetic tensor outputs for empty results, low keypoint confidence, clipping and wrong class map.
- [ ] Test checkpoint metadata and output conversion with an injected fake; real-checkpoint integration runs in DC-122 outside CPU CI.

## Demonstration / PR evidence

Run the adapter with deterministic fake outputs and export detection JSON; repeat with a real checkpoint during DC-122.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-114"></a>

## DC-114 - Implement planar geometry and square mapping

<!-- doublecheck:DC-114 -->
Map contact points to algebraic squares with explicit rejection.

**Milestone:** M1 | **Area:** vision | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-002

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/vision/geometry.py`
- `src/doublecheck/vision/square_mapper.py`
- `tests/test_geometry.py`

## Implementation

- Validate semantic corner order, convex area, nondegeneracy and matrix conditioning; estimate forward/inverse homography.
- Transform base points into [0,8) square units and use documented floor/index conversions; expose distance to square boundary.
- Reject off-board points, singular transforms, unconfirmed orientation and localization near ambiguous boundaries; keep mapper independent of detector and game manager.

## Acceptance criteria

- [ ] Known planar correspondences round-trip within a declared numeric tolerance.
- [ ] All 64 centers map correctly from multiple perspective/orientation fixtures.
- [ ] x=8/y=8 and negative coordinates are rejected rather than clamped.

## Verification

- [ ] Rotated/tilted boards, clockwise corner validation, swapped semantics, degenerate corners.
- [ ] Boundary ±epsilon and low-confidence base tests.

## Demonstration / PR evidence

Project a known 64-point grid through a tilted-board fixture and recover all squares.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-115"></a>

## DC-115 - Add manual board calibration and orientation selection

<!-- doublecheck:DC-115 -->
Provide reliable geometry before automatic board finding exists.

**Milestone:** M1 | **Area:** vision | **Suggested lane:** B | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-005, DC-114

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/vision/calibration.py`
- `tests/test_calibration.py`
- `docs/CALIBRATION.md`

## Implementation

- Let a user select four outer playing-area corners, confirm a1/orientation, and preview the projected 8x8 grid.
- Persist semantic corners, image dimensions, source/session, orientation and calibration revision with an explicit calibration command.
- Reject invalid polygon/click order, mismatched resize/crop and stale calibration; support cancel/retry without saving bad geometry.

## Acceptance criteria

- [ ] A saved calibration can reconstruct the same image deterministically.
- [ ] Orientation errors are visible in square-name preview.
- [ ] Reusing geometry for another image size requires explicit recalibration or a validated transform.

## Verification

- [ ] Click-to-semantic conversion for four rotations and invalid polygons.
- [ ] Persistence/mismatch rejection and cancellation.

## Demonstration / PR evidence

Calibrate a real image manually and inspect its labeled grid.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-116"></a>

## DC-116 - Assemble conservative 64-square observations

<!-- doublecheck:DC-116 -->
Turn detections into a partial position without hiding uncertainty.

**Milestone:** M1 | **Area:** vision | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-006, DC-113, DC-114

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/vision/reconstruction.py`
- `tests/test_reconstruction.py`

## Implementation

- Combine contact assignments, geometry quality and explicit visibility/coverage input into all 64 SquareObservation records.
- Resolve duplicate detections only with documented confidence/margin policy; surface conflicting types, off-board points and boundary ambiguity.
- Do not infer empty purely from absence; use a documented, validated clear-square policy and manual occlusion masks initially, leaving unsupported squares unknown.
- Export resolved piece placement only after unknowns/conflicts are corrected; never set full FEN metadata from an image alone.

## Acceptance criteria

- [ ] Boxes can overlap another square while base points still assign correctly.
- [ ] Occluded or unsupported squares remain unknown, and collisions are surfaced.
- [ ] A fully resolved board exports matching piece-placement FEN.

## Verification

- [ ] Duplicates/conflicts, hidden bases, missed detections, empty clear squares and wrong geometry.
- [ ] Complete 64-square fixture comparison and partial-FEN refusal.

## Demonstration / PR evidence

Reconstruct a mocked oblique-board example with visible uncertainty.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-117"></a>

## DC-117 - Build a static image viewer with manual correction

<!-- doublecheck:DC-117 -->
Deliver a usable photo-to-digital-board application.

**Milestone:** M1 | **Area:** ui | **Suggested lane:** C | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-005, DC-006, DC-115, DC-116

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/ui/static.py`
- `tests/test_static_service.py`

## Implementation

- Use a lightweight local Python UI, initially Streamlit if the chosen environment supports it; keep logic in tested services.
- Load an image, calibrate/select saved geometry, run inference, and show detection overlay plus digital board and uncertainty reasons.
- Allow type/color/empty corrections per square, retaining raw observations separately from edits and requiring confirmation before exporting placement FEN.
- Offer full-state initialization only with explicit turn/castling/en-passant/counter inputs and python-chess validity checks.

## Acceptance criteria

- [ ] The UI works with mock detections before model integration.
- [ ] Corrections do not change original detector artifacts.
- [ ] Users can save image/config/calibration/prediction/correction results for reproducibility.

## Verification

- [ ] Service tests for edits, unresolved exports and invalid metadata.
- [ ] Manual UI walkthrough of orientation, correction, save/reopen and error messages.

## Demonstration / PR evidence

Upload a photograph, correct uncertain squares, and export a resolved placement.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-118"></a>

## DC-118 - Collect and freeze real-photo evaluation datasets

<!-- doublecheck:DC-118 -->
Measure generalization on the physical board without test leakage.

**Milestone:** M1 | **Area:** research | **Suggested lane:** shared | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-101, DC-114

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `data/real/`
- `docs/REAL_DATA.md`
- `docs/experiments/evaluation-plan.md`

## Implementation

- Create a capture/annotation guide with semantic corners, all square labels/FEN, visibility, contact labels where practical, viewpoint/lighting and camera-session metadata.
- Collect diverse real positions, camera angles/distances, lighting, and partial occlusions; keep train/development/final-test groups separate by session and repeated position.
- Double-review labels, freeze manifests and hashes, and predeclare primary metrics, denominators, uncertainty policy and realistic target thresholds on development data.
- Keep photos out of Git, commit manifests/provenance and a tiny shareable example only; record consent/provenance where relevant.

## Acceptance criteria

- [ ] Every evaluated photo has verified ground truth and a reproducible group/split ID.
- [ ] Test photos never guide randomization, tuning or model selection.
- [ ] Numeric targets and capture counts are decided before final-test evaluation; no unsupported accuracy promise is made.

## Verification

- [ ] Split-leakage and annotation validation scripts.
- [ ] Independent second review of a representative labeled subset.

## Demonstration / PR evidence

Publish the capture protocol, frozen manifest hashes and predeclared evaluation plan.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-119"></a>

## DC-119 - Implement piece, localization, and board evaluation

<!-- doublecheck:DC-119 -->
Report metrics that distinguish detector quality from mapping quality.

**Milestone:** M1 | **Area:** ml | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-108, DC-113, DC-116, DC-118

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/training/evaluate.py`
- `tests/test_evaluation.py`

## Implementation

- Match detections to ground-truth objects with a documented class-aware/agnostic policy; report precision/recall, confusion and keypoint pixel/board-unit errors.
- Report correct-square rate, square accuracy, unknown/coverage rate, and exact 64-square accuracy; unknowns count as failures for complete-board success.
- Evaluate manual ground-truth geometry separately from predicted geometry and raw predictions separately from manual corrections.
- Produce synthetic/real and viewpoint/occlusion/class breakdowns with image/group counts, latency and uncertainty intervals where sample size permits.

## Acceptance criteria

- [ ] Hand-computed tiny examples reproduce all metric denominators.
- [ ] Duplicate detections and empty/unknown squares cannot inflate exact-board success.
- [ ] Evaluation records checkpoint/config/split hashes and writes per-image failures.

## Verification

- [ ] Perfect/empty/all-wrong/duplicate predictions and partial coverage.
- [ ] Macro/micro aggregation and held-out grouping correctness.

## Demonstration / PR evidence

Evaluate a pilot model on synthetic and real development sets.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-120"></a>

## DC-120 - Generate the audited full synthetic dataset

<!-- doublecheck:DC-120 -->
Scale only the render settings already proven useful and affordable.

**Milestone:** M1 | **Area:** synthetic | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-110, DC-111

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `docs/experiments/dataset-release.md`
- `docs/datasets/`
- `configs/dataset.toml`

## Implementation

- Run the approved count/budget as an explicit local job; save command/config/seed manifest and actual throughput/storage/error statistics.
- Audit samples throughout the run and at completion, including every class and rare-case stratum.
- Freeze split manifest, checksums and dataset version; keep rendered images external to ordinary Git history and document storage/rebuild steps.

## Acceptance criteria

- [ ] Generation can resume and the final audit has no structural failures.
- [ ] No position/game/view grouping leaks between splits.
- [ ] Actual sample count and deviations from the planned budget are documented.

## Verification

- [ ] Full structural audit plus representative visual overlays.
- [ ] Rebuild a handful of IDs from recorded seeds and compare scene metadata.

## Demonstration / PR evidence

Attach the dataset release manifest and audit report; do not commit bulk images.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-121"></a>

## DC-121 - Train and select the first full model

<!-- doublecheck:DC-121 -->
Produce a reproducible baseline with measured real-image limitations.

**Milestone:** M1 | **Area:** ml | **Suggested lane:** A | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-112, DC-119, DC-120

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `docs/experiments/model-v1.md`
- `docs/models/`
- `configs/training.toml`

## Implementation

- Run the selected configuration within the separate training budget; retain last/best checkpoints, logs and actual device/runtime/VRAM.
- Select checkpoints using validation results only, then evaluate the frozen synthetic and real tests once for this declared model.
- Commit a small model manifest containing checksum, class/schema map, configuration, environment, storage location and measured metrics.
- Document failure modes and uncertainty coverage; if targets fail, retain an honest baseline and create targeted follow-up issues rather than rewriting thresholds.

## Acceptance criteria

- [ ] Checkpoint loads through the production adapter and produces matching evaluation metadata.
- [ ] Results separate raw automatic reconstruction from manual correction.
- [ ] Training can be reproduced/resumed from documented inputs.

## Verification

- [ ] Checkpoint integrity/load and one-image inference smoke.
- [ ] Run the final evaluation command against frozen manifests and preserve outputs.

## Demonstration / PR evidence

Demonstrate model-v1 predictions on held-out photographs.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-122"></a>

## DC-122 - Integrate and release static reconstruction milestone

<!-- doublecheck:DC-122 -->
Finish a demonstrable CNN submission before starting advanced tracking.

**Milestone:** M1 | **Area:** integration | **Suggested lane:** shared | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-007, DC-117, DC-121

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `tests/integration/test_static_pipeline.py`
- `docs/demos/M1.md`
- `docs/releases/M1.md`

## Implementation

- Wire real model adapter into the existing photo flow with calibration, overlays, uncertainty, manual correction, and placement export.
- Add a small distributable integration fixture and document external checkpoint retrieval/verification.
- Record a real-photo demo, exact-board/coverage metrics, known limitations, and whether predeclared targets passed; gate the release on an explicit review of any shortfall.

## Acceptance criteria

- [ ] Clean setup reproduces a real-image reconstruction and export after explicit corrections.
- [ ] Automated results and corrected results are visibly distinct.
- [ ] Milestone review has reproducible metrics, demo and limitations.

## Verification

- [ ] Small image-to-observation integration with fake model in CPU CI.
- [ ] Hardware/model integration on the physical test setup and manual UI checklist.

## Demonstration / PR evidence

Follow docs/demos/M1.md from image selection through saved placement.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-201"></a>

## DC-201 - Implement interchangeable webcam and video-file sources

<!-- doublecheck:DC-201 -->
Feed identical frame records from live and prerecorded inputs.

**Milestone:** M2 | **Area:** vision | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-004, DC-005

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/vision/camera.py`
- `tests/test_frame_sources.py`

## Implementation

- Wrap OpenCV capture in a context-managed FrameSource with explicit open/EOF/disconnect handling and RGB conversion.
- Assign session/frame identities and source capture timestamps; for video use presentation time, not processing wall time.
- Handle resolution/orientation changes as new calibration requirements, and expose explicit stop/reopen rather than silent reconnect under the same identity.

## Acceptance criteria

- [ ] File and fake webcam sources satisfy the same protocol.
- [ ] EOF, unreadable input and camera disconnect are distinct outcomes.
- [ ] Resources close after stop and exceptions.

## Verification

- [ ] Fake capture tests for RGB, timing, EOF, disconnect and changed resolution.
- [ ] Optional real-camera/file smoke outside standard CI.

## Demonstration / PR evidence

Print frame IDs/timestamps from a short video and an attached webcam.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-202"></a>

## DC-202 - Add bounded capture and inference scheduling

<!-- doublecheck:DC-202 -->
Keep capture and display responsive when inference is slower than capture.

**Milestone:** M2 | **Area:** vision | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-113, DC-201

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/vision/pipeline.py`
- `tests/test_pipeline_scheduling.py`

## Implementation

- Use a latest-frame bounded queue and configurable inference cadence; avoid unbounded lag and count dropped frames.
- Run the model once per selected capture identity; record capture/inference/output times and associate every result with its original frame.
- Provide explicit stop, worker exception propagation and teardown; maintain CPU fallback and no UI dependency.

## Acceptance criteria

- [ ] Slow inference never creates an expanding queue or mislabels results with a newer frame.
- [ ] Stopping releases the camera and worker promptly.
- [ ] Observed cadence/latency/drop counts are available in diagnostics.

## Verification

- [ ] Deterministic slow fake detector with a fast fake source.
- [ ] Stop/error propagation and duplicate-frame prevention.

## Demonstration / PR evidence

Show a video playing smoothly with inference deliberately limited to a lower frequency.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-203"></a>

## DC-203 - Track calibration validity across camera motion

<!-- doublecheck:DC-203 -->
Reuse geometry only while evidence supports the same board plane.

**Milestone:** M2 | **Area:** vision | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-115, DC-201

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/vision/board_tracking.py`
- `tests/test_board_tracking.py`

## Implementation

- Track calibrated board features/corners using a simple robust planar method and forward/backward or reprojection checks.
- Invalidate geometry on excessive residuals, lost coverage, image-size/orientation change or camera discontinuity; request manual recalibration when recovery is uncertain.
- Assign geometry revisions and quality to observations, retaining semantic corner identities through updates.

## Acceptance criteria

- [ ] Camera movement cannot silently reuse a stale homography.
- [ ] Small valid motion preserves correct square mapping.
- [ ] Low-texture/occluded failure is surfaced as unknown geometry.

## Verification

- [ ] Synthetic perspective sequences with known corner motion and outliers.
- [ ] Cut, board loss, resized frame and wrong orientation scenarios.

## Demonstration / PR evidence

Move the camera around a stationary board and show valid/invalid calibration states.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-204"></a>

## DC-204 - Add conservative occlusion and clear-square coverage

<!-- doublecheck:DC-204 -->
Prevent hands and hidden pieces from becoming empty-square evidence.

**Milestone:** M2 | **Area:** vision | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-116, DC-201

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/vision/visibility.py`
- `tests/test_visibility.py`

## Implementation

- Begin with configurable manual masks plus frame-quality/motion/foreground heuristics; use calibrated square regions and document the method's limits.
- Treat tall-piece overlap, dense crowded regions and suspected hands as reduced/unknown coverage rather than claiming a perfect occlusion detector.
- Produce square coverage/quality and reasons independent of piece type; expose thresholds for later validation.

## Acceptance criteria

- [ ] A covered piece does not become confidently empty.
- [ ] Clear empty squares can contribute explicit negative evidence under the validated policy.
- [ ] Disabling the visibility heuristic leaves uncertain areas unknown.

## Verification

- [ ] Occlusion masks, hand-like foreground, shadow and blur fixtures.
- [ ] Dense oblique boards and genuinely empty clear regions.

## Demonstration / PR evidence

Cover a board region with a hand and show those squares becoming unknown.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-205"></a>

## DC-205 - Implement bounded quality-weighted temporal fusion

<!-- doublecheck:DC-205 -->
Improve stationary estimates without counting repeated frames as independent truth.

**Milestone:** M2 | **Area:** tracking | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-006, DC-202, DC-203, DC-204

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/tracking/fusion.py`
- `tests/test_fusion.py`

## Implementation

- Maintain 64x13 evidence with separate unknown status, bounded age/window, and configurable geometry/coverage/image-quality weights.
- Deduplicate exact frame identities and downweight near-identical adjacent frames through elapsed-time/viewpoint novelty; initially use a simple weighted average.
- Handle no-evidence and expiry without NaN; expose per-square uncertainty/effective support and invalidate affected-square API.
- Do not initialize fusion from confirmed-board certainty in a way that masks observed changes; document any prior separately.

## Acceptance criteria

- [ ] Duplicate frames never increase support.
- [ ] Occluded/unknown observations add no empty evidence.
- [ ] Conflicting evidence stays uncertain and old evidence expires.

## Verification

- [ ] Deterministic noise, correlated repeats, expiry, all-unknown and conflicting-view sequences.
- [ ] Verify independent clear observations can improve the documented uncertainty measure without guaranteeing accuracy.

## Demonstration / PR evidence

Compare a noisy single frame with a fused stationary-board observation.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-206"></a>

## DC-206 - Associate multiple views with one stationary board session

<!-- doublecheck:DC-206 -->
Combine new angles only when the physical board state is still the same.

**Milestone:** M2 | **Area:** tracking | **Suggested lane:** B | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-205

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/tracking/session.py`
- `tests/test_stationary_session.py`

## Implementation

- Use an explicit stationary-scan session and confirmed semantic orientation; calibrate each view independently.
- Weight view novelty and quality, detect likely board-state changes, and reset or pause fusion when stationarity is no longer supported.
- Retain per-view provenance; do not infer that two unrelated boards share a position just because their images look similar.

## Acceptance criteria

- [ ] Different views of one fixed board map to the same 64 square identities.
- [ ] A moved piece or session restart cannot silently fuse old and new states.
- [ ] View-level contributions can be inspected for debugging.

## Verification

- [ ] Multi-view mock sequence with complementary occlusions.
- [ ] State-change, orientation mismatch and session reset.

## Demonstration / PR evidence

Move the camera to reveal a hidden region and inspect the added evidence.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-207"></a>

## DC-207 - Add live stationary reconstruction and uncertainty UI

<!-- doublecheck:DC-207 -->
Make camera movement useful for resolving uncertain stationary positions.

**Milestone:** M2 | **Area:** ui | **Suggested lane:** C | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-117, DC-202, DC-205, DC-206

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/ui/live.py`
- `tests/test_live_service.py`

## Implementation

- Display live image, geometry status, digital board, uncertain squares and per-square evidence/coverage, using a lightweight UI with bounded refresh.
- Provide source selection, start/stop/recalibrate/reset-scan, snapshot/export and manual corrections.
- Keep raw/fused/corrected results distinct, preserve responsive controls, and expose pipeline errors without freezing the session.

## Acceptance criteria

- [ ] The UI works with a recorded/mock provider as well as a camera.
- [ ] Users can identify which squares need a better view.
- [ ] Export remains blocked until unresolved squares are explicitly corrected.

## Verification

- [ ] Service tests for scan lifecycle, reset and stale output suppression.
- [ ] Manual webcam/video UI responsiveness and failure walkthrough.

## Demonstration / PR evidence

Reconstruct a stationary board while moving the camera and resolve uncertainty.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-208"></a>

## DC-208 - Evaluate single-frame and multi-view reconstruction

<!-- doublecheck:DC-208 -->
Measure whether fusion improves results rather than assuming it does.

**Milestone:** M2 | **Area:** research | **Suggested lane:** shared | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-119, DC-206, DC-207

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `docs/experiments/fusion.md`
- `src/doublecheck/training/evaluate_sequences.py`

## Implementation

- Record fixed-position sequences with known truth, viewpoint changes, repeated frames and temporary occlusions; freeze session-grouped development/test sets.
- Compare the same detector and frames using single-frame, temporal-only and multi-view fusion; report exact-board accuracy, coverage, stability, time-to-resolution and latency.
- Select weights/thresholds on development sessions only and retain per-sequence traces; report regressions and confidence limits.

## Acceptance criteria

- [ ] Repeated-frame tests cannot inflate independent evidence counts.
- [ ] All methods use equivalent input budgets and held-out sessions.
- [ ] Measured benefit or failure and viewpoint/occlusion breakdowns are documented.

## Verification

- [ ] Metric checks on hand-computed sequences.
- [ ] Re-run the frozen sequence evaluation from saved predictions.

## Demonstration / PR evidence

Attach comparison tables and one trace showing complementary views.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-209"></a>

## DC-209 - Release live stationary-board reconstruction

<!-- doublecheck:DC-209 -->
Finish a usable live reconstruction milestone before automatic move commitment.

**Milestone:** M2 | **Area:** integration | **Suggested lane:** shared | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-122, DC-208

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `tests/integration/test_live_reconstruction.py`
- `docs/demos/M2.md`
- `docs/releases/M2.md`

## Implementation

- Bundle webcam/file input, scheduling, geometry validity, visibility, fusion and uncertainty UI.
- Create a reproducible prerecorded demo plus live camera checklist and measured resource/latency report.
- Document that this milestone reconstructs stationary boards and does not yet claim verified move recording.

## Acceptance criteria

- [ ] A clean setup reproduces a stationary scan from a video file.
- [ ] Camera motion/occlusion either maintains valid geometry or visibly requests recovery.
- [ ] Release includes measured comparison with single-frame output.

## Verification

- [ ] CPU integration with deterministic recorded observations and fake detector.
- [ ] Hardware UI demonstration on the real board.

## Demonstration / PR evidence

Follow docs/demos/M2.md and save a fused position.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-301"></a>

## DC-301 - Detect movement and board stabilization

<!-- doublecheck:DC-301 -->
Detect candidate activity without equating every visual change to a move.

**Milestone:** M3 | **Area:** tracking | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-006, DC-203, DC-204

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/tracking/movement.py`
- `tests/test_movement.py`

## Implementation

- Measure board-relative motion and occupancy changes with configurable start/settle thresholds and hysteresis.
- Separate camera movement, hands, lighting changes and piece activity; invalidate visual evidence while geometry is unreliable.
- Emit movement/settled signals with capture timestamps and affected-region estimates; never mutate chess state.

## Acceptance criteria

- [ ] Stationary noise and brief shadows cannot independently create a committed move.
- [ ] Lift/place sequences wait for stable clear evidence.
- [ ] Camera motion triggers geometry handling rather than a fake chess transition.

## Verification

- [ ] No-motion, hand hover, lifted/replaced piece, capture, shadow and camera movement fixtures.
- [ ] Variable frame rate and missing-frame stabilization timing.

## Demonstration / PR evidence

Plot/log movement and settling phases from a recorded move.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-302"></a>

## DC-302 - Rank legal successors and the no-move candidate

<!-- doublecheck:DC-302 -->
Use chess constraints while preserving uncertainty and abstention.

**Milestone:** M3 | **Area:** tracking | **Suggested lane:** C | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-004, DC-006, DC-009

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/tracking/move_validator.py`
- `tests/test_move_candidates.py`

## Implementation

- Enumerate legal moves from an immutable confirmed snapshot, apply to copies, and include the unchanged position.
- Score observed-square likelihoods/quality with numerical floors; report support/contradiction on changed squares separately from overall agreement.
- Require minimum usable evidence and a winner/no-move margin; unknown critical squares prevent confirmation.
- Return ranked candidates and diagnostics without pushing any move; configurable thresholds are tuned on development traces.

## Acceptance criteria

- [ ] Noise can rank no-move highest; ambiguity returns unresolved candidates.
- [ ] Special moves derive affected squares from before/after placement.
- [ ] Matching unchanged squares cannot overwhelm a contradicted destination.

## Verification

- [ ] Normal moves, capture, castling, en passant, queen/underpromotion and check constraints.
- [ ] Unknown source/destination, tied candidates, zero probabilities and all-unknown board.

## Demonstration / PR evidence

Rank candidates for a mocked e2e4 and an ambiguous promotion.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-303"></a>

## DC-303 - Implement the move-tracking state machine

<!-- doublecheck:DC-303 -->
Convert sustained evidence into a proposal that can be safely committed.

**Milestone:** M3 | **Area:** tracking | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-004, DC-301, DC-302

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/tracking/state_machine.py`
- `tests/test_tracking_states.py`

## Implementation

- Implement STABLE, MOVEMENT_DETECTED, VERIFYING, COMMIT_MOVE and RECOVERY with explicit transition table and capture-time deadlines.
- Require stable clear evidence, independent support and configured score margin before proposing a move; allow no-move return after a hand/piece is replaced.
- Latch pending proposals until commit acknowledgement/rejection; reject stale state revisions and duplicate/out-of-order frames.
- Expose reasons/status for UI and logs; do not let this module mutate or record game state.

## Acceptance criteria

- [ ] One physical move yields at most one outstanding proposal.
- [ ] A hand hover or lifted/replaced piece returns to STABLE with no move.
- [ ] Ambiguous/missed transitions enter RECOVERY with the prior state intact.

## Verification

- [ ] Deterministic full transition-table tests using mocks.
- [ ] Duplicate frames, noisy settling, timeout, delayed acknowledgement and stale revision.

## Demonstration / PR evidence

Replay a mocked move and a no-move interaction through the state log.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-304"></a>

## DC-304 - Coordinate versioned move commits

<!-- doublecheck:DC-304 -->
Make a verified proposal update game state and observers exactly once.

**Milestone:** M3 | **Area:** game | **Suggested lane:** C | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-009, DC-010, DC-303

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/game/coordinator.py`
- `tests/test_commit_coordinator.py`

## Implementation

- Use a single coordinator with expected game/revision and event-ID checks; revalidate legality before committing.
- Construct before/after FEN, SAN and affected-square event once, then notify recorder/fusion/UI only from the acknowledged committed transition.
- Start with an in-memory event sink; expose a narrow persistence boundary for DC-309 without claiming crash durability yet.
- Handle rejected proposals and listener errors without a second board push; keep expensive engine work outside the commit path.

## Acceptance criteria

- [ ] Stale/illegal proposals leave all authoritative state unchanged.
- [ ] Retrying the same event ID cannot duplicate history or PGN.
- [ ] Game state, event payload and recorder mainline agree after every successful commit.

## Verification

- [ ] Retry, stale proposal, recorder/listener failure, and two competing proposals.
- [ ] Full event/FEN consistency for capture and castling.

## Demonstration / PR evidence

Feed the same proposed move twice and show one recorded SAN move.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-305"></a>

## DC-305 - Invalidate stale square evidence after each transition

<!-- doublecheck:DC-305 -->
Prevent the old position from reappearing after a confirmed move.

**Milestone:** M3 | **Area:** tracking | **Suggested lane:** B | **Priority:** P0 | **Size:** S

**Blocking dependencies:** DC-205, DC-304

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/tracking/fusion.py`
- `tests/test_post_move_evidence.py`

## Implementation

- Compute affected squares from board diffs for normal moves, captures, castling, en passant and promotions.
- Reset or sharply downweight affected-square evidence using a state-revision/capture-time boundary; retain valid unchanged-square evidence.
- Discard delayed pre-commit frames for changed squares and reset the tracker proposal latch only after acknowledgement.

## Acceptance criteria

- [ ] A captured/moved piece cannot persist on its previous square because of historical fusion.
- [ ] Castling invalidates four squares; en passant invalidates its distinct captured-pawn square.
- [ ] Unchanged-square confidence need not be relearned from zero.

## Verification

- [ ] Delayed inference result across commit, repeated old frames and session restart.
- [ ] Affected-square counts/content for every special move.

## Demonstration / PR evidence

Replay a move through fusion and inspect source/destination evidence before and after.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-306"></a>

## DC-306 - Cover complete move semantics and game endings

<!-- doublecheck:DC-306 -->
Verify the whole observation-to-event pipeline on difficult legal transitions.

**Milestone:** M3 | **Area:** integration | **Suggested lane:** shared | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-305

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `tests/integration/test_special_moves.py`
- `tests/fixtures/games/`

## Implementation

- Create legally reachable or valid custom-FEN scenarios for all captures, both castles for both colors, en passant, every promotion, checks and game endings.
- Include occluded intermediate frames, lifted/replaced pieces, repeated frames and camera movement in prerecorded observation sequences.
- Assert confirmed FEN, event sequence, affected-square invalidation and PGN after every accepted move, and no event for rejected/no-move cases.

## Acceptance criteria

- [ ] Every deterministic fixture produces the expected UCI list exactly once.
- [ ] Insufficient evidence abstains instead of selecting an arbitrary promotion.
- [ ] Terminal game status is consistent with python-chess and PGN result handling.

## Verification

- [ ] Full mock integration suite with no detector dependency.
- [ ] Regression fixture for each discovered special-move failure.

## Demonstration / PR evidence

Replay the special-move fixture set and generate a pass/fail summary.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-307"></a>

## DC-307 - Implement bounded missed-move recovery

<!-- doublecheck:DC-307 -->
Recover from observation gaps without silently guessing game history.

**Milestone:** M3 | **Area:** tracking | **Suggested lane:** B | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-303, DC-305

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/tracking/recovery.py`
- `tests/test_recovery.py`

## Implementation

- Preserve the last confirmed snapshot, collect a fresh stable scan, and try legal one-move successors before an explicitly bounded short sequence search.
- Limit depth, branching/time budget and candidate count; require unique sufficiently supported sequence or abstain.
- Keep ambiguous histories unresolved even when they reach a similar placement; allow rescan/manual correction instead of fabricating metadata.
- Submit recovered sequences through the coordinator with revision checks and visible user confirmation when history remains incomplete.

## Acceptance criteria

- [ ] A uniquely supported short missed sequence can be proposed with diagnostics.
- [ ] Ambiguous/off-budget searches end in actionable RECOVERY without state mutation.
- [ ] Loss and return of board do not reset the game automatically.

## Verification

- [ ] One/two missed plies, multiple plausible histories, no valid path and search timeout.
- [ ] Occluded critical square and castling/en-passant metadata ambiguity.

## Demonstration / PR evidence

Skip observation frames across two moves and demonstrate recovery or explicit abstention.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-308"></a>

## DC-308 - Add start-position metadata, takebacks, and rescan correction

<!-- doublecheck:DC-308 -->
Give users a controlled way to establish or repair authoritative state.

**Milestone:** M3 | **Area:** game | **Suggested lane:** C | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-011, DC-304

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/game/corrections.py`
- `src/doublecheck/ui/recording.py`
- `tests/test_corrections.py`

## Implementation

- Support standard start, complete valid FEN, or resolved scan plus explicit missing metadata; validate consistency before recording.
- Implement takeback by rebuilding retained legal history, incrementing revision and invalidating pending tracking/engine work.
- Treat arbitrary rescan replacement as a correction/new segment with explicit history boundary; never disguise it as a legal forward move.
- Keep manual corrections distinct from raw observations and describe effects on PGN/history before applying.

## Acceptance criteria

- [ ] No scan invents side-to-move, castling rights or prior moves.
- [ ] Takeback/correction prevents stale proposals from committing.
- [ ] Exported PGN contains only a valid retained game/segment.

## Verification

- [ ] Custom starts, castling metadata, takeback followed by alternative move and stale result rejection.
- [ ] Invalid FEN, correction cancellation, and segment export.

## Demonstration / PR evidence

Take back one recorded move, apply an alternative, and export valid PGN.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-309"></a>

## DC-309 - Persist an append-only game event journal

<!-- doublecheck:DC-309 -->
Recover acknowledged recording state after interruption.

**Milestone:** M3 | **Area:** game | **Suggested lane:** C | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-304, DC-308

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/game/persistence.py`
- `tests/test_event_recovery.py`

## Implementation

- Implement a per-game versioned JSONL event journal for initial state, moves, takebacks/corrections and end metadata with event IDs and revision continuity.
- Integrate write-ahead validation: precompute a legal transition, durably append/flush before acknowledging, then apply; persistence errors stop commit acknowledgement.
- Rebuild state/PGN from the valid prefix; detect duplicates, corrupt/truncated final lines and broken FEN/revision links and require explicit recovery action.
- Write derived PGN atomically; keep its failure separate from the authoritative event log and document single-writer/local-filesystem assumptions.

## Acceptance criteria

- [ ] Every acknowledged move survives simulated process restart.
- [ ] Replay is idempotent and rejects inconsistent/corrupt history.
- [ ] Interrupted writes and disk failures never produce a silently different confirmed game.

## Verification

- [ ] Fault injection before/after journal append, before acknowledgement and during PGN replacement.
- [ ] Restart with duplicate event, truncated tail, takeback and custom initial FEN.

## Demonstration / PR evidence

Terminate a fixture recording mid-run, restart, and recover its acknowledged position.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-310"></a>

## DC-310 - Evaluate automatic recording on held-out real games

<!-- doublecheck:DC-310 -->
Measure complete recording quality and recovery behavior.

**Milestone:** M3 | **Area:** research | **Suggested lane:** shared | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-119, DC-209, DC-306, DC-307, DC-308, DC-309

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/training/evaluate_tracking.py`
- `docs/experiments/move-recording.md`

## Implementation

- Freeze representative development/test game videos and verified UCI/PGN plus move timestamps, including occlusion, camera motion and special moves.
- Compare independent frame recognition with rule-constrained tracking using the same detector and input budget.
- Report move precision/recall, false commits, duplicate commits, missed moves, recovery/manual interventions, commit delay and whole-game correctness.
- Tune thresholds on development games only; evaluate final raw tracking separately from human-assisted corrections.

## Acceptance criteria

- [ ] No-move/hand-only stress sequences produce zero false commits in the deterministic acceptance fixtures.
- [ ] Held-out reports include every failure and manual intervention.
- [ ] A whole game counts correct only when the ordered UCI sequence and final metadata match ground truth.

## Verification

- [ ] Hand-computed move alignment and duplicate/missed-event metric examples.
- [ ] Replay saved predictions to reproduce the final report without rerunning inference.

## Demonstration / PR evidence

Record and evaluate at least one complete physical game under the declared protocol.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-311"></a>

## DC-311 - Release automatic physical game recording

<!-- doublecheck:DC-311 -->
Deliver the primary objective: verified moves, correct state, and PGN.

**Milestone:** M3 | **Area:** integration | **Suggested lane:** shared | **Priority:** P0 | **Size:** M

**Blocking dependencies:** DC-310

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/ui/recording.py`
- `tests/integration/test_recording_pipeline.py`
- `docs/demos/M3.md`
- `docs/releases/M3.md`

## Implementation

- Integrate recording start/stop, confirmed board versus observed estimate, move list, pending/recovery status, journal, takeback and PGN export.
- Create a prerecorded end-to-end demo and a live real-board checklist with actual latency and intervention results.
- Review declared recording targets and any shortfalls explicitly; preserve M1/M2 demos as independent entry points.

## Acceptance criteria

- [ ] A physical or prerecorded complete game yields a replayable valid PGN.
- [ ] Ambiguity preserves the prior confirmed state and exposes recovery controls.
- [ ] Saved sessions resume through journal replay and clean stop releases resources.

## Verification

- [ ] CPU game-length integration with mocked/recorded observations.
- [ ] Real model/camera demo and exported PGN replay verification.

## Demonstration / PR evidence

Follow docs/demos/M3.md and attach the resulting PGN and event log.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-401"></a>

## DC-401 - Implement a local Stockfish UCI adapter

<!-- doublecheck:DC-401 -->
Analyze manually supplied legal positions before coupling to live recording.

**Milestone:** M4 | **Area:** game | **Suggested lane:** C | **Priority:** P1 | **Size:** M

**Blocking dependencies:** DC-004, DC-009

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/game/engine.py`
- `tests/test_engine_adapter.py`
- `docs/ENGINE.md`

## Implementation

- Locate a user-configured Stockfish executable and use python-chess UCI communication with explicit time/depth/node, thread and memory limits.
- Return versioned EngineResult values with white-perspective centipawn score or signed mate distance and legal UCI PV; retain the requested FEN.
- Keep one managed engine process per session and close it on stop/error; handle missing executable, timeout, invalid position and process death.
- Document binary provenance and redistribution/license implications if distributing a bundle; downloading an engine is not required by CPU CI.

## Acceptance criteria

- [ ] A supplied valid FEN yields a legal PV or terminal-position result.
- [ ] Mate scores are not confused with centipawns.
- [ ] Missing/crashed engine is a recoverable optional-feature error.

## Verification

- [ ] Fake UCI process tests including delayed output, timeout and shutdown.
- [ ] Explicitly marked smoke against a locally installed Stockfish.

## Demonstration / PR evidence

Analyze a supplied FEN from the CLI without a camera.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-402"></a>

## DC-402 - Coordinate nonblocking versioned engine analysis

<!-- doublecheck:DC-402 -->
Ensure a slow analysis never blocks recording or describes the wrong position.

**Milestone:** M4 | **Area:** game | **Suggested lane:** C | **Priority:** P1 | **Size:** M

**Blocking dependencies:** DC-401, DC-304, DC-308

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/game/analysis.py`
- `tests/test_analysis_coordinator.py`

## Implementation

- Use an asyncio task or a dedicated worker around the selected API; bound outstanding work and cancel/replace outdated requests.
- Tag requests/results with game ID, state revision, request ID and FEN; invalidate on moves, takebacks, corrections and playback navigation.
- Only deliver results matching the currently selected analysis position; handle stop and engine restart without leaked tasks/processes.

## Acceptance criteria

- [ ] Rapid move updates leave only the newest result eligible for display.
- [ ] Recorder/UI controls remain responsive during analysis.
- [ ] Changing game or playback position cannot display a stale best move.

## Verification

- [ ] Out-of-order fake engine completion, cancellation races and takeback.
- [ ] Worker failure, bounded queue and resource teardown.

## Demonstration / PR evidence

Delay an old analysis deliberately, make another move, and show its result is ignored.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-403"></a>

## DC-403 - Display position evaluation, PV, and move arrows

<!-- doublecheck:DC-403 -->
Make engine recommendations understandable in a practice/analysis view.

**Milestone:** M4 | **Area:** ui | **Suggested lane:** C | **Priority:** P1 | **Size:** S

**Blocking dependencies:** DC-117, DC-402

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/ui/analysis.py`
- `tests/test_analysis_viewmodel.py`

## Implementation

- Show score with explicit white perspective, mate distance, SAN-converted legal PV and optional alternative lines.
- Draw the best-move arrow on the digital board only for the matching displayed FEN/revision.
- Expose engine enable/disable and analysis limits; clear recommendations while a new position is pending.

## Acceptance criteria

- [ ] Black-to-move positions still use consistent evaluation sign.
- [ ] No stale result or illegal PV is rendered.
- [ ] Engine absence leaves recording and playback usable.

## Verification

- [ ] Viewmodel score/mate conversion and stale filtering.
- [ ] Manual UI check of arrow direction, terminal positions and error display.

## Demonstration / PR evidence

Step through two positions and observe correctly updated evaluation/arrows.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-404"></a>

## DC-404 - Add PGN import and complete playback controls

<!-- doublecheck:DC-404 -->
Replay existing games without a camera or model.

**Milestone:** M4 | **Area:** ui | **Suggested lane:** C | **Priority:** P1 | **Size:** M

**Blocking dependencies:** DC-005, DC-011

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/ui/playback.py`
- `tests/test_playback_service.py`

## Implementation

- Provide file import/game selection, first/previous/next/last, seek-by-move and play/pause with configurable interval.
- Render SAN move list, metadata and active ply. Accept an optional analysis service, adding version-safe results once DC-402 exists; base playback must work without it.
- Keep replay state separate from active recording; surface import errors and unsupported/partial games explicitly.

## Acceptance criteria

- [ ] A PGN-only session launches without camera/model dependencies.
- [ ] Auto-play stops at the final ply and responds to pause/seek.
- [ ] Import and navigation never mutate a concurrently recorded game.

## Verification

- [ ] Service tests for navigation, timer lifecycle and multi-game selection.
- [ ] Manual UI walkthrough with custom-FEN, empty and malformed PGN.

## Demonstration / PR evidence

Import a PGN, play it, seek to a move, and request optional analysis.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-405"></a>

## DC-405 - Assemble one local application with separate modes

<!-- doublecheck:DC-405 -->
Unify working features while preserving standalone milestone demos.

**Milestone:** M4 | **Area:** ui | **Suggested lane:** C | **Priority:** P1 | **Size:** M

**Blocking dependencies:** DC-311, DC-403, DC-404

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/ui/app.py`
- `tests/test_application_lifecycle.py`
- `docs/USER_GUIDE.md`

## Implementation

- Provide photo reconstruction, live scan, game recording and PGN playback as simple modes using existing services.
- Share configuration/status/error handling while owning camera, inference and engine resources through explicit session lifecycle.
- Support saved session reopening, PGN export and manual recovery; keep UI callbacks thin and all heavy work bounded.

## Acceptance criteria

- [ ] Mode switches close obsolete workers/cameras/engine tasks.
- [ ] Mock, file and live inputs use the same application services.
- [ ] A user can follow the guide from setup through recording and playback.

## Verification

- [ ] Lifecycle tests with fake resources and injected failures.
- [ ] Manual end-to-end mode switching and resumed recording.

## Demonstration / PR evidence

Record a short game, export/import it and analyze a playback position.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-406"></a>

## DC-406 - Run end-to-end reliability and performance checks

<!-- doublecheck:DC-406 -->
Establish practical operating limits on the target hardware.

**Milestone:** M4 | **Area:** integration | **Suggested lane:** shared | **Priority:** P1 | **Size:** M

**Blocking dependencies:** DC-405

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `tests/integration/test_end_to_end.py`
- `docs/experiments/system-performance.md`

## Implementation

- Run full-game prerecorded regression, long no-move/occlusion/camera-loss sessions, session reload and repeated mode switches.
- Measure capture-to-observation, move-commit and engine-display latency, memory/VRAM, queue size/drops and throughput separately.
- Exercise corrupt/missing files, GPU failure or CPU fallback, camera disconnect, engine crash and disk-full behavior with reproducible fault injection.
- Fix only observed bottlenecks; retain bounded queues and correctness before increasing FPS.

## Acceptance criteria

- [ ] No unbounded queue, repeated move recording or resource growth in the declared-duration run.
- [ ] All observed failures and recovery paths are documented.
- [ ] Published latency includes hardware, resolution, inference cadence and uncertainty/manual-intervention conditions.

## Verification

- [ ] Deterministic failure-path integration in CPU CI.
- [ ] Explicit hardware endurance/performance run outside CI.

## Demonstration / PR evidence

Attach the system trace, resource plots and failure/recovery checklist.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-407"></a>

## DC-407 - Prepare research report and reproducible project release

<!-- doublecheck:DC-407 -->
Turn the working software into a defensible submission.

**Milestone:** M4 | **Area:** research | **Suggested lane:** shared | **Priority:** P1 | **Size:** M

**Blocking dependencies:** DC-121, DC-208, DC-310, DC-406

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `docs/REPORT.md`
- `docs/REPRODUCIBILITY.md`
- `docs/releases/FINAL.md`

## Implementation

- Document architecture, hypotheses, datasets, leakage controls, selected model/geometry/fusion/tracking methods and actual experimental results.
- Answer only the research questions supported by completed experiments; clearly distinguish synthetic/real, single/multi-frame and raw/corrected metrics.
- Include setup/demo commands, environment/checkpoint/dataset manifests, asset licenses, limitations, negative results and team contribution record.
- Package a small demo dataset or retrieval instructions, versioned release artifacts and tested clean-install commands; keep bulk data/weights outside Git.

## Acceptance criteria

- [ ] Another contributor reproduces the small demos and reported evaluation from the documented artifacts.
- [ ] Every claimed improvement names its comparator, input budget and sample count.
- [ ] Missing optional experiments are disclosed rather than implied complete.

## Verification

- [ ] Independent clean-environment reproduction checklist.
- [ ] Audit of report tables against saved evaluation artifacts.

## Demonstration / PR evidence

Deliver the report, reproducibility checklist and release artifact manifest.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-408"></a>

## DC-408 - Sign off the analysis and playback milestone

<!-- doublecheck:DC-408 -->
Close the target product milestone with a clear acceptance record.

**Milestone:** M4 | **Area:** integration | **Suggested lane:** shared | **Priority:** P1 | **Size:** S

**Blocking dependencies:** DC-407

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `docs/demos/M4.md`
- `docs/releases/M4.md`

## Implementation

- Run a single scripted demonstration of physical/prerecorded recording, PGN export/import, playback and version-correct Stockfish analysis.
- Review remaining defects against all milestone gates and label any deferred work explicitly.
- Tag a reviewed release through the normal PR workflow and preserve earlier milestone entry points.

## Acceptance criteria

- [ ] M0-M4 demonstrations have documented successful runs or explicit reviewed limitations.
- [ ] Final release contains no required dependency on M5 stretch work.
- [ ] Project board reflects actual issue/PR completion rather than planned status.

## Verification

- [ ] Full acceptance checklist on the target machine.
- [ ] One teammate reproduces the prerecorded demo.

## Demonstration / PR evidence

Follow docs/demos/M4.md and capture the final acceptance record.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-501"></a>

## DC-501 - Experiment with automatic board localization and orientation

<!-- doublecheck:DC-501 -->
Replace manual geometry only when automatic estimates are trustworthy.

**Milestone:** M5 | **Area:** vision | **Suggested lane:** B | **Priority:** P2 | **Size:** M

**Blocking dependencies:** DC-115, DC-118, DC-203

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/vision/board_detector.py`
- `docs/experiments/board-detection.md`

## Implementation

- Compare a classical grid/corner approach with a learned corner detector if needed; use canonical synthetic corners and held-out real annotations.
- Predict outer playing-area corners and quality separately from semantic orientation; require user orientation confirmation when evidence is ambiguous.
- Evaluate corner error, grid reprojection, downstream square accuracy, failures under occlusion, and fallback rate; retain manual calibration.

## Acceptance criteria

- [ ] Automatic failures yield no geometry or a request for confirmation.
- [ ] Orientation ambiguity never silently rotates the game state.
- [ ] Results compare against the manual-geometry baseline on the same photos.

## Verification

- [ ] No-board, rotated, crowded, partial-board and wrong-grid fixtures.
- [ ] Held-out real corner and reconstruction evaluation.

## Demonstration / PR evidence

Show successful automatic detection and an explicit manual fallback.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-502"></a>

## DC-502 - Build a square-classifier CNN research baseline

<!-- doublecheck:DC-502 -->
Compare a simpler CNN against base-keypoint detection.

**Milestone:** M5 | **Area:** ml | **Suggested lane:** A | **Priority:** P2 | **Size:** M

**Blocking dependencies:** DC-108, DC-114, DC-118, DC-119

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/training/square_baseline.py`
- `docs/experiments/square-baseline.md`

## Implementation

- Warp/crop board regions with the same known geometry and train a compact 13-class square classifier using identical grouped splits.
- Document tall-piece perspective/occlusion effects, class imbalance, empty-class weighting and any context around square crops.
- Compare square and exact-board accuracy, coverage and latency under equivalent training/data budgets; keep baseline behind the same observation interface.

## Acceptance criteria

- [ ] No crop/view of a held-out position leaks into training.
- [ ] The baseline supports empty and unknown-quality handling.
- [ ] Comparison includes limitations from oblique piece overlap.

## Verification

- [ ] Crop/square-label alignment across orientations.
- [ ] Fixed synthetic/real test evaluation with the same geometry as the main detector.

## Demonstration / PR evidence

Attach a matched detector-versus-classifier metric table.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-503"></a>

## DC-503 - Fine-tune on a separate real-image training set

<!-- doublecheck:DC-503 -->
Measure synthetic-to-real improvement without reusing held-out photos.

**Milestone:** M5 | **Area:** ml | **Suggested lane:** A | **Priority:** P2 | **Size:** M

**Blocking dependencies:** DC-118, DC-121

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `configs/fine_tuning.toml`
- `docs/experiments/real-finetuning.md`

## Implementation

- Annotate an explicitly separate real training/development set using the same schema and class order.
- Fine-tune from the saved synthetic baseline with a declared small budget, reproducible data mixture and configuration.
- Select only on development data, then compare against the original baseline on the same untouched test set and report uncertainty.

## Acceptance criteria

- [ ] Real train/development/final-test grouping remains disjoint.
- [ ] Original baseline checkpoint and evaluation remain available.
- [ ] Improvement or regression is reported without retroactive threshold changes.

## Verification

- [ ] Dataset/schema/leakage audit and checkpoint compatibility.
- [ ] Matched final evaluation with per-class/viewpoint breakdown.

## Demonstration / PR evidence

Show baseline and fine-tuned predictions for the same held-out images.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-504"></a>

## DC-504 - Run controlled domain-randomization and fusion ablations

<!-- doublecheck:DC-504 -->
Isolate which techniques help under a realistic compute budget.

**Milestone:** M5 | **Area:** research | **Suggested lane:** shared | **Priority:** P2 | **Size:** M

**Blocking dependencies:** DC-110, DC-121, DC-208, DC-310

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `docs/experiments/ablations.md`
- `configs/experiments/`

## Implementation

- Predeclare comparisons for fixed/randomized rendering, base-point versus box-center mapping as an explicitly flawed control, frame-independent versus fused observations, and legal-move constraints.
- Hold source positions, splits, comparable training budgets and evaluation inputs constant; repeat seeds when affordable and report the repetition count.
- Use saved predictions for tracker/fusion comparisons where possible and publish negative results/compute costs.

## Acceptance criteria

- [ ] Each reported difference identifies the single changed factor or clearly disclosed confound.
- [ ] Final test data never chooses ablation settings.
- [ ] Box-center mapping remains a research control and cannot replace the production base-point path.

## Verification

- [ ] Config-diff and split-hash checks.
- [ ] Reproduce tables from saved run manifests.

## Demonstration / PR evidence

Produce an ablation table with confidence limits and compute budgets.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-505"></a>

## DC-505 - Add local phone-camera video input

<!-- doublecheck:DC-505 -->
Extend the frame-source interface without changing inference or game logic.

**Milestone:** M5 | **Area:** vision | **Suggested lane:** B | **Priority:** P2 | **Size:** M

**Blocking dependencies:** DC-201, DC-202, DC-406

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/vision/network_source.py`
- `docs/PHONE_CAMERA.md`

## Implementation

- Choose a local stream format after measuring latency; keep address/credentials in local config and document setup.
- Handle presentation timing, dropped/out-of-order frames, reconnect as a new session, image orientation and recalibration.
- Bound buffering and expose transport delay; do not require a cloud service.

## Acceptance criteria

- [ ] Existing frame-source contract tests pass unchanged.
- [ ] Reconnect cannot reuse stale calibration or duplicate evidence.
- [ ] Measured delay and supported phone/source configurations are documented.

## Verification

- [ ] Fake stream disconnect/order/buffer tests.
- [ ] One real phone-to-local-host demonstration.

## Demonstration / PR evidence

Record a stationary scan from a phone stream.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-506"></a>

## DC-506 - Support synchronized multiple camera sessions

<!-- doublecheck:DC-506 -->
Fuse distinct sources without mixing times or physical board states.

**Milestone:** M5 | **Area:** tracking | **Suggested lane:** B | **Priority:** P2 | **Size:** M

**Blocking dependencies:** DC-206, DC-305, DC-406

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/tracking/multicamera.py`
- `docs/experiments/multicamera.md`

## Implementation

- Calibrate/orient each camera separately and associate them explicitly with one board/game session.
- Define clock alignment/tolerance, source identity and correlated-evidence handling; invalidate stale observations around moves.
- Compare complementary views with the single-camera baseline under the same position sequences and report added latency/cost.

## Acceptance criteria

- [ ] A stale camera cannot restore a pre-move piece.
- [ ] Source-specific geometry is never applied to another image.
- [ ] Simultaneous-source benefit is measured separately from sequential camera motion.

## Verification

- [ ] Clock skew, delayed source, lost camera and conflicting orientation.
- [ ] Recorded two-camera evaluation.

## Demonstration / PR evidence

Resolve an occlusion using a second camera while preserving correct move state.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-507"></a>

## DC-507 - Prototype a board-relative AR analysis client

<!-- doublecheck:DC-507 -->
Explore the optional practice/analysis display without changing the core product.

**Milestone:** M5 | **Area:** ui | **Suggested lane:** C | **Priority:** P2 | **Size:** M

**Blocking dependencies:** DC-402, DC-406

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `docs/experiments/ar-prototype.md`
- `src/doublecheck/ui/ar/`

## Implementation

- First select actual available display/camera hardware and document a narrow prototype scope.
- Expose only versioned confirmed-state/analysis data over a local interface if needed; map overlay arrows through validated board geometry.
- Display stale/uncertain geometry clearly and restrict the demonstration to permitted practice/analysis use.

## Acceptance criteria

- [ ] The core application runs without the prototype or its dependencies.
- [ ] Overlay is hidden when geometry/state revisions do not match.
- [ ] Report actual hardware, latency, limits and whether the prototype was feasible.

## Verification

- [ ] Version mismatch and coordinate-overlay checks.
- [ ] Recorded or live prototype demonstration on selected hardware.

## Demonstration / PR evidence

Show one permitted practice-position overlay.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.


<a id="dc-508"></a>

## DC-508 - Benchmark exported inference and targeted optimization

<!-- doublecheck:DC-508 -->
Reduce measured inference cost without silently changing recognition.

**Milestone:** M5 | **Area:** ml | **Suggested lane:** A | **Priority:** P2 | **Size:** M

**Blocking dependencies:** DC-121, DC-406

Dependencies are merged prerequisites, not merely open PRs. This issue may be implemented before the milestone release if its own dependencies are ready.

## Files / modules

- `src/doublecheck/training/export_model.py`
- `docs/experiments/inference-export.md`

## Implementation

- Use the selected framework's supported export to a locally compatible runtime only after profiling identifies inference as a bottleneck.
- Record input/class/keypoint metadata, precision/runtime versions, artifact hash and any dynamic-shape constraints.
- Compare original versus exported predictions, keypoint coordinates, square/exact-board accuracy and end-to-end latency; retain original-model fallback.

## Acceptance criteria

- [ ] Coordinate/class semantics remain compatible with PieceDetector.
- [ ] Performance comparisons include warmup, preprocessing and postprocessing.
- [ ] Precision-related regressions and runtime requirements are documented.

## Verification

- [ ] Paired original/export outputs on fixed fixtures and real development images.
- [ ] Wrong shape/runtime and missing export artifact errors.

## Demonstration / PR evidence

Run the same image/video through both runtimes and compare results.

## Definition of done

- [ ] Acceptance criteria and relevant verification pass; commands/results are in the PR.
- [ ] Documentation/configuration and shared contracts reflect the implementation.
- [ ] Changes stay within this task; newly discovered independent work gets a linked issue.
- [ ] A teammate reviews the PR, required CI passes, and the PR merges into main.

An experiment PR contains its scripts/configuration, small manifests and results; bulk images and checkpoints stay outside Git.

See `docs/CONTRACTS.md` for shared conventions and `CONTRIBUTING.md` for the PR workflow. Listed future paths are implementation targets, not existing files.
