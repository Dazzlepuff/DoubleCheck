# CSCI 441/541 - Chess Piece Detection Using CNN

## Project Overview

DoubleCheck is our group project for the CSCI 441/541 Artificial Intelligence and Neural Networks course at St. Cloud State University.

The goal of our project is to design, build, and train a Convolutional Neural Network (CNN) from scratch using TensorFlow/Keras. We will combine piece recognition with chessboard detection and square mapping to reconstruct a digital board from an image.

We will use an existing Kaggle dataset containing approximately 10,000 computer-generated chess images. Our team will use the provided images and annotations rather than generate a new training dataset.

## Research Focus

**Domain:** Chess and Computer Vision

**Research Focus:** Object Detection

Our objective is to identify each piece's type, color, and board square. Our research recommends starting with a bounding-box detector because its training targets match the dataset's documented labels. Our team will define the CNN architecture and train it from scratch in TensorFlow/Keras. See [our approach comparison](docs/research.md) for the recommendation and the remaining label checks needed for reliable square mapping.

Our research questions are:

1. How accurately can a CNN identify and locate the twelve piece classes in synthetic test images and photos of physical chessboards?
2. How does CNN model size affect detection accuracy and prediction speed when models are trained and tested on the same data?

## Dataset

**Dataset:** Chess Pieces and Board Detection (10k images)

**Source:** [Kaggle Dataset](https://www.kaggle.com/datasets/taroshg/chess-pieces-and-board-detection)

The dataset contains 10,000 synthetic chess images generated using Blender at 1000 x 1000 resolution. A SQLite database stores piece type and color labels, bounding boxes, and four labeled board-corner coordinates for each image.

We will divide the data into training, validation, and test sets, keeping related or nearly identical images in the same set to reduce data leakage. A small set of separately labeled real-board photos will be used only for testing.

## View Dataset Annotations

Download the dataset into the ignored `data/` folder:

```powershell
py -m pip install kagglehub "Pillow>=10.1"
py -c "import kagglehub; print(kagglehub.dataset_download('taroshg/chess-pieces-and-board-detection', output_dir='data/chess-pieces-and-board-detection'))"
```

Show the annotations for image `0.png`, which has image ID `0`:

```powershell
py scripts/view_annotations.py data/chess-pieces-and-board-detection/dataset.db data/chess-pieces-and-board-detection/data/0.png 0
```

Piece boxes are green and board corners are cyan. The script converts the
dataset's normalized coordinates into image pixels.

## Detect and Straighten the Board

```powershell
py -m pip install opencv-python
py scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/edges-0.png
py scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/lines-0.png --lines
py scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/board-0.png --board
py scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/grid-0.png --grid
py scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/warp-0.png --warp
py scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/warp-lines-0.png --warp --lines
py scripts/view_edges.py data/chess-pieces-and-board-detection/data/0.png data/warp-grid-0.png --warp --grid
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

We will measure piece identification accuracy, correct-square accuracy, and prediction time, with results for each piece class. If we choose a bounding-box detector, we will also report detection precision, recall, and mean Average Precision (mAP). We will compare CNN sizes using the same data splits, image size, training schedule, and evaluation hardware.

## Project Status

**In Progress - Board detection and alignment are implemented.**

## Team

- Jay Bhatia
- Ashley Bui
- Owen Chilson
- David Devney
- Sahar Atie

St. Cloud State University

CSCI 441/541 - Artificial Intelligence and Neural Networks
