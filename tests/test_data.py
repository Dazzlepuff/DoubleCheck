from contextlib import closing
import sqlite3

import numpy as np
from PIL import Image

from doublecheck.data import PIECE_CLASSES, training_batches


def test_batches_resize_clip_and_pad_in_stable_order(tmp_path):
    images = tmp_path / "data"
    images.mkdir()
    for image_id in (0, 1, 2):
        Image.new("RGB", (24, 16), (255, 128, 0)).save(images / f"{image_id}.png")

    with closing(sqlite3.connect(tmp_path / "dataset.db")) as db, db:
        db.executescript("""
            CREATE TABLE board (img_id);
            CREATE TABLE piece (img_id, piece_name, xmin, ymin, xmax, ymax);
            INSERT INTO board VALUES (2), (0), (1), (0);
            INSERT INTO piece VALUES
                (1, 'white_Bishop.001', -0.1, 0.25, 0.5, 1.02),
                (0, 'white_Bishop', 0.1, 0.2, 0.3, 0.4),
                (0, 'black_King', 0.5, 0.5, 0.75, 0.75);
        """)

    dataset = training_batches(tmp_path, image_size=16)
    batch, last_batch = list(dataset.as_numpy_iterator())
    np.testing.assert_array_equal(batch["image_id"], [0, 1])
    assert batch["images"].shape == (2, 16, 16, 3)
    assert batch["images"].dtype == np.float32
    np.testing.assert_allclose(batch["images"][0, 8, 8], [1, 128 / 255, 0])
    np.testing.assert_allclose(batch["boxes"][0, 1], [0.1, 0.2, 0.3, 0.4])
    np.testing.assert_allclose(batch["boxes"][1], [[0, 0.25, 0.5, 1], [0, 0, 0, 0]])

    bishop = PIECE_CLASSES.index("white_bishop")
    king = PIECE_CLASSES.index("black_king")
    np.testing.assert_array_equal(batch["labels"], [[king, bishop], [bishop, -1]])
    np.testing.assert_array_equal(batch["mask"], [[True, True], [True, False]])
    np.testing.assert_array_equal(last_batch["image_id"], [2])
    assert last_batch["boxes"].shape == (1, 0, 4)
    assert last_batch["mask"].shape == (1, 0)

    repeated = next(dataset.as_numpy_iterator())
    for key in batch:
        np.testing.assert_array_equal(repeated[key], batch[key])
