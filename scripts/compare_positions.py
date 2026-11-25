"""Compare position models on boards with labeled corners."""

import argparse
from functools import partial
from pathlib import Path
from time import perf_counter

import numpy as np
import tensorflow as tf

from doublecheck.data import image_splits
from doublecheck.detector import BOX_THRESHOLD, DEFAULT_BOX_MODEL
from doublecheck.evaluate import placement_counts
from doublecheck.position import predict_box_position
from doublecheck.setup import DEFAULT_DATA_DIR
from doublecheck.squares import (
    CROP_CHECKPOINTS,
    CROP_SHAPES,
    EMPTY,
    SQUARE_THRESHOLD,
    labeled_boards,
    load_square_model,
    separate_square_predictions,
    square_predictions,
)


def square_predictor(path, crop_mode):
    """Create a predictor for a single combined square classifier."""
    model = tf.function(load_square_model(path, crop_mode))
    return partial(square_predictions, model, crop_mode=crop_mode)


def separate_predictor(occupancy_path, piece_path, crop_mode):
    """Create a predictor using separate occupancy and piece classifiers."""
    occupancy_model = tf.function(load_square_model(occupancy_path, crop_mode))
    piece_model = tf.function(load_square_model(piece_path, crop_mode))

    return partial(
        separate_square_predictions,
        occupancy_model,
        piece_model,
        crop_mode=crop_mode,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--box-model", type=Path, default=DEFAULT_BOX_MODEL)
    parser.add_argument("--square-model", type=Path)
    parser.add_argument("--occupancy-model", type=Path)
    parser.add_argument("--piece-model", type=Path)
    parser.add_argument("--crop-mode", choices=CROP_SHAPES)
    parser.add_argument(
        "--warp-model",
        type=Path,
        help="Use a warp64 checkpoint as the reference instead of boxes",
    )
    parser.add_argument("--warp-threshold", type=float, default=SQUARE_THRESHOLD)
    parser.add_argument("--score-threshold", type=float, default=BOX_THRESHOLD)
    parser.add_argument("--square-threshold", type=float, default=SQUARE_THRESHOLD)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--validation",
        action="store_true",
        help="Compare on the validation split",
    )
    args = parser.parse_args()

    cutoffs = (
        args.score_threshold,
        args.square_threshold,
        args.warp_threshold,
    )
    if any(not 0 <= score <= 1 for score in cutoffs) or args.seed < 0:
        parser.error("Use score thresholds between 0 and 1 and a nonnegative seed")

    # The two separate-model checkpoints must be supplied together.
    separate_requested = (
        args.occupancy_model is not None or args.piece_model is not None
    )
    if (args.occupancy_model is None) != (args.piece_model is None):
        parser.error("Supply both --occupancy-model and --piece-model")

    if separate_requested and args.warp_model:
        parser.error("The separate-model comparison cannot be combined with --warp-model")

    if separate_requested and args.square_model is None:
        parser.error(
            "Supply --square-model as the combined-model baseline "
            "when comparing separate models"
        )

    directory = args.data_dir.resolve()
    _, validation, test = image_splits(directory, seed=args.seed)
    ids = validation if args.validation else test

    crop_mode = args.crop_mode or (
        "photo64" if separate_requested or args.warp_model else "legacy"
    )

    try:
        if separate_requested:
            combined = square_predictor(args.square_model, crop_mode)
            separate = separate_predictor(
                args.occupancy_model,
                args.piece_model,
                crop_mode,
            )
            models = (
                (f"Combined {crop_mode}", combined, args.square_threshold),
                (f"Separate {crop_mode}", separate, args.square_threshold),
            )
        else:
            square = square_predictor(
                args.square_model or CROP_CHECKPOINTS[crop_mode],
                crop_mode,
            )

            if args.warp_model:
                reference = (
                    "warp64",
                    square_predictor(args.warp_model, "warp64"),
                    args.warp_threshold,
                )
            else:
                box_model = tf.function(
                    tf.keras.models.load_model(args.box_model, compile=False)
                )

                def boxes(image, corners):
                    return (
                        predict_box_position(
                            box_model,
                            image,
                            corners,
                            args.score_threshold,
                        ),
                        None,
                    )

                reference = ("Boxes", boxes, args.score_threshold)

            models = (
                reference,
                (crop_mode, square, args.square_threshold),
            )

    except ValueError as exc:
        parser.error(str(exc))

    totals = np.zeros((2, 4), dtype=np.int64)
    thresholds = np.arange(20) / 20
    calibration = np.zeros((2, len(thresholds), 2), dtype=np.int64)
    elapsed = np.zeros(2)

    known_count = occupied_count = fully_labeled = 0

    print(f"Comparing {len(ids):,} boards", flush=True)

    for index, (image, corners, labels) in enumerate(
        labeled_boards(directory, ids)
    ):
        known = labels >= 0
        occupied = known & (labels != EMPTY)
        expected = np.where(labels == EMPTY, -1, labels)

        fully_labeled += known.all()
        known_count += known.sum()
        occupied_count += occupied.sum()

        # Alternate order and skip warm-up so timings compare the same work.
        for slot in ((0, 1) if index % 2 == 0 else (1, 0)):
            _, predict, score = models[slot]

            start = perf_counter()
            prediction, confidence = predict(image, corners)

            if index >= 3:
                elapsed[slot] += perf_counter() - start

            prediction = prediction.reshape(-1)

            if confidence is not None:
                confidence = confidence.reshape(-1)

                if args.validation:
                    candidates = np.where(
                        confidence >= thresholds[:, None],
                        prediction,
                        -1,
                    )
                    calibration[slot] += placement_counts(
                        candidates,
                        expected,
                        known,
                        occupied,
                    )[:, 1:3]

                prediction = np.where(
                    confidence >= score,
                    prediction,
                    -1,
                )

            totals[slot] += placement_counts(
                prediction,
                expected,
                known,
                occupied,
            )

    split = "validation" if args.validation else "held-out"
    print(
        f"{len(ids):,} {split} boards, "
        f"{known_count:,} usable derived square labels"
    )

    for slot, ((name, _, _), (correct, pieces, detected, exact)) in enumerate(
        zip(models, totals)
    ):
        timing = (
            f", preprocessing + inference "
            f"{1000 * elapsed[slot] / (len(ids) - 3):.0f} ms/board"
            if len(ids) > 3
            else ""
        )

        print(
            f"{name}: "
            f"square accuracy {correct / max(1, known_count):.2%}, "
            f"piece precision {pieces / max(1, detected):.2%}, "
            f"recall {pieces / max(1, occupied_count):.2%}, "
            f"exact placement {exact:,}/{fully_labeled:,}"
            f"{timing}"
        )

        if args.validation:
            scores = calibration[slot]
            f1 = (
                2 * scores[:, 0]
                / np.maximum(1, scores[:, 1] + occupied_count)
            )
            best = f1.argmax()
            print(
                f"{name} best validation F1: "
                f"{f1[best]:.2%} at score {thresholds[best]:.2f}"
            )


if __name__ == "__main__":
    main()
