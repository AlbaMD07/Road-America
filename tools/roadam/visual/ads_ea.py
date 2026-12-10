"""LilSki's sponsor boards carry the game's own advertisers (R11; the user, 10 Dec 2026: "Change the ads to something
more familiar from the game like Bahrain ad boards").

His boards (objects.kn5's Roadamerica_signage1 / signage2 atlases) are the real venue's sponsors, plus an advert for
Kunos Simulazioni (Assetto Corsa's studio) and a dated "SCCA Runoffs October 5-11, 2020" banner.  Each sponsor panel
of the two atlases is repainted with one of EA's trackside adverts, taken from the game's own Bahrain files
(core_assets/shared_textures/sponsors/signage/sp_*_d, 1024 x 256, BC1 sRGB, inline at full size): the series'
global partners only (Aramco, AWS, DHL, Pirelli, P Zero, MSC, Crypto.com, Liqui Moly, Fanatec, TAG Heuer, Louis
Vuitton, Paramount+, Santander, American Express, Barilla, F1).  Bahrain's own (Gulf Air, #BahrainGP) and Las Vegas's
(LVCVA) are left out.  The venue's own panels stay: the Victory Lane backdrop, Corvette Corral, the wood and concrete.

Each advert keeps its proportions: scaled to fit the panel, centred, the rest of the panel filled with the advert's
own border colour (no stretching).  Panels drawn turned in the atlas (two vertical ones, the Motul banner upside down)
get the advert turned the same way.  Colours are EA's, unchanged (never desaturated).

The package texture keeps its format (BC1 sRGB) and size; level 0 is spliced block by block, so every 4 x 4 block
outside the repainted panels stays byte-identical; the smaller levels are made again from the new level 0.  Nothing
but the two textures' surface resources changes (checked).

    kmt_run.py ads_ea <package dir> [<bahrain_common.erp>]      (in place)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BAHRAIN = ROOT / "third_party_private/game/2025_asset_groups/environment_package/tracks/bahrain/bahrain_common.erp"
EA_DIR = "eaid://environment_package/core_assets/shared_textures/sponsors/signage/"
AC_DIR = "/terrain/textures/ac/objects_roadamerica_"

# (x, y, w, h) in the atlas's own pixels (found by the panels' gutters), EA advert, turn (degrees clockwise)
PANELS = {
    "signage1": [
        ((2128, 0, 1968, 1024), "sp_pirelli_d", 0),            # Hawk Performance
        ((0, 1042, 1542, 773), "sp_aramco_blue_d", 0),         # Kohler
        ((1557, 1042, 491, 1024), "sp_dhl_d", 90),             # Jim's golf cars (drawn turned)
        ((2062, 1564, 998, 502), "sp_santader_d", 0),          # Gravely
        ((0, 2084, 2048, 512), "sp_aws_d", 0),                 # H&R
        ((2060, 2084, 1000, 512), "sp_liqui_moly_d", 0),       # Sargento
        ((0, 2614, 2048, 512), "sp_cryptocom_d", 0),           # Kunos Simulazioni
        ((2060, 2614, 1000, 512), "sp_msc_d", 0),              # SCAG
        ((3071, 2728, 1024, 512), "sp_tag_heuer_d", 0),        # Safety-Kleen
        ((0, 3144, 1024, 512), "sp_pzero_d", 0),               # Manitou
        ((1035, 3144, 1013, 512), "sp_fanatec_black_d", 0),    # Briggs & Stratton
        ((2062, 3144, 998, 512), "sp_paramount_plus_d", 0),    # Sounhaus
        ((3072, 3276, 1008, 671), "sp_american_express_d", 0),  # Boucher
        ((0, 3676, 2048, 420), "sp_louis_vuitton_d", 0),       # Chevrolet
    ],
    "signage2": [
        ((1060, 13, 588, 499), "sp_garage_board_f1_d", 0),     # Hawk's wing
        ((0, 524, 1750, 530), "sp_dhl_d", 0),                  # Gehl
        ((1771, 524, 265, 756), "sp_pirelli_d", 90),           # RaceQuip (drawn turned)
        ((0, 1066, 1750, 376), "sp_aramco_green_d", 0),        # Hawk Performance.com
        ((0, 1452, 1752, 161), "sp_fanatec_white_d", 0),       # C-Tech / Motorplex
        ((4, 1757, 484, 286), "sp_barilla_d", 0),              # SCCA Runoffs 2020
        ((490, 1756, 696, 142), "sp_msc_d", 180),              # Motul (drawn upside down)
    ],
}
LEFT_OUT = ("gulfair", "bahraingp", "lvcva")


def fit(ad: Image.Image, w: int, h: int, turn: int) -> np.ndarray:
    """The advert in a w x h panel: turned, scaled to fit (proportions kept), centred on its own border colour."""
    a = np.asarray(ad.convert("RGB"))
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = tuple(int(v) for v in np.median(border, 0))
    if turn:
        ad = ad.rotate(-turn, expand=True)
    k = min(w / ad.width, h / ad.height)
    nw, nh = max(1, round(ad.width * k)), max(1, round(ad.height * k))
    canvas = Image.new("RGB", (w, h), bg)
    canvas.paste(ad.convert("RGB").resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2))
    return np.asarray(canvas)


def bc1_level(rgba: np.ndarray) -> bytes:
    import etcpak
    h, w = rgba.shape[:2]
    return etcpak.compress_bc1(np.ascontiguousarray(rgba).tobytes(), w, h)


def level_sizes(w, h, mips):
    return [max(1, (max(1, w >> k) + 3) // 4) * max(1, (max(1, h >> k) + 3) // 4) * 8 for k in range(mips)]


def repaint(by: dict, name: str, panels, ads: dict) -> tuple[bytes, dict]:
    sys.path.insert(0, str(ROOT / "vendor/kuwait-f1-mod/tools/render"))
    from kmtrender.scene import decode_texture
    from egoformats.texture import SurfaceHeader, FMT_BC1_SRGB
    surf = by[name + ".image"]
    h = SurfaceHeader.unpack(surf.fragments[0].data())
    assert h.format == FMT_BC1_SRGB, (name, h.format)
    old = surf.fragments[1].data()
    sizes = level_sizes(h.width, h.height, h.mips)
    assert len(old) == sum(sizes), (name, len(old), sum(sizes))
    im = np.array(decode_texture(by, name, max(h.width, h.height)).convert("RGBA"))
    assert im.shape[:2] == (h.height, h.width), im.shape
    touched = np.zeros((h.height // 4, h.width // 4), bool)
    for (x, y, w, hh), ad, turn in panels:
        im[y:y + hh, x:x + w, :3] = fit(ads[ad], w, hh, turn)
        im[y:y + hh, x:x + w, 3] = 255
        touched[y // 4:(y + hh + 3) // 4, x // 4:(x + w + 3) // 4] = True
    # level 0: new blocks only where a panel was painted; every other block byte for byte as it was
    new0 = np.frombuffer(bc1_level(im), np.uint8).reshape(h.height // 4, h.width // 4, 8)
    old0 = np.frombuffer(old[:sizes[0]], np.uint8).reshape(h.height // 4, h.width // 4, 8)
    lvl0 = np.where(touched[..., None], new0, old0)
    out = [lvl0.tobytes()]
    pim = Image.fromarray(im, "RGBA")
    for k in range(1, h.mips):
        pim = pim.resize((max(4, pim.width // 2), max(4, pim.height // 2)), Image.BOX)
        out.append(bc1_level(np.asarray(pim)))
    data = b"".join(out)
    assert len(data) == len(old), (name, len(data), len(old))
    return data, {"panels": len(panels), "blocks_repainted": int(touched.sum()), "blocks": int(touched.size),
                  "ads": [p[1] for p in panels]}


def main(pkg, bahrain=str(BAHRAIN)):
    from egoformats.erp import Erp
    from egoformats.texture import SurfaceHeader
    from egoformats.track import CODE
    from kuwaitpkg import aigen as A
    sys.path.insert(0, str(ROOT / "vendor/kuwait-f1-mod/tools/render"))
    from kmtrender.scene import decode_texture
    eb = Erp.read(bahrain)
    bb = {r.name: r for r in eb.resources}
    want = sorted({ad for ps in PANELS.values() for _, ad, _ in ps})
    assert not [a for a in want if any(x in a for x in LEFT_OUT)], want
    ads = {}
    for ad in want:
        n = EA_DIR + ad + ".tif"
        hh = SurfaceHeader.unpack(bb[n + ".image"].fragments[0].data())
        ads[ad] = decode_texture(bb, n, max(hh.width, hh.height)).convert("RGB")
    p = Path(pkg) / f"{CODE}.erp"
    e = Erp.read(p)
    by = {r.name: r for r in e.resources}
    before = {r.name: r.fragments[1].data() if len(r.fragments) > 1 else None for r in e.resources}
    rep = {}
    for stem, panels in PANELS.items():
        name = f"eaid://environment_package/tracks/{CODE}{AC_DIR}{stem}_dh.tif"
        if name + ".image" not in by:
            raise SystemExit(f"ads_ea: {name} not in the package")
        data, rep[stem] = repaint(by, name, panels, ads)
        i = next(k for k, r in enumerate(e.resources) if r.name == name + ".image")
        r = e.resources[i]
        e.resources[i] = A.replace_data(r, [r.fragments[0].data(), data])
    changed = [r.name for r in e.resources if (r.fragments[1].data() if len(r.fragments) > 1 else None) != before[r.name]]
    assert len(changed) == 2 and all("signage" in n for n in changed), changed
    e.write(p)
    rep["resources_changed"] = [n.rsplit("/", 1)[1] for n in changed]
    print(json.dumps(rep, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
