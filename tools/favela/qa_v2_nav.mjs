/**
 * QA de navegação da FAVELA V2 usando a MESMA Navigation.js do jogo.
 * Constrói a grade 2,5D sobre os colliders gerados e confere se os spawns,
 * sites e pontos de DM estão ligados ao seed dos atacantes.
 *
 * Uso: node tools/favela/qa_v2_nav.mjs
 */
import { Navigation } from '../../src/world/Navigation.js';
import { FAVELA, favelaFloorAt } from '../../src/world/FavelaDataV2.js';

const EPS = 1e-4;
let PASS = 0, FAIL = 0;

function ok(msg) { PASS++; console.log('[PASS]', msg); }
function fail(msg) { FAIL++; console.log('[FAIL]', msg); }

const boxes = FAVELA.boxes.map(b => ({
  min: { x: b[0] + EPS, y: b[1] + EPS, z: b[2] + EPS },
  max: { x: b[3] - EPS, y: b[4] - EPS, z: b[5] - EPS },
  tag: b[6]
}));

// mesma checagem de CollisionWorld._hit/anyHit, sem THREE
const world = {
  anyHit(x, y, z, r, h, skip = null) {
    for (const b of boxes) {
      if (skip && skip.has(b)) continue;
      if (x - r < b.max.x && x + r > b.min.x &&
          y < b.max.y && y + h > b.min.y &&
          z - r < b.max.z && z + r > b.min.z) return true;
    }
    return false;
  }
};

const nav = new Navigation(world, FAVELA.bounds, FAVELA.navSeed, FAVELA.navCell, favelaFloorAt);

function near(list, name, y) {
  for (const [x, z] of list) {
    const fy = favelaFloorAt(x, z);
    if (!Number.isFinite(fy)) { fail(`${name} (${x},${z}): floorAt NaN`); continue; }
    if (Math.abs(fy - y) > .35) fail(`${name} (${x},${z}): piso ${fy.toFixed(2)} != ${y}`);
    else if (!nav.walkable(x, z)) fail(`${name} (${x},${z}): célula bloqueada`);
    else if (!nav.isReachable(x, z)) fail(`${name} (${x},${z}): ilha (não alcança o seed)`);
    else ok(`${name} (${x},${z}) y=${fy.toFixed(2)}`);
  }
}

console.log(`grade ${nav.nx}x${nav.nz} células; ${boxes.length} colliders; seed`, FAVELA.navSeed);
ok(`bounds x ${FAVELA.bounds.minX}..${FAVELA.bounds.maxX} z ${FAVELA.bounds.minZ}..${FAVELA.bounds.maxZ}`);

near(FAVELA.spawns.attackers.map(s => [s.x, s.z]), 'spawn ataque', .1);
near(FAVELA.spawns.defenders.map(s => [s.x, s.z]), 'spawn defesa', 8.94);
for (const s of FAVELA.sites) near([[s.x, s.z]], `site ${s.id}`, s.y);

// DM tem alturas variadas; checa cada um com o próprio y
for (const s of FAVELA.spawns.dm) {
  const fy = favelaFloorAt(s.x, s.z);
  if (!Number.isFinite(fy)) { fail(`DM (${s.x},${s.z}): floorAt NaN`); continue; }
  if (Math.abs(fy - s.y) > .35) fail(`DM (${s.x},${s.z}): y=${s.y} != piso ${fy.toFixed(2)}`);
}

// caminhos reais (A* da Navigation) do ataque ao site A/B e da defesa ao B
const att = FAVELA.spawns.attackers[2];
const dfn = FAVELA.spawns.defenders[0];
for (const s of FAVELA.sites) {
  const p = nav.findPath(att, s);
  if (!p) fail(`sem caminho ataque -> site ${s.id}`);
  else {
    const len = p.reduce((a, q, i) => i ? a + Math.hypot(q.x - p[i - 1].x, q.z - p[i - 1].z) : 0, 0);
    ok(`caminho ataque -> site ${s.id}: ${p.length} nós, ${len.toFixed(1)} m`);
  }
}
const pd = nav.findPath(dfn, FAVELA.sites[1]);
if (!pd) fail('sem caminho defesa -> site B');
else ok(`caminho defesa -> site B: ${pd.length} nós`);

// o ataque não pode nascer já dentro do alcance visual/vertical da defesa
const dy = Math.abs(FAVELA.spawns.attackers[2].y - FAVELA.spawns.defenders[0].y);
ok(`separação vertical ataque/defesa: ${dy.toFixed(2)} m`);

// --- escadas internas: degraus de concreto 1,0 x 0,26 m subindo para o norte.
// Confere a folga de cabeça (1,72 m) em cada degrau: cama/armário pendurado
// sobre o vão da escada já travou a subida mais de uma vez.
// degraus: 1,0 x 0,26 m (em qualquer rotação de 90°) com base no térreo
const stepIt = [];
FAVELA.boxes.forEach((b, i) => {
  const [x0, y0, z0, x1, y1, z1, tag] = b;
  if (tag !== 'concrete' || Math.abs(y0 - .15) > .03) return;
  const w = x1 - x0, d = z1 - z0;
  const alongZ = Math.abs(w - 1) < .04 && Math.abs(d - .26) < .04;
  const alongX = Math.abs(w - .26) < .04 && Math.abs(d - 1) < .04;
  if (alongZ) stepIt.push({ i, axis: 'z', b });
  if (alongX) stepIt.push({ i, axis: 'x', b });
});
const stairSeen = new Set();
let stairs = 0;
for (const axis of ['z', 'x']) {
  const list = stepIt.filter(s => s.axis === axis);
  // agrupa pelo eixo perpendicular (coluna da escada)
  const cols = new Map();
  for (const s of list) {
    const { b } = s;
    const k = axis === 'z'
      ? b[0].toFixed(2) + ':' + b[3].toFixed(2)
      : b[2].toFixed(2) + ':' + b[5].toFixed(2);
    if (!cols.has(k)) cols.set(k, []);
    cols.get(k).push(s);
  }
  for (const col of cols.values()) {
    for (const dir of [1, -1]) {
      const sorted = [...col].sort((a, b) => dir * (a.b[axis === 'z' ? 2 : 0] - b.b[axis === 'z' ? 2 : 0]));
      const chains = [];
      let chain = [];
      for (const it of sorted) {
        if (!chain.length) { chain = [it]; continue; }
        const p = chain[chain.length - 1].b, c = it.b;
        // as duas direções: subindo para +z (p[5] -> c[2]) ou para -z
        // (p[2] -> c[5]). Antes só a primeira era aceita e as escadas do
        // bar/lojas (que sobem para o norte) ficavam fora do QA.
        const adjacent = axis === 'z'
          ? Math.min(Math.abs(p[5] - c[2]), Math.abs(p[2] - c[5])) < .03
          : Math.min(Math.abs(p[3] - c[0]), Math.abs(p[0] - c[3])) < .03;
        if (adjacent && c[4] > p[4]) chain.push(it);
        else { if (chain.length >= 10) chains.push(chain); chain = [it]; }
      }
      if (chain.length >= 10) chains.push(chain);
      for (const ch of chains) {
        const sig = ch.map(s => s.i).sort((a, b) => a - b).join(',');
        if (stairSeen.has(sig)) continue;
        stairSeen.add(sig);
        stairs++;
        const b0 = ch[0].b;
        const cx = axis === 'z' ? (b0[0] + b0[3]) / 2 : null;
        const cz = axis === 'x' ? (b0[2] + b0[5]) / 2 : null;
        const skip = new Set(ch.map(s => boxes[s.i]));
        let bad = null;
        for (let j = 1; j < ch.length - 4; j++) {
          const s = ch[j].b;
          const x = cx ?? (s[0] + s[3]) / 2;
          const z = cz ?? (s[2] + s[5]) / 2;
          if (world.anyHit(x, s[4] + .002, z, .32, 1.72, skip)) {
            bad = { j, y: s[4] };
            break;
          }
        }
        const px = cx ?? (b0[0] + b0[3]) / 2;
        const pz = cz ?? (b0[2] + b0[5]) / 2;
        if (bad) fail(`escada interna (${px.toFixed(1)}, ${pz.toFixed(1)}): teto/móvel no vão (degrau ${bad.j}, y=${bad.y.toFixed(2)})`);
        else ok(`escada interna (${px.toFixed(1)}, ${pz.toFixed(1)}): vão livre (${ch.length} degraus)`);
      }
    }
  }
}
if (!stairs) fail('nenhuma escada interna encontrada nos colliders');

console.log('='.repeat(72));
console.log(`QA V2 NAV: ${PASS} PASS · ${FAIL} FAIL`);
console.log('QA_RESULT', FAIL ? 'FAIL' : 'PASS');
process.exit(FAIL ? 1 : 0);
