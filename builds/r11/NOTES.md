# R11 / Swofty 2.0.0: the ground seams, and only F1 on the branding (10 Dec 2026)

**The questions:** (1) are the ground seams R10 left (our apron over his ground, his ground poking through, coplanar
ground fighting) gone? (2) does every advert, flag and banner carry only F1 and EA's own sponsors (your ask: "make
everything F1 related no other stuff")? Private build.

| File | Bytes | sha256 |
|---|---|---|
| `Road America - 2.0.0_PRIVATE.swoftyaddon` (joined) | 454,664,633 | `11e2e55b0bd9fa859a41ea993654636a176098bcb56873f3c6cbc31cd37c60a7` |
| `.part0` | 419,430,400 | `17800b492c62ca641079dfd158da5ede774827ecac9d600b0a6fcf90893db637` |
| `.part1` | 35,234,233 | `7a91132e5b6d7f76e4199f7b3f057ff1b166122fabbd4d2fc971ccc4eb1aa319` |

    copy /b "Road America - 2.0.0_PRIVATE.swoftyaddon.part0" + "Road America - 2.0.0_PRIVATE.swoftyaddon.part1" "Road America - 2.0.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Road America - 2.0.0_PRIVATE.swoftyaddon" SHA256

Remove R10 (1.9.0) from Swofty first (same code `road_america`).

## Changed (lessons 44-49)

| Fault | Fix | Before (R10) | After (R11) |
|---|---|---|---|
| His ground just over ours (poking through, z-fighting) | `his_meet.py`: his vertices 0-1 m over our drawn ground go 5 cm under it (RA 44) | | 12,158 vertices lowered |
| His LTROAD drawn as well as cut | LTROAD cut only (RA 45) | | |
| Our apron lying over his ground (s 3,840 L) | `apron_meet.py` cover case: the apron re-cut down to his ground (RA 47) | apron over his 42,514 m2 (32,520 within 60 m) | 10,327 m2 (4,070 within 60 m) |
| Seams (`qa/seams.py`, RA 46) | the above | 8,266 m; steps over 0.5 m seen from the road 148 m | 6,880 m; 54 m |
| Coplanar ground (his and ours within 3 cm) | the above | 126,096 m2 (50,271 within 30 m) | 57,711 m2 (28,274 within 30 m) |
| Barrier backstop | `apron_clip.py` BACKSTOP_M 0.25 (RA 48, WG 29) | | |
| Non-F1 branding on LilSki's art (Chevrolet, Motul, Corvette, IBUZ, ...) | `visual/ads_ea.py`: 66 panels on 14 textures replaced by EA's own adverts from Bahrain's files (Aramco, DHL, Pirelli, crypto.com, Santander, F1, ...); flags as F1 / Pirelli cloth (RA 49) | | Road America's own name and logo kept (as EA keeps a circuit's) |

Crowd (`crowd_audit.py`, R10 to R11): floating 337 to 124, sunk 649 to 183, inside 132 to 149, gap p99 0.38 to 0.12 m;
15,787 members. AI records and collision byte-identical to R10's.

## Gates

- Build: lint 15 pass / 5 warn / 0 fail (cells 987, 4 hairlines, steps 220, kerb cover 89.4 m2, line jogs 1 m). Pace
  83.99 s (-0.01 %), spike 13.2 km/h, fom_car PASS, pkg_audit PASS, origin -5 m, markup PASS.
- Ship: swofty.json PASS; dbcheck `road_america` 100 + 519 overrides, 0 problems; opcheck 292 / 292 / 292.
- `trackgates.py` (`GATES.md`): 15 PASS, 13 MANUAL (`CHECKS.md`), 1 FAIL: G6, lint's `scene.stand_back` 0 of 0, as
  R10; measured on LilSki's stands: 33, 8 WARN (RA 43).

## Renders (R10 against R11, the same views; `work/render_r11/cmp_*.jpg`)

Fixed: s 3,840 L (the sunken rectangle), s 5,220 R (the black steps), pit 365 (slashes gone), pit 445 (mostly
gone), pit 1,540 (grey patches mostly gone). Adverts: the DHL bridge, Pirelli boards, Aramco signs, the Santander /
Aramco gantry, crypto.com on the pit-entry bridge.

**Still there:** a small crack at s 5,400 R; a thin line at s 5,700 R; one dark slash at pit entry (pit 325); at s 5,640
L, 27 m out, the apron over the run-off with a 3 m step (seen faintly); kerb cover 89.4 m2 and a 0.2 m line jog at
s 3,240 L (lint WARNs); the AI items R10 listed (left alone).

**To check in game:** the adverts and flags; the ground at s 3,840 L and the pit entry.
