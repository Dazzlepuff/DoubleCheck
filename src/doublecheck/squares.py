"""Crop squares with surrounding context and derive training labels from boxes."""

from contextlib import closing
from pathlib import Path
import sqlite3

import cv2
import numpy as np
import tensorflow as tf

from .data import PIECE_CLASSES, piece_annotations
from .position import BOARD_GRID, base_points


TILE_SIZE = 16
CROP_SIZE = 2 * TILE_SIZE
EMPTY = len(PIECE_CLASSES)
CORNER_ORDER = ("a8", "h8", "h1", "a1")
DEFAULT_SQUARE_MODEL = Path("models/chess-squares-expanded.keras")
SQUARE_THRESHOLD = 0.25


def square_crops(image, corners):
    target = (BOARD_GRID + 1) * TILE_SIZE
    transform = cv2.getPerspectiveTransform(corners, target)
    side = 10 * TILE_SIZE
    warped = cv2.warpPerspective(image, transform, (side, side))
    starts = range(TILE_SIZE // 2, 8 * TILE_SIZE, TILE_SIZE)
    return np.stack([warped[y:y + CROP_SIZE, x:x + CROP_SIZE] for y in starts for x in starts])


def derived_labels(boxes, labels, image_size, corners):
    """Mask ambiguous cells when a projected box base is near a square boundary."""
    board = np.full((8, 8), EMPTY, dtype=np.int32)
    for (x, y), label in zip(base_points(boxes, image_size, corners), labels):
        col0, row0 = np.floor([x - 0.12, y - 0.12]).astype(int)
        col1, row1 = np.floor([x + 0.12, y + 0.12]).astype(int)
        uncertain = col0 != col1 or row0 != row1
        for row in range(max(row0, 0), min(row1, 7) + 1):
            for col in range(max(col0, 0), min(col1, 7) + 1):
                board[row, col] = -1 if uncertain or board[row, col] != EMPTY else label
    return board.reshape(-1)


def labeled_corners(directory):
    corners = {}
    database = Path(directory).resolve() / "dataset.db"
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
        for image_id, square, x, y in db.execute("SELECT img_id, square, x, y FROM board"):
            corners.setdefault(image_id, {})[square] = (x, 1 - y)
    return {image_id: np.float32([points[square] for square in CORNER_ORDER])
            for image_id, points in corners.items()}


def labeled_boards(directory, image_ids):
    """Yield RGB images, labeled corners, and derived square classes."""
    corners = labeled_corners(directory)
    for example in piece_annotations(directory, frozenset(image_ids)):
        image = cv2.imread(example["path"])
        if image is None:
            raise ValueError(f"Could not read image: {example['path']}")
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        size = np.float32(image.shape[:2][::-1])
        points = corners[example["image_id"]] * size
        labels = derived_labels(example["boxes"], example["labels"], size, points)
        yield image, points, labels


def square_examples(directory, image_ids):
    for image, corners, labels in labeled_boards(directory, image_ids):
        yield square_crops(image, corners), labels


def build_square_model():
    layers = tf.keras.layers
    return tf.keras.Sequential([
        layers.Input((CROP_SIZE, CROP_SIZE, 3), dtype="uint8"),
        layers.Rescaling(1 / 255),
        layers.Conv2D(16, 3, strides=2, activation="relu"),
        layers.Conv2D(24, 3, strides=2, activation="relu"),
        layers.Conv2D(32, 3, activation="relu"),
        layers.Flatten(),
        layers.Dense(64, activation="relu"),
        layers.Dense(EMPTY + 1),
    ], name="chess_square_classifier")


def square_predictions(model, image, corners):
    logits = model(square_crops(image, corners), training=False)
    scores = tf.nn.softmax(logits, axis=1).numpy()
    labels = scores.argmax(axis=1).reshape(8, 8)
    return np.where(labels == EMPTY, -1, labels), scores.max(axis=1).reshape(8, 8)


def predict_square_position(model, image, corners, score_threshold=0.0):
    labels, scores = square_predictions(model, image, corners)
    return np.where(scores >= score_threshold, labels, -1)
