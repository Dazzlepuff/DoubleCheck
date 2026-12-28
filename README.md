# DoubleCheck

How well does a model trained on rendered chessboards recognize a real chess set? We built DoubleCheck to study that transfer and to understand where a more diverse training set could help. We trained two neural network designs on synthetic images and tested them on both held-out renders and smartphone photos from [ChessReD](https://doi.org/10.4121/99b5c721-280b-450b-b058-b2900b69a90f.v2).

DoubleCheck reads a chessboard image and outputs the piece on each square and the piece-placement field of a FEN string. OpenCV locates the board, and TensorFlow/Keras models classify the squares. The command takes the orientation of a1 as input.

## What the model got right

A single wrong square makes the entire reconstructed position incorrect. We measured both per-square accuracy and the number of boards with all 64 squares correct.

| Final model and evaluation conditions | Square accuracy | Exact boards |
| --- | ---: | ---: |
| Combined CNN · synthetic images with labeled corners | 97.93% | 433 / 934 (46.36%) |
| Split CNN · synthetic images with labeled corners | 97.78% | 425 / 934 |
| Combined CNN · physical photos with automatic corners | 56.50% | 0 / 306 |
| Split CNN · physical photos with automatic corners | 55.36% | 0 / 306 |

We trained on 8,000 rendered boards, reserved 1,000 for validation and tested on another 1,000. Of those test boards, 934 had labels for every square and qualified for exact-board scoring. Neither model trained on ChessReD photos. For the 306-photo test, we supplied the orientation of a1 and let OpenCV estimate the grid.

## What transferred to real photos?

Both models classified nearly 98% of scored squares on renders. On physical boards, the combined model correctly placed 1,162 of 6,294 pieces (18.46% recall). The split model placed 1,320 (20.97% recall). Predicting every square as empty would score 67.86% square accuracy on those photos while missing every piece. That makes piece recall and exact boards especially useful for interpreting the photo results.

Changing the model architecture alone left a large gap between renders and photos. That gap points to a need for more varied training and evaluation data, including different chess sets, lighting, camera angles and partially obscured pieces. The photo test also used automatic corner detection where the synthetic test supplied corners. A grid error can shift several crops at once, so we cannot attribute the entire gap to training data.

**Next experiment.** Compare a model trained on renders alone with one trained on renders and varied physical sets. Hold out entire chess sets for testing. Score the same photos with labeled and automatically detected corners to separate recognition errors from grid errors.

The commands in the [crop comparison](#reproduce-the-pilot-crop-comparison) reproduce an earlier pilot. The final benchmark used separate runs.

[Inspect corner detection](docs/debug/board-corners/README.md) · [Read the prediction code](src/doublecheck/position.py) · [Compare approaches](docs/research.md)

## Setup

Install uv and run setup from the repository root. On Windows, install uv with `winget install --id astral-sh.uv --exact` or follow the [uv installation guide](https://docs.astral.sh/uv/getting-started/installation/).

```powershell
uv run --locked doublecheck-setup
```

This creates the Python 3.11 environment from `uv.lock` and downloads version 1 of the [Kaggle chess dataset](https://www.kaggle.com/datasets/taroshg/chess-pieces-and-board-detection) into `data/chess-pieces-and-board-detection/`. The dataset contains 10,000 rendered images and SQLite annotations for piece boxes and board corners. Allow about 35 GB of free space for the first download and extraction. Setup reuses an existing validated dataset.

- `--skip-data` checks the Python environment. `--check-only` verifies the existing dataset without a Kaggle download.
- `--data-dir` selects another dataset directory. Pass the same path to training and evaluation.
- Re-run setup to retry an interrupted download. `--force-download` restarts the temporary download cache. If Kaggle asks you to authenticate, follow its [KaggleHub authentication guide](https://github.com/Kaggle/kagglehub#authenticate).

With the environment already set up on Windows, you can replace `uv run --locked python` in the examples with `.\.venv\Scripts\python.exe`.

## Inspect a board or square

```powershell
$board = 'data/chess-pieces-and-board-detection/data/4248.png'
uv run --locked python scripts/view_edges.py $board data/board-4248.png --board
uv run --locked python scripts/read_position.py $board --a1 563 383 --crop-mode photo64 --crop b2
```

`--a1 X Y` is the approximate outer corner of `a1` in the original unmirrored photo. The crop command saves `data/crop-photo64-b2.png` without a model. Its right panel shows the target-square mask. Use `warp64` to preview the same square from the warped board.

`view_edges.py` also supports `--lines`, `--grid`, and `--warp` with a one-square margin. The [board debug examples](docs/debug/board-corners/README.md) show how the corner detector handles two tricky photos. For raw boxes and corners, use `scripts/view_annotations.py DATABASE IMAGE ID`.

## Train and read a position

```powershell
uv run --locked python -m doublecheck.train_squares --crop-mode photo64 --epochs 22 --output models/photo64-full-22.keras
uv run --locked python scripts/read_position.py data/chess-pieces-and-board-detection/data/4248.png --a1 563 383 --crop-mode photo64 --model models/photo64-full-22.keras
```

`photo64` crops from the original image, adds room above foreshortened squares, and pads the crop without stretching. The target-square mask is a fourth input channel. `warp64` uses the same CNN input from the straightened board. Both predict one of 12 pieces or empty. The legacy 32×32 mode remains the command default for existing checkpoints. Use a checkpoint trained with the same crop mode.

Training uses seed 42 and splits the 10,000 boards into 8,000 training, 1,000 validation, and 1,000 test images in blocks of 100 consecutive IDs. The near-duplicate audit remains open in [#23](https://github.com/Dazzlepuff/DoubleCheck/issues/23). The trainer saves the best checkpoint by validation loss. Images, previews, and model files stay local under the ignored `data/` and `models/` directories.

For the box detector, run `uv run --locked python -m doublecheck.train`. Use `--init-model models/chess-detector.keras --output models/chess-detector-finetuned.keras --epochs 3 --limit 800` to fine-tune, then use `--method boxes` with `read_position.py`. The command gives piece placement from a single photo. Move history and the other FEN fields require game information.

## Reproduce the pilot crop comparison

```powershell
uv run --locked python -m doublecheck.train_squares --crop-mode warp64 --epochs 3 --limit 600 --output models/crop64-pilot/warp64.keras
uv run --locked python -m doublecheck.train_squares --crop-mode photo64 --epochs 3 --limit 600 --output models/crop64-pilot/photo64.keras
$comparison = @('scripts/compare_positions.py', '--warp-model', 'models/crop64-pilot/warp64.keras', '--square-model', 'models/crop64-pilot/photo64.keras')
uv run --locked python @comparison --validation
uv run --locked python @comparison --warp-threshold 0.20 --square-threshold 0.30
```

| Held-out result | Warped crops | Adaptive photo crops |
| --- | ---: | ---: |
| Square accuracy | 79.49% | 86.32% |
| Occupied-piece recall | 31.14% | 55.10% |
| Exact placement | 2 / 934 | 12 / 934 |
| Crop and inference time per board | 10 ms | 22 ms |

Both models trained on the same 600 boards for three epochs. Confidence cutoffs came from validation. The held-out comparison uses labeled corners and square labels derived from boxes. Exact placement requires all 64 derived labels and all 64 predictions to agree. Timings include preprocessing and model inference on the local machine. See the final results above for the separate physical-photo evaluation.

`compare_positions.py` without `--warp-model` compares the box detector with a selected square model. Use `uv run --locked python -m doublecheck.evaluate` for box-level mAP, precision, and recall.

## Development

```powershell
uv sync --locked --extra dev
uv run --locked pytest
```

CI runs on Windows and Linux using small local fixtures. Commit both `pyproject.toml` and `uv.lock` when changing dependencies.

## Team and evaluation

Jay Bhatia, Ashley Bui, Owen Chilson, David Devney and Sahar Atie developed DoubleCheck at St. Cloud State University. The final benchmark figures come from the team’s project report.
