"""Download the project's dataset and check that the environment is usable."""

import argparse
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import sys
import time


DATASET = "taroshg/chess-pieces-and-board-detection/versions/1"
DEFAULT_DATA_DIR = Path("data/chess-pieces-and-board-detection")
EXPECTED_IMAGES = 10_000


def check_environment():
    """Exercise the libraries, including Keras, rather than just import them."""
    import cv2
    import kagglehub
    import numpy as np
    from PIL import Image, ImageFont
    import tensorflow as tf

    image = np.zeros((8, 8, 3), dtype=np.uint8)
    assert cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).shape == (8, 8)
    assert Image.fromarray(image).size == (8, 8)
    ImageFont.load_default(size=16)
    model = tf.keras.Sequential([tf.keras.Input(shape=(2,)), tf.keras.layers.Dense(1)])
    result = model(tf.ones((1, 2)))
    if result.shape != (1, 1) or not bool(tf.reduce_all(tf.math.is_finite(result))):
        raise RuntimeError("TensorFlow/Keras smoke check failed")
    print(f"Python {sys.version.split()[0]}; TensorFlow {tf.__version__}; "
          f"OpenCV {cv2.__version__}; NumPy {np.__version__}; KaggleHub {kagglehub.__version__}")
    print("Environment checks passed.", flush=True)


def validate_dataset(directory, expected_images=EXPECTED_IMAGES):
    """Check completeness and the label schema used by the annotation viewer.

    Read the database without modifying it. Check every image filename against
    the labels, and decode one image; this is not an exhaustive image audit.
    """
    from PIL import Image

    directory = Path(directory).resolve()
    database = directory / "dataset.db"
    images = sorted((directory / "data").glob("*.png"))
    if not database.is_file():
        raise ValueError(f"Missing annotation database: {database}")
    if len(images) != expected_images:
        raise ValueError(f"Expected {expected_images} PNG images in {directory / 'data'}, "
                         f"found {len(images)}")
    try:
        image_ids = {int(image.stem) for image in images}
    except ValueError as exc:
        raise ValueError("Dataset image filenames must be numeric image IDs") from exc
    if len(image_ids) != expected_images:
        raise ValueError("Duplicate image IDs in dataset filenames")

    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
            raise ValueError("The annotation database failed its integrity check")
        # These queries also check that all columns required by the viewer exist.
        db.execute("SELECT img_id, piece_name, xmin, ymin, xmax, ymax FROM piece LIMIT 1")
        db.execute("SELECT img_id, square, x, y FROM board LIMIT 1")
        if not db.execute("SELECT 1 FROM piece LIMIT 1").fetchone():
            raise ValueError("The annotation database has no piece labels")
        board_ids = {row[0] for row in db.execute("SELECT DISTINCT img_id FROM board")}
        piece_ids = {row[0] for row in db.execute("SELECT DISTINCT img_id FROM piece")}
        if board_ids != image_ids or not piece_ids <= image_ids:
            raise ValueError("Image files and annotation image IDs do not match")
        invalid = db.execute(
            "SELECT img_id FROM board GROUP BY img_id "
            "HAVING COUNT(*) != 4 OR COUNT(DISTINCT square) != 4 LIMIT 1"
        ).fetchone()
        if invalid or db.execute(
            "SELECT 1 FROM board WHERE square IS NULL "
            "OR square NOT IN ('a1', 'a8', 'h1', 'h8') LIMIT 1"
        ).fetchone():
            raise ValueError("Each image must have four labeled board corners")

    with Image.open(images[0]) as image:
        image.load()
    print(f"Dataset checks passed: {len(images):,} images and SQLite annotations in {directory}")
    return directory


def download_dataset(directory, force=False):
    import kagglehub
    import requests

    directory = Path(directory).resolve()
    source_file = directory / ".doublecheck-source"
    if directory.is_dir() and not any(directory.iterdir()):
        directory.rmdir()
    if directory.exists():
        # Existing manual downloads can also be checked and reused. Only claim
        # a pinned version when this setup command recorded its provenance.
        if not source_file.exists():
            print("Using existing dataset; its download version has not been recorded.")
        elif source_file.read_text().strip() != DATASET:
            raise ValueError(f"Dataset version differs from {DATASET}; use a new --data-dir")
        if not force:
            return validate_dataset(directory)
        raise ValueError("To replace existing data, choose an empty --data-dir or move the old folder first")

    # Use KaggleHub's cache so an interrupted archive can resume on retry.
    # Keep it beside the destination: the final rename needs no second copy.
    cache_dir = directory.parent / f".{directory.name}-download"
    previous_cache = os.environ.get("KAGGLEHUB_CACHE")
    os.environ["KAGGLEHUB_CACHE"] = str(cache_dir)
    try:
        for attempt in range(3):
            try:
                print(f"Downloading {DATASET} to {directory} (attempt {attempt + 1}/3).", flush=True)
                downloaded = kagglehub.dataset_download(DATASET, force_download=force)
                break
            except requests.RequestException:
                if attempt == 2:
                    raise
                print("Connection interrupted; retrying with the partial archive preserved.", flush=True)
                time.sleep(5)
                force = False
    finally:
        if previous_cache is None:
            os.environ.pop("KAGGLEHUB_CACHE", None)
        else:
            os.environ["KAGGLEHUB_CACHE"] = previous_cache
    downloaded = validate_dataset(downloaded)
    downloaded.rename(directory)
    source_file.write_text(DATASET + "\n")
    print(f"Dataset ready in {directory}")
    return directory


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR,
                        help="Dataset location (relative to the current directory)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--skip-data", action="store_true", help="Check the environment only")
    mode.add_argument("--check-only", action="store_true", help="Validate local data without downloading")
    mode.add_argument("--force-download", action="store_true", help="Restart the temporary download cache")
    args = parser.parse_args(argv)
    try:
        check_environment()
        if args.check_only:
            validate_dataset(args.data_dir)
        elif not args.skip_data:
            download_dataset(args.data_dir, force=args.force_download)
    except Exception as exc:
        print(f"Setup failed: {exc}", file=sys.stderr)
        print("For Kaggle access errors, see the README authentication instructions. "
              "Interrupted downloads can be retried with the same command. "
              "Use --force-download to restart a corrupt temporary download; "
              "move existing invalid data aside before retrying.", file=sys.stderr)
        return 1
    print("Setup complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
