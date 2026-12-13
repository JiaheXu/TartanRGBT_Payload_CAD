# Three-piece lid: extra middle-panel connections

This revision adds three direct middle-panel-to-base connections. The existing top connection at (10,75.825) mm and side connection at (Y48.5,Z72) remain. The middle panel now has four top mounting points, one side attachment and the previous eight seam screws.

| New connection | X (mm) | Y (mm) | Base feature |
|---|---:|---:|---|
| New 1 | 10 | 140 | Original-style boss on tall wall, bottom trimmed to Z110 to clear the side port |
| New 2 | 164 | 75.825 | Mirrored boss on a local extension of the low wall |
| New 3 | 164 | 140 | Mirrored boss on a local extension of the low wall |

The bosses copy the original curved boss geometry and receiving pocket. Receiving bores are Ø5.7 from Z111.8 to119.5, with a 0.5 mm entry chamfer to Z120 and a narrower Ø4.5 pilot beneath. New 1's bottom trim shortens its pilot to Z110–111.8; the receiving pocket is unchanged. The low-wall posts have 5 mm wall thickness and 20 mm width in Y, rising from Z79.5 to120. The middle lid has matching skirt cutouts with 0.25 mm clearance on each Y side, while its roof bears directly on the posts at Z120.

The three new middle-lid holes are Ø4.5 through, with 0.5 mm chamfers at both entrances, matching the existing top clearance hole. These interfaces retain the source design's receiving-pocket geometry: no threads or specified inserts are included. Verify insert type, screw length and engagement before manufacture. This revision does not select new mounting hardware.

## Files and viewer

- `main_base.step` / `.stl`: revised base, including the earlier four added floor holes.
- `middle_sensor_panel.step` / `.stl`: three new holes and two skirt reliefs.
- Front/rear end pieces and both raised handles are exact copies from the preceding saved package.
- `assembly.step`: six solids in fitted coordinates; no fasteners or sensor body.
- `validation.json`: geometric checks and dimensions.
- `added_supports.png` / `.pdf`: labeled base and lid drawings.

Viewer: http://127.0.0.1:8765/extra-bosses.html . The middle panel starts lifted 65 mm to expose the supports. Drag individual parts, use X/Y/Z numeric offsets, or press Reset assembly to restore fitted positions. Viewer translations do not edit the saved models, and dragging does not enforce collisions.

## Validation and limits

Both changed STEP files reload as one valid solid. Their STL files are watertight, consistently wound, single-body meshes. The revised base has no volume overlap with the revised middle panel, either end piece or either raised handle. Original base material and original wall openings are retained. Upward middle-panel removal was checked at 0.5,2,5,10,20,40,65 mm; this is a sampled check, not a continuous motion proof. New screw-head envelopes clear the sensor envelope and handles. Seven sensor holes and all eight seam joints remain.

Installed electronics, connector bodies behind the ports, printer tolerances and carrying strength have not been checked. Prior VLP-16 center-hole clearance and pin-spacing corrections remain pending; the four small IMU holes still lie beneath its footprint. Raised-handle optical and load limitations from the preceding package continue to apply.

Rebuild: `PYTHONPATH=/tmp/tartan-ocp python viewer/add_middle_base_bosses.py`, then `MPLCONFIGDIR=/tmp/tartan-matplotlib python viewer/preview_extra_bosses.py`.
