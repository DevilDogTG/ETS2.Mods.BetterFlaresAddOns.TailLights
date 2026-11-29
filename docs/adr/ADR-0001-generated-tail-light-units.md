# ADR-0001: Tail lights as generated copies of Better Flares Base's tail-light units

- Status: accepted
- Date: 2026-11-29

## Context
At night the maintainer could not see the tail lights of cars and trailers ahead, only their brake lights. The
lights are on (a zoomed screenshot shows small red points without the red road spill of a Better Flares brake light);
they are drawn too small to read at a distance. Every AI car, truck and trailer model in the DriveDogs AI Traffic and
Trailers & Cargo packs uses Better Flares Base 4.9.1's tail units (`flare.vehicle.rearl` 1,237 + 275 models,
`bf_r2` 360, plus `_nolgh` / `low` variants), and no loaded mod redefines them. Better Flares draws them with sprite
`bf_r1` / `bf_r2` at `default_scale` 0.55, growing x5 to 60 m; the brake light grows from 1.2 x4 to 80 m. Same atlas,
same material, same mesh size: past 80 m the tail glare is about 57% of the brake glare's width. The tail light's
own light (6 cd, range 4 m) is gone by 40 m, as in the base game.

Options considered:
1. A tail-light lever in DriveDogs: Better Flares More Visibility. Rejected: that mod is headlights only (family
   layout "A") and has an experiment branch in flight.
2. AI Traffic pack only: its own tail unit and a hookup rename at build. Rejected: vanilla AI the pack does not
   replace and every trailer would keep the dim look.
3. Its own add-on that ships the Better Flares files defining the tail units. **Chosen** (maintainer, 2026-11-29).

## Decision
- Ship whole copies (ETS2 replaces whole files) of Better Flares Base's `unit/hookup/vehicle/flare/`
  `vehicle_rearl.sii`, `vehicle_rearl_low.sii`, `vehicle_rearl_nolgh.sii` and `bf2_rearl.sii`, **generated** by
  `tools/generate_taillights.py` from the extracted Better Flares Base, never hand-edited.
- Only the sprite scaling value tokens (`default_scale`, `scale_factor`, `scaling_end_distance`) of units that draw a
  sprite change; tokens equal to Better Flares' stay byte-identical; units without a sprite are copied unchanged.
  The light block is never touched: the tail light keeps lighting the road and bodywork as Better Flares does.
- Guards: each tail unit with a sprite must be `light_type: parking`, use `bf_r1` or `bf_r2`, and carry each scaling
  key exactly once; the unit list of every output equals Better Flares'; `--neutral` must reproduce Better Flares
  byte-for-byte. A failed guard means Better Flares changed its design: look again before regenerating.
- The size curve is assumed linear between `scaling_start_distance` and `scaling_end_distance`, constant outside
  (`default_scale x (1 + (scale_factor - 1) x t)`); the report the generator prints uses it.
- This mod owns these four paths alone in the DriveDogs family (one owner per path).

## Consequences
- Every vehicle using the standard tail units changes: AI and trailers, and any player truck or trailer with
  standard tail lights. Mod lamps with their own units (TruckParts' `vehicle_bct_parking`, ...) do not.
- A Better Flares update needs a regenerate (and the guards tell when its design moved).
- Files derived from Better Flares' own are shipped: no public upload before Avelium agrees (as CityLights).
- When Better Flares and the DriveDogs add-ons merge into one pack, these four files can go in as they are, above
  Better Flares Base.
