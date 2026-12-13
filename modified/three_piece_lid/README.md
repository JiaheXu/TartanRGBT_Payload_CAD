# Three-piece lid — prototype 1

This revision splits the lid along its long (Y) direction. The middle piece carries the current seven-hole LiDAR/IMU pattern; a copy of the original printed top handle mounts on each end piece. The design target is a 0.5–1 kg sensor payload. This is a geometric prototype, not a tested load rating for either the sensor panel or carrying the complete enclosure.

## Parts and coordinates

All dimensions are millimeters in the existing assembly frame. The central roof is 174 mm wide and nominally 5 mm thick. All original external mounting features are retained except the material removed at the two split seams.

| Part | Main roof Y range | Features |
|---|---|---|
| `front_handle_end` | Original front extension through 39.8 | Handle at Y=10, underside ledge reaches Y=53 |
| `middle_sensor_panel` | 40.2 to 159.8 | Seven sensor holes, two underside ribs, eight recessed joint screws |
| `rear_handle_end` | 160.2 through original rear extension | Handle at Y=190, underside ledge reaches Y=147 |
| `handle_front` / `handle_rear` | 0–20 / 180–200 | Original handle shape, relocated only |

There are 0.4 mm gaps at Y=40 and 160. End-piece ledges bear directly on the middle panel underside at Z=120. No vertical gap is intentionally clamped closed. The ledges are 6.5 mm deep below the roof and extend from X=17 to 157. The middle panel has two 4 mm wide, 6 mm deep transverse ribs at Y=70 and 130. Joint screw rows are Y=46.5 and 153.5, at X=32, 67, 107, 142.

The seven sensor holes remain at A=(87,100), B=(107,90), C=(107,110), D=(127,90), E=(127,110), F=(87,55.5), G=(87,144.5). A is Ø6.25 through, F/G are Ø4 through, and B–E are Ø2 through with Ø4 × 2 deep top counterbores. The closest sensor-hole rim is 13.3 mm from a split edge.

The main base stays at `../main_base_extra_holes/main_base_extra_holes.step` / `.stl`. Its four previously added holes are retained. There is no new base revision. `assembly.step` includes that base, three lid pieces, and two handles as six solids; fasteners and sensors are not included.

## Hardware

| Qty | Item | Purpose |
|---:|---|---|
| 8 | M4 × 10 ISO 7380-1 button-head screws | Middle panel to end-piece ledges |
| 8 | M4 hex nuts, nominal 7 mm across flats × 3.2 mm thick | Slide into ledge slots from the inner free edges |
| 4 | M5 × 25 socket-head screws | Two bolts per handle |
| 4 | M5 nuts, nominal 8 mm across flats × 4 mm thick | Under end-piece roof |
| 4 | M5 washers, maximum 10 mm OD × 1 mm thick | Between end-piece roof and M5 nut |
| Existing set | Original enclosure fasteners | Refit all retained lid-to-base attachment points |

M4 bores are Ø4.5. Their Ø8.4 × 2.4 deep recesses suit a nominal Ø7.6 × 2.2 mm ISO 7380-1 button head; do not substitute taller socket-cap heads without changing the recess. The M4 nut slots are 7.4 mm wide and 3.6 mm high, with a bottom retaining skin and an open side. The original handles have Ø5.5 bores and Ø10 head access recesses.

Hardware dimensional references: [Bossard ISO 7380-1 button-head drawing](https://www.tme.eu/Document/1300c42edc34d0b58933bd30eeddc6e2/BN1593.pdf), [Bossard DIN 934 / ISO 4032 nut drawing](https://www.tme.eu/Document/c024ef5d527d71462cbdb32e7b9d0ba0/BN_599_1_Bossard_1.pdf). Confirm the actual purchased nuts and screws against the pockets before a full print.

## Assembly and printing

1. Fit both handles to their end pieces with the M5 hardware. Fit washers and nuts from underneath before attaching the ends to the base.
2. Slide four M4 nuts into each ledge. Align their threads with the vertical holes.
3. Install the end pieces using their retained original base attachments.
4. Lower the middle panel onto the ledges, then fit the eight M4 screws and the retained middle-panel base fasteners. The new screw heads should finish below the top surface.
5. Fit the LiDAR/IMU using the original seven-hole pattern. Joint access may require removing the sensor mount first, depending on its footprint.

The broad top face is a candidate bed-facing orientation for each lid piece, but slicer support and bridge inspection are still required for the original skirts, tabs, curved extensions and nut slots. Start with a small fit test of the seam/nut geometry. [Prusa identifies PETG as suitable for mechanical parts](https://help.prusa3d.com/article/petg_2059); material choice and settings must also suit the actual case temperature and loading. No print recipe or structural rating has been validated here.

## Checks and limits

Each exported part is one valid STEP solid and one watertight, consistently oriented STL body. STEP reloads are checked. The three lid pieces have no positive-volume overlap. The new ribs and ledges do not intersect the current base. New fastener keep-out envelopes also clear it. Original base/lid interfaces are inherited; this is not a complete requalification of the original enclosure.

`removal_check.json` records discrete upward translations of the middle panel against the base and end pieces. It is not a proof of every continuous installation/removal motion.

Allow up to 10 mm below the original roof for the new handle hardware, and 6–7.4 mm for ribs/joint hardware. Installed electronics, cabling, actual sensor bodies, scan field of view, sealing, dynamic loads, material creep and physical print tolerances have not been verified. The handles retain their original geometry; the total enclosure carrying load is not rated by this design.

## Rebuild

From the repository root:

```sh
PYTHONPATH=/tmp/tartan-ocp python viewer/design_three_piece_lid.py
MPLCONFIGDIR=/tmp/tartan-matplotlib python viewer/preview_three_piece_lid.py
PYTHONPATH=/tmp/tartan-ocp python viewer/check_panel_removal.py
```

Open `http://127.0.0.1:8765/three-piece.html` and select Assembled, Exploded assembly, or Separate print parts. Individual parts can be hidden or isolated.
