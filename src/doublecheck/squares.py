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
CROP_SHAPES = {"legacy": (CROP_SIZE, CROP_SIZE, 3), "warp64": (64, 64, 4), "photo64": (64, 64, 4)}
EMPTY = len(PIECE_CLASSES)


def split_square_labels(labels):
    # Separate occupancy and piece labels for the two square classifiers.
    labels = np.asarray(labels, dtype=np.int32)

    known = labels >= 0
    occupied = known & (labels != EMPTY)

    occupancy = np.where(known, occupied.astype(np.int32), -1)
    pieces = np.where(occupied, labels, -1)

    return occupancy, pieces

CORNER_ORDER = ("a8", "h8", "h1", "a1")
DEFAULT_SQUARE_MODEL = Path("models/chess-squares-expanded.keras")
CROP_CHECKPOINTS = {
    "legacy": DEFAULT_SQUARE_MODEL,
    "warp64": Path("models/chess-squares-warp64.keras"),
    "photo64": Path("models/chess-squares-photo64.keras"),
}
SQUARE_THRESHOLD = 0.25


def _letterbox(image, mask):
    size = CROP_SHAPES["photo64"][0]
    height, width = mask.shape
    scale = size / max(height, width)
    resized_width = max(1, round(width * scale))
    resized_height = max(1, round(height * scale))
    interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
    resized = cv2.resize(image, (resized_width, resized_height), interpolation=interpolation)
    resized_mask = cv2.resize(mask, (resized_width, resized_height), interpolation=cv2.INTER_NEAREST)
    x = (size - resized_width) // 2
    # Put all vertical padding above the crop to keep its lower edge anchored.
    y = size - resized_height
    result = np.zeros(CROP_SHAPES["photo64"], dtype=np.uint8)
    result[y:y + resized_height, x:x + resized_width, :3] = resized
    result[y:y + resized_height, x:x + resized_width, 3] = resized_mask
    return result


def _photo_crop_bounds(square):
    a, b, c, d = square
    axes = np.stack(((b - a + c - d) / 2, (d - a + c - b) / 2))
    major, minor = np.linalg.svd(axes, compute_uv=False)
    # Use the axis ratio as an approximate cosine of the viewing tilt.
    # Near top-down views get no extra height.
    ratio = minor / max(major, 1e-6)
    tilt = np.sqrt(max(0, 1 - (ratio / 0.92)**2))
    margin = 0.10 * major
    side_margin = margin * (1 + tilt)
    upper_margin = margin + 1.75 * tilt * major
    left, top = np.floor(square.min(axis=0) - [side_margin, upper_margin]).astype(int)
    right, bottom = (np.ceil(square.max(axis=0) + [side_margin, margin]) + 1).astype(int)
    return left, top, right, bottom


def _photo_crops(image, corners):
    rows, cols = np.mgrid[:9, :9]
    points = np.stack((cols, rows), axis=-1).astype(np.float32)
    transform = cv2.getPerspectiveTransform(BOARD_GRID, corners)
    grid = cv2.perspectiveTransform(points.reshape(-1, 1, 2), transform).reshape(9, 9, 2)
    height, width = image.shape[:2]
    crops = []
    for row, col in np.ndindex(8, 8):
        a, b = grid[row, col], grid[row, col + 1]
        d, c = grid[row + 1, col], grid[row + 1, col + 1]
        square = np.array([a, b, c, d])
        left, top, right, bottom = _photo_crop_bounds(square)
        x0, y0 = np.clip([left, top], 0, [width, height])
        x1, y1 = np.clip([right, bottom], 0, [width, height])
        crop = np.zeros((bottom - top, right - left, 3), dtype=np.uint8)
        if x1 > x0 and y1 > y0:
            crop[y0 - top:y1 - top, x0 - left:x1 - left] = image[y0:y1, x0:x1]
        mask = np.zeros(crop.shape[:2], dtype=np.uint8)
        cv2.fillConvexPoly(mask, np.rint(square - [left, top]).astype(np.int32), 255)
        crops.append(_letterbox(crop, mask))
    return np.stack(crops)


def square_crops(image, corners, *, crop_mode="legacy"):
    """Return 64 crops from a8 through h1 in rank/file order."""
    size, _, channels = CROP_SHAPES[crop_mode]
    if crop_mode == "photo64":
        return _photo_crops(image, corners)

    tile = size // 2
    target = (BOARD_GRID + 1) * tile
    transform = cv2.getPerspectiveTransform(corners, target)
    side = 10 * tile
    warped = cv2.warpPerspective(image, transform, (side, side))
    starts = range(tile // 2, 8 * tile, tile)
    crops = np.stack([warped[y:y + size, x:x + size] for y in starts for x in starts])
    if channels == 3:
        return crops
    mask = np.zeros((len(crops), size, size, 1), dtype=np.uint8)
    center = slice(tile // 2, tile // 2 + tile)
    mask[:, center, center, 0] = 255
    return np.concatenate((crops, mask), axis=-1)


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


def square_examples(directory, image_ids, crop_mode="legacy"):
    for image, corners, labels in labeled_boards(directory, image_ids):
        yield square_crops(image, corners, crop_mode=crop_mode), labels


def build_square_model(crop_mode="legacy"):
    layers = tf.keras.layers
    return tf.keras.Sequential([
        layers.Input(CROP_SHAPES[crop_mode], dtype="uint8"),
        layers.Rescaling(1 / 255),
        layers.Conv2D(16, 3, strides=2, activation="relu"),
        layers.Conv2D(24, 3, strides=2, activation="relu"),
        layers.Conv2D(32, 3, activation="relu"),
        layers.Flatten(),
        layers.Dense(64, activation="relu"),
        layers.Dense(EMPTY + 1),
    ], name="chess_square_classifier")

def build_occupancy_model(crop_mode="photo64"):
    """Build a binary classifier for empty and occupied squares."""
    layers = tf.keras.layers
    return tf.keras.Sequential([
        layers.Input(CROP_SHAPES[crop_mode], dtype="uint8"),
        layers.Rescaling(1 / 255),
        layers.Conv2D(16, 3, strides=2, activation="relu"),
        layers.Conv2D(24, 3, strides=2, activation="relu"),
        layers.Conv2D(32, 3, activation="relu"),
        layers.Flatten(),
        layers.Dense(64, activation="relu"),
        layers.Dense(2),
    ], name="chess_occupancy_classifier")


def build_piece_model(crop_mode="photo64"):
    """Build a classifier for the 12 chess piece classes."""
    layers = tf.keras.layers
    return tf.keras.Sequential([
        layers.Input(CROP_SHAPES[crop_mode], dtype="uint8"),
        layers.Rescaling(1 / 255),
        layers.Conv2D(16, 3, strides=2, activation="relu"),
        layers.Conv2D(24, 3, strides=2, activation="relu"),
        layers.Conv2D(32, 3, activation="relu"),
        layers.Flatten(),
        layers.Dense(64, activation="relu"),
        layers.Dense(EMPTY),
    ], name="chess_piece_classifier")


def load_square_model(path, crop_mode):
    model = tf.keras.models.load_model(path, compile=False)
    if model.input_shape[1:] != CROP_SHAPES[crop_mode]:
        raise ValueError(f"Checkpoint input shape does not match --crop-mode {crop_mode}")
    return model


def square_predictions(model, image, corners, *, crop_mode="legacy"):
    logits = model(square_crops(image, corners, crop_mode=crop_mode), training=False)
    scores = tf.nn.softmax(logits, axis=1).numpy()
    labels = scores.argmax(axis=1).reshape(8, 8)
    return np.where(labels == EMPTY, -1, labels), scores.max(axis=1).reshape(8, 8)


def predict_square_position(model, image, corners, score_threshold=0.0, *, crop_mode="legacy"):
    labels, scores = square_predictions(model, image, corners, crop_mode=crop_mode)
    return np.where(scores >= score_threshold, labels, -1)


def separate_square_predictions(occupancy_model, piece_model, image, corners, *, crop_mode="legacy"):
    """Predict square occupancy first, then identify pieces on occupied squares."""
    crops = square_crops(image, corners, crop_mode=crop_mode)

    # Predict whether each square is empty (0) or occupied (1).
    occupancy_logits = occupancy_model(crops, training=False)
    occupancy_scores = tf.nn.softmax(occupancy_logits, axis=1).numpy()
    occupancy_labels = occupancy_scores.argmax(axis=1)

    # Start with -1 for every square. Empty squares need no piece prediction.
    labels = np.full(64, -1, dtype=np.int32)

    # Keep the occupancy confidence for empty squares.
    scores = occupancy_scores[:, 0].copy()

    # Only send occupied squares to the piece classifier.
    occupied_indices = np.flatnonzero(occupancy_labels == 1)

    if len(occupied_indices):
        piece_logits = piece_model(crops[occupied_indices], training=False)
        piece_scores = tf.nn.softmax(piece_logits, axis=1).numpy()
        piece_labels = piece_scores.argmax(axis=1)

        labels[occupied_indices] = piece_labels

        # Combine occupancy and piece confidence for occupied squares.
        scores[occupied_indices] = (
            occupancy_scores[occupied_indices, 1] * piece_scores.max(axis=1)
        )

    return labels.reshape(8, 8), scores.reshape(8, 8)


def predict_separate_square_position(
    occupancy_model, piece_model, image, corners,
    score_threshold=0.0, *, crop_mode="legacy"
):
    """Predict an 8x8 position using separate occupancy and piece models."""
    labels, scores = separate_square_predictions(
        occupancy_model, piece_model, image, corners, crop_mode=crop_mode
    )
    return np.where(scores >= score_threshold, labels, -1)
