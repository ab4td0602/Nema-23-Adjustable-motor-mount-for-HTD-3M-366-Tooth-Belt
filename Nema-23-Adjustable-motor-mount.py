  # MIT License
#
# Copyright (c) 2026 James Smith (ab4td0602)
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import math
from collections import namedtuple
import FreeCAD as App
import Part

# Pulley width envelope: max 15.0 mm wide; narrower (such as 10.0 mm HTD 3M) is acceptable.
MAX_PULLEY_WIDTH_MM = 15.0

MountParams = namedtuple("MountParams", [
    "doc_name",
    "target_cl",              # Screw / 72T pulley centerline height above base reference (mm)
    "measured_cl_z",          # Measured motor shaft centerline height above Z=0 datum (mm)
    "motor_pad_thick",        # Added thickness on motor mount for clean seating (mm)
    "flange_od",              # 72T pulley flange OD (mm)
    "belt_thick",             # Belt thickness outside pulley OD (mm)
    "belt_clearance",         # Minimum clearance above deck / gussets (mm)
    "max_pulley_width",       # Max allowed pulley width (<= 15.0 mm; narrower is fine) (mm)
    "motor_flange_size",
    "motor_body_size",
    "slot_travel",            # Total X tensioning travel (8.0 mm = 0 +/- 4.0 mm around center_distance)
    "motor_wall_thick",
    "base_plate_thick",
    "motor_inner_width",
    "gusset_thick",
    "gusset_angle_deg",
    "pilot_bore_dia",
    "nema23_bolt_spacing",
    "nema23_bolt_dia",
    "hex_across_flats",
    "hex_pocket_depth",
    "center_distance",
    "bk_pad_extra_x",
    "foot_ext_len",
    "foot_hole_dia",
    "foot_hex_flats",
    "foot_hex_depth",
    "dowel_dia",
    "dowel_pitch_x",
    "dowel_y",
    "min_hole_wall",
    "rear_support_thick",
    "upper_clamp_thick",
    "saddle_touch_margin",
    "rear_support_extra_w",
    "rear_support_len_y",
    "rear_cradle_w",
    "rear_hole_end_inset",
    "rear_hole_dia",
    "rear_hex_flats",
    "rear_hex_depth",
])

PARAMS = MountParams(
    doc_name="BallScrew_BK_Ext_And_Rear40CL",
    target_cl=40.0,               # 40.0 mm screw / 72T pulley centerline (15.0 mm riser on BK12)
    measured_cl_z=47.9,           # Measured: 28.8 mm bore bottom edge + (38.2 / 2) = 47.9 mm
    motor_pad_thick=8.0,
    flange_od=70.0,
    belt_thick=2.0,
    belt_clearance=3.0,
    max_pulley_width=MAX_PULLEY_WIDTH_MM,  # <= 15.0 mm max pulley width; 10 mm belts/pulleys fit
    motor_flange_size=57.0,
    motor_body_size=56.4,
    slot_travel=8.0,              # 0 +/- 4.0 mm tensioning travel (108.5 to 116.5 mm)
    motor_wall_thick=10.0,
    base_plate_thick=8.0,
    motor_inner_width=76.0,
    gusset_thick=7.0,
    gusset_angle_deg=45.0,
    pilot_bore_dia=38.2,          # Kept at 38.2 mm (no extra +0.1 mm added to pilot bore)
    nema23_bolt_spacing=47.14,
    nema23_bolt_dia=5.5,
    hex_across_flats=8.25,        # Rounded-end slot width for M5 nut anti-rotation
    hex_pocket_depth=2.5,         # 2.5 mm pocket depth on Y = 0 face
    center_distance=112.5,
    bk_pad_extra_x=12.0,
    foot_ext_len=35.0,
    foot_hole_dia=6.6,
    foot_hex_flats=10.2,
    foot_hex_depth=4.5,
    dowel_dia=4.15,               # 4.05 mm + 0.1 mm print clearance
    dowel_pitch_x=47.14 - 15.0,
    dowel_y=12.5,
    min_hole_wall=3.5,
    rear_support_thick=24.0,      # Supports 19.7 mm lower saddle + 2.5 mm hex pocket cleanly
    upper_clamp_thick=24.0,       # Upper clamp block thickness with 2.5 mm bottom hex captures
    saddle_touch_margin=0.0,
    rear_support_extra_w=48.0,
    rear_support_len_y=30.0,
    rear_cradle_w=56.7,           # 56.4 mm motor body + 0.3 mm slip clearance
    rear_hole_end_inset=10.0,
    rear_hole_dia=5.6,            # 5.5 mm + 0.1 mm print clearance
    rear_hex_flats=8.25,
    rear_hex_depth=2.5,
)

BLOCK_SPECS = {
    "BK10": {"w": 60.0, "d": 25.0, "cl": 20.0, "hole_d": 6.7, "pitch_x": 46.0, "y_rows": (7.25, 17.75), "dowel": True},
    "BF10": {"w": 60.0, "d": 20.0, "cl": 20.0, "hole_d": 6.7, "pitch_x": 46.0, "y_rows": (10.0,), "dowel": False},
    "BK12": {"w": 60.0, "d": 25.0, "cl": 25.0, "hole_d": 6.7, "pitch_x": 46.0, "y_rows": (7.25, 17.75), "dowel": True},
    "BF12": {"w": 60.0, "d": 20.0, "cl": 25.0, "hole_d": 6.7, "pitch_x": 46.0, "y_rows": (10.0,), "dowel": False},
    "BK15": {"w": 70.0, "d": 27.0, "cl": 28.0, "hole_d": 8.6, "pitch_x": 54.0, "y_rows": (8.25, 18.75), "dowel": True},
    "BF15": {"w": 70.0, "d": 20.0, "cl": 28.0, "hole_d": 8.6, "pitch_x": 54.0, "y_rows": (10.0,), "dowel": False},
}


def log(msg):
    print(msg, flush=True)
    if App.GuiUp:
        try:
            App.Console.PrintMessage(msg + "\n")
        except Exception:
            pass


def upsert_feature(doc_obj, name, shape, label):
    obj = doc_obj.getObject(name)
    if obj is None:
        obj = doc_obj.addObject("Part::Feature", name)
    obj.Shape = shape
    obj.Label = label
    if hasattr(obj, "ViewObject") and obj.ViewObject is not None:
        obj.ViewObject.Visibility = True
    return obj


def apply_cuts(base_shape, tools):
    cur = base_shape
    for idx, t in enumerate(tools):
        if t is None or t.isNull() or t.Volume <= 1e-6:
            continue
        try:
            nxt = cur.cut(t)
            if nxt and not nxt.isNull() and nxt.Volume > 1e-6:
                cur = nxt
            else:
                log(f"  [cut skip {idx}]")
        except Exception as e:
            log(f"  [cut err {idx}]: {e}")
    return cur


def make_obround_xz(cx, y_start, cz, travel_x, dia, depth_y):
    half = travel_x / 2.0
    r = dia / 2.0
    p1 = App.Vector(cx - half, y_start, cz + r)
    p2 = App.Vector(cx + half, y_start, cz + r)
    p3 = App.Vector(cx + half, y_start, cz - r)
    p4 = App.Vector(cx - half, y_start, cz - r)
    mid_r = App.Vector(cx + half + r, y_start, cz)
    mid_l = App.Vector(cx - half - r, y_start, cz)
    wire = Part.Wire([
        Part.makeLine(p1, p2),
        Part.Arc(p2, mid_r, p3).toShape(),
        Part.makeLine(p3, p4),
        Part.Arc(p4, mid_l, p1).toShape(),
    ])
    return Part.Face(wire).extrude(App.Vector(0.0, depth_y, 0.0))


def make_hex_xy(cx, cy, z_start, flats, depth_z):
    r = flats / math.sqrt(3.0)
    pts = [
        App.Vector(cx + r * math.cos(math.radians(60.0 * i)), cy + r * math.sin(math.radians(60.0 * i)), z_start)
        for i in range(6)
    ]
    wire = Part.makePolygon(pts, True)
    return Part.Face(wire).extrude(App.Vector(0.0, 0.0, depth_z))


def safe_dowel_positions(spec, p):
    px, hd, w, d = spec["pitch_x"], spec["hole_d"], spec["w"], spec["d"]
    max_dx = max(0.0, (px / 2.0) - (hd / 2.0) - (p.dowel_dia / 2.0) - p.min_hole_wall)
    dx_val = min(p.dowel_pitch_x / 2.0, max_dx)
    best_y = p.dowel_y
    best_min_dist = -1.0
    for cy in (p.dowel_y, d * 0.5, d * 0.35, d * 0.65):
        if cy - (p.dowel_dia / 2.0) < p.min_hole_wall or (d - cy) - (p.dowel_dia / 2.0) < p.min_hole_wall:
            continue
        min_d = min(
            math.hypot(dx_val - bx, cy - by) - (hd / 2.0) - (p.dowel_dia / 2.0)
            for bx in (-px / 2.0, px / 2.0)
            for by in spec["y_rows"]
        )
        if min_d > best_min_dist:
            best_min_dist = min_d
            best_y = cy
    if best_min_dist < p.min_hole_wall:
        log(f"  [dowel warn] tight wall ({best_min_dist:.2f} mm) on {w} mm block")
    return [(-dx_val, best_y), (dx_val, best_y)]


def custom_riser_height(spec, p):
    return round(max(0.0, p.target_cl - spec["cl"]), 3)


def build_block_riser(doc_obj, name, spec, p, ox, oy):
    h = custom_riser_height(spec, p)
    if h <= 0.0:
        log(f"  [riser skip] {name} needs 0.0 mm riser at target_cl={p.target_cl}")
        return None
    w, d, hd, px = spec["w"], spec["d"], spec["hole_d"], spec["pitch_x"]
    shape = Part.makeBox(w, d, h, App.Vector(-w / 2.0, 0.0, 0.0))

    tools = []
    for sx in (-px / 2.0, px / 2.0):
        for hy in spec["y_rows"]:
            tools.append(Part.makeCylinder(hd / 2.0, h + 4.0, App.Vector(sx, hy, -2.0)))
    if spec.get("dowel", False):
        for dx, dy in safe_dowel_positions(spec, p):
            tools.append(Part.makeCylinder(p.dowel_dia / 2.0, h + 4.0, App.Vector(dx, dy, -2.0)))

    shape = apply_cuts(shape, tools)
    shape.translate(App.Vector(ox, oy, 0.0))
    return upsert_feature(doc_obj, name, shape, f"{name}_{h:.1f}mm")


def build_unique_motor_mount(doc_obj, feature_name, bk_code, p, ox, oy):
    blk = BLOCK_SPECS[bk_code]
    bk_ext_h = custom_riser_height(blk, p)
    swept_flange_w = p.motor_flange_size + p.slot_travel
    eff_inner_w = max(p.motor_inner_width, swept_flange_w + 10.0)
    motor_tot_w = eff_inner_w + (2.0 * p.gusset_thick)

    x_left_edge = -motor_tot_w / 2.0
    x_right_motor = motor_tot_w / 2.0
    x_right_edge = p.center_distance + (blk["w"] / 2.0) + p.bk_pad_extra_x
    bk_ext_w = max(1.0, x_right_edge - x_right_motor)

    motor_deck_top_z = p.base_plate_thick + p.motor_pad_thick
    cl_z_world = p.measured_cl_z
    wall_height = cl_z_world + (p.motor_flange_size / 2.0) + 6.0

    motor_foot = Part.makeBox(
        motor_tot_w,
        p.foot_ext_len,
        motor_deck_top_z,
        App.Vector(x_left_edge, -p.foot_ext_len, 0.0),
    )
    motor_wall = Part.makeBox(
        motor_tot_w,
        p.motor_wall_thick,
        wall_height,
        App.Vector(x_left_edge, -p.motor_wall_thick, 0.0),
    )
    body = motor_foot.fuse(motor_wall)

    if bk_ext_h > 0.0:
        bk_ext = Part.makeBox(
            bk_ext_w,
            p.foot_ext_len,
            bk_ext_h,
            App.Vector(x_right_motor, -p.foot_ext_len, 0.0),
        )
        try:
            body = body.fuse(bk_ext)
        except Exception as e:
            log(f"  [bk ext warn] {e}")

    overhang_r = (p.flange_od / 2.0) + p.belt_thick
    max_gusset_z = max(
        motor_deck_top_z + 3.0,
        cl_z_world - overhang_r - p.belt_clearance,
    )
    one_third_wall_z = wall_height / 3.0
    target_gusset_top_z = max(motor_deck_top_z + 2.0, min(max_gusset_z, one_third_wall_z))

    angle_rad = math.radians(p.gusset_angle_deg)
    y_back_gusset = -p.motor_wall_thick + 0.05
    rise_above_deck = max(1.0, target_gusset_top_z - (motor_deck_top_z - 0.05))
    run_y = rise_above_deck / math.tan(angle_rad)
    y_toe = max(-p.foot_ext_len, y_back_gusset - run_y)
    actual_top_z = (motor_deck_top_z - 0.05) + abs(y_back_gusset - y_toe) * math.tan(angle_rad)

    for gx in (x_left_edge + 0.05, x_right_motor - p.gusset_thick + 0.05):
        pts = [
            App.Vector(gx, y_toe, motor_deck_top_z - 0.05),
            App.Vector(gx, y_back_gusset, motor_deck_top_z - 0.05),
            App.Vector(gx, y_back_gusset, actual_top_z),
        ]
        wire = Part.makePolygon(pts, True)
        g = Part.Face(wire).extrude(App.Vector(max(1.0, p.gusset_thick - 0.1), 0.0, 0.0))
        try:
            body = body.fuse(g)
        except Exception as e:
            log(f"  [gusset warn] {e}")

    cut_z_max = max(wall_height, bk_ext_h, motor_deck_top_z) + 12.0
    tools = []

    tools.append(
        make_obround_xz(
            cx=0.0,
            y_start=-p.motor_wall_thick - 2.0,
            cz=cl_z_world,
            travel_x=p.slot_travel,
            dia=p.pilot_bore_dia,
            depth_y=p.motor_wall_thick + 4.0,
        )
    )

    half_sp = p.nema23_bolt_spacing / 2.0
    for dx in (-half_sp, half_sp):
        for dz in (-half_sp, half_sp):
            hz = cl_z_world + dz
            tools.append(
                make_obround_xz(
                    cx=dx,
                    y_start=-p.motor_wall_thick - 2.0,
                    cz=hz,
                    travel_x=p.slot_travel,
                    dia=p.nema23_bolt_dia,
                    depth_y=p.motor_wall_thick + 4.0,
                )
            )
            tools.append(
                make_obround_xz(
                    cx=dx,
                    y_start=-p.hex_pocket_depth,
                    cz=hz,
                    travel_x=p.slot_travel,
                    dia=p.hex_across_flats,
                    depth_y=p.hex_pocket_depth + 1.0,
                )
            )

    bk_x = p.center_distance
    bk_y_offset = -blk["d"] - 4.0
    for sx in (-blk["pitch_x"] / 2.0, blk["pitch_x"] / 2.0):
        for hy in blk["y_rows"]:
            tools.append(
                Part.makeCylinder(
                    blk["hole_d"] / 2.0,
                    cut_z_max,
                    App.Vector(bk_x + sx, bk_y_offset + hy, -2.0),
                )
            )
    if blk.get("dowel", False):
        for dx, dy in safe_dowel_positions(blk, p):
            tools.append(
                Part.makeCylinder(
                    p.dowel_dia / 2.0,
                    cut_z_max,
                    App.Vector(bk_x + dx, bk_y_offset + dy, -2.0),
                )
            )

    front_y = -p.foot_ext_len + 7.5
    mid_y = min(front_y + 14.0, -p.motor_wall_thick - 8.0)
    bk_mid_x = bk_x
    hold_down_pts = [
        (x_left_edge + 12.0, front_y),
        (bk_mid_x / 2.0, mid_y),
        (bk_mid_x, front_y),
    ]
    for hx, hy in hold_down_pts:
        tools.append(
            Part.makeCylinder(
                p.foot_hole_dia / 2.0,
                cut_z_max,
                App.Vector(hx, hy, -2.0),
            )
        )
        local_top_z = motor_deck_top_z if hx <= x_right_motor else bk_ext_h
        hex_depth = min(p.foot_hex_depth, max(1.0, local_top_z - 2.0))
        tools.append(
            make_hex_xy(
                hx,
                hy,
                local_top_z - hex_depth,
                p.foot_hex_flats,
                hex_depth + 2.0,
            )
        )

    shape = apply_cuts(body, tools)
    shape.translate(App.Vector(ox, oy, 0.0))
    return upsert_feature(
        doc_obj,
        feature_name,
        shape,
        f"{feature_name}_CL{cl_z_world:.1f}_BKExt{bk_ext_h:.1f}",
    )


def build_rear_support(doc_obj, p, ox, oy):
    """Rear saddle block sized from measured_cl_z (47.9 mm) and 56.4 mm body half-width."""
    half_body = p.motor_body_size / 2.0
    body_bottom_z = max(2.0, p.measured_cl_z - half_body + p.saddle_touch_margin)
    min_thick = body_bottom_z + p.rear_hex_depth + 2.0
    block_h = max(p.rear_support_thick, min_thick)
    saddle_cut_depth = max(0.5, block_h - body_bottom_z)

    tot_w = p.motor_flange_size + p.rear_support_extra_w
    hw = tot_w / 2.0

    shape = Part.makeBox(
        tot_w,
        p.rear_support_len_y,
        block_h,
        App.Vector(-hw, -p.rear_support_len_y, 0.0),
    )
    tools = [
        Part.makeBox(
            p.rear_cradle_w,
            p.rear_support_len_y + 4.0,
            saddle_cut_depth + 2.0,
            App.Vector(-p.rear_cradle_w / 2.0, -p.rear_support_len_y - 2.0, body_bottom_z),
        )
    ]
    hole_y = -p.rear_support_len_y / 2.0
    for hx in (-hw + p.rear_hole_end_inset, hw - p.rear_hole_end_inset):
        tools.append(Part.makeCylinder(p.rear_hole_dia / 2.0, block_h + 4.0, App.Vector(hx, hole_y, -2.0)))
        tools.append(
            make_hex_xy(
                hx,
                hole_y,
                block_h - p.rear_hex_depth,
                p.rear_hex_flats,
                p.rear_hex_depth + 2.0,
            )
        )

    shape = apply_cuts(shape, tools)
    shape.translate(App.Vector(ox, oy, 0.0))
    return upsert_feature(
        doc_obj,
        "Rear_Motor_Support",
        shape,
        f"Rear_Motor_Support_Saddle{body_bottom_z:.1f}_T{block_h:.1f}mm",
    )


def build_upper_rear_clamp(doc_obj, p, ox, oy):
    """Upper clamp block keeping existing saddle geometry and 2.5 mm bottom hex captures."""
    half_body = p.motor_body_size / 2.0
    upper_saddle_z = max(2.0, half_body)
    h_thick = max(p.upper_clamp_thick, upper_saddle_z + p.rear_hex_depth + 2.0)
    saddle_cut_depth = max(0.5, h_thick - upper_saddle_z)

    tot_w = p.motor_flange_size + p.rear_support_extra_w
    hw = tot_w / 2.0

    shape = Part.makeBox(
        tot_w,
        p.rear_support_len_y,
        h_thick,
        App.Vector(-hw, -p.rear_support_len_y, 0.0),
    )
    tools = [
        Part.makeBox(
            p.rear_cradle_w,
            p.rear_support_len_y + 4.0,
            saddle_cut_depth + 2.0,
            App.Vector(-p.rear_cradle_w / 2.0, -p.rear_support_len_y - 2.0, upper_saddle_z),
        )
    ]
    hole_y = -p.rear_support_len_y / 2.0
    for hx in (-hw + p.rear_hole_end_inset, hw - p.rear_hole_end_inset):
        tools.append(Part.makeCylinder(p.rear_hole_dia / 2.0, h_thick + 4.0, App.Vector(hx, hole_y, -2.0)))
        tools.append(
            make_hex_xy(
                hx,
                hole_y,
                -2.0,
                p.rear_hex_flats,
                p.rear_hex_depth + 2.0,
            )
        )

    shape = apply_cuts(shape, tools)
    shape.translate(App.Vector(ox, oy, 0.0))
    return upsert_feature(
        doc_obj,
        "Upper_Rear_Motor_Clamp",
        shape,
        f"Upper_Rear_Motor_Clamp_Saddle{upper_saddle_z:.1f}_T{h_thick:.1f}mm",
    )


def run():
    log(f"Starting BKxx extension + 47.9mm measured CL rear support build (max pulley width <= {PARAMS.max_pulley_width:.1f}mm)...")
    doc = App.ActiveDocument
    if doc is None:
        try:
            doc = App.getDocument(PARAMS.doc_name)
        except Exception:
            doc = App.newDocument(PARAMS.doc_name)

    items = [
        ("Motor_Mount_BK10", lambda: build_unique_motor_mount(doc, "Motor_Mount_BK10", "BK10", PARAMS, 0.0, 0.0)),
        ("Motor_Mount_BK12", lambda: build_unique_motor_mount(doc, "Motor_Mount_BK12", "BK12", PARAMS, 0.0, -75.0)),
        ("Motor_Mount_BK15", lambda: build_unique_motor_mount(doc, "Motor_Mount_BK15", "BK15", PARAMS, 0.0, -150.0)),
        ("Riser_BK10", lambda: build_block_riser(doc, "Riser_BK10", BLOCK_SPECS["BK10"], PARAMS, 185.0, 0.0)),
        ("Riser_BK12", lambda: build_block_riser(doc, "Riser_BK12", BLOCK_SPECS["BK12"], PARAMS, 185.0, -40.0)),
        ("Riser_BK15", lambda: build_block_riser(doc, "Riser_BK15", BLOCK_SPECS["BK15"], PARAMS, 185.0, -80.0)),
        ("Riser_BF10", lambda: build_block_riser(doc, "Riser_BF10", BLOCK_SPECS["BF10"], PARAMS, 260.0, 0.0)),
        ("Riser_BF12", lambda: build_block_riser(doc, "Riser_BF12", BLOCK_SPECS["BF12"], PARAMS, 260.0, -40.0)),
        ("Riser_BF15", lambda: build_block_riser(doc, "Riser_BF15", BLOCK_SPECS["BF15"], PARAMS, 260.0, -80.0)),
        ("Rear_Motor_Support", lambda: build_rear_support(doc, PARAMS, 0.0, 65.0)),
        ("Upper_Rear_Motor_Clamp", lambda: build_upper_rear_clamp(doc, PARAMS, 0.0, 110.0)),
    ]

    ok = []
    for name, fn in items:
        log(f"Building {name}...")
        try:
            obj = fn()
            if obj is not None:
                bb = obj.Shape.BoundBox
                log(f"[OK] {name}: X=[{bb.XMin:.1f},{bb.XMax:.1f}] Y=[{bb.YMin:.1f},{bb.YMax:.1f}] Z=[{bb.ZMin:.1f},{bb.ZMax:.1f}]")
                ok.append(name)
        except Exception as e:
            log(f"[FAIL] {name}: {e}")

    log("Recomputing...")
    doc.recompute()
    log(f"Done: {len(ok)}/{len(items)} built.")


if __name__ == "__main__":
    run()
