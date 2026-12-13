# Vented handle lids and clean middle panel

This revision continues the extra-boss design and incorporates both requested changes: ventilation in the two handle-end lids, and transfer of the three hanging middle-lid side sections into the base.

## Middle lid and base

The three connected side sections below Z120 are removed from the middle lid and fused into the main base. This includes their side lugs and connected receiving pockets. Small bridges close the previous post-clearance slits and join the transferred sections to the existing wall. The base exports as one solid, with the exterior assembly envelope retained.

The middle panel keeps its roof, two reinforcing ribs, left-side underside features, sensor holes and seam joints. Its four designated top connections to the base remain at X=10/164 and Y=75.825/140 mm. The former middle-lid side attachment is now internal to the base geometry, so it is no longer a fastener that must be removed to lift the lid. Two pre-existing right roof receiving pockets also move into the base with the central side section; their roof openings remain aligned, but no new hardware specification is assigned to them.

The eight M4 seam joints to the handle-end lids are unchanged. The inherited receiving-pocket insert/thread specifications and appropriate screw lengths still need to be established before manufacture.

## Ventilation

Each handle-end lid receives ten rounded slots in two rows of five, for twenty slots total. The cutter is copied from an actual original vent, preserving its throat and entrance chamfers, then rotated to lie along X. Nominal entrance dimensions are 17 × 5 mm; nominal throat dimensions are 16 × 4 mm. Centers are X=42,65,88,111,134 mm, with front Y=12/26 and rear Y=174/188 mm.

The slots pass through the roof and remain clear of the handle feet, mounting holes and underside seam ledges. `validation.json` records measured open area and geometric checks. These openings are passive ventilation features; airflow and Jetson Orin temperatures have not been tested. Installed electronics, connector bodies and cable routing are not modeled.

## Files and use

- `main_base.step` / `.stl`: base with extra bosses and the three transferred side sections; earlier floor holes preserved.
- `middle_sensor_panel.step` / `.stl`: middle panel with the three hanging sections removed.
- `front_handle_end.step` / `.stl`, `rear_handle_end.step` / `.stl`: ventilated end lids.
- `handle_front.step` / `.stl`, `handle_rear.step` / `.stl`: unchanged raised handles from the preceding revision.
- `assembly.step`: six solids at their fitted positions; sensor and hardware excluded.
- `design_overview.png` / `.pdf`, `middle_transfer.png` / `.pdf`: drawings.
- `validation.json`: validation evidence.

Draggable viewer: http://127.0.0.1:8765/vented-clean-lid.html . It starts exploded. Drag a part to move it; drag empty background to rotate. Numeric X/Y/Z fields show offsets from the fitted position. Reset assembly restores all fitted positions. Inspect isolates a part. Movement affects the viewer only and does not enforce collisions or alter the saved CAD.

## Validation limits

Changed STEP files are checked as valid single solids and reloaded after export. STL exports must be watertight, consistently oriented single bodies. Assembly pairs are checked for positive-volume overlap; middle-panel upward removal is sampled at 0.5,2,5,10,20,40,65 mm. This is not a continuous motion proof. Existing wall openings are preserved except for the intentionally closed clearance slits between now-fused sections.

Print fit, fastener engagement, carrying strength, thermal performance and electronics clearances remain unvalidated. Earlier VLP-16 center-screw clearance and pin-spacing corrections remain pending. The IMU mounting holes remain beneath the direct-mounted LiDAR footprint, and the raised handle uprights still produce optical obstruction.

Rebuild with `PYTHONPATH=/tmp/tartan-ocp python viewer/clean_middle_and_vent_ends.py`, then `MPLCONFIGDIR=/tmp/tartan-matplotlib python viewer/preview_clean_vented.py`.
