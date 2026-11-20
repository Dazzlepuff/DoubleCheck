import numpy as np

from doublecheck.evaluate import average_precision, match_detections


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
