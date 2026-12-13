"""Render upper and underside views of the finished one-piece lid."""
from pathlib import Path
import json
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pyvista as pv

OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'modified/merged_lid'
filled = json.loads((OUT / 'validation.json').read_text()).get('filled_top_slots', 0)
mesh = pv.read(OUT / 'merged_lid.stl').clean()
assert mesh.n_cells > 0
center = np.asarray(mesh.center)
images = []
for name, direction in [('top', (1, -1.5, 1.15)), ('underside', (-1, -1.5, -1.1))]:
    plotter = pv.Plotter(off_screen=True, window_size=(1100, 1000))
    plotter.set_background('white')
    plotter.add_mesh(mesh, color='#b7cbd7', smooth_shading=True,
                     split_sharp_edges=True, feature_angle=30,
                     ambient=.5, diffuse=.5, specular=0)
    edges = mesh.extract_feature_edges(feature_angle=35, boundary_edges=True,
                                      non_manifold_edges=True, manifold_edges=False)
    plotter.add_mesh(edges, color='#425564', line_width=.8, lighting=False)
    plotter.camera_position = [center + np.asarray(direction) * 500, center, (0, 0, 1)]
    plotter.enable_parallel_projection()
    plotter.reset_camera()
    image = plotter.screenshot(str(OUT / f'merged_lid_{name}.png'))
    assert image.std() > 10
    images.append(image)
    plotter.close()

fig = plt.figure(figsize=(14, 8), facecolor='white')
ink = '#233443'
fig.text(.04, .93, 'TARTANRGBT  /  MERGED LID', fontsize=21, weight='bold', color=ink)
fig.text(.04, .89, f'{filled} top slots filled · Round mounting holes retained · One connected solid' if filled else 'LEFT LID + RIGHT LID · One connected solid · Original assembly positions', fontsize=12, color=ink)
for i, (image, name) in enumerate(zip(images, ['UPPER VIEW', 'UNDERSIDE'])):
    ax = fig.add_axes([.025 + .5 * i, .12, .47, .72])
    ax.imshow(image)
    ax.axis('off')
    ax.set_title(name, fontsize=12, loc='left', color=ink, weight='bold')
fig.text(.04, .05, 'Full 5 mm top plate restored · Original outside dimensions preserved · Reference views, not to scale' if filled else 'Boolean union only · No added bridge · Handle and base remain separate · Reference views, not to scale', fontsize=11, color=ink)
fig.savefig(OUT / 'merged_lid_preview.png', dpi=180, facecolor='white')
plt.close(fig)
print(OUT / 'merged_lid_preview.png')
