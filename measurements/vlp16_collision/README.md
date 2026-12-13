# VLP-16 direct-mount clearance assessment

Checked against the existing three-piece lid prototype, with the sensor axis at A=(87,100) and its mounting face at Z=125. No lid, base, or handle model was edited.

The reference is the manufacturer VLP-16 User Manual, figures C-2/C-4, printed pages 104/106, [public copy hosted by Clearpath](https://docs.clearpathrobotics.com/assets/files/clearpath_robotics_023729-TDS2-2c7454cf9f317be53ce1938dca7ddcf4.pdf). The local copy is `vlp16_manual_clearpath.pdf`. The online Ouster copy was inaccessible during this check.

## Results

- The conservative housing envelope is diameter 103.3 mm, height 72.7 mm. It has zero positive-volume overlap with either handle, all three lid sections, or the base. Contact with the middle panel at its mounting face is intentional.
- Minimum housing-to-handle distance is 28.35 mm on both ends. The circular footprint stays 8.15 mm inside the two middle-panel split edges. The nearest joint screw recess has about 1.27 mm radial clearance from the housing footprint.
- Both handles enter the optical keep-out zone specified in figure C-4. That zone begins 22.5 mm above the sensor mounting face at the housing radius, is 30.6 mm high there, and expands at 14.5 degrees above/below. Direct mounting therefore obstructs part of the scan field despite physical body clearance.
- Testing the complete handle meshes against the lower optical boundary gives a required sensor lift of 34.97 mm. A candidate 40 mm riser gives 5.03 mm vertical clearance to the bare handles under this model. This is a height proposal, not a designed or strength-validated adapter. It excludes operator hands and any new bracket, cables, or IMU.
- Center hole A is currently diameter 6.25 mm. The sensor uses a 1/4-20 mounting screw, nominal major diameter 6.35 mm, so the plate hole is 0.10 mm smaller than that nominal diameter. It needs a clearance-hole revision; a candidate diameter is 6.7 mm, subject to the actual fastener and print finish.
- F/G are locating-pin features, not threaded mounting bolts. Their plate spacing is currently 89.00 mm; the sensor drawing specifies 88.90 mm. Correct positions around A would be F=(87,55.55), G=(87,144.45). Pin fit depends on actual sensor/pin tolerances; the drawing identifies 5/32-inch pins and 5.5 mm-deep sensor features. Do not assume three ordinary bolts fit these features.
- The center sensor thread is 7.1 mm deep per this drawing. Select screw engagement to avoid bottoming out; no screw-length design was performed.
- All four small IMU-hole centers B/C/D/E fall inside the housing footprint. B/C are 29.29 mm inside the circumference; D/E are 10.42 mm inside. A normal top-mounted IMU using this pattern would occupy the same space as a directly seated LiDAR. An underside IMU, relocated pattern, or raised sensor arrangement needs a separate check using the actual IMU dimensions.

## Limits

This uses an analytic enclosing cylinder for the housing, exact enclosure STEP solids for body collisions, and the exported handle meshes for optical clearance. It is not detailed manufacturer CAD or a calibrated per-channel ray simulation. Cable/connector bend routing, hands gripping the handles, the IMU body, fastener threads, mounting tolerances and physical fit are not verified. Sensor underside recesses are not modeled.

`collision_report.json` contains the measurements and method limits. `collision_overview.png` / `.svg` show the findings. `vlp16_envelope.stl` is a reference envelope only. The 3D page is `http://127.0.0.1:8765/vlp16-check.html`.

Reproduce from the repository root:

```sh
PYTHONPATH=/tmp/tartan-ocp python viewer/check_vlp16_collision.py
MPLCONFIGDIR=/tmp/tartan-matplotlib python viewer/draw_vlp16_collision.py
```
