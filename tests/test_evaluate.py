import numpy as np

from doublecheck.evaluate import average_precision, match_detections, placement_counts


def test_matching_requires_class_overlap_and_unique_truth():
    truth = np.array([[0, 0, 1, 1], [0, 0, 0.3, 0.3]])
    boxes = np.array([truth[0], truth[0], truth[0], [0, 0, 0.1, 0.1]])
    scores = np.array([0.7, 0.8, 0.9, 0.6])
    labels = np.array([0, 0, 1, 1])
    matches = match_detections(boxes, labels, scores, truth, np.array([0, 1]))
    np.testing.assert_array_equal(matches, [False, True, False, False])
    assert average_precision(scores[labels == 0], matches[labels == 0], 1) == 1.0
    assert average_precision(scores[labels == 1], matches[labels == 1], 1) == 0.0


def test_average_precision_penalizes_a_high_scoring_false_positive():
    assert average_precision(np.array([0.9, 0.8]), np.array([False, True]), 1) == 0.5


def test_position_counts_ignore_unknowns_and_require_every_square_for_exact_match():
    expected = np.array([3, -1, 1])
    predictions = np.array([[3, -1, 4], [3, -1, 1], [2, 0, 1]])
    known = np.array([True, True, False])
    occupied = known & (expected >= 0)
    np.testing.assert_array_equal(placement_counts(predictions, expected, known, occupied),
                                  [[2, 1, 1, 0], [2, 1, 1, 0], [0, 0, 2, 0]])
    known[:] = True
    counts = placement_counts(predictions, expected, known, expected >= 0)
    np.testing.assert_array_equal(counts[:, 3], [0, 1, 0])
