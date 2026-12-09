// Inspeciona canais de uma animação dentro de um GLB (nomes dos nós + valores).
// Uso: node tools/inspect_glb_anim.mjs <arquivo.glb> <animacao> [filtroRegex]
import fs from 'node:fs';

const file = process.argv[2], animName = process.argv[3] || 'throw', filter = new RegExp(process.argv[4] || 'Arm|Hand|Spine');
const data = fs.readFileSync(file);
const jsonLen = data.readUInt32LE(12);
const js = JSON.parse(data.subarray(20, 20 + jsonLen).toString('utf8'));
const binStart = 20 + jsonLen + 8;
const bin = data.subarray(binStart);
const anim = (js.animations || []).find(a => a.name === animName);
if (!anim) { console.log('sem anim', animName, (js.animations || []).map(a => a.name)); process.exit(1); }
console.log('anim', anim.name, 'channels', anim.channels.length);

const comp = { 5120: [Int8Array, 1], 5121: [Uint8Array, 1], 5122: [Int16Array, 2], 5123: [Uint16Array, 2], 5125: [Uint32Array, 4], 5126: [Float32Array, 4] };
const ncomp = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
function read(accIdx) {
  const a = js.accessors[accIdx], bv = js.bufferViews[a.bufferView];
  const [Ctor, sz] = comp[a.componentType], n = ncomp[a.type];
  const off = (bv.byteOffset || 0) + (a.byteOffset || 0);
  const out = [];
  const arr = new Ctor(bin.buffer, bin.byteOffset + off, a.count * n);
  for (let i = 0; i < a.count; i++) out.push(Array.from(arr.slice(i * n, i * n + n)));
  return out;
}

for (const ch of anim.channels) {
  const node = js.nodes[ch.target.node];
  if (!filter.test(node.name)) continue;
  const s = anim.samplers[ch.sampler];
  const times = read(s.input).map(v => +v[0].toFixed(3));
  const vals = read(s.output);
  const pick = [0, Math.floor(times.length * .3), Math.floor(times.length * .45), Math.floor(times.length * .65), times.length - 1];
  console.log('\nNODE', node.name, ch.target.path, 'keys', times.length, 't', times[0], '->', times[times.length - 1]);
  for (const i of [...new Set(pick)]) console.log('  t', times[i], vals[i].map(v => +v.toFixed(3)));
}
