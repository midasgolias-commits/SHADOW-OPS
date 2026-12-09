# Créditos — modelos 3D do mapa FAVELA

Todos os modelos abaixo são usados **somente** no mapa `favela`. Nada de
`assets/pubg` ou `arena` entra neste mapa.

## Veículos e cadeira

| Arquivo | Modelo | Autor | Licença | Fonte | O que foi alterado |
|---|---|---|---|---|---|
| `fiat_uno.glb` | LowPoly_Fiat Uno (Da Firma) | Sollari | CC-BY-4.0 | https://sketchfab.com/3d-models/lowpoly-fiat-uno-da-firma-03b9e77233dd480086174998e2fbb04c | Decimado para ~1,15 mil tris; textura assada em cor por vértice; juntado no mesh `imported_vehicles` (1 material, 1 draw call). |
| `vw_kombi.glb` | VW Kombi 1969 LowPoly | Scuderia Morello | CC-BY-4.0 | https://sketchfab.com/3d-models/vw-kombi-1969-lowpoly-f6a7b54ec6d24d8e95992f68be6c930c | Decimado para ~2,5 mil tris; textura assada em cor por vértice; juntado em `imported_vehicles`. |
| `vw_fusca.glb` | Beetle/Fusca (Version 1) | soujagah | CC-BY-4.0 | https://sketchfab.com/3d-models/beetlefusca-version-1-cb6e82e73386448fb3b4e2dd25255a5e | Decimado para ~3,9 mil tris; girado 180°; textura assada em cor por vértice; juntado em `imported_vehicles`. |
| `chevette.glb` | Chevrolet Chevette sl 76 | Laerte.Hubaleque | CC-BY-4.0 | https://sketchfab.com/3d-models/chevrolet-chevette-sl-76-2322139894c545b6838000f08d853662 | Decimado para ~4,6 mil tris; textura assada em cor por vértice; juntado em `imported_vehicles`. |
| `cb750.glb` | Honda CB 750 F Super Sport 1970 | Alex.Ka. | CC-BY-4.0 | https://sketchfab.com/3d-models/honda-cb-750-f-super-sport-1970-f121301624174b179ca4d50158797b03 | Decimado para ~3,0 mil tris; textura assada em cor por vértice; juntado em `imported_vehicles`. |
| `monobloc/monobloc.gltf` | Plastic Monobloc Chair 01 | Poly Haven | CC0 | https://polyhaven.com/a/plastic_monobloc_chair_01 | Decimado para ~600 tris; textura assada em cor por vértice; instâncias usadas no bar, na praça e nas mesas. |
| `christ/christ.glb` | Christ The Redeemer | Creazilla.com (Michael) | Creazilla Open License | https://creazilla.com/media/3d-model/3132/christ-the-redeemer | High-poly de 186.966 faces decimado para 13.998 tris; normalizado para 30 m de altura e 28,8 m de envergadura; material de pedra-sabão; mesh separado `imported_christ`. |

> CC-BY-4.0: <https://creativecommons.org/licenses/by/4.0/> — os créditos acima
> são a atribuição exigida pela licença.
> CC0: <https://creativecommons.org/publicdomain/zero/1.0/>.
> Creazilla Open License: uso pessoal e comercial livre; **redistribuição exige
> crédito a Creazilla.com e o link da página do modelo**. O Cristo é
> redistribuído apenas embutido no mapa, nunca como arquivo isolado.

## Cristo Redentor (asset importado)

- **Arquivo final:** `assets/maps/favela/models/src/christ/christ.glb`
  (fonte high-poly + `license.txt` + `source.txt` na mesma pasta).
- **Origem:** Creazilla, modelo 3132, “Christ The Redeemer”, de Michael.
- **Licença:** Creazilla Open License — livre para uso comercial; sem
  atribuição no uso, mas com crédito obrigatório na redistribuição.
- **Escala:** 30 m de altura (estátua real) e 28,8 m de envergadura; pedestal de
  8,3 m. A base fica em z=0 e o centro em X/Y.
- **Posição no mapa:** crista leste, `x=181, y=20, z=14` (pedestal) + estátua no
  topo; frente voltada para −X, ou seja, para o núcleo da favela.
- **Testes feitos:** render close-up `renders/favela/christ_test_14k/`
  (frente, costas, lados e iso), `mirante_cristo` e `aerial` do mapa; rotação,
  altura, envergadura e contato com o pedestal conferidos.
- **Orçamento:** 13.998 tris e 1 draw call; substituiu a estátua procedural.

## Como os modelos entram no jogo

- `tools/favela/models.py` carrega os GLBs, aplica escala pelo comprimento real
  (Uno 3,65 m; Kombi 4,30 m; Fusca 4,00 m; Chevette 4,15 m; CB750 2,10 m;
  cadeira 0,63 m) ou pela altura (Cristo 30 m), decima e assa a cor de cada
  material em `COLOR_0`.
- Todos os veículos e cadeiras viram **um único mesh** `imported_vehicles` com
  um material `imported_vc`; o Cristo vira **um mesh separado**
  `imported_christ` com material `imported_stone`. São 2 draw calls no total.
- Cada instância recebe collider AABB com a tag `car` (veículos) ou `wood`
  (cadeiras). O Cristo fica fora da área jogável e não recebe collider.
- Escala, eixo de frente e contato com o chão de cada modelo foram conferidos
  em renders dentro do mapa; o Cristo foi testado também em close-up.

## Texturas

As texturas de parede, piso, telhado, metal e madeira são do
[Poly Haven](https://polyhaven.com), licença **CC0**. A lista completa, com
resolução e link de cada uma, está em
`assets/maps/favela/CREDITOS.md`.

## Céu, serra e folhagens

- `sky_pano4.jpg`: panorama equirretangular gerado por
  `tools/favela/make_sky.py` (sem material de terceiros).
- `mountain_near.png`, `mountain_far.png`, `mountain_east.png`: gerados por
  `tools/favela/make_mountains.py`.
- Folhagens (`leaf_palm.png`, `leaf_banana.png`, `leaf_broad.png`, `ivy.png`,
  `grass_tuft.png`): geradas por `tools/favela/make_foliage.py`.
- Graffiti, cartazes, placas e atlas de janelas: gerados por
  `tools/favela/make_tints.py`, `tools/favela/make_windows.py` e
  `tools/favela/core.py`.
- `window_day.png`: vista diurna das janelas vista de dentro, gerada por
  `tools/favela/make_window_day.py` (sem material de terceiros).
