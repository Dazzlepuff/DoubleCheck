"""Compare box and square models using held-out boards with labeled corners."""

import argparse
from pathlib import Path

import numpy as np
import tensorflow as tf

from doublecheck.data import image_splits
from doublecheck.detector import BOX_THRESHOLD, DEFAULT_BOX_MODEL
from doublecheck.position import predict_box_position
from doublecheck.setup import DEFAULT_DATA_DIR
from doublecheck.squares import DEFAULT_SQUARE_MODEL, EMPTY, SQUARE_THRESHOLD, labeled_boards, square_predictions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--box-model", type=Path, default=DEFAULT_BOX_MODEL)
    parser.add_argument("--square-model", type=Path, default=DEFAULT_SQUARE_MODEL)
    parser.add_argument("--score-threshold", type=float, default=BOX_THRESHOLD)
    parser.add_argument("--square-threshold", type=float, default=SQUARE_THRESHOLD)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--validation", action="store_true", help="Compare on the validation split")
    args = parser.parse_args()
    if not (0 <= args.score_threshold <= 1 and 0 <= args.square_threshold <= 1) or args.seed < 0:
        parser.error("Use score thresholds between 0 and 1 and a nonnegative seed")

    directory = args.data_dir.resolve()
    _, validation, test = image_splits(directory, seed=args.seed)
    ids = validation if args.validation else test
    box_model = tf.function(tf.keras.models.load_model(args.box_model, compile=False))
    square_model = tf.function(tf.keras.models.load_model(args.square_model, compile=False))
    # Columns count correct squares, correct pieces, and predicted occupied squares.
    totals = np.zeros((2, 3), dtype=int)
    thresholds = np.arange(0.0, 1.0, 0.05)
    square_counts = np.zeros((len(thresholds), 2), dtype=int)
    exact_counts = np.zeros(2, dtype=int)
    fully_labeled = 0
    known_count = occupied_count = 0
    print(f"Comparing {len(ids):,} boards", flush=True)
    for image, corners, labels in labeled_boards(directory, ids):
        known = labels >= 0
        occupied = known & (labels != EMPTY)
        expected = np.where(labels == EMPTY, -1, labels)
        complete = known.all()
        fully_labeled += complete
        known_count += known.sum()
        occupied_count += occupied.sum()
        square_board, confidence = square_predictions(square_model, image, corners)
        predicted_boards = (
            predict_box_position(box_model, image, corners, args.score_threshold),
            np.where(confidence >= args.square_threshold, square_board, -1),
        )
        for index, predicted_board in enumerate(predicted_boards):
            predicted = predicted_board.reshape(-1)
            correct = predicted == expected
            totals[index] += [(correct & known).sum(), (correct & occupied).sum(),
                              ((predicted >= 0) & known).sum()]
            exact_counts[index] += complete and correct.all()
        if args.validation:
            retained = confidence.reshape(-1) >= thresholds[:, None]
            labels = square_board.reshape(-1)
            square_counts[:, 0] += (retained & (labels == expected) & occupied).sum(axis=1)
            square_counts[:, 1] += (retained & (labels >= 0) & known).sum(axis=1)

    split = "validation" if args.validation else "held-out"
    print(f"{len(ids):,} {split} boards, {known_count:,} usable derived square labels")
    for name, (correct, pieces, detected), exact in zip(("Boxes", "Squares"), totals, exact_counts):
        print(f"{name}: square accuracy {correct / known_count:.1%}, "
              f"piece precision {pieces / max(1, detected):.1%}, recall {pieces / occupied_count:.1%}, "
              f"exact placement {exact:,}/{fully_labeled:,} fully labeled boards")
    if args.validation:
        f1 = 2 * square_counts[:, 0] / (square_counts[:, 1] + occupied_count)
        best = f1.argmax()
        print(f"Best square validation F1: {f1[best]:.1%} at score {thresholds[best]:.2f}")


if __name__ == "__main__":
    main()
