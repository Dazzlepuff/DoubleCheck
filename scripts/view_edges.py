"""Save an edge map, a board preview, or a straightened board image."""

import argparse
from math import pi

import cv2
import numpy as np

if __package__:
    from .board_detection import board_grid, estimate_board, warp_board
else:
    from board_detection import board_grid, estimate_board, warp_board


def find_lines(edges):
    lines = cv2.HoughLinesP(
        edges, 1, pi / 180, threshold=50, minLineLength=40, maxLineGap=10
    )
    return () if lines is None else lines.reshape(-1, 2, 2)


def draw_lines(image, segments):
    for start, end in segments:
        cv2.line(image, tuple(start), tuple(end), (0, 0, 255), 2, cv2.LINE_AA)
    return image


def draw_grid(image, intersections, light):
    grid = intersections.round().astype(np.int32)
    shade = image.copy()
    for row, col in np.ndindex(light.shape):
        tile = np.array([
            grid[row, col], grid[row, col + 1], grid[row + 1, col + 1], grid[row + 1, col]
        ])
        color = (255, 255, 255) if light[row, col] else (0, 0, 0)
        cv2.fillConvexPoly(shade, tile, color)
    result = cv2.addWeighted(image, 0.7, shade, 0.3, 0)
    lines = np.concatenate((grid, grid.transpose(1, 0, 2)))
    cv2.polylines(result, lines, False, (0, 255, 0), 1, cv2.LINE_AA)
    return result


def draw_board(image, corners, segments):
    corners = corners.round().astype(np.int32)
    draw_lines(image, segments)
    cv2.polylines(image, [corners], True, (0, 255, 0), 2, cv2.LINE_AA)
    for corner in corners:
        cv2.circle(image, tuple(corner), 5, (0, 255, 255), -1)
    print(f"Kept {len(segments)} lines. Corners (x, y): {corners.tolist()}")
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", help="Path to the input image")
    parser.add_argument("output", help="Path to save the result as a PNG")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--lines", dest="mode", action="store_const", const="lines",
                       help="Draw all candidate lines")
    modes.add_argument("--board", dest="mode", action="store_const", const="board",
                       help="Draw filtered lines and estimated corners")
    modes.add_argument("--grid", dest="mode", action="store_const", const="grid",
                       help="Draw all 64 squares with light and dark shading")
    parser.add_argument("--warp", action="store_true",
                        help="Straighten the board with a one-square margin, optionally with an overlay")
    args = parser.parse_args()

    gray = cv2.imread(args.image, cv2.IMREAD_GRAYSCALE)
    if gray is None:
        parser.error(f"Could not read image: {args.image}")

    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    result = edges
    if args.mode or args.warp:
        image = cv2.imread(args.image, cv2.IMREAD_COLOR)
        if image is None:
            parser.error(f"Could not read image: {args.image}")
        segments = find_lines(edges)
        if args.mode != "lines" or args.warp:
            board = estimate_board(gray, edges, segments)
            if board is None:
                parser.exit(1, "Could not estimate the board corners.\n")
            corners, segments = board

        result = image
        if args.mode == "lines":
            result = draw_lines(image, segments)
        elif args.mode == "grid":
            intersections, light = board_grid(gray, corners)
            result = draw_grid(image, intersections, light)
        elif args.mode == "board":
            result = draw_board(image, corners, segments)
        if args.warp:
            result = warp_board(result, corners)

    try:
        saved = cv2.imwrite(args.output, result)
    except cv2.error:
        saved = False
    if not saved:
        parser.error(f"Could not save result: {args.output}")


if __name__ == "__main__":
    main()
