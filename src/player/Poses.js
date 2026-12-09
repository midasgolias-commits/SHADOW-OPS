/**
 * Ajustes de pose POR ANIMAÇÃO, feitos no Pose Lab (poselab.html) e salvos em assets/config/poses.json.
 *
 * Formato:
 * {
 *   version: 1, saved: "data",
 *   chars: {
 *     izzy: {
 *       fire: {
 *         bones:  { "mixamorigLeftArm": [x, y, z] },      // giro em graus, nos eixos LOCAIS do osso (como no Blender)
 *         fingers:{ L: { curl, thumb, index, middle, ring, pinky }, R: {...} },   // 0 = animação, 1 = fechado
 *         gun:    { p: [x, y, z], r: [x, y, z] },         // deslocamento/giro da arma no quadro dela (metros/graus)
 *         lh:     { f, d, s, rx, ry, rz },                // mão esquerda: alvo no cano + giro
 *         lhTwist: 0,                                     // giro do punho esquerdo em volta do cano (graus)
 *         lhPole: [x, y, z],                              // direção do cotovelo esquerdo (espaço do personagem)
 *         wrist:  [x, y, z]                               // giro extra do punho direito (graus)
 *       }
 *     }
 *   }
 * }
 *
 * Aplicação no jogo: o animador chama applyPose(obj, clipe) depois do mixer (antes do IK da arma);
 * o HeldWeapon recebe held.pose = poseOf(clipe) e usa arma/mão/dedos daqui por cima dos ajustes gerais (grips.json).
 */
import * as THREE from 'three';

export const POSES_URL = 'assets/config/poses.json';
export const POSES_SAVE_URL = 'api/poses';
const LS = 'shadowops.poses';
const DEG = Math.PI / 180;

let DATA = { version: 1, chars: {} };
export const poses = () => DATA;
export function setPoses(d) { DATA = d && typeof d === 'object' && d.chars ? d : { version: 1, chars: {} }; return DATA; }

/** Pose salva de um clipe (ou null). */
export function poseOf(clip, char = 'izzy') {
  return DATA.chars?.[char]?.[clip] || null;
}

/** Carrega o arquivo do jogo; se o navegador tiver um rascunho mais novo (salvo sem servidor), usa o rascunho. */
export async function loadPoses() {
  let file = null, local = null;
  try { const r = await fetch(POSES_URL + '?t=' + Date.now(), { cache: 'no-store' }); if (r.ok) file = await r.json(); } catch {}
  try { local = JSON.parse(localStorage.getItem(LS) || 'null'); } catch {}
  const t = d => Date.parse(d?.saved || 0) || 0;
  setPoses(local && local.pending && t(local) > t(file) ? local : file);
  return DATA;
}

/** Salva no arquivo do jogo (pelo servidor). Se o servidor não responder, guarda no navegador (pending). */
export async function savePoses(d) {
  d.version = 1; d.saved = new Date().toISOString(); setPoses(d);
  try {
    const r = await fetch(POSES_SAVE_URL, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(d, null, 1) });
    if (r.ok) { try { localStorage.removeItem(LS); } catch {} return true; }
  } catch {}
  try { localStorage.setItem(LS, JSON.stringify({ ...d, pending: true })); } catch {}
  return false;
}

// ---------------------------------------------------------------- aplicação

const _q = new THREE.Quaternion(), _e = new THREE.Euler();
const cache = new WeakMap();
function boneMap(obj) {
  let m = cache.get(obj);
  if (!m) { m = new Map(); obj.traverse(n => { if (n.isBone) m.set(n.name, n); }); cache.set(obj, m); }
  return m;
}

/** Aplica os giros de um objeto de pose (sem consultar o arquivo). Usado pelo jogo e pelo editor. */
export function applyPoseData(obj, pose, skip = null) {
  const bones = pose?.bones;
  if (!bones) return;
  const map = boneMap(obj);
  for (const name in bones) {
    if (skip?.has(name)) continue;
    const a = bones[name]; if (!a || (!a[0] && !a[1] && !a[2])) continue;
    const b = map.get(name); if (!b) continue;
    _q.setFromEuler(_e.set(a[0] * DEG, a[1] * DEG, a[2] * DEG, 'XYZ'));
    b.quaternion.multiply(_q);   // eixos locais do osso (post-multiplicação)
  }
}

/** Aplica a pose salva do clipe no personagem (chamar depois do mixer, antes do IK da arma). */
export function applyPose(obj, clip, char = 'izzy', skip = null) { applyPoseData(obj, poseOf(clip, char), skip); }
