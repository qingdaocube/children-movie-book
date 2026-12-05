"""Create a full-page A4 poster cover and optionally prepend it to a book."""
import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("poster", type=Path)
    parser.add_argument("cover", type=Path)
    parser.add_argument("--book", type=Path)
    parser.add_argument("--combined", type=Path)
    args = parser.parse_args()
    if bool(args.book) != bool(args.combined):
        parser.error("Supply --book and --combined together.")
    outputs = [args.cover] + ([args.combined] if args.book else [])
    if len({p.resolve() for p in outputs}) != len(outputs) or any(p.exists() for p in outputs):
        parser.error("Choose distinct, unused output filenames.")

    stream = BytesIO()
    canvas = Canvas(stream, pagesize=A4)
    canvas.setTitle(args.cover.stem)
    with Image.open(args.poster) as src:
        poster = ImageOps.exif_transpose(src).convert("RGB")
        w, h = A4
        scale = max(w / poster.width, h / poster.height)
        pw, ph = poster.width * scale, poster.height * scale
        canvas.drawImage(ImageReader(poster), (w-pw)/2, (h-ph)/2, pw, ph)
    canvas.showPage()
    canvas.save()
    cover = stream.getvalue()
    if args.book:
        writer = PdfWriter()
        writer.append(PdfReader(BytesIO(cover)))
        writer.append(str(args.book))
    with args.cover.open("xb") as output:
        output.write(cover)
    if args.book:
        with args.combined.open("xb") as output:
            writer.write(output)


if __name__ == "__main__":
    main()
