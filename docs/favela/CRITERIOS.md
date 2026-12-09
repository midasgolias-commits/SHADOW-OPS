# Critérios de aceitação — mapa FAVELA

Rubrica usada pelo agente `favela-critic`. Nota de 0 a 10 por categoria.
**Aprovação:** média ≥ 8,5, nenhuma categoria < 8 e nenhum bloqueador.

## Bloqueadores (reprovam na hora)

- [ ] Casa marcada como entrável sem porta jogável (vão ≥ 0,9 × 2,1 m) ou com interior inacabado.
- [ ] Escada com espelho > 0,20 m ou piso < 0,24 m; degrau flutuando; corrimão atravessando o corpo.
- [ ] Objeto flutuando (> 5 cm acima do apoio), casa enterrada (> 10 cm) ou telhado atravessando parede.
- [ ] Z-fighting visível em paredes/piso; faces pretas ou normais invertidas.
- [ ] Textura esticada (tijolo > 2× o tamanho real), material liso/cartoon ou cor neon.
- [ ] Spawn preso, rua sem saída não intencional, colisão faltando em parede/piso.
- [ ] GLB > 60 MB; > 350 mil triângulos; > 120 draw calls no mapa.
- [ ] 3 ou mais casas idênticas lado a lado (repetição óbvia).
- [ ] Beco principal sem escada/muro/vegetação; rua principal sem lojas/carros/fios.

## 1. Silhueta e densidade (peso 20)

- [ ] 80–140 casas visíveis; alturas variando 6–11 m; lajes em ~85%.
- [ ] Caixas d'água em ≥ 50% das lajes; antenas/pratos em ≥ 30%.
- [ ] Fios cruzando os becos em ≥ 70% dos vãos; postes a cada 20–30 m.
- [ ] Topografia de morro: pelo menos 20 m de desnível; ruas em níveis diferentes.
- [ ] Nenhum “quarteirão” regular; fachadas desalinhadas em 0,2–1,5 m.
- [ ] Vista de longe lê como favela (não como vila planejada).

## 2. Ruas e becos (peso 20)

- [ ] Rua principal 7–9 m, calçada 1,2–1,8 m, meio-fio verde.
- [ ] Becos 1,5–4 m; 60% com escadaria; muros de contenção dos dois lados.
- [ ] Escadaria: espelho 0,17–0,19 m, piso 0,26–0,30 m, largura ≥ 1,2 m.
- [ ] Grafite em ≥ 6 muros; rocha exposta em ≥ 2 trechos.
- [ ] Percursos conectados: rua → beco → patamar → rua de cima (sem becos órfãos).
- [ ] Sombra e contraluz nos becos; nada de corredor reto infinito.

## 3. Materiais (peso 20)

- [ ] Tijolo com escala real (tijolo ~0,23 × 0,11 m); juntas visíveis.
- [ ] Reboco descascado em ≥ 40% das fachadas, revelando tijolo.
- [ ] Concreto manchado (umidade, ferrugem) em muros/lajes.
- [ ] Metal ondulado enferrujado nos telhados; telha cerâmica nas casas antigas.
- [ ] Madeira desgastada em portas, caixotes, telhados simples.
- [ ] Piso de rua com asfalto gasto, remendos, terra vermelha nas beiradas.
- [ ] Nenhuma textura repetida de forma óbvia em 3 casas seguidas.

## 4. Cores e luz (peso 15)

- [ ] Paleta da bíblia (70% terra/concreto, 25% pastel, 5% cor).
- [ ] Sol quente baixo (25–35°), sombras frias longas, névoa quente.
- [ ] Céu com bruma no horizonte, não azul chapado.
- [ ] Nenhum roxo/ciano neon; nenhuma parede RGB pura.
- [ ] Contraste: becos escuros, paredes iluminadas estouradas sem perder detalhe.

## 5. Detalhes e vida (peso 15)

- [ ] ≥ 8 carros/motos velhos; ≥ 12 pilhas de pneus; ≥ 20 botijões/caixas.
- [ ] Roupas em varal em ≥ 10 lajes; vasos/plantas em ≥ 15.
- [ ] Bananeiras/palmeiras/mangueiras: ≥ 30 árvores; mato em encostas e valão.
- [ ] Lixo/entulho em esquinas e terrenos vazios (sem exagero).
- [ ] Grafite/tags/murais em muros e fachadas.
- [ ] Interiores: móveis simples, TV, geladeira, cama, mesa — ≥ 6 casas mobiliadas.

## 6. Jogabilidade e técnica (peso 10)

- [ ] ≥ 10 casas entráveis, com porta, piso, teto, janelas e escada quando 2+ andares.
- [ ] Colisão cobre 100% de paredes, pisos, escadas e muros.
- [ ] Spawns e pontos de captura A/B em piso válido, com folga ≥ 2 m.
- [ ] GLB < 60 MB; triângulos < 350k; draw calls < 120.
- [ ] Sem z-fighting, objetos flutuando, buracos ou texturas faltando.
- [ ] Testado no jogo: carrega, anda, sobe escada, entra em casa, atira.

## Evidências obrigatórias

- 6 renders: geral aérea, rua principal, beco central, escadaria, interior, mirante.
- 3 frames de referência equivalentes por render.
- `audit.json` gerado por `tools/favela/audit_map.py` (contagens, bounds, colisão).
- Teste no navegador com screenshot e console limpo.

## Formato do veredito

```
VEREDITO: APROVADO | REPROVADO
Média: X,X
Silhueta X | Ruas X | Materiais X | Cores X | Detalhes X | Técnica X
Bloqueadores: nenhum | [lista]
Defeitos: [ID, severidade, objeto, correção]
```
