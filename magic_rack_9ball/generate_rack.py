#!/usr/bin/env python3
"""
Parametric generator for a 9-ball "magic rack" template.

A magic rack is a flat template that drops onto the cloth and locates the nine
object balls in a tight diamond (1-2-3-2-1).  Each ball rests (essentially) on
the cloth and is centered laterally by the rim of its pocket; you can break
through the rack or simply lift it away once the balls are set.

Geometry rationale
------------------
* Pool ball diameter = 2.25 in = 57.15 mm  (R = 28.575 mm).
* Balls are racked on a triangular lattice with neighbour spacing = ball
  diameter, so the rack is tight/"frozen".  We use 57.30 mm (+0.15 mm) so that
  real balls (which run 56.9-57.3 mm) always seat without binding.
* A ball sitting on the cloth has cross-section radius f(z) = sqrt(2*R*z - z^2)
  at height z above the cloth.  To center the ball, the pocket's controlling
  rim must have radius f(z) at that height.  We place that rim at z = (t - cb)
  and add a shallow counterbore above it as a drop-in lead-in.

Output: watertight STL + 3MF, ready to import and slice in Bambu Studio for the
X1 Carbon.
"""

import math
import numpy as np
import trimesh
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
from shapely import affinity

# ----------------------------------------------------------------------------
# Parameters (millimetres) -- edit these to taste
# ----------------------------------------------------------------------------
BALL_D      = 57.15          # standard pool ball diameter (2.25")
R           = BALL_D / 2.0
SPACING     = 57.30          # ball-center spacing (D + 0.15 clearance)
THICK       = 3.0            # rack plate thickness
COUNTERBORE = 1.0            # depth of top drop-in lead-in
WALL        = 4.5            # ring wall thickness around each pocket
STRUT_W     = 10.0           # width of the connecting webs (truss struts)
FILLET      = 1.5            # fillet radius at strut/ring junctions
SEG         = 160            # circle facet count (smoothness)

def f(z):
    """Cross-section radius of a ball (resting on cloth) at height z."""
    return math.sqrt(max(2.0 * R * z - z * z, 0.0))

BORE_R      = f(THICK - COUNTERBORE)   # centering rim radius
TOP_R       = BORE_R + COUNTERBORE     # widened top opening
NODE_R      = BORE_R + WALL            # outer radius of each pocket ring

# ----------------------------------------------------------------------------
# 9-ball diamond lattice (1-2-3-2-1)
# ----------------------------------------------------------------------------
dy = SPACING * math.sqrt(3.0) / 2.0
P = {
    0: (0.0,            0.0),
    1: (-SPACING / 2,   dy),
    2: ( SPACING / 2,   dy),
    3: (-SPACING,       2 * dy),
    4: ( 0.0,           2 * dy),   # the 9-ball, dead center
    5: ( SPACING,       2 * dy),
    6: (-SPACING / 2,   3 * dy),
    7: ( SPACING / 2,   3 * dy),
    8: ( 0.0,           4 * dy),
}
# Adjacent (touching) ball pairs -> truss struts
EDGES = [
    (0, 1), (0, 2),
    (1, 2), (1, 3), (1, 4), (2, 4), (2, 5),
    (3, 4), (4, 5),
    (3, 6), (4, 6), (4, 7), (5, 7),
    (6, 7),
    (6, 8), (7, 8),
]

# ----------------------------------------------------------------------------
# Build the 2D frame: rings at each node + connecting struts, then punch pockets
# ----------------------------------------------------------------------------
rings  = [Point(P[i]).buffer(NODE_R, resolution=SEG // 4) for i in P]
struts = [LineString([P[a], P[b]]).buffer(STRUT_W / 2.0, cap_style=2)
          for a, b in EDGES]

frame = unary_union(rings + struts)
# round the junctions for strength + looks
frame = frame.buffer(FILLET, join_style=1).buffer(-FILLET, join_style=1)

bores = unary_union([Point(P[i]).buffer(BORE_R, resolution=SEG // 4) for i in P])
top_bores = unary_union([Point(P[i]).buffer(TOP_R, resolution=SEG // 4) for i in P])

lower_poly = frame.difference(bores)      # 0 .. THICK-COUNTERBORE
upper_poly = frame.difference(top_bores)  # THICK-COUNTERBORE .. THICK

# center the part on the build plate
cx = sum(p[0] for p in P.values()) / len(P)
cy = sum(p[1] for p in P.values()) / len(P)
lower_poly = affinity.translate(lower_poly, -cx, -cy)
upper_poly = affinity.translate(upper_poly, -cx, -cy)

# ----------------------------------------------------------------------------
# Extrude to 3D and union
# ----------------------------------------------------------------------------
lower = trimesh.creation.extrude_polygon(lower_poly, height=THICK - COUNTERBORE)
upper = trimesh.creation.extrude_polygon(upper_poly, height=COUNTERBORE)
upper.apply_translation([0, 0, THICK - COUNTERBORE])

rack = trimesh.boolean.union([lower, upper], engine="manifold")
rack.merge_vertices()
rack.remove_degenerate_faces() if hasattr(rack, "remove_degenerate_faces") else None
rack.fix_normals()

assert rack.is_watertight, "mesh is not watertight!"
assert rack.is_winding_consistent, "winding inconsistent!"

# ----------------------------------------------------------------------------
# Export + report
# ----------------------------------------------------------------------------
import os
here = os.path.dirname(os.path.abspath(__file__))
stl = os.path.join(here, "magic_rack_9ball.stl")
tmf = os.path.join(here, "magic_rack_9ball.3mf")
rack.export(stl)
rack.export(tmf)

bb = rack.bounds
size = bb[1] - bb[0]
print("=== 9-ball magic rack ===")
print(f"ball diameter        : {BALL_D:.2f} mm")
print(f"center spacing       : {SPACING:.2f} mm")
print(f"plate thickness      : {THICK:.2f} mm")
print(f"pocket bore radius   : {BORE_R:.2f} mm  (dia {2*BORE_R:.2f})  centering rim @ z={THICK-COUNTERBORE:.1f}")
print(f"top opening radius   : {TOP_R:.2f} mm  (dia {2*TOP_R:.2f})")
print(f"pocket ring outer    : {NODE_R:.2f} mm")
print(f"web (strut) width    : {STRUT_W:.2f} mm")
print(f"footprint  (X,Y)     : {size[0]:.1f} x {size[1]:.1f} mm   (X1C bed 256 x 256)")
print(f"height               : {size[2]:.2f} mm")
print(f"watertight           : {rack.is_watertight}")
print(f"volume               : {rack.volume/1000.0:.2f} cm^3")
print(f"triangles            : {len(rack.faces)}")
print(f"wrote                : {stl}")
print(f"wrote                : {tmf}")
