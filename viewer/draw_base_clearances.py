"""Dimension the measured floor perimeter and new hole entrances."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

OUT = Path(__file__).resolve().parent.parent / 'modified/main_base_extra_holes'
data = json.loads((OUT / 'hole_clearances.json').read_text())
assert len(data['holes']) == 4
ink, green, gray = '#233443', '#008867', '#a3acb3'
fig = plt.figure(figsize=(11, 10), facecolor='white')
fig.text(.065, .955, 'MAIN BASE  /  NEW HOLE CLEARANCES', fontsize=18, weight='bold', color=ink)
fig.text(.065, .925, 'Floor plan at Z = 0 mm · Dimensions from hole centers · All values in mm', fontsize=11, color=ink)
ax = fig.add_axes([.07, .20, .86, .68])
ax.set(xlim=(-15, 189), ylim=(-4, 204), aspect='equal')
ax.axis('off')
# Only the measured floor and holes are shown; upper wall details are omitted.
ax.add_patch(Rectangle((0, 0), 174, 200, fc='#edf0f2', ec=gray, lw=.8))
ax.add_patch(Rectangle((6, 6), 162, 188, fc='white', ec=ink, lw=1.5))
for x in (36.5, 131.5):
    for y in (34, 166):
        ax.add_patch(Circle((x, y), 3.85, fill=False, ec=gray, lw=1))


def horizontal(a, b, origin_y, y, text):
    for x in (a, b):
        ax.plot([x, x], [origin_y, y + (3 if y > origin_y else -3)], color=ink, lw=.6)
    ax.annotate('', xy=(a, y), xytext=(b, y), arrowprops=dict(arrowstyle='<|-|>', lw=.7, color=ink, shrinkA=0, shrinkB=0))
    ax.text((a + b) / 2, y + 2, text, ha='center', va='bottom', fontsize=11, color=ink,
            bbox=dict(facecolor='white', edgecolor='none', pad=.5))


def vertical(a, b, origin_x, x, text):
    for y in (a, b):
        ax.plot([origin_x, x + 2], [y, y], color=ink, lw=.6)
    ax.annotate('', xy=(x, a), xytext=(x, b), arrowprops=dict(arrowstyle='<|-|>', lw=.7, color=ink, shrinkA=0, shrinkB=0))
    ax.text(x + 2, (a + b) / 2, text, ha='left', va='center', fontsize=11, color=ink,
            bbox=dict(facecolor='white', edgecolor='none', pad=.5))


for hole in data['holes']:
    x, y = hole['center_xy_mm']
    ax.add_patch(Circle((x, y), data['entrance_radius_mm'], fc='#e0f1eb', ec=green, lw=1.5))
    ax.plot([x-5, x+5], [y, y], color=green, lw=.55)
    ax.plot([x, x], [y-5, y+5], color=green, lw=.55)
    ax.text(x, y + (-9 if y > 100 else 9), hole['label'], ha='center', va='center', color=green, fontsize=12, weight='bold')
    side = 6 if hole['nearest_x_side'] == 'left' else 168
    horizontal(min(x, side), max(x, side), y, y + (15 if y > 100 else -15), f"{hole['x_center_to_edge_mm']:g}")
    end = 194 if y > 100 else 6
    vertical(min(y, end), max(y, end), x, x + 31 if x < 50 else x - 24, '28')

ax.text(87, 105, 'FLAT FLOOR', ha='center', color=ink, fontsize=12)
ax.text(87, 96, '162 × 188', ha='center', color=ink, fontsize=11)
ax.text(87, 84, 'Inner outline = start of wall-floor fillet', ha='center', color=ink, fontsize=9)
fig.text(.075, .15, 'ENTRANCE-RIM CLEARANCE  (Ø7.7 chamfer mouth)', fontsize=11, weight='bold', color=ink)
fig.text(.075, .12, 'A / C:  6.65 to left edge  ·  24.15 to nearest end edge', fontsize=11, color=ink)
fig.text(.075, .095, 'B / D:  52.65 to right edge  ·  24.15 to nearest end edge', fontsize=11, color=ink)
fig.text(.075, .055, 'Green: new holes   ·   Gray: original holes   ·   Upper wall details omitted   ·   Reference drawing, not to scale', fontsize=9, color=ink)
fig.savefig(OUT / 'hole_edge_clearances.png', dpi=180, facecolor='white')
plt.close(fig)
print(OUT / 'hole_edge_clearances.png')
