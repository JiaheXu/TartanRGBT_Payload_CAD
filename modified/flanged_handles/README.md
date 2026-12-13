# Handles with exposed mounting feet

Both handles now follow the requested bridge-with-outward-feet profile. The uprights move inward from the screw axes, so the mounting holes are exposed on the outer feet and screws can be fitted directly from above. The old long bores and side-loading nut pockets are replaced by short through-holes in the feet.

## Dimensions and unchanged interfaces

- Original mounting centers: X=15.5/158.5, Y=10 for the front and Y=190 for the rear. Spacing along X is 143 mm.
- Mounting bores: Ø5.5, with 0.5 mm entry chamfers.
- Handle height: 90 mm, from Z125 to215.
- Feet: 8 mm thick. Uprights occupy X29–41 and133–145, giving a nominal 92 mm clear opening.
- Frame depth: 18 mm. Front frame Y=-14..4; rear frame Y=196..214. Frames shift 15 mm outward relative to the former centerlines, while the mounting pads and hole centers stay in place. This keeps the ventilation slots clear.
- Grip underside Z203; top Z215. Large profile corners are rounded R5, and long grip edges R2. Small gussets reinforce the foot transitions without covering the holes.

The base and all three lids are unchanged copies of `../symmetric_mounts_short_bolts`. Earlier revisions remain available.

## Hardware and assembly

For both handles use four M5 × 20 screws, four 1 mm top washers (maximum Ø10), and four plain M5 hex nuts of nominal 8 mm across flats × 4 mm thickness. M5 × 25 also clears the modeled enclosure, but protrudes approximately 7 mm beneath the nut versus 2 mm for M5 × 20. Installed electronics and cables are not modeled, so the 20 mm screw is the preferred option.

Insert each screw downward through its top washer, exposed handle foot and end lid. Fit a plain nut directly beneath the end lid; align its flats parallel to the end edge to clear the existing inner fillet. No bottom washer is included in this fit: a Ø10 bottom washer interferes slightly with that fillet. Install the handles before attaching the end lids to the base. Check actual hardware and printed fit; nut-bearing strength and carrying loads have not been tested.

## Files and verification

`handle_front.step/.stl` and `handle_rear.step/.stl` are the new handles. The four unchanged enclosure parts are included, and `assembly.step` contains all six solids at fitted positions. Hardware and the sensor reference body are not included.

`validation.json` records valid single-solid STEP reloads, watertight single-body STL exports, unchanged hole axes, full support of the foot contact patches by the end lids, Ø12 vertical driver access envelopes, vent clearance, nominal hardware clearance, and no overlap with the other assembly parts. The conservative LiDAR housing and upper optical-envelope checks pass for the straight grips. Upright shadows, hands, cables and actual scanning performance are not qualified.

`handle_comparison.png/.pdf` and `assembly_preview.png` show the revised shape. Draggable viewer: http://127.0.0.1:8765/flanged-handles.html . Inspect isolates a handle; Reset assembly restores fitted positions. Dragging does not edit saved CAD or enforce collisions.

The unchanged sensor mounting-hole corrections, IMU placement, thermal performance and flat middle-panel load validation remain pending from the previous revisions.

Rebuild: `PYTHONPATH=/tmp/tartan-ocp python viewer/flanged_handles.py`, then `MPLCONFIGDIR=/tmp/tartan-matplotlib python viewer/preview_flanged_handles.py`.
