# PRÓXIMA SESSÃO — leia isto primeiro (atualizado 07/12/2026)

Documento de passagem: o que é o projeto, as regras combinadas com o dono e **exatamente onde paramos**.
Depois deste, leia `CONTINUAR.md` (visão técnica) e o fim de `PROGRESSO.md` (histórico detalhado).

> **07/12/2026 — FAVELA V2 pronta para aceite (mapa em teste).** Reconstrução da planta em `docs/favela/MACROPLANTA-V2.md`: rua no vale, três patamares, escada A, flanco B, becos, praça, mirante e Cristo. Build final **298.320 tris no Blender / 260.126 no GLB** (35,9 MB, 94 materiais, **2.347 colliders**, 15 casas). QA: **38 rotas + 26 navegação + 15 PASS nas 5 lojas**. O jogo já carrega a V2 em teste por `FavelaDataV2.js` / `favela_v2.glb`; o K continua intacto em `favela_test.blend` / `favela.glb`. **Promoção (`export_game.py --v2 --install`, que substitui `FavelaData.js` e `favela.glb`) só com aceite do dono.** Passe visual de 07/12: decals na face real (fachadas), `back_dressing` dos becos visível, andar de cima com forro/luminária/cartaz, serra mais densa e empenas brancas com janela.

> **06/12/2026 — estado novo: revisão J (não publicada, aguardando parecer do crítico e testes finais).** O mapa J5 tem céu encoberto frio, costa oeste com 3 fileiras de casas, montanha NW subdividida, barrancos e vegetação; 25 vistas em `views_J/`. O GLB servido agora é **byte a byte o do snapshot**: `assets/maps/favela.glb` = `favela_test.glb` = SHA-256 `6755841A0158726F90DA3A634ED6F7F0B706B65B8AB9FDB9D547E522208BB911` (**39.253.408 B / 301.560 tris / 96 draws / 37,4 MB**); QA **36 PASS / 0 WARN / 0 FAIL**; **2.948 colliders**; 15 casas. A J fechou os cinco bloqueadores da I: hitmarker visível no peito do bot (Echo 68 HP), **3 decals** legíveis na parede (mira/hitmarker escondidos), **recuo de 0,0165 rad (~15 px)**, **faca na mão + golpe procedural** (5 skins) e **ADS com a mira holográfica centrada** (corpo escondido, fov 17). Câmera orbital 1,35–6 m, colisão enquadrada de lado (`camDist 1,92`), faca/pistola/granada na mão e FP→3ª com avatar. Evidências em `renders/favela/anim_J/`, `chars_J/`, `throw_J/`, `throw_urban_J/`, `grenade_J/`, `orbit_J/`, `feedback_J/`; snapshot `renders/favela/critique_J/` com MANIFEST e `served_glb.matches_snapshot`. Parecer/testes a produzir: `docs/favela/CRITICA-2026-12-06-J.md` e `docs/favela/TESTES-2026-12-06-J.md`.
>
> **Próximo passo:** ler o parecer J e o relatório de testes. Se aprovado com média ≥ 8,5, nenhuma categoria < 8 e zero bloqueadores, carimbar a versão, commitar e publicar; se reprovar, atacar os itens do parecer J. O push continua bloqueado (a conta `gh` não tem permissão em `midasgolias-commits/SHADOW-OPS`).
>
> **06/12/2026 — revisão I (histórico, pós-parecer H):** o mapa FAVELA estava na revisão I (não publicado, aguardando parecer do crítico e testes finais). Quarteirão 200 × 155 m, 15 casas, 70/70 portas livres, beco com 6 lances de 8 degraus (R1), fiação A-01, praça, mirante e platô. A I corrigiu céu encoberto, praça/fonte (3 níveis, água escura, sem jatos), Cristo (2.400 tris e frente para o mirante), rua a leste até x=96, vegetação, colunas de loja e o 5º spawn; refez a colisão da câmera orbital (0,90 m no aperto, sem atravessar parede) e o close da granada no ar (0,2 s de voo, y=1,54 m). GLB **38,5 MB, 317.802 tris / 96 draw calls**, QA **36 PASS / 0 WARN / 0 FAIL**; 2.917 colliders. Evidências em `renders/favela/critique_I/` (**254 arquivos indexados**, 25 vistas, 136 de jogo), `views_I/`, `anim_I/`, `chars_I/`, `throw_I/`, `throw_urban_I/`, `grenade_I/`, `orbit_I/` e `feedback_I/`; parecer em `docs/favela/CRITICA-2026-12-06-I.md`. **O `assets/maps/favela.glb` estava no G; foi recopiado do test I10 e os hashes agora batem (`E1F5750C…`).** A seção 4 abaixo é o histórico da primeira tentativa (reprovada); o estado novo é este.

---

## 1. O projeto em uma frase
**SHADOW OPS**: tiro tático em 3ª pessoa no navegador (Three.js 0.160 por CDN, módulos ES, **sem build/npm**).
- Pasta: `C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS` — repositório `midasgolias-commits/SHADOW-OPS`, branch `main`.
- Site (GitHub Pages, publica a raiz da `main`): https://midasgolias-commits.github.io/SHADOW-OPS/
- Rodar local: `JOGAR SHADOW OPS.bat` (atalho na Área de Trabalho). Liga `tools/server.py` (sem cache) em `http://127.0.0.1:8000` e, antes, faz `git pull --ff-only`.
  No app do Claude: `.claude/launch.json` tem a configuração **`shadow-ops`** (use `preview_start` com esse nome).

## 2. Regras combinadas com o dono (não quebrar)
1. **Português do Brasil, explicações simples** — o dono não é programador, usa Windows.
2. **Deploy quando ficar bom**: terminou e testou no navegador → commit + push na `main` **sem perguntar**.
   Antes do commit: carimbar a versão (mesmo valor nos dois): `<meta name="build" content="DD/MM HH:MM">` no `index.html` e `version.json` = `{"v":"DD/MM HH:MM"}`.
   Commits em português + linha `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
3. **Outra IA (outra sessão do Claude) também mexe no repositório.** Sempre `git fetch` + `git pull --ff-only origin main` **antes de começar e antes de enviar** (`git pull --rebase` na hora do push; nunca force-push).
4. **Não apagar arquivos sem pedir** — mover para `_to_delete/` (está no `.gitignore`; o dono apaga). Exceção: quando o dono manda apagar explicitamente.
5. Atualizar `PROGRESSO.md` (e `CONTINUAR.md` quando mudar algo estrutural) a cada etapa.
6. **NUNCA usar/publicar** `assets/pubg/` e `arena/`: são modelos **extraídos do PUBG Mobile** (arte da Krafton/Tencent, sem licença). Estão no `.gitignore`; ficam só no PC.
7. **Squad (mapa Favela) é só referência de estilo/escala/qualidade** — não copiar a planta dele peça por peça. Nossa planta é nossa.
8. Só assets com licença livre: **CC0** ou **CC BY** (com crédito em `CREDITOS.md`). Nada "NonCommercial" nem rips de outros jogos (ex.: "Max Payne_favelas" no Sketchfab — descartado).
9. Downloads: pedir OK ao dono com a lista (nome, fonte, tamanho). **Para esta lista já existe OK** (seção 6).

## 3. O que existe no jogo hoje (tudo publicado até o commit `157155c`)
- **Menu iniciar** (`src/ui/FrontMenu.js`, `src/styles/front.css`): cenário 3D de galpão (`src/ui/MenuScene.js`), personagem parado de frente; marca nova "SHADOW-OPS" em SVG no topo; sino de notificações (`NotifyCenter.js`), engrenagem = configurações, avatar/perfil no topo.
- **Modos** (faixa de modos): **MODO FAVELA** (= competitivo 5v5, escolha Polícia/ataque ou Bandido/defesa em `TeamPicker.js`), **MATA-MATA**, **TREINO**, **CUSTOM**. Mapas: **WAREHOUSE** e **CELEIRO** (o mapa FAVELA antigo da outra IA foi **apagado** a pedido do dono).
- JOGAR entra direto no mapa (sem sala) via `Lobby.quickStart(...)`. Fim/pausa volta ao menu.
- **CUSTOM** (`src/ui/CustomRoom.js`): modo, mapa, bots, dificuldade, máx. pessoas, sala fechada, senha, amigos/convites (P2P em `src/net/Net.js` com PeerJS). Online com amigos = só Mata-mata sem bots (limitação conhecida).
- **Grupo de 5** (`src/ui/PartyBar.js`): ícone de amigos + 5 vagas no canto inferior direito; amigos do grupo aparecem em 3D ao lado do personagem (`CharacterPreview.setSquad`).
- **Customizar** (`src/ui/Wardrobe.js`): Personagem · Armas (9 skins, `src/weapons/WeaponSkins.js`) · Perfil (nome + 12 avatares, `Avatars.js`) · Carreira (KDA etc., `src/core/Stats.js` gravado em `Game.stop()`).
- Tela de carregamento minimalista (`src/ui/Boot.js`), câmera 3ª pessoa no enquadramento do PUBG (dist 2.9, altura .29, FOV 80, `PlayerController.js` + migração `camVer:2`), música removida, atualização automática do app instalado (PWA: `main.js` confere `version.json`).
- Claude Code Game Studios instalado em `.claude/` (agentes e skills; hooks NÃO ligados).

## 4. ONDE PARAMOS: mapa FAVELA novo (trabalho em andamento, NÃO publicado)
### O que o dono quer (palavras dele, resumidas)
- Mapa **significativamente grande** (meta ~200 × 200 m), com **vários bairros**; **desnível de favela de verdade** (encosta, escadarias, níveis).
- **Becos e vielas conectados**, **lajes conectadas** (dá para andar de laje em laje), casas com **dimensões reais**, **paredes imperfeitas** (reboco caindo, tijolo aparente, remendos, puxadinhos).
- **Valão** (canal de esgoto) com água correndo, **canos de esgoto despejando**, pinguelas de tábua.
- **Chão com textura real** (asfalto rachado, lama, cimentado sujo), muito **lixo/objetos brasileiros** no chão.
- **Carros reais baixados do Sketchfab** (nada de carro quadrado) e **modelos do Sketchfab** no mapa.
- Olhar o mapa **de cima** e pensar a planta como bairros reais.
- **Antes de mostrar ao dono: um agente crítico avalia e só passa com aprovação** (loop crítico → melhorar → crítico).

### O que já foi feito (na pasta, sem commit)
- `src/world/FavelaLayout.js` (planta v2 de 100 m: terreno com 3 níveis, valão com curva, 88 casas, colisão, nascimentos) e `src/world/FavelaMap.js` (visual procedural).
  Ligações: `src/world/MapData.js` (`favelaLayout()`, mapa `favela` em `MAPS`), `src/core/Game.js` (`getFavela()`, `_buildFavela()`, `update` da água), `src/main.js` (espera `getFavela().ready` antes da 1ª partida), `src/net/Net.js` (`MAPS` inclui `favela`).
- **Essa versão foi REPROVADA** pelo dono e pelo agente crítico (nota 0,89/3; precisa ≥ 2,3 e nenhuma categoria < 2). Motivos: pequeno, quase plano, grade de quadras, casas "caixa de fósforo", chão liso, luz chapada, valão invisível, carros/árvores primitivos.
  → **Não publicar assim.** Use como base técnica (terreno por grade de alturas `CollisionWorld.setTerrain` + bots 2,5D com `floorAt` já funcionam) e refaça a planta e o visual.
- **Texturas de foto CC0 baixadas** (Poly Haven, 1K, cor/normal/rugosidade) em `assets/maps/favela/textures/`:
  `clay_block_wall` (tijolo baiano), `damaged_plaster`, `blue_plaster_weathered`, `concrete_wall_006`, `concrete_block_wall_02`, `cracked_concrete_wall`, `asphalt_03`, `brown_mud_02`. Créditos em `assets/maps/favela/CREDITOS.md`.
  Também dá para reaproveitar as CC0 do CELEIRO (`assets/maps/celeiro/textures/`: `roof` = telha ondulada enferrujada, `painted_metal`, `wood_planks`, `floor_worn`, `concrete_floor`, `sand`…).

### Lista principal de correções do agente crítico (aplicar na reconstrução)
1. Luz (`Game._buildFavela`): Hemisphere ~0.55 (céu `0xbcd4ea`, chão `0x7a5a40`), Ambient ~0.05, sol 3.2 cor `0xffe0b0` mais baixo `(-55,40,30)`, exposição 0.95, `FogExp2(0xd9dfdc, .0045)`, domo de céu em gradiente, sombra 4096.
2. AO falso e sujeira por altura nas paredes (escurecer pé da parede e abaixo de cada laje), "sombra de contato" no chão.
3. Quebrar a grade: lotes 2,8–5,5 m, recuos/balanços, ruas mais estreitas (5–6 m), muitos becos 1,2–1,8 m com escadinhas, giro de ±3° em algumas casas.
4. Telha ondulada de verdade (perfil senoidal, chapas sobrepostas, tijolo/pneu em cima), puxadinhos, pilares com vergalhão, mureta de altura variável, varandas.
5. Fachadas: basculantes/venezianas, buracos sem esquadria, botijão, "gato" descendo, número pintado; mais reboco pintado desbotado (~40%).
6. Valão legível: água escura opaca com espuma/lixo, limo verde no pé das paredes, capim/bananeira na borda, palafitas, ponte fina com guarda-corpo, pinguelas desalinhadas.
7. Chão: asfalto rachado com remendos, borda da rua virando terra, sarjeta, bueiros, poças.
8. Densidade de tralha 1 grupo a cada ~6 m de rua; skyline afastado (r 260–420) e morro coberto de favela ao fundo; casas "casca" fora do limite.
9. Postes inclinados, 6–12 fios por vão, fios cruzando vielas a 3,5–5 m.
10. Gameplay: quebrar a linha de tiro da rua principal a cada 20–25 m; cada site com 3 entradas e posições no 2º andar; rede de lajes conectadas como rota de flanco; valão como rota baixa com saídas perto dos sites; 4–6 lojas atravessáveis.

## 5. Referências coletadas (vídeos do Squad Favela + fotos reais)
- Vídeos: https://www.youtube.com/watch?v=VIoIqPz3yxA (Complexo da Penha — tem vista de cima aos 0:30), https://www.youtube.com/watch?v=-OSXjP0xSuA (indicado pelo dono), https://www.youtube.com/watch?v=Z9zlJwI329o, https://www.youtube.com/watch?v=SugDLy7Zwos, https://www.youtube.com/watch?v=4Hp4iT-Y1C0
- Como capturar quadros limpos de vídeo do YouTube no navegador do app: pular anúncio (clicar `.ytp-skip-ad-button`), mover o `<video>` para uma `div` fixa em tela cheia e usar `video.currentTime = t` + esperar `seeked`.
- O que se vê: casas coladas de bloco cinza/tijolo com reboco remendado; lajes de concreto escuro manchado com mureta; telha ondulada enferrujada; caminhos de terra vermelha; escadas externas; portas de ferro pintadas; postes com luminária e fiação embolada; cercas de toras; murais grandes; lama e poças; sacos de lixo nas esquinas; vegetação tropical (palmeira, bananeira); cidade/morros ao fundo. Fotos reais: tijolo laranja com faixas cinza de laje; valão = canal de concreto com água escura, lixo boiando, canos despejando, pinguelas.
- SketchUp 3D Warehouse: **não abre** no navegador do app (erro no site deles / endereço antigo bloqueado). Usar Sketchfab.

## 6. Sketchfab — modelos APROVADOS pelo dono para baixar (todos CC BY: dar crédito em `assets/maps/favela/CREDITOS.md`)
O dono **entrou na conta dele do Sketchfab** no navegador do app (login via Google). Se a sessão expirou, peça para ele entrar de novo (`https://sketchfab.com/login`) — nunca digite senha.

| Uso | Modelo | Autor | UID |
|---|---|---|---|
| Casas/kit | Modular Slums | alexferrart3D | e2b6f532e1fe4f7280890971d78183f4 |
| Casas/kit | Street Scene Rio Favela | FinleySearle | 9631e0bae22343db82c44fe243af7c15 |
| Casas/kit | Favelas | amineloop | 03a03568eb0d4c9cbae9b1ce4091b059 |
| Casas/kit | Pack of old houses | iagoDev | be4a54f622a14f8b8bb8df70046f1dc1 |
| Casas/kit | Pack of old houses 2 | iagoDev | 789cd0b9c4644a01adc3ace61573baf1 |
| Carro | Fiat Uno 1994 | ardmation | e81d01b9513947ac9e223fff1e669eff |
| Carro | Beetle/Fusca (Version 1) | soujagah | cb6e82e73386448fb3b4e2dd25255a5e |
| Carro | Volkswagen Kombi Micro Bus | winterborn | d34fd744db1c4f84ad40c854ddbff9e9 |
| Carro | Chevrolet Chevette sl 76 | Laerte.Hubaleque | 2322139894c545b6838000f08d853662 |
| Moto | Honda CB 750 F Super Sport 1970 | Alex.Ka. | f121301624174b179ca4d50158797b03 |
| Lixo | Low Poly Plastic Garbage Bags | Den1121 | 51cb07645ffa494e9bb67b292f4df86e |
| Cadeira | Monobloc Plastic Garden Chair | kuuttisiitonen | 68089dce5fa1461981d690f1cfd657fa |
| Pneus | Tires trash heap - low poly from scan | boat_dfk | 2a00a391cf0e43a3bd4a45c3ad3238aa |
| Entulho | Pile of construction waste [3D SCAN] | MrUnityCreations | dd40f5b267f84146ad7ec912cf12fbe8 |
| Posto | Gas station Props | Elbolilloduro | 8fcd52f1b12e4b4296589b4c6328b777 |
| Ar-cond. | air conditioners | Lora_o | 65417369a2724c9ebf06e7698238a856 |
| Cerca | Modular Chain Link Fence Set | FrodoUndead | bd85a8005ff0403cab2f1e9845016b8f |
| Poste | Rooftop Utility Pole | TomasKiniulis | 9ed483258b8b45a898783270a6544286 |

### Como baixar (descoberto nesta sessão)
1. Na aba do Sketchfab logada: `fetch('https://sketchfab.com/i/models/<UID>/download', {credentials:'include'})` → JSON com `latest.glb[]` (cada item: `url`, `size`, `textureMaxResolution` 2048/1024…).
2. `fetch('https://sketchfab.com' + item.url, {credentials:'include'})` (escolha o de **1024**) → JSON `{ url, size }` onde `url` é um **link assinado temporário** em `sketchfab-prod-media.s3.amazonaws.com`.
3. Baixar esse link assinado direto no disco com `curl -L -o assets/maps/favela/models/<nome>.glb "<url>"` (é um link público temporário, não precisa de cookie). **Ainda não testado** — foi onde a sessão parou. (Alternativa usada: um receptor local em Python na porta 8766 que recebia o GLB via POST; o envio da página para ele funcionou no teste de pré-voo, mas o download direto do arquivo ainda não foi feito.)
4. Depois: otimizar (como no CELEIRO: decimar, texturas 1024/WebP), conferir escala (metros), registrar crédito "This work is based on "<nome>" (<link>) by <autor> licensed under CC-BY-4.0" + alterações em `CREDITOS.md`.

## 7. Próximos passos (em ordem)
1. `git pull --ff-only`. Verificar se o dono ainda está logado no Sketchfab.
2. Baixar os modelos da seção 6 (passo 3 do "Como baixar"), otimizar, registrar créditos.
3. Reprojetar a FAVELA: ~200 m, bairros, encosta real, becos/lajes conectados, valão, texturas de foto, modelos do Sketchfab (carros, lixo, pneus, entulho, posto, cadeiras, ar-condicionado, poste, cerca) + kit de casas do Sketchfab misturado com casas procedurais "sujas".
4. Fotografar o mapa (vista de cima + rua + viela + valão + laje + sites) e rodar o **agente crítico** (skill `game-developer-critiquemd` + `threejs-aaa-graphics-builder/references/visual-scorecard.md`) até **PASSAR** (nenhuma categoria < 2, média ≥ 2,3). Só então mostrar ao dono. Só publicar depois da aprovação dele.
5. Depois do mapa: **2 personagens novos — Polícia e Bandido** (plano: Mixamo com a conta Adobe do dono; o jogo já usa esqueleto/animações Mixamo). Ainda não começado.
6. Pendências antigas (o dono pausou): fim de partida (rodadas do Modo Favela, limite de abates do Mata-mata — vitórias da Carreira ficam 0 até isso existir), C4 e economia; rótulo "Aceito" do convite no sino às vezes não aparece (o convite em si funciona).

## 8. Dicas técnicas rápidas
- Fotografar dentro do jogo: iniciar partida, esconder `#pause/#settings/#hud/#dead`, `__game.pause=()=>{}`, sobrescrever `__game.player.applyLook` para pôr a câmera onde quiser (`camera.position.set(...)`; `camera.lookAt(...)`).
- Medir enquadramento: `new THREE.Vector3(...).project(camera)` (o `THREE` é o construtor de `__game.player.pos.constructor`).
- `window.__game`, `window.__net`, `window.__notify` existem no console para testes. `?perfil=2` na URL = segundo jogador no mesmo PC (testes online).
- Arquivos com CRLF: em scripts Python de edição use `newline=''` e trate `\r\n`.
