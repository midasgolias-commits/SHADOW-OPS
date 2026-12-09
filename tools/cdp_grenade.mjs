/**
 * Teste da GRANADA na Favela: equipar, prévia, arremesso, voo, explosão e dano em bot.
 * Uso (com o servidor em http://127.0.0.1:8000):
 *   node tools/cdp_grenade.mjs
 * Saída: renders/favela/grenade/*.png + report.json
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PORT = Number(process.env.CDP_PORT || 9225);
const URL = process.env.FAVELA_URL || ('http://127.0.0.1:8000/?g=' + Date.now());
const OUT = path.resolve(process.env.GRENADE_OUT || 'renders/favela/grenade_I');
mkdirSync(OUT, { recursive: true });

const userDir = path.join(tmpdir(), 'opencode', 'chrome-nade');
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
await sleep(3500);
await js(`(() => { const g = window.__game; g.pause = () => {}; g.paused = false;   // headless não tem pointer lock; impede re-pausar
  g.audio?.setVolume?.(0); if (g.settings) { g.settings.volume = 0; g.settings.volArmas = 0; g.settings.volAmbiente = 0; g.settings.volMusica = 0; }
  document.getElementById('pause')?.classList.add('hidden');
  document.getElementById('hud')?.classList.remove('hidden'); return true; })()`);
await sleep(1500);

const setup = await js(`(() => {
  const g = window.__game, n = g.nades;
  if (!n) return { erro: 'sem GrenadeSystem' };
  // instrumenta o áudio para contar os sons
  window.__snd = [];
  if (g.audio && !g.audio.__probe) { const orig = g.audio.play.bind(g.audio); g.audio.play = (nm, ...a) => { window.__snd.push(nm); return orig(nm, ...a); }; g.audio.__probe = 1; }
  // posição segura no spawn de ataque, olhando em frente e levemente para baixo
  const sp = g.mapData.spawns.attackers?.[0] || { x: g.player.pos.x, z: g.player.pos.z };
  g.player.pos.set(sp.x, sp.y || g.player.pos.y, sp.z);
  g.player.vel.set(0, 0, 0); g.player.health = 100;
  // escolhe a direção mais aberta (até 40 m) para o arremesso não bater na parede do spawn
  const o = g.player.pos.clone(); o.y += 1.5;
  let best = { yaw: sp.yaw ?? g.player.yaw, d: -1 };
  for (let i = 0; i < 16; i++) {
    const yaw = i * Math.PI / 8, d = g.world.raycast(o, g.camera.position.clone().set(-Math.sin(yaw), 0, -Math.cos(yaw)), 40);
    const dist = d ? d.dist : 40;
    if (dist > best.d) best = { yaw, d: dist };
  }
  g.player.yaw = best.yaw; g.player.pitch = -0.12;
  return { ok: 1, grenade: !!g.assets.grenade, count: n.left, pos: { x: +g.player.pos.x.toFixed(1), y: +g.player.pos.y.toFixed(1), z: +g.player.pos.z.toFixed(1) },
    audio: !!g.audio, bots: g.bots?.bots.filter(b => b.alive).length, aim: { yaw: +best.yaw.toFixed(2), aberto: +best.d.toFixed(1) }, time: +g.time.toFixed(2) };
})()`);
console.log('SETUP ' + JSON.stringify(setup));
await sleep(600);

// 1) equipa e "cozinha" para ver a prévia do arco
const aim = await js(`(() => { const g = window.__game, n = g.nades;
  n.equip(); n.cooking = true; return { equipped: n.equipped, count: n.left }; })()`);
await sleep(700);
console.log('AIM ' + JSON.stringify(aim));
console.log('SHOT ' + await shot('1_aim'));

// 2) arremessa e acompanha o voo
const thrown = await js(`(() => { const g = window.__game, n = g.nades;
  n.cooking = false; n.throw(); return { live: n.live.length, count: n.left, equipped: n.equipped, throwT: +n.throwT.toFixed(2) }; })()`);
console.log('THROW ' + JSON.stringify(thrown));
// voo: `l.t` é o fusível RESTANTE (começa em 2,5 s), não o tempo decorrido.
// O arremesso é quase horizontal: a granada desce rápido e encosta no asfalto
// em ~0,55 s. O setInterval do CDP perde quadros (o jogo andou 0,5 s entre
// ticks) e pausava no chão. Aqui envolvemos `nades.update`: pausa no primeiro
// quadro em que restam <=2,32 s (~0,18 s de voo, y≈1,5 m) e devolve o método.
await js(`(() => { const g = window.__game, n = g.nades;
  const orig = n.update;
  n.update = function (dt) {
    orig.call(this, dt);
    const l = this.live[0];
    if (l && l.t <= 2.32) { g.paused = true; n.update = orig; }
  };
  return true; })()`);
await waitFor(() => js(`(() => { const g = window.__game, l = g.nades.live[0];
  return !!(g.paused && l && l.t <= 2.4); })()`), 90000, 200);
const air = await js(`(() => { const g = window.__game, n = g.nades;
  const l = n.live[0]; g.renderer.render(g.scene, g.camera);
  return { live: n.live.length, t: l ? +l.t.toFixed(2) : null, p: l ? [+l.s.p.x.toFixed(2), +l.s.p.y.toFixed(2), +l.s.p.z.toFixed(2)] : null,
    vy: l ? +l.s.v.y.toFixed(2) : null, fx: n.fx.length, equipped: n.equipped, throwT: +n.throwT.toFixed(2), time: +g.time.toFixed(2), paused: g.paused, snd: window.__snd.slice() }; })()`);
console.log('AIR ' + JSON.stringify(air));
// still de contexto (jogo normal): a granada é pequena a 6 m, mas mostra a rua
console.log('SHOT ' + await shot('2b_air_gameplay'));

// 2) still principal do voo: mesma granada, mesma física e mesmo instante,
// com a câmera a 2,2 m (modelo de 16 cm, rastro e rotação legíveis). A J-07
// pedia a câmera mais perto ou a granada maior; aqui as duas coisas.
const airClose = await js(`(() => { const g = window.__game, n = g.nades, l = n.live[0];
  if (!l) return { erro: 'sem granada' };
  g.paused = true;
  const p = l.s.p, c0 = g.camera.position.clone(), d = c0.clone().sub(p), dist = d.length();
  if (dist > 1e-3) d.multiplyScalar(1 / dist);
  window.__airCam = { pos: c0.clone(), quat: g.camera.quaternion.clone(), fov: g.camera.fov };
  const cam = p.clone().addScaledVector(d, Math.min(2.4, Math.max(1.6, dist)));
  cam.y += .35;
  g.camera.position.copy(cam); g.camera.fov = 36; g.camera.updateProjectionMatrix();
  g.camera.lookAt(p); g.camera.updateMatrixWorld(true);
  g.renderer.render(g.scene, g.camera);
  return { t: +l.t.toFixed(2), p: [+p.x.toFixed(2), +p.y.toFixed(2), +p.z.toFixed(2)],
    v: [+l.s.v.x.toFixed(2), +l.s.v.y.toFixed(2), +l.s.v.z.toFixed(2)],
    scale: l.o.scale.x, visible: l.o.visible, distCam: +cam.distanceTo(p).toFixed(2),
    trail: n.fx.length }; })()`);
console.log('AIR_CLOSE ' + JSON.stringify(airClose));
console.log('SHOT ' + await shot('2_air'));
await js(`(() => { const g = window.__game, c = window.__airCam;
  if (c) { g.camera.position.copy(c.pos); g.camera.quaternion.copy(c.quat); g.camera.fov = c.fov; g.camera.updateProjectionMatrix(); g.camera.updateMatrixWorld(true); }
  g.paused = false; return true; })()`);

// 3) espera explodir (o array esvazia no mesmo quadro da explosão)
await waitFor(() => js('window.__game.nades.live.length === 0'), 120000, 300);
const boom = await js(`(() => { const g = window.__game, n = g.nades;
  return { live: n.live.length, fx: n.fx.length, shake: +n.shakeA.toFixed(2), time: +g.time.toFixed(2), paused: g.paused, snd: window.__snd.slice() }; })()`);
console.log('BOOM ' + JSON.stringify(boom));
console.log('SHOT ' + await shot('3_boom'));
await sleep(1500);
console.log('SHOT ' + await shot('4_after'));

// 4) dano em INIMIGO: granada aos pés do inimigo vivo mais próximo, fusível curto
const dmg = await js(`(() => { const g = window.__game, n = g.nades;
  const bs = (g.bots?.bots || []).filter(b => b.alive && g.bots.isEnemy(g.bots.me, b));
  if (!bs.length) return { erro: 'sem inimigo vivo' };
  const me = g.player.pos; bs.sort((a, b) => a.pos.distanceTo(me) - b.pos.distanceTo(me));
  const b = bs[0], before = { hp: b.hp, alive: b.alive, skin: b.skin, name: b.name };
  n.spawn(b.pos.clone().setY(b.pos.y + .05), b.pos.clone().set(0, 0, 0), 0.25, true);
  return { alvo: before, dist: +b.pos.distanceTo(me).toFixed(1) }; })()`);
console.log('DMG_SETUP ' + JSON.stringify(dmg));
await waitFor(() => js('window.__game.nades.live.length === 0'), 60000, 250);
const dmgAfter = await js(`(() => { const g = window.__game, n = g.nades;
  const bs = (g.bots?.bots || []).filter(b => b.alive);
  const dead = (g.bots?.bots || []).filter(b => !b.alive).map(b => ({ skin: b.skin, name: b.name }));
  return { blast: n.lastBlast, fx: n.fx.length, vivos: bs.map(b => ({ skin: b.skin, hp: Math.round(b.hp) })), mortos: dead, playerHealth: g.player.health, snd: window.__snd.slice() }; })()`);
console.log('DMG_AFTER ' + JSON.stringify(dmgAfter));
console.log('SHOT ' + await shot('5_damage'));

// 4b) área: 5 inimigos enfileirados na praça, granada no meio. A J-07 viu só
// 2 atingidos porque os defensores estavam espalhados (4,5 m a 49 m); aqui o
// mesmo código de dano em área é provado com 5 alvos de uma vez.
const areaSetup = await js(`(() => { const g = window.__game, n = g.nades;
  const bs = (g.bots?.bots || []).filter(b => g.bots.isEnemy(g.bots.me, b));
  while (bs.length < 5 && (g.bots?.bots || []).length) {   // revive se algum morreu no teste 4
    const b = g.bots.bots.find(x => !bs.includes(x));
    if (!b) break;
    b.alive = true; b.hp = 100; b.deadT = 0; b.vel.set(0, 0, 0);
    b.body?.group && (b.body.group.visible = true);
    bs.push(b);
  }
  const cx = -3, cz = -19, y = 8.94;
  const before = [];
  bs.slice(0, 5).forEach((b, i) => {
    const x = cx + (i - 2) * 2;
    b.pos.set(x, y, cz); b.vel.set(0, 0, 0); b.hp = 100; b.alive = true; b.deadT = 0;
    b.body?.group && (b.body.group.position.copy(b.pos), b.body.group.visible = true);
    before.push({ name: b.name, skin: b.skin, x, hp: b.hp });
  });
  n.spawn(new (g.player.pos.constructor)(cx, y + .05, cz), new (g.player.pos.constructor)(0, 0, 0), 0.2, true);
  return { center: [cx, y, cz], before }; })()`);
console.log('AREA_SETUP ' + JSON.stringify(areaSetup));
await waitFor(() => js('window.__game.nades.live.length === 0'), 60000, 250);
const areaAfter = await js(`(() => { const g = window.__game, n = g.nades;
  const bs = (g.bots?.bots || []).filter(b => g.bots.isEnemy(g.bots.me, b));
  return { blast: n.lastBlast, bots: bs.map(b => ({ name: b.name, skin: b.skin, hp: Math.round(b.hp), alive: b.alive })), snd: window.__snd.slice(-6) }; })()`);
console.log('AREA_AFTER ' + JSON.stringify(areaAfter));
const areaShot = await js(`(() => { const g = window.__game, n = g.nades;
  g.paused = true;
  const c = n.lastBlast?.at || new (g.player.pos.constructor)(-3, 8.94, -19);
  const cam = c.clone(); cam.x -= 4.5; cam.y += 4.2; cam.z += 5.5;
  g.camera.position.copy(cam); g.camera.fov = 42; g.camera.updateProjectionMatrix();
  g.camera.lookAt(c); g.camera.updateMatrixWorld(true);
  g.renderer.render(g.scene, g.camera);
  return { cam: cam.toArray().map(v => +v.toFixed(1)), fx: n.fx.length,
    hits: n.lastBlast?.hits?.length || 0 }; })()`);
console.log('AREA_SHOT ' + JSON.stringify(areaShot));
console.log('SHOT ' + await shot('5b_area_5'));
await js(`(() => { const g = window.__game, n = g.nades;
  for (let i = 0; i < 22; i++) n._updateFx(.06);
  g.renderer.render(g.scene, g.camera); return true; })()`);
console.log('SHOT ' + await shot('5c_area_after'));
await js(`window.__game.paused = false; true`);

// 5) explosão perto da câmera (5 m): congela o jogo e envelhece os FX à mão.
// O headless desenha ~1 quadro a cada 2 s, então os sprites de 0,4–0,8 s morriam
// antes do still. Aqui o mesmo _spawnFx do jogo é desenhado em 4 idades fixas.
const close = await js(`(() => { const g = window.__game, n = g.nades;
  g.paused = true;
  const fwd = g.camera.getWorldDirection(g.camera.position.clone());
  const p = g.player.pos.clone(); p.y += 1.2; p.addScaledVector(fwd, 5);
  const hit = g.world.raycast({ x: p.x, y: p.y + 4, z: p.z }, { x: 0, y: -1, z: 0 }, 12);
  if (hit) p.y = hit.point.y + .06;
  n._explode({ s: { p }, mine: false });
  n._updateFx(.03);
  g.renderer.render(g.scene, g.camera);
  return { p: [+p.x.toFixed(1), +p.y.toFixed(1), +p.z.toFixed(1)], fx: n.fx.length,
    shake: +n.shakeA.toFixed(2), cam: [+g.camera.position.x.toFixed(1), +g.camera.position.y.toFixed(1), +g.camera.position.z.toFixed(1)] }; })()`);
console.log('CLOSE ' + JSON.stringify(close));
console.log('SHOT ' + await shot('6_close_boom'));
async function ageFx(dt, name) {
  const st = await js(`(() => { const g = window.__game, n = g.nades;
    n._updateFx(${dt}); g.renderer.render(g.scene, g.camera);
    const fire = n.fx.filter(f => f.o.material?.map && f.o.material?.blending === 2).length;
    const smoke = n.fx.filter(f => f.o.material?.blending === 1).length;
    return { fx: n.fx.length, fire, smoke, shake: +n.shakeA.toFixed(2) }; })()`);
  console.log(name.toUpperCase() + ' ' + JSON.stringify(st));
  console.log('SHOT ' + await shot(name));
  return st;
}
const fx04 = await ageFx(.35, '7_close_fire');
const fx13 = await ageFx(.85, '8_close_smoke');
const fx27 = await ageFx(1.35, '9_close_smoke_late');
// 6) a marca queimada só aparece quando a fumaça baixa. Avança 6 s de FX
// (a fumaça inteira morre; o scorch de 20 s fica) e olha o chão de cima.
const [cx, cy, cz] = close.p;
const scorch = await js(`(() => { const g = window.__game, n = g.nades;
  n._updateFx(6.0);
  const p = g.player.pos.clone().set(${cx}, ${cy}, ${cz});
  const cam = p.clone(); cam.y += 6.2; cam.z += 7.5;
  g.camera.position.copy(cam); g.camera.fov = 44; g.camera.updateProjectionMatrix();
  g.camera.lookAt(p); g.camera.updateMatrixWorld(true);
  g.renderer.render(g.scene, g.camera);
  return { p: [+p.x.toFixed(1), +p.y.toFixed(1), +p.z.toFixed(1)],
    cam: [+cam.x.toFixed(1), +cam.y.toFixed(1), +cam.z.toFixed(1)],
    fx: n.fx.length, smoke: n.fx.filter(f => f.o.material?.blending === 1).length }; })()`);
console.log('SCORCH ' + JSON.stringify(scorch));
console.log('SHOT ' + await shot('10_scorch'));
await js(`window.__game.paused = false; true`);

const errors = events.filter(e => e.method === 'Runtime.exceptionThrown'
  || (e.method === 'Log.entryAdded' && e.params.entry.level === 'error'))
  .map(e => e.method === 'Runtime.exceptionThrown' ? (e.params.exceptionDetails?.exception?.description || e.params.exceptionDetails?.text) : e.params.entry.text);
const failed = events.filter(e => e.method === 'Network.responseReceived' && e.params.response.status >= 400)
  .map(e => ({ status: e.params.response.status, url: e.params.response.url }));
const report = { setup, aim, thrown, air, airClose, boom, dmg, dmgAfter, areaSetup, areaAfter, areaShot, close, fx04, fx13, fx27, scorch, errors, failed };
writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 2));
console.log('CONSOLE_ERRORS ' + JSON.stringify(errors));
console.log('FAILED_REQUESTS ' + JSON.stringify(failed));
ws.close(); chrome.kill();
