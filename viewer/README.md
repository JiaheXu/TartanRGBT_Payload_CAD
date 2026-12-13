# Local STEP parts viewer

Run from the repository root:

```sh
npm install --prefix viewer --ignore-scripts
node viewer/prepare.cjs
python3 -m http.server 8765 --bind 127.0.0.1 --directory viewer
```

Open http://127.0.0.1:8765. The viewer uses local assets only.

`prepare.cjs` reads both original STEP files with occt-import-js and checks the
expected four enclosure solids plus one sensor housing before writing display
meshes. The CAD sources are not changed. Display tessellation uses 0.1 mm linear
deflection; displayed dimensions are mesh bounding boxes, not manufacturing
measurements. The separated layout moves parts only for viewing. Original STEP
positions preserve the imported coordinates of both files; they do not establish
how the separately designed sensor housing mounts to the enclosure.

Libraries: Three.js 0.187.0 and occt-import-js 0.0.23, with licenses in their
respective node_modules directories.

## Base revision: four additional blind holes

The modified base and validation report are in
`../modified/main_base_extra_holes/`. The original STEP assembly remains intact.
Four Ø6.7 mm, 6 mm deep blind holes with 0.5 mm entrance chamfers are added at
X=16.5/111.5 and Y=34/166 mm, retaining all four original holes.

To display the revision and regenerate its drawing:

```sh
node viewer/prepare.cjs modified/main_base_extra_holes/main_base_extra_holes.step
python viewer/draw_base.py --revision
```

Refresh the viewer after changing model data. Running `node viewer/prepare.cjs`
without an argument restores the original assembly display.

The reproducible solid edit is `viewer/add_base_holes.py`, requiring
`cadquery-ocp==7.8.1.1.post1` and its matching `vtk==9.3.1` runtime. In this
session they were installed in `/tmp/tartan-ocp`; run the script with
`PYTHONPATH=/tmp/tartan-ocp python viewer/add_base_holes.py` while that temporary
environment exists. Drawing generation uses the existing PyVista/Matplotlib
environment, without that PYTHONPATH override.

## Lid revision: one-piece lid

`../modified/merged_lid/` contains the fused STEP, watertight STL, preview, and
validation report. Both original lid solids are united at their existing
assembly positions; no bridge or repositioning is applied. The handle and base
remain separate. One zero-area triangle inherited from the source tessellation
is removed from the STL, with no mesh-volume change.

To regenerate and display both revisions:

```sh
PYTHONPATH=/tmp/tartan-ocp python viewer/merge_lids.py
node viewer/prepare.cjs modified/main_base_extra_holes/main_base_extra_holes.step modified/merged_lid/merged_lid.step
python viewer/draw_merged_lid.py
```

Refresh the local viewer to see the four current parts: merged lid, handle,
modified base, and sensor case. The merged lid's full envelope is approximately
174 × 313.24 × 118.69 mm, including the protrusions. Print orientation, supports,
printer build-volume fit, and physical assembly have not been tested.

## Base and lid alignment

Use the **Base + lid** button, or open `http://127.0.0.1:8765/?view=assembly`,
to show the revised base and merged lid together at their original STEP
coordinates. This removes the viewer's separated-layout offsets; neither CAD
part needs a translation or rotation. The handle and sensor case are hidden in
this view.

`../modified/base_lid_assembly/base_lid_assembly.step` stores the aligned parts
as two separate valid solids. Regenerate it with
`PYTHONPATH=/tmp/tartan-ocp python viewer/save_base_lid_assembly.py`.
The assembly preserves the original placement; interference, insertion paths,
and physical fit have not been evaluated.

## Filled top slots

The filled-slot revision is `modified/merged_lid_filled/merged_lid.step`: all 40
non-circular top slots are filled through the 5 mm roof, and the circular
mounting holes remain open. Earlier vented revisions remain in their folders.
The matching two-solid assembly is saved under
`modified/base_lid_filled_assembly/`. Refresh the assembly-view browser tab to
load this revision.

```sh
PYTHONPATH=/tmp/tartan-ocp python viewer/fill_lid_slots.py
node viewer/prepare.cjs modified/main_base_extra_holes/main_base_extra_holes.step modified/merged_lid_filled/merged_lid.step
PYTHONPATH=/tmp/tartan-ocp python viewer/save_base_lid_assembly.py modified/merged_lid_filled/merged_lid.step modified/base_lid_filled_assembly
python viewer/draw_merged_lid.py modified/merged_lid_filled
```

Solid validity, closed top openings, retained mounting holes, full-depth fill
samples, and STL watertightness are checked. Closing the vents changes airflow;
cooling performance and physical fit have not been tested.

## Seven payload holes centered on the lid

The current viewer uses `modified/merged_lid_payload_holes/merged_lid.step`.
`modified/merged_lid_payload_holes/` adds the seven measured `Payload_top.stl`
holes to the filled lid. Hole A, the middle of the three larger holes, is
centered at X=87, Y=100 mm. The pattern retains its source X/Y orientation:
F/G are at X=42.5/131.5, Y=100; B/C at X=77/97, Y=80; D/E at X=77/97, Y=60.
A is Ø6.25 through, F/G are Ø4 through, and B–E are Ø2 through with Ø4 × 2 mm
counterbores from the top. The lid roof is 5 mm thick; the original underside
seam relief and existing mounting holes are retained. Earlier revisions remain
in their own folders.

```sh
PYTHONPATH=/tmp/tartan-ocp python viewer/add_lid_payload_holes.py
python viewer/draw_lid_payload_holes.py
node viewer/prepare.cjs modified/main_base_extra_holes/main_base_extra_holes.step modified/merged_lid_payload_holes/merged_lid.step
PYTHONPATH=/tmp/tartan-ocp python viewer/save_base_lid_assembly.py modified/merged_lid_payload_holes/merged_lid.step modified/base_lid_payload_assembly
```

The validation report checks analytic hole radii/depths, surrounding material,
retained mounting holes, valid STEP roundtrip, unchanged bounds, and a single
watertight STL body. Physical mounting fit has not been tested.

## Payload pattern rotated 90 degrees

The latest viewer revision is `modified/merged_lid_payload_holes_rotated90/`.
The seven-hole pattern is rotated 90° counterclockwise viewed from +Z about
A=(87,100). Coordinates in millimeters: F=(87,55.5), G=(87,144.5),
B=(107,90), C=(107,110), D=(127,90), E=(127,110). Hole dimensions and
counterbore depths are unchanged. It is rebuilt from the filled lid so the
previous six off-center hole locations are restored. Previous exports remain
available in `modified/merged_lid_payload_holes/`.

```sh
PYTHONPATH=/tmp/tartan-ocp python viewer/add_lid_payload_holes.py --rotate90
python viewer/draw_lid_payload_holes.py modified/merged_lid_payload_holes_rotated90
node viewer/prepare.cjs modified/main_base_extra_holes/main_base_extra_holes.step modified/merged_lid_payload_holes_rotated90/merged_lid.step
PYTHONPATH=/tmp/tartan-ocp python viewer/save_base_lid_assembly.py modified/merged_lid_payload_holes_rotated90/merged_lid.step modified/base_lid_payload_rotated90_assembly
```

## Three-piece lid prototype

`modified/three_piece_lid/` contains three lid parts, two relocated copies of the
existing handle, a six-solid assembly with the existing base, drawings, and a
hardware/assembly guide. The seven sensor holes remain in the middle panel.
The splits are at Y=40/160 with 0.4 mm gaps. Bolted underlap ledges and two ribs
reinforce the middle; no new base geometry is required. This is a prototype for
a 0.5–1 kg sensor payload, not a tested carrying-load rating.

Run `PYTHONPATH=/tmp/tartan-ocp python viewer/design_three_piece_lid.py`, then
`python viewer/preview_three_piece_lid.py`. Open
`http://127.0.0.1:8765/three-piece.html` for assembled, exploded or separated views.
The original one-piece viewer remains available at the root URL.
