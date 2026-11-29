# Tuning log

One round per test build. Levers live at the top of `tools/generate_taillights.py`; sizes are the sprite scale the
generator reports (Better Flares' brake light for reference: 2.55 / 3.90 / 4.80 / 4.80 at 30 / 60 / 100 / 200 m).

| Round | Build | default_scale_mult | scale_factor | scaling_end_distance | size 30 / 60 / 100 / 200 m | Verdict |
|---|---|---|---|---|---|---|
| BF | Better Flares Base 4.9.1 | 1.0 | 5 | 60 | 1.65 / 2.75 / 2.75 / 2.75 | tail lights of cars and trailers ahead can't be seen, only when braking (2026-11-29) |
| T1 | 1.0.0-dev.1 | 1.0 | 8 | 100 | 1.71 / 2.86 / 4.40 / 4.40 | pending |

`rearllow` uses the same values; `bf_r2low` starts at 0.5 (T1: 1.55 / 2.60 / 4.00 / 4.00).

## T1 (1.0.0-dev.1)
Keep Better Flares' look up close, grow further: about Better Flares' size up to 60 m, 1.6 times it (2.6 times the
area) from 100 m on, still below the brake glare (4.8) so braking stands out.

Test: night, motorway and a two-lane road, Better Flares Base + Traffic Addon, AI Traffic and Trailers & Cargo
loaded, this mod on top.
1. Follow a car and a truck with trailer at a steady speed, 50 m, 100 m, 200 m and more: are the tail lights there?
2. When they brake, does the brake light still stand out clearly from the tail lights?
3. Close up (under 30 m): does the tail glare look the same as before (not bloated)?
4. Your own trailer and truck in the mirrors: acceptable?
5. `game.log`: no new errors (unit files load: no `flare.vehicle.rearl` / `bf_r2` errors).

Too faint far away -> raise `scale_factor` (or `scaling_end_distance`); too strong far away -> lower `scale_factor`;
too large up close -> lower `default_scale_mult`.
