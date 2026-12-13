# Symmetric middle-lid mounts and short-bolt handles

This revision addresses the marked unused lid holes/base block, centers the middle-lid fixing pattern, and replaces the need for 75 mm handle screws.

## Middle lid and base

The four inherited spare holes at X=15.5/158.5, Y=100/120 are filled flush. The protruding base block with the two right-side receiving pockets is removed, preserving the exterior wall. Its obsolete side screw opening at Y108,Z94 is also filled. The other connector openings remain.

Two main mounting points move from Y140 to Y124.175. Four main points now form a 154 × 48.35 mm rectangle: X=10/164 and Y=75.825/124.175, centered exactly at the large sensor hole (87,100). The matching base bosses use the original receiving-pocket geometry. The eight seam joints were already symmetric and remain unchanged. The seven sensor holes stay in their previous positions and sizes.

The flat middle lid remains 174 × 119.6 × 5 mm. It now has 19 holes: four main fixing holes, eight seam holes and seven sensor holes. Both ventilated end lids are unchanged.

## Handle connection

The raised handles keep their 90 mm height, hole positions and Ø5.5 bores. Each foot receives a side-loading nut pocket near the bottom. Front-handle pockets open toward Y0; rear-handle pockets toward Y200. Screws enter upward from beneath the handle-end lids, into the nuts.

For two handles, the design accommodates four M5 × 20 or M5 × 25 screws, four nominal M5 nuts (8 mm across flats × 4 mm high), and four 1 mm washers of maximum Ø10. Nut pockets are 8.4 mm across flats × 4.4 mm high at Z130.2–134.6, with 5.2 mm of plastic beneath them. Existing long bores provide tip clearance for both screw lengths. The old top access holes remain but are no longer the screw insertion route.

Insert the nuts, install the handles on the end lids from underneath, then install the end lids onto the base. The screw-head/washer envelopes clear the modeled base. Check purchased hardware against these dimensions and try a pocket fit before printing the full handles. Print fit, nut retention and carrying strength are untested.

## Saved files and viewer

All six parts are included in STEP and STL. `main_base`, `middle_sensor_panel`, `handle_front`, and `handle_rear` are revised; `front_handle_end` and `rear_handle_end` are unchanged copies of the ventilated ends. `assembly.step` contains six solids at fitted positions; hardware and sensor body are excluded.

- `validation.json`: dimension, symmetry, bore, collision, removal and export checks.
- `symmetric_mounts.png` / `.pdf`: fixing layout and base.
- `short_handle_bolts.png` / `.pdf`: fastening section and assembly order.

Draggable viewer: http://127.0.0.1:8765/symmetric-short-bolts.html . Drag parts or enter offsets, Inspect to isolate, and Reset assembly to refit. Viewer movement does not modify the CAD or enforce collision constraints.

Each changed STEP reloads as one valid solid and each STL is watertight and single-body. All assembly pairs have zero positive-volume overlap within the check tolerance. Lid removal was sampled at 0.5,5,20,65 mm. Hardware engagement checks use nominal geometry, not a physical assembly test.

Earlier unresolved VLP-16 mounting-hole corrections, IMU placement beneath its footprint, raised-upright optical obstruction and thermal/structural validation remain pending. These changes do not modify the sensor pattern.

Rebuild: `PYTHONPATH=/tmp/tartan-ocp python viewer/symmetric_mounts_short_bolts.py`, followed by `MPLCONFIGDIR=/tmp/tartan-matplotlib python viewer/preview_symmetric_short_bolts.py`.
