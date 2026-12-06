"""MotorLand Aragón's menu pictures and flags, as PNGs for kuwaitpkg.ui_art.apply (private: uses Fenryr's art).

    . tools/roadam/env.sh && cd vendor/kuwait-f1-mod/tools/package && \
        $PY <repo>/tools/roadam/career/menu_art.py make <out dir>
    ... menu_art.py apply <pkg dir> <art dir> <out pkg dir> [--tag <t>]       (the build stage; writes a package)

Why: every package so far carries route4's load-test placeholders: the KUWAIT flag on flag_circle /
flag_rectangle / flag_rectangle_small and "TEST H11 - Kuwait (317 gates) / private load test - kuwaitc" on
preview_background, preview_scene_1..3, preview_small and session_image.  KMT's own art (kuwaitpkg.ui_art.make)
can't be reused: it draws on a private Esri aerial of Kuwait with Kuwait's projection, title and flag.

`make` writes one PNG per route4.IMAGE_SPEC key at its size:
  flag_rectangle(_small), flag_circle   Spain (the Track row's nationality, as stock tracks show their country):
                                        red / yellow / red, the yellow band twice as tall (civil flag, no arms)
  preview_background                    the user's hilltop photo (0.46) with the title block: Spanish flag +
                                        SPAIN, MOTORLAND ARAGÓN, Aragón's flag (four red bars on yellow), stats
  preview_small                         the hilltop photo without text (the game writes its own text over it)
  preview_scene_1                       the user's golden-hour kerb photo
  preview_scene_2                       the user's esses picture (was the turn-number map, layout(): kept, unused)
  preview_scene_3                       Fenryr's loading render (ui/gp/bgr00.jpg: the start gantry)
  session_image                         the kerb photo, cropped to 848 x 356
spline / spline_large stay route4's (drawn from the package's own geometry; nothing of Kuwait in them).
Colours are not graded down (CLAUDE.md: never desaturate).

`apply` = kuwaitpkg.ui_art.apply on the package (every IMAGE_SPEC key that has a PNG), written to a new folder.
Run it on the build package (roadame) before tools/roadam/shipcode.py.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
FN = ROOT / "third_party_private/ra_ac"
GD = ROOT / "work/ra_v1/gamedata"
TRACK = json.loads((ROOT / "tracks/road_america/track.json").read_text())
FONT_DIR = Path("/usr/share/fonts/opentype/inter")
# 0.46 (the user, 19 Nov: "I prefer beautiful pictures", not the turn-number map): the user's own three pictures,
# private like Fenryr's (third_party_private/photos/loading; sha256 in builds/0.46/NOTES.md)
PHOTOS = ROOT / "third_party_private/photos/loading"
PHOTO_FILES = {"hilltop": "hilltop_IMG_7226.jpg", "kerb": "kerb_IMG_7225.jpg", "esses": "esses_IMG_7227.webp"}
SPAIN_RED, SPAIN_YELLOW = (170, 21, 27), (241, 191, 0)
ARAGON_RED, ARAGON_YELLOW = (218, 18, 26), (252, 221, 9)
SIZES = {"preview_background": (1920, 1080), "preview_scene_1": (1920, 1080), "preview_scene_2": (1920, 1080),
         "preview_scene_3": (1920, 1080), "preview_small": (1244, 700), "session_image": (848, 356),
         "flag_circle": (28, 28), "flag_rectangle": (100, 64), "flag_rectangle_small": (40, 28)}


def font(size, weight="ExtraBold"):
    for f in (FONT_DIR / f"Inter-{weight}.otf", FONT_DIR / "Inter-Bold.otf",
              Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")):
        if f.is_file():
            return ImageFont.truetype(str(f), size)
    return ImageFont.load_default()


def spain(w: int, h: int) -> Image.Image:
    """Red / yellow / red, 1 : 2 : 1."""
    ss = 4
    im = Image.new("RGB", (w * ss, h * ss), SPAIN_YELLOW)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w * ss, h * ss // 4], fill=SPAIN_RED)
    d.rectangle([0, h * ss * 3 // 4, w * ss, h * ss], fill=SPAIN_RED)
    return im.resize((w, h), Image.LANCZOS)


def aragon(w: int, h: int) -> Image.Image:
    """Four red bars on yellow, horizontal (9 equal stripes, yellow first and last); the arms are left out."""
    ss = 4
    im = Image.new("RGB", (w * ss, h * ss), ARAGON_YELLOW)
    d = ImageDraw.Draw(im)
    for i in range(1, 9, 2):
        d.rectangle([0, i * h * ss / 9, w * ss, (i + 1) * h * ss / 9 - 1], fill=ARAGON_RED)
    return im.resize((w, h), Image.LANCZOS)


def flag_circle(sz: int) -> Image.Image:          # route4.flag_circle's shape with Spain's flag
    f = spain(sz * 4, sz * 4).resize((sz, sz), Image.LANCZOS).convert("RGBA")
    big = Image.new("L", (sz * 8, sz * 8), 0)
    ImageDraw.Draw(big).ellipse([4, 4, sz * 8 - 5, sz * 8 - 5], fill=255)
    f.putalpha(big.resize((sz, sz), Image.LANCZOS))
    ring = Image.new("RGBA", (sz * 8, sz * 8), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse([4, 4, sz * 8 - 5, sz * 8 - 5], outline=(255, 255, 255, 255), width=sz // 2)
    f.alpha_composite(ring.resize((sz, sz), Image.LANCZOS))
    return f


def cover(img: Image.Image, w: int, h: int, focus=(0.5, 0.5)) -> Image.Image:
    k = max(w / img.width, h / img.height)
    r = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
    x = int((r.width - w) * focus[0])
    y = int((r.height - h) * focus[1])
    return r.crop((x, y, x + w, y + h))


def title_block(img: Image.Image, stats: str) -> Image.Image:
    out = img.convert("RGBA")
    w, h = out.size
    gx = np.linspace(1, 0, w)[None, :]
    gy = np.linspace(0, 1, h)[:, None] ** 2.2
    band = (np.clip(np.clip(gx * 1.9 - 0.35, 0, 1) * (0.35 + 0.65 * gy) + 0.25 * gy, 0, 1) * 215).astype(np.uint8)
    out.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (w, h), 8)] * 3, Image.fromarray(band, "L"))))
    d = ImageDraw.Draw(out)
    s = h / 1080
    x0, y0 = int(80 * s), int(735 * s)
    fh = int(26 * s)
    fw = int(fh * 1.5)
    out.alpha_composite(spain(fw, fh).convert("RGBA"), (x0, y0))
    d.text((x0 + fw + int(14 * s), y0 + fh // 2), TRACK["menu"]["strings"]["country_name"].upper(),
           font=font(int(30 * s), "Bold"), fill=(235, 235, 235), anchor="lm")
    d.text((x0 - int(4 * s), y0 + int(fh + 24 * s)), TRACK["name"].upper(), font=font(int(96 * s)),
           fill=(255, 255, 255), anchor="la")
    out.alpha_composite(aragon(int(90 * s), int(60 * s)).convert("RGBA"), (x0, y0 + int(fh + 140 * s)))
    d.text((x0 + int(110 * s), y0 + int(fh + 170 * s)), stats, font=font(int(32 * s), "SemiBold"),
           fill=(225, 225, 225), anchor="lm")
    return out.convert("RGB")


def layout(w: int, h: int) -> Image.Image:
    rows = list(csv.DictReader(open(GD / "centerline.csv")))
    p = np.array([[float(r["x"]), float(r["y"])] for r in rows])
    s = np.array([float(r["s_m"]) for r in rows])
    ss = 2
    W, H = w * ss, h * ss
    lo, hi = p.min(0), p.max(0)
    top = 230 * ss                                         # the title's band
    k = min((W * 0.86) / (hi - lo)[0], (H - top - 70 * ss) / (hi - lo)[1])
    q = np.stack([(p[:, 0] - (lo[0] + hi[0]) / 2) * k + W / 2,
                  -(p[:, 1] - (lo[1] + hi[1]) / 2) * k + top + (H - top) / 2], 1)
    im = Image.new("RGB", (W, H), (22, 24, 30))
    d = ImageDraw.Draw(im)
    pts = [tuple(x) for x in np.vstack([q, q[:1]])]
    d.line(pts, fill=(255, 255, 255), width=int(16 * ss), joint="curve")
    d.line(pts, fill=(60, 64, 72), width=int(8 * ss), joint="curve")
    c = q[0]
    d.rectangle([c[0] - 10 * ss, c[1] - 10 * ss, c[0] + 10 * ss, c[1] + 10 * ss], fill=ARAGON_RED)
    cen = q.mean(0)
    for r in csv.DictReader(open(ROOT / "tracks/road_america/corners_official.csv")):
        a = float(r["apex_s"])
        j = int(np.searchsorted(s, a)) % len(q)
        m = (q[j - 25] + q[(j + 25) % len(q)]) / 2       # chord midpoint: inside the bend
        n = q[j] - m
        if np.hypot(*n) < 1e-6:
            n = q[j] - cen
        n = n / (np.hypot(*n) or 1)                       # outward: the number sits outside the apex
        t = q[j] + n * 40 * ss
        d.ellipse([t[0] - 20 * ss, t[1] - 20 * ss, t[0] + 20 * ss, t[1] + 20 * ss], fill=ARAGON_YELLOW)
        d.text(tuple(t), r["label"].lstrip("T"), font=font(22 * ss, "Bold"), fill=(20, 20, 20), anchor="mm")
    d.text((60 * ss, 60 * ss), TRACK["name"].upper(), font=font(56 * ss), fill=(255, 255, 255), anchor="la")
    d.text((60 * ss, 140 * ss), "Grand Prix circuit  ·  official turn numbers", font=font(30 * ss, "SemiBold"),
           fill=(200, 200, 200), anchor="la")
    return im.resize((w, h), Image.LANCZOS)


def make(out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    st = TRACK["menu"]["stats"]
    stats = f"{st['circuit_length']}   ·   {st['corners']} turns   ·   anticlockwise"
    bgr = Image.open(FN / "ui/gp/bgr00.jpg").convert("RGB")
    ph = {k: Image.open(PHOTOS / f).convert("RGB") for k, f in PHOTO_FILES.items()}
    imgs = {
        "preview_background": title_block(cover(ph["hilltop"], 1920, 1080, (0.5, 0.55)), stats),
        "preview_scene_1": cover(ph["kerb"], 1920, 1080),
        "preview_scene_2": cover(ph["esses"], 1920, 1080),
        "preview_scene_3": cover(bgr, 1920, 1080),
        "preview_small": cover(ph["hilltop"], 1244, 700, (0.5, 0.55)),
        "session_image": cover(ph["kerb"], 848, 356, (0.5, 0.6)),
        "flag_circle": flag_circle(28),
        "flag_rectangle": spain(100, 64),
        "flag_rectangle_small": spain(40, 28),
    }
    rep = {}
    for k, im in imgs.items():
        assert im.size == SIZES[k], (k, im.size)
        im.save(out / f"{k}.png")
        rep[k] = list(im.size)
    return rep


def roundtrip(art: Path) -> dict:
    """Encode each PNG in its route4 format and decode it back (mean absolute error per channel)."""
    sys.path.insert(0, str(ROOT / "tools/roadam"))
    import kmt_run
    kmt_run.install()
    from kuwaitpkg import route4 as R4
    rep = {}
    for key, (w, h, fmt) in R4.IMAGE_SPEC.items():
        f = art / f"{key}.png"
        if not f.is_file():
            continue
        img = Image.open(f).convert("RGBA").resize((w, h), Image.LANCZOS)
        dec = R4.decode(fmt, w, h, R4.encode(img, fmt))
        rep[key] = round(float(np.abs(dec.astype(int) - np.asarray(img).astype(int)).mean()), 2)
    return rep


def apply_pkg(pkg: Path, art: Path, dst: Path, tag: str | None) -> list:
    import shutil
    sys.path.insert(0, str(ROOT / "tools/roadam"))
    import kmt_run
    kmt_run.install()
    from egoformats.erp import Erp
    from kuwaitpkg import ui_art
    man = json.loads((pkg / "manifest.json").read_text())
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(pkg, dst, ignore=shutil.ignore_patterns("*.erp"))
    erp = Erp.read(pkg / man["erp"])
    e = Erp(erp.version)
    e.resources, done = ui_art.apply(erp.resources, art)
    e.write(dst / man["erp"])
    if tag:
        m = json.loads((dst / "manifest.json").read_text())
        m["version"] = f"0.{tag}"
        (dst / "manifest.json").write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
    return done


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "make":
        print(json.dumps({"made": make(Path(a[1])), "encode_roundtrip_mae": roundtrip(Path(a[1]))}, indent=1))
    elif a[0] == "apply":
        tag = a[a.index("--tag") + 1] if "--tag" in a else None
        print("pictures replaced:", apply_pkg(Path(a[1]), Path(a[2]), Path(a[3]), tag))
