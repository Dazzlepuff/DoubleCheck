# Implementation contracts

These are proposed defaults for the issues in [BACKLOG.md](BACKLOG.md). Implement
them in DC-002 through DC-004 before downstream code. They are design decisions,
not evidence that a model or method will meet an accuracy target. Revise them
through a small contract PR with affected tests and issue updates.

## Keep the application small

Use one Python package and direct function calls. Start with dataclasses,
`typing.Protocol`, JSON files, and a single process. Add folders when their first
module is implemented. Do not introduce a database, message broker, web API,
distributed service, custom neural architecture, or generic plugin framework.

Suggested module ownership:

| Path under `src/doublecheck/` | Responsibility |
| --- | --- |
| `contracts.py`, `protocols.py` | Shared values and boundaries; coordinate changes across contributors |
| `config.py`, `cli.py` | Validated configuration and reproducible entry points |
| `synthetic/` | Positions, Blender scenes, rendering, annotations, dataset export |
| `training/` | Training, evaluation, experiment artifacts |
| `vision/` | Frames, calibration, piece inference, square mapping, reconstruction |
| `tracking/` | Evidence fusion, movement, successor scoring, transition state machine |
| `game/` | Authoritative state, PGN, playback, persistence, engine |
| `ui/` | Thin local UI calling the application services |
| `tests/` | Unit and integration tests with small committed fixtures |

Use `game/` to keep the third-party `chess` import visually distinct. No module
should import Blender, torch, Ultralytics, OpenCV, or the UI merely to load shared
models or run the chess backend. Add optional dependency groups as needed.

## Coordinates and identities

- Images supplied to the detector are upright RGB arrays, shape `(height, width,
  3)`, uint8. OpenCV BGR conversion happens at input. Calibration and detections
  refer to this same image, after any explicit lens correction.
- Image points use pixels: x right, y down. Boxes are floating point `xyxy`,
  half-open, clamped to `[0,width] x [0,height]`. Reject NaN, infinity, inverted
  boxes, and inconsistent sizes.
- Board coordinates are square units: x in `[0,8)`, y in `[0,8)`, origin at the
  outer a8 corner, x toward h8, y toward a1. An optional 800px preview is display
  scaling only. `file=floor(x)`, `rank=8-floor(y)`. Do not clamp off-board points
  into edge squares; mark uncertain points near square boundaries.
- Corners always mean the outer playing area, excluding its frame, ordered
  `(a8,h8,h1,a1)`. These are semantic identities, not image top-left order.
  Orientation is selected by the user first; corners alone do not identify a1.
- A homography maps the image plane to the board plane. Its inverse maps board
  points to the image. Geometry is valid only for its frame, image dimensions,
  calibration revision, and camera session. Never reuse it after unverified
  camera motion or resize/crop changes.
- Blender uses square units, z up, board surface z=0, a1 center `(0.5,0.5,0)`,
  h8 center `(7.5,7.5,0)`. Thus board y is `8-world_y`. Each piece's origin is
  its board-contact center, including any within-square placement offset.
- The target keypoint is the projection of that contact center onto the image.
  Bounding-box centers and elevated piece centers are unsuitable substitutes.
- Stable class order: `P,N,B,R,Q,K,p,n,b,r,q,k`; append empty as index 12 only
  for square distributions. Uppercase is white. Dataset metadata stores this
  order and a schema version. Unknown is not class 13.
- Square indices follow python-chess: a1=0, b1=1, ..., h8=63. Preview row order
  is separate. Test a1/h8 conversions explicitly.
- IDs: session UUID, monotonically increasing frame number within a session,
  stable dataset position/group ID, image ID, game UUID, event UUID. A frame
  identity is `(session_id,frame_id)`; restarting a camera starts a new session.
- Use monotonic capture timestamps in seconds for elapsed-time logic. Store
  timezone-aware UTC timestamps separately for logs. Video-file capture time
  comes from source presentation time; processing speed must not change it.

## Data models

Use frozen dataclasses where practical; copy mutable arrays at ownership
boundaries. Validate at constructors or explicit load boundaries. Serialize
plain data, never pickle untrusted inputs. Start with these fields:

| Model | Required contents |
| --- | --- |
| `CameraFrame` | Session/frame IDs, capture time, image, dimensions, source identifier |
| `BoardGeometry` | Semantic corners, image-to-board H, image size, frame identity, calibration revision, quality, orientation confirmation |
| `BaseKeypoint` | Pixel x/y, localization confidence if available, visibility state |
| `PieceDetection` | Detection ID, class, class score, xyxy box, base keypoint, frame identity; optional full class scores only if genuinely available |
| `SquareObservation` | Square index, 13-value distribution or `None`, visibility/coverage, quality, uncertainty reasons; `None` means unknown |
| `BoardObservation` | All 64 square records, frame identity/time, geometry revision, quality, provenance/model ID |
| `ConfirmedGameState` | Game ID, monotonically increasing revision, complete six-field FEN, initial FEN, UCI history, result |
| `MoveCandidate` | Optional UCI move (`None` is no-move), resulting FEN, score, supported/contradicting squares, evidence window, score margin |
| `ConfirmedMoveEvent` | Event/game IDs, previous/new revision, UCI, SAN, before/after FEN, affected squares, supporting frame identities/time |
| `EngineResult` | Request/game ID, state revision, FEN, white-perspective centipawns or signed mate distance, UCI PV, analysis limits |

Every distribution has 13 finite, nonnegative entries summing to one within a
documented tolerance. A detector confidence is not automatically a calibrated
class probability. Record whether probabilities are calibrated; use a tested,
documented conversion if only top-class scores are available.

Missing detections do not establish emptiness. Produce an empty observation
only where the visibility/coverage policy supports negative evidence. Initially
allow user-supplied occlusion masks and manual review. Dense/obscured squares,
off-board points, missing geometry, and conflicting detections remain unknown.

A full 64-square piece placement is not a full chess state. Return a partial
placement with explicit unknown squares. Export a piece-placement FEN only
after every square is resolved. Require side to move, castling, en passant, and
move counters before initializing a confirmed game from a scan. Do not invent
history or derive castling rights from piece locations alone.

## Module boundaries

Freeze concrete signatures in DC-004 using the types above. Suggested minimal
operations are:

| Boundary | Operations and behavior |
| --- | --- |
| Frame source | Iterate `CameraFrame`; explicit close/context manager; EOF distinct from capture failure |
| Board detector | `detect(frame) -> BoardGeometry or None`; a manual provider may use a persisted calibration after validity checks |
| Piece detector | `detect(frame) -> sequence[PieceDetection]`; returns original-image coordinates |
| Square mapper | `map(detections, geometry) -> assignments + rejected/uncertain detections`; pure geometry |
| Reconstruction | `observe(frame, geometry, detections, coverage) -> BoardObservation`; no chess mutation |
| Observation provider | Iterate `BoardObservation`; mock, recorded, and live sources share this interface |
| Fusion | `update(observation)` and `invalidate(squares, revision)`; rejects duplicate evidence |
| Move validator | `rank(snapshot, fused_observation) -> candidates`; includes no-move, never mutates the snapshot |
| Tracker | Consume observations plus immutable confirmed state; return proposed transition/status; never pushes directly to the board |
| Game manager | Validate/apply UCI against an expected revision; return one event; expose immutable snapshots |
| Recorder | Persist validated events once by event ID; export/import PGN and reconstruct positions |
| Engine | Analyze a snapshot within configured limits; result includes snapshot identity; explicit shutdown |

Use a single application coordinator to connect these calls. Avoid a general
event bus. The game manager alone mutates chess state. Derive SAN before pushing
a move. Never assume `Board.push()` itself validates legality. Revision checks
make stale tracker or UI proposals fail without mutation.

## Dataset and learning decisions

- Keep canonical per-image JSON annotations plus a manifest; derive YOLO labels
  from them. Include schema version, FEN, grouping IDs, seed, config hash, class
  map, object/square IDs, image size, corners, boxes, contact points, camera,
  renderer/device information, truncation, and visibility measures.
- Preserve amodal projected bounds separately from visible clipped bounds.
  Piece visibility and base visibility differ. Use object-ID masks/ray tests
  with a documented treatment of self-occlusion. Keep full hidden objects in
  canonical truth even when excluded from detector training.
- Pilot a compact pose detector with 12 classes and one shared base keypoint.
  Proposed export is `kpt_shape: [1,3]`, `flip_idx: [0]`; each label row has
  eight values: class, normalized box cx/cy/w/h, keypoint x/y/visibility.
  Map visible/occluded/unlabeled to the selected library's documented flags and
  test whether occluded targets are actually supervised in that pinned version.
- The pose head must support the custom keypoint count. Load only compatible
  pretrained weights; do not retain a human 17-keypoint head by accident.
- Group splits by source game/sequence, canonical piece placement, and all its
  views. Use connected grouping when these overlap. Freeze the split manifest
  before augmentation. Real capture sessions/positions also stay within one
  split; final test photos never select hyperparameters.
- Use a small overfit run and label audit before scaling rendering or training.
  The proposed 50k-100k images and 24h windows are budgets to benchmark, not
  promised throughput. Do not automatically launch long jobs from CI or imports.
- Start with CUDA/mixed precision where supported, deterministic seeds, saved
  configuration and RNG state, resumable checkpoints, and a CPU smoke path.
  Record actual versions and the limits of GPU reproducibility.
- Use a weighted, bounded evidence window first. Account for repeated frames,
  observation age, occlusion, geometry quality, and viewpoint correlation.
  Unknown observations add no empty evidence. Reset affected squares after a
  confirmed move; do not fuse different board states into one stationary estimate.

## Tracking and persistence

Use `STABLE -> MOVEMENT_DETECTED -> VERIFYING -> COMMIT_MOVE -> STABLE`, with
`RECOVERY` on ambiguity. Allow a return to STABLE after verification concludes
no move happened. Thresholds, minimum independent evidence, timeout, and score
margin are configuration selected on validation data, not invented guarantees.

Rank every legal successor and no-move against observable squares only. Require
support at the move's affected squares so unchanged pieces cannot dominate the
decision. Unknown critical squares prevent commitment. Castling, en passant,
capture, and promotion all use board differences to identify affected squares.
Hand activity and camera motion alone never create a move.

At a commit: validate expected revision, validate legality, construct event,
durably append the event before acknowledging success, apply the validated
transition, invalidate affected evidence, then notify recorder/UI/engine. A
single coordinator owns this sequence. Retry the same event ID without duplicate
PGN entries. Recovery replays a valid log prefix; truncated writes are surfaced
explicitly. Takebacks/corrections advance the revision and are distinct log
records, not fake forward chess moves. PGN is a derived human-readable artifact.

## Verification and external references

Test pure contracts, geometry, chess, and replay on CPU without assets. Separate
Blender, GPU, camera, Stockfish, and long benchmarks into explicitly invoked
integration jobs. Every milestone has a small reproducible demo, measured
results, and written limitations. Avoid adding an accuracy requirement after
looking at the test set.

The project-specific choices above are proposals informed by these primary
references, checked when this backlog was prepared:

- [Ultralytics pose label format](https://docs.ultralytics.com/datasets/pose/)
  specifies normalized boxes, keypoints, and the dataset keypoint schema.
- [Ultralytics label-format guidance](https://github.com/ultralytics/skills/blob/main/skills/yolo-datasets/label-formats.md)
  describes visibility flags and leakage pitfalls.
- [OpenCV homography tutorial](https://docs.opencv.org/4.x/d9/dab/tutorial_homography.html)
  explains planar perspective mapping.
- [Blender scene API](https://docs.blender.org/api/current/bpy.types.Scene.html)
  documents ray casting for evaluated geometry.
- [python-chess PGN](https://python-chess.readthedocs.io/en/stable/pgn.html)
  documents mainline replay and parser errors; inspect errors instead of silently
  accepting a partial import.
- [python-chess engine API](https://python-chess.readthedocs.io/en/stable/engine.html)
  documents asynchronous UCI communication and blocking synchronous calls.
