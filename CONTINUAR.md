# SHADOW OPS: guia para continuar em outra conversa

> **06/12/2026 — FAVELA revisão J (pós-parecer I, não publicada, aguardando crítico/testador):** mapa J5 com céu encoberto frio, costa oeste em 3 fileiras de casas, montanha NW subdividida, barrancos e vegetação; 25 vistas em `views_J/`. O GLB servido agora é **byte a byte o do snapshot**: `assets/maps/favela.glb` = `favela_test.glb` = SHA-256 `6755841A0158726F90DA3A634ED6F7F0B706B65B8AB9FDB9D547E522208BB911` (**39.253.408 B, 301.560 tris, 96 draws**); QA **36 PASS / 0 WARN / 0 FAIL**; **2.948 colliders**; 15 casas. A J fechou os cinco bloqueadores da I: **hitmarker visível**, **3 decals legíveis**, **recuo de 0,0165 rad (~15 px)**, **faca na mão + golpe procedural**, **ADS com mira holográfica centrada**. Evidências em `renders/favela/anim_J/`, `chars_J/`, `throw_J/`, `throw_urban_J/`, `grenade_J/`, `orbit_J/`, `feedback_J/`; snapshot `renders/favela/critique_J/`. Parecer/testes a produzir: `docs/favela/CRITICA-2026-12-06-J.md` e `docs/favela/TESTES-2026-12-06-J.md`.
>
> **06/12/2026 — FAVELA revisão I (pós-parecer H, não publicada, aguardando crítico/testador):** quarteirão 200 × 155 m, 15 casas, 70/70 portas livres, beco com 6 lances de 8 degraus, praça, mirante e platô. A I corrigiu céu, praça/fonte, Cristo, rua a leste, vegetação, colunas e o 5º spawn; refez a colisão da câmera orbital e o close da granada no ar. GLB **38,5 MB, 317.802 tris / 96 draw calls**, QA **36 PASS / 0 WARN / 0 FAIL**; 2.917 colliders. Evidências em `renders/favela/views_I/`, `anim_I/`, `chars_I/`, `throw_I/`, `throw_urban_I/`, `grenade_I/`, `orbit_I/`, `feedback_I/` e snapshot `renders/favela/critique_I/` (254 arquivos indexados); parecer em `docs/favela/CRITICA-2026-12-06-I.md`.

> **ANTES DE TUDO: leia `PROXIMA-SESSAO.md`** — regras combinadas com o dono, estado atual e o trabalho em andamento (mapa FAVELA novo, NÃO publicado).

Leia isto primeiro, depois o `PROGRESSO.md`. Atualizado em 06/12/2026 (mapa FAVELA novo em revisão J, não publicado).

## 1. O projeto em uma frase
Tiro tático em **3ª pessoa** no navegador (Three.js 0.160 por CDN, módulos ES, sem build). Jogador = **Izzy**; bots = guarda de máscara;
mapas = **WAREHOUSE** (GLB) e **CELEIRO** (visual montado em código + GLBs soltos).
Modos: **MODO FAVELA** (o competitivo 5v5: Polícia contra Bandido, o lado é escolhido ao entrar), Mata-mata e Treino,
sempre contra bots. Multiplayer online não existe.

## 2. Estado atual
- [x] Partes 1–4 (motor, armas, bots) — base original
- [x] Integração TPS: câmera, Izzy animada, bots com modelo e animações, warehouse com colisão/navegação, armas 3D, luneta, mira da Vector
- [x] Segundo mapa **CELEIRO** (12/11): visual em `CeleiroMap.js`, colisão gerada, spawns/sites verificados, campo "Mapa" na sala
- [x] HUD: inventário na troca de arma, feed de abates estilizado, selo de abate
- [x] **MODO FAVELA** (13/11): o competitivo 5v5 com escolha Polícia (ataque) / Bandido (defesa), em WAREHOUSE e CELEIRO. O mapa FAVELA foi APAGADO a pedido do dono (não ficou bom); motor de terreno/2,5D continua no código para mapas futuros
- [ ] Parte 5: regras do competitivo (rodadas, C4, economia)
- [ ] Parte 6: placar/fim do mata-mata, alvos do treino
- [ ] Parte 7: acabamento, balanceamento, otimização

## 3. Como o usuário roda e testa
Dois cliques em `JOGAR SHADOW OPS.bat` (ou no atalho `SHADOW OPS - JOGAR` da Área de Trabalho). Ele liga o `tools/server.py` (sem cache)
e abre o navegador sozinho em `http://127.0.0.1:8000`. Se o Claude estiver ligado ao computador do usuário,
dá para testar no navegador do app em `http://127.0.0.1:8000` (o servidor precisa estar aberto). Dicas de teste automatizado no navegador:
- O jogo pausa sem pointer lock: em teste, `__game.pause=()=>{}; __game.paused=false;` e `__game.weapons.active=()=>true`.
- O botão "Iniciar partida" da sala tem contagem regressiva: espere `__game.running`.
- Ao trocar arquivos, o navegador guarda módulos em cache: `fetch(arquivo,{cache:'reload'})` antes de recarregar.
- Ao copiar arquivos para o PC do usuário, use sempre um caminho de origem novo (uma cópia repetida do mesmo caminho pode não ser regravada).

## 4. Contratos que não podem quebrar
Ver "Contratos entre módulos" no `PROGRESSO.md`. Principais: piso em y=0 nos galpões (mapas de morro podem usar `y` nos nascimentos e `CollisionWorld.setTerrain`); yaw 0 olha para -z; modelos Mixamo giram yaw+π;
`WarehouseData.js` é gerado (não editar à mão); objetos de `game.assets` não são descartados entre partidas.

## 5. Como foi gerada a colisão do warehouse
Voxelização do GLB (0,2 m na horizontal, 0,1 m na vertical, só de y=0 a 7,5 m), junção gulosa dos voxels em caixas (5.262) +
base sólida sob o piso + 4 paredes invisíveis no limite do piso (x −39,8…39,9; z −27,57…27,53). Spawns escolhidos com folga ≥ 2 m
das paredes, espalhados por amostragem do ponto mais distante. Se o mapa mudar, refazer esse processo.

## 5.1 Como foi gerada a colisão do CELEIRO
O mapa do CELEIRO não é um GLB único: `src/world/CeleiroMap.js` monta a geometria em código e registra os colisores AABB.
`node tools/gen-celeiro-data.mjs` roda esse construtor sem texturas/modelos (Three.js r180 que veio junto do projeto original)
e grava `src/world/CeleiroData.js` com 371 caixas + base do piso + 4 paredes de limite. **Nunca edite `CeleiroData.js` à mão**:
mude `CeleiroMap.js` e rode o gerador. Depois rode `node tools/check-celeiro-spawns.mjs` para conferir spawns e sites
(andável, alcançável do centro e folga ≥ 2 m) e cole os valores em `MapData.js`.
Obs.: o Gerador lê o Three.js de `C:\Users\Coutinho\Desktop\mapa vagao\three\build\three.module.js` (ajuste `THREE_URL` se mover a pasta).

## 5.2 Mapa FAVELA (novo, revisão I)
O mapa antigo (Unreal/PUBG) foi apagado; o novo é gerado por código no Blender:
- Build: `FAVELA_NORENDER=1 blender --background --factory-startup --python tools/favela/build_map.py`; o blend fica em `renders/favela/favela_test.blend`.
- Dados de jogo: `python tools/favela/export_game.py` (gera `src/world/FavelaData.js` e **copia o GLB I10 para `assets/maps/favela.glb`**; não editar à mão).
- QA: `python tools/favela/qa_blender.py` e `python tools/favela/audit_map.py`.
- Renders: `blender --background --factory-startup --python tools/favela/render_views.py` (25 vistas 1600×900; `FAVELA_OUT`).
- Evidência congelada: `renders/favela/critique_I/` (25 renders, GLB, QA, provas de jogo, fonte e MANIFEST).
- Orçamento I10: **38,5 MB / 317.802 tris / 96 draws / 96 materiais / 198 nós**; 2.917 colliders; 15 casas; QA 36 PASS; audit `doors: 70`, `doors_declared: 68`.
- **Cuidado:** em 06/12 o `assets/maps/favela.glb` servido ainda era o **G** (SHA `292078EA…`, 40.728.904 B), apesar dos relatórios H. O I recopiou o test GLB e conferiu: SHA-256 `E1F5750C18520B27822729D6918ADC47018EEE3CD08EC8CD90D8FDF98F2841BA` em `favela.glb` e `favela_test.glb`.
- Câmera orbital: o zoom livre vai de 1,35 a 6 m; perto de uma parede a colisão **encolhe abaixo de 1,35 m** (0,90 m no teste) para não atravessar o tijolo.
- Parecer: `docs/favela/CRITICA-2026-12-06-I.md`; testes: `docs/favela/TESTES-2026-12-06-I.md`. Só publicar com média ≥ 8,5, nenhuma categoria < 8 e nenhum bloqueador.

## 6. Pontos que precisam de olhar humano
- Posição da faca na mão e aparência das armas em movimento (corrida/recarga).
- Balanceamento dos bots no mapa novo (em Node: jogador parado a 20 m morre em ~2,7 s no normal).
- Ritmo da câmera e sensibilidade em 3ª pessoa.
- CELEIRO: as texturas somam ~48 MB de download e ~490 MB de VRAM. Há um plano medido para reencodar (≈3,8 MB e ~80 MB de VRAM,
  −92%) em `tools/estimate-celeiro-resize.ps1`; falta decidir e aplicar. `concrete_wall/`, `barn_trim/`, `painted_metal/rough.jpg`
  e `bark/rough.jpg` não são usadas (4,6 MB) — remover só com o "ok" do usuário.

## 7. Estilo de trabalho combinado
- Português do Brasil, explicações simples (o usuário não é programador, usa Windows).
- Não apagar arquivos sem pedir; antigos vão para `_to_delete` e o usuário apaga.
- Ao fim de cada etapa: atualizar `PROGRESSO.md` e este arquivo.
