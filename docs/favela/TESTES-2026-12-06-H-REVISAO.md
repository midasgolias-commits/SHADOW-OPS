# Testes independentes — Favela revisão H — 06/12/2026

**Projeto:** SHADOW-OPS
**Build:** Favela revisão H (correções G-01 a G-04 + acabamento + spawns)
**Servidor:** `http://127.0.0.1:8000` (HTTP 200, já em execução; não reiniciei)
**Ambiente:** Windows, Node v26.14.0, Chrome headless com SwiftShader, 1600×900 nas vistas e 960×540 nas baterias de animação.
**Escopo:** verificação independente do relatório `docs/favela/TESTES-2026-12-06-H.md`, dos artefatos oficiais e de uma bateria nova de carregamento/spawn e uma de animação (Urban).

**Arquivos novos:** apenas `renders/favela/testes_H_revisao/` e este relatório.
**Não alterei:** código, assets, GLBs, documentos existentes, renders oficiais, `build_map.py` ou `freeze_critique.py`.

---

## Veredito

**PASS com ressalvas — 22 verificações: 19 PASS, 3 WARN, 0 FAIL de produto, 0 bloqueadores.** O veredito é do produto; como documento de prova, o relatório H tem 1 evidência inválida (D-01) e 1 claim reprovado (D-02).

Os quatro bloqueadores da revisão G **não reabrem**:

| Bloqueador G | Resultado independente | Evidência |
|---|---|---|
| G-01 mão de apoio aberta | **Corrigido nas skins verificáveis** (military, thug2, urban); no soldier a prova de fire/reload/pistol está obstruída por um pilar | `anim/military_H/3b_muzzle.png`, `anim/thug2_H/3b_muzzle.png`, `anim/urban_H/3b_muzzle.png`; ressalva em `anim/soldier_H/` |
| G-02 `mirante.png` sem a vista | **Corrigido** | `critique_H/mirante.png`: parapeito em primeiro plano, telhados e Cristo de braços abertos |
| G-03 roda dianteira da CB750 solta | **Corrigido** | `critique_H/street_wide.png` e crop `testes_H_revisao/cb750_crop.png`: duas rodas com aro, garfo no lugar, sem peça solta |
| G-04 granada recolhida / explosão apagada | **Corrigido** | `throw/2_erguendo.png`, `throw/3_soltura.png`, `grenade/6_close_boom.png`, `7_close_fire.png`, `8_close_smoke.png` |

O PASS **não é limpo**: o relatório H tem uma evidência inválida (soldier), uma frase falsa (fios da praça) e uma contagem de portas não reconciliada com o `audit.json`. Nenhuma dessas três coisas é um bloqueador de produto na rubrica atual, mas as duas primeiras impedem aceitar o H como “0 FAIL / 0 overclaims”.

---

## Tabela de verificações

| # | Verificação | Comando / arquivo | Evidência | Resultado |
|---|---|---|---|---|
| 1 | Snapshot oficial completo | `renders/favela/critique_H/`; `MANIFEST.json`; script de hash | 25 PNGs, todos 1600×900; 5 JSONs de dados + `MANIFEST.json`; 31/31 arquivos do manifesto com bytes e SHA-256 corretos | **PASS** |
| 2 | Hash do GLB publicado | `Get-FileHash` em `assets/maps/favela.glb`, `assets/maps/favela/favela_test.glb` e `renders/favela/critique_H/favela_test.glb` | Os três: `0B854F2E871933C8B855048B2D0E67141E9EF21B9D936F76C1CB96519475C39A`; 40.866.152 B cada | **PASS** |
| 3 | Orçamento do GLB, medido de forma independente | Parser do chunk JSON do GLB | 319.512 triângulos, 96 primitivas/draw calls, 96 materiais, 198 nós; 38,97 MiB (39,0 MB na convenção do projeto) | **PASS** |
| 4 | QA do mapa | `assets/maps/favela/qa.json` | `result: PASS`; 36 PASS, 0 WARN, 0 FAIL | **PASS** |
| 5 | Colliders, casas e escadas | `colliders_test.json`, `audit.json`, `qa.json` | 2.697 colliders; 15 casas; 6 lances de 8 degraus, rise 0,1875 / run 0,300 / largura 2,4 m | **PASS** |
| 6 | Portas 70/70 | `qa.json` e `audit.json`; `houses_test.json` | QA: “portas: 70/70 com vão livre”. Porém `audit.json` registra `doors: 68`; o campo `doors` das 15 casas soma 68, enquanto `door_records` soma 70. A reconciliação pedida na G não foi feita | **WARN** |
| 7 | Spawns da Polícia | `src/world/FavelaData.js:10`; `renders/favela/critique_H/source/FavelaData.js` | Yaws atuais: `-1,5708, -1,5708, 0, 1,5708, 1,5708`; o snapshot `source/FavelaData.js` tem o mesmo SHA-256 do arquivo em `src/world` | **PASS** |
| 8 | Carregamento/spawn independente | `FAVELA_BROWSER_SHOT=renders/favela/testes_H_revisao/favela.png`, `FAVELA_TEAM=att`, `CDP_PORT=9250`, `node tools/cdp_favela.mjs` | `mode: competitive`, `map: FAVELA`, `pos: (-18, 0, 34)`, `consoleErrors: []`, `failedRequests: []`; screenshot `testes_H_revisao/favela.png` (1600×900) mostra a rua, aliados e casario à frente, não uma parede | **PASS** |
| 9 | Quatro relatórios de animação | `renders/favela/anim/{soldier,military,thug2,urban}_H/report.json` | Cada um: 10 tomadas cobrindo 8 estados (idle, run, fire, reload, crouch, jump, knife, pistol), `errors: []`, `failed: []`; corrida 1,44 m (soldier) / 1,45 m (demais); clipe `run_f`; muzzle `visible: true` | **PASS** |
| 10 | Bateria nova de animação (Urban) | `FAVELA_SKIN=urban`, `FAVELA_TEAM=def`, `ANIM_OUT=renders/favela/testes_H_revisao/anim_urban`, `CDP_PORT=9251`, `node tools/cdp_anim.mjs` | `CONSOLE_ERRORS []`, `FAILED_REQUESTS []`; 10 tomadas/8 estados; `travelled: 1.45`; `run_f`; muzzle `visible: true`; imagens em `testes_H_revisao/anim_urban/` | **PASS** |
| 11 | G-01 mão de apoio | `anim/*_H/3b_muzzle.png`; crops em `testes_H_revisao/` | Military, Thug 2 e Urban: mão esquerda fechada sob o guarda-mão. Soldier: `3b_muzzle`, `3_fire`, `4_reload` e `8_pistol` têm um pilar de concreto no centro, escondendo o personagem; o idle do soldier mostra a mão no guarda-mão, mas não há prova visual do fire/reload/pistol | **WARN** |
| 12 | Arremesso (soldier) | `renders/favela/throw/report.json` + PNGs | `f2` `handVisible: true` (granada na mão, braço acima da cabeça); `f3` `launched: true`, `live: 1`, `left: 0`; `f4` ainda em `throw`; `errors: []`, `failed: []`; `2_erguendo.png` e `3_soltura.png` mostram a granada e a extensão do braço | **PASS** |
| 13 | Arremesso (Urban, clipe compartilhado) | `renders/favela/throw_urban/report.json` + PNGs | `skin: urban`; `clip: true`; `dur: 0.867`; `f2` `handVisible: true`, `handToBody 1.78`; `f3` `launched: true`, `live: 1`; `errors: []`, `failed: []`; `2_erguendo.png` mostra a granada no alto e `3_soltura.png` o braço estendido | **PASS** |
| 14 | “Throw assado nos 4 GLBs” | Parse dos GLBs de personagem + `src/core/Assets.js` | Soldier, Military e Thug 2 têm `throw` assado de **0,767 s**; `urban.glb` tem **0 animações** e usa o clipe compartilhado (subclip 49–76). Não encontrei a frase “4 GLBs” no texto H; o H descreve corretamente 3 assados + Urban compartilhado | **PASS** |
| 15 | Granada: voo, FX, dano e hits | `renders/favela/grenade/report.json` | `air: t 1.96 s`, `vy -4.73`; `boom.fx 67`; `close.fx 130`; `fx04.fire 19`; `shake 0.12`; `lastBlast.hits[0].dmg 140` (bot “Hotel”, dist 0,44 m, morto); som `explosion` presente | **PASS** |
| 16 | Granada: fogo e fumaça legíveis | `grenade/6_close_boom.png`, `7_close_fire.png`, `8_close_smoke.png`; crop `testes_H_revisao/grenade_air_crop.png` | 6/7: fireball laranja/amarelo com núcleo claro, detritos e faíscas; 8: pluma cinza-clara/translúcida, não uma bola preta. O crop de `2_air.png` mostra a granada pequena, mas com forma e rastro de fumaça | **PASS** |
| 17 | Câmera orbital | `renders/favela/orbit/report.json` + `1_frontal` a `7_orbital_da_1a` | `near 2.01`, `far 6.10`, colisão `camDist 1.25` / `dist 1.75`, volta ao ombro `2.01`; `errors: []`, `failed: []`; imagens 1–6 mostram frontal, acima, perto, longe, colisão e ombro; a 5 é apertada, mas a câmera para na parede e a 6 volta ao ombro | **PASS** |
| 18 | Performance | `renders/favela/bench_hw.json`, `bench_sw.json` | HW: RTX 2060 SUPER (ANGLE D3D11), 59 FPS de média (49–61), 430 draws, 955.747 tris/frame; SW: SwiftShader, 3,5 FPS de média. O HUD 10–13 FPS das capturas é o SwiftShader, como o H declara | **PASS** |
| 19 | Mirante | `critique_H/mirante.png` | Parapeito em primeiro plano, telhados/casario e Cristo de braços abertos ao fundo; a vista existe e a câmera não mostra o quiosque | **PASS** |
| 20 | CB750 | `critique_H/street_wide.png`; crop `testes_H_revisao/cb750_crop.png` | Roda dianteira e traseira com banda + aro, garfo dianteiro conectado, moto apoiada no chão; não há roda solta nem peças no chão. A moto está visualmente próxima do Uno, mas sem interseção evidente | **PASS** |
| 21 | Quiosque | `critique_H/kiosk.png` | Interior com cardápio “LANCHES”, prateleiras, garrafas, balcão e banquetas; o toldo não cobre a cena | **PASS** |
| 22 | “Fios da praça com poste nas duas pontas” | `critique_H/plaza.png` (topo esquerdo); crop `testes_H_revisao/plaza_wires_crop.png` | Pelo menos três fios no topo esquerdo terminam no ar, sem poste na ponta direita. O H afirma que “agora têm poste nas duas pontas” (`TESTES-2026-12-06-H.md:54`; `CHECKLIST-ATUAL.md:17`), mas a imagem H não sustenta a afirmação para todos os fios | **WARN** |

**Contagem:** 22 verificações — **19 PASS, 3 WARN, 0 FAIL de produto, 0 bloqueadores**.

---

## Bloqueadores encontrados

**Nenhum bloqueador de produto.** Os quatro bloqueadores da G foram corrigidos ou não se reproduzem:

- **G-01:** as três skins com evidência nítida (military, thug2, urban) mostram a mão esquerda fechada sob o guarda-mão; o soldier não mostra palma aberta nas imagens nítidas. A ressalva é de **evidência**, não de produto.
- **G-02:** `mirante.png` agora tem parapeito, casario e Cristo.
- **G-03:** a CB750 está inteira; as duas rodas e o garfo estão no lugar.
- **G-04:** o arremesso tem granada na mão e follow-through; a explosão tem fireball, fogo, detritos e fumaça clara.

---

## Divergências entre o relatório H e a evidência

### D-01 — Evidência de G-01 no soldier obstruída (WARN)

**Arquivos:** `renders/favela/anim/soldier_H/3b_muzzle.png`, `3_fire.png`, `4_reload.png`, `8_pistol.png`.

**O que se vê:** um pilar de concreto ocupa o centro do quadro e esconde o personagem. Em `3b_muzzle`, o clarão aparece à direita do pilar, mas o corpo e a mão esquerda não são visíveis. `1_idle.png` e `2_run_c.png` são nítidos; o crop `testes_H_revisao/soldier_idle_crop.png` mostra a mão no guarda-mão, mas não prova a pose de fire/reload/pistol.

**Impacto:** o H cita `soldier_H/3b_muzzle.png` como prova de G-01 nas quatro skins; para o soldier essa prova não existe. Não reexecutei a bateria do soldier (o limite era uma bateria completa nova; a escolhida foi Urban). Portanto, G-01 está **comprovado em 3 skins e no idle do soldier**, mas **não comprovado no fire/reload/pistol do soldier**.

**Reprodução:** abrir os quatro PNGs acima; o pilar cobre o centro. Não é necessário rodar código.

### D-02 — Fios da praça ainda terminam no ar (WARN / claim reprovado)

**Arquivos:** `renders/favela/critique_H/plaza.png` (topo esquerdo) e crop `renders/favela/testes_H_revisao/plaza_wires_crop.png`.

**O que se vê:** três fios saem do poste à esquerda e terminam no céu, sem poste na outra ponta. Há ainda um fio curto curvado à direita que também termina no ar. O H diz “Fios da praça agora têm poste nas duas pontas” (`TESTES-2026-12-06-H.md:54`) e o checklist repete a afirmação (`CHECKLIST-ATUAL.md:17`). Os dois fios baixos alterados em `build_map.py:1754-1755` têm postes; os três do topo esquerdo não.

**Impacto:** é o antigo R-10 da G, classificado como **alto** (não bloqueador) naquela revisão. A imagem H contradiz a afirmação de correção geral. Não alterei o mapa.

**Reprodução:** abrir `plaza.png` e olhar o canto superior esquerdo; o crop 2× evidencia os finais soltos.

### D-03 — `audit.json` ainda conta 68 portas, QA conta 70 (WARN)

**Arquivos:** `assets/maps/favela/qa.json`, `assets/maps/favela/audit.json`, `assets/maps/favela/houses_test.json`.

**O que se vê:** o QA aprova “portas: 70/70 com vão livre”. O `audit.json` registra `counts.doors: 68`. Em `houses_test.json`, a soma do campo `doors` é 68, mas a soma de `door_records` é 70 (as diferenças por casa são de ±1). O `qa_blender.py` conta `door_records`; o `audit_map.py` soma o campo `doors`. O H repete 70/70, mas não reconciliou o audit, que era exatamente o pedido da crítica G (`CRITICA-2026-12-06-G.md:199`).

**Impacto:** não há evidência de porta faltando no jogo; o QA mede os vãos reais e passou. É uma inconsistência de dados/documentação.

**Reprodução:** `node -e "..."` sobre `houses_test.json` ou abrir os dois JSONs; a soma de `door_records` é 70 e a de `doors` é 68.

### D-04 — `throw/report.json` mede o clipe compartilhado, não o assado

**Arquivos:** `renders/favela/throw/report.json`, `renders/favela/throw_urban/report.json`, `src/core/Assets.js:80-84`.

**O que se vê:** os dois relatórios registram `setup.dur: 0.867` e `tracks: 53`, porque `cdp_throw.mjs` lê `g.assets.clips.throw` (o clipe compartilhado). O soldier/military/thug2 usam o `throw` assado de **0,767 s**; o Urban usa o compartilhado. O texto H está correto, mas o JSON sozinho não distingue qual clipe cada skin usou. A prova dos 0,767 s vem do parse dos GLBs, não do `setup.dur`.

**Impacto:** nenhum no produto; é uma limitação de metadata do teste. Não considerei overclaim porque o H explica a diferença e o GLB confirma.

---

## Notas de leitura

- **Snapshot × views:** os 25 PNGs de `views_H` têm o mesmo SHA-256 dos 25 de `critique_H`; o snapshot é cópia fiel das vistas.
- **8 estados × 10 tomadas:** as baterias têm 10 arquivos de pose porque a corrida tem `2_run`, `2_run_b`, `2_run_c` e as três fases `2_run_pose_a/b/c`; os oito estados lógicos são idle, run, fire, reload, crouch, jump, knife e pistol. Os hashes das três fases são diferentes nas quatro skins e na bateria nova do Urban.
- **Corrida:** as posições de `2_run` a `2_run_c` dão 1,44 m (soldier) e 1,45 m (military/thug2/urban); a velocidade registrada é 7,22 m/s e o clipe é `run_f` nas três tomadas.
- **Muzzle:** `3_fire` registra `flash: false` porque o clarão dura 0,045–0,07 s; `3b_muzzle` acende o flash e desenha o quadro, com `visible: true` nas quatro skins. É uma captura congelada, como o H declara.
- **GLB × cena:** 319.512 tris / 96 draws é o orçamento do GLB; a cena em jogo registra 842.856/330 no `testes_H/favela.json` e 912.288/370 na minha execução, pois inclui bots, sombras e o restante da cena. Não é uma violação do limite do mapa.
- **Portas:** o total de 70 é o de `door_records` do QA; o `audit.json` continua em 68. O H não deve ser lido como “o audit foi reconciliado”.
- **CB750:** a moto está perto do Uno no enquadramento, mas as duas rodas e o garfo estão conectados; o defeito da G (roda solta) não aparece.

---

## Limitações do teste

1. **SwiftShader:** as capturas de jogo usam renderização por software; o HUD mostra 10–13 FPS. Isso é esperado e **não** foi usado para julgar performance. A medição real é o `bench_hw.json` da GPU, que eu apenas conferi, não reexecutei.
2. **Uma bateria nova:** por instrução, rodei uma única bateria completa de animação (Urban, porta 9251). Soldier, Military e Thug 2 foram auditados pelos relatórios/PNGs existentes, não reexecutados.
3. **Granada, arremesso e órbita:** não reexecutei `cdp_throw.mjs`, `cdp_grenade.mjs` ou `cdp_orbit.mjs`; verifiquei os `report.json` e as imagens oficiais. A única execução nova de navegador foi `cdp_favela.mjs` e a bateria Urban.
4. **Inspeção visual:** a verificação de mão, fumaça e fios é visual/manual, com crops 2×/3×; não fiz inspeção óssea do rig nem análise de colisão quadro a quadro.
5. **Antes/depois dos spawns:** confirmei os yaws atuais e o still H; não recriei o estado antigo da G para medir a parede a 3–5 m.
6. **Chrome:** os scripts encerraram os processos headless que abriram; não deixei Chrome órfão nas portas 9250/9251.
7. **Sem rebuild/freeze:** não rodei `build_map.py`, `export_game.py` nem `freeze_critique.py`, conforme as regras.

---

## Comandos principais executados

```powershell
cd "C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"

# carregamento/spawn independente
$env:FAVELA_BROWSER_SHOT='renders/favela/testes_H_revisao/favela.png'
$env:FAVELA_TEAM='att'
$env:CDP_PORT='9250'
node tools/cdp_favela.mjs

# bateria nova de animação (Urban)
$env:FAVELA_SKIN='urban'
$env:FAVELA_TEAM='def'
$env:ANIM_OUT='renders/favela/testes_H_revisao/anim_urban'
$env:CDP_PORT='9251'
node tools/cdp_anim.mjs

# hashes, GLB, JSONs e dimensões
Get-FileHash assets/maps/favela.glb -Algorithm SHA256
node -e "parse do chunk JSON do GLB"
python -c "PIL: dimensões, crops e hashes dos PNGs"
```

**Saídas novas:** `renders/favela/testes_H_revisao/favela.png` + `.json`, `cdp_favela_stdout.txt`, `anim_urban/` + `report.json`, `cdp_anim_urban_stdout.txt`, crops de mão/CB750/granada/fios.

---

## Resumo de 5 linhas

1. **PASS com ressalvas:** 22 verificações, 19 PASS, 3 WARN, 0 FAIL de produto, 0 bloqueadores.
2. Os quatro bloqueadores da G estão corrigidos: mão fechada nas skins nítidas, mirante com parapeito/Cristo, CB750 inteira e granada com arremesso/explosão legíveis.
3. O carregamento independente mostra FAVELA, console/rede limpos e a rua à frente; a bateria Urban mostra 1,45 m, `run_f`, muzzle e zero erros.
4. O H não é um PASS limpo: a prova de G-01 no soldier está obstruída, os fios do topo esquerdo da praça ainda terminam no ar e o `audit.json` continua com 68 portas contra 70 do QA.
5. Nenhum bloqueador novo; as três ressalvas são de evidência/documentação ou de um item alto (fios), não de produto.
