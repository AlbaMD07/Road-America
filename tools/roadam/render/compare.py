"""Before / after pairs of the same views (R10 visual audit): each row is one view, before on the left, after on the
right, labelled.  Views are named by file stem (e.g. drive_03840_L, pitside_00420_a).

    python compare.py <before dir> <after dir> <out jpg> <stem> [<stem> ...]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

W, H = 640, 360


def main(before, after, out, *stems):
    before, after = Path(before), Path(after)
    sheet = Image.new("RGB", (2 * W, H * len(stems)), "black")
    d = ImageDraw.Draw(sheet)
    for r, s in enumerate(stems):
        for c, (tag, src) in enumerate((("before", before), ("after", after))):
            p = src / f"{s}.png"
            if p.exists():
                sheet.paste(Image.open(p).convert("RGB").resize((W, H)), (c * W, r * H))
            d.text((c * W + 6, r * H + 4), f"{s} {tag}" + ("" if p.exists() else " (missing)"), fill="yellow")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=85)


if __name__ == "__main__":
    main(*sys.argv[1:])
