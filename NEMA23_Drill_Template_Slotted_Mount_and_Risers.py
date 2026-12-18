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

TEMPLATE_DOC_NAME = "Drill_Templates_BallScrew_Mount"
TEMPLATE_THICK_MM = 7.0
PUNCH_HOLE_DIA_MM = 4.0
BOSS_HEIGHT_MM = 3.0
BOSS_WIDTH_X_MM = 6.0

MountParams = namedtuple("MountParams", [
    "doc_name",
    "target_cl",
    "measured_cl_z",
    "motor_pad_thick",
    "flange_od",
    "belt_thick",
    "belt_clearance",
    "max_pulley_width",
    "motor_flange_size",
    "motor_body_size",
    "slot_travel",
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
    target_cl=40.0,
    measured_cl_z=47.9,
    motor_pad_thick=8.0,
    flange_od=70.0,
    belt_thick=2.0,
    belt_clearance=3.0,
    max_pulley_width=15.0,
    motor_flange_size=57.0,
    motor_body_size=56.4,
    slot_travel=8.0,
    motor_wall_thick=10.0,
    base_plate_thick=8.0,
    motor_inner_width=76.0,
    gusset_thick=7.0,
    gusset_angle_deg=45.0,
    pilot_bore_dia=38.2,
    nema23_bolt_spacing=47.14,
    nema23_bolt_dia=5.2,
    hex_across_flats=8.25,
    hex_pocket_depth=2.5,
    center_distance=112.5,
    bk_pad_extra_x=12.0,
    foot_ext_len=35.0,
    foot_hole_dia=6.6,
    foot_hex_flats=10.2,
    foot_hex_depth=4.5,
    dowel_dia=4.15,
    dowel_pitch_x=47.14 - 15.0,
    dowel_y=12.5,
    min_hole_wall=3.5,
    rear_support_thick=24.0,
    upper_clamp_thick=24.0,
    saddle_touch_margin=0.0,
    rear_support_extra_w=48.0,
    rear_support_len_y=30.0,
    rear_cradle_w=56.7,
    rear_hole_end_inset=10.0,
    rear_hole_dia=5.6,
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
    return [(-dx_val, best_y), (dx_val, best_y)]


def add_alignment_rib_boss_at_x(plate_shape, datum_x, boss_height=BOSS_HEIGHT_MM, boss_width_x=BOSS_WIDTH_X_MM):
    """Add a rib boss on top with its left edge locked to datum_x (bearing/bore centerline),
    spanning YMin to YMax of the plate, and boss_width_x wide along +X."""
    bb = plate_shape.BoundBox
    y_min = bb.YMin
    y_max = bb.YMax
    len_y = max(1.0, y_max - y_min)
    z_top = bb.ZMax

    rib = Part.makeBox(
        boss_width_x,
        len_y,
        boss_height,
        App.Vector(datum_x, y_min, z_top - 0.05),
    )
    rib.translate(App.Vector(0.0, 0.0, 0.05))
    try:
        return plate_shape.fuse(rib)
    except Exception as e:
        log(f"  [rib fuse warn] {e}")
        return plate_shape


def drill_punch_holes(plate_shape, xy_points, hole_dia=PUNCH_HOLE_DIA_MM):
    tools = []
    r = hole_dia / 2.0
    z_span = plate_shape.BoundBox.ZLength + 8.0
    for x, y in xy_points:
        tools.append(Part.makeCylinder(r, z_span, App.Vector(x, y, plate_shape.BoundBox.ZMin - 4.0)))
    return apply_cuts(plate_shape, tools)


def make_block_template(spec, p):
    w, d = spec["w"], spec["d"]
    plate = Part.makeBox(w, d, TEMPLATE_THICK_MM, App.Vector(-w / 2.0, 0.0, 0.0))
    # Bearing holder centerline is X = 0.0 for both BK and BF blocks
    plate = add_alignment_rib_boss_at_x(plate, datum_x=0.0)
    pts = [(sx, hy) for sx in (-spec["pitch_x"] / 2.0, spec["pitch_x"] / 2.0) for hy in spec["y_rows"]]
    if spec.get("dowel", False):
        pts.extend(safe_dowel_positions(spec, p))
    return drill_punch_holes(plate, pts)


def make_motor_mount_template(bk_code, p):
    blk = BLOCK_SPECS[bk_code]
    swept_flange_w = p.motor_flange_size + p.slot_travel
    eff_inner_w = max(p.motor_inner_width, swept_flange_w + 10.0)
    motor_tot_w = eff_inner_w + (2.0 * p.gusset_thick)

    x_left_edge = -motor_tot_w / 2.0
    x_right_motor = motor_tot_w / 2.0
    x_right_edge = p.center_distance + (blk["w"] / 2.0) + p.bk_pad_extra_x
    bk_ext_w = max(1.0, x_right_edge - x_right_motor)

    plate = Part.makeBox(
        motor_tot_w,
        p.foot_ext_len,
        TEMPLATE_THICK_MM,
        App.Vector(x_left_edge, -p.foot_ext_len, 0.0),
    )
    bk_ext = Part.makeBox(
        bk_ext_w,
        p.foot_ext_len,
        TEMPLATE_THICK_MM,
        App.Vector(x_right_motor, -p.foot_ext_len, 0.0),
    )
    plate = plate.fuse(bk_ext)

    # Boss 1: left edge at BK bearing-holder centerline (X = p.center_distance)
    plate = add_alignment_rib_boss_at_x(plate, datum_x=p.center_distance)
    # Boss 2: left edge at motor bore/slot centerline (X = 0.0) to align rear support
    plate = add_alignment_rib_boss_at_x(plate, datum_x=0.0)

    pts = []
    bk_x = p.center_distance
    bk_y_offset = -blk["d"] - 4.0
    for sx in (-blk["pitch_x"] / 2.0, blk["pitch_x"] / 2.0):
        for hy in blk["y_rows"]:
            pts.append((bk_x + sx, bk_y_offset + hy))
    if blk.get("dowel", False):
        for dx, dy in safe_dowel_positions(blk, p):
            pts.append((bk_x + dx, bk_y_offset + dy))

    front_y = -p.foot_ext_len + 7.5
    mid_y = min(front_y + 14.0, -p.motor_wall_thick - 8.0)
    pts.extend([
        (x_left_edge + 12.0, front_y),
        (bk_x / 2.0, mid_y),
        (bk_x, front_y),
    ])

    return drill_punch_holes(plate, pts)


def make_rear_support_template(p):
    tot_w = p.motor_flange_size + p.rear_support_extra_w
    hw = tot_w / 2.0
    plate = Part.makeBox(
        tot_w,
        p.rear_support_len_y,
        TEMPLATE_THICK_MM,
        App.Vector(-hw, -p.rear_support_len_y, 0.0),
    )
    # Aligns with the motor bore/slot boss (X = 0.0)
    plate = add_alignment_rib_boss_at_x(plate, datum_x=0.0)
    hole_y = -p.rear_support_len_y / 2.0
    pts = [
        (-hw + p.rear_hole_end_inset, hole_y),
        (hw - p.rear_hole_end_inset, hole_y),
    ]
    return drill_punch_holes(plate, pts)


def run():
    log(f"Building {TEMPLATE_THICK_MM:.1f}mm drill templates ({PUNCH_HOLE_DIA_MM:.1f}mm punch holes, {BOSS_WIDTH_X_MM:.1f}mm datum-locked X rib bosses)...")
    doc = App.getDocument(TEMPLATE_DOC_NAME) if TEMPLATE_DOC_NAME in App.listDocuments() else None
    if doc is None:
        doc = App.newDocument(TEMPLATE_DOC_NAME)

    specs = [
        ("DrillTpl_Motor_BK10", lambda: make_motor_mount_template("BK10", PARAMS), 0.0, 0.0),
        ("DrillTpl_Motor_BK12", lambda: make_motor_mount_template("BK12", PARAMS), 0.0, -75.0),
        ("DrillTpl_Motor_BK15", lambda: make_motor_mount_template("BK15", PARAMS), 0.0, -150.0),
        ("DrillTpl_BK10", lambda: make_block_template(BLOCK_SPECS["BK10"], PARAMS), 230.0, 0.0),
        ("DrillTpl_BK12", lambda: make_block_template(BLOCK_SPECS["BK12"], PARAMS), 230.0, -40.0),
        ("DrillTpl_BK15", lambda: make_block_template(BLOCK_SPECS["BK15"], PARAMS), 230.0, -80.0),
        ("DrillTpl_BF10", lambda: make_block_template(BLOCK_SPECS["BF10"], PARAMS), 310.0, 0.0),
        ("DrillTpl_BF12", lambda: make_block_template(BLOCK_SPECS["BF12"], PARAMS), 310.0, -40.0),
        ("DrillTpl_BF15", lambda: make_block_template(BLOCK_SPECS["BF15"], PARAMS), 310.0, -80.0),
        ("DrillTpl_Rear_Support", lambda: make_rear_support_template(PARAMS), 0.0, 65.0),
    ]

    ok = []
    for name, fn, ox, oy in specs:
        try:
            shape = fn()
            shape.translate(App.Vector(ox, oy, 0.0))
            obj = upsert_feature(doc, name, shape, name)
            bb = obj.Shape.BoundBox
            log(f"[OK] {name}: X=[{bb.XMin:.1f},{bb.XMax:.1f}] Y=[{bb.YMin:.1f},{bb.YMax:.1f}] Z=[{bb.ZMin:.1f},{bb.ZMax:.1f}]")
            ok.append(name)
        except Exception as e:
            log(f"[FAIL] {name}: {e}")

    doc.recompute()
    log(f"Done: {len(ok)}/{len(specs)} drill templates built.")


if __name__ == "__main__":
    run()
