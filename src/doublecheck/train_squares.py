"""Train a small square classifier using approximate square labels."""

import argparse
from math import ceil
from pathlib import Path

import numpy as np
import tensorflow as tf

from .data import image_splits
from .setup import DEFAULT_DATA_DIR
from .squares import (CROP_CHECKPOINTS, CROP_SHAPES, EMPTY, build_square_model, build_occupancy_model, build_piece_model, load_square_model, square_examples)

def batches(directory, ids, shuffle_seed=None, *, crop_mode="legacy", task="combined"):
    # Load square crops and their labels from the selected board images.
    dataset = tf.data.Dataset.from_generator(
        lambda: square_examples(directory, ids, crop_mode),
        output_signature=(
            tf.TensorSpec((64, *CROP_SHAPES[crop_mode]), tf.uint8),
            tf.TensorSpec((64,), tf.int32),
        ),
    ).unbatch()

    # Shuffle training examples when a seed is provided.
    if shuffle_seed is not None:
        dataset = dataset.shuffle(4096, seed=shuffle_seed)

    def weights(crops, labels):
        if task == "occupancy":
            # Convert labels into binary classes: 0 = empty, 1 = occupied.
            targets = tf.where(labels == EMPTY, 0, 1)

            # Ignore unknown labels and give empty squares a lower weight.
            sample_weights = tf.where(
                labels < 0, 0.0,
                tf.where(labels == EMPTY, 0.45, 1.0),
            )

        elif task == "piece":
            # Keep the original piece labels (0-11) for occupied squares.
            targets = tf.where(
                (labels >= 0) & (labels != EMPTY),
                labels,
                0,
            )

            # Train only on occupied squares; ignore empty and unknown squares.
            sample_weights = tf.cast(
                (labels >= 0) & (labels != EMPTY),
                tf.float32,
            )

        else:
            # Keep piece labels (0-11) and use EMPTY (12) for empty squares.
            # Unknown labels use a placeholder because their sample weight is zero.
            targets = tf.where(labels >= 0, labels, 0)

            # Ignore unknown labels and give empty squares a lower weight.
            sample_weights = tf.where(
                labels < 0, 0.0,
                tf.where(labels == EMPTY, 0.45, 1.0),
            )

        # Return the image crops, training labels, and sample weights.
        return crops, targets, sample_weights

    # Group examples into batches, verify the expected batch count, and prefetch the next batch to improve training performance.
    return dataset.batch(128).map(weights).apply(
        tf.data.experimental.assert_cardinality(
            ceil(len(ids) * 64 / 128)
        )
    ).prefetch(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--limit", type=int, help="Limit training boards for a pilot run")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--crop-mode", choices=CROP_SHAPES, default="legacy")
    parser.add_argument("--task", choices=["combined", "occupancy", "piece"], default="combined", help="Choose which square classifier to train")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--init-model", type=Path, help="Continue training a square classifier")
    args = parser.parse_args()

    # Select a separate default checkpoint for each training task.
    if args.task == "combined":
        default = Path("models/chess-squares.keras") if args.crop_mode == "legacy" else CROP_CHECKPOINTS[args.crop_mode]
    elif args.task == "occupancy":
        default = Path(f"models/chess-occupancy-{args.crop_mode}.keras")
    else:
        default = Path(f"models/chess-piece-{args.crop_mode}.keras")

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
    
    # Added functionality to separate square labels into occupancy and piece labels for training the two classifiers.
    if args.task == "combined":
        if args.init_model:
            try:
                model = load_square_model(args.init_model, args.crop_mode)
            except ValueError as exc:
                parser.error(str(exc))
            learning_rate = 0.0005
        else:
            model = build_square_model(args.crop_mode)
            learning_rate = 0.001
    elif args.task == "occupancy":
        if args.init_model:
            parser.error("--init-model is currently only supported for combined training")
        model = build_occupancy_model(args.crop_mode)
        learning_rate = 0.001
    else:  # piece
        if args.init_model:
            parser.error("--init-model is currently only supported for combined training")
        model = build_piece_model(args.crop_mode)
        learning_rate = 0.001

        
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate),
                  loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True))
    output.parent.mkdir(parents=True, exist_ok=True)
    checkpoint = tf.keras.callbacks.ModelCheckpoint(str(output), monitor="val_loss", save_best_only=True)

    # Pass the selected training task to both datasets so labels and sample weights match the chosen classifier.
    training = batches(
        args.data_dir, train, args.seed,
        crop_mode=args.crop_mode, task=args.task
    )
    validation = batches(
        args.data_dir, validation,
        crop_mode=args.crop_mode, task=args.task
    )

    model.fit(training, validation_data=validation,
              epochs=args.epochs, shuffle=False, callbacks=[checkpoint], verbose=2)
    print(f"Best validation checkpoint: {output}")


if __name__ == "__main__":
    main()
