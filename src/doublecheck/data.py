"""Build TensorFlow batches from chess images and their piece boxes."""

import argparse
from contextlib import closing
from itertools import groupby
from pathlib import Path
import re
import sqlite3

import numpy as np
from PIL import Image, ImageDraw
import tensorflow as tf

from .setup import DEFAULT_DATA_DIR


PIECE_CLASSES = tuple(
    f"{color}_{piece}"
    for color in ("black", "white")
    for piece in ("bishop", "king", "knight", "pawn", "queen", "rook")
)
CLASS_IDS = {name: index for index, name in enumerate(PIECE_CLASSES)}


def image_splits(directory=DEFAULT_DATA_DIR, *, seed=42):
    """Split consecutive image-ID blocks to keep nearby renders together."""
    database = Path(directory).resolve() / "dataset.db"
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
        image_ids = [row[0] for row in db.execute("SELECT DISTINCT img_id FROM board ORDER BY img_id")]
    blocks = [tuple(ids) for _, ids in groupby(image_ids, key=lambda image_id: image_id // 100)]
    if len(blocks) < 3:
        raise ValueError("Training needs at least three groups of image IDs")
    order = np.random.default_rng(seed).permutation(len(blocks))
    holdout = max(1, len(blocks) // 10)
    groups = (order[2 * holdout:], order[:holdout], order[holdout:2 * holdout])
    return tuple(tuple(sorted(image_id for index in group for image_id in blocks[index]))
                 for group in groups)


def piece_annotations(directory, image_ids=None):
    """Yield one image path and its normalized piece annotations in ID order."""
    directory = Path(directory).resolve()
    database = directory / "dataset.db"
    # Close SQLite before yielding, since TensorFlow can resume on another thread.
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
        rows = db.execute("""
            SELECT images.img_id, piece.img_id, piece.piece_name,
                   piece.xmin, piece.ymin, piece.xmax, piece.ymax
            FROM (SELECT DISTINCT img_id FROM board) AS images
            LEFT JOIN piece ON piece.img_id = images.img_id
            ORDER BY images.img_id, piece.piece_name,
                     piece.xmin, piece.ymin, piece.xmax, piece.ymax
        """).fetchall()
    for image_id, pieces in groupby(rows, key=lambda row: row[0]):
        if image_ids is not None and image_id not in image_ids:
            continue
        boxes = []
        labels = []
        for _, piece_image_id, raw_name, *coordinates in pieces:
            if piece_image_id is None:
                continue
            name = re.sub(r"\.\d+$", "", raw_name or "").lower()
            if name not in CLASS_IDS:
                raise ValueError(f"Image {image_id}: unknown piece label {raw_name!r}")

            box = np.asarray(coordinates, dtype=np.float32)
            # Some annotated pieces extend beyond the rendered image.
            if not np.isfinite(box).all():
                raise ValueError(f"Image {image_id}: non-finite box {coordinates}")
            box = np.clip(box, 0, 1)
            if (box[:2] >= box[2:]).any():
                raise ValueError(f"Image {image_id}: empty or inverted box {coordinates}")
            boxes.append(box)
            labels.append(CLASS_IDS[name])

        yield {
            "image_id": image_id,
            "path": str(directory / "data" / f"{image_id}.png"),
            "boxes": np.asarray(boxes, dtype=np.float32).reshape(-1, 4),
            "labels": np.asarray(labels, dtype=np.int32),
        }


def training_batches(directory=DEFAULT_DATA_DIR, *, image_size=320, batch_size=2,
                     image_ids=None, shuffle_seed=None):
    """Return ordered RGB batches with normalized xyxy boxes and a padding mask."""
    directory = Path(directory).resolve()
    if image_size <= 0 or batch_size <= 0:
        raise ValueError("Image size and batch size must be positive")
    if image_ids is not None:
        image_ids = frozenset(image_ids)

    examples = tf.data.Dataset.from_generator(
        lambda: piece_annotations(directory, image_ids),
        output_signature={
            "image_id": tf.TensorSpec((), tf.int32),
            "path": tf.TensorSpec((), tf.string),
            "boxes": tf.TensorSpec((None, 4), tf.float32),
            "labels": tf.TensorSpec((None,), tf.int32),
        },
    )
    if shuffle_seed is not None:
        examples = examples.shuffle(512, seed=shuffle_seed)

    def load_image(example):
        image = tf.io.decode_png(tf.io.read_file(example["path"]), channels=3)
        # Normalized boxes still align after resizing the whole image.
        image = tf.image.resize(image, (image_size, image_size)) / 255.0
        return {"image_id": example["image_id"], "images": image,
                "boxes": example["boxes"], "labels": example["labels"]}

    def add_mask(batch):
        return {**batch, "mask": batch["labels"] >= 0}

    return examples.map(load_image).padded_batch(
        batch_size,
        padding_values={"image_id": 0, "images": 0.0, "boxes": 0.0, "labels": -1},
    ).map(add_mask)


def draw_piece_boxes(image, boxes, labels):
    draw = ImageDraw.Draw(image)
    scale = (image.width, image.height) * 2
    for box, label in zip(boxes, labels):
        bounds = tuple(box * scale)
        color, piece = PIECE_CLASSES[label].split("_")
        symbol = "N" if piece == "knight" else piece[0].upper()
        draw.rectangle(bounds, outline="lime", width=1)
        draw.text(bounds[:2], f"{color[0]}{symbol}", fill="lime",
                  stroke_width=1, stroke_fill="black")


def save_previews(batch, directory):
    directory.mkdir(parents=True, exist_ok=True)
    for image_id, pixels, boxes, labels, mask in zip(
        batch["image_id"].numpy(), batch["images"].numpy(), batch["boxes"].numpy(),
        batch["labels"].numpy(), batch["mask"].numpy(),
    ):
        image = Image.fromarray(np.rint(pixels * 255).astype(np.uint8))
        draw_piece_boxes(image, boxes[mask], labels[mask])
        image.save(directory / f"{image_id}-boxes.png")


def main():
    parser = argparse.ArgumentParser(description="Inspect the first chess training batch.")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--preview-dir", type=Path, help="Save the resized images with their boxes")
    args = parser.parse_args()

    batch = next(iter(training_batches(args.data_dir)), None)
    if batch is None:
        parser.exit(1, "No dataset images found.\n")
    print(f"Images: {batch['image_id'].numpy().tolist()}")
    for name in ("images", "boxes", "labels", "mask"):
        print(f"{name}: {tuple(batch[name].shape)}")
    print(f"Pieces per image: {tf.reduce_sum(tf.cast(batch['mask'], tf.int32), axis=1).numpy().tolist()}")
    if args.preview_dir is not None:
        save_previews(batch, args.preview_dir)


if __name__ == "__main__":
    main()
