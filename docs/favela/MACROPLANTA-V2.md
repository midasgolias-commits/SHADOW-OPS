# FAVELA — macroplanta V2 (reconstrução)

Status: 07/12/2026. Geometria fechada; QA de rotas (38 PASS) e navegação
(26 PASS) passou no build final. As cinco lojas abertas foram revalidadas em
jogo depois do passe visual (15 PASS: entrar, subir, andar no andar de cima e
descer). A V2 está pronta para o aceite; o mapa servido continua sendo o K até
a promoção. O K permanece intacto em `favela_test.blend` / `favela.glb`.

## O que as referências pedem

| Frame | O que fixar |
|---|---|
| `sug_0037` | escadaria íngreme entre paredes de tijolo/pedra, corrimão de tubo enferrujado, casas coladas |
| `sug_0055` / `sug_0059` | rua estreita no vale, casario 2–3 andares colado na calçada, serra/pedra dominando o fundo |
| `osx_0009` | praça com fonte de 3 níveis, faixa verde, prédios altos de esquina, tempo encoberto |
| `osx_0016` | lajes de tijolo com platibanda baixa, caixas d'água, barracos de madeira, telhados irregulares |
| `osx_0007` | Cristo pequeno no alto de um morro denso de casas, visto de baixo |

## Conceito

Uma encosta de favela em três patamares sobre a rua do vale. Cada patamar é uma
rua estreita (3 m) encostada nos fundos da fileira de baixo; a fileira de cima
sobe 3 m e a laje das casas de um pavimento vira o piso do beco seguinte.
É o "telhado-rua" da referência `osx_0016`, em vez de muro de contenção liso.

Corte (Blender: Y sobe para o norte, Z para cima; no jogo `z = -y`):

```
 z    Blender y        o que é
 33   83.8             coroamento verde + Cristo (escala .30)
 24   ~58..79          casario denso do morro (9 patamares)
 9    24..8            PRAÇA (fonte em y=17, café, loja leste, ruína)
 6    7.8..1.4         fileira 2 + beco 2
 3    -1.6..-7.6       fileira 1 + beco 1
 0    -10.6..-15.2     fileira 0 + calçada norte
 0    -17..-24         RUA (asfalto, 7 m)
 0    -24..-25.8       calçada sul
 0    -25.8..-33.8     fileira sul (lojas)
 .1   -33.8..-44       pátio dos atacantes
```

## Coordenadas fechadas (Blender)

- Rua: `x=-52..46`, `y=-24..-17`, z=0; calçadas de 1,8 m.
- Fileira 0: frente `y=-15.2`, fundo `-10.6`, z=0.
- Beco 1: `y=-10.6..-7.6`, z=3.
- Fileira 1: frente `y=-7.6`, fundo `-1.6`, z=3.
- Beco 2: `y=-1.6..1.4`, z=6.
- Fileira 2: frente `y=1.4`, fundo `y=7.8`, z=6.
- Praça: `x=-24..22`, `y=8..24`, z=9. Mirante leste: `x=22..32`,
  `y=18..24`, z=9, parapeito de 1,05 m.
- Escada A: `x=7.6..10.2`; lances `y=-15.2→-10.6`, `-7.6→-3.0`, `1.4→6.0`.
  O primeiro e o segundo lance sobem 3 m; o trecho `6.0..8.0` é laje plana.
- Flanco B: `x=-23.7..-21.5`, `-19.3..-17.1`, `-14.9..-12.7`; os becos entre
  os lances obrigam o zigue-zague.
- Fileira sul: frente `y=-25.8`, fundo `-33.8`, 2–3 andares, lojas.
- Pátio dos atacantes: `x=-20..20`, `y=-44..-33.8`, acesso pela passagem
  central `x=-4.4..4.4` entre as casas.
- Bounds de exportação: `x=-52..46`, `z=-44..44` (jogo `z=-y`).
- Cristo: `(0, 83.8, 35)`, `scale=.30`, `yaw=π`; base sobre o coroamento verde.
- Serra leste: camada próxima em `x=68` e camada distante em `x=100`; a mesma
  textura `mountain_east_detail.png` (mata + veios de rocha) nas duas camadas,
  com verde desbotado na distante; árvores de copa baixa na crista quebram a
  silhueta lisa (`P.mountain_trees`).
- 42 casas de fundo na encosta abaixo do mirante.

## Coordenadas no jogo (x, z, y)

- Rua: `z=17..24`; calçada norte `z=15.2..17`; calçada sul `z=24..25.8`.
- Beco 1 `z=7.6..10.6`, y=3; beco 2 `z=-1.4..1.6`, y=6; praça `z=-24..-8`, y=9.
- Site A: `(4.7, 16.1)`, y=0.14, `4.4 x 1.8` — calçada em frente à
  `loja_siteA`, entre o fusca de cobertura a oeste e a escada A a leste. O y é
  o piso visível da calçada: o decal do site precisa ficar acima da capa de
  6 cm do platform. O decal foi recuado para caber inteiro na calçada.
- Site B: `(6.2, -17.3)`, y=9 — praça, a leste da fonte (mesma regra do y).
- Spawns ataque: `z=36.3..37.4`, y=0.1, `x=-3.2..3.2`, todos dentro da boca da
  passagem e olhando para o portão (antes ficavam de cara para a parede dos
  fundos). O pátio ganhou pneus, caixas, lixo e caçamba nas laterais.
- Spawns defesa: `z=-22.5`, y=9, atrás da fonte.
- Fusca de cobertura do A: Blender `(-0.5, -18.25)`, jogo `(-0.5, 18.25)`,
  paralelo à guia (`yaw=π/2`).

## Rotas e fluxo

- **Ataque**: pátio (sul) → passagem central → rua → site A. Para o B, sobe a
  escada A ou o flanco B, atravessa beco 1, beco 2 e chega à praça.
- **Defesa**: nasce atrás da fonte; segura o B na praça e desce para contestar
  o A pela escada A ou pelo flanco B.
- **Rota principal**: rua → escada A → beco 1 → escada A → beco 2 → escada A
  → praça. Tiro longo e previsível, bom para sniper.
- **Rota de flanco**: rua → B1 → beco 1 (oeste) → B2 → beco 2 (oeste) → B3 →
  praça. Quebra a linha de tiro e passa pelos fundos do barracão.
- **Lajes**: beco 1 → laje 3 m; beco 2 → laje 6 m; praça → laje 9 m. Atalhos de
  um nível com platibanda e caixa d'água.
- **Cobertura**: fusca no A; fonte, bancos, ruína e loja leste no B.

## Casas entráveis (15)

`mercado_rua`, `loja_siteA`, `barracao_B`, `bar_rua`, `oficina`, `cafe_praca`,
`loja_norte`, `loja_praca`, `padaria`, `farmacia`, `mercado_leste`,
`casa_beco1`, `adega`, `mercado_sul`, `loja_sul`.

## Decisões de arte

- Carros paralelos à guia (referência `sug_0055`); o fusca do A fica encostado
  na calçada norte, a oeste da loja.
- Fonte maior (`r=3.0`) com manchas de limo; café em `concrete_red`; loja leste
  verde de 3 pavimentos; ruína de pedra de ~7 m com árvore no topo, em
  `concrete_form` / `cinder_gray` / `rock_dark`.
- Cristo pequeno e distante, no eixo da escada A, para não dominar a praça.
- Serras em duas camadas, com textura de mata e cicatrizes de rocha; nada de
  morro-muralha liso. A camada distante usa a mesma textura com tinta verde
  clara (antes era cinza e virava um domo liso) e recebe árvores na crista.
- Manchas de limo da praça são quads com a textura `stain_green`, não discos
  de folhagem lisa (que pareciam pastilhas verdes pintadas no chão).
- Letreiros: cada loja aberta usa o letreiro do seu tipo no `shop_front`; os
  letreiros extras de fachada (que repetiam nomes errados embaixo do toldo)
  foram removidos. Menus (`menu_1`) continuam nos bares.
- Lojas abertas: o vão da fachada cobre a largura da escada interna e o balcão
  recua para o lado oposto aos degraus (espelhado nas casas com escada a
  leste). O jogador entra andando, alinha com a escada e sobe sem salto. Antes
  o batente ficava a 10 cm do círculo do jogador e o balcão avançava sobre os
  degraus nas casas largas.
- Escada interna: a cabeça do jogador (1,80 m) passa raspando a laje; o vão do
  teto vai até a parede e termina na borda do último degrau. Cama, armário e baú
  do andar de cima ficavam pendurados nesse vão e travavam a subida — foram
  retirados (o andar de cima fica com banheiro, salinha da frente e corredor).
  A guarda do vão termina 1,25 m antes do topo, abrindo a saída para o corredor.
- O vão da laje agora encosta na parede: antes sobrava uma tira de 10 cm de piso
  em y=2,85 dentro do vão, e o raio do jogador (0,35 m) encostava nela — ele
  andava por cima da tira em vez de descer a escada. O último degrau também foi
  recuado (13 degraus nas casas de 4,6 m) para não entrar na parede dos fundos;
  antes o jogador parava espremido entre a laje do beco e essa parede e, ao
  apertar S, era empurrado para o outro lado dela.
- O muro de contenção do beco (embaixo da borda do patamar) tinha a face 4 cm
  atrás da parede do quarto dos fundos. O jogador parava encostado no muro, mas
  o círculo dele já entrava 4 cm na parede de cima; ao andar de lado, a colisão
  resolvia o eixo errado e o expulsava para dentro da casa vizinha. O muro agora
  tem a mesma face da parede (10,96 no jogo), então o jogador para 4 cm antes e
  anda de lado sem ser empurrado. O poste da farmácia saiu da frente da escada
  (x=13,4): ele bloqueava a entrada reta no eixo da escada em x=11,8.
- A parede da cozinha/banheiro fica sempre do lado oposto à escada; a planta 1
  espelhava o box para o lado dos degraus e a parede cortava a subida no meio.

### Passe visual de 07/12 (paredes vazias, becos e serra)

- O maior vazio das fachadas era um bug: `decal_x`/`decal_y` desenhavam a mancha
  8 mm à frente do **eixo** da parede. Com 18 cm de espessura, toda a umidade, as
  manchas sob janelas e os cartazes ficavam dentro do tijolo. Os helpers agora
  offsetam metade da espessura (`t=TE`; `t=TI` nas paredes internas) e a faixa de
  limo da base é recortada nos vãos das portas e lojas.
- O mesmo erro escondia o `back_dressing` dos becos (`ROW*_BACK + .012`): portas,
  janelas, ares-condicionados e toldos estavam 8 cm dentro do muro. As três
  fileiras agora usam a face real (`+.102`), então o beco 2 e a face da praça
  passam a ler como rua de fundos habitada.
- O grafite lateral estava em `w/2 + .005` (dentro da parede); foi para a face
  externa e ganhou um mural no andar de cima nas empenas cegas — é o que quebra
  as paredes brancas grandes vistas do mirante.
- O andar de cima das casas entráveis ganhou forro claro, luminária, cartaz com
  moldura, prateleira, interruptor e eletroduto. O teto preto dos stills era a
  laje crua sem forro.
- Tarps dos fundos: menos azul, mais cinza/ferrugem; 1,7 m de largura (era 2,0 m)
  e 38% de chance (era 50%).
- Serra: copas maiores (1,75–2,35) e troncos mais curtos; 76 + 68 árvores na
  crista (antes 54 + 58). A mata deixou de ler como eucalipto de haste fina.
- As casas de fundo ganharam janela e peitoril na lateral (o mirante enquadra
  as empenas de lado) e as lajes ganharam mancha/grafite nas empenas. O paredão
  branco em frente ao mirante agora tem janela em vez de face cega.

## Orçamento e QA

- Limite duro: 320k tris no GLB (rubrica 350k).
- Build atual: 298.320 tris no Blender; GLB com 260.126 tris, 35,9 MB,
  94 materiais, 2.347 colliders, 15 casas.
- `python tools/favela/qa_v2_routes.py` → 38 PASS · 0 WARN · 0 FAIL.
- `node tools/favela/qa_v2_nav.mjs` → 26 PASS · 0 FAIL (inclui as 9 escadas
  internas: 13 degraus nas cinco lojas da rua e 15 nas casas do outro lado).
- `node tools/favela/test_shop_climb.mjs` → 5/5 lojas abertas com 15 PASS
  (SUBIDA, ANDAR e DESCIDA; bar, mercado, padaria, farmácia e mercado leste).
  Revalidado em 07/12 no build de 298.320 tris. O teste segura W/S/A/D reais no
  `PlayerController`, sobe até y=2,85, anda para o lado oposto à parede da
  escada e volta a descer até a rua.

## Entregáveis e instalação

1. `tools/favela/layout_v2.py` — geometria.
2. `tools/favela/gen_mountain_tex.py` — textura da serra leste.
3. `favela_v2.glb`, `colliders_v2.json`, `stats_v2.json`, `favela_v2.blend`.
4. `python tools/favela/export_game.py --v2` → `src/world/FavelaDataV2.js`.
5. `python tools/favela/export_game.py --v2 --install` → grava `FavelaData.js`
   e copia o GLB para `assets/maps/favela.glb` (só no aceite).
6. Renders de conferência em `renders/favela/v2_check/`.
