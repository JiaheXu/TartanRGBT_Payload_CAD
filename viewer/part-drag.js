import * as THREE from 'three';

export function enablePartDragging({parts, camera, renderer, controls, render, caption}) {
  const canvas = renderer.domElement;
  const mode = document.getElementById('interaction');
  const planeChoice = document.getElementById('drag-plane');
  const selectedName = document.getElementById('selected-part');
  const fields = ['x', 'y', 'z'].map(axis => document.getElementById(`offset-${axis}`));
  const raycaster = new THREE.Raycaster(), pointer = new THREE.Vector2();
  const plane = new THREE.Plane(), startHit = new THREE.Vector3(), startPosition = new THREE.Vector3();
  let selected = null, activePointer = null;

  function refresh() {
    selectedName.textContent = selected ? selected.name : 'Select a part in the model or list';
    fields.forEach((field, i) => {
      field.disabled = !selected;
      field.value = selected ? selected.mesh.position.getComponent(i).toFixed(2) : '';
    });
    document.getElementById('reset-part').disabled = !selected;
  }
  function select(part) {
    if (selected) selected.mesh.material.emissive.setHex(0);
    selected = part;
    if (selected) selected.mesh.material.emissive.setHex(0x243b45);
    refresh(); render();
  }
  function setRay(event) {
    const rect = canvas.getBoundingClientRect();
    pointer.set((event.clientX - rect.left) / rect.width * 2 - 1, -(event.clientY - rect.top) / rect.height * 2 + 1);
    raycaster.setFromCamera(pointer, camera);
  }
  function changed() {
    refresh();
    caption.textContent = `${selected.name} · Offset from fitted position: ${selected.mesh.position.toArray().map(n => n.toFixed(1)).join(', ')} mm (X, Y, Z)`;
    render();
  }
  function stop() {
    if (activePointer !== null && canvas.hasPointerCapture(activePointer)) canvas.releasePointerCapture(activePointer);
    activePointer = null; controls.enabled = true; canvas.style.cursor = '';
  }
  // Capture before OrbitControls so moving a part never rotates the camera too.
  canvas.addEventListener('pointerdown', event => {
    if (event.button !== 0 || !event.isPrimary || mode.value !== 'move' || activePointer !== null) return;
    setRay(event);
    const hit = raycaster.intersectObjects(parts.filter(p => p.mesh.visible).map(p => p.mesh), false)[0];
    if (!hit) return;
    select(parts.find(p => p.mesh === hit.object));
    const normal = new THREE.Vector3();
    if (planeChoice.value === 'xy') normal.set(0, 0, 1);
    else if (planeChoice.value === 'xz') normal.set(0, 1, 0);
    else if (planeChoice.value === 'yz') normal.set(1, 0, 0);
    else camera.getWorldDirection(normal);
    if (Math.abs(raycaster.ray.direction.dot(normal)) < 0.08) {
      caption.textContent = 'This plane is nearly edge-on. Rotate the view or choose Screen plane.';
      event.stopImmediatePropagation(); return;
    }
    plane.setFromNormalAndCoplanarPoint(normal, hit.point);
    raycaster.ray.intersectPlane(plane, startHit);
    startPosition.copy(selected.mesh.position);
    activePointer = event.pointerId; controls.enabled = false;
    canvas.setPointerCapture(activePointer); canvas.style.cursor = 'grabbing';
    event.preventDefault(); event.stopImmediatePropagation();
  }, true);
  canvas.addEventListener('pointermove', event => {
    if (event.pointerId !== activePointer) return;
    setRay(event);
    const point = raycaster.ray.intersectPlane(plane, new THREE.Vector3());
    if (point) {selected.mesh.position.copy(startPosition).add(point.sub(startHit)); changed();}
    event.preventDefault(); event.stopImmediatePropagation();
  }, true);
  for (const type of ['pointerup', 'pointercancel', 'lostpointercapture']) {
    canvas.addEventListener(type, event => {
      if (event.pointerId !== activePointer) return;
      stop(); event.stopImmediatePropagation();
    }, true);
  }
  window.addEventListener('blur', stop);
  mode.addEventListener('change', stop);
  fields.forEach((field, i) => field.addEventListener('change', () => {
    const value = field.valueAsNumber;
    if (selected && Number.isFinite(value)) {selected.mesh.position.setComponent(i, value); changed();}
    else refresh();
  }));
  document.getElementById('reset-part').addEventListener('click', () => {
    if (selected) {selected.mesh.position.set(0, 0, 0); changed();}
  });
  parts.forEach(part => {
    const button = document.createElement('button'); button.textContent = 'Select / move';
    button.setAttribute('aria-label', `Select ${part.name} to move`);
    button.addEventListener('click', () => {part.mesh.visible = true; part.checkbox.checked = true; select(part);});
    part.row.append(button);
    part.checkbox.addEventListener('change', () => {if (selected === part && !part.mesh.visible) select(null);});
  });
  refresh();
  return {refresh: () => {if (selected && !selected.mesh.visible) select(null); else refresh();}};
}
