import * as THREE from 'three';

/**
 * Sombra de contato (blob) sob personagens.
 *
 * O shadow map direcional da favela cobre 230×210 m com 2048 px: cada texel
 * tem ~11 cm e o contato do pé desaparece no asfalto. O blob é barato (1 draw
 * call por personagem, textura compartilhada) e garante que o corpo não
 * "flutue", principalmente na 3ª pessoa e nas capturas de animação.
 */
let TEX = null;

function texture() {
  if (TEX) return TEX;
  const n = 128, c = document.createElement('canvas');
  c.width = c.height = n;
  const g = c.getContext('2d');
  // elipse central escura com borda bem suave
  g.save(); g.translate(n / 2, n / 2); g.scale(1, .82);
  const r = g.createRadialGradient(0, 0, 0, 0, 0, n / 2);
  r.addColorStop(0, 'rgba(0,0,0,.80)');
  r.addColorStop(.45, 'rgba(0,0,0,.52)');
  r.addColorStop(.78, 'rgba(0,0,0,.16)');
  r.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = r; g.beginPath(); g.arc(0, 0, n / 2, 0, 6.283); g.fill();
  g.restore();
  TEX = new THREE.CanvasTexture(c);
  return TEX;
}

/** Plano horizontal no chão. O pai deve estar nos pés do personagem. */
export function blobShadow(size = 1.15, opacity = .42) {
  if (typeof document === 'undefined') return new THREE.Group();   // testes em Node: sem canvas
  const m = new THREE.Mesh(
    new THREE.PlaneGeometry(size, size),
    new THREE.MeshBasicMaterial({ map: texture(), transparent: true, opacity, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3 })
  );
  m.rotation.x = -Math.PI / 2;
  m.position.y = .018;
  m.renderOrder = 1;
  m.frustumCulled = true;
  return m;
}

export function disposeBlobTexture() { TEX?.dispose(); TEX = null; }
