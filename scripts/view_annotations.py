"""Show one dataset image with its piece boxes and board corners."""

import argparse
from contextlib import closing
import sqlite3
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("image", type=Path)
    parser.add_argument("image_id", type=int, help="The image's img_id in dataset.db")
    parser.add_argument("--save", type=Path, help="Save the result instead of opening it")
    args = parser.parse_args()

    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        pieces = db.execute(
            "SELECT piece_name, xmin, ymin, xmax, ymax FROM piece WHERE img_id = ?",
            (args.image_id,),
        ).fetchall()
        corners = db.execute(
            "SELECT square, x, y FROM board WHERE img_id = ?",
            (args.image_id,),
        ).fetchall()

    if not pieces and not corners:
        parser.error(f"No annotations found for image ID {args.image_id}")

    with Image.open(args.image) as source:
        image = source.convert("RGB")
    width, height = image.size
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=16)

    for name, xmin, ymin, xmax, ymax in pieces:
        # Piece boxes use normalized image coordinates.
        box = (xmin * width, ymin * height, xmax * width, ymax * height)
        draw.rectangle(box, outline="lime", width=3)
        draw.text(box[:2], name, fill="lime", font=font,
                  stroke_width=1, stroke_fill="black")

    # Board corners use normalized coordinates with Y pointing upward.
    points = {square: (x * width, (1 - y) * height) for square, x, y in corners}
    order = ("a1", "a8", "h8", "h1", "a1")
    if all(square in points for square in order):
        draw.line([points[square] for square in order], fill="cyan", width=3)
    for square, (x, y) in points.items():
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill="cyan")
        draw.text((x + 6, y + 6), square, fill="cyan", font=font,
                  stroke_width=1, stroke_fill="black")

    print(f"Image {args.image_id}: {len(pieces)} pieces, {len(corners)} board corners")
    if args.save:
        image.save(args.save)
    else:
        image.show()


if __name__ == "__main__":
    main()
