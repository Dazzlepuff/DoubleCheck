"""Read a chessboard photograph and print algebraic squares and FEN placement."""

import argparse
from pathlib import Path

import cv2
import numpy as np
import tensorflow as tf

from doublecheck.detector import BOX_THRESHOLD, DEFAULT_BOX_MODEL
from doublecheck.position import algebraic_pieces, fen_placement, orient_corners, predict_box_position
from doublecheck.squares import DEFAULT_SQUARE_MODEL, SQUARE_THRESHOLD, predict_square_position

if __package__:
    from .board_detection import estimate_board
    from .view_edges import find_lines
else:
    from board_detection import estimate_board
    from view_edges import find_lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--a1", nargs=2, type=float, metavar=("X", "Y"), required=True,
                        help="Approximate pixel location of the outer a1 corner in the photo")
    parser.add_argument("--method", choices=("squares", "boxes"), default="squares")
    parser.add_argument("--model", type=Path, help="Override the checkpoint for the selected method")
    parser.add_argument("--score-threshold", type=float, default=BOX_THRESHOLD, help="Confidence cutoff for boxes")
    parser.add_argument("--square-threshold", type=float, default=SQUARE_THRESHOLD, help="Confidence cutoff for square labels")
    args = parser.parse_args()
    if not (0 <= args.score_threshold <= 1 and 0 <= args.square_threshold <= 1) or not np.isfinite(args.a1).all():
        parser.error("Use finite a1 coordinates and score thresholds between 0 and 1")

    image = cv2.imread(str(args.image))
    if image is None:
        parser.error(f"Could not open {args.image}")
    height, width = image.shape[:2]
    scale = 1000 / max(height, width)
    resized = cv2.resize(image, (max(1, round(width * scale)), max(1, round(height * scale))))
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 50, 150)
    estimate = estimate_board(gray, edges, find_lines(edges))
    if estimate is None:
        parser.exit(1, "Could not estimate the board corners.\n")
    h, w = gray.shape
    corners = orient_corners(estimate[0] * np.float32((width / w, height / h)), args.a1)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    default = DEFAULT_SQUARE_MODEL if args.method == "squares" else DEFAULT_BOX_MODEL
    model_path = args.model or default
    if not model_path.is_file():
        parser.error(f"Checkpoint not found: {model_path}. See the README for training commands.")
    model = tf.keras.models.load_model(model_path, compile=False)
    if args.method == "squares":
        board = predict_square_position(model, image, corners, args.square_threshold)
    else:
        board = predict_box_position(model, image, corners, args.score_threshold)
    print(f"Squares: {algebraic_pieces(board) or '(empty)'}")
    print(f"FEN placement: {fen_placement(board)}")


if __name__ == "__main__":
    main()
