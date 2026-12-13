# Raised-handle review option

The two existing handles are extended upward by 50 mm, increasing their height above the lid from 40 to 90 mm. Their rounded foot profiles and bores are extruded upward, then fused with the original handle shifted by 50 mm. Each result is a single valid STEP solid and watertight STL body. The mounting footprints, lid and base are unchanged.

The VLP-16 remains directly mounted at A=(87,100), with its mounting face at Z=125 and its nominal top at Z=197.7. The straight grip span is X=33–141; its underside is Z=203 and top Z=215. This span clears the manufacturer optical keep-out upper boundary by approximately 9.67 mm. The uprights and curved transitions still obstruct some directions; this is not an unobstructed 360-degree installation.

A separate geometric horizontal-slice test at Z=162.7, sampled every 0.1 degree in azimuth, found 171.0 degrees of obstructed azimuth with the original handles and 48.8 degrees with the raised handles. The latter has four narrow upright sectors. These values describe that single geometric slice, not a calibrated full 16-channel scan or sensor performance estimate. See `horizontal_occlusion.json` for intervals and method.

Reference: optical keep-out from the manufacturer VLP-16 manual, figure C-4, printed page 106, retained under `../../measurements/vlp16_collision/vlp16_manual_clearpath.pdf`. The same conservative housing envelope and limits as the previous collision assessment apply.

The nominal handle fastener changes from M5 × 25 to M5 × 75 to preserve the same screw-tip position after extending the feet by 50 mm. Verify purchased hardware dimensions and available screw engagement. Nut and washer locations are unchanged. Tall-handle bending strength, printed layer orientation and total enclosure carrying load are not validated; this is a review prototype. Fingers wrapped around the grips, cables and the IMU body may still enter the optical field and have not been checked.

The prior VLP-16 interface findings remain unresolved: the center Ø6.25 hole is smaller than the nominal Ø6.35 quarter-inch screw, and the outer locating-pin spacing is 89.00 rather than 88.90 mm. Raising the handles does not correct those holes or free the four small IMU holes from beneath the sensor footprint.

Files:
- `handle_front.step` / `.stl`, `handle_rear.step` / `.stl`: new printable handle geometries.
- `assembly.step`: six solids (current base, three lid pieces, two raised handles). The sensor reference envelope and hardware are not included.
- `validation.json`: geometry and optical-grip clearance checks.
- `design_comparison.png` / `.svg`: assembly and horizontal-slice comparison.

Viewer: http://127.0.0.1:8765/raised-handles.html (includes a labeled sensor envelope).

Rebuild the CAD with `PYTHONPATH=/tmp/tartan-ocp python viewer/raise_lid_handles.py`. After the horizontal-slice assessment is available, regenerate viewer data and drawings with `MPLCONFIGDIR=/tmp/tartan-matplotlib python viewer/preview_raised_handles.py`.

## Complete local package

This folder includes the raised handles, all three matching lid pieces, and the unchanged revised main base, each in STEP and STL. `assembly.step` preserves their assembly positions. `raised_handle_model_package.zip` contains these files and the review drawings/reports. The VLP-16 reference envelope is excluded from the manufacturing package. Mounting-hole corrections and physical validation remain pending as described above.
