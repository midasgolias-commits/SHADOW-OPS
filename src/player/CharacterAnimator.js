import * as THREE from 'three';
import { AUTHORED } from '../core/AnimTable.js';
import { sceneOf } from '../weapons/Grips.js';
import { applyPose } from './Poses.js';

/**
 * Anima um personagem Mixamo (Izzy ou bot) a partir do estado do jogo. Usado pelo jogador e pelos bots.
 * update(dt, s): s = { speed, fwd, side (velocidade local: frente/direita, m/s), crouch, air, melee, dead, deadCrouch, pitch }
 * Ações pontuais: fire(), reload(segundos), hit() (faca).
 * Tiro/recarga/golpe tocam só no tronco (por cima da locomoção) com peso alto.
 */
const UPPER = /(Spine|Neck|Head|Shoulder|Arm|Hand|Thumb|Index|Middle|Ring|Pinky)/, LOWER = /(Hips|Leg|Foot|Toe)/;
/** ossos que o clipe de overlay anima (para a pose da locomoção não disputar o mesmo osso) */
const OVER_BONES = new WeakMap();
function overlayBones(clip) {
  let s = OVER_BONES.get(clip);
  if (!s) { s = new Set(clip.tracks.map(t => t.name.split('.')[0])); OVER_BONES.set(clip, s); }
  return s;
}
// golpe de faca: os dedos da mão direita do clipe ficam ~90° fechados (punho sem cabo) e atravessavam o cabo — a mão ficava deformada.
// Nesses clipes os dedos da mão direita NÃO vêm do golpe: ficam com a pegada da animação de baixo (faca andando), que segura o cabo.
const KEEP_GRIP = /^knife_hit/, R_FINGERS = /RightHand(Thumb|Index|Middle|Ring|Pinky)/;
export const upperOnly = c => new THREE.AnimationClip(c.name + '_up', c.duration, c.tracks.filter(t => { const b = t.name.split('.')[0]; return UPPER.test(b) && !LOWER.test(b) && !(KEEP_GRIP.test(c.name) && R_FINGERS.test(b)); }));
/**
 * O mixer do three.js só regrava um osso quando o valor da animação MUDA em relação ao quadro anterior. Com a animação parada
 * (pose congelada), qualquer mudança feita por código depois do mixer (IK da mão esquerda, giro da mão) ficava "grudada" no osso
 * e ia se acumulando — ex.: trocar para a faca deixava o braço esquerdo na pose do fuzil até dar um golpe.
 * Chamando isto antes de mixer.update, todo osso animado recebe de novo o valor da animação, todo quadro.
 */
export function forceMixerWrite(mixer) { for (const b of mixer?._bindings || []) { const s = b.valueSize; if (b.buffer && s) b.buffer.fill(NaN, s, 3 * s); } }
export const OVER = 20;      // peso do clipe de tronco (domina a locomoção nos ossos de cima)
const FADE = .16;

export class CharacterAnimator {
  constructor(obj, clips, opts = {}) {
    this.obj = obj; this.mixer = new THREE.AnimationMixer(obj); this.clips = clips; this.actions = {}; this.cur = null; this.curName = '';
    this.up = {}; this.over = null; this.overT = 0; this.dead = false; this.pistolAiming = false; this.airFrames = 0;
    // braços livres: o fuzil está a tiracolo (jogador em 3ª pessoa). Bots com a arma na mão usam os clipes normais.
    this.free = opts.free === true;
    for (const k of ['fire', 'crouch_fire', 'reload', 'crouch_reload', 'throw', 'pistol_fire', 'pistol_crouch_fire']) if (clips[k]) this.up[k] = this.mixer.clipAction(upperOnly(clips[k]));
    // mira da pistola: só o tronco do idle da pistola por cima da locomoção (as pernas continuam andando/correndo)
    if (clips.pistol_idle) this.up.pistol_aim = this.mixer.clipAction(upperOnly(clips.pistol_idle));
    this.spine = []; obj.traverse(n => { if (n.isBone && /Spine\d?$/.test(n.name)) this.spine.push(n); });
    this._q = new THREE.Quaternion(); this._p = new THREE.Quaternion(); this._ax = new THREE.Vector3(); this._wq = new THREE.Quaternion();
  }

  _act(name) {
    // braços livres: usa a variante "_free" (gerada no Blender a partir do Mixamo sem arma) sem trocar o nome lógico,
    // para o resto do jogo (cena da arma, Pose Lab, transições) continuar vendo o clipe original.
    const key = this.free && this.clips[name + '_free'] ? name + '_free' : name;
    let a = this.actions[key];
    if (!a && this.clips[key]) a = this.actions[key] = this.mixer.clipAction(this.clips[key]);
    return a;
  }
  _play(name, scale = 1, once = false) {
    const a = this._act(name); if (!a) return;
    a.timeScale = scale;
    if (this.curName === name) return;
    a.reset(); a.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, Infinity); a.clampWhenFinished = once; a.enabled = true; a.setEffectiveWeight(1);
    if (this.cur) a.crossFadeFrom(this.cur, FADE, false);
    a.play(); this.cur = a; this.curName = name;
  }
  _overlay(name, dur, hold = 0) {
    const a = this.up[name]; if (!a || this.dead) return;
    if (this.over && this.over !== a) this.over.fadeOut(.08);
    const again = this.over === a && this.overName === name && hold;   // tiro seguido: não recomeça o fade
    a.reset(); a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = !!hold; a.setEffectiveWeight(OVER); a.enabled = true;
    a.timeScale = dur ? a.getClip().duration / dur : 1; if (!again) a.fadeIn(.05); a.play();
    this.over = a; this.overName = name; this.overT = (dur ?? a.getClip().duration) + hold;
  }
  /** Coloca o personagem parado num quadro de um clipe, chama fn() e volta ao normal (usado para medir a pegada da arma). */
  withPose(name, fn, at = 1) {
    const clip = this.clips[name]; if (!clip) return;
    this.mixer.stopAllAction(); const a = this.mixer.clipAction(clip);
    a.reset(); a.setEffectiveWeight(1); a.play(); a.time = clip.duration * at; a.paused = true;
    this.mixer.update(0); this.obj.updateMatrixWorld(true); fn();
    a.stop(); this.mixer.uncacheAction(clip); this.cur = null; this.curName = '';
  }
  /** Tiro: toca o tranco e segura a pose de mira por ~1 s (a arma fica apontada para a frente).
   *  pistol: usa o pacote da pistola (pistol_fire / tronco do pistol_idle) em vez da pose do fuzil. */
  fire(crouch, pistol = false) {
    if (pistol) {
      // a pistola não tem clipe de tiro próprio: a pose de mira do pacote (braços à frente, duas mãos no cabo)
      // segura a mira; a mão esquerda fecha no cabo pela IK da arma (hand2 da pistola)
      this.pistolAiming = true;
      if (crouch && this.up.pistol_crouch_fire) this._overlay('pistol_crouch_fire', undefined, 1.1);
      else if (this.up.pistol_fire) this._overlay('pistol_fire', undefined, 1.1);
      else if (this.up.pistol_aim) { this._overlay('pistol_aim', undefined, 1.1); this._freezeAim(); }
      else this._overlay(crouch && this.up.crouch_fire ? 'crouch_fire' : 'fire', undefined, 1.1);
      return;
    }
    this._overlay(crouch && this.up.crouch_fire ? 'crouch_fire' : 'fire', undefined, 1.1);
  }
  /** Faca: sem clipe próprio (as animações de faca saíram do jogo); o golpe é a arma varrendo.
   *  Mantido como no-op para o dano local e o online continuarem funcionando. */
  hit() {}
  /** Segura a pose de mira (usado na mira pela arma, botão direito). */
  aimHold(crouch, pistol = false) {
    if (pistol) {
      this.pistolAiming = true;
      if (this.overName !== 'pistol_aim' && this.overName !== 'pistol_fire') {
        this._overlay(this.up.pistol_aim ? 'pistol_aim' : (crouch && this.up.crouch_fire ? 'crouch_fire' : 'fire'), undefined, .35);
        this._freezeAim();
      } else this.overT = Math.max(this.overT, .3);
      return;
    }
    if (!this.aiming) this.fire(crouch); else this.overT = Math.max(this.overT, .3);
  }
  /** Cena atual para o ajuste da arma na mão (Lab de Armas): parado, andando, atirando, recarregando... */
  get scene() { return sceneOf(this.curName, this.over ? this.overName : ''); }
  /** clipe cuja pose o Pose Lab está editando na tela: o overlay (mira/tiro) manda quando está ativo */
  get poseName() { return this.overName || this.curName; }
  get aiming() { return this.pistolAiming || (!!this.over && (this.overName === 'fire' || this.overName === 'crouch_fire')); }
  reload(sec, crouch) { this._overlay(crouch && this.up.crouch_reload ? 'crouch_reload' : 'reload', sec); }
  /** Arremesso de granada: tronco e braço direito por cima da locomoção (a granada sai na soltura, em Grenades). */
  throwNade() { this._overlay('throw'); }
  cancelOverlay() { if (this.over) { this.over.fadeOut(.1); this.over = null; this.overName = ''; } }
  /** Mira de pistola: congela o clipe no primeiro quadro (o pacote tem um balanço de "low ready"
   *  que abaixava a cabeça e girava a arma depois de ~1 s de mira). */
  _freezeAim() { if (this.over && this.overName === 'pistol_aim') { this.over.time = 0; this.over.timeScale = 0; } }

  update(dt, s) {
    if (s.dead) {
      if (!this.dead) { this.dead = true; this.cancelOverlay(); this._play(s.deadCrouch && this.clips.crouch_death ? 'crouch_death' : 'death', 1, true); }
      forceMixerWrite(this.mixer); this.mixer.update(dt); applyPose(this.obj, this.curName); return;
    }
    if (this.dead) { this.dead = false; this.curName = ''; this.mixer.stopAllAction(); this.cur = null; this.airFrames = 0; }
    // soltou a mira da pistola: o overlay de mira some no fade normal; saiu da pistola: limpa tudo dela
    if (s.pistol) { if (!s.aiming && this.overT <= 0) this.pistolAiming = false; }
    else if (this.pistolAiming) { this.pistolAiming = false; if (this.overName === 'fire' || this.overName === 'crouch_fire' || /^pistol/.test(this.overName || '')) this.cancelOverlay(); }
    const sp = s.speed, mv = sp > .35;
    // O chão do jogo pode falhar por 1 quadro em degraus/rampas. Sem histerese, o personagem
    // trocava para jump_run por um quadro no meio da corrida (o "tick" que aparecia no vídeo).
    // Só entra no ar depois de 2 quadros seguidos; ao pousar, volta na hora.
    this.airFrames = s.air ? Math.min(4, this.airFrames + 1) : 0;
    const air = this.airFrames >= 2;
    const dir = () => {   // direção do movimento relativa ao corpo
      const a = Math.atan2(s.side, s.fwd) * 180 / Math.PI;
      if (Math.abs(a) <= 30) return 'f'; if (a > 30 && a <= 60) return 'fr'; if (a < -30 && a >= -60) return 'fl';
      if (a > 60 && a < 120) return 'r'; if (a < -60 && a > -120) return 'l'; return 'b';
    };
    let name, scale = 1;
    // faca: sem animações próprias — usa a locomoção normal (fuzil/pistola). O golpe não toca mais animação.
    if (s.vault && this.clips.knife_vault) name = 'knife_vault';
    else if (air) name = s.pistol && this.clips.pistol_jump ? (sp > 2.5 ? 'pistol_jump_run' : 'pistol_jump') : (sp > 2.5 ? 'jump_run' : 'jump');
    else if (s.pistol && this.clips.pistol_idle && !(s.crouch && mv)) {   // pistola (agachado andando: usa o agachado do fuzil, o pacote não tem)
      if (s.crouch) name = 'pistol_crouch';
      else if (!mv) name = 'pistol_idle';
      else { let d = dir(); if (d.length > 1) d = 'f'; name = (sp > 3.3 ? 'pistol_run_' : 'pistol_walk_') + d;
        if (!this.clips[name]) name = (sp > 3.3 ? 'pistol_run_' : 'pistol_walk_') + 'f'; }
    }
    else if (s.crouch) { if (!mv) name = 'crouch_idle'; else { let d = dir(); if (d.length > 1) d = 'f'; name = 'crouch_' + d; } }
    else if (!mv) name = 'idle';
    else {
      // A referência do Terminal War corre com o tronco ereto e os braços balançando; o clipe
      // "sprint" do Mixamo é uma corrida muito curvada para frente (parecia o jump_run). Usa o
      // mesmo run_f em velocidade maior, com a cadência do sprint da referência.
      let d = dir();
      const sprint = sp > 4.6, run = sp > 3.3;
      if (!sprint && !run && d.length > 1) d = 'f';      // andar não tem diagonal: usa frente
      name = ((sprint ? 'sprint_' : run ? 'run_' : 'walk_') + d);
      if (!this.clips[name]) name = (run || sprint ? 'run_' : 'walk_') + d;
    }
    if (!this.clips[name]) name = s.crouch ? 'crouch_idle' : 'idle';
    // pistola: ajoelhar/levantar tocam a transição antes do ajoelhado/em pé
    if (this.trans) { this.trans.t -= dt; if (this.trans.t > 0 && this.trans.to === name) name = this.trans.name; else this.trans = null; }
    else if (name === 'pistol_crouch' && this.curName === 'pistol_idle' && this.clips.pistol_kneel_down) { this.trans = { name: 'pistol_kneel_down', to: name, t: this.clips.pistol_kneel_down.duration * .85 }; name = this.trans.name; }
    else if (name === 'pistol_idle' && this.curName === 'pistol_crouch' && this.clips.pistol_kneel_up) { this.trans = { name: 'pistol_kneel_up', to: name, t: this.clips.pistol_kneel_up.duration * .85 }; name = this.trans.name; }
    // corrida/sprint: a cadência acompanha a passada real do clipe (medida no Blender), sem o
    // exagero antigo de 2,45× que fazia as pernas parecerem quebradas.
    if (AUTHORED[name]) {
      const maxScale = /^sprint_/.test(name) ? 1.45 : /^run_/.test(name) ? 1.55 : 1.7;
      scale = THREE.MathUtils.clamp(sp / AUTHORED[name], .55, maxScale);
    }
    this._play(name, scale, /jump|vault|kneel_/.test(name));
    if (name === 'knife_vault' && this.cur) { this.cur.timeScale = 0; this.cur.time = s.vault.u; }   // (clipe removido: reserva técnica)
    if (this.over && (this.overT -= dt) <= 0) { this.over.fadeOut(.15); this.over = null; this.overName = ''; }
    forceMixerWrite(this.mixer); this.mixer.update(dt);
    // ajustes salvos no Pose Lab para esta animação (corpo inteiro), por cima da animação e antes do IK da arma.
    // Se há overlay (mira/tiro), ele manda nos ossos que anima: a pose da locomoção não entra nesses ossos.
    if (this.over) applyPose(this.obj, this.curName, 'izzy', overlayBones(this.over.getClip()));
    else applyPose(this.obj, this.curName);
    if (this.over) applyPose(this.obj, this.overName);

    if (this.spine.length && s.pitch) {
      const k = s.pitch / this.spine.length;
      for (const b of this.spine) {
        // eixo "direita" do personagem no espaço do pai do osso
        this.obj.getWorldQuaternion(this._wq); this._ax.set(1, 0, 0).applyQuaternion(this._wq);
        b.parent.getWorldQuaternion(this._p); this._ax.applyQuaternion(this._p.invert()).normalize();
        this._q.setFromAxisAngle(this._ax, -k); b.quaternion.premultiply(this._q);
      }
    }
  }
  dispose() { this.mixer.stopAllAction(); this.mixer.uncacheRoot(this.obj); }
}
