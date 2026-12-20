"""Ponte entre a interface (pywebview) e o backend do Nova Launcher."""
from __future__ import annotations

import json
import logging
import os
import random
import threading
import webbrowser
from pathlib import Path

from .analise import analisar_instancia
from .catalogo import Catalogo
from .downloads import GerenciadorDownloads
from .hardware import coletar_hardware
from .minecraft import (
    Instancia,
    detectar_instancias,
    escolher_inicial,
    pasta_minecraft_padrao,
)

APP_NOME = "Nova Launcher"
APP_VERSAO = "1.0.0"
SITE_URL = "https://mimasmimas.github.io/"

log = logging.getLogger("nova_launcher")


def pasta_config() -> Path:
    base = Path(os.environ.get("APPDATA") or Path.home()) / "NovaLauncher"
    try:
        base.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass
    return base


class Api:
    def __init__(self, caminho_catalogo: str | Path | None = None, caminho_config: str | Path | None = None):
        self._cat = Catalogo(caminho_catalogo)
        self._config_path = Path(caminho_config) if caminho_config else pasta_config() / "config.json"
        self._config = self._carregar_config()
        self._janela = None
        self._lock = threading.RLock()
        self._instancias: list[Instancia] = []
        self._selecionada: Instancia | None = None
        self._hw: dict | None = None
        self._downloads = GerenciadorDownloads()
        self._urls_permitidas = self._cat.urls_permitidas()

    # ------------------------------------------------------------------ config
    def _carregar_config(self) -> dict:
        padrao = {"pastas_extras": [], "instancia_id": None}
        try:
            if self._config_path.is_file():
                dados = json.loads(self._config_path.read_text(encoding="utf-8"))
                if isinstance(dados, dict):
                    extras = dados.get("pastas_extras")
                    padrao["pastas_extras"] = extras if isinstance(extras, list) else []
                    padrao["instancia_id"] = dados.get("instancia_id")
        except Exception:
            pass
        return padrao

    def _salvar_config(self) -> None:
        try:
            self._config_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self._config_path.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(self._config, ensure_ascii=False, indent=1), encoding="utf-8")
            os.replace(tmp, self._config_path)
        except Exception as e:
            log.warning("falha ao salvar config: %s", e)

    # ------------------------------------------------------------------ janela
    def definir_janela(self, janela) -> None:
        self._janela = janela

    # ------------------------------------------------------------------ detecção
    def _detectar(self) -> None:
        self._instancias = detectar_instancias(self._config.get("pastas_extras"))
        self._hw = coletar_hardware(pasta_minecraft_padrao())
        self._selecionada = escolher_inicial(self._instancias, self._config.get("instancia_id"))
        if self._selecionada and self._config.get("instancia_id") != self._selecionada.id:
            self._config["instancia_id"] = self._selecionada.id
            self._salvar_config()

    def _achar(self, inst_id: str | None) -> Instancia | None:
        if not inst_id:
            return self._selecionada
        for inst in self._instancias:
            if inst.id == inst_id:
                return inst
        return None

    def _pacote_analise(self) -> dict | None:
        if not self._selecionada or not self._hw:
            return None
        return analisar_instancia(self._selecionada, self._cat, self._hw)

    def _estado(self, incluir_catalogo: bool = False) -> dict:
        resposta = {
            "ok": True,
            "app": {
                "nome": APP_NOME,
                "versao": APP_VERSAO,
                "site": SITE_URL,
                "forge_url": self._cat.url_forge(),
            },
            "hardware": self._hw,
            "instancias": [i.to_dict() for i in self._instancias],
            "selecionada_id": self._selecionada.id if self._selecionada else None,
            "analise": self._pacote_analise(),
            "config": {
                "pastas_extras": self._config.get("pastas_extras") or [],
                "instancia_id": self._config.get("instancia_id"),
            },
        }
        if incluir_catalogo:
            resposta["catalogo"] = self._cat.dados
        return resposta

    # ------------------------------------------------------------------ métodos expostos ao JS
    def iniciar(self) -> dict:
        try:
            with self._lock:
                self._detectar()
                return self._estado(incluir_catalogo=True)
        except Exception as e:
            log.exception("erro no iniciar")
            return {"ok": False, "erro": str(e)}

    def atualizar(self) -> dict:
        try:
            with self._lock:
                self._detectar()
                return self._estado()
        except Exception as e:
            log.exception("erro no atualizar")
            return {"ok": False, "erro": str(e)}

    def selecionar_instancia(self, inst_id: str) -> dict:
        try:
            with self._lock:
                inst = self._achar(inst_id)
                if not inst:
                    return {"ok": False, "erro": "Instância não encontrada. Clique em Procurar de novo."}
                self._selecionada = inst
                self._config["instancia_id"] = inst.id
                self._salvar_config()
                return {"ok": True, "analise": self._pacote_analise(), "selecionada_id": inst.id}
        except Exception as e:
            log.exception("erro no selecionar_instancia")
            return {"ok": False, "erro": str(e)}

    def analisar(self, inst_id: str | None = None) -> dict:
        try:
            with self._lock:
                if inst_id:
                    inst = self._achar(inst_id)
                    if not inst:
                        return {"ok": False, "erro": "Instância não encontrada."}
                    self._selecionada = inst
                if not self._selecionada:
                    return {"ok": False, "erro": "Selecione uma instância primeiro."}
                if not self._hw:
                    self._hw = coletar_hardware(pasta_minecraft_padrao())
                return {"ok": True, "analise": self._pacote_analise()}
        except Exception as e:
            log.exception("erro no analisar")
            return {"ok": False, "erro": str(e)}

    def escolher_pasta(self, tipo: str = "minecraft") -> dict:
        try:
            if not self._janela:
                return {"ok": False, "erro": "Janela não disponível."}
            import webview  # import tardio para o selftest não depender da GUI

            resultado = self._janela.create_file_dialog(webview.FOLDER_DIALOG, directory=str(Path.home()))
            if not resultado:
                return {"ok": False, "cancelado": True}
            pasta = Path(resultado[0])
            if not pasta.is_dir():
                return {"ok": False, "erro": "Pasta inválida."}
            tipo = str(tipo or "minecraft").lower()
            if tipo not in ("minecraft", "instancia"):
                tipo = "minecraft"
            if tipo == "minecraft":
                if not ((pasta / "versions").is_dir() or pasta.name.lower() == ".minecraft"):
                    if (pasta / "mods").is_dir() or (pasta / "resourcepacks").is_dir():
                        tipo = "instancia"
            with self._lock:
                extras = [e for e in (self._config.get("pastas_extras") or []) if isinstance(e, dict)]
                chave = os.path.normcase(os.path.normpath(str(pasta)))
                if not any(os.path.normcase(os.path.normpath(str(e.get("caminho") or ""))) == chave for e in extras):
                    extras.append({"caminho": str(pasta), "tipo": tipo})
                self._config["pastas_extras"] = extras
                self._salvar_config()
                self._instancias = detectar_instancias(extras)
                if not self._hw:
                    self._hw = coletar_hardware(pasta_minecraft_padrao())
                # Seleciona a instância recém-adicionada (ou a primeira encontrada nela).
                nova = None
                for inst in self._instancias:
                    gd = os.path.normcase(os.path.normpath(inst.game_dir))
                    bc = os.path.normcase(os.path.normpath(inst.base_minecraft or ""))
                    if gd == chave or bc == chave or os.path.normcase(os.path.normpath(os.path.dirname(inst.game_dir))) == chave:
                        nova = inst
                        break
                if nova:
                    self._selecionada = nova
                    self._config["instancia_id"] = nova.id
                    self._salvar_config()
                elif not self._selecionada:
                    self._selecionada = escolher_inicial(self._instancias, self._config.get("instancia_id"))
                resposta = self._estado()
                resposta["adicionada"] = str(pasta)
                return resposta
        except Exception as e:
            log.exception("erro no escolher_pasta")
            return {"ok": False, "erro": str(e)}

    def remover_pasta(self, caminho: str) -> dict:
        try:
            with self._lock:
                chave = os.path.normcase(os.path.normpath(str(caminho)))
                extras = [
                    e
                    for e in (self._config.get("pastas_extras") or [])
                    if isinstance(e, dict) and os.path.normcase(os.path.normpath(str(e.get("caminho") or ""))) != chave
                ]
                self._config["pastas_extras"] = extras
                self._salvar_config()
                self._instancias = detectar_instancias(extras)
                self._selecionada = escolher_inicial(self._instancias, self._config.get("instancia_id"))
                if self._selecionada:
                    self._config["instancia_id"] = self._selecionada.id
                    self._salvar_config()
                return self._estado()
        except Exception as e:
            log.exception("erro no remover_pasta")
            return {"ok": False, "erro": str(e)}

    # ------------------------------------------------------------------ downloads
    def _montar_itens(self, ids: list[str]) -> tuple[list[dict] | None, str | None]:
        if not self._selecionada:
            return None, "Selecione uma instância primeiro."
        itens: list[dict] = []
        vistos: set[str] = set()
        for item_id in ids or []:
            item_id = str(item_id)
            if item_id in vistos:
                continue
            vistos.add(item_id)
            item = self._cat.por_id.get(item_id)
            if not item:
                return None, f"Item desconhecido: {item_id}"
            url = item.get("downloadUrl")
            if not url or not str(url).startswith(("http://", "https://")):
                return None, f"{item.get('nome', item_id)} não tem download direto."
            itens.append(
                {
                    "id": item["id"],
                    "nome": item["nome"],
                    "url": str(url),
                    "arquivo": self._cat.arquivo_item(item),
                    "pasta": "resourcepacks" if self._cat.eh_textura(item) else "mods",
                }
            )
        if not itens:
            return None, "Nenhum item para baixar."
        return itens, None

    def baixar(self, ids: list[str]) -> dict:
        try:
            with self._lock:
                if not self._selecionada:
                    return {"ok": False, "erro": "Selecione uma instância primeiro."}
                itens, erro = self._montar_itens(ids)
                if erro:
                    return {"ok": False, "erro": erro}
                mods_dir, rp_dir = self._selecionada.mods_dir, self._selecionada.rp_dir
            r = self._downloads.iniciar(itens, mods_dir, rp_dir)
            if not r.get("ok"):
                return r
            return {"ok": True, "total": len(itens), "itens": [i["nome"] for i in itens]}
        except Exception as e:
            log.exception("erro no baixar")
            return {"ok": False, "erro": str(e)}

    def instalar_recomendados(self) -> dict:
        try:
            with self._lock:
                if not self._selecionada:
                    return {"ok": False, "erro": "Selecione uma instância primeiro."}
                if not self._hw:
                    self._hw = coletar_hardware(pasta_minecraft_padrao())
                analise = analisar_instancia(self._selecionada, self._cat, self._hw)
                mods_instalados = analise["mods_instalados"]
                tex_instaladas = analise["texturas_instaladas"]
                faltam_mods = [
                    m
                    for m in self._cat.mods
                    if m["id"] not in mods_instalados and self._cat.recomendado_auto(m)
                ]
                faltam_tex = [
                    t
                    for t in self._cat.texturas
                    if t["id"] not in tex_instaladas and t.get("downloadUrl")
                ]
                textura = random.choice(faltam_tex) if faltam_tex else None
                ids = [m["id"] for m in faltam_mods] + ([textura["id"]] if textura else [])
                if not ids:
                    return {
                        "ok": False,
                        "erro": "Você já tem todos os mods recomendados e texturas com download direto nesta instância.",
                    }
                itens, erro = self._montar_itens(ids)
                if erro:
                    return {"ok": False, "erro": erro}
                mods_dir, rp_dir = self._selecionada.mods_dir, self._selecionada.rp_dir
            r = self._downloads.iniciar(itens, mods_dir, rp_dir)
            if not r.get("ok"):
                return r
            return {
                "ok": True,
                "total": len(itens),
                "mods": len(faltam_mods),
                "textura": textura["nome"] if textura else None,
                "textura_id": textura["id"] if textura else None,
            }
        except Exception as e:
            log.exception("erro no instalar_recomendados")
            return {"ok": False, "erro": str(e)}

    def progresso(self) -> dict:
        return self._downloads.progresso()

    def cancelar_download(self) -> dict:
        return self._downloads.cancelar()

    # ------------------------------------------------------------------ sistema
    def abrir_pasta(self, qual: str) -> dict:
        try:
            with self._lock:
                inst = self._selecionada
                if not inst:
                    return {"ok": False, "erro": "Selecione uma instância primeiro."}
                qual = str(qual or "instancia").lower()
                if qual == "mods":
                    caminho = Path(inst.mods_dir)
                    caminho.mkdir(parents=True, exist_ok=True)
                elif qual in ("resourcepacks", "rp", "texturas"):
                    caminho = Path(inst.rp_dir)
                    caminho.mkdir(parents=True, exist_ok=True)
                elif qual == "minecraft":
                    caminho = Path(inst.base_minecraft or inst.game_dir)
                else:
                    caminho = Path(inst.game_dir)
                if not caminho.is_dir():
                    return {"ok": False, "erro": "A pasta não existe."}
            os.startfile(str(caminho))  # type: ignore[attr-defined]
            return {"ok": True, "caminho": str(caminho)}
        except Exception as e:
            log.exception("erro no abrir_pasta")
            return {"ok": False, "erro": str(e)}

    def abrir_url(self, url: str) -> dict:
        url = str(url or "").strip()
        if url not in self._urls_permitidas:
            return {"ok": False, "erro": "Link não permitido."}
        try:
            webbrowser.open(url)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "erro": str(e)}

    def abrir_site(self) -> dict:
        return self.abrir_url(SITE_URL)

    def abrir_forge(self) -> dict:
        return self.abrir_url(self._cat.url_forge())

    def abrir_minecraft(self) -> dict:
        try:
            os.startfile("minecraft://")  # type: ignore[attr-defined]
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "erro": f"Não foi possível abrir o Minecraft: {e}"}

    def sair(self) -> dict:
        try:
            if self._janela:
                self._janela.destroy()
        except Exception:
            pass
        return {"ok": True}
