"""Baixa texturas CC0 do Poly Haven para o mapa FAVELA.

Uso:
    python tools/favela_textures.py

Salva em assets/maps/favela/textures/<id>/<mapa>.jpg e atualiza
assets/maps/favela/CREDITOS.md. Nada aqui e' rip de jogo: tudo CC0.

Estrutura da API do Poly Haven:
    files[<Mapa>][<Resolucao>]["jpg"|"png"]["url"]
ex.: files["Diffuse"]["1k"]["jpg"]["url"]
"""
import json
import os
import urllib.request

API = "https://api.polyhaven.com"
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "assets", "maps", "favela")
TEX = os.path.join(ROOT, "textures")

ASSETS = [
    "brick_wall_001",
    "brick_wall_02",
    "damaged_plaster",
    "blue_plaster_weathered",
    "concrete_block_wall",
    "concrete_block_wall_02",
    "concrete_wall_006",
    "concrete_floor_worn_001",
    "asphalt_03",
    "brown_mud_02",
    "clay_roof_tiles_02",
    "corrugated_iron_02",
    "corrugated_iron_03",
    "painted_metal_shutter",
    "painted_plaster_wall",
    "peeling_painted_wall",
    "wood_planks",
    "rust_coarse_01",
    "green_metal_rust",
    "roof_tiles",
]

# mapa da API -> nome local
WANT = {
    "Diffuse": "diffuse",
    "nor_gl": "normal",
    "Rough": "rough",
    "AO": "ao",
}

RES = "1k"


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "shadow-ops-map/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "shadow-ops-map/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())


def pick_format(node):
    """Prefere jpg, cai para png."""
    if not isinstance(node, dict):
        return None
    for fmt in ("jpg", "png"):
        if fmt in node and isinstance(node[fmt], dict) and node[fmt].get("url"):
            return node[fmt]["url"]
    return None


def main():
    os.makedirs(TEX, exist_ok=True)
    credits = []
    for asset in ASSETS:
        try:
            files = get_json(f"{API}/files/{asset}")
        except Exception as e:
            print("SKIP", asset, e)
            continue
        outdir = os.path.join(TEX, asset)
        os.makedirs(outdir, exist_ok=True)
        got = []
        for api_key, local_name in WANT.items():
            node = files.get(api_key)
            if not isinstance(node, dict):
                continue
            res_node = node.get(RES)
            if not isinstance(res_node, dict):
                # tenta a maior resolucao disponivel
                res_keys = [k for k in node if k.endswith("k")]
                if not res_keys:
                    continue
                res_node = node.get(sorted(res_keys)[0])
            url = pick_format(res_node)
            if not url:
                continue
            ext = os.path.splitext(url.split("?")[0])[1] or ".jpg"
            dest = os.path.join(outdir, local_name + ext)
            if os.path.exists(dest) and os.path.getsize(dest) > 1000:
                got.append(local_name)
                continue
            try:
                download(url, dest)
                got.append(local_name)
                print("ok", asset, local_name, os.path.getsize(dest))
            except Exception as e:
                print("fail", asset, local_name, e)
        credits.append((asset, RES, sorted(set(got))))
    with open(os.path.join(ROOT, "CREDITOS.md"), "w", encoding="utf-8") as f:
        f.write("# Creditos - texturas do mapa FAVELA\n\n")
        f.write("Todas as texturas sao do [Poly Haven](https://polyhaven.com), licenca **CC0**.\n")
        f.write(f"Baixadas em resolucao {RES} (cor, normal, rugosidade e AO quando existir).\n\n")
        f.write("| Textura | Resolucao | Mapas | Link |\n|---|---|---|---|\n")
        for asset, res, got in credits:
            f.write(f"| `{asset}` | {res} | {', '.join(got)} | https://polyhaven.com/a/{asset} |\n")
    print("done", len(credits))


if __name__ == "__main__":
    main()
