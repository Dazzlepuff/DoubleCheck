from contextlib import closing
import sqlite3

import numpy as np
import tensorflow as tf

from doublecheck.data import image_splits
from doublecheck.detector import (
    GRID_SIZE, build_detector, decode_detections, detector_loss, encode_targets, hard_negative_loss,
)


def test_split_keeps_id_blocks_together(tmp_path):
    with closing(sqlite3.connect(tmp_path / "dataset.db")) as db, db:
        db.execute("CREATE TABLE board (img_id)")
        ids = [100 * block + offset for block in range(10) for offset in range(2)]
        db.executemany("INSERT INTO board VALUES (?)", [(image_id,) for image_id in reversed(ids)])

    splits = image_splits(tmp_path)
    assert splits == image_splits(tmp_path)
    assert [len(split) for split in splits] == [16, 2, 2]
    assert sorted(image_id for split in splits for image_id in split) == ids
    for split in splits:
        assert all((image_id ^ 1) in split for image_id in split)


def test_encoder_keeps_pieces_in_the_same_cell_and_ignores_padding():
    sizes = np.array([[0.02, 0.03], [0.03, 0.05], [0.05, 0.07], [0.08, 0.1]])
    boxes = np.concatenate((0.51 - sizes / 2, 0.51 + sizes / 2), axis=1)
    boxes = np.vstack((boxes, np.zeros(4)))[None].astype(np.float32)
    targets = encode_targets(boxes, np.array([[0, 1, 2, 3, -1]]),
                             np.array([[True, True, True, True, False]]))
    assert targets[..., 0].sum() == 4
    cell = int(0.51 * GRID_SIZE)
    np.testing.assert_array_equal(np.sort(targets[0, cell, cell, :, 5]), [0, 1, 2, 3])


def test_loss_and_decoding_use_the_encoded_coordinates():
    box = np.float32([0.13, 0.07, 0.205, 0.15])
    targets = encode_targets(box.reshape(1, 1, 4), np.array([[3]]), np.array([[True]]))
    predictions = np.zeros(build_detector().output_shape[1:], dtype=np.float32)[None]
    index = tuple(np.argwhere(targets[..., 0] == 1)[0])
    offset = targets[index][1:3]
    predictions[..., 0] = -10
    predictions[index][0] = 10
    predictions[index][1:3] = np.log(offset / (1 - offset))
    predictions[index][3:5] = targets[index][3:5]
    predictions[index][5 + 3] = 10
    predictions = tf.convert_to_tensor(predictions)
    assert detector_loss(targets, predictions).numpy() < 0.01
    assert np.isfinite(detector_loss(np.zeros_like(targets), predictions).numpy())
    detections = decode_detections(predictions)
    assert detections["valid_detections"][0].numpy() == 1
    assert detections["labels"][0, 0].numpy() == 3
    np.testing.assert_allclose(detections["boxes"][0, 0].numpy(), box, atol=1e-6)


def test_hard_negative_loss_penalizes_a_confident_background_box():
    targets = encode_targets(np.empty((1, 0, 4)), np.empty((1, 0)), np.empty((1, 0), dtype=bool))
    predictions = np.zeros(build_detector().output_shape[1:], dtype=np.float32)[None]
    predictions[..., 0] = -10
    clean = hard_negative_loss(targets, predictions).numpy()
    predictions[0, 0, 0, 0, 0] = 10
    assert hard_negative_loss(targets, predictions).numpy() > clean + 1
