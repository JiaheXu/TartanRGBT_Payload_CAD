const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

(async () => {
  const occt = await require('occt-import-js')();
  const parts = [];
  for (const [file, count] of [['base_lids_handle.step', 4], ['sensor_case.step', 1]]) {
    const result = occt.ReadStepFile(fs.readFileSync(path.join(__dirname, '../step', file)), {
      linearUnit: 'millimeter', linearDeflectionType: 'absolute_value',
      linearDeflection: 0.1, angularDeflection: 0.3,
    });
    assert(result.success, `Cannot read ${file}`);
    assert.equal(result.meshes.length, count, `Unexpected part count in ${file}`);
    const names = new Map();
    function walk(node, parentName = '') {
      const name = node.name && node.name !== 'SOLID' ? node.name : parentName;
      for (const index of node.meshes) names.set(index, name);
      for (const child of node.children) walk(child, name);
    }
    walk(result.root);
    result.meshes.forEach((mesh, i) => {
      const positions = mesh.attributes.position.array;
      const indices = mesh.index.array;
      assert(positions.length > 0 && positions.length % 3 === 0);
      assert(indices.length > 0 && indices.length % 3 === 0);
      assert(positions.every(Number.isFinite));
      assert(indices.every(n => Number.isInteger(n) && n >= 0 && n < positions.length / 3));
      const name = names.get(i) || mesh.name;
      parts.push({name, source: file, positions, normals: mesh.attributes.normal?.array, indices});
      console.log(name, `${indices.length / 3} triangles`);
    });
  }
  if (process.argv[2]) {
    const revision = occt.ReadStepFile(fs.readFileSync(process.argv[2]), {
      linearUnit: 'millimeter', linearDeflectionType: 'absolute_value',
      linearDeflection: 0.1, angularDeflection: 0.3,
    });
    assert(revision.success && revision.meshes.length === 1, 'Expected one revised base solid');
    const mesh = revision.meshes[0];
    const index = parts.findIndex(part => part.name.startsWith('Main Base'));
    assert(index >= 0);
    parts[index] = {name: 'Main Base (+4 holes)', source: process.argv[2],
      positions: mesh.attributes.position.array, normals: mesh.attributes.normal?.array,
      indices: mesh.index.array};
    console.log('Replaced main base with', process.argv[2]);
  }
  if (process.argv[3]) {
    const revision = occt.ReadStepFile(fs.readFileSync(process.argv[3]), {
      linearUnit: 'millimeter', linearDeflectionType: 'absolute_value',
      linearDeflection: 0.1, angularDeflection: 0.3,
    });
    assert(revision.success && revision.meshes.length === 1, 'Expected one merged lid solid');
    const mesh = revision.meshes[0];
    const left = parts.findIndex(part => part.name === 'LEFT LID');
    const right = parts.findIndex(part => part.name === 'RIGHT LID');
    assert(left >= 0 && right > left);
    parts[left] = {name: 'Merged lid', source: process.argv[3],
      positions: mesh.attributes.position.array, normals: mesh.attributes.normal?.array,
      indices: mesh.index.array};
    parts.splice(right, 1);
    console.log('Replaced both lids with', process.argv[3]);
  }
  fs.writeFileSync(path.join(__dirname, 'parts.json'), JSON.stringify(parts));
})().catch(error => { console.error(error); process.exitCode = 1; });
