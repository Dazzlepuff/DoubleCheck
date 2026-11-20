import numpy as np

from doublecheck.data import CLASS_IDS
from doublecheck.position import algebraic_pieces, fen_placement, orient_corners, position_from_boxes
from doublecheck.squares import EMPTY, _letterbox, derived_labels, square_crops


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


def test_top_down_photo_crop_keeps_target_and_excludes_neighbor_center():
    corners = np.float32([(16, 16), (144, 16), (144, 144), (16, 144)])
    photo = np.zeros((160, 160, 3), dtype=np.uint8)
    photo[22:26, 22:26, 1] = 255
    photo[38:42, 22:26, 0] = 255
    crops = square_crops(photo, corners, crop_mode="photo64")
    assert crops.shape == (64, 64, 64, 4)
    assert crops[0, 32, 32, 1] == crops[0, 32, 32, 3] == 255
    assert not crops[0, ..., 0].any()
    warped = square_crops(photo, corners, crop_mode="warp64")
    assert warped.shape == crops.shape
    assert (warped[:, 16:48, 16:48, 3] == 255).all()
    assert np.count_nonzero(warped[0, ..., 3]) == 32 * 32


def test_angled_crop_preserves_room_above_target_square():
    corners = np.float32([(16, 60), (144, 60), (144, 100), (16, 100)])
    photo = np.zeros((120, 160, 3), dtype=np.uint8)
    photo[49:55, 22:26, 0] = 255
    crop = square_crops(photo, corners, crop_mode="photo64")[0]
    piece_rows, _ = np.where(crop[..., 0] > 200)
    target_rows, _ = np.where(crop[..., 3] == 255)
    assert piece_rows.size and piece_rows.max() < target_rows.min()


def test_letterbox_preserves_aspect_ratio_and_mask_alignment():
    photo = np.full((80, 40, 3), 127, dtype=np.uint8)
    mask = np.full((80, 40), 255, dtype=np.uint8)
    crop = _letterbox(photo, mask)
    assert (crop[:, 16:48, :3] == 127).all()
    assert (crop[:, 16:48, 3] == 255).all()
    assert not crop[:, :16].any() and not crop[:, 48:].any()


def test_letterbox_puts_vertical_padding_above_crop():
    photo = np.full((40, 80, 3), 127, dtype=np.uint8)
    mask = np.full((40, 80), 255, dtype=np.uint8)
    crop = _letterbox(photo, mask)
    assert not crop[:32].any()
    assert (crop[32:, :, :3] == 127).all()
    assert (crop[32:, :, 3] == 255).all()
