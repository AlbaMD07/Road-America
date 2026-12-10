"""Only F1 on LilSki's branding (R11; the user, 10 Dec 2026: "Change the ads to something more familiar from the game
like Bahrain ad boards", then "make everything F1 related no other stuff").

His art carries the real venue's world: its sponsors on the boards (signage1 / signage2), on bridges (Speedville /
Johnsonville, Sargento trucks, Corvette, Gehl), buildings and fences (Chevrolet, WeatherTech, Continental, Henry,
Lester, Sunoco, Orion, C-Tech, REV, Throttlestop, Briggs & Stratton, Yamaha, Budweiser / Pepsi), a Kunos Simulazioni
board (Assetto Corsa's studio), other series and events (IndyCar and NASCAR Xfinity flags, a TV display of GT World
Challenge, MotoAmerica, June Sprints, SCCA Runoffs 2020...) and IBUZ vans.  Each such panel is repainted with F1's own:
EA's trackside adverts from the game's Bahrain files (core_assets/shared_textures/sponsors/signage/sp_*_d, inline at
full size): the F1 logo, the FIA, the series' global partners (Aramco, AWS, DHL, Pirelli, P Zero, MSC, Crypto.com,
Liqui Moly, Fanatec, TAG Heuer, Louis Vuitton, Paramount+, Santander, American Express, Barilla) and EA's podium
sponsor strip.  Bahrain's own (Gulf Air, #BahrainGP) and Las Vegas's (LVCVA) are never used.  Road America's own name
and logo stay, as a circuit's own name stays on EA's tracks.

Modes: "fit" (default): the advert scaled to fit the panel, proportions kept, centred, the rest in the advert's own
border colour; "cloth": the same on the flag's cloth, keeping its folds (the advert times the cloth's own shading);
"tile": a step-and-repeat of F1 logos and partners (a podium backdrop).  Panels drawn turned in the atlas get the
advert turned the same way (degrees clockwise).  Colours are EA's (never desaturated).

Each texture keeps its format (BC1 / BC3 sRGB) and size; level 0 is spliced block by block, so every 4 x 4 block
outside the repainted panels stays byte-identical; the smaller levels are made again.  Nothing but the listed
textures' surface resources changes (checked).

    kmt_run.py ads_ea <package dir>      (in place)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BAH = ROOT / "third_party_private/game/2025_asset_groups/environment_package/tracks/bahrain"
SOURCES = [BAH / "bahrain_common.erp", BAH / "wep/bahrain_f1_26.erp"]
EA_DIR = "eaid://environment_package/core_assets/shared_textures/sponsors/signage/"
LEFT_OUT = ("gulfair", "bahraingp", "lvcva")
F1 = "sp_garage_board_f1_d"

# package texture (tracks/<code>/terrain/textures/ac/<stem>.tif) -> source size, panels
# panel: ((x, y, w, h) in the source's pixels, advert, turn clockwise, mode)
PANELS = {
    "objects_roadamerica_signage1_dh": (4096, [
        ((2128, 0, 1968, 1024), "sp_pirelli_d", 0, "fit"),            # Hawk Performance
        ((0, 1042, 1542, 773), "sp_aramco_blue_d", 0, "fit"),         # Kohler
        ((1557, 1042, 491, 1024), "sp_dhl_d", 90, "fit"),             # Jim's golf cars (drawn turned)
        ((2062, 1564, 998, 502), "sp_santader_d", 0, "fit"),          # Gravely
        ((0, 2084, 2048, 512), "sp_aws_d", 0, "fit"),                 # H&R
        ((2060, 2084, 1000, 512), "sp_liqui_moly_d", 0, "fit"),       # Sargento
        ((0, 2614, 2048, 512), "sp_cryptocom_d", 0, "fit"),           # Kunos Simulazioni
        ((2060, 2614, 1000, 512), "sp_msc_d", 0, "fit"),              # SCAG
        ((3071, 2728, 1024, 512), "sp_tag_heuer_d", 0, "fit"),        # Safety-Kleen
        ((0, 3144, 1024, 512), "sp_pzero_d", 0, "fit"),               # Manitou
        ((1035, 3144, 1013, 512), "sp_fanatec_black_d", 0, "fit"),    # Briggs & Stratton
        ((2062, 3144, 998, 512), "sp_paramount_plus_d", 0, "fit"),    # Sounhaus
        ((3072, 3276, 1008, 671), "sp_american_express_d", 0, "fit"),  # Boucher
        ((0, 3676, 2048, 420), "sp_louis_vuitton_d", 0, "fit"),       # Chevrolet
    ]),
    "objects_roadamerica_signage2_dh": (2048, [
        ((1060, 13, 588, 499), F1, 0, "fit"),                         # Hawk's wing
        ((1663, 13, 371, 499), "podium", 90, "tile"),                 # Victory Lane backdrop (sponsors tiled; drawn turned)
        ((0, 524, 1750, 530), "sp_dhl_d", 0, "fit"),                  # Gehl
        ((1771, 524, 265, 756), "sp_pirelli_d", 90, "fit"),           # RaceQuip (drawn turned)
        ((0, 1066, 1750, 376), "sp_aramco_green_d", 0, "fit"),        # Hawk Performance.com
        ((0, 1452, 1752, 161), "sp_fanatec_white_d", 0, "fit"),       # C-Tech / Motorplex
        ((0, 1617, 1036, 135), "sp_podium_sponsors_next_d", 0, "fit"),  # Corvette Corral
        ((4, 1757, 484, 286), "sp_barilla_d", 0, "fit"),              # SCCA Runoffs 2020
        ((490, 1756, 696, 142), "sp_msc_d", 180, "fit"),              # Motul (drawn upside down)
    ]),
    "objects_roadamerica_objects1_dh": (2048, [
        ((0, 0, 2048, 512), F1, 0, "fit"),                            # Speedville / Johnsonville arch
        ((1024, 1080, 1024, 200), "sp_msc_d", 0, "fit"),              # REV
        ((1024, 1290, 1024, 194), "sp_aws_d", 0, "fit"),              # REV
        ((1024, 1504, 1024, 544), "sp_pirelli_d", 0, "fit"),          # Briggs & Stratton
    ]),
    "objects_roadamerica_objects2_dh": (2048, [
        ((0, 0, 2048, 290), "sp_dhl_d", 0, "fit"),                    # Sargento truck
        ((0, 290, 2048, 290), "sp_dhl_d", 180, "fit"),                # Sargento truck (drawn upside down)
        ((0, 1120, 2048, 260), "sp_pirelli_d", 0, "fit"),             # Continental Tire
        ((1024, 1376, 544, 254), "sp_fanatec_white_d", 0, "fit"),     # Lester Buildings
    ]),
    "objects_roadamerica_objects3_dh": (2048, [
        ((240, 0, 1808, 250), "sp_tag_heuer_d", 0, "fit"),            # Henry
        ((0, 260, 1020, 250), "sp_cryptocom_d", 0, "fit"),            # Chevrolet bowtie
        ((0, 780, 1010, 175), "sp_liqui_moly_d", 180, "fit"),         # Lester (upside down)
        ((0, 955, 1010, 215), "sp_liqui_moly_d", 0, "fit"),           # Lester
    ]),
    "objects_roadamerica_objects4_dh": (2048, [
        ((0, 28, 736, 136), "sp_santader_d", 0, "fit"),               # Chevrolet
        ((300, 206, 720, 144), "sp_santader_d", 0, "fit"),            # Chevrolet
        ((1310, 20, 738, 104), "sp_aramco_blue_d", 0, "fit"),         # WeatherTech
        ((1310, 150, 738, 100), "sp_aramco_green_d", 0, "fit"),       # WeatherTech
        ((1036, 270, 264, 90), "sp_f1_standard_d", 0, "fit"),         # SCCA Club Racing
    ]),
    "objects_roadamerica_objects5_dh": (2048, [
        ((0, 0, 384, 120), "sp_pzero_d", 0, "fit"),                   # Colin's Classic Auto
        ((528, 0, 1520, 550), "sp_american_express_d", 0, "fit"),     # WeatherTech
        ((530, 556, 1518, 434), "sp_aws_d", 0, "fit"),                # Throttlestop
        ((530, 1000, 760, 340), "sp_santader_d", 0, "fit"),           # Throttlestop "Big toys?"
        ((1300, 1000, 748, 340), "sp_pirelli_d", 0, "fit"),           # Continental
    ]),
    "objects_roadamerica_objects6_cut_dh": (2048, [
        ((880, 910, 1168, 60), "sp_fanatec_white_d", 0, "fit"),       # Lions party deck (Budweiser, Pepsi)
        ((0, 1140, 314, 640), "sp_aramco_blue_d", 270, "fit"),        # Sunoco (drawn turned)
    ]),
    "objects_roadamerica_objects7_dh": (2048, [
        ((344, 750, 346, 110), "sp_fanatec_black_d", 0, "fit"),       # Orion Tech Center
        ((1280, 636, 750, 264), "sp_paramount_plus_d", 0, "fit"),     # Orion
        ((800, 740, 480, 160), "sp_msc_d", 0, "fit"),                 # orionlighting.com
        ((240, 1406, 850, 194), "sp_dhl_d", 0, "fit"),                # C-Tech
    ]),
    "objects_roadamerica_objects10_dh": (2048, [
        ((541, 919, 1416, 89), "sp_fanatec_white_d", 180, "fit"),     # Motorcycle school / Yamaha (upside down)
    ]),
    "objects_roadamerica_vette_bridge_dh": (2048, [
        ((0, 0, 950, 260), F1, 0, "fit"),                             # Corvette
        ((0, 1780, 1536, 268), "sp_dhl_d", 0, "fit"),                 # Gehl
    ]),
    "objects_tv_display_strip_dh": (2048, [                           # other series' event logos
        ((0, 256 * k, 512, 256), ad, 0, "fit") for k, ad in enumerate(
            [F1, "sp_pirelli_d", "sp_aramco_blue_d", "sp_aws_d", "sp_dhl_d", "sp_msc_d", "sp_cryptocom_d",
             "sp_tag_heuer_d"])
    ]),
    "objects_roadamerica_flags_dh": (1024, [
        ((0, 256, 512, 256), "f1_logo", 0, "cloth"),                  # IndyCar
        ((0, 512, 512, 256), "sp_pirelli_d", 0, "cloth"),             # NASCAR Xfinity
    ]),
    "veh_vehicle2_dh": (2048, [
        ((186, 477, 121, 126), "sp_dhl_stack_d", 180, "fit"),         # IBUZ (upside down)
        ((179, 849, 114, 114), "sp_dhl_stack_d", 0, "fit"),           # IBUZ
    ]),
}


def border_colour(a: np.ndarray) -> tuple:
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    return tuple(int(v) for v in np.median(border[:, :3], 0))


def f1_logo(ads: dict) -> Image.Image:
    """The red F1 logo alone on white (from EA's F1 board), for a cloth flag."""
    a = np.asarray(ads["sp_f1_standard_d"].convert("RGB")).astype(int)
    red = (a[..., 0] > 140) & (a[..., 1] < 90) & (a[..., 2] < 90)
    ys, xs = np.where(red)
    pad = 24
    crop = a[max(0, ys.min() - pad):ys.max() + pad, max(0, xs.min() - pad):xs.max() + pad]
    m = red[max(0, ys.min() - pad):ys.max() + pad, max(0, xs.min() - pad):xs.max() + pad]
    out = np.where(m[..., None], crop, 255).astype(np.uint8)
    return Image.fromarray(out)


def fit(ad: Image.Image, w: int, h: int, turn: int, bg=None) -> np.ndarray:
    a = np.asarray(ad.convert("RGB"))
    bg = bg or border_colour(a)
    if turn:
        ad = ad.rotate(-turn, expand=True)
    k = min(w / ad.width, h / ad.height)
    nw, nh = max(1, round(ad.width * k)), max(1, round(ad.height * k))
    canvas = Image.new("RGB", (w, h), bg)
    canvas.paste(ad.convert("RGB").resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2))
    return np.asarray(canvas)


def tile(ads: dict, w: int, h: int, turn: int) -> np.ndarray:
    """A podium step-and-repeat: rows of F1 logos and partners on black (made upright, then turned)."""
    W, H = (h, w) if turn in (90, 270) else (w, h)
    row = [ads["sp_f1_standard_d"], ads["sp_pirelli_d"], ads["sp_aramco_blue_d"], ads["sp_dhl_d"], ads["sp_aws_d"]]
    n_rows = max(2, round(H / (W / 2.2 / 4)))
    ch = H / n_rows
    canvas = Image.new("RGB", (W, H), (0, 0, 0))
    for r in range(n_rows):
        cols = 2
        cw = W / cols
        for c in range(cols):
            ad = row[(r * cols + c + r) % len(row)]
            cell = fit(ad, max(1, round(cw * 0.94)), max(1, round(ch * 0.82)), 0, bg=(0, 0, 0))
            canvas.paste(Image.fromarray(cell), (round(c * cw + cw * 0.03), round(r * ch + ch * 0.09)))
    if turn:
        canvas = canvas.rotate(-turn, expand=True)
    return np.asarray(canvas.resize((w, h)))


def cloth_shade(us: np.ndarray) -> np.ndarray:
    """The cloth's folds, from the US flag's cell (the flag left as it is; the other two cells' old logos would leave
    their ghost): each pixel's brightness against its own colour (canton, red or white stripe), each colour's fold
    contrast evened to the white stripes', the stripes' and stars' edges left out."""
    from scipy.ndimage import binary_erosion, gaussian_filter
    a = us[..., :3].astype(np.float64)
    L = a.mean(-1)
    red = (a[..., 0] > a[..., 2] + 40) & (a[..., 0] > a[..., 1] + 40)
    blue = a[..., 2] > a[..., 0] + 30
    white = ~(red | blue)
    dev = np.zeros_like(L)
    valid = np.zeros(L.shape, bool)
    core = {}
    for k, m in (("white", white), ("red", red), ("blue", blue)):
        c = binary_erosion(m, np.ones((5, 5), bool))
        if c.sum() > 100:
            core[k] = c
            dev[c] = L[c] / float(np.median(L[c])) - 1.0
    ref = float(np.std(dev[core["white"]]))
    for k, c in core.items():
        dev[c] *= ref / max(float(np.std(dev[c])), 1e-6)
        valid |= c
    # the folds hang vertically: each column's fold is the median down the column (the stripes and stars, horizontal
    # and scattered, drop out), with the slow change down the flag from a wide blur
    col = np.array([np.median(dev[valid[:, j], j]) if valid[:, j].any() else 0.0 for j in range(dev.shape[1])])
    col = gaussian_filter(col, 1.0)
    num = gaussian_filter(np.where(valid, dev, 0.0), 24.0)
    den = gaussian_filter(valid.astype(np.float64), 24.0)
    slow = num / np.maximum(den, 1e-3)
    slow -= slow.mean()
    return np.clip(1.0 + col[None, :] + 0.5 * slow, 0.7, 1.1)


def cloth(shade: np.ndarray, ad: Image.Image, w: int, h: int) -> np.ndarray:
    """The advert printed on the flag's cloth, with the cloth's folds (shade) kept."""
    art = fit(ad, round(w * 0.86), round(h * 0.80), 0).astype(np.float64)
    bg = np.array(border_colour(art.astype(np.uint8)), np.float64)
    full = np.ones((h, w, 3)) * bg
    y0, x0 = (h - art.shape[0]) // 2, (w - art.shape[1]) // 2
    full[y0:y0 + art.shape[0], x0:x0 + art.shape[1]] = art
    sh = np.asarray(Image.fromarray((shade * 100).astype(np.uint8)).resize((w, h), Image.BILINEAR)) / 100.0
    return np.clip(full * sh[..., None], 0, 255).astype(np.uint8)


def encode(rgba: np.ndarray, fmt: int) -> bytes:
    import etcpak
    from egoformats.texture import FMT_BC1_SRGB, FMT_BC3_SRGB
    h, w = rgba.shape[:2]
    data = np.ascontiguousarray(rgba).tobytes()
    if fmt == FMT_BC1_SRGB:
        return etcpak.compress_bc1(data, w, h)
    if fmt == FMT_BC3_SRGB:
        return etcpak.compress_bc3(data, w, h)
    raise SystemExit(f"ads_ea: texture format {fmt} not handled")


def repaint(by: dict, name: str, src_size: int, panels, ads: dict) -> tuple[bytes, dict]:
    sys.path.insert(0, str(ROOT / "vendor/kuwait-f1-mod/tools/render"))
    from kmtrender.scene import decode_texture
    from egoformats.texture import SurfaceHeader, FMT_BC1_SRGB
    surf = by[name + ".image"]
    h = SurfaceHeader.unpack(surf.fragments[0].data())
    bs = 8 if h.format == FMT_BC1_SRGB else 16
    old = surf.fragments[1].data()
    sizes = [max(1, (max(1, h.width >> k) + 3) // 4) * max(1, (max(1, h.height >> k) + 3) // 4) * bs for k in range(h.mips)]
    assert len(old) == sum(sizes), (name, len(old), sum(sizes))
    im = np.array(decode_texture(by, name, max(h.width, h.height)).convert("RGBA"))
    assert im.shape[:2] == (h.height, h.width), im.shape
    s = max(h.width, h.height) / src_size
    touched = np.zeros((h.height // 4, h.width // 4), bool)
    for (x, y, w, hh), ad, turn, mode in panels:
        x, y, w, hh = round(x * s), round(y * s), round(w * s), round(hh * s)
        if mode == "tile":
            px = tile(ads, w, hh, turn)
        elif mode == "cloth":
            px = cloth(cloth_shade(im[0:round(256 * s), 0:round(512 * s)]), ads[ad], w, hh)   # the US flag's cell
        else:
            px = fit(ads[ad], w, hh, turn)
        im[y:y + hh, x:x + w, :3] = px
        touched[y // 4:(y + hh + 3) // 4, x // 4:(x + w + 3) // 4] = True
    new0 = np.frombuffer(encode(im, h.format), np.uint8).reshape(h.height // 4, h.width // 4, bs)
    old0 = np.frombuffer(old[:sizes[0]], np.uint8).reshape(h.height // 4, h.width // 4, bs)
    out = [np.where(touched[..., None], new0, old0).tobytes()]
    pim = Image.fromarray(im, "RGBA")
    for k in range(1, h.mips):
        pim = pim.resize((max(4, pim.width // 2), max(4, pim.height // 2)), Image.BOX)
        out.append(encode(np.asarray(pim), h.format))
    data = b"".join(out)
    assert len(data) == len(old), (name, len(data), len(old))
    return data, {"panels": len(panels), "blocks_repainted": int(touched.sum()), "ads": sorted({p[1] for p in panels})}


def load_ads() -> dict:
    from egoformats.erp import Erp
    from egoformats.texture import SurfaceHeader
    sys.path.insert(0, str(ROOT / "vendor/kuwait-f1-mod/tools/render"))
    from kmtrender.scene import decode_texture
    want = {ad for _, ps in PANELS.values() for _, ad, _, _ in ps} - {"podium", "f1_logo"}
    want |= {"sp_f1_standard_d", "sp_pirelli_d", "sp_aramco_blue_d", "sp_dhl_d", "sp_aws_d"}
    assert not [a for a in want if any(x in a for x in LEFT_OUT)], want
    ads = {}
    for f in SOURCES:
        bb = {r.name: r for r in Erp.read(f).resources}
        for ad in sorted(want - set(ads)):
            n = EA_DIR + ad + ".tif"
            if n + ".image" in bb:
                hh = SurfaceHeader.unpack(bb[n + ".image"].fragments[0].data())
                ads[ad] = decode_texture(bb, n, max(hh.width, hh.height)).convert("RGB")
        del bb
    missing = want - set(ads)
    if missing:
        raise SystemExit(f"ads_ea: EA adverts not found: {sorted(missing)}")
    ads["f1_logo"] = f1_logo(ads)
    return ads


def main(pkg):
    from egoformats.erp import Erp
    from egoformats.track import CODE
    from kuwaitpkg import aigen as A
    ads = load_ads()
    p = Path(pkg) / f"{CODE}.erp"
    e = Erp.read(p)
    by = {r.name: r for r in e.resources}
    before = {r.name: r.fragments[1].data() if len(r.fragments) > 1 else None for r in e.resources}
    rep, names = {}, []
    for stem, (src_size, panels) in PANELS.items():
        name = f"eaid://environment_package/tracks/{CODE}/terrain/textures/ac/{stem}.tif"
        if name + ".image" not in by:
            raise SystemExit(f"ads_ea: {name} not in the package")
        data, rep[stem] = repaint(by, name, src_size, panels, ads)
        i = next(k for k, r in enumerate(e.resources) if r.name == name + ".image")
        r = e.resources[i]
        e.resources[i] = A.replace_data(r, [r.fragments[0].data(), data])
        names.append(name + ".image")
    changed = [r.name for r in e.resources if (r.fragments[1].data() if len(r.fragments) > 1 else None) != before[r.name]]
    assert sorted(changed) == sorted(names), (changed, names)
    e.write(p)
    rep["resources_changed"] = len(changed)
    rep["panels"] = sum(len(ps) for _, ps in PANELS.values())
    print(json.dumps(rep, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
