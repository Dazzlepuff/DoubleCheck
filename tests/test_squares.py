import numpy as np

from doublecheck.data import PIECE_CLASSES
from doublecheck.squares import (
    EMPTY,
    split_square_labels,
    build_occupancy_model,
    build_piece_model,
)


def test_split_square_labels():
    labels = np.array([EMPTY, 3, 7, -1, EMPTY, 0])

    occupancy, pieces = split_square_labels(labels)

    np.testing.assert_array_equal(
        occupancy, [0, 1, 1, -1, 0, 1]
    )
    np.testing.assert_array_equal(
        pieces, [-1, 3, 7, -1, -1, 0]
    )

    assert np.all(pieces[pieces >= 0] < len(PIECE_CLASSES))


def test_separate_square_models():
    occupancy_model = build_occupancy_model()
    piece_model = build_piece_model()

    assert occupancy_model.input_shape == (None, 64, 64, 4)
    assert occupancy_model.output_shape == (None, 2)

    assert piece_model.input_shape == (None, 64, 64, 4)
    assert piece_model.output_shape == (None, 12)