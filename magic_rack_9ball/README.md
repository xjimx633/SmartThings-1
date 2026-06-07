# 9-Ball Magic Rack — Bambu X1 Carbon

A flat template that drops onto the cloth and locates the nine object balls in a
tight diamond (1-2-3-2-1). Each ball rests essentially on the cloth and is
centered by the rim of its pocket. Break through it, or lift it away once the
balls are set.

## Files to transfer to the printer

| File | Use |
|------|-----|
| **`magic_rack_9ball.3mf`** | **Preferred.** Import into Bambu Studio, slice, send to the X1C. |
| `magic_rack_9ball.stl`     | Same geometry as the 3MF if your workflow prefers STL. |
| `generate_rack.py`         | Parametric source — re-run to tweak any dimension. |
| `preview.png`              | What it looks like. |

> A Bambu printer prints a sliced `.gcode.3mf` produced by **Bambu Studio** for
> your exact filament and plate. That step depends on your machine/filament
> profile and can't be baked in here, so transfer the model `.3mf`, slice it in
> Bambu Studio (or Bambu Handy / cloud), and print. It loads pre-centered on the
> 256 × 256 plate.

## Print settings (X1 Carbon)

The part is a 3 mm-thin flat frame, so it's quick and easy:

- **Material:** PLA or PETG (PETG is a bit tougher and less likely to curl). Matte PLA looks great.
- **Layer height:** 0.20 mm
- **Walls / wall loops:** 3–4 (with 3 mm thickness and 0.2 mm layers the part is
  nearly all walls — strength comes from perimeters)
- **Top/bottom layers:** 4 each
- **Infill:** 25–40 % gyroid (barely any interior to fill)
- **Supports:** **None** — the pocket walls are vertical and the lead-in
  counterbore is a self-supporting 45°-ish step.
- **Brim:** 3–5 mm. It's a large, thin, flat footprint; a brim guarantees the
  corners stay stuck.
- **Plate:** any. Auto-orient is unnecessary — print it flat as oriented.
- Estimated ~28 g / well under 2 h depending on speed.

Lay it flat on the bed exactly as imported (3 mm tall). It fits the 256 × 256
plate with room to spare (footprint 144.6 × 228.5 mm).

## Geometry (all parametric in `generate_rack.py`)

| Parameter | Value | Notes |
|-----------|-------|-------|
| Ball diameter | 57.15 mm | 2.25" standard pool ball |
| Center spacing | 57.30 mm | ball Ø + 0.15 mm so real balls always seat |
| Plate thickness | 3.0 mm | |
| Pocket bore Ø | 21.0 mm | centering rim at z = 2 mm hugs the ball |
| Top opening Ø | 23.0 mm | 1 mm counterbore = drop-in lead-in |
| Ring wall | 4.5 mm | |
| Web/strut width | 10.0 mm | |

A ball resting on the cloth has cross-section radius `f(z) = sqrt(2·R·z − z²)`.
The pocket bore radius is set to `f(2 mm)` so the rim contacts and centers the
ball just above the cloth while the balls touch each other at their equators — a
consistent, tight rack.

### Tuning tips

Edit the constants at the top of `generate_rack.py`, then `python3 generate_rack.py`:

- Balls a touch loose/tight in the rack → adjust `SPACING` by ±0.1 mm.
- Want it sturdier / less flexible → raise `THICK` to 4–5 mm (the bore auto-resizes).
- Want bigger open windows / less plastic → lower `WALL` and `STRUT_W`.
