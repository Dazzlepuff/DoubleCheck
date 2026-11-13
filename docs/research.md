# Chess piece detection approaches

Research for [issue #20](https://github.com/Dazzlepuff/DoubleCheck/issues/20).

## Recommendation

Start with a small **bounding-box detector built from scratch in
TensorFlow/Keras**. Use the existing piece labels to predict type, color, and
image location. Keep board detection and square mapping separate from the CNN.

A center-based detector is a reasonable starting design. It predicts where
piece boxes are centered and their sizes. This avoids designing anchor boxes,
but still needs target generation, detection losses, and decoding. The
[Objects as Points paper](https://arxiv.org/abs/1904.07850) describes this design.
We would build our own small convolutional backbone and prediction heads, with
randomly initialized weights. We would not use a pretrained detector or copy the
paper's reported performance as a target for our model.

This recommendation fits the labels currently documented for our dataset. It
does **not** solve square assignment by itself. A box center is a detector
reference point, not the point where a piece touches the board.

## What our dataset supports

The publisher of [Chess Pieces and Board Detection](https://www.kaggle.com/datasets/taroshg/chess-pieces-and-board-detection)
documents 10,000 rendered images and a SQLite database. The `piece` table
contains image IDs, piece names, and pixel bounding boxes. The `board` table
contains four named corner points per image. The documented schema does not
include piece-base keypoints, a square label for each piece, or full position
FENs.

This is a review of the publisher's metadata, not an audit of the downloaded
database. Issue #23 should verify the actual columns, class names, image pairing,
corner meaning, and label quality before we implement the loader.

## Approaches compared

The complexity ratings below are our engineering estimates, not measured
accuracy or training-time results.

| Approach | Predictions and labels | Main strengths | Main difficulties | Fit for our first model |
| --- | --- | --- | --- | --- |
| Square classification | One of 12 pieces or empty for each of 64 board regions. Needs reliable square occupancy labels. | A small classifier is straightforward to build. Its output already has square identities. | Angled views put tall pieces into neighboring image regions. Incorrect crops or occupancy labels can teach the wrong targets. Rectifying the board surface does not flatten the pieces. | Good possible baseline, but our documented boxes do not directly supply square or empty labels. |
| Object detection | Piece class and bounding box for every visible piece. Uses the supplied box labels. | Uses the existing annotations directly and works on the original image. Supports per-piece confidence and detection metrics. | More work than classification: multiple objects, background, box losses, and duplicate handling. Crowded pieces can overlap, and detections can be missed. | Recommended first pipeline because its supervision matches our chosen dataset. |
| Piece-base detection | Piece class and the image point where its base meets the board. Needs reliable base-point labels. | A contact point lies on the board plane, making it useful for square mapping. | Contact centers can be hidden. Neither a box center nor its bottom midpoint is a guaranteed contact center. Extra annotation or another verified source of base labels is needed. | Best geometric extension, but not a supported training target until we resolve the labels. |

Square classification is a real alternative, not something we reject in
principle. [Determining Chess Game State From an Image](https://arxiv.org/abs/2104.14963)
uses board alignment followed by occupancy and piece classification. Its results
come from its own data and method; we cannot assume they transfer to our dataset.

## Small first implementation

1. **Verify inputs.** Inspect sample images and database rows in #23. Confirm
   the 12 class names, box coordinate convention, and whether corner points
   refer to the outer playing area or another reference.
2. **Check classification first.** Use ground-truth piece boxes to create a
   small crop-classification smoke test for our CNN and loader. This checks
   type/color learning, but is not a detector or a square-classification result.
   It does not require adding a new project task.
3. **Build the detector in #26.** Reuse the convolutional feature extractor and
   add a class-center heatmap, box-size prediction, and center-offset prediction.
   Targets can be derived from box annotations. Specify feature-map resolution,
   losses, decoding, and same-cell collision handling before full training.
   Verify that a tiny training subset can be overfit before scaling up.
4. **Keep geometry independent.** Start with verified dataset corners or manual
   corners to test geometry. Label these results as using supplied/manual
   geometry. Add automatic localization in #25 and report its results separately.
5. **Resolve mapping in #27.** If the downloaded data has no suitable base
   labels, annotate a focused subset of existing images before training a base
   head, or keep unsupported square assignments uncertain and correct them
   manually. Do not silently promote a box-derived guess into ground truth.

The exact network dimensions and training settings belong in #26. We should
choose them after inspecting image scale, piece density, and the available
training environment. [Keras's from-scratch example](https://keras.io/examples/vision/image_classification_from_scratch/)
shows how to define and train a CNN without pretrained weights. We can use that
workflow while writing our own architecture and detector components.

## Geometry and uncertainty rules

A homography relates the board plane to its image, as explained in the
[OpenCV homography tutorial](https://docs.opencv.org/4.x/d9/dab/tutorial_homography.html).
It does not remove the height of a chess piece. Therefore, transforming the
center of a piece's image box can assign it to the wrong square.

Keep detection confidence, localization uncertainty, and square assignment
separate. Missing detections do not prove that squares are empty. A complete
piece-placement FEN needs all squares resolved; otherwise return an incomplete
board and the uncertain squares. Do not infer turn or castling rights from an
image. These rules are inputs to #21 and #27, not claims of implemented behavior.

## How we will compare results

- For RQ1, report held-out synthetic detection precision, recall, mAP, and
  per-class errors, then use independently labeled real photos for external
  evaluation. Keep real test photos out of training and model selection.
- For RQ2, compare small and larger versions of our own CNN using the same data
  splits, image sizes, training schedule, and evaluation hardware. Record model
  parameter counts, detection results, and per-image inference time after warmup.
- Report square accuracy and exact-board accuracy only where we have verified
  occupancy ground truth. Detector accuracy alone is not board accuracy. Keep
  raw model results separate from manually corrected results.
- Keep related views and near-duplicate images in the same split. Do not add
  brightness/contrast changes or lighting experiments to this task.

[End-to-End Chess Recognition](https://arxiv.org/abs/2310.04086) highlights the
difficulty of whole-board recognition on varied real photographs. It supports
measuring the full reconstructed position separately from individual pieces;
its benchmark results are not predictions of our performance.

## Outcome and remaining decisions

Issue #20 recommends box-supervised detection first, with a base-point extension
only after its labels are verified. We have compared the three approaches and
identified why the available annotations favor that starting point. No model
has been trained or benchmarked for this research task.

Next, #21 should define the detector-to-mapper boundary and unknown-square
behavior. #23 should audit the actual data and the availability of base/square
labels. #22 can set up TensorFlow/Keras in parallel. These checks must precede
the full training run in #26.
