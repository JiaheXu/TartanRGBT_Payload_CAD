# Flat middle lid

The two underside ribs and the remaining underside block are removed from the middle lid. The inherited shallow seam relief is filled to produce a flat underside, preserving its intersecting central hole. The plate is 174 × 119.6 × 5 mm, at assembly Z120–125.

All 23 existing hole locations remain, including the seven sensor holes, eight seam screw holes, four designated base mounting holes, and four inherited spare/handle-pattern holes. Existing top recesses, chamfers and exterior edge profile are retained. Receiving pockets formerly in the removed underside block are removed with it; those inherited spare holes are now plain plate openings, not threaded receivers.

The base, two ventilated handle-end lids and two raised handles are unchanged copies of `../vented_ends_clean_middle`. The three side sections moved into the base in that revision remain there. The end lids retain ten ventilation slots each.

`middle_sensor_panel.step` and `.stl` are the new flat plate. The other five parts are included in STEP/STL, and `assembly.step` contains all six solids in fitted positions. Earlier revisions are preserved.

Validation: one valid STEP solid, reload checked, watertight single-body STL; all 23 hole axes checked through the plate; unchanged top geometry above Z121.11; no positive-volume overlap with the other five parts. Upward removal sampled at 0.5,5,20,65 mm. See `validation.json`.

Removing ribs reduces plate stiffness. Sensor-load deflection, carrying strength and physical print fit have not been tested. Existing fastener/insert specifications, VLP-16 hole corrections and thermal validation remain pending as documented in the previous revision.

Rebuild: `PYTHONPATH=/tmp/tartan-ocp python viewer/flatten_middle_lid.py`.

Draggable viewer: http://127.0.0.1:8765/flat-middle-lid.html . Reset assembly restores fitted positions. Viewer dragging does not edit the saved CAD.
