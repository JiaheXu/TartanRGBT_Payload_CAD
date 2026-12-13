"""Render the original main base as a dimensioned reference drawing."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import numpy as np
import pyvista as pv

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'drawings'
revision = '--revision' in sys.argv
if revision:
    OUTPUT = ROOT.parent / 'modified' / 'main_base_extra_holes'
OUTPUT.mkdir(exist_ok=True)
parts = json.loads((ROOT / 'parts.json').read_text())
base, = [part for part in parts if part['name'].startswith('Main Base')]
assert revision == ('(+4 holes)' in base['name']), 'Use --revision for revised model data'
vertices = np.asarray(base['positions']).reshape(-1, 3)
triangles = np.asarray(base['indices']).reshape(-1, 3)
size = np.ptp(vertices, axis=0)
assert np.allclose(size, [174, 200, 127], atol=0.001), size
vertices -= (vertices.max(axis=0) + vertices.min(axis=0)) / 2
faces = np.column_stack([np.full(len(triangles), 3), triangles]).ravel()
mesh = pv.PolyData(vertices, faces).clean(tolerance=1e-6, absolute=True)
edges = mesh.extract_feature_edges(feature_angle=25, boundary_edges=True,
                                  non_manifold_edges=True, manifold_edges=False)
assert mesh.n_cells == len(triangles) and edges.n_cells > 0


def render(direction, up, filename):
    plotter = pv.Plotter(off_screen=True, window_size=(1100, 880))
    plotter.set_background('white')
    plotter.add_mesh(mesh, color='#e4e8eb', smooth_shading=True,
                     split_sharp_edges=True, feature_angle=30,
                     ambient=0.65, diffuse=0.35, specular=0)
    plotter.add_mesh(edges, color='#29333c', line_width=1.2, lighting=False)
    plotter.camera_position = [np.asarray(direction) * 600, (0, 0, 0), up]
    plotter.enable_parallel_projection()
    plotter.camera.parallel_scale = 140
    plotter.reset_camera_clipping_range()
    image = plotter.screenshot(str(OUTPUT / filename))
    plotter.close()
    assert image.std() > 10, 'Empty render'
    return image


plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10})
fig = plt.figure(figsize=(14, 11), facecolor='white')
ink = '#233443'
fig.text(.055, .948, 'TARTANRGBT  /  MAIN BASE', fontsize=21, weight='bold', color=ink)
fig.text(.055, .920, 'Revision 01 · Four additional holes, shifted 20 mm left' if revision else 'Original geometry · Overall envelope dimensions', fontsize=12, color=ink)
fig.text(.945, .941, 'DIMENSIONS IN mm\nREFERENCE DRAWING', ha='right', va='center', fontsize=10, color=ink)
fig.add_artist(plt.Line2D([.05, .95], [.897, .897], transform=fig.transFigure, color=ink, lw=1))


def panel(bounds, image, title):
    ax = fig.add_axes(bounds)
    ax.imshow(image, extent=(-175, 175, -140, 140), interpolation='lanczos')
    ax.set(xlim=(-175, 175), ylim=(-140, 140), aspect='equal')
    ax.axis('off')
    ax.text(-166, 130, title, va='top', fontsize=11, weight='bold', color=ink)
    return ax


def horizontal(ax, low, high, edge, at, text):
    for x in [low, high]:
        ax.plot([x, x], [edge, at - 5], color=ink, lw=.65)
    ax.annotate('', xy=(low, at), xytext=(high, at),
                arrowprops={'arrowstyle': '<|-|>', 'lw': .8, 'color': ink, 'shrinkA': 0, 'shrinkB': 0})
    ax.text((low + high) / 2, at + 4, text, ha='center', va='bottom', color=ink,
            bbox={'facecolor': 'white', 'edgecolor': 'none', 'pad': 1.4}, fontsize=12)


def vertical(ax, low, high, edge, at, text):
    for y in [low, high]:
        ax.plot([edge, at + 5], [y, y], color=ink, lw=.65)
    ax.annotate('', xy=(at, low), xytext=(at, high),
                arrowprops={'arrowstyle': '<|-|>', 'lw': .8, 'color': ink, 'shrinkA': 0, 'shrinkB': 0})
    ax.text(at + 5, (low + high) / 2, text, rotation=90, ha='left', va='center', color=ink,
            bbox={'facecolor': 'white', 'edgecolor': 'none', 'pad': 1.4}, fontsize=12)


x, y, z = size / 2
top = panel([.045, .505, .445, .36], render((0, 0, 1), (0, 1, 0), 'base_top.png'), 'TOP  ·  X–Y')
horizontal(top, -x, x, -y, -116, '174')
vertical(top, -y, y, x, 109, '200')
if revision:
    for old_x in (36.5, 131.5):
        for old_y in (34, 166):
            top.add_patch(Circle((old_x - 20 - x, old_y - y), 4.6, fill=False, color='#008867', lw=1.6))
        horizontal(top, old_x - 20 - x, old_x - x, 71, 86, '20')
    top.text(-166, -137, 'Green rings: new hole locations', color='#008867', fontsize=9)
panel([.51, .505, .445, .36], render((1, -1.5, 1.1), (0, 0, 1), 'base_iso.png'), 'ISOMETRIC')
front = panel([.045, .145, .445, .36], render((0, -1, 0), (0, 0, 1), 'base_front.png'), 'FRONT  ·  X–Z  ·  LOOKING +Y')
horizontal(front, -x, x, -z, -88, '174')
vertical(front, -z, z, x, 109, '127')
right = panel([.51, .145, .445, .36], render((1, 0, 0), (0, 0, 1), 'base_right.png'), 'RIGHT  ·  Y–Z  ·  LOOKING −X')
horizontal(right, -y, y, -z, -88, '200')
vertical(right, -z, z, y, 121, '127')

fig.add_artist(Rectangle((.05, .045), .9, .085, fill=False, lw=1, edgecolor=ink, transform=fig.transFigure))
fig.text(.065, .105, 'MAIN BASE — REV 01     |     174 × 200 × 127 mm' if revision else 'MAIN BASE v9     |     174 × 200 × 127 mm', weight='bold', fontsize=12, color=ink)
fig.text(.065, .081, '4 added blind holes: Ø6.7 × 6 deep · Entrance chamfer 0.5 × 45° · Original holes retained' if revision else 'Source: base_lids_handle.step  ·  Third-angle arrangement  ·  Not to scale', fontsize=9, color=ink)
fig.text(.065, .060, 'New centers (X, Y): (16.5, 34), (16.5, 166), (111.5, 34), (111.5, 166) mm · 1 mm floor retained · Not to scale' if revision else 'STEP-derived display mesh (0.1 mm deflection). Overall reference dimensions only; no hole, wall, or fit tolerances specified.', fontsize=9, color=ink)
fig.text(.935, .095, 'SHEET 01\nBASE / REV 01' if revision else 'SHEET 01\nBASE / AS SUPPLIED', ha='right', va='center', fontsize=10, color=ink)
fig.savefig(OUTPUT / 'main_base_dimensions.png', dpi=180, facecolor='white')
plt.close(fig)
print(OUTPUT / 'main_base_dimensions.png')
