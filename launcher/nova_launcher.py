#!/usr/bin/env python3
"""Nova Launcher — NOVA 1.8.9

Programa para Windows que analisa o PC, encontra as instâncias do Minecraft
(Forge 1.8.9), identifica as pastas mods/resourcepacks e oferece uma loja
para baixar os mods e texturas do catálogo direto para a instância escolhida.

Uso normal: execute NovaLauncher.exe (ou `python launcher/nova_launcher.py`).
Modos de teste: --selftest RELATORIO.json | --smoke RELATORIO.json [--smoke-espera S]
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
import time
import traceback
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from backend.analise import analisar_instancia  # noqa: E402
from backend.api import APP_NOME, APP_VERSAO, SITE_URL, Api, pasta_config  # noqa: E402
from backend.catalogo import Catalogo, base_dir  # noqa: E402
from backend.chaves import find_match  # noqa: E402
from backend.hardware import coletar_hardware  # noqa: E402
from backend.minecraft import detectar_instancias, escolher_inicial, pasta_minecraft_padrao  # noqa: E402

TITULO = f"{APP_NOME} — NOVA 1.8.9"


def tamanho_janela() -> tuple[int, int]:
    """Escolhe um tamanho que caiba na área útil da tela (em pixels lógicos)."""
    largura, altura = 1280, 830
    try:
        import webview

        telas = webview.screens
        if not telas:
            return largura, altura
        tela = telas[0]
        quadro = tela.frame
        disp_w = int(getattr(quadro, "Width", 0) or tela.width)
        disp_h = int(getattr(quadro, "Height", 0) or tela.height)
        largura = max(1000, min(largura, disp_w - 24))
        altura = max(660, min(altura, disp_h - 24))
    except Exception:
        pass
    return largura, altura


def _config_log() -> None:
    try:
        logging.basicConfig(
            filename=str(pasta_config() / "nova_launcher.log"),
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s",
        )
    except Exception:
        pass


def selftest(destino: str) -> int:
    rel: dict = {"ok": False, "app": APP_NOME, "versao": APP_VERSAO, "quando": time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        cat = Catalogo()
        ui = base_dir() / "ui"
        rel["catalogo"] = {
            "itens": len(cat.itens),
            "mods": len(cat.mods),
            "texturas": len(cat.texturas),
            "diretos": sum(1 for i in cat.itens if i.get("downloadUrl")),
            "mods_recomendados": len(cat.mods_recomendados),
            "mods_alternativos": len(cat.mods_alternativos),
            "mods_auto": sum(1 for i in cat.mods if cat.recomendado_auto(i)),
            "categorias": len(cat.categorias),
        }
        rel["ui"] = {nome: (ui / nome).is_file() for nome in ("index.html", "style.css", "app.js")}
        pasta_img = ui / "img" / "texturas"
        pasta_fontes = ui / "fonts"
        rel["ui"]["texturas_img"] = len(list(pasta_img.glob("*"))) if pasta_img.is_dir() else 0
        rel["ui"]["fontes"] = len(list(pasta_fontes.glob("*.woff2"))) if pasta_fontes.is_dir() else 0

        hw = coletar_hardware(pasta_minecraft_padrao())
        rel["hardware"] = {
            "sistema": hw["sistema"],
            "ram_gb": hw["ram_gb"],
            "cpu": hw["cpu"],
            "gpu": hw["gpu"],
            "java": hw["java"]["texto"],
            "java8": hw["java"]["eh_java8"],
            "res": hw["recomendacao"]["res"],
        }
        insts = detectar_instancias([])
        rel["instancias"] = [
            {
                "nome": i.nome,
                "versao": i.versao,
                "forge": i.forge,
                "tem_forge_189": i.tem_forge_189,
                "game_dir": i.game_dir,
            }
            for i in insts
        ]
        sel = escolher_inicial(insts)
        if sel:
            a = analisar_instancia(sel, cat, hw)
            rel["analise"] = {
                "instancia": sel.nome,
                "resumo": a["resumo"],
                "deps_faltando": len(a["deps_faltando"]),
                "texturas_recomendadas": a["texturas_recomendadas"],
            }

        # Confere o reconhecimento dos arquivos do próprio catálogo (todos devem casar consigo mesmos).
        erros_match = []
        for mod in cat.mods_com_chaves:
            if mod.get("arquivo"):
                achado = find_match(mod["arquivo"], cat.mods_com_chaves)
                if not achado or achado["id"] != mod["id"]:
                    erros_match.append(f"mod:{mod['id']}->{achado['id'] if achado else None}")
        for tex in cat.texturas_com_chaves:
            arq = tex.get("arquivo")
            if arq:
                achado = find_match(arq, cat.texturas_com_chaves)
                if not achado or achado["id"] != tex["id"]:
                    erros_match.append(f"tex:{tex['id']}->{achado['id'] if achado else None}")
        rel["chaves"] = {
            "mods_com_chaves": sum(1 for m in cat.mods_com_chaves if m["chaves"]),
            "texturas_com_chaves": sum(1 for t in cat.texturas_com_chaves if t["chaves"]),
            "erros_match": erros_match[:10],
        }
        rel["ok"] = bool(
            rel["catalogo"]["itens"] == 255
            and rel["catalogo"]["mods"] == 84
            and rel["catalogo"]["texturas"] == 171
            and rel["catalogo"]["diretos"] == 156
            and rel["catalogo"]["mods_recomendados"] == 69
            and rel["catalogo"]["mods_alternativos"] == 15
            and rel["catalogo"]["mods_auto"] == 54
            and all(rel["ui"][k] for k in ("index.html", "style.css", "app.js"))
            and rel["chaves"]["mods_com_chaves"] == 84
            and rel["chaves"]["texturas_com_chaves"] == 171
            and not erros_match
        )
    except Exception as e:
        rel["erro"] = f"{e}\n{traceback.format_exc()}"
    Path(destino).write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if rel["ok"] else 1


def smoke(janela, destino: str, espera: float, api: Api) -> None:
    rel: dict = {"ok": False, "quando": time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        pronto = False
        for _ in range(160):
            try:
                if janela.evaluate_js("Boolean(window.__NOVA_PRONTO__)"):
                    pronto = True
                    break
            except Exception:
                pass
            time.sleep(0.25)
        rel["pronto"] = pronto
        try:
            rel["janela"] = {"largura": int(janela.width), "altura": int(janela.height)}
        except Exception:
            pass
        if pronto:
            time.sleep(max(0.0, espera))
            info = janela.evaluate_js("JSON.stringify(window.__NOVA_INFO__ || {})")
            if isinstance(info, str):
                rel["info"] = json.loads(info) if info else {}
            elif isinstance(info, dict):
                rel["info"] = info
            else:
                rel["info"] = {}
            rel["titulo"] = janela.evaluate_js("document.title")
            rel["tela_ativa"] = janela.evaluate_js("document.querySelector('.tela.ativa') ? document.querySelector('.tela.ativa').id : ''")
            rel["inst_cards"] = janela.evaluate_js("document.querySelectorAll('.inst-card').length")
            rel["nav_abas"] = janela.evaluate_js("Array.from(document.querySelectorAll('.aba')).map(b => b.textContent.trim())")
            rel["texto"] = str(janela.evaluate_js("document.body.innerText.slice(0, 1500)") or "")
            rel["ok"] = bool(rel["info"].get("iniciado"))
    except Exception as e:
        rel["erro"] = f"{e}\n{traceback.format_exc()}"
    Path(destino).write_text(json.dumps(rel, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        janela.destroy()
    except Exception:
        pass


def main() -> int:
    parser = argparse.ArgumentParser(prog="NovaLauncher", description="Nova Launcher — NOVA 1.8.9")
    parser.add_argument("--selftest", metavar="RELATORIO", help="roda testes do backend e grava um JSON")
    parser.add_argument("--smoke", metavar="RELATORIO", help="abre a janela, confere a interface e grava um JSON")
    parser.add_argument("--smoke-espera", type=float, default=1.5, help="segundos extras com a janela aberta no --smoke")
    parser.add_argument("--debug", action="store_true", help="abre o inspetor do WebView")
    args = parser.parse_args()

    _config_log()

    if args.selftest:
        return selftest(args.selftest)

    import webview

    api = Api()
    ui = base_dir() / "ui" / "index.html"
    if not ui.is_file():
        try:
            Path(args.smoke or (pasta_config() / "erro_ui.json")).write_text(
                json.dumps({"ok": False, "erro": f"UI não encontrada: {ui}"}, ensure_ascii=False), encoding="utf-8"
            )
        except Exception:
            pass
        return 2

    largura, altura = tamanho_janela()
    minimo = (min(1000, largura), min(660, altura))

    if args.smoke:
        janela = webview.create_window(
            TITULO, str(ui), js_api=api, width=largura, height=altura, x=0, y=0,
            min_size=minimo, background_color="#05070d",
        )
        api.definir_janela(janela)
        webview.start(smoke, (janela, args.smoke, args.smoke_espera, api), debug=args.debug)
        return 0

    janela = webview.create_window(
        TITULO, str(ui), js_api=api, width=largura, height=altura,
        min_size=minimo, background_color="#05070d",
    )
    api.definir_janela(janela)
    webview.start(debug=args.debug)
    return 0


if __name__ == "__main__":
    sys.exit(main())
