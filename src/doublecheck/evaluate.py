"""Evaluate a saved piece detector on the held-out test images."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
import tensorflow as tf

from .data import PIECE_CLASSES, draw_piece_boxes, image_splits, training_batches
from .detector import IMAGE_SIZE, decode_detections
from .setup import DEFAULT_DATA_DIR


def placement_counts(predictions, expected, known, occupied):
    """Count correct squares, correct pieces, predicted pieces, and exact placements."""
    correct = predictions == expected
    return np.stack((
        (correct & known).sum(axis=-1),
        (correct & occupied).sum(axis=-1),
        ((predictions >= 0) & known).sum(axis=-1),
        correct.all(axis=-1) & known.all(),
    ), axis=-1)


def match_detections(boxes, labels, scores, true_boxes, true_labels):
    """Match same-class boxes at IoU 0.50, higher scores first, one match per piece."""
    matched = np.zeros(len(scores), dtype=bool)
    available = np.ones(len(true_labels), dtype=bool)
    true_areas = (true_boxes[:, 2:] - true_boxes[:, :2]).prod(axis=1)
    for index in np.argsort(-scores, kind="stable"):
        candidates = np.flatnonzero(available & (true_labels == labels[index]))
        if not len(candidates):
            continue
        box = boxes[index]
        truth = true_boxes[candidates]
        start = np.maximum(box[:2], truth[:, :2])
        end = np.minimum(box[2:], truth[:, 2:])
        intersection = np.maximum(end - start, 0).prod(axis=1)
        union = (box[2:] - box[:2]).prod() + true_areas[candidates] - intersection
        ious = intersection / union
        best = ious.argmax()
        if ious[best] >= 0.5:
            matched[index] = True
            available[candidates[best]] = False
    return matched


def average_precision(scores, matches, truth_count):
    if not len(scores):
        return 0.0
    order = np.argsort(-scores, kind="stable")
    correct = np.cumsum(matches[order])
    recall = correct / truth_count
    precision = correct / np.arange(1, len(scores) + 1)
    precision = np.maximum.accumulate(precision[::-1])[::-1]
    indices = np.searchsorted(recall, np.linspace(0, 1, 101))
    return float(np.append(precision, 0)[indices].mean())


def save_comparison(path, pixels, truth_boxes, truth_labels, boxes, labels):
    original = Image.fromarray(np.rint(pixels * 255).astype(np.uint8))
    prediction = original.copy()
    draw_piece_boxes(original, truth_boxes, truth_labels)
    draw_piece_boxes(prediction, boxes, labels)
    width, height = original.size
    canvas = Image.new("RGB", (width * 2, height + 22))
    canvas.paste(original, (0, 22))
    canvas.paste(prediction, (width, 22))
    draw = ImageDraw.Draw(canvas)
    draw.text((5, 4), f"Labels ({len(truth_labels)})", fill="white")
    draw.text((width + 5, 4), f"Predictions ({len(labels)})", fill="white")
    canvas.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path("models/chess-detector.keras"))
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--seed", type=int, default=42, help="Use the same split seed as training")
    parser.add_argument("--score-threshold", type=float, default=0.25)
    parser.add_argument("--preview-dir", type=Path, help="Save five side-by-side comparisons")
    parser.add_argument("--validation", action="store_true", help="Use validation to select a score cutoff")
    parser.add_argument("--best-class-only", action="store_true", help="Keep one class per candidate box")
    args = parser.parse_args()
    if not 0 <= args.score_threshold <= 1 or args.seed < 0:
        parser.error("Use a score threshold between 0 and 1 and a nonnegative seed")
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    _, validation_ids, test_ids = image_splits(args.data_dir, seed=args.seed)
    image_ids = validation_ids if args.validation else test_ids
    batches = training_batches(args.data_dir, image_size=IMAGE_SIZE, batch_size=8, image_ids=image_ids)
    model = tf.keras.models.load_model(args.model, compile=False)

    @tf.function(reduce_retracing=True)
    def detect(images):
        return decode_detections(model(images, training=False), score_threshold=0.0, max_detections=100,
                                 best_class_only=args.best_class_only)

    truth_counts = np.zeros(len(PIECE_CLASSES), dtype=int)
    predictions = []
    seen = 0
    split = "validation" if args.validation else "held-out test"
    print(f"Evaluating {len(image_ids):,} {split} images at IoU 0.50", flush=True)
    for batch in batches:
        found = {key: value.numpy() for key, value in detect(batch["images"]).items()}
        batch = {key: value.numpy() for key, value in batch.items()}
        for index, count in enumerate(found["valid_detections"]):
            valid = batch["mask"][index]
            truth_boxes, truth_labels = batch["boxes"][index, valid], batch["labels"][index, valid]
            boxes = found["boxes"][index, :count]
            labels = found["labels"][index, :count]
            scores = found["scores"][index, :count]
            matches = match_detections(boxes, labels, scores, truth_boxes, truth_labels)
            truth_counts += np.bincount(truth_labels, minlength=len(PIECE_CLASSES))
            predictions.append(np.column_stack((scores, labels, matches)))
            if args.preview_dir is not None and seen < 5:
                keep = scores >= args.score_threshold
                save_comparison(args.preview_dir / f"{batch['image_id'][index]}-comparison.png",
                                batch["images"][index], truth_boxes, truth_labels, boxes[keep], labels[keep])
            seen += 1

    scores, labels, matches = np.concatenate(predictions).T
    ap_by_class = []
    for label, truth_count in enumerate(truth_counts):
        if truth_count:
            mask = labels == label
            ap = average_precision(scores[mask], matches[mask], truth_count)
            ap_by_class.append(ap)
            print(f"{PIECE_CLASSES[label]:>12} AP50: {ap:.1%} ({truth_count:,} labels)")
    keep = scores >= args.score_threshold
    true_positives = int(matches[keep].sum())
    print(f"mAP50: {np.mean(ap_by_class):.1%} (up to 100 detections per image)")
    print(f"At score {args.score_threshold:g}: precision {true_positives / max(1, keep.sum()):.1%}, "
          f"recall {true_positives / max(1, truth_counts.sum()):.1%} "
          f"({true_positives:,} matches, {keep.sum():,} predictions, {truth_counts.sum():,} labels)")
    if args.validation:
        candidates = []
        for cutoff in np.arange(0.05, 1, 0.05):
            keep = scores >= cutoff
            f1 = 2 * matches[keep].sum() / (keep.sum() + truth_counts.sum())
            candidates.append((f1, cutoff))
        f1, cutoff = max(candidates)
        print(f"Best validation F1: {f1:.1%} at score {cutoff:.2f}")


if __name__ == "__main__":
    main()
