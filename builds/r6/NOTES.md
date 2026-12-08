# R6 / Swofty 1.5.0: no black slots at the road's edge (7 Dec 2026)

**The question:** are the dark wedges at the road's edge gone? Found by a full-lap Blender sweep of R5 (lesson 31).
Everything else is R5's (`builds/r5/NOTES.md`). Private build, for the user's own use.

| File | Bytes | sha256 |
|---|---|---|
| `Road America - 1.5.0_PRIVATE.swoftyaddon` (joined) | 451,409,039 | `11f6596e598b860f2b6e859e249330eb8e1284a19a61f4d72fe11ed21361e9ec` |
| `.part0` | 419,430,400 | `4baad34f1212f47b062bddd2b0b175ef1ff1e106d556988bc8d91a18e3a0cd07` |
| `.part1` | 31,978,639 | `183f73cbece6f8fee49f406cafeabe9e48bb3b5e0cf97481b04595596444986e` |
| `road_america.erp` inside | 451,347,861 | `819bc77197a76bc7915761e5fc44094573c89a76763f33b0e8a94e68cea6526d` |

    copy /b "Road America - 1.5.0_PRIVATE.swoftyaddon.part0" + "Road America - 1.5.0_PRIVATE.swoftyaddon.part1" "Road America - 1.5.0_PRIVATE.swoftyaddon"
    certutil -hashfile "Road America - 1.5.0_PRIVATE.swoftyaddon" SHA256

Remove R5 (1.4.0) from Swofty first (same code `road_america`).

**What changed:** the 1 m grass band between the white line and LilSki's verge is no longer clipped under his ground
(`apron_clip.py`, `RA_BAND_CLIP` off). Where the clip's idea of his ground differed from what the terrain stage draws,
the band had gaps: slots 1-1.6 m deep to the apron's backstop, black wedges at about a dozen places (s 1,400-5,400).
Visual only: collision, AI, manifest unchanged. The 10 affected cockpit frames re-rendered: all clean.

**Gates:** lint 14 pass / 6 warn / 0 fail; pace 83.99 / 98.89 s (-0.00%); spike 13.2 km/h; fom_car; pkg_audit; origin;
ship-code rename 597 resources.
