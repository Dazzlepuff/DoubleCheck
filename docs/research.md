# Choosing a chess piece detection approach

Our initial approach comparison for [issue #20](https://github.com/Dazzlepuff/DoubleCheck/issues/20). See the [README](../README.md#reproduce-the-crop-comparison) for the current models and experiment results.

We need to identify each piece's type, color, and square. Our CNN will be built
from scratch in TensorFlow/Keras. There are three main ways to approach this.

## 1. Classify each square

The flow is:

1. Find the four board corners and confirm the board's orientation.
2. Correct the perspective so the board forms a regular grid.
3. Divide the board into 64 square crops.
4. Give each crop to a CNN that predicts one of 13 classes: the twelve piece
   types and colors, plus empty.
5. Combine the predictions into a digital board and piece-placement FEN.

This is the simplest CNN to build. We would not need the model to predict
bounding boxes or base points. We would need correct labels for every square,
including empty squares.

The main problem is angled views. A tall piece can extend across several square
crops. Straightening the board fixes the board surface, but it does not remove
piece height. A crop may contain part of a neighboring piece.

[Determining Chess Game State From an Image](https://arxiv.org/abs/2104.14963)
uses board alignment followed by square occupancy and piece classification.
This shows that square classification is a useful option, but we still need to
check how well our crops and labels support it.

## 2. Detect pieces with bounding boxes

The CNN looks at the image and predicts a class and box for each visible piece.
Our chosen dataset already provides these labels.

This avoids cutting every piece into a fixed square crop. However, a detector
is more work to build than a classifier. It needs to predict several pieces,
learn box coordinates, and handle missed or duplicate detections.

A box also does not tell us the occupied square by itself. The center of a tall
piece's box can appear over a different square from its base.

One possible design is a small center-based CNN that predicts box centers and
sizes, as described in [Objects as Points](https://arxiv.org/abs/1904.07850).
Those centers describe the boxes. They are not the points used to assign pieces
to board squares. We would write our own model and train it from scratch.

## 3. Detect piece-base points

The model predicts the projected center of each piece's base on the board.
We can map that point through the board's perspective transform to find its
square. This is useful for angled views, where the piece body extends across
other squares.

The difficulty is training data. We need labeled base points, and bases can be
hidden. The center or bottom midpoint of a box is not a reliable substitute.

## What labels do we have?

The [Kaggle dataset description](https://www.kaggle.com/datasets/taroshg/chess-pieces-and-board-detection)
lists 10,000 rendered images and a SQLite database with piece names, bounding
boxes, and four labeled board corners per image. It does not list piece-base
points, square labels for each piece, or full position FENs.

We have checked the published description. We still need to inspect the actual
database in #23. We should not create square labels by assuming box centers
always land on the correct squares.

## Our recommendation

A bounding-box detector is currently the best match for the documented labels.
It lets us train on the existing data without first labeling every square.
Square mapping would remain a separate step that needs its own checks.

Before committing to the more complex detector, we should inspect a small set
of square crops from both overhead and angled images. If the crops work and we
can obtain reliable square labels, a square classifier would be the simpler
first model. We should not rule it out just because the dataset uses boxes.

Base-point prediction is a possible later addition if we obtain suitable labels.
It is not required for square classification.

## Next steps and evaluation

- In #23, inspect the images, database columns, class names, and corner labels.
  Check whether any square or base-point labels are available.
- In #21, define the chosen model's inputs and outputs and how its predictions
  reach the digital board. Missing or uncertain predictions should stay visible.
- In #22, set up TensorFlow/Keras, OpenCV, and NumPy. In #26, test a small model
  on a small labeled set before running full training.
- Compare small and larger CNNs using the same data splits, image size, training
  schedule, and hardware. Measure prediction time and accuracy for each class.
- For a detector, report precision, recall, and mAP. For a square classifier,
  report square accuracy. Also measure complete-board accuracy when we have
  correct labels for all 64 squares.
- Keep related images in the same data split. Use real-board test photos only
  for testing. Report manual corrections separately from model predictions.

A missed detection does not prove a square is empty. A complete piece-placement
FEN needs every square resolved, and a photo alone does not establish turn or
castling rights. No model has been trained as part of this research task.

Useful implementation references:

- [Keras: image classification from scratch](https://keras.io/examples/vision/image_classification_from_scratch/)
- [OpenCV: perspective transforms and homography](https://docs.opencv.org/4.x/d9/dab/tutorial_homography.html)
- [End-to-End Chess Recognition](https://arxiv.org/abs/2310.04086)
