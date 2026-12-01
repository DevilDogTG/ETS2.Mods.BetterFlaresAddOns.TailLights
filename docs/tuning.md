# Tuning log

One round per test build. Levers live at the top of `tools/generate_taillights.py`; sizes are the sprite scale the
generator reports (Better Flares' brake light for reference: 2.55 / 3.90 / 4.80 / 4.80 at 30 / 60 / 100 / 200 m,
`visual_offset` 0.2).

| Round | Build | default_scale_mult | scale_factor | scaling_end_distance | visual_offset | size 30 / 60 / 100 / 200 m | Verdict |
|---|---|---|---|---|---|---|---|
| BF | Better Flares Base 4.9.1 | 1.0 | 5 | 60 | none | 1.65 / 2.75 / 2.75 / 2.75 | tail lights of cars and trailers ahead can't be seen, only when braking (2026-11-29) |
| T1 | 1.0.0-dev.1 | 1.0 | 8 | 100 | none | 1.71 / 2.86 / 4.40 / 4.40 | no change (2026-11-29): close behind, cars show the lit tail lens but no tail glare at all; only brake glares show. Not a size problem |
| T2 | 1.0.0-dev.2 | 1.0 | 5 (BF) | 60 (BF) | 0.2 | 1.65 / 2.75 / 2.75 / 2.75 | **pass** (2026-11-30): tail lights of cars ahead visible without braking; brake still stands out clearly on the lamp and the road; game.log clean |

`rearllow` uses the same values; `bf_r2low` starts at 0.5 (BF / T2: 1.50 / 2.50 / 2.50 / 2.50).

Released: **1.0.0** ships the T2 values (dev.2, passed 2026-11-30).

## T1 (1.0.0-dev.1): result
Bigger at a distance, same up close. The night screenshots (2026-11-29) showed the tail lamps' lit lenses on cars
10-30 m ahead but no glare sprite around them, at any distance; only brake glares. A sprite that is not drawn does
not get visible by growing it, so size was not the cause.

What differs between the two units on the same lamp: Better Flares gives every brake unit `visual_offset: 0.2` (the
sprite is drawn 0.2 m out from the lamp along its direction; base game brake 0.7) and no tail unit any, so the tail
sprite sits on the locator. A ray test on the AI Traffic 1.7.3 build (2,985 models, ray from each lamp locator to a
chase camera 20 m behind and 2 m up) finds the model's own geometry - the lamp lens - within 0.1 m in front of 45% of
the tail locators (1,360 of 3,009, on 621 models); brake locators are placed the same way (44%) but their 0.2 m
offset clears the lens. The two sprites are equally bright (same material and atlas; vertex colours: tail halo 38 /
core 127,33,12, brake 25-31 / 127,64,64), so the brake glare showing and the tail glare not points at the offset.

## T2 (1.0.0-dev.2): result
Pass (maintainer's night drive, 2026-11-30): the tail lights of cars ahead are visible without braking, and braking
still stands out clearly, on the lamp and as the red light on the road. `game.log` of that drive: dev.2 mounted above
Better Flares Base, no error or warning about flares or the tail-light units (the log's errors are unrelated: missing
truck accessory and tyre files, licence plates, job generation). Not reported separately: items 2 (distance) and 4
(own truck in the mirrors). Size levers stay at Better Flares' values; T2 is the 1.0.0 setting.

## T2 (1.0.0-dev.2): test
`visual_offset: 0.2` (Better Flares' brake value) on every tail unit that draws a sprite; size back to Better Flares'
(one change at a time).

Test: night, motorway and a two-lane road, Better Flares Base + Traffic Addon, AI Traffic and Trailers & Cargo
loaded, this mod on top.
1. Close behind a car (10-30 m): is there now a red glare around each tail lamp, not only the lit lens?
2. Follow cars and a truck with trailer at 50 m, 100 m, 200 m and more: are the tail lights there?
3. When they brake, does the brake light still stand out clearly from the tail lights?
4. Your own truck and trailer in the mirrors: acceptable (the glare sits 0.2 m out from the lamp, like the brake's)?
5. `game.log`: no new errors (no `flare.vehicle.rearl` / `bf_r2` errors).

Glare now there but too faint far away -> size levers (T1's `scale_factor` 8 / `scaling_end_distance` 100 are the
next step); some models still without a tail glare -> note which ones (screenshot) before raising `visual_offset`
(a larger offset floats the glare behind the car).
