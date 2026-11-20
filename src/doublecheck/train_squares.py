"""Train a small square classifier using approximate square labels."""

import argparse
from math import ceil
from pathlib import Path

import numpy as np
import tensorflow as tf

from .data import image_splits
from .setup import DEFAULT_DATA_DIR
from .squares import CROP_CHECKPOINTS, CROP_SHAPES, EMPTY, build_square_model, load_square_model, square_examples


def batches(directory, ids, shuffle_seed=None, *, crop_mode="legacy"):
    dataset = tf.data.Dataset.from_generator(
        lambda: square_examples(directory, ids, crop_mode),
        output_signature=(tf.TensorSpec((64, *CROP_SHAPES[crop_mode]), tf.uint8),
                          tf.TensorSpec((64,), tf.int32)),
    ).unbatch()
    if shuffle_seed is not None:
        dataset = dataset.shuffle(4096, seed=shuffle_seed)

    def weights(crops, labels):
        weight = tf.where(labels < 0, 0.0, tf.where(labels == EMPTY, 0.45, 1.0))
        return crops, tf.maximum(labels, 0), weight

    return dataset.batch(128).map(weights).apply(
        tf.data.experimental.assert_cardinality(ceil(len(ids) * 64 / 128))
    ).prefetch(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--limit", type=int, help="Limit training boards for a pilot run")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--crop-mode", choices=CROP_SHAPES, default="legacy")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--init-model", type=Path, help="Continue training a square classifier")
    args = parser.parse_args()
    default = Path("models/chess-squares.keras") if args.crop_mode == "legacy" else CROP_CHECKPOINTS[args.crop_mode]
    output = args.output or default
    if args.epochs < 1 or (args.limit is not None and args.limit < 1):
        parser.error("Epochs and limit must be positive")
    if args.seed < 0 or output.suffix != ".keras":
        parser.error("Use a nonnegative seed and a .keras output path")
    if args.init_model and args.init_model.resolve() == output.resolve():
        parser.error("Choose a separate output when continuing training")

    tf.keras.utils.set_random_seed(args.seed)
    tf.config.experimental.enable_op_determinism()
    train, validation, _ = image_splits(args.data_dir, seed=args.seed)
    if args.limit is not None:
        rng = np.random.default_rng(args.seed)
        train = rng.choice(train, min(len(train), args.limit), replace=False)
        validation = rng.choice(validation, min(len(validation), max(1, args.limit // 4)), replace=False)
    print(f"Training boards: {len(train)}, validation boards: {len(validation)}", flush=True)
    if args.init_model:
        try:
            model = load_square_model(args.init_model, args.crop_mode)
        except ValueError as exc:
            parser.error(str(exc))
        learning_rate = 0.0005
    else:
        model = build_square_model(args.crop_mode)
        learning_rate = 0.001
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate),
                  loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True))
    output.parent.mkdir(parents=True, exist_ok=True)
    checkpoint = tf.keras.callbacks.ModelCheckpoint(str(output), monitor="val_loss", save_best_only=True)
    training = batches(args.data_dir, train, args.seed, crop_mode=args.crop_mode)
    validation = batches(args.data_dir, validation, crop_mode=args.crop_mode)
    model.fit(training, validation_data=validation,
              epochs=args.epochs, shuffle=False, callbacks=[checkpoint], verbose=2)
    print(f"Best validation checkpoint: {output}")


if __name__ == "__main__":
    main()
