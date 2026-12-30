import math
from build123d import *

# Watertight revolved B-Rep DAC40740042 (40 x 74 x 42 mm), 21 solids (<= 25 for full BRepCheck)
pitch_r = 28.5
ball_r = 4.0
row_z = 10.5

# 1. Outer Ring via clean 2D sketch revolve in Plane.XZ (local X = radial, local Y = axial Z)
with BuildPart() as outer_bp:
    with BuildSketch(Plane.XZ) as sk_o:
        with Locations((33.9, 0.0)):
            Rectangle(6.2, 42.0)
        for zc in (-row_z, row_z):
            with Locations((pitch_r, zc)):
                Circle(radius=ball_r, mode=Mode.SUBTRACT)
        chamfer(sk_o.vertices().sort_by(Axis.X)[-2:], length=1.0)
    revolve(axis=Axis.Z)
outer_ring = outer_bp.part
outer_ring.label = "Outer_Ring_OD74x42"

# 2. Split Dual Inner Rings via clean 2D sketch revolve
inner_rings = []
for idx, (z_mid, zc, corner_y) in enumerate([(-10.5, -row_z, -21.0), (10.5, row_z, 21.0)]):
    with BuildPart() as in_bp:
        with BuildSketch(Plane.XZ) as sk_i:
            with Locations((23.1, z_mid)):
                Rectangle(6.2, 21.0)
            with Locations((pitch_r, zc)):
                Circle(radius=ball_r, mode=Mode.SUBTRACT)
            inner_v = [
                v for v in sk_i.vertices()
                if abs(v.X - 20.0) < 0.05 and abs(v.Y - corner_y) < 0.05
            ]
            chamfer(inner_v, length=1.0)
        revolve(axis=Axis.Z)
    ir = in_bp.part
    ir.label = f"Inner_Ring_{idx+1}_ID40"
    inner_rings.append(ir)

# 3. Two Seal Shields via revolve
seals = []
for idx, zs in enumerate([-19.2, 19.2]):
    with BuildPart() as s_bp:
        with BuildSketch(Plane.XZ):
            with Locations((28.5, zs)):
                Rectangle(4.6, 1.2)
        revolve(axis=Axis.Z)
    sl = s_bp.part
    sl.label = f"Seal_Shield_{idx+1}"
    seals.append(sl)

# 4. Two rows of 8 Rolling Balls (total solids = 1 + 2 + 2 + 16 = 21 <= 25)
balls = []
for row_i, zc in enumerate([-row_z, row_z]):
    for bi in range(8):
        ang = 2.0 * math.pi * bi / 8.0
        b = Pos(pitch_r * math.cos(ang), pitch_r * math.sin(ang), zc) * Sphere(radius=ball_r)
        b.label = f"Ball_R{row_i+1}_{bi+1}"
        balls.append(b)

part = Compound(label="CHKZ_DAC40740042_40x74x42", children=[outer_ring] + inner_rings + seals + balls)
