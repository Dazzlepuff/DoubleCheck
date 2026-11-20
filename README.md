# CSCI 441/541 - Chess Piece Detection Using CNN

## Project Overview

DoubleCheck is our group project for the CSCI 441/541 Artificial Intelligence and Neural Networks course at St. Cloud State University.

The goal of our project is to design, build, and train a Convolutional Neural Network (CNN) from scratch using TensorFlow/Keras. We will combine piece recognition with chessboard detection and square mapping to reconstruct a digital board from an image.

We will use an existing Kaggle dataset containing approximately 10,000 computer-generated chess images. Our team will use the provided images and annotations rather than generate a new training dataset.

## Research Focus

**Domain:** Chess and Computer Vision

**Research Focus:** Object Detection

Our objective is to identify each piece's type, color, and board square. We trained a bounding-box detector first because its targets match the dataset's annotations. We also trained a cropped-square CNN and compare the two methods on the same boards. See [our approach comparison](docs/research.md) for the trade-offs and label checks.

Our research questions are:

1. How accurately can a CNN identify and locate the twelve piece classes in synthetic test images and photos of physical chessboards?
2. How does CNN model size affect detection accuracy and prediction speed when models are trained and tested on the same data?

## Dataset

**Dataset:** Chess Pieces and Board Detection (10k images)

**Source:** [Kaggle Dataset](https://www.kaggle.com/datasets/taroshg/chess-pieces-and-board-detection)

The dataset contains 10,000 synthetic chess images generated using Blender at 1000 x 1000 resolution. A SQLite database stores piece type and color labels, bounding boxes, and four labeled board-corner coordinates for each image.

We will divide the data into training, validation, and test sets, keeping related or nearly identical images in the same set to reduce data leakage. A small set of separately labeled real-board photos will be used only for testing.

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) once.
On Windows PowerShell:

```powershell
winget install --id astral-sh.uv --exact
```

Open a new terminal after installing uv. On macOS or Linux, use the installer
in the linked uv documentation. Clone this repository, open its root directory,
and run:

```powershell
uv run --locked doublecheck-setup
```

uv finds or downloads Python 3.11, creates `.venv/`, and installs this project
with the exact dependencies in `uv.lock`. The setup command runs a small
TensorFlow/Keras computation, checks OpenCV and Pillow, downloads **dataset
version 1**, and validates its SQLite annotations and 10,000 image filenames.
It also verifies that one PNG can be decoded. Existing validated data is reused
on subsequent runs. You do not need to activate the environment.

**Storage:** Kaggle lists about 16 GB of dataset files. Allow at least 35 GB free
for the archive, extracted files, and Python packages. The first setup can take
a while. A temporary cache beside the dataset preserves interrupted downloads.
Setup retries connection failures three times; if it still fails, rerun the
same command to resume. After extraction and validation, files are moved into
place without making a second copy, and KaggleHub removes the archive.
Images and annotations go into the ignored
`data/chess-pieces-and-board-detection/` folder. SQLite is included with Python;
there is no database server to install.

To install and verify just the Python environment, postponing the dataset:

```powershell
uv run --locked doublecheck-setup --skip-data
```

Other setup options:

```powershell
# Verify an existing dataset without network access to Kaggle.
uv run --locked doublecheck-setup --check-only
# Use another disk for the dataset (pass that location to the viewers too).
uv run --locked doublecheck-setup --data-dir D:/datasets/chess
# Restart a corrupt temporary download (discards its download progress).
uv run --locked doublecheck-setup --force-download
```

`--check-only` avoids Kaggle downloads; uv still needs cached packages or network
access if the environment has not been installed. Setup exits with a nonzero
status if a dependency, download, or validation check fails. If an existing
dataset fails validation, move that folder aside and rerun setup (or choose a
new `--data-dir`). Setup does not overwrite an existing dataset. It checks database
integrity, required columns, image IDs, and four corner labels per image. It does
not replace the dataset/license review or training-data preparation in #23/#24.

### Kaggle access

This public dataset normally downloads without credentials. If Kaggle requires
authentication or consent, sign in on the
[dataset page](https://www.kaggle.com/datasets/taroshg/chess-pieces-and-board-detection),
complete any required access steps, then run:

```powershell
uv run --locked python -c "import kagglehub; kagglehub.login()"
```

Retry setup afterward. See [KaggleHub authentication](https://github.com/Kaggle/kagglehub#authenticate)
for token options. Keep credentials out of this repository.

### Development and checks

```powershell
uv sync --locked --extra dev
uv run --locked pytest
```

GitHub Actions runs the environment smoke check, tests with tiny local
fixtures, and viewer CLI checks on Windows and Linux for pull requests and
pushes to `main`. CI does not download the 16 GB dataset or need Kaggle secrets.

When adding dependencies, use `uv add package-name` and commit both
`pyproject.toml` and `uv.lock`. Use `uv lock --upgrade` for intentional upgrades
and rerun the checks. Python 3.11 is the shared version; the package supports
Python 3.11–3.12. Windows/Linux are checked in CI; macOS is not currently checked.

The standard installation runs TensorFlow on CPU without CUDA configuration.
For NVIDIA GPU training, follow the
[TensorFlow installation guide](https://www.tensorflow.org/install/pip) in a
separate environment. Modern TensorFlow GPU support on Windows requires WSL2.

## View Dataset Annotations

Show the annotations for image `0.png`, which has image ID `0`:

```powershell
uv run --locked python scripts/view_annotations.py data/chess-pieces-and-board-detection/dataset.db data/chess-pieces-and-board-detection/data/0.png 0
```

Piece boxes are green and board corners are cyan. The script converts the
dataset's normalized coordinates into image pixels.

## Train and Test the Models

After setup, you can check the loader and make two annotation previews:

```powershell
uv run --locked python -m doublecheck.data --preview-dir data/training-preview
```

### Box detector

```powershell
uv run --locked python -m doublecheck.train
uv run --locked python -m doublecheck.train --init-model models/chess-detector.keras --output models/chess-detector-finetuned.keras --epochs 3 --limit 800
uv run --locked python -m doublecheck.evaluate --model models/chess-detector-finetuned.keras --best-class-only --preview-dir data/detection-preview
```

On Windows with the environment already installed, replace `uv run --locked python`
with `.\.venv\Scripts\python.exe` if `uv` isn't on your PATH.

The detector trains from scratch on 320×320 RGB images with normalized boxes
and 12 piece classes. Fine-tuning emphasizes false detections on background.
Evaluation reports mAP50, precision, and recall. Use `--validation` to pick a
confidence cutoff before running the held-out evaluation.

### Cropped squares

```powershell
uv run --locked python -m doublecheck.train_squares --limit 1000 --epochs 5
uv run --locked python -m doublecheck.train_squares --init-model models/chess-squares.keras --output models/chess-squares-expanded.keras --limit 2500 --epochs 2
```

The classifier predicts one of 12 pieces or empty. Training derives square
labels from annotated boxes and board corners and masks ambiguous assignments.
Both methods use seed 42 and an 8,000 / 1,000 / 1,000 train, validation, and test
split. The split keeps blocks of 100 consecutive image IDs together. A
near-duplicate audit is still open in #23. Checkpoints are saved under `models/`,
which Git ignores along with the dataset and previews in `data/`.

## Read a Chess Position

```powershell
uv run --locked python scripts/read_position.py data/chess-pieces-and-board-detection/data/254.png --a1 217 400
```

`--a1 X Y` gives the approximate pixel coordinates of the outer corner of `a1`
in the original unmirrored photo. OpenCV estimates the grid, and the supplied
corner sets its orientation. The command prints named squares and FEN piece
placement. Move history and the other FEN fields require more game information.
Use `--method boxes` to compare the fine-tuned box detector.

```powershell
uv run --locked python scripts/compare_positions.py
```

| Held-out result | Fine-tuned boxes | Cropped squares |
| --- | ---: | ---: |
| Square accuracy | 80.4% | 82.1% |
| Exact placement | 11 / 934 | 9 / 934 |

The comparison uses labeled corners and derived square labels. Exact placement
counts boards with all 64 derived labels available. Accuracy on independently
labeled real photos remains open in #29.

## Detect and Straighten the Board

```powershell
uv run --locked python scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/edges-0.png
uv run --locked python scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/lines-0.png --lines
uv run --locked python scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/board-0.png --board
uv run --locked python scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/grid-0.png --grid
uv run --locked python scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/warp-0.png --warp
uv run --locked python scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/warp-lines-0.png --warp --lines
uv run --locked python scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/warp-grid-0.png --warp --grid
```

The script saves an edge map by default. `--lines` draws all straight-line
candidates in red, including background lines. `--board` keeps the lines that
fit the checker pattern, marks the four estimated corners in yellow, and prints
their pixel coordinates in order around the board.

`--grid` projects all 64 squares onto the original image. The tint shows the
inferred tile color based on the brightness of the two alternating groups.
`--warp` saves a 640×640 image. The 8×8 playing area stays centered at 64 pixels
per square, with one square of margin from the original photo on each side to
show pieces that extend past the board in the image. Areas outside the photo
appear black. The orientation follows the detected corner order. Assigning
chess coordinates such as `a1` is a later step.

Combine `--warp` with one overlay. `--warp --lines` draws the red segments that
fit the board. `--warp --grid` draws all 64 squares with tile shading.
`--warp --board` shows the filtered segments and estimated corners. Printed
corner coordinates still refer to the original image.

When there is too little evidence for a grid, the script reports an error.
See the [debug notes](docs/debug/board-corners/README.md) for two examples and
their fixes.

## Tools and Technologies

- Python and a local development environment
- TensorFlow / Keras for a CNN built from scratch
- OpenCV for board detection and perspective correction
- NumPy for image and coordinate processing
- Kaggle
- GitHub

## Project Steps

1. [Research piece detection approaches](https://github.com/Dazzlepuff/DoubleCheck/issues/20) and choose an approach that fits a CNN built from scratch.
2. [Define the pipeline and data formats](https://github.com/Dazzlepuff/DoubleCheck/issues/21), including piece labels, coordinates, and module inputs and outputs.
3. [Set up the Python environment](https://github.com/Dazzlepuff/DoubleCheck/issues/22) with TensorFlow/Keras, OpenCV, and NumPy.
4. [Inspect the chosen dataset](https://github.com/Dazzlepuff/DoubleCheck/issues/23), verify its labels and license, and document how to obtain it.
5. [Implement data loading and preprocessing](https://github.com/Dazzlepuff/DoubleCheck/issues/24) and create training, validation, and test sets.
6. [Detect and align the board](https://github.com/Dazzlepuff/DoubleCheck/issues/25) using its corners and an OpenCV perspective transform.
7. [Build and train the CNN](https://github.com/Dazzlepuff/DoubleCheck/issues/26), then save and reload the trained model.
8. [Map predictions to squares](https://github.com/Dazzlepuff/DoubleCheck/issues/27) from a1 to h8.
9. [Export FEN piece-placement notation](https://github.com/Dazzlepuff/DoubleCheck/issues/28) from the reconstructed board.
10. [Evaluate unseen images](https://github.com/Dazzlepuff/DoubleCheck/issues/29) and compare accuracy and prediction speed across CNN sizes.
11. [Integrate the image-to-board pipeline](https://github.com/Dazzlepuff/DoubleCheck/issues/30) into a working demonstration.

## Expected Results

Our system should take a chessboard image, identify the pieces and their squares, and output a digital board with FEN piece-placement notation. Piece placement alone does not establish whose turn it is or the other game-state fields in a full FEN string.

We will measure piece identification accuracy, square accuracy, exact piece placement, and prediction time. For the box detector, we also report detection precision, recall, and mean average precision (mAP). We will compare CNN sizes using the same data splits, image size, training schedule, and evaluation hardware.

## Project Status

**In Progress - Board detection and both recognition prototypes are implemented.**

## Team

- Jay Bhatia
- Ashley Bui
- Owen Chilson
- David Devney
- Sahar Atie

St. Cloud State University

CSCI 441/541 - Artificial Intelligence and Neural Networks
