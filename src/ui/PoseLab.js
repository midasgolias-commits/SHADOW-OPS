/**
 * POSE LAB — editor de pose por animação (estilo Blender, dentro do navegador).
 *
 * O que dá para fazer:
 *  - escolher qualquer um dos 42 clipes e parar em qualquer quadro;
 *  - girar qualquer osso do corpo nos eixos locais X/Y/Z (com os eixos desenhados no osso);
 *  - fechar a mão e cada dedo (0..1) das duas mãos;
 *  - posicionar/ girar a arma, a mão esquerda (IK), o punho e o giro do punho esquerdo;
 *  - salvar em assets/config/poses.json, que o jogo aplica em todas as cenas que usam o clipe.
 */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Assets } from '../core/Assets.js';
import { HeldWeapon, WEAPON_MODELS, ensureWeaponEnv, leftHandOf } from '../weapons/WeaponModels.js';
import { gripFor, sceneOf } from '../weapons/Grips.js';
import { poses, poseOf, setPoses, savePoses, applyPoseData } from '../player/Poses.js';
import { forceMixerWrite } from '../player/CharacterAnimator.js';

const $ = s => document.querySelector(s);
const DEG = Math.PI / 180, R2D = 180 / Math.PI;
const AX = [
  { k: 0, label: 'X', color: '#ff6b6b' },
  { k: 1, label: 'Y', color: '#7bd88f' },
  { k: 2, label: 'Z', color: '#6ea8ff' }
];
const short = n => String(n).replace(/^mixamorig/, '').replace(/^CC_Base_/, '');
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };

const S = {
  clips: null, clip: 'fire', t: .45, playing: false, speed: 1, loop: true,
  pose: null, bone: null, weapon: 'rifle', showGun: true, useIK: true,
  bones: [], dirty: false
};

let scene, camera, renderer, controls, mixer, obj, held, action, gizmo;
let actions = {};
let undoStack = [];
let down = null;

// ------------------------------------------------------------------ 3D

function init3D() {
  renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  $('#viewport').appendChild(renderer.domElement);
  try { ensureWeaponEnv(renderer); } catch (e) { console.warn('env das armas:', e); }

  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0c0f12);
  camera = new THREE.PerspectiveCamera(36, 1, .04, 80);
  camera.position.set(1.7, 1.5, 2.7);

  controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 1.0, 0);
  controls.enableDamping = true;
  controls.dampingFactor = .09;
  controls.minDistance = .3;
  controls.maxDistance = 10;
  controls.maxPolarAngle = Math.PI * .94;

  scene.add(new THREE.HemisphereLight(0xcfe4ff, 0x2a2f36, 1.15));
  const key = new THREE.DirectionalLight(0xfff0dd, 2.5);
  key.position.set(2.4, 3.6, 2.2); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.left = -2.5; key.shadow.camera.right = 2.5;
  key.shadow.camera.top = 3; key.shadow.camera.bottom = -.2;
  key.shadow.bias = -.0004;
  scene.add(key);
  const rim = new THREE.DirectionalLight(0x8fd8ff, 1.1); rim.position.set(-2.6, 2.4, -2.2); scene.add(rim);
  const fill = new THREE.DirectionalLight(0xffe3c4, .5); fill.position.set(-1.5, 1.2, 3); scene.add(fill);

  const ground = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({ color: 0x171c21, roughness: .95, metalness: 0 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
  const grid = new THREE.GridHelper(24, 48, 0x2c3945, 0x1c242c);
  grid.position.y = .003; grid.material.transparent = true; grid.material.opacity = .6; scene.add(grid);

  gizmo = new THREE.AxesHelper(.14);
  gizmo.visible = false;
  gizmo.material.depthTest = false;
  gizmo.material.transparent = true;
  gizmo.renderOrder = 999;
  scene.add(gizmo);

  const ro = new ResizeObserver(() => {
    const w = $('#viewport').clientWidth || 1, h = $('#viewport').clientHeight || 1;
    renderer.setSize(w, h, false);
    camera.aspect = w / h; camera.updateProjectionMatrix();
  });
  ro.observe($('#viewport'));
  resizeNow();

  renderer.domElement.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY }; });
  renderer.domElement.addEventListener('pointerup', e => {
    const d0 = down; down = null;
    if (!d0 || !obj) return;
    if ((e.clientX - d0.x) ** 2 + (e.clientY - d0.y) ** 2 > 20) return;   // arrastou = orbitou
    pickBone(e);
  });
}

function resizeNow() {
  const w = $('#viewport').clientWidth || 1, h = $('#viewport').clientHeight || 1;
  renderer.setSize(w, h, false);
  camera.aspect = w / h; camera.updateProjectionMatrix();
}

function setupCharacter(assets) {
  const inst = assets.instance('izzy');
  obj = inst.obj; S.clips = inst.clips;
  obj.traverse(n => { if (n.isSkinnedMesh) { n.castShadow = true; n.receiveShadow = true; n.frustumCulled = false; } });
  scene.add(obj);
  obj.updateMatrixWorld(true);
  let box = new THREE.Box3().setFromObject(obj);
  if (!isFinite(box.min.y) || !isFinite(box.max.y)) box = new THREE.Box3(new THREE.Vector3(-.5, 0, -.5), new THREE.Vector3(.5, 1.8, .5));
  obj.position.y = -box.min.y;
  obj.updateMatrixWorld(true);
  const height = Math.max(1.2, box.max.y - box.min.y);
  controls.target.set(0, height * .50, 0);
  camera.position.set(height * .62, height * .55, height * 2.45);
  controls.update();

  mixer = new THREE.AnimationMixer(obj);

  // arma presa à mão direita + calibração na pose de mira (mesmo caminho do jogo)
  held = new HeldWeapon(obj, assets.weapons, 'izzy', { skins: false });
  held.attachTo(scene); held.set('rifle');
  const fire = S.clips.fire;
  if (fire) {
    const a = mixer.clipAction(fire); a.reset(); a.paused = true; a.play(); a.time = fire.duration * .45;
    forceMixerWrite(mixer); mixer.update(0); obj.updateMatrixWorld(true);
    held.calibrate();
    a.stop(); mixer.uncacheAction(fire);
  }

  // lista de ossos na ordem da hierarquia
  S.bones = [];
  const walk = (n, d) => {
    let nd = d;
    if (n.isBone) { S.bones.push({ b: n, d }); nd = d + 1; }
    for (const c of n.children) walk(c, nd);
  };
  walk(obj, 0);

  window.__poseLab = {
    S, poses, poseOf, setClip, selectBone, saveAll, obj: () => obj, held: () => held, mixer: () => mixer, action: () => action,
    camera: () => camera, renderer: () => renderer, scene: () => scene, controls: () => controls,
    refresh: () => { S.pose = poseOf(S.clip); buildActive(); buildAxes(); buildFingers(); buildGun(); buildClipList(); }
  };
}

function pickBone(e) {
  const r = renderer.domElement.getBoundingClientRect();
  const p = new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  const ray = new THREE.Raycaster(); ray.setFromCamera(p, camera);
  const hits = ray.intersectObject(obj, true);
  if (!hits.length) return;
  const hit = hits[0].point, v = new THREE.Vector3();
  let best = null, bd = 1e9;
  for (const { b } of S.bones) {
    const d = b.getWorldPosition(v).distanceTo(hit);
    if (d < bd) { bd = d; best = b; }
  }
  if (best) selectBone(best.name);
}

// ------------------------------------------------------------------ dados/edição

function editPose() {
  const D = poses();
  D.chars ??= {};
  const ch = (D.chars.izzy ??= {});
  return (ch[S.clip] ??= {});
}

function pushUndo() {
  try {
    const s = JSON.stringify(poses().chars || {});
    if (undoStack[undoStack.length - 1] !== s) { undoStack.push(s); if (undoStack.length > 60) undoStack.shift(); }
  } catch {}
}

function undo() {
  const s = undoStack.pop();
  if (!s) return toast('nada para desfazer', 'warn');
  const cur = poses();
  setPoses({ version: 1, saved: cur.saved, chars: JSON.parse(s) });
  S.pose = poseOf(S.clip);
  refreshPanels();
  toast('desfeito');
}

function prune() {
  const D = poses(), ch = D.chars?.izzy; if (!ch) return;
  for (const [clip, p] of Object.entries(ch)) {
    if (!p || typeof p !== 'object') { delete ch[clip]; continue; }
    for (const k of ['bones', 'fingers']) if (p[k] && !Object.keys(p[k]).length) delete p[k];
    if (!Object.keys(p).length) delete ch[clip];
  }
}

function refreshPanels() {
  buildClipList(); buildActive(); buildAxes(); buildFingers(); buildGun(); updateStatus();
}

// ------------------------------------------------------------------ interface

function axisRow(label, value, min, max, step, onSet, color = '#cfd8e3', after = null) {
  const row = el('div', 'axisRow');
  const lab = el('span', 'axisLab');
  lab.innerHTML = `<i style="color:${color};font-style:normal">${label}</i>`;
  const r = el('input'); r.type = 'range'; r.min = min; r.max = max; r.step = step; r.value = clamp(+value || 0, min, max);
  const n = el('input'); n.type = 'number'; n.min = min; n.max = max; n.step = step; n.value = (+value || 0).toFixed(2);
  r.addEventListener('pointerdown', pushUndo);
  r.addEventListener('input', () => { n.value = (+r.value).toFixed(2); onSet(+r.value); });
  r.addEventListener('change', () => after?.());
  n.addEventListener('focus', pushUndo);
  n.addEventListener('change', () => { const v = clamp(+n.value || 0, min, max); r.value = v; n.value = v.toFixed(2); onSet(v); after?.(); });
  row.append(lab, r, n);
  return { row, set: v => { r.value = v; n.value = (+v).toFixed(2); } };
}

function setStatus(txt) { $('#status').textContent = txt; }

function toast(txt, kind = 'ok') {
  const t = $('#toast'); t.textContent = txt; t.className = 'show ' + (kind === 'ok' ? '' : kind);
  clearTimeout(toast._t); toast._t = setTimeout(() => { t.className = ''; }, 3200);
}

function updateStatus() {
  const D = poses();
  const n = Object.keys(D.chars?.izzy || {}).length;
  const sv = D.saved ? new Date(D.saved) : null;
  setStatus(`poses.json · ${n} clipe(s) ajustado(s)` + (sv ? ` · salvo ${sv.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}` : ''));
}

function buildClipList() {
  const q = ($('#q').value || '').trim().toLowerCase();
  const box = $('#clipList'); box.innerHTML = '';
  const names = Object.keys(S.clips || {});
  for (const n of names) {
    if (q && !n.toLowerCase().includes(q)) continue;
    const b = el('button', 'clip' + (n === S.clip ? ' on' : '') + (poseOf(n) ? ' has' : ''));
    b.append(el('span', null, n), el('i'));
    b.onclick = () => setClip(n);
    box.append(b);
  }
  $('#clipCount').textContent = names.length;
}

function buildBoneList() {
  const q = ($('#boneQ').value || '').trim().toLowerCase();
  const box = $('#boneList'); box.innerHTML = '';
  for (const { b, d } of S.bones) {
    if (q && !b.name.toLowerCase().includes(q)) continue;
    const btn = el('button', 'bone' + (b.name === S.bone ? ' on' : '') + (/Hand|Index|Middle|Ring|Pinky|Thumb/.test(b.name) ? ' finger' : ''));
    btn.textContent = short(b.name);
    btn.title = b.name;
    btn.style.paddingLeft = (8 + Math.min(14, d) * 9) + 'px';
    btn.onclick = () => selectBone(b.name);
    box.append(btn);
  }
}

function selectBone(name) {
  S.bone = name;
  const b = obj?.getObjectByName(name);
  if (b) {
    b.add(gizmo); gizmo.visible = true;
    const sc = b.getWorldScale(new THREE.Vector3()).x || 1;
    gizmo.scale.setScalar(.14 / sc);
  } else gizmo.visible = false;
  buildBoneList(); buildAxes();
}

function buildAxes() {
  $('#boneName').textContent = S.bone ? short(S.bone) : 'nenhum osso';
  const box = $('#boneAxes'); box.innerHTML = '';
  if (!S.bone) { box.append(el('p', 'hint', 'Escolha um osso na lista ou clique no corpo.')); return; }
  const a = S.pose?.bones?.[S.bone] || [0, 0, 0];
  for (const ax of AX) {
    const { row } = axisRow(ax.label, a[ax.k], -180, 180, .5, v => {
      const p = editPose(); const bs = (p.bones ??= {}); const cur = [...(bs[S.bone] || [0, 0, 0])];
      cur[ax.k] = v; bs[S.bone] = cur;
      S.pose = poseOf(S.clip); S.dirty = true;
    }, ax.color, buildActive);
    box.append(row);
  }
}

function buildActive() {
  const box = $('#activeList'); box.innerHTML = '';
  const p = S.pose;
  let n = 0;
  for (const [name, a] of Object.entries(p?.bones || {})) {
    n++;
    const row = el('div', 'activeRow');
    const b = el('b', null, short(name)); b.title = name; b.onclick = () => selectBone(name);
    row.append(b, el('span', null, `${Math.round(a[0])}/${Math.round(a[1])}/${Math.round(a[2])}°`));
    const x = el('button', 'mini danger', '×'); x.title = 'remover';
    x.onclick = () => {
      pushUndo();
      const pp = poses().chars.izzy[S.clip];
      delete pp.bones[name]; if (!Object.keys(pp.bones).length) delete pp.bones;
      S.pose = poseOf(S.clip); buildActive(); buildAxes(); buildClipList();
    };
    row.append(x); box.append(row);
  }
  const bits = [];
  if (p?.fingers) bits.push('dedos');
  if (p?.gun) bits.push('arma');
  if (p?.lh) bits.push('mão esq.');
  if (p?.lhTwist != null) bits.push('twist');
  if (p?.lhPole) bits.push('cotovelo');
  if (p?.wrist) bits.push('punho');
  if (bits.length) box.append(el('div', 'activeRow', `<b style="cursor:default">também: ${bits.join(', ')}</b>`));
  if (!n && !bits.length) box.append(el('p', 'hint', 'Nenhum ajuste neste clipe ainda.'));
}

function buildFingers() {
  const box = $('#fingersBox'); box.innerHTML = '';
  for (const side of ['L', 'R']) {
    const card = el('div', 'card');
    card.append(el('div', 'cardTitle', 'Mão ' + (side === 'L' ? 'esquerda' : 'direita')));
    const h = S.pose?.fingers?.[side] || {};
    const def = side === 'L' ? .55 : 0;
    const rows = [['curl', 'Geral'], ['thumb', 'Polegar'], ['index', 'Indicador'], ['middle', 'Médio'], ['ring', 'Anelar'], ['pinky', 'Mindinho']];
    for (const [k, label] of rows) {
      const v = k === 'curl' ? (h.curl ?? def) : (h[k] ?? h.curl ?? def);
      const { row } = axisRow(label, v, 0, 1, .01, val => {
        const p = editPose(); const fs = (p.fingers ??= {}); const hh = (fs[side] ??= {});
        if (k === 'curl') { hh.curl = val; delete hh.thumb; delete hh.index; delete hh.middle; delete hh.ring; delete hh.pinky; }
        else hh[k] = val;
        S.pose = poseOf(S.clip); S.dirty = true;
      }, '#cfd8e3', buildActive);
      card.append(row);
    }
    box.append(card);
  }
}

function buildGun() {
  $('#gunClip').textContent = S.clip;
  const sel = $('#gunSel');
  if (!sel.options.length) for (const id of Object.keys(WEAPON_MODELS)) sel.append(new Option(id, id));
  sel.value = S.weapon;
  $('#gunShow').checked = S.showGun;
  $('#gunIK').checked = S.useIK;
  const box = $('#gunBox'); box.innerHTML = '';
  const sceneId = sceneOf(S.clip, '');
  const g = gripFor('izzy', S.weapon, sceneId);
  const pv = S.pose?.gun?.p || g.p, rv = S.pose?.gun?.r || g.r;

  gunGroup(box, 'Arma · posição (m)', 'p', pv, g, -.3, .3, .005);
  gunGroup(box, 'Arma · giro (°)', 'r', rv, g, -180, 180, .5);

  const def = leftHandOf('izzy', S.weapon, sceneId);
  const lh = { ...def, ...(S.pose?.lh || {}) };
  const card = el('div', 'card'); card.append(el('div', 'cardTitle', 'Mão esquerda · alvo no cano'));
  const lhDefs = [['f', 'frente (m)', -.1, .7, .005], ['d', 'abaixo (m)', -.2, .2, .005], ['s', 'lado (m)', -.2, .2, .005],
    ['rx', 'giro X (°)', -180, 180, 1], ['ry', 'giro Y (°)', -180, 180, 1], ['rz', 'giro Z (°)', -180, 180, 1]];
  for (const [k, label, mn, mx, st] of lhDefs) {
    const { row } = axisRow(label, lh[k] ?? 0, mn, mx, st, v => {
      const p = editPose(); const base = { ...def, ...(p.lh || {}) }; base[k] = v; p.lh = base;
      S.pose = poseOf(S.clip); S.dirty = true;
    }, '#cfd8e3', buildActive);
    card.append(row);
  }
  box.append(card);

  const twist = S.pose?.lhTwist ?? +((held?.lhTwist || 0) * R2D).toFixed(1);
  const card2 = el('div', 'card'); card2.append(el('div', 'cardTitle', 'Punho esquerdo · giro no cano (°)'));
  {
    const { row } = axisRow('twist', twist, -180, 180, 1, v => {
      const p = editPose(); p.lhTwist = v; S.pose = poseOf(S.clip); S.dirty = true;
    }, '#ffcf6e', buildActive);
    card2.append(row);
  }
  box.append(card2);

  const wr = S.pose?.wrist || g.wrist || [0, 0, 0];
  const card3 = el('div', 'card'); card3.append(el('div', 'cardTitle', 'Punho direito · giro extra (°)'));
  for (const ax of AX) {
    const { row } = axisRow(ax.label, wr[ax.k], -180, 180, .5, v => {
      const p = editPose(); const base = [...(p.wrist || g.wrist || [0, 0, 0])]; base[ax.k] = v; p.wrist = base;
      S.pose = poseOf(S.clip); S.dirty = true;
    }, ax.color, buildActive);
    card3.append(row);
  }
  box.append(card3);

  const pole = S.pose?.lhPole || [0, 0, 0];
  const card4 = el('div', 'card');
  card4.append(el('div', 'cardTitle', 'Cotovelo esquerdo · direção'));
  for (const ax of AX) {
    const { row } = axisRow(ax.label, pole[ax.k], -1, 1, .05, v => {
      const p = editPose(); const base = [...(p.lhPole || [0, 0, 0])]; base[ax.k] = v;
      if (!base[0] && !base[1] && !base[2]) delete p.lhPole; else p.lhPole = base;
      S.pose = poseOf(S.clip); S.dirty = true;
    }, ax.color, buildActive);
    card4.append(row);
  }
  card4.append(el('p', 'hint', '0 = cotovelo como na animação. <b>X negativo</b> = cotovelo para a esquerda · <b>Y negativo</b> = para baixo · <b>Z positivo</b> = para frente. A mão continua no guarda-mão.'));
  box.append(card4);
}

function gunGroup(box, title, key, arr, g, min, max, step) {
  const card = el('div', 'card'); card.append(el('div', 'cardTitle', title));
  for (const ax of AX) {
    const { row } = axisRow(ax.label, arr[ax.k], min, max, step, v => {
      const p = editPose();
      if (!p.gun) p.gun = { p: [...g.p], r: [...g.r] };
      const a = [...(p.gun[key] || (key === 'p' ? g.p : g.r))];
      a[ax.k] = v; p.gun[key] = a;
      S.pose = poseOf(S.clip); S.dirty = true;
    }, ax.color, buildActive);
    card.append(row);
  }
  box.append(card);
}

// ------------------------------------------------------------------ clipe/tempo

function setClip(name, resetTime = true) {
  if (!S.clips?.[name]) return;
  if (resetTime) S.t = .45;
  if (action) action.stop();
  S.clip = name;
  action = (actions[name] ??= mixer.clipAction(S.clips[name]));
  action.reset(); action.paused = true; action.setLoop(THREE.LoopRepeat, Infinity); action.play();
  action.time = S.t * action.getClip().duration;
  S.pose = poseOf(name);
  S.playing = false; $('#play').textContent = '▶';
  buildClipList(); buildBoneList(); buildAxes(); buildActive(); buildFingers(); buildGun();
  syncTime();
  setStatus(`clipe ${name} · ${S.clips[name].duration.toFixed(2)}s`);
}

function setPlaying(on) {
  S.playing = !!on;
  $('#play').textContent = S.playing ? '⏸' : '▶';
}

function syncTime() {
  if (!action) return;
  const dur = action.getClip().duration;
  $('#tlabel').textContent = (S.t * dur).toFixed(2) + 's';
  $('#time').value = S.t;
}

// ------------------------------------------------------------------ salvar

async function saveAll() {
  if (!obj) return toast('espere os modelos carregarem', 'warn');
  prune();
  const ok = await savePoses(poses());
  S.dirty = false;
  buildClipList(); updateStatus();
  toast(ok ? 'Poses salvas em assets/config/poses.json — o jogo já usa' : 'Servidor não respondeu: rascunho salvo no navegador', ok ? 'ok' : 'warn');
}

function revertClip() {
  if (!S.pose) return toast('este clipe não tem ajustes', 'warn');
  pushUndo();
  const ch = poses().chars?.izzy;
  if (ch) delete ch[S.clip];
  S.pose = null;
  refreshPanels();
  toast('clipe revertido (salve para gravar)', 'warn');
}

// ------------------------------------------------------------------ boot

function bindUI() {
  document.querySelectorAll('#tabs button').forEach(b => {
    b.onclick = () => {
      document.querySelectorAll('#tabs button').forEach(x => x.classList.toggle('on', x === b));
      document.querySelectorAll('.pane').forEach(p => p.classList.toggle('on', p.id === 'pane-' + b.dataset.tab));
    };
  });
  $('#q').addEventListener('input', buildClipList);
  $('#boneQ').addEventListener('input', buildBoneList);
  $('#save').onclick = saveAll;
  $('#undo').onclick = undo;
  $('#clearClip').onclick = revertClip;
  $('#boneReset').onclick = () => {
    if (!S.bone || !S.pose?.bones?.[S.bone]) return;
    pushUndo();
    const p = editPose(); delete p.bones[S.bone]; if (!Object.keys(p.bones).length) delete p.bones;
    S.pose = poseOf(S.clip); buildActive(); buildAxes(); buildBoneList();
  };
  $('#play').onclick = () => setPlaying(!S.playing);
  $('#time').addEventListener('input', () => { S.t = +$('#time').value; syncTime(); });
  $('#speed').addEventListener('change', () => { S.speed = clamp(+$('#speed').value || 1, .05, 3); $('#speed').value = S.speed; });
  $('#loop').addEventListener('change', () => { S.loop = $('#loop').checked; });
  $('#gunSel').addEventListener('change', () => {
    S.weapon = $('#gunSel').value;
    held?.set(S.weapon); if (held) held.snap = true;
    buildGun();
  });
  $('#gunShow').addEventListener('change', () => { S.showGun = $('#gunShow').checked; });
  $('#gunIK').addEventListener('change', () => { S.useIK = $('#gunIK').checked; });
  $('#gunReset').onclick = () => { if (!S.pose?.gun) return; pushUndo(); const p = editPose(); delete p.gun; S.pose = poseOf(S.clip); buildGun(); buildActive(); };
  $('#lhReset').onclick = () => { if (!S.pose?.lh && S.pose?.lhTwist == null && !S.pose?.lhPole) return; pushUndo(); const p = editPose(); delete p.lh; delete p.lhTwist; delete p.lhPole; S.pose = poseOf(S.clip); buildGun(); buildActive(); };
  $('#wristReset').onclick = () => { if (!S.pose?.wrist) return; pushUndo(); const p = editPose(); delete p.wrist; S.pose = poseOf(S.clip); buildGun(); buildActive(); };

  addEventListener('keydown', e => {
    const tag = document.activeElement?.tagName;
    if (tag === 'INPUT' || tag === 'SELECT' || tag === 'TEXTAREA') { if (e.key === 'Escape') document.activeElement.blur(); return; }
    if (e.code === 'Space') { e.preventDefault(); setPlaying(!S.playing); }
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      const names = Object.keys(S.clips || {}); if (!names.length) return;
      let i = names.indexOf(S.clip) + (e.key === 'ArrowRight' ? 1 : -1);
      setClip(names[(i + names.length) % names.length]);
    }
    else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') { e.preventDefault(); saveAll(); }
    else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') { e.preventDefault(); undo(); }
  });
  addEventListener('beforeunload', e => { if (S.dirty) { e.preventDefault(); e.returnValue = ''; } });
}

let last = performance.now();
function loop(now = performance.now()) {
  const dt = Math.min(.05, Math.max(0, (now - last) / 1000)); last = now;
  if (S.playing && action) {
    S.t += dt * S.speed / Math.max(.05, action.getClip().duration);
    if (S.t >= 1) { if (S.loop) S.t -= Math.floor(S.t); else { S.t = 1; setPlaying(false); } }
    syncTime();
  }
  if (obj && action) {
    action.time = S.t * action.getClip().duration;
    forceMixerWrite(mixer); mixer.update(0);
    obj.updateMatrixWorld(true);
    applyPoseData(obj, S.pose);
    if (held) {
      held.pose = S.pose;
      held.scene = sceneOf(S.clip, '');
      // na morte a arma não pode continuar colada na mão (o jogador já some com ela no jogo)
      const deadClip = /^(death|crouch_death)$/.test(S.clip);
      if (S.showGun && !deadClip) {
        held.update(true, null, dt);
        held.leftHandIK(S.useIK && !/knife|karambit|faca2/.test(held.id), dt);
      } else held.update(false, null, dt);
    }
  }
  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(loop);
}

async function boot() {
  init3D();
  bindUI();
  requestAnimationFrame(loop);
  try {
    const assets = new Assets();
    await assets.load(p => setStatus(`carregando modelos… ${Math.round(p * 100)}%`), { map: false, zombies: false });
    setupCharacter(assets);
    setStatus('pronto');
    updateStatus();
    setClip('fire', false);
    setStatus('pronto · escolha um clipe, clique num osso e edite');
  } catch (e) {
    console.error(e);
    setStatus('erro: ' + e.message);
    toast('Erro ao carregar: ' + e.message, 'err');
  }
}

boot();
