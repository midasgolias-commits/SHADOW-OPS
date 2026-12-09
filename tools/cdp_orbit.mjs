/**
 * Teste da CÂMERA ORBITAL na Favela: gira em volta, zoom, colisão e volta ao ombro.
 * Uso: node tools/cdp_orbit.mjs
 * Saída: renders/favela/orbit/*.png + report.json
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9226);
const URL = process.env.FAVELA_URL || ('http://127.0.0.1:8000/?g=' + Date.now());
const OUT = path.resolve(process.env.ORBIT_OUT || 'renders/favela/orbit_I');
mkdirSync(OUT, { recursive: true });

const userDir = path.join(tmpdir(), 'opencode', 'chrome-orbit');
const chrome = spawn(CHROME, [
  '--headless=new', `--remote-debugging-port=${PORT}`, '--window-size=1600,900', '--hide-scrollbars',
  '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-gpu-sandbox',
  '--no-first-run', '--no-default-browser-check', `--user-data-dir=${userDir}`, 'about:blank',
], { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function waitFor(fn, timeout = 30000, step = 250) {
  const t0 = Date.now(); let last;
  while (Date.now() - t0 < timeout) {
    try { last = await fn(); if (last) return last; } catch (e) { last = e; }
    await sleep(step);
  }
  throw new Error('timeout; último=' + String(last));
}

let page;
try {
  page = await waitFor(async () => {
    const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
    return (await r.json()).find(t => t.type === 'page');
  }, 20000);
} catch (e) { chrome.kill(); throw e; }

const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let seq = 0; const pending = new Map(); const events = [];
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) {
    const p = pending.get(m.id); pending.delete(m.id);
    m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result);
  } else if (m.method) events.push(m);
};
const send = (method, params = {}) => new Promise((res, rej) => {
  const id = ++seq; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params }));
});
async function js(expression, timeout = 60000) {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, timeout });
  if (r.exceptionDetails) throw new Error('JS: ' + (r.exceptionDetails.text || '') + ' ' + (r.exceptionDetails.exception?.description || ''));
  return r.result?.value;
}
async function shot(name) {
  const r = await send('Page.captureScreenshot', { format: 'png', fromSurface: true });
  writeFileSync(path.join(OUT, name + '.png'), Buffer.from(r.data, 'base64'));
  return path.join(OUT, name + '.png');
}

await send('Page.enable'); await send('Runtime.enable'); await send('Log.enable'); await send('Network.enable');
await send('Emulation.setFocusEmulationEnabled', { enabled: true });
await send('Emulation.setDeviceMetricsOverride', { width: 1600, height: 900, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url: URL });

await waitFor(() => js('document.readyState').then(v => v === 'complete'), 60000);
await waitFor(() => js(`!!document.querySelector('#fmPlay') && !document.querySelector('#menu').classList.contains('hidden')`), 300000);
await js(`document.querySelector('[data-pick="competitive"]').click(); true`);
await waitFor(() => js(`!!document.querySelector('[data-map="favela"]')`), 10000);
await js(`document.querySelector('[data-map="favela"]').click(); true`);
await sleep(400);
await js(`document.querySelector('#fmPlay').click(); true`);
await waitFor(() => js(`!document.querySelector('#teamPick').classList.contains('hidden')`), 15000);
await js(`document.querySelector('#teamPick [data-team="att"]').click(); true`);
await waitFor(() => js(`!!window.__game && window.__game.running && window.__game.mapData?.name === 'FAVELA'`), 240000, 500);
await sleep(3000);
await js(`(() => { const g = window.__game; g.pause = () => {}; g.paused = false;
  g.audio?.setVolume?.(0); if (g.settings) { g.settings.volume = 0; g.settings.volArmas = 0; g.settings.volAmbiente = 0; g.settings.volMusica = 0; }
  document.getElementById('pause')?.classList.add('hidden');
  document.getElementById('hud')?.classList.remove('hidden'); return true; })()`);
await sleep(1200);

const setup = await js(`(() => { const g = window.__game, p = g.player;
  const sp = g.mapData.spawns.attackers?.[0] || { x: p.pos.x, z: p.pos.z };
  p.pos.set(sp.x, sp.y || p.pos.y, sp.z); p.vel.set(0, 0, 0); p.health = 100;
  const o = p.pos.clone(); o.y += 1.5;
  let best = { yaw: sp.yaw ?? p.yaw, d: -1 };
  for (let i = 0; i < 16; i++) { const yaw = i * Math.PI / 8;
    const d = g.world.raycast(o, g.camera.position.clone().set(-Math.sin(yaw), 0, -Math.cos(yaw)), 40);
    const dist = d ? d.dist : 40; if (dist > best.d) best = { yaw, d: dist }; }
  p.yaw = best.yaw; p.pitch = 0;
  p.toggleOrbit();
  p.orbitYaw = p.yaw + Math.PI; p.orbitPitch = 0.06; p.orbitDist = 3.4;
  return { orbit: p.orbit, yaw: +p.yaw.toFixed(2), aberto: +best.d.toFixed(1), oriYaw: +p.orbitYaw.toFixed(2) };
})()`);
console.log('SETUP ' + JSON.stringify(setup));
await sleep(700);
const front = await js(`(() => { const g = window.__game, p = g.player, c = g.camera;
  return { orbit: p.orbit, dist: +c.position.distanceTo(p.pos).toFixed(2), camY: +c.position.y.toFixed(2), feetY: +p.pos.y.toFixed(2),
    avatarYaw: +g.avatar.rotation.y.toFixed(2), playerYaw: +p.yaw.toFixed(2), rotX: +c.rotation.x.toFixed(2), rotY: +c.rotation.y.toFixed(2) }; })()`);
console.log('FRONT ' + JSON.stringify(front));
console.log('SHOT ' + await shot('1_frontal'));

// por cima, olhando para baixo
await js(`(() => { const p = window.__game.player; p.orbitPitch = -0.72; p.orbitDist = 4.2; return true; })()`);
await sleep(600);
console.log('SHOT ' + await shot('2_acima'));

// bem perto e bem longe (limites de distância)
await js(`(() => { const p = window.__game.player; p.orbitPitch = 0.02; p.orbitDist = 1.35; return true; })()`);
await sleep(1300);   // a distância é amortecida: 0,5 s a 10 FPS ainda parava em ~1,8 m
console.log('SHOT ' + await shot('3_perto'));
const near = await js(`(() => { const g = window.__game, c = g.camera; return { dist: +c.position.distanceTo(g.player.pos).toFixed(2) }; })()`);
console.log('NEAR ' + JSON.stringify(near));
await js(`(() => { const p = window.__game.player; p.orbitDist = 6; return true; })()`);
await sleep(1300);
console.log('SHOT ' + await shot('4_longe'));
const far = await js(`(() => { const g = window.__game, c = g.camera; return { dist: +c.position.distanceTo(g.player.pos).toFixed(2) }; })()`);
console.log('FAR ' + JSON.stringify(far));

// colisão: procura uma parede perto, encosta o jogador a 1,2 m dela e aponta a câmera para dentro
const col = await js(`(() => { const g = window.__game, p = g.player;
  const o = p.pos.clone(); o.y += 1.25; const walls = [];
  for (let i = 0; i < 32; i++) { const a = i * Math.PI / 16, dx = Math.sin(a), dz = Math.cos(a);
    const h = g.world.raycast(o, { x: dx, y: 0, z: dz }, 7);
    if (h && h.dist > .5) walls.push({ dx, dz, dist: h.dist }); }
  walls.sort((a, b) => a.dist - b.dist);
  let wall = null, pt = null;
  for (const c of walls) {   // escolhe uma parede cujo ponto a 1,2 m esteja livre (fora de outra construção)
    const m = c.dist - 1.2, x = p.pos.x + c.dx * m, z = p.pos.z + c.dz * m;
    const fy = g.world.raycast({ x, y: p.pos.y + 2.5, z }, { x: 0, y: -1, z: 0 }, 6);
    if (!fy) continue;
    if (g.world.anyHit(x, fy.point.y + .05, z, .4, 1.75)) continue;
    wall = c; pt = { x, y: fy.point.y, z }; break;
  }
  if (!wall) return { erro: 'sem parede livre perto', paredes: walls.length };
  p.pos.set(pt.x, pt.y, pt.z); p.vel.set(0, 0, 0);
  // enquadramento da prova: de frente para a parede o avatar tapava o quadro;
  // 1,0 rad de lado mantém a parede no canto e a colisão ainda encolhe a câmera.
  p.orbitYaw = Math.atan2(wall.dx, wall.dz) + 1.0; p.orbitPitch = .06; p.orbitDist = 3.5;
  p.applyLook(0);
  return { parede: +wall.dist.toFixed(2), movido: +(wall.dist - 1.2).toFixed(2), orbitYaw: +p.orbitYaw.toFixed(2),
    distParede: 1.2, camDist: +p.camDist.toFixed(2), orbit: p.orbit }; })()`);
console.log('COL ' + JSON.stringify(col));
await sleep(600);
const colNow = await js(`(() => { const g = window.__game, p = g.player, c = g.camera;
  return { orbit: p.orbit, camDist: +p.camDist.toFixed(2), dist: +c.position.distanceTo(p.pos).toFixed(2),
    orbitDist: p.orbitDist, camY: +c.position.y.toFixed(2), feetY: +p.pos.y.toFixed(2) }; })()`);
console.log('COL_NOW ' + JSON.stringify(colNow));
console.log('SHOT ' + await shot('5_colisao'));

// volta ao ombro: sincroniza a mira e confere que a câmera ficou atrás
const exit = await js(`(() => { const g = window.__game, p = g.player; const oy = p.orbitYaw, op = p.orbitPitch;
  p.orbitPitch = 0.1; p.orbitYaw = p.yaw + Math.PI; p.exitOrbit(true);
  return { orbit: p.orbit, yaw: +p.yaw.toFixed(2), pitch: +p.pitch.toFixed(2), oriYaw: +p.orbitYaw.toFixed(2) }; })()`);
console.log('EXIT ' + JSON.stringify(exit));
await sleep(900);
const back = await js(`(() => { const g = window.__game, p = g.player, c = g.camera;
  return { orbit: p.orbit, camDist: +p.camDist.toFixed(2), camY: +c.position.y.toFixed(2), playerYaw: +p.yaw.toFixed(2) }; })()`);
console.log('BACK ' + JSON.stringify(back));
console.log('SHOT ' + await shot('6_ombro'));

// H-25: a órbita não pode ser só rifle. Pistola, faca e granada na mão,
// no mesmo enquadramento de 3/4, com a câmera a 3,4 m.
async function orbitWeapon(id, name, equip = '') {
  await js(`(() => { const g = window.__game, p = g.player;
    if (${JSON.stringify(equip)} === 'nade') { g.nades.equip(); }
    else { g.weapons.switchTo(${JSON.stringify(id)}); }
    if (!p.orbit) p.toggleOrbit();
    p.orbitYaw = p.yaw + Math.PI; p.orbitPitch = .06; p.orbitDist = 3.4;
    p.applyLook(); g.renderer.render(g.scene, g.camera);
    return true; })()`);
  await waitFor(() => js(`(() => { const g = window.__game;
    return ${JSON.stringify(equip)} === 'nade' ? g.nades.equipped
      : (g.weapons.cur === ${JSON.stringify(id)} && g.weapons.state === 'ready'); })()`), 30000, 500);
  await sleep(500);
  const st = await js(`(() => { const g = window.__game, p = g.player;
    g.renderer.render(g.scene, g.camera);
    return { weapon: g.weapons.cur, nade: !!g.nades.equipped, orbit: p.orbit,
      dist: +g.camera.position.distanceTo(p.pos).toFixed(2) }; })()`);
  console.log('ORBIT_WEAPON ' + name + ' ' + JSON.stringify(st));
  console.log('SHOT ' + await shot(name));
  return st;
}
const op = await orbitWeapon('pistol', '8_pistola');
const ok = await orbitWeapon('knife', '9_faca');
const og = await orbitWeapon('', '10_granada', 'nade');
await js(`(() => { const g = window.__game; g.nades.equip(false); g.weapons.switchTo('rifle'); return true; })()`);

// entra na 1ª pessoa e liga o orbital: tem que voltar para a 3ª (avatar visível, sem viewmodel).
// Antes o teste ligava o orbital já estando nele (os testes de arma deixam p.orbit=true),
// então toggleOrbit() SAÍA da órbita e o FP_OUT media o estado errado.
await js(`(() => { const g = window.__game, p = g.player;
  p.exitOrbit(false);
  g.setSetting('firstPerson', true);
  g._updateAvatar?.(0); g.renderer.render(g.scene, g.camera);
  return { fp: p.firstPerson, setting: g.settings.firstPerson, orbit: p.orbit, avatar: g.avatar.visible }; })()`);
const fpIn = await js(`(() => { const g = window.__game, p = g.player;
  return { fp: p.firstPerson, setting: g.settings.firstPerson, orbit: p.orbit, avatar: g.avatar.visible,
    showVM: !!g.showVM }; })()`);
console.log('FP_IN ' + JSON.stringify(fpIn));
await sleep(700);
await js(`(() => { const g = window.__game; g.player.toggleOrbit(); g._updateAvatar?.(0); g.renderer.render(g.scene, g.camera); return true; })()`);
await sleep(900);
const fpOut = await js(`(() => { const g = window.__game, p = g.player;
  g._updateAvatar?.(0); g.renderer.render(g.scene, g.camera);
  return { orbit: p.orbit, fp: p.firstPerson, setting: g.settings.firstPerson, avatar: g.avatar.visible,
    showVM: !!g.showVM, camY: +g.camera.position.y.toFixed(2), feetY: +p.pos.y.toFixed(2) }; })()`);
console.log('FP_OUT ' + JSON.stringify(fpOut));
console.log('SHOT ' + await shot('7_orbital_da_1a'));
await js(`(() => { window.__game.player.exitOrbit(false); return true; })()`);
await sleep(400);

// O (toggle): sair do orbital tem que sincronizar a mira com a direção da câmera orbital
const oToggle = await js(`(() => { const g = window.__game, p = g.player;
  p.toggleOrbit(); p.orbitYaw = 1.234; p.orbitPitch = -.2; p.toggleOrbit();
  return { orbit: p.orbit, yaw: +p.yaw.toFixed(3), pitch: +p.pitch.toFixed(3) }; })()`);
console.log('O_TOGGLE ' + JSON.stringify(oToggle));

const errors = events.filter(e => e.method === 'Runtime.exceptionThrown'
  || (e.method === 'Log.entryAdded' && e.params.entry.level === 'error'))
  .map(e => e.method === 'Runtime.exceptionThrown' ? (e.params.exceptionDetails?.exception?.description || e.params.exceptionDetails?.text) : e.params.entry.text);
const failed = events.filter(e => e.method === 'Network.responseReceived' && e.params.response.status >= 400)
  .map(e => ({ status: e.params.response.status, url: e.params.response.url }));
writeFileSync(path.join(OUT, 'report.json'), JSON.stringify({ setup, front, near, far, col, colNow, exit, back, weapons: { pistol: op, knife: ok, grenade: og }, fpIn, fpOut, errors, failed }, null, 2));
console.log('CONSOLE_ERRORS ' + JSON.stringify(errors));
console.log('FAILED_REQUESTS ' + JSON.stringify(failed));
ws.close(); chrome.kill();
