// por que KeyD no topo da escada empurra o jogador para oeste?
import { CollisionWorld } from '../../src/world/CollisionWorld.js';
import { FAVELA } from '../../src/world/FavelaDataV2.js';

const world = new CollisionWorld();
for (const b of FAVELA.boxes) {
  world.addBox({ x: b[0], y: b[1], z: b[2] }, { x: b[3], y: b[4], z: b[5] }, b[6]);
}
const R = .35, H = 1.8;
const approach = (v, t, s) => v < t ? Math.min(v + s, t) : Math.max(v - s, t);
const p = { x: 2.8, y: 2.85, z: 11.2701 }, v = { x: 0, y: 0, z: 0 };
let yaw = 0, grounded = true;
const keys = { KeyD: true };
const hitList = (x, y, z, r, h) => world.boxes.filter(b => world._hit(x, y, z, r, h, b))
  .map(b => [b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z, b.tag]);

for (let i = 0; i < 8; i++) {
  const fw = 0, st = 1;
  const sy = Math.sin(yaw), cy = Math.cos(yaw);
  let wx = -sy * fw + cy * st, wz = -cy * fw - sy * st;
  const len = Math.hypot(wx, wz); if (len > 0) { wx /= len; wz /= len; }
  const speed = 5.2, accel = (grounded ? 55 : 12) / 60;
  v.x = approach(v.x, wx * speed, accel); v.z = approach(v.z, wz * speed, accel);
  v.y = Math.max(v.y - 22 / 60, -50);
  const bp = { ...p }, bv = { ...v };
  grounded = world.move(p, v, 1 / 60, R, H);
  console.log(i, 'p', bp, 'v', bv, '=>', p, 'v', v, 'g', grounded);
  console.log('   hit@after', JSON.stringify(hitList(p.x, p.y, p.z, R, H)));
  console.log('   ground@-3cm', JSON.stringify(hitList(p.x, p.y - .03, p.z, R, H * .5)));
}
