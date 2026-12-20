"""Catálogo do site NOVA 1.8.9 embutido no Nova Launcher."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .chaves import chave_da_textura, chaves_do_mod


def base_dir() -> Path:
    """Pasta de recursos: _MEIPASS quando empacotado, launcher/ quando rodando do código."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


class Catalogo:
    def __init__(self, caminho: str | Path | None = None):
        caminho = Path(caminho) if caminho else base_dir() / "catalogo.json"
        self.caminho = caminho
        self.dados = json.loads(caminho.read_text(encoding="utf-8"))
        self.meta: dict = self.dados.get("meta") or {}
        self.itens: list[dict] = self.dados.get("mods") or []
        self.por_id: dict[str, dict] = {i["id"]: i for i in self.itens}
        self.categorias: list[dict] = self.meta.get("categorias") or []
        self.cat_por_id = {c["id"]: c for c in self.categorias}
        self.mods: list[dict] = [i for i in self.itens if not self.eh_textura(i)]
        self.texturas: list[dict] = [i for i in self.itens if self.eh_textura(i)]

        # Anexa as chaves de reconhecimento (mods e texturas).
        for item in self.itens:
            if self.eh_textura(item):
                item["_chaves"] = [chave_da_textura(item)]
            else:
                item["_chaves"] = chaves_do_mod(item)
        self.mods_com_chaves = [dict(i, chaves=i["_chaves"]) for i in self.mods]
        self.texturas_com_chaves = [dict(i, chaves=i["_chaves"]) for i in self.texturas]

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def eh_textura(item: dict) -> bool:
        return bool(item and (item.get("tipo") == "textura" or item.get("cat") == "texturas"))

    @staticmethod
    def tem_download_direto(item: dict) -> bool:
        return bool(item and (item.get("downloadUrl") or item.get("fonte") == "modrinth"))

    @staticmethod
    def eh_alternativa(item: dict) -> bool:
        return bool(item and item.get("papel") == "alternativa")

    @classmethod
    def recomendado_auto(cls, item: dict) -> bool:
        """Instalação automática: download direto e não é alternativa."""
        return cls.tem_download_direto(item) and not cls.eh_alternativa(item)

    @property
    def mods_recomendados(self) -> list[dict]:
        return [m for m in self.mods if not self.eh_alternativa(m)]

    @property
    def mods_alternativos(self) -> list[dict]:
        return [m for m in self.mods if self.eh_alternativa(m)]

    @staticmethod
    def arquivo_item(item: dict) -> str:
        if item.get("arquivo"):
            return str(item["arquivo"])
        ext = ".zip" if Catalogo.eh_textura(item) else ".jar"
        base = item.get("slug") or item.get("id") or "arquivo"
        return f"{base}{ext}"

    def nome_categoria(self, cat_id: str) -> str:
        c = self.cat_por_id.get(cat_id)
        return c["nome"] if c else str(cat_id)

    def cor_categoria(self, cat_id: str) -> str:
        c = self.cat_por_id.get(cat_id)
        return c["cor"] if c else "#94a3b8"

    def ordem_categoria(self, cat_id: str) -> int:
        for i, c in enumerate(self.categorias):
            if c["id"] == cat_id:
                return i
        return 99

    def mods_ordenados(self) -> list[dict]:
        return [
            m
            for _, m in sorted(
                enumerate(self.mods), key=lambda p: (self.ordem_categoria(p[1].get("cat", "")), p[0])
            )
        ]

    def url_forge(self) -> str:
        forge = self.meta.get("forge") or {}
        return forge.get("url") or "https://files.minecraftforge.net/net/minecraftforge/forge/index_1.8.9.html"

    def urls_permitidas(self) -> set[str]:
        urls: set[str] = {self.url_forge(), "https://mimasmimas.github.io/", "https://mimasmimas.github.io/#analise"}
        for item in self.itens:
            for campo in ("url", "downloadUrl"):
                u = item.get(campo)
                if u and str(u).startswith(("http://", "https://")):
                    urls.add(str(u))
        return urls
