"""Contact sheets of a lap survey: per position s, the forward view and the two side views in a row (R10 survey).
    python sheets.py <render dir> <out dir> [positions per sheet]"""
import re, sys
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw

def main(src, out, per="4"):
    src, out, per = Path(src), Path(out), int(per)
    out.mkdir(parents=True, exist_ok=True)
    rows = defaultdict(dict)
    for p in sorted(src.glob("*.png")):
        m = re.match(r"(drive|pit|pitside)_(\d+)(?:_(\w))?$", p.stem)
        if m:
            rows[(m[1], int(m[2]))][m[3] or "F"] = p
    keys = sorted(rows)
    W, H = 480, 270
    for k in range(0, len(keys), per):
        ks = keys[k:k + per]
        cols = max(len(rows[x]) for x in ks)
        sheet = Image.new("RGB", (W * 3, H * len(ks)), "black")
        d = ImageDraw.Draw(sheet)
        for r, key in enumerate(ks):
            for c, tag in enumerate(sorted(rows[key], key=lambda t: {"L": 0, "F": 1, "R": 2, "a": 0, "b": 2}.get(t, 1))):
                im = Image.open(rows[key][tag]).convert("RGB").resize((W, H))
                sheet.paste(im, (c * W, r * H))
                d.text((c * W + 6, r * H + 4), f"{key[0]} {key[1]} {tag}", fill="yellow")
        sheet.save(out / f"{ks[0][0]}_{ks[0][1]:05d}.jpg", quality=85)

if __name__ == "__main__":
    main(*sys.argv[1:])
