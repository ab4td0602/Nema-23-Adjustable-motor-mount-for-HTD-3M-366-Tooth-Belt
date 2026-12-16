Using This FreeCAD Script: BKxx Motor Mounts, BFxx / BKxx Risers & Rear Motor Support
This guide explains how to generate, select, and assemble the parts produced by the script for a NEMA 23 motor driving a 5 mm-pitch ball screw (SFU2005) through a 4:1 timing belt reduction (18T motor pulley to 72T driven pulley, 3.0 mm pitch, 15 mm max pulley width).

1. Running the Script in FreeCAD
Open FreeCAD and switch to the Part or Python Console workbench.

Load or paste the complete script into a macro/script window and run it.

The script creates (or updates in place) the parts in your active document and recomputes the model:

Motor mounts with integrated BKxx extensions: Motor_Mount_BK10, Motor_Mount_BK12, Motor_Mount_BK15

Standalone support risers: Riser_BK10, Riser_BK12, Riser_BK15, Riser_BF10, Riser_BF12, Riser_BF15

Rear motor body supports: Rear_Motor_Support, Upper_Rear_Motor_Clamp

2. How the Drive, Belt (366 mm HTD 3M / GT3), and Centerlines Work
4:1 Reduction on a 5 mm Ball Screw: An 18-tooth (18T) motor pulley driving a 72-tooth (72T) screw pulley gives a 4:1 reduction (1.25 mm linear travel per motor turn on a 5 mm lead screw), boosting torque and positioning resolution.

Belt Length (366 mm / 122T HTD 3M or GT3): At a 112.5 mm nominal horizontal center distance (0 ± 4.0 mm slot travel = 108.5 mm to 116.5 mm) and 7.9 mm vertical centerline offset (47.9 mm motor centerline vs. 40.0 mm screw centerline), a 366 mm (122-tooth) 3.0 mm-pitch HTD 3M or GT3 belt fits right around the nominal spacing with room to slip the belt on and tension outward (369 mm / 123T is also a handy option if you end up toward the outer end of the slot).

Pulley Width Envelope (<= 15 mm): Designed to clear pulleys up to 15.0 mm wide; narrower pulleys (such as 10 mm wide) are fine within that limit.

Centerline Heights:

Screw / 72T pulley centerline (target_cl): 40.0 mm above the base reference datum.

Motor shaft centerline (measured_cl_z): 47.9 mm above the motor mount's Z = 0 datum (28.8 mm bottom edge of the 38.2 mm pilot bore + 19.1 mm radius).

3. Selecting the Right BKxx Motor Mount & Risers
Pick the motor mount that matches the BK fixed bearing block on your drive end:

Bearing Block Pair	Native Block CL	Riser Needed for 40.0 mm CL	Motor Mount to Print	Matching Risers to Print
BK10 + BF10	20.0 mm	20.0 mm	Motor_Mount_BK10	Riser_BK10, Riser_BF10
BK12 + BF12	25.0 mm	15.0 mm	Motor_Mount_BK12	Riser_BK12, Riser_BF12
BK15 + BF15	28.0 mm	12.0 mm	Motor_Mount_BK15	Riser_BK15, Riser_BF15
Why Both BKxx and BFxx Risers Are Included
BKxx blocks sit at the fixed/driven bearing end (20 mm, 25 mm, or 28 mm native centerline). The Motor_Mount_BKxx includes a step/extension pad at that required riser height so the shaft lands at 40.0 mm, while Riser_BK10 / Riser_BK12 / Riser_BK15 provide standalone risers matching each BK bolt and dowel pattern.

BFxx blocks support the opposite/floating screw end and share the same native centerline height (20 mm, 25 mm, or 28 mm) as their matching BK size, so Riser_BF10, Riser_BF12, and Riser_BF15 bring the BF support up to the same 40.0 mm centerline to keep the ball screw aligned end-to-end.

4. Using Rear_Motor_Support and Upper_Rear_Motor_Clamp
Shared Across BK10, BK12, and BK15: Because all three motor mounts place the NEMA 23 shaft centerline at 47.9 mm above their Z = 0 base datum, a single Rear_Motor_Support and Upper_Rear_Motor_Clamp design supports the rear of the 56.4 mm NEMA 23 motor body across all three mounts.

How They Fit Together:

Rear_Motor_Support provides the lower cradle (19.7 mm saddle step on a 24.0 mm thick block for the 56.4 mm motor body / 28.2 mm half-width) with 2.5 mm hex pockets (8.25 mm across flats) and 5.6 mm holes.

Upper_Rear_Motor_Clamp caps the top of the motor body (28.2 mm saddle step on a 24.0 mm block) with 2.5 mm bottom hex captures (8.25 mm across flats) and 5.6 mm holes.

Keep Z = 0 Consistent: Make sure the rear support sits on the same Z = 0 reference plane as the motor mount's foot (or shim underneath it to match) so the motor body is not cocked when clamped.

5. Common Questions
Why is the belt 366 mm (122T) instead of 121T? With a 7.9 mm vertical offset (47.9 mm motor CL vs. 40.0 mm screw CL) around 112.5 mm X center distance (18T to 72T, 3.0 mm pitch), 122T (366 mm) lands right near nominal (~112.26 mm X spacing), giving clean belt installation and tensioning travel within 0 ± 4.0 mm.

Can I use pulleys narrower than 15 mm? Yes. 15.0 mm is the maximum width envelope—10 mm HTD 3M or GT3 pulleys and belts work without issue.

Why aren't the M5 motor mount holes round? They are 5.5 mm horizontal slots with 8.0 mm (±4.0 mm) total travel for belt tensioning, paired with 2.5 mm deep, 8.25 mm wide rounded-end pockets on the Y = 0 motor-facing wall to keep M5 nuts from spinning during assembly.

Why is the pilot bore 38.2 mm? It is kept directly at 38.2 mm without extra clearance padding so the motor pilot registers snugly.
