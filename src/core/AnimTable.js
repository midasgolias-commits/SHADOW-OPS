/**
 * Nomes amigáveis das animações NOVAS (GLB do Mixamo) e a velocidade em que cada
 * locomoção foi gravada. Não há mais arquivos FBX antigos: os clipes vêm dentro
 * de assets/characters/game/man_game_anim.glb.
 */
export const ANIMS = {
  idle: 'Idle (fuzil)', fire: 'Mira', crouch_fire: 'Mira agachado',
  walk_f: 'Andar', walk_b: 'Andar para trás', walk_l: 'Andar esquerda', walk_r: 'Andar direita',
  walk_fl: 'Andar frente-esquerda', walk_fr: 'Andar frente-direita', walk_bl: 'Andar trás-esquerda', walk_br: 'Andar trás-direita',
  run_f: 'Correr', run_b: 'Correr para trás', run_l: 'Correr esquerda', run_r: 'Correr direita',
  run_fl: 'Correr frente-esquerda', run_fr: 'Correr frente-direita', run_bl: 'Correr trás-esquerda', run_br: 'Correr trás-direita',
  sprint_f: 'Sprint', sprint_b: 'Sprint para trás', sprint_l: 'Sprint esquerda', sprint_r: 'Sprint direita',
  crouch_idle: 'Agachado', crouch_f: 'Agachado andando', crouch_b: 'Agachado para trás',
  crouch_l: 'Agachado esquerda', crouch_r: 'Agachado direita',
  jump: 'Pulo', jump_run: 'Pulo correndo', death: 'Morte', crouch_death: 'Morte agachado',
  turn_l: 'Giro 90° esquerda', turn_r: 'Giro 90° direita'
};

/** Velocidade (m/s) NATURAL de cada clipe, medida no Blender (passada real / duração no GLB).
 *  O animador divide a velocidade do jogador por ela: 1.0 = pé plantado sem deslizar. */
export const AUTHORED = {
  walk_f: 2.1, walk_b: 2.1, walk_l: 2.1, walk_r: 2.1, walk_fl: 2.1, walk_fr: 2.1, walk_bl: 2.1, walk_br: 2.1,
  // passada medida: run 1,91 m por ciclo em 0,5 s; sprint 2,40 m por ciclo em 0,5 s.
  run_f: 3.82, run_b: 3.82, run_l: 3.82, run_r: 3.82, run_fl: 3.82, run_fr: 3.82, run_bl: 3.82, run_br: 3.82,
  sprint_f: 4.8, sprint_b: 4.8, sprint_l: 4.8, sprint_r: 4.8, sprint_fl: 4.8, sprint_fr: 4.8, sprint_bl: 4.8, sprint_br: 4.8,
  // pacote da pistola (passada menor)
  pistol_run_f: 3.4, pistol_run_b: 3.4, pistol_run_l: 3.4, pistol_run_r: 3.4,
  pistol_run_fl: 3.4, pistol_run_fr: 3.4, pistol_run_bl: 3.4, pistol_run_br: 3.4,
  pistol_walk_f: 1.9, pistol_walk_b: 1.9, pistol_walk_l: 1.9, pistol_walk_r: 1.9,
  pistol_walk_fl: 1.9, pistol_walk_fr: 1.9, pistol_walk_bl: 1.9, pistol_walk_br: 1.9,
  crouch_f: 2.41, crouch_b: 2.41, crouch_l: 2.41, crouch_r: 2.41, crouch_fl: 2.41, crouch_fr: 2.41, crouch_bl: 2.41, crouch_br: 2.41
};
