#!/usr/bin/env python3
"""Gera os assets do Nova Launcher a partir do catálogo do site.

- launcher/catalogo.json  (meta + itens, lido pelo app)
- launcher/ui/img/texturas/*.png|webp (miniaturas das texturas)
- launcher/ui/fonts/*.woff2 (Inter, Space Grotesk e JetBrains Mono)

Uso: python launcher/tools/gerar_assets.py
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parents[2]
LAUNCHER = RAIZ / "launcher"
UI = LAUNCHER / "ui"
TEXTURAS_UI = UI / "img" / "texturas"
FONTES_UI = UI / "fonts"
DADOS = RAIZ / "js" / "dados.js"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
FONTES = {
    "inter-400.woff2": "https://fonts.googleapis.com/css2?family=Inter:wght@400&display=swap",
    "inter-600.woff2": "https://fonts.googleapis.com/css2?family=Inter:wght@600&display=swap",
    "space-grotesk-700.woff2": "https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@700&display=swap",
    "jetbrains-mono-400.woff2": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400&display=swap",
}


def carregar_catalogo() -> dict:
    texto = DADOS.read_text(encoding="utf-8")
    return json.loads(texto[texto.index("{"): texto.rindex("}") + 1])


def gerar_catalogo(dados: dict) -> None:
    destino = LAUNCHER / "catalogo.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(dados, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"catalogo.json: {destino.stat().st_size} bytes | {len(dados['mods'])} itens")


def copiar_texturas(dados: dict) -> None:
    TEXTURAS_UI.mkdir(parents=True, exist_ok=True)
    copiadas = 0
    baixadas = 0
    for item in dados["mods"]:
        if item.get("cat") != "texturas":
            continue
        icone = item.get("icon") or ""
        if icone.startswith("img/texturas/"):
            origem = RAIZ / icone
            if origem.exists():
                shutil.copy2(origem, TEXTURAS_UI / origem.name)
                copiadas += 1
        elif icone.startswith("http") and item.get("projectId"):
            destino = TEXTURAS_UI / f"{item['projectId']}.webp"
            if destino.exists() and destino.stat().st_size > 500:
                baixadas += 1
                continue
            try:
                r = requests.get(icone, headers={"User-Agent": UA}, timeout=30)
                r.raise_for_status()
                if len(r.content) > 500:
                    destino.write_bytes(r.content)
                    baixadas += 1
            except Exception as e:
                print(f"aviso: falha ao baixar icone {item.get('id')}: {e}")
    print(f"texturas: {copiadas} copiadas + {baixadas} baixadas do Modrinth")


def baixar_fontes() -> None:
    FONTES_UI.mkdir(parents=True, exist_ok=True)
    ok = 0
    for nome, url in FONTES.items():
        destino = FONTES_UI / nome
        if destino.exists() and destino.stat().st_size > 5000:
            ok += 1
            continue
        try:
            css = requests.get(url, headers={"User-Agent": UA}, timeout=30).text
            blocos = re.findall(r"/\*\s*([a-z-]+)\s*\*/\s*@font-face\s*\{([^}]+)\}", css)
            bloco = next((corpo for rotulo, corpo in blocos if rotulo == "latin"), None)
            if not bloco:
                bloco = blocos[-1][1] if blocos else css
            m = re.search(r"url\((https://[^)]+\.woff2)\)", bloco)
            if not m:
                raise RuntimeError("URL woff2 nao encontrada no CSS")
            r = requests.get(m.group(1), headers={"User-Agent": UA}, timeout=30)
            r.raise_for_status()
            if len(r.content) < 5000:
                raise RuntimeError(f"woff2 pequeno ({len(r.content)} bytes)")
            destino.write_bytes(r.content)
            ok += 1
        except Exception as e:
            print(f"aviso: falha ao baixar fonte {nome}: {e}")
    print(f"fontes: {ok}/{len(FONTES)} disponiveis")


def main() -> int:
    dados = carregar_catalogo()
    gerar_catalogo(dados)
    copiar_texturas(dados)
    baixar_fontes()
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
