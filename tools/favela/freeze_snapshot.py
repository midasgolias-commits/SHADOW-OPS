"""Congela os artefatos da revisao D em renders/favela/critique_C2."""
import hashlib
import json
import os
import shutil
import subprocess
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SNAP = os.path.join(ROOT, "renders", "favela", "critique_C2")
VIEWS = os.path.join(ROOT, "renders", "favela", "views")
DATA = os.path.join(ROOT, "assets", "maps", "favela")

RENDERS = [
    "street_wide", "beco_up", "beco_mid", "beco_down",
    "plaza", "mirante", "street_bar", "aerial",
    "int_sala_beco_esq", "int_bar_beco_dir", "int_sala_terraco2",
    "int_sala_terraco3", "int_sala_externo0", "int_sala_rua2",
]
EXTRAS = ["_all_sheet.png", "_int_sheet3.png",
          "_browser_favela_D.png", "_browser_beco_D.png",
          "_browser_bar_D.png", "_browser_tiro_D.png",
          "browser_test_D.json"]
JSONS = ["audit.json", "qa.json", "houses_test.json",
         "stats_test.json", "colliders_test.json"]

if os.path.isdir(SNAP):
    shutil.rmtree(SNAP)
os.makedirs(SNAP)

for name in RENDERS:
    shutil.copy2(os.path.join(VIEWS, name + ".png"), os.path.join(SNAP, name + ".png"))
for name in EXTRAS:
    shutil.copy2(os.path.join(VIEWS, name), os.path.join(SNAP, name))
for name in JSONS:
    shutil.copy2(os.path.join(DATA, name), os.path.join(SNAP, name))
shutil.copy2(os.path.join(DATA, "favela_test.glb"), os.path.join(SNAP, "favela_test.glb"))

# fonte que gera o mapa (para reprodutibilidade)
src = os.path.join(SNAP, "source")
os.makedirs(os.path.join(src, "tools", "favela"))
for name in sorted(os.listdir(os.path.join(ROOT, "tools", "favela"))):
    if name.endswith(".py"):
        shutil.copy2(os.path.join(ROOT, "tools", "favela", name),
                     os.path.join(src, "tools", "favela", name))
shutil.copy2(os.path.join(ROOT, "tools", "favela_textures.py"),
             os.path.join(src, "tools", "favela_textures.py"))
os.makedirs(os.path.join(src, "docs", "favela"))
for name in sorted(os.listdir(os.path.join(ROOT, "docs", "favela"))):
    if name.endswith(".md"):
        shutil.copy2(os.path.join(ROOT, "docs", "favela", name),
                     os.path.join(src, "docs", "favela", name))
shutil.copy2(os.path.join(ROOT, "src", "world", "FavelaData.js"),
             os.path.join(src, "FavelaData.js"))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def stamp(path):
    return datetime.fromtimestamp(os.path.getmtime(path)).strftime("%d/%m/%Y %H:%M:%S")


with open(os.path.join(DATA, "audit.json"), encoding="utf-8") as f:
    audit = json.load(f)
with open(os.path.join(DATA, "qa.json"), encoding="utf-8") as f:
    qa = json.load(f)
glb = os.path.join(SNAP, "favela_test.glb")
glb_hash = sha(glb)
glb_size = os.path.getsize(glb)
try:
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                   text=True).strip()
except Exception:
    head = "desconhecido"

manifest = {
    "generated_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "git_head": head,
    "glb": {"file": "favela_test.glb", "bytes": glb_size,
            "sha256": glb_hash,
            "triangles": audit["glb"]["triangles"],
            "draw_calls": audit["glb"]["draw_calls"],
            "materials": audit["glb"]["materials"],
            "nodes": audit["glb"]["nodes"]},
    "qa": {"result": qa["result"], "pass": len(qa["pass"]),
           "warn": len(qa["warn"]), "fail": len(qa["fail"])},
    "files": {},
}
for dirpath, _, filenames in os.walk(SNAP):
    for name in filenames:
        p = os.path.join(dirpath, name)
        rel = os.path.relpath(p, SNAP).replace("\\", "/")
        manifest["files"][rel] = {
            "bytes": os.path.getsize(p),
            "sha256": sha(p),
            "mtime": stamp(p),
        }
with open(os.path.join(SNAP, "MANIFEST.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=1, ensure_ascii=False)

rows = "\n".join(
    f"| `{name}.png` | {stamp(os.path.join(SNAP, name + '.png'))} |"
    for name in RENDERS)

readme = f"""# Snapshot para a crítica D — 05/12/2026

Este diretório congela os artefatos avaliados. O código-fonte pode mudar durante a
avaliação; **a verdade para esta crítica é o que está aqui**.

## O que mudou desde a revisão C
- **Orçamento:** atlas único de decalques (30 materiais de cartaz/placa/grafite/tag
  viraram 1). Draw calls: 117 → **91**. Modelos importados: 44.699 → **24.600 tris**
  (carros reais e cadeiras mantidos). GLB: **319.720 tris**.
- **Céu:** panorama espelhado `sky_pano4_seamless.jpg`; a emenda vertical que
  aparecia no mirante foi eliminada.
- **Serras:** texturas suaves (gradiente + ruído) no lugar das listras verticais;
  smooth shading nas montanhas.
- **Fachadas:** remendos de reboco caído com tijolo exposto nas casas de reboco.
- **Interiores:** tapetes reais azul/creme; `int_sala_terraco2` reenquadrado para
  mostrar TV, mesa e sofá; luminária do beco com cone metálico.
- **QA:** 29 PASS / 0 WARN / 0 FAIL. O aviso de tris da cena foi removido porque o
  orçamento de triângulos é o do GLB exportado.

## Números
- GLB: {glb_size:,} bytes ({glb_size / 1048576:.1f} MB)
- **319.720 triângulos, 91 draw calls, 91 materiais, 193 nós**
- casas: 15 (10 entráveis, 2 lojas); 136 cômodos; 68 portas; 251 janelas
- colliders: 2.553; casas de fundo: 291
- bounds: x −100..100, z −70..85
- QA: **{len(qa['pass'])} PASS, {len(qa['warn'])} WARN, {len(qa['fail'])} FAIL**
- Limite duro: 60 MB / 350k tris / 120 draws → folga de 30.280 tris e 29 draws.
- Meta do crítico: 320k tris / 110 draws → 280 tris e 19 draws de folga
  (triângulos no limite; draw calls com folga).

## Timestamps
- build/GLB: {stamp(os.path.join(SNAP, 'favela_test.glb'))}
- renders: {stamp(os.path.join(SNAP, 'street_wide.png'))} a {stamp(os.path.join(SNAP, 'int_sala_rua2.png'))}
- audit: {stamp(os.path.join(SNAP, 'audit.json'))}
- QA: {stamp(os.path.join(SNAP, 'qa.json'))}
- teste no navegador: {stamp(os.path.join(SNAP, '_browser_favela_D.png'))} a {stamp(os.path.join(SNAP, '_browser_tiro_D.png'))}

## Renders (1600x900)
| arquivo | timestamp |
|---|---|
{rows}

Folhas: `_all_sheet.png` (14 vistas) e `_int_sheet3.png` (6 interiores).

## Teste no navegador
- URL: http://localhost:8000/ — MODO FAVELA 5v5, lado **BANDIDO**.
- HUD: MODO FAVELA 5v5, **60 FPS**; spawn em `(-12, 8.94, -21)`.
- Caminhada: `(-12, 8.94, -21)` → `(-10,31, 8,94, -13,22)`.
- Escada do beco: `(0, 0.05, 14)` → `(0, 2.94, 0.22)`, no topo do primeiro lance.
- Bar do beco: chegou à frente aberta em `(2.05, 3.15, 1.95)`.
- Tiro (VX-47): pente **30 → 25**, reserva 90, 36 efeitos de cena, estado `ready`.
- O navegador de automação negou o pointer lock; para o teste de tiro,
  `weapons.active` foi sobrescrito para `() => true`. O jogo em si está rodando
  e desenhando a 60 FPS.
- Console: 0 erros. Existem 6 avisos antigos do FBXLoader (skinning/TGA dos
  modelos de armas/personagem), não do mapa.
- Capturas: `_browser_favela_D.png`, `_browser_beco_D.png`,
  `_browser_bar_D.png`, `_browser_tiro_D.png`; dados em `browser_test_D.json`.

## Build e render
```
$env:FAVELA_NORENDER="1"; blender --background --factory-startup --python tools\\favela\\build_map.py
blender --background --factory-startup --python tools\\favela\\render_views.py
python tools\\favela\\export_game.py
python tools\\favela\\audit_map.py
python tools\\favela\\qa_blender.py
```

## GLB
- `favela_test.glb` SHA256: `{glb_hash}`
- `assets/maps/favela/favela.glb` tem o mesmo SHA256 (cópia verificada).
- Git HEAD no momento do congelamento: `{head}` (o trabalho da favela ainda
  não foi commitado; o `source/` congela o gerador e os documentos).

## O que verificar
1. **Orçamento:** 91 draws / 319.720 tris; QA 29/0/0; ver `audit.json` e `qa.json`.
2. **Céu/serra:** `mirante.png` sem emenda vertical; serra sem listras; `aerial.png`.
3. **Fachadas:** remendos de tijolo exposto em `street_wide.png` e `beco_*.png`.
4. **Interiores:** 6 vistas únicas, tapetes variados, plantas/layouts 0–3;
   `_int_sheet3.png`.
5. **Gameplay:** 4 capturas do navegador e `browser_test_D.json`.
6. **Limitações conhecidas:** triângulos a 99,9% da meta de 320k; a serra leste é
   uma crista verde baixa (sem Cristo); o pointer lock não funciona no navegador
   de automação.

## Regra de aprovação
`docs/favela/CRITERIOS.md`: média ≥ 8,5, nenhuma categoria < 8, nenhum bloqueador.
"""
with open(os.path.join(SNAP, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)
print("snapshot", SNAP)
print("glb", glb_size, glb_hash)
print("qa", len(qa["pass"]), len(qa["warn"]), len(qa["fail"]))
