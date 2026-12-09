// diagnóstico da escada do bar: replica o PlayerController.update em Node,
// com o CollisionWorld real e os dados da V2. Não abre navegador.
import { CollisionWorld } from '../../src/world/CollisionWorld.js';
import { FAVELA } from '../../src/world/FavelaDataV2.js';

const world = new CollisionWorld();
for (const b of FAVELA.boxes) {
  world.addBox({ x: b[0], y: b[1], z: b[2] }, { x: b[3], y: b[4], z: b[5] }, b[6]);
}

const R = .35, H = 1.8;
const approach = (v, target, step) => v < target ? Math.min(v + step, target) : Math.max(v - step, target);
const p = { x: 2.8, y: 0.2, z: 16.4 }, v = { x: 0, y: 0, z: 0 };
let yaw = 0, grounded = false, lastGroundY = p.y;
const keys = {};

function update(dt) {
  const fw = (keys.KeyW ? 1 : 0) - (keys.KeyS ? 1 : 0);
  const st = (keys.KeyD ? 1 : 0) - (keys.KeyA ? 1 : 0);
  const sy = Math.sin(yaw), cy = Math.cos(yaw);
  let wx = -sy * fw + cy * st, wz = -cy * fw - sy * st;
  const len = Math.hypot(wx, wz); if (len > 0) { wx /= len; wz /= len; }
  const speed = 5.2;
  const accel = (grounded ? (len > 0 ? 55 : 45) : 12) * dt;
  v.x = approach(v.x, wx * speed, accel); v.z = approach(v.z, wz * speed, accel);
  v.y = Math.max(v.y - 22 * dt, -50);
  grounded = world.move(p, v, dt, R, H);
  if (grounded) lastGroundY = p.y;
}

function walk(key, frames, every = 30) {
  for (const k in keys) keys[k] = false;
  keys[key] = true;
  const trace = [];
  for (let i = 0; i < frames; i++) {
    const before = { ...p, vx: v.x, vy: v.y, vz: v.z, yaw };
    update(1 / 60);
    if (i < 8 || i % every === 0) trace.push({ i, yaw: +yaw.toFixed(3), ...before, x2: +p.x.toFixed(3), y2: +p.y.toFixed(3), z2: +p.z.toFixed(3), v: [+v.x.toFixed(2), +v.y.toFixed(2), +v.z.toFixed(2)], g: grounded });
  }
  keys[key] = false;
  return trace;
}

// assenta
for (let i = 0; i < 60; i++) update(1 / 60);
console.log('start', p, 'g', grounded);
const up = walk('KeyW', 600, 30);
console.log('UP first frames');
for (const t of up.slice(0, 10)) console.log(t);
console.log('UP tail', up.slice(-3));
const side = walk('KeyD', 90, 10);
console.log('SIDE D from', side[0], 'to', side[side.length - 1]);
const fwd = walk('KeyW', 120, 30);
console.log('FWD', fwd.slice(-3));
const dn = walk('KeyS', 120, 10);
console.log('DOWN first 30 frames');
for (const t of dn.slice(0, 30)) console.log(t);
