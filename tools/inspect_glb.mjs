// Inspeciona um GLB sem three.js: animações, raízes, escala, skins e bounds das posições.
// Uso: node tools/inspect_glb.mjs assets/characters/military.glb [...]
import fs from 'node:fs';

for (const file of process.argv.slice(2)) {
  const data = fs.readFileSync(file);
  const jsonLen = data.readUInt32LE(12);
  const js = JSON.parse(data.subarray(20, 20 + jsonLen).toString('utf8'));
  console.log('\n===', file, (data.length / 1e6).toFixed(2), 'MB');
  console.log('nodes', js.nodes?.length || 0, 'meshes', js.meshes?.length || 0, 'skins', js.skins?.length || 0,
    'materials', js.materials?.length || 0, 'images', js.images?.length || 0);
  const roots = (js.scenes?.[0]?.nodes || []).map(i => js.nodes[i]);
  for (const r of roots) console.log('root:', r.name, 'scale', r.scale, 'translation', r.translation, 'rotation', r.rotation);
  if (js.skins) for (const s of js.skins) console.log('skin joints', s.joints.length, 'skeleton', s.skeleton);
  const names = (js.animations || []).map(a => a.name);
  console.log('anims', names.length, names);
  // bounds de todas as POSITION (min/max dos accessors)
  const pos = new Map();
  for (const m of js.meshes || []) for (const p of m.primitives) {
    const a = js.accessors[p.attributes.POSITION];
    if (a?.min && a?.max) pos.set(p.attributes.POSITION, a);
  }
  const mn = [Infinity, Infinity, Infinity], mx = [-Infinity, -Infinity, -Infinity];
  for (const a of pos.values()) for (let i = 0; i < 3; i++) {
    mn[i] = Math.min(mn[i], a.min[i]); mx[i] = Math.max(mx[i], a.max[i]);
  }
  console.log('POSITION bounds', mn.map(v => +v.toFixed(3)), '->', mx.map(v => +v.toFixed(3)),
    'tamanho', mx.map((v, i) => +(v - mn[i]).toFixed(3)));
}
