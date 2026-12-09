---
name: favela-critic
description: "Audita o mapa FAVELA (renders, GLB, colisão) contra os vídeos e a rubrica; reprova erros visuais e técnicos. Use antes de entregar qualquer etapa do mapa."
argument-hint: "[--renders pasta] [--ref pasta]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash, Write
model: sonnet
---

# Favela Critic

## 1. Carregar a verdade

Leia, nesta ordem:
1. `docs/favela/REFERENCIAS.md`
2. `docs/favela/CRITERIOS.md`
3. `PROXIMA-SESSAO.md` (regras do dono)

Liste os renders disponíveis:
```bash
ls renders/favela/*.png
```
Se não houver renders, **reprove imediatamente** com “sem evidência visual”.

## 2. Abrir os renders e as referências

Use a ferramenta de imagem para ver, no mínimo:
- `renders/favela/overview.png` × `sheets/SUG/sheet_04.jpg` (silhueta/densidade)
- `renders/favela/street.png` × `sheets/SUG/sheet_10.jpg` (rua principal)
- `renders/favela/beco.png` × `sheets/SUG/sheet_07.jpg` (escadaria/grafite)
- `renders/favela/interior.png` × frame de interior (se existir)
- `renders/favela/mirante.png` × `sheets/OSX` (vista geral)

Para cada par, anote 3 semelhanças e 3 diferenças concretas.

## 3. Rodar a auditoria automática

Dentro do Blender:
```bash
blender --background assets/maps/favela/favela.blend --python tools/favela/audit_map.py
```
Ou, se só houver GLB:
```bash
python tools/favela/audit_glb.py assets/maps/favela/favela.glb
```
Leia `audit.json` e confira os limites da rubrica.

## 4. Medir no jogo (quando integrado)

```bash
python tools/server.py 8000
```
Abra `http://127.0.0.1:8000`, escolha FAVELA, entre, ande, suba escada, entre em casa.
Capture screenshot e console. Qualquer erro no console = bloqueador.

## 5. Escrever o veredito

Crie `docs/favela/CRITICA-AAAA-MM-DD.md` no formato da rubrica. Seja específico:
- ID do defeito, severidade (`BLOQUEADOR`, `ALTO`, `MÉDIO`, `BAIXO`)
- objeto/arquivo e coordenada
- correção exigida (medida, material, posição)

## 6. Regra de ouro

Não aprove “quase”. O dono pediu **igual aos vídeos**. Se a média for 8,4, reprove e diga
exatamente o que falta para 8,5+. Se um bloqueador existir, reprove mesmo com média 9,9.
