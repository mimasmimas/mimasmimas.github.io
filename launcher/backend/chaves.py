"""Chaves de reconhecimento de mods e texturas (mesma lógica do analisador .ps1 do site)."""
from __future__ import annotations

import re
import unicodedata
from pathlib import PurePath

RESOLUCAO_RE = re.compile(r"(?<![0-9])(?:8|16|32|64|128|256|512)x(?![0-9a-z])", re.I)
SEP = "\u00a7"

# Mods que abrem página (sem arquivo no catálogo) e apelidos de nomes alternativos.
CHAVES_MOD = {
    "optifine": ["optifine"],
    "fastcraft": ["fastcraft"],
    "memoryfix": ["memoryfix"],
    "hitdelayfix": ["hitdelayfix"],
    "torohealth": ["torohealth"],
    "pingtag": ["pingtag"],
    "powns-coords-hud": ["powns"],
    "oldanimationsmod": ["oldanimations"],
    "nickhider": ["nickhider"],
    "blockoverlay": ["blockoverlay"],
    "notenoughitems": ["notenoughitems"],
    "hwyla": ["hwyla"],
    "betterdrop": ["betterdrop"],
    "fastrecraft": ["fastrecraft"],
    "fyus-waypoints": ["fyus"],
    "sound-filters": ["soundfilters"],
    "5zig": ["5zig"],
    "fastchat": ["fastchat"],
}
CHAVES_EXTRAS = {
    "armorstatushud": ["armorstatushud"],
    "statuseffecthud": ["statuseffecthud"],
    "directionhud": ["directionhud"],
    "bspkrscore": ["bspkrscore"],
    "statsify": ["statsify"],
    "texfix": ["texfix"],
    "voxelmap": ["voxelmap"],
    "minecraftcapes": ["minecraftcapes"],
    "ctjs": ["chattriggers"],
    "tcpnodelaymod": ["tcpnodelay"],
    "autogg-reimagined": ["autogg"],
}
CHAVES_OVERRIDE = {
    "schematica-reloaded": ["schematicamc", "schematicareloaded"],
}


def sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", str(texto or "")) if unicodedata.category(c) != "Mn")


def normalizar(texto: str) -> str:
    """Minúsculas e sem acento (igual ao normalizar() do site)."""
    return sem_acento(texto).lower()


def normalizar_chave(texto: str) -> str:
    t = normalizar(texto)
    t = re.sub(r"\[[^\]]*\]", " ", t)
    t = RESOLUCAO_RE.sub(" ", t)
    t = re.sub(r"[^a-z0-9]", "", t)
    return t


def chave_do_arquivo_de_mod(item: dict) -> str:
    if not item or not item.get("arquivo"):
        return ""
    base = re.sub(r"\.(jar|zip)$", "", str(item["arquivo"]), flags=re.I)
    base = re.sub(r"\[[^\]]*\]", " ", base)
    base = RESOLUCAO_RE.sub(" ", base)
    base = re.sub(r"^\d+(?:[._]\d+)+[._\-]*", "", normalizar(base))
    tokens = re.findall(r"[a-z0-9]+", base)
    chave = ""
    for tk in tokens:
        if tk.isalpha():
            chave += tk
        else:
            break
    return chave or normalizar_chave(base)


def chaves_do_mod(item: dict) -> list[str]:
    mid = str(item.get("id") or "")
    if mid in CHAVES_MOD:
        return list(CHAVES_MOD[mid])
    if mid in CHAVES_OVERRIDE:
        return list(CHAVES_OVERRIDE[mid])
    lista: list[str] = []
    base = chave_do_arquivo_de_mod(item)
    if base:
        lista.append(base)
    for k in CHAVES_EXTRAS.get(mid, []):
        if k not in lista:
            lista.append(k)
    return lista


def chave_da_textura(item: dict) -> str:
    nome = item.get("arquivo") or (str(item.get("nome") or "") + ".zip")
    return normalizar_chave(re.sub(r"\.(zip|jar)$", "", str(nome), flags=re.I))


def chave_arquivo_instalado(nome_arquivo: str) -> str:
    """Chave de um .jar/.zip encontrado na pasta (remove versão inicial, §, [..] e resolução)."""
    t = normalizar(PurePath(str(nome_arquivo)).stem)
    t = re.sub(re.escape(SEP) + ".", " ", t)
    t = re.sub(r"^\d+(?:[._]\d+)+[._\-]*", "", t)
    t = re.sub(r"\[[^\]]*\]", " ", t)
    t = RESOLUCAO_RE.sub(" ", t)
    t = re.sub(r"[^a-z0-9]", "", t)
    return t


def find_match(nome_arquivo: str, itens: list[dict]) -> dict | None:
    """Encontra o item do catálogo que corresponde a um arquivo instalado.

    Cada item precisa ter a lista `chaves`. Score: exato > prefixo (>=3) > reverso (>=8).
    """
    n = chave_arquivo_instalado(nome_arquivo)
    if not n:
        return None
    melhor = None
    melhor_score = 0
    for item in itens:
        for k in item.get("chaves") or []:
            k = str(k or "")
            if not k:
                continue
            score = 0
            if n == k:
                score = 1000 + len(k)
            elif len(k) >= 3 and n.startswith(k):
                score = 200 + len(k)
            elif len(k) >= 8 and k.startswith(n):
                score = 100 + len(n)
            if score > melhor_score:
                melhor_score = score
                melhor = item
    return melhor
