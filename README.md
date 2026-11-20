# DoubleCheck

DoubleCheck is our CSCI 441/541 project at St. Cloud State University. It uses OpenCV to find the chessboard and TensorFlow/Keras CNNs trained from scratch to identify pieces. The position command prints named squares and FEN piece placement.

We are studying how accurately the models identify and locate the 12 piece classes on synthetic images and physical boards, and how model size affects accuracy and prediction speed. See our [approach comparison](docs/research.md) and the [GitHub Project](https://github.com/users/Dazzlepuff/projects/2).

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

## Reproduce the crop comparison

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

Both models trained on the same 600 boards for three epochs. Confidence cutoffs came from validation. The held-out comparison uses labeled corners and square labels derived from boxes. Exact placement requires all 64 derived labels and all 64 predictions to agree. Timings include preprocessing and model inference on the local machine. End-to-end testing on independently labeled physical-board photos is tracked in [#29](https://github.com/Dazzlepuff/DoubleCheck/issues/29).

`compare_positions.py` without `--warp-model` compares the box detector with a selected square model. Use `uv run --locked python -m doublecheck.evaluate` for box-level mAP, precision, and recall.

## Development

```powershell
uv sync --locked --extra dev
uv run --locked pytest
```

CI runs on Windows and Linux using small local fixtures. Commit both `pyproject.toml` and `uv.lock` when changing dependencies.

## Team

Jay Bhatia, Ashley Bui, Owen Chilson, David Devney, and Sahar Atie.
