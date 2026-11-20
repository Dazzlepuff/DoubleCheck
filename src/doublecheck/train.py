"""Train the chess piece box detector on the local Kaggle dataset."""

import argparse
from math import ceil
from pathlib import Path

import numpy as np
import tensorflow as tf

from .data import image_splits, training_batches
from .detector import IMAGE_SIZE, TARGET_SHAPE, build_detector, detector_loss, encode_targets, hard_negative_loss
from .setup import DEFAULT_DATA_DIR


def detector_batches(directory, image_ids, batch_size, shuffle_seed=None):
    batches = training_batches(directory, image_size=IMAGE_SIZE, batch_size=batch_size,
                               image_ids=image_ids, shuffle_seed=shuffle_seed)

    def make_targets(batch):
        targets = tf.numpy_function(
            encode_targets, [batch["boxes"], batch["labels"], batch["mask"]], tf.float32
        )
        targets.set_shape((None, *TARGET_SHAPE))
        return batch["images"], targets

    return batches.map(make_targets).apply(
        tf.data.experimental.assert_cardinality(ceil(len(image_ids) / batch_size))
    ).prefetch(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--limit", type=int, help="Cap training and validation images for a smoke run")
    parser.add_argument("--output", type=Path, default=Path("models/chess-detector.keras"))
    parser.add_argument("--init-model", type=Path, help="Fine-tune a checkpoint with hard negatives")
    args = parser.parse_args()
    if args.epochs < 1 or args.batch_size < 1 or (args.limit is not None and args.limit < 1):
        parser.error("Epochs, batch size, and image limit must be positive")
    if args.seed < 0 or args.output.suffix != ".keras":
        parser.error("Use a nonnegative seed and a .keras output path")
    if args.init_model and args.init_model.resolve() == args.output.resolve():
        parser.error("Choose a separate output for the fine-tuned checkpoint")

    tf.keras.utils.set_random_seed(args.seed)
    tf.config.experimental.enable_op_determinism()
    train_ids, validation_ids, test_ids = image_splits(args.data_dir, seed=args.seed)
    if args.limit is not None:
        rng = np.random.default_rng(args.seed)
        train_ids, validation_ids = (
            tuple(rng.choice(ids, size=min(len(ids), args.limit), replace=False))
            for ids in (train_ids, validation_ids)
        )
    print(f"Training images: {len(train_ids)}, validation images: {len(validation_ids)}, "
          f"held-out test images: {len(test_ids)}", flush=True)

    training = detector_batches(args.data_dir, train_ids, args.batch_size, shuffle_seed=args.seed)
    validation = detector_batches(args.data_dir, validation_ids, args.batch_size)
    if args.init_model:
        model = tf.keras.models.load_model(args.init_model, compile=False)
        loss, learning_rate = hard_negative_loss, 0.0003
    else:
        model = build_detector()
        loss, learning_rate = detector_loss, 0.001
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=learning_rate), loss=loss)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    checkpoint = tf.keras.callbacks.ModelCheckpoint(str(args.output), monitor="val_loss",
                                                    save_best_only=True)
    model.fit(training, validation_data=validation, epochs=args.epochs,
              shuffle=False, callbacks=[checkpoint], verbose=2)
    print(f"Best validation checkpoint: {args.output}")


if __name__ == "__main__":
    main()
