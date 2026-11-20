"""A small, single-stage CNN for chess piece detection."""

from pathlib import Path

import numpy as np
import tensorflow as tf

from .data import PIECE_CLASSES


IMAGE_SIZE = 320
GRID_SIZE = IMAGE_SIZE // 8
DEFAULT_BOX_MODEL = Path("models/chess-detector-finetuned.keras")
BOX_THRESHOLD = 0.25
# Candidate box sizes as fractions of the image width and height.
ANCHORS = np.array([(0.026, 0.038), (0.038, 0.058), (0.054, 0.080), (0.082, 0.120)],
                   dtype=np.float32)
TARGET_SHAPE = (GRID_SIZE, GRID_SIZE, len(ANCHORS), 6)


def build_detector():
    layers = tf.keras.layers
    inputs = layers.Input((IMAGE_SIZE, IMAGE_SIZE, 3))
    features = inputs
    for filters in (16, 32, 64):
        features = layers.Conv2D(filters, 3, strides=2, padding="same", use_bias=False)(features)
        features = layers.BatchNormalization()(features)
        features = layers.ReLU()(features)
    for _ in range(2):
        features = layers.Conv2D(64, 3, padding="same", activation="relu")(features)

    values = 5 + len(PIECE_CLASSES)
    bias = np.tile([-4.0] + [0.0] * (values - 1), len(ANCHORS))
    logits = layers.Conv2D(len(ANCHORS) * values, 1,
                           bias_initializer=tf.keras.initializers.Constant(bias))(features)
    outputs = layers.Reshape((GRID_SIZE, GRID_SIZE, len(ANCHORS), values))(logits)
    return tf.keras.Model(inputs, outputs, name="chess_piece_detector")


def encode_targets(boxes, labels, mask):
    """Assign each real box to a free anchor in the cell containing its center."""
    targets = np.zeros((len(boxes), *TARGET_SHAPE), dtype=np.float32)
    for batch_index, valid in enumerate(mask):
        for box, label in zip(boxes[batch_index, valid], labels[batch_index, valid]):
            size = box[2:] - box[:2]
            center = (box[:2] + box[2:]) * (GRID_SIZE / 2)
            col, row = np.minimum(center.astype(int), GRID_SIZE - 1)
            intersection = np.minimum(ANCHORS, size).prod(axis=1)
            iou = intersection / (ANCHORS.prod(axis=1) + size.prod() - intersection)
            cell = targets[batch_index, row, col]
            available = np.flatnonzero(cell[:, 0] == 0)
            if not len(available):
                raise ValueError(f"More than {len(ANCHORS)} piece boxes in cell ({row}, {col})")
            anchor = available[np.argmax(iou[available])]
            cell[anchor] = [1, *(center - (col, row)), *np.log(size / ANCHORS[anchor]), label]
    return targets


@tf.keras.utils.register_keras_serializable(package="doublecheck")
def detector_loss(targets, predictions):
    return _detector_loss(targets, predictions, hard_negatives=False)


@tf.keras.utils.register_keras_serializable(package="doublecheck")
def hard_negative_loss(targets, predictions):
    return _detector_loss(targets, predictions, hard_negatives=True)


def _detector_loss(targets, predictions, hard_negatives):
    occupied = targets[..., 0]
    logits = predictions[..., 0]
    confidence = tf.sigmoid(logits)
    object_loss = tf.nn.sigmoid_cross_entropy_with_logits(labels=occupied, logits=logits)
    positives = tf.reduce_sum(occupied)

    def positive_mean(values):
        return tf.math.divide_no_nan(tf.reduce_sum(values * occupied), positives)

    background = 1 - occupied
    if hard_negatives:
        # Keep the highest-scoring background mistakes for each training image.
        negatives = tf.reshape(background * object_loss, (tf.shape(logits)[0], -1))
        per_image = tf.cast(tf.reduce_sum(occupied, axis=(1, 2, 3)), tf.int32)
        negative_count = tf.maximum(3 * per_image, 3)
        hardest = tf.math.top_k(negatives, k=tf.reduce_max(negative_count)).values
        keep = tf.sequence_mask(negative_count, tf.shape(hardest)[1], dtype=logits.dtype)
        background_loss = tf.reduce_sum(hardest * keep) / tf.reduce_sum(keep)
    else:
        background_loss = tf.math.divide_no_nan(
            tf.reduce_sum(background * confidence**2 * object_loss), tf.reduce_sum(background)
        )
    box_prediction = tf.concat((tf.sigmoid(predictions[..., 1:3]), predictions[..., 3:5]), axis=-1)
    box_loss = tf.keras.losses.huber(targets[..., 1:5], box_prediction)
    class_loss = tf.nn.sparse_softmax_cross_entropy_with_logits(
        labels=tf.cast(targets[..., 5], tf.int32), logits=predictions[..., 5:]
    )
    return positive_mean(object_loss) + background_loss + 5 * positive_mean(box_loss) + positive_mean(class_loss)


def decode_detections(predictions, score_threshold=0.25, *, max_detections=32, best_class_only=False):
    """Turn model logits into normalized xyxy boxes, class IDs, and scores."""
    cols, rows = tf.meshgrid(tf.range(GRID_SIZE), tf.range(GRID_SIZE))
    grid = tf.cast(tf.stack((cols, rows), axis=-1)[..., None, :], predictions.dtype)
    centers = (tf.sigmoid(predictions[..., 1:3]) + grid) / GRID_SIZE
    sizes = tf.exp(tf.clip_by_value(predictions[..., 3:5], -8, 8)) * ANCHORS
    boxes = tf.concat((centers - sizes / 2, centers + sizes / 2), axis=-1)
    scores = tf.sigmoid(predictions[..., :1]) * tf.nn.softmax(predictions[..., 5:])
    if best_class_only:
        top_class = tf.argmax(scores, axis=-1)
        scores *= tf.one_hot(top_class, len(PIECE_CLASSES), dtype=scores.dtype)
    batch_size = tf.shape(predictions)[0]
    # TensorFlow's suppression expects yxyx coordinates.
    boxes = tf.gather(boxes, [1, 0, 3, 2], axis=-1)
    kept = tf.image.combined_non_max_suppression(
        tf.reshape(boxes, (batch_size, -1, 1, 4)),
        tf.reshape(scores, (batch_size, -1, len(PIECE_CLASSES))),
        max_output_size_per_class=max_detections, max_total_size=max_detections,
        iou_threshold=0.5, score_threshold=score_threshold,
    )
    return {
        "boxes": tf.gather(kept.nmsed_boxes, [1, 0, 3, 2], axis=-1),
        "labels": tf.cast(kept.nmsed_classes, tf.int32),
        "scores": kept.nmsed_scores,
        "valid_detections": kept.valid_detections,
    }
