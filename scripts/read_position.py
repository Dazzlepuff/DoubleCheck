"""Preview a chessboard crop or read FEN piece placement from a photo."""

import argparse
from pathlib import Path

import cv2
import numpy as np
import tensorflow as tf

from doublecheck.detector import BOX_THRESHOLD, DEFAULT_BOX_MODEL
from doublecheck.position import algebraic_pieces, fen_placement, orient_corners, predict_box_position
from doublecheck.squares import (
    CROP_CHECKPOINTS, CROP_SHAPES, SQUARE_THRESHOLD, load_square_model, predict_square_position, square_crops,
)

if __package__:
    from .board_detection import canny_edges, estimate_board, find_lines
else:
    from board_detection import canny_edges, estimate_board, find_lines


def save_crop(crop, path):
    rgb = crop[..., :3]
    preview = rgb
    if crop.shape[-1] == 4:
        highlighted = rgb.copy()
        mask = crop[..., 3] != 0
        highlighted[mask] = 0.65 * rgb[mask] + 0.35 * np.array([0, 255, 100])
        preview = np.concatenate((rgb, highlighted), axis=1)
    preview = cv2.resize(preview, None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(path), cv2.cvtColor(preview, cv2.COLOR_RGB2BGR)):
        raise OSError(f"Could not save crop: {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--a1", nargs=2, type=float, metavar=("X", "Y"), required=True,
                        help="Approximate pixel location of the outer a1 corner in the photo")
    parser.add_argument("--method", choices=("squares", "boxes"), default="squares")
    parser.add_argument("--crop-mode", choices=CROP_SHAPES, default="legacy",
                        help="Choose the crop geometry for the preview or square checkpoint")
    parser.add_argument("--crop", type=str.lower, metavar="SQUARE",
                        help="Save a single square preview to data/ without loading a model")
    parser.add_argument("--model", type=Path, help="Override the checkpoint for the selected method")
    parser.add_argument("--score-threshold", type=float, default=BOX_THRESHOLD, help="Confidence cutoff for boxes")
    parser.add_argument("--square-threshold", type=float, default=SQUARE_THRESHOLD, help="Confidence cutoff for square labels")
    args = parser.parse_args()
    if args.crop is not None:
        if len(args.crop) != 2 or args.crop[0] not in "abcdefgh" or args.crop[1] not in "12345678":
            parser.error("Use a square from a1 through h8 for --crop")
    if not (0 <= args.score_threshold <= 1 and 0 <= args.square_threshold <= 1) or not np.isfinite(args.a1).all():
        parser.error("Use finite a1 coordinates and score thresholds between 0 and 1")

    image = cv2.imread(str(args.image))
    if image is None:
        parser.error(f"Could not open {args.image}")
    height, width = image.shape[:2]
    scale = 1000 / max(height, width)
    resized = cv2.resize(image, (max(1, round(width * scale)), max(1, round(height * scale))))
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    edges = canny_edges(gray)
    estimate = estimate_board(gray, edges, find_lines(edges))
    if estimate is None:
        parser.exit(1, "Could not estimate the board corners.\n")
    h, w = gray.shape
    corners = orient_corners(estimate[0] * np.float32((width / w, height / h)), args.a1)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    if args.crop:
        col = ord(args.crop[0]) - ord("a")
        row = 8 - int(args.crop[1])
        crops = square_crops(image, corners, crop_mode=args.crop_mode)
        path = Path("data") / f"crop-{args.crop_mode}-{args.crop}.png"
        save_crop(crops[row * 8 + col], path)
        print(f"Saved crop preview to {path}")
        return

    default = CROP_CHECKPOINTS[args.crop_mode] if args.method == "squares" else DEFAULT_BOX_MODEL
    model_path = args.model or default
    if not model_path.is_file():
        parser.error(f"Checkpoint not found: {model_path}. See the README for training commands.")
    if args.method == "squares":
        try:
            model = load_square_model(model_path, args.crop_mode)
        except ValueError as exc:
            parser.error(str(exc))
        board = predict_square_position(model, image, corners, args.square_threshold, crop_mode=args.crop_mode)
    else:
        model = tf.keras.models.load_model(model_path, compile=False)
        board = predict_box_position(model, image, corners, args.score_threshold)
    print(f"Squares: {algebraic_pieces(board) or '(empty)'}")
    print(f"FEN placement: {fen_placement(board)}")


if __name__ == "__main__":
    main()
