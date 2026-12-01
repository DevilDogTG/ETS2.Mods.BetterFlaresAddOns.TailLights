# DriveDogs: Better Flares Tail Lights

An ETS2 add-on for **Better Flares v4.9 - Base** (by Avelium). Tail lights of the cars, trucks and trailers ahead
stay readable at night, not only when they brake, while keeping the Better Flares look.

**Status: `1.0.0`** (tail-light glare drawn in front of the lamp lens, as Better Flares does for brake lights). ETS2
1.62 only, Better Flares Base 4.9.1. An ATS twin repo may come later.

## Load order
Top = highest priority in Mod Manager:
1. DriveDogs: Better Flares Tail Lights
2. DriveDogs: Better Flares City Lights / More Visibility (optional, any order: no shared files)
3. Better Flares - Traffic Addon (optional)
4. Better Flares - Headlights.2 / Headlights.1 / City Lights Addon (optional)
5. Better Flares - Base v4.9.1

## What it changes
Better Flares Base restyles every vehicle tail light (`light_type: parking`, red) with its own glare sprite:

| Better Flares Base 4.9.1 | sprite | default_scale | scale_factor | growth ends | light (cd / range / gone by) |
|---|---|---|---|---|---|
| tail `rearl`, `rearllow`, `rearl_nolgh`, `bf_r2*` | `bf_r1` / `bf_r2` | 0.55 | 5 | 60 m | 6 / 4 m / 40 m |
| brake `brakel`, `bf_br2*` | `bf_br1` / `bf_br2` | 1.2 | 4 | 80 m | 65 / 12 m / 120 m |

The brake units also carry `visual_offset: 0.2`: their sprite is drawn 0.2 m out from the lamp. The tail units carry
none, so the tail sprite sits on the lamp locator, and many models put that locator just behind their own lamp lens
(AI Traffic 1.7.3: 45% of tail locators within 0.1 m), where the game hides it. At night the cars and trailers ahead
show the lit tail lens but no tail glare until they brake. Growing the sprite (test build 1) changed nothing.

This mod gives the tail units the brake units' `visual_offset: 0.2`. Size, colour, brightness and the light the lamp
casts stay Better Flares'. It reaches every model that uses these units: AI cars, trucks, buses and trailers (AI Traffic and
Trailers & Cargo packs included) and any other vehicle with standard tail lights.

Not here: brake lights, blinkers, red markers (`redl`), lamp-lens glow, headlights (MoreVisibility), environment
lights (CityLights).

## How it works
The `src/unit/` files are **generated, not hand-edited**, from the extracted Better Flares Base 4.9.1, so a Better
Flares update is a regenerate. Design: [ADR-0001](docs/adr/ADR-0001-generated-tail-light-units.md).

`tools/generate_taillights.py` copies Better Flares Base's `vehicle_rearl.sii`, `vehicle_rearl_low.sii`,
`vehicle_rearl_nolgh.sii` and `bf2_rearl.sii`, adds `visual_offset` to the units that draw a sprite and, when a size
lever is set, changes their sprite scaling values. It fails when Better Flares changes its design (a tail unit that
is not `parking`, a sprite that is not `bf_r1` / `bf_r2`, a scaling key missing or repeated, a `visual_offset` of its
own).

| Lever (`LEVERS`) | Effect |
|---|---|
| `default_scale_mult` | x Better Flares' `default_scale` (size up close) |
| `scale_factor` | growth factor reached at `scaling_end_distance` (`None` = Better Flares') |
| `scaling_end_distance` | distance where growth stops (`None` = Better Flares') |
| `visual_offset` | sprite drawn this far out from the lamp, in metres (0.2 = Better Flares' brake; `None` = none) |

Test rounds and their values: [`docs/tuning.md`](docs/tuning.md).

## Build
```
python tools/generate_taillights.py                    # regenerate src/unit (prints sizes at 30 / 60 / 100 / 200 m)
python tools/generate_taillights.py --check            # fail if src/unit is stale
python tools/generate_taillights.py --neutral --out <dir>   # identity check: must equal Better Flares byte-for-byte
python tools/generate_cover.py                         # src/cover.jpg from logo.png + manifest version (also run by prePack)
```
Packed with the `pack-mod` workflow (`pack.config.json`: `drivedog_bf_taillights`, game `ets2`). Output goes to the
host's `output_root` or `output/` (ignored).

## Permission
Better Flares has no licence text. Its author allows add-ons that require the original mods. Referencing Better
Flares sprites is covered; shipping files derived from Better Flares' own is not yet cleared, so no public upload
before asking Avelium (SCS forum t=326854).
