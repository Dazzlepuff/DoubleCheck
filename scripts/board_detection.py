"""Estimate the playable board from visible squares and straight segments."""

from math import pi

import cv2
import numpy as np


UNIT_SQUARE = np.float32([(0, 0), (1, 0), (1, 1), (0, 1)])
BOARD_CORNERS = 8 * UNIT_SQUARE
SAMPLE_OFFSETS = np.float32([(0.23, 0.23), (0.77, 0.23), (0.23, 0.77), (0.77, 0.77)])


def canny_edges(gray):
    return cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 50, 150)


def find_lines(edges):
    lines = cv2.HoughLinesP(
        edges, 1, pi / 180, threshold=50, minLineLength=40, maxLineGap=10
    )
    return () if lines is None else lines.reshape(-1, 2, 2)


def project(points, transform):
    return cv2.perspectiveTransform(points.reshape(-1, 1, 2), transform).reshape(points.shape)


def warp_board(image, corners):
    """Straighten the board with one square of image margin on each side."""
    square_size = 64
    size = 10 * square_size
    target = BOARD_CORNERS * square_size + square_size
    transform = cv2.getPerspectiveTransform(corners, target)
    return cv2.warpPerspective(image, transform, (size, size))


def square_candidates(edges):
    height, width = edges.shape
    scale = min(height, width) / 1000
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    squares = []
    for contour in contours:
        quad = cv2.approxPolyDP(contour, 0.04 * cv2.arcLength(contour, True), True)
        if len(quad) != 4 or not cv2.isContourConvex(quad):
            continue
        if not 60 * scale**2 < cv2.contourArea(quad) < height * width / 125:
            continue
        corners = quad.reshape(4, 2).astype(np.float32)
        sides = np.linalg.norm(corners - np.roll(corners, 1, axis=0), axis=1)
        if sides.min() < 6 * scale or sides.max() > 6 * sides.min():
            continue
        squares.append(corners)
    return np.asarray(squares, dtype=np.float32)


def fit_grid(seed, squares, affine_seed=False):
    """Use one square for the initial grid and refine it with nearby squares."""
    if affine_seed:
        # A small contour can exaggerate perspective when projected across eight cells.
        points = np.column_stack((seed, np.ones(4)))
        affine, _, _, _ = np.linalg.lstsq(points, UNIT_SQUARE, rcond=None)
        transform = np.vstack((affine.T, [0, 0, 1]))
    else:
        transform = cv2.getPerspectiveTransform(seed, UNIT_SQUARE)
    for tolerance in (0.28, 0.24):
        projected = project(squares, transform)
        rounded = projected.round()
        origins = rounded.min(axis=1)
        extent = rounded.max(axis=1) - origins
        error = np.abs(projected - rounded).max(axis=(1, 2))
        # A usable contour has four different corners of the same grid cell.
        corner_offsets = rounded - origins[:, None]
        corner_codes = corner_offsets @ np.float32([1, 2])
        unique = (np.diff(np.sort(corner_codes, axis=1), axis=1) > 0).all(axis=1)
        matches = (error < tolerance) & (extent == 1).all(axis=1) & unique
        matches &= (np.abs(origins) <= 7).all(axis=1)
        best = {}
        for index in np.argsort(error):
            if matches[index]:
                best.setdefault(tuple(origins[index]), index)
        if len(best) < 3:
            return None
        indices = list(best.values())
        transform, _ = cv2.findHomography(
            squares[indices].reshape(-1, 2), rounded[indices].reshape(-1, 2)
        )
        if transform is None:
            return None
    return transform, np.float32(list(best))


def cell_brightness(gray, grid_to_image, rows, cols):
    samples = np.stack((cols, rows), axis=-1).astype(np.float32)[:, :, None] + SAMPLE_OFFSETS
    pixels = project(samples, grid_to_image)
    height = rows.shape[0]
    values = cv2.remap(
        gray, pixels[..., 0].reshape(height, -1), pixels[..., 1].reshape(height, -1), cv2.INTER_LINEAR
    ).reshape(samples.shape[:-1])
    return np.median(values, axis=2)


def board_grid(gray, corners):
    """Return the 9-by-9 intersections and a mask of light squares."""
    grid_to_image = cv2.getPerspectiveTransform(BOARD_CORNERS, corners)
    rows, cols = np.mgrid[0:9, 0:9]
    points = np.stack((cols, rows), axis=-1).astype(np.float32)
    intersections = project(points, grid_to_image)

    rows, cols = rows[:8, :8], cols[:8, :8]
    brightness = cell_brightness(gray, grid_to_image, rows, cols)
    even = (rows + cols) % 2 == 0
    light = even == (np.median(brightness[even]) >= np.median(brightness[~even]))
    return intersections, light


def board_positions(gray, grid_to_image, cells):
    """Find where an 8-by-8 checker pattern fits on the estimated grid."""
    rows, cols = np.mgrid[-7:8, -7:8]
    brightness = cell_brightness(gray, grid_to_image, rows, cols)
    even = (rows[:8, :8] + cols[:8, :8]) % 2 == 0
    for row in range(8):
        for col in range(8):
            origin = np.float32([col - 7, row - 7])
            inside = ((cells >= origin) & (cells < origin + 8)).all(axis=1)
            if inside.sum() < 3:
                continue
            corners = project(BOARD_CORNERS + origin, grid_to_image)
            if not cv2.isContourConvex(corners) or cv2.contourArea(corners) < gray.size * 0.005:
                continue
            if (corners < 0).any() or (corners >= gray.shape[::-1]).any():
                continue
            values = brightness[row:row + 8, col:col + 8]
            first, second = np.median(values[even]), np.median(values[~even])
            contrast = abs(first - second)
            if contrast < 18:
                continue
            midpoint = (first + second) / 2
            agreement = np.mean((values > midpoint) == (even == (first > second)))
            if agreement >= 0.70:
                yield contrast * (agreement - 0.5), origin, corners


def filter_segments(segments, image_to_grid, origin):
    points = project(segments.astype(np.float32), image_to_grid) - origin
    inside = ((points >= -0.25) & (points <= 8.25)).all(axis=(1, 2))
    start, end = points[:, 0], points[:, 1]
    line = np.round((start + end) / 2)
    on_line = np.maximum(np.abs(start - line), np.abs(end - line)) < 0.18
    supported_axes = on_line & (np.abs(start - end)[:, ::-1] > 0.5)
    keep = inside & supported_axes.any(axis=1)
    return segments[keep], supported_axes[keep], line[keep]


def refine_corners(segments, axes, lines, shape):
    """Fit a perspective transform using the grid coordinate of each line."""
    size = np.float64(shape[::-1])
    rows, columns = np.nonzero(axes)
    coordinates = np.repeat(lines[rows, columns], 2)
    x, y = (segments[rows].reshape(-1, 2) / size).T
    ones = np.ones(len(x))
    xy = np.column_stack((x, y, ones))
    system = np.zeros((len(x), 8))
    axis = np.repeat(columns, 2)
    # Each endpoint supplies one grid coordinate, either a row or a column.
    system[axis == 0, :3] = xy[axis == 0]
    system[axis == 1, 3:6] = xy[axis == 1]
    system[:, 6:] = -coordinates[:, None] * xy[:, :2]
    coefficients, _, rank, _ = np.linalg.lstsq(system, coordinates, rcond=None)
    if rank < 8:
        return None

    transform = np.append(coefficients, 1).reshape(3, 3)
    invertible, inverse = cv2.invert(transform)
    if not invertible:
        return None
    return (project(BOARD_CORNERS, inverse) * size).astype(np.float32)


def find_board_fit(gray, squares, segments, affine_seed=False):
    best = None
    best_score = 0
    for seed in squares:
        grid = fit_grid(seed, squares, affine_seed)
        if grid is None:
            continue
        image_to_grid, cells = grid
        invertible, grid_to_image = cv2.invert(image_to_grid)
        if not invertible:
            continue
        for score, origin, corners in board_positions(gray, grid_to_image, cells):
            filtered, axes, lines = filter_segments(segments, image_to_grid, origin)
            if (axes.sum(axis=0) < 2).any():
                continue
            score += 0.5 * min(len(filtered), 32)
            if score > best_score:
                best = corners, filtered, axes, lines
                best_score = score
    return best


def estimate_board(gray, edges, segments):
    if len(segments) < 4:
        return None

    squares = square_candidates(edges)
    best = find_board_fit(gray, squares, segments)
    if best is None:
        best = find_board_fit(gray, squares, segments, affine_seed=True)
    if best is None:
        # Close small breaks in square outlines while keeping the original Hough segments.
        closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, np.ones((3, 3), dtype=np.uint8))
        best = find_board_fit(gray, square_candidates(closed), segments)
    if best is None:
        return None

    corners, filtered, axes, lines = best
    refined = refine_corners(filtered, axes, lines, gray.shape)
    # Ignore large shifts from the initial grid fit.
    if refined is not None and cv2.isContourConvex(refined):
        image_to_grid = cv2.getPerspectiveTransform(corners, BOARD_CORNERS)
        shift = np.abs(project(refined, image_to_grid) - BOARD_CORNERS)
        in_image = (refined >= 0).all() and (refined < gray.shape[::-1]).all()
        if (shift < 0.65).all() and in_image:
            image_to_grid = cv2.getPerspectiveTransform(refined, BOARD_CORNERS)
            refined_lines, axes, _ = filter_segments(segments, image_to_grid, np.zeros(2))
            if (axes.sum(axis=0) >= 2).all():
                return refined, refined_lines
    return corners, filtered
