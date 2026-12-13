import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const stage = document.getElementById('stage');
const status = document.getElementById('status');
const list = document.getElementById('parts');
const layout = document.getElementById('layout');
const caption = document.getElementById('caption');
const colors = [0x388bb5, 0xdb984b, 0x7b69ae, 0x409b83, 0xd0717d];

try {
  THREE.Object3D.DEFAULT_UP.set(0, 0, 1);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xedf1f4);
  const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 100000);
  const renderer = new THREE.WebGLRenderer({antialias: true});
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.domElement.setAttribute('aria-label', '3D parts. Use the part buttons to isolate and fit individual models.');
  stage.prepend(renderer.domElement);
  const controls = new OrbitControls(camera, renderer.domElement);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8696a7, 2.4));
  const light = new THREE.DirectionalLight(0xffffff, 3);
  light.position.set(300, -400, 700); scene.add(light);
  const fill = new THREE.DirectionalLight(0xffffff, 1.4);
  fill.position.set(-300, 200, 100); scene.add(fill);
  const response = await fetch(document.body.dataset.models || './parts.json');
  if (!response.ok) throw new Error(`Model data: HTTP ${response.status}`);
  const data = await response.json();
  let dragUI;
  const parts = data.map((part, i) => {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(part.positions, 3));
    geometry.setIndex(part.indices);
    if (part.normals) geometry.setAttribute('normal', new THREE.Float32BufferAttribute(part.normals, 3));
    else geometry.computeVertexNormals();
    geometry.computeBoundingBox();
    const color = part.color ?? colors[i % colors.length];
    const mesh = new THREE.Mesh(geometry, new THREE.MeshStandardMaterial({color, roughness: 0.75, metalness: 0.05, side: THREE.DoubleSide}));
    scene.add(mesh);
    const size = geometry.boundingBox.getSize(new THREE.Vector3());
    const center = geometry.boundingBox.getCenter(new THREE.Vector3());
    const name = part.name.replace(/ v\d+$/i, '').replace(/LEFT LID/, 'Left lid').replace(/RIGHT LID/, 'Right lid').replace(/sensor_case/, 'Sensor case');
    const row = document.createElement('div'); row.className = 'part';
    const label = document.createElement('label');
    const checkbox = document.createElement('input'); checkbox.type = 'checkbox'; checkbox.checked = true;
    const swatch = document.createElement('span'); swatch.className = 'swatch'; swatch.style.background = `#${color.toString(16).padStart(6, '0')}`;
    label.append(checkbox, swatch, document.createTextNode(name));
    const dimensions = document.createElement('small'); dimensions.textContent = `${size.toArray().map(n => n.toFixed(1)).join(' × ')} mm · X / Y / Z`;
    const inspect = document.createElement('button'); inspect.textContent = 'Inspect'; inspect.setAttribute('aria-label', `Inspect ${name}`);
    row.append(label, dimensions, inspect); list.append(row);
    checkbox.addEventListener('change', () => {mesh.visible = checkbox.checked; updateCaption(); render();});
    inspect.addEventListener('click', () => {parts.forEach(p => {p.mesh.visible = p === parts[i]; p.checkbox.checked = p.mesh.visible;}); updateCaption(); fit();});
    return {mesh, size, center, checkbox, name, row, inspect, explode: part.explode || [0, 0, 0]};
  });
  function render() {renderer.render(scene, camera);}
  function updateCaption() {
    dragUI?.refresh();
    const visible = parts.filter(p => p.mesh.visible);
    caption.textContent = visible.length === 1 ? visible[0].name : visible.length ? `${visible.length} parts · ${layout.selectedOptions[0].text}` : 'All parts hidden';
  }
  function fit() {
    const box = new THREE.Box3();
    parts.filter(p => p.mesh.visible).forEach(p => box.expandByObject(p.mesh));
    if (box.isEmpty()) return;
    const sphere = box.getBoundingSphere(new THREE.Sphere());
    const angle = Math.min(THREE.MathUtils.degToRad(camera.fov) / 2, Math.atan(Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2) * camera.aspect));
    const distance = sphere.radius / Math.sin(angle) * 1.12;
    camera.position.copy(sphere.center).add(new THREE.Vector3(0.45, -1, 0.85).normalize().multiplyScalar(distance));
    controls.target.copy(sphere.center); camera.near = Math.max(distance / 10000, 0.01); camera.far = distance * 100;
    camera.updateProjectionMatrix(); controls.update(); render();
  }
  function arrange() {
    const cellX = Math.max(...parts.map(p => p.size.x)) + 65;
    const cellY = Math.max(...parts.map(p => p.size.y)) + 65;
    parts.forEach((part, i) => {
      part.mesh.position.set(0, 0, 0);
      if (layout.value === 'exploded') part.mesh.position.fromArray(part.explode);
      if (layout.value === 'separated') part.mesh.position.set((i % 3 - 1) * cellX, (0.5 - Math.floor(i / 3)) * cellY, part.size.z / 2).sub(part.center);
    });
    updateCaption(); fit();
  }
  function showAssembly() {
    layout.value = 'source';
    parts.forEach(part => {
      part.mesh.visible = document.body.dataset.assemblyAll === 'true' || part.name.startsWith('Main Base') || ['Merged lid', 'Left lid', 'Right lid'].includes(part.name);
      part.checkbox.checked = part.mesh.visible;
    });
    arrange();
  }
  controls.addEventListener('change', render);
  new ResizeObserver(() => {
    const {width, height} = stage.getBoundingClientRect();
    renderer.setSize(width, height); camera.aspect = width / height; camera.updateProjectionMatrix(); render();
  }).observe(stage);
  const rect = stage.getBoundingClientRect(); renderer.setSize(rect.width, rect.height); camera.aspect = rect.width / rect.height;
  layout.addEventListener('change', arrange);
  document.getElementById('assembly')?.addEventListener('click', showAssembly);
  document.getElementById('fit').addEventListener('click', fit);
  document.getElementById('all').addEventListener('click', () => {parts.forEach(p => {p.mesh.visible = true; p.checkbox.checked = true;}); updateCaption(); fit();});
  status.textContent = `${parts.length} parts loaded · Dimensions in millimeters`;
  if (document.body.dataset.draggable === 'true') {
    const {enablePartDragging} = await import('./part-drag.js');
    dragUI = enablePartDragging({parts, camera, renderer, controls, render, caption});
  }
  arrange();
  const params = new URLSearchParams(location.search);
  const focus = parts.findIndex(part => part.name === params.get('part'));
  if (params.get('view') === 'assembly') showAssembly();
  else if (focus >= 0) parts[focus].inspect.click();
  // Expose read-only diagnostics for a browser smoke check.
  window.viewerState = () => ({parts: parts.map(p => ({name: p.name, visible: p.mesh.visible, position: p.mesh.position.toArray()})), triangles: renderer.info.render.triangles});
} catch (error) {
  status.textContent = `Unable to load viewer: ${error.message}`;
  console.error(error);
}
