#!/usr/bin/env python3
"""
Generates the add-on's tail-light flare units from Better Flares Base (ADR-0001).

Better Flares Base draws the vehicle tail-light sprite (`light_type: parking`, red) on the lamp locator itself, while
every brake unit pushes its sprite 0.2 m out (`visual_offset: 0.2`). Many vehicle models place the lamp locator just
behind their own lamp lens (AI pack 1.7.3: 45% of tail locators within 0.1 m), so the engine hides the tail sprite
and cars and trailers ahead show no tail glare at night until they brake. For each BF Base file in FILES this writes
a whole copy (ETS2 replaces whole files) to the same path under src/, where every unit that draws a sprite gains a
`visual_offset` line and, when a size lever is set, new sprite scaling value tokens. Everything else - sprite model,
light source (`.sui` includes, `range`), direction, units without a sprite - stays BF's byte for byte, line endings
included. A file equal to its source is not written. Re-run after every Better Flares update.

    python tools/generate_taillights.py                 # regenerate src/unit/hookup/vehicle/flare
    python tools/generate_taillights.py --check         # fail if src/ is stale (no writes)
    python tools/generate_taillights.py --neutral --out <dir>   # identity run: must equal BF byte-for-byte
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_ROOT = ROOT / "src"
FLARE_DIR = "unit/hookup/vehicle/flare"     # every generated file lives here, and nothing else does

sys.path.insert(0, str(Path.home() / ".agent-brains/profiles/scs-mod-developer/skills/megapack/scripts"))
from megapack import reference_root, repo_game  # noqa: E402

BF_VERSION = "4.9.1"
BF_BASE = reference_root(repo_game(ROOT)) / "local" / "better-flares" / BF_VERSION / "bf_base_v4.9.1"

# Better Flares Base files that define the tail-light units (`rearl`, `rearllow`, `rearl_nolgh`, `bf_r2*`).
# `vehicle_rearl_nofl.sii` / `vehicle_rearl_noflr.sii` draw no sprite, so there is nothing to change in them.
FILES = ("vehicle_rearl.sii", "vehicle_rearl_low.sii", "vehicle_rearl_nolgh.sii", "bf2_rearl.sii")
TAIL_SPRITES = {"/model/flare/bf_r1.pmd", "/model/flare/bf_r2.pmd"}   # BF's red tail sprites; anything else: BF changed

# --- Levers (log every test build in docs/tuning.md) ----------------------------------------------------
# Sprite size at distance d (engine, assumed linear between start and end, constant outside):
#     default_scale x (1 + (scale_factor - 1) x clamp((d - start) / (end - start), 0, 1))
# default_scale_mult   x BF's default_scale (the size up close)          1.0 = BF's
# scale_factor         growth factor reached at scaling_end_distance     None = BF's
# scaling_end_distance distance [m] where growth stops                   None = BF's
# visual_offset        sprite pushed out of the lamp along its direction [m]; BF's brake uses 0.2   None = none (BF's)
LEVERS = dict(default_scale_mult=1.0, scale_factor=None, scaling_end_distance=None, visual_offset=0.2)
NEUTRAL = dict(default_scale_mult=1.0, scale_factor=None, scaling_end_distance=None, visual_offset=None)
# ---------------------------------------------------------------------------------------------------------

SCALING_KEYS = ("default_scale", "scale_factor", "scaling_start_distance", "scaling_end_distance")
UNIT_RE = re.compile(r"flare_vehicle\s*:\s*(\S+)\s*\{([^{}]*)\}")
BRAKE_REF = (1.2, 4.0, 0.0, 80.0)            # BF Base 4.9.1 brake (`brakel`, `bf_br2`), for the report only
END_LINE_RE = re.compile(r"(?m)^([ \t]*)scaling_end_distance[ \t]*:[^\r\n]*(\r?\n)")


class GenError(RuntimeError):
    pass


def value_re(key: str) -> re.Pattern:
    return re.compile(rf"(?m)^([ \t]*{key}[ \t]*:[ \t]*)([-+0-9.eE]+)")


def attr(block: str, key: str) -> str | None:
    hits = re.findall(rf'(?m)^[ \t]*{key}[ \t]*:[ \t]*"?([^"\r\n#]*?)"?[ \t]*(?:#.*)?\r?$', block)
    if len(hits) > 1:
        raise GenError(f"{key} set {len(hits)} times")
    return hits[0] if hits else None


def fmt(value: float, like: str) -> str:
    """Format like BF's token: keep a decimal point when BF wrote one ("5.0"), none when it didn't ("60")."""
    text = f"{value:.4f}".rstrip("0").rstrip(".")
    if "." in like and "." not in text:
        text += ".0"
    return text


def size_at(scaling: tuple, d: float) -> float:
    scale, factor, start, end = scaling[:4]
    t = min(max((d - start) / (end - start), 0.0), 1.0) if end > start else 1.0
    return scale * (1 + (factor - 1) * t)


def restyle(name: str, block: str, levers: dict) -> tuple[str, tuple, tuple]:
    """Return (new block, BF scaling + offset, new scaling + offset) for one unit that draws a sprite."""
    if attr(block, "light_type") != "parking":
        raise GenError(f"{name}: light_type {attr(block, 'light_type')!r}, expected parking (tail light)")
    model = attr(block, "model")
    if model not in TAIL_SPRITES:
        raise GenError(f"{name}: sprite {model!r} is not a BF tail sprite {sorted(TAIL_SPRITES)}")
    tokens = {}
    for key in SCALING_KEYS:
        hits = value_re(key).findall(block)
        if len(hits) != 1:
            raise GenError(f"{name}: {key} found {len(hits)} times, expected once (BF changed its design?)")
        tokens[key] = hits[0][1]
    if attr(block, "visual_offset") is not None:
        raise GenError(f"{name}: BF now sets visual_offset {attr(block, 'visual_offset')!r} on a tail unit - "
                       "re-check whether this add-on is still needed (ADR-0001)")
    old = tuple(float(tokens[k]) for k in SCALING_KEYS) + (None,)
    new = {
        "default_scale": old[0] * levers["default_scale_mult"],
        "scale_factor": old[1] if levers["scale_factor"] is None else levers["scale_factor"],
        "scaling_start_distance": old[2],
        "scaling_end_distance": old[3] if levers["scaling_end_distance"] is None else levers["scaling_end_distance"],
    }
    if new["scale_factor"] > 1 and new["scaling_end_distance"] <= new["scaling_start_distance"]:
        raise GenError(f"{name}: scaling_end_distance must exceed scaling_start_distance")
    out = block
    for key in SCALING_KEYS:
        if abs(new[key] - float(tokens[key])) < 1e-9:
            continue                                     # untouched token stays byte-identical
        text = fmt(new[key], tokens[key])
        out = value_re(key).sub(lambda m, t=text: m.group(1) + t, out, count=1)
    offset = levers["visual_offset"]
    if offset is not None:
        if offset <= 0:
            raise GenError(f"{name}: visual_offset must be > 0 (None = none)")
        ends = END_LINE_RE.findall(out)
        if len(ends) != 1:
            raise GenError(f"{name}: no single scaling_end_distance line to put visual_offset after")
        line = f"{ends[0][0]}visual_offset: {fmt(offset, '0.0')}{ends[0][1]}"   # BF's brake style: "\tvisual_offset: 0.2"
        out = END_LINE_RE.sub(lambda m: m.group(0) + line, out, count=1)
    return out, old, tuple(new[k] for k in SCALING_KEYS) + (offset,)


def generate(levers: dict) -> tuple[dict[str, bytes], list[tuple]]:
    """{relative path: bytes} for every file whose output differs from BF's, and a report row per unit."""
    outputs, report = {}, []
    for fname in FILES:
        src = BF_BASE / FLARE_DIR / fname
        if not src.is_file():
            raise GenError(f"{src}: missing - extract Better Flares Base {BF_VERSION} (extract-reference)")
        raw = src.read_bytes()
        text = raw.decode("utf-8")
        units_in = UNIT_RE.findall(text)
        if not units_in:
            raise GenError(f"{src}: no flare_vehicle units")
        pieces, pos, changed = [], 0, False
        for m in UNIT_RE.finditer(text):
            name, block = m.group(1), m.group(2)
            pieces.append(text[pos:m.start(2)])
            if attr(block, "model") is None:
                pieces.append(block)
                report.append((fname, name, None, None))
            else:
                new_block, old, new = restyle(name, block, levers)
                pieces.append(new_block)
                changed |= new_block != block
                report.append((fname, name, old, new))
            pos = m.end(2)
        pieces.append(text[pos:])
        out = "".join(pieces)
        if [u[0] for u in UNIT_RE.findall(out)] != [u[0] for u in units_in]:
            raise GenError(f"{fname}: unit list changed while editing")
        if changed:
            outputs[f"{FLARE_DIR}/{fname}"] = out.encode("utf-8")
    return outputs, report


def print_report(report: list[tuple]) -> None:
    dists = (30, 60, 100, 200)
    print(f"{'unit':28s} {'scale':>6s} {'factor':>6s} {'end':>5s} {'offset':>6s}   size at "
          + " / ".join(f"{d} m" for d in dists))
    for fname, name, old, new in report:
        if old is None:
            print(f"{name:28s} (no sprite, copied as BF has it)")
            continue
        for label, s in (("BF", old), ("new", new)):
            sizes = " / ".join(f"{size_at(s, d):4.2f}" for d in dists)
            off = "-" if s[4] is None else f"{s[4]:.3g}"
            print(f"{(name if label == 'BF' else ''):28s} {s[0]:6.3g} {s[1]:6.3g} {s[3]:5.0f} {off:>6s}   {sizes}  {label}")
    sizes = " / ".join(f"{size_at(BRAKE_REF, d):4.2f}" for d in dists)
    print(f"{'(brake, BF, reference)':28s} {BRAKE_REF[0]:6.3g} {BRAKE_REF[1]:6.3g} {BRAKE_REF[3]:5.0f} {'0.2':>6s}   {sizes}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="compare with src/ and fail if stale; write nothing")
    ap.add_argument("--neutral", action="store_true", help="identity levers (needs --out)")
    ap.add_argument("--out", type=Path, help="write to this folder instead of src/")
    args = ap.parse_args()
    if args.neutral and not args.out:
        ap.error("--neutral writes BF's own files: give --out <dir>, never src/")

    try:
        outputs, report = generate(NEUTRAL if args.neutral else LEVERS)
    except GenError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if args.neutral:
        if outputs:
            print(f"ERROR: identity run changed {sorted(outputs)}", file=sys.stderr)
            return 1
        for fname in FILES:                              # write BF's files so the round trip can be diffed
            dst = args.out / FLARE_DIR / fname
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes((BF_BASE / FLARE_DIR / fname).read_bytes())
        print(f"identity run: {len(FILES)} files equal Better Flares Base {BF_VERSION}, copied to {args.out}")
        return 0

    root = args.out or OUT_ROOT
    owned = root / FLARE_DIR
    present = {p.relative_to(root).as_posix() for p in owned.rglob("*") if p.is_file()} if owned.is_dir() else set()
    stale = sorted(rel for rel, data in outputs.items()
                   if not (root / rel).is_file() or (root / rel).read_bytes() != data)
    extra = sorted(present - set(outputs))

    if args.check:
        if stale or extra:
            for rel in stale:
                print(f"stale: {rel}", file=sys.stderr)
            for rel in extra:
                print(f"not generated: {rel}", file=sys.stderr)
            print("ERROR: src/ does not match the generator - run tools/generate_taillights.py", file=sys.stderr)
            return 1
        print(f"check: {len(outputs)} files up to date")
        return 0

    for rel in stale:
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(outputs[rel])
    for rel in extra:
        (root / rel).unlink()
    print_report(report)
    print(f"\nwrote {len(stale)}, unchanged {len(outputs) - len(stale)}, removed {len(extra)} "
          f"(Better Flares Base {BF_VERSION}, levers {LEVERS})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
