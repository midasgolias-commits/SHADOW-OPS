// foco no topo da escada: por que o jogador para em z=11.27?
import { CollisionWorld } from '../../src/world/CollisionWorld.js';
import { FAVELA } from '../../src/world/FavelaDataV2.js';

const world = new CollisionWorld();
for (const b of FAVELA.boxes) {
  world.addBox({ x: b[0], y: b[1], z: b[2] }, { x: b[3], y: b[4], z: b[5] }, b[6]);
}
const hitList = (x, y, z, r = .35, h = 1.8) =>
  world.boxes.filter(b => x - r < b.max.x - 1e-4 && x + r > b.min.x + 1e-4 &&
    y < b.max.y - 1e-4 && y + h > b.min.y + 1e-4 &&
    z - r < b.max.z - 1e-4 && z + r > b.min.z + 1e-4)
    .map(b => [b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z, b.tag]);

const R = .35, H = 1.8;
const approach = (v, target, step) => v < target ? Math.min(v + step, target) : Math.max(v - step, target);
const p = { x: 2.8, y: 0.2, z: 16.4 }, v = { x: 0, y: 0, z: 0 };
let grounded = false;
const keys = { KeyW: true };

for (let i = 0; i < 600; i++) {
  const fw = (keys.KeyW ? 1 : 0) - (keys.KeyS ? 1 : 0);
  const sy = 0, cy = 1;
  let wx = 0, wz = -fw;
  const speed = 5.2, accel = (grounded ? 55 : 12) / 60;
  v.x = approach(v.x, wx * speed, accel); v.z = approach(v.z, wz * speed, accel);
  v.y = Math.max(v.y - 22 / 60, -50);
  const before = { ...p, vz: v.z };
  grounded = world.move(p, v, 1 / 60, R, H);
  if (i > 120 && i % 10 === 0 || p.z < 11.5) {
    console.log(i, 'before z', before.z.toFixed(3), 'vz', before.vz.toFixed(2), '-> z', p.z.toFixed(3), 'y', p.y.toFixed(2), 'g', grounded, 'vz', v.z.toFixed(2));
  }
}
console.log('FINAL', p, 'anyHit', world.anyHit(p.x, p.y, p.z, R, H), 'hits', JSON.stringify(hitList(p.x, p.y, p.z)));

// sai para leste no andar de cima, volta e desce
for (const [key, frames] of [['KeyD', 90], ['KeyA', 90], ['KeyS', 600], ['KeyD', 12], ['KeyS', 90]]) {
  for (const k in keys) keys[k] = false;
  keys[key] = true;
  let maxY = p.y, minY = p.y;
  const tr = [];
  for (let i = 0; i < frames; i++) {
    const fw = (keys.KeyW ? 1 : 0) - (keys.KeyS ? 1 : 0);
    const st = (keys.KeyD ? 1 : 0) - (keys.KeyA ? 1 : 0);
    let wx = st, wz = -fw;
    const len = Math.hypot(wx, wz); if (len > 0) { wx /= len; wz /= len; }
    const speed = 5.2, accel = (grounded ? 55 : 12) / 60;
    v.x = approach(v.x, wx * speed, accel); v.z = approach(v.z, wz * speed, accel);
    v.y = Math.max(v.y - 22 / 60, -50);
    grounded = world.move(p, v, 1 / 60, R, H);
    maxY = Math.max(maxY, p.y); minY = Math.min(minY, p.y);
    if (i % 10 === 0) tr.push([i, +p.z.toFixed(3), +p.y.toFixed(3), +v.y.toFixed(2), grounded ? 1 : 0, hitList(p.x, p.y, p.z).length]);
  }
  console.log(key, frames, '->', { x: +p.x.toFixed(3), y: +p.y.toFixed(3), z: +p.z.toFixed(3), g: grounded, maxY: +maxY.toFixed(2), minY: +minY.toFixed(2), hits: hitList(p.x, p.y, p.z).length });
  if (key === 'KeyS') console.log('  tr', JSON.stringify(tr.slice(0, 12)));
}
