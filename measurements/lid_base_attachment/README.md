# Lid-to-base attachment map

The drawings document the current saved parts in `modified/three_piece_lid_raised_handles`. No manufacturing geometry was changed.

| Lid piece | Direct base interfaces | Additional lid joints |
|---|---|---|
| Front, orange | F1 top; F2 upper front; F3/F4 lower front | Four M4 joints to middle panel |
| Middle, blue | M1 top; M2 right side | Eight M4 joints, four at each end |
| Rear, green | R1 top; R2 upper rear; R3 right side; R4/R5 lower rear | Four M4 joints to middle panel |

These are 11 unique direct base interfaces and eight unique lid-to-lid joints. The four handle bolts attach to the end pieces, not directly to the main base. The revised base retains the four previously added floor holes; the lid split did not add base holes.

`attachment_map.png` / `.pdf` locate all interfaces on orthographic views of the saved STL geometry. `attachment_overview.png` / `.pdf` show the separated parts and a nominal section of the seam hardware. Exploded offsets illustrate separation, not a validated installation path.

`anchor_schedule.csv` gives fixed coordinates perpendicular to each screw axis and insertion directions. `anchor_schedule.json` includes evidence from matched STEP cylindrical surfaces: coaxial Ø4.5 clearance bores and adjacent Ø5.7 receiving bores. Their intervening axial gaps are 0.7–1.2 mm between cylindrical portions; this excludes chamfers. `cylinders.json` contains the extracted surfaces.

The Ø5.7 receiving bores are unthreaded geometry. Insert/thread specifications and original screw lengths are not established by this inspection. Hole alignment does not establish adequate thread engagement, driver access, print fit or carrying strength.

Assembly sequence: attach handles and preload eight M4 nuts into end-piece ledges; fit both end pieces to the base; seat the middle panel, install its two base fasteners and eight M4 × 10 seam screws. The middle panel bears on the ledges at Z=120. The seam section depicts nominal hardware, without thread details.

Regenerate drawings and verify the recorded matching axes with `MPLCONFIGDIR=/tmp/tartan-matplotlib python viewer/draw_lid_base_attachment.py`.
