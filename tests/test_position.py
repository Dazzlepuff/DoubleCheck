import numpy as np

from doublecheck.data import CLASS_IDS
from doublecheck.position import algebraic_pieces, fen_placement, orient_corners, position_from_boxes
from doublecheck.squares import EMPTY, derived_labels, square_crops


def test_orient_and_write_algebraic_squares():
    corners = np.float32([(12, 9), (91, 19), (82, 90), (5, 81)])
    np.testing.assert_array_equal(orient_corners(corners[[2, 1, 0, 3]], (6, 80)), corners)
    board = np.full((8, 8), -1, dtype=np.int32)
    board[0, 4] = CLASS_IDS["black_king"]
    board[4, 4] = CLASS_IDS["white_pawn"]
    board[7, 0] = CLASS_IDS["white_rook"]
    assert algebraic_pieces(board) == "e8=k e4=P a1=R"
    assert fen_placement(board) == "4k3/8/8/8/4P3/8/8/R7"


def test_boxes_choose_highest_score_and_derive_ambiguous_cells():
    corners = np.float32([(0, 0), (80, 0), (80, 80), (0, 80)])
    boxes = np.float32([[0.16, 0.25, 0.22, 0.46], [0.16, 0.25, 0.22, 0.46],
                        [0.46, 0.5, 0.54, 0.7]])
    labels = np.array([0, 1, 2])
    board = position_from_boxes(boxes, labels, np.array([0.2, 0.9, 0.5]), (80, 80), corners)
    assert board[3, 1] == 1
    assert np.count_nonzero(board >= 0) == 2
    derived = derived_labels(boxes, labels, (80, 80), corners).reshape(8, 8)
    assert derived[3, 1] == -1
    assert derived[5, 3] == derived[5, 4] == -1
    assert derived[0, 0] == EMPTY


def test_square_crops_follow_rank_and_file_order():
    corners = np.float32([(16, 16), (144, 16), (144, 144), (16, 144)])
    image = np.zeros((160, 160, 3), dtype=np.uint8)
    image[16:32, 16:32] = 77
    image[128:144, 128:144] = 155
    crops = square_crops(image, corners)
    assert crops.shape == (64, 32, 32, 3)
    assert (crops[0, 16, 16] == 77).all()
    assert (crops[63, 16, 16] == 155).all()
