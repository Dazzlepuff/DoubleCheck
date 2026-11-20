"""Map piece detections to chess squares and FEN piece placement."""

import cv2
import numpy as np
import tensorflow as tf

from .data import PIECE_CLASSES
from .detector import IMAGE_SIZE, decode_detections


BOARD_GRID = np.float32([(0, 0), (8, 0), (8, 8), (0, 8)])
PIECE_SYMBOLS = {"bishop": "b", "king": "k", "knight": "n", "pawn": "p", "queen": "q", "rook": "r"}
FEN_SYMBOLS = tuple(PIECE_SYMBOLS[name] if color == "black" else PIECE_SYMBOLS[name].upper()
                    for color, name in (piece.split("_") for piece in PIECE_CLASSES))


def orient_corners(corners, a1):
    """Order the image corners as a8, h8, h1, a1 for an unmirrored photo."""
    corners = np.asarray(corners, dtype=np.float32)
    x, y = (corners - corners.mean(axis=0)).T
    clockwise = corners[np.argsort(np.arctan2(y, x))]
    index = np.linalg.norm(clockwise - a1, axis=1).argmin()
    return np.roll(clockwise, -(index + 1), axis=0)


def base_points(boxes, image_size, corners):
    """Project a point just inside each piece's base to board-grid coordinates."""
    if not len(boxes):
        return np.empty((0, 2), dtype=np.float32)
    x = (boxes[:, 0] + boxes[:, 2]) / 2
    bottom = np.column_stack((x, boxes[:, 3]))
    top = np.column_stack((x, boxes[:, 1]))
    points = (np.stack((bottom, top)) * image_size).astype(np.float32)
    transform = cv2.getPerspectiveTransform(corners, BOARD_GRID)
    bottom, top = cv2.perspectiveTransform(points.reshape(-1, 1, 2), transform).reshape(points.shape)
    direction = top - bottom
    distance = np.linalg.norm(direction, axis=1, keepdims=True)
    return bottom + 0.2 * direction / np.maximum(distance, 1e-6)


def position_from_boxes(boxes, labels, scores, image_size, corners):
    board = np.full((8, 8), -1, dtype=np.int32)
    points = base_points(boxes, image_size, corners)
    for index in np.argsort(-scores, kind="stable"):
        x, y = points[index]
        if 0 <= x < 8 and 0 <= y < 8 and board[int(y), int(x)] == -1:
            board[int(y), int(x)] = labels[index]
    return board


def predict_box_position(model, image, corners, score_threshold):
    pixels = tf.image.resize(image, (IMAGE_SIZE, IMAGE_SIZE)) / 255.0
    predictions = decode_detections(model(pixels[None], training=False), score_threshold,
                                    best_class_only=True)
    count = int(predictions["valid_detections"][0])
    boxes, labels, scores = (predictions[key][0, :count].numpy() for key in ("boxes", "labels", "scores"))
    return position_from_boxes(boxes, labels, scores, image.shape[:2][::-1], corners)


def fen_placement(board):
    """Serialize ranks 8 through 1, using -1 for empty squares."""
    ranks = []
    for row in board:
        rank = ""
        empty = 0
        for label in row:
            if label == -1:
                empty += 1
            else:
                rank += (str(empty) if empty else "") + FEN_SYMBOLS[label]
                empty = 0
        ranks.append(rank + (str(empty) if empty else ""))
    return "/".join(ranks)


def algebraic_pieces(board):
    return " ".join(f"{'abcdefgh'[col]}{8 - row}={FEN_SYMBOLS[board[row, col]]}"
                    for row, col in zip(*np.nonzero(board >= 0)))
