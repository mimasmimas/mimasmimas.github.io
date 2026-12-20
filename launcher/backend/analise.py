"""Análise de uma instância: mods e texturas instalados x recomendados pelo site."""
from __future__ import annotations

from pathlib import Path

from .catalogo import Catalogo
from .chaves import find_match
from .minecraft import Instancia


def _listar(pasta: str | Path, padrao: str) -> list[Path]:
    p = Path(pasta)
    try:
        if not p.is_dir():
            return []
        return sorted([x for x in p.glob(padrao) if x.is_file()], key=lambda x: x.name.lower())
    except OSError:
        return []


def analisar_instancia(inst: Instancia, cat: Catalogo, hw: dict) -> dict:
    mods_instalados: dict[str, str] = {}
    outros_jars: list[str] = []
    for arq in _listar(inst.mods_dir, "*.jar"):
        achado = find_match(arq.name, cat.mods_com_chaves)
        if achado and achado["id"] not in mods_instalados:
            mods_instalados[achado["id"]] = arq.name
        else:
            outros_jars.append(arq.name)

    tex_instaladas: dict[str, str] = {}
    for arq in _listar(inst.rp_dir, "*.zip"):
        achado = find_match(arq.name, cat.texturas_com_chaves)
        if achado and achado["id"] not in tex_instaladas:
            tex_instaladas[achado["id"]] = arq.name

    deps_faltando = []
    for mod in cat.mods:
        if mod["id"] not in mods_instalados:
            continue
        for dep_id in mod.get("deps") or []:
            dep = cat.por_id.get(dep_id)
            if dep and dep["id"] not in mods_instalados:
                deps_faltando.append(
                    {"id": mod["id"], "nome": mod["nome"], "dep_id": dep_id, "dep_nome": dep["nome"]}
                )

    mods_faltando = [m for m in cat.mods if m["id"] not in mods_instalados]
    mods_falt_alternativos = [m for m in mods_faltando if cat.eh_alternativa(m)]
    mods_falt_recomendados = [m for m in mods_faltando if not cat.eh_alternativa(m)]
    mods_falt_diretos = [m for m in mods_falt_recomendados if cat.tem_download_direto(m)]
    mods_falt_manuais = [m for m in mods_falt_recomendados if not cat.tem_download_direto(m)]

    tex_faltando = [t for t in cat.texturas if t["id"] not in tex_instaladas]
    tex_falt_diretas = [t for t in tex_faltando if cat.tem_download_direto(t)]
    tex_falt_manuais = [t for t in tex_faltando if not cat.tem_download_direto(t)]

    recomendacao = hw.get("recomendacao") or {}
    permitidas = recomendacao.get("res_permitidas") or ["8x", "16x"]
    texturas_recomendadas: list[str] = []
    for res in ("8x", "16x", "32x"):
        if res not in permitidas:
            continue
        candidatas = [t for t in cat.texturas if t.get("downloadUrl") and t.get("res") == res]
        candidatas.sort(key=lambda t: -(t.get("downloads") or 0))
        if candidatas:
            texturas_recomendadas.append(candidatas[0]["id"])

    dicas: list[str] = []
    if recomendacao.get("texto"):
        dicas.append(recomendacao["texto"])
    if recomendacao.get("dica_java"):
        dicas.append(recomendacao["dica_java"])
    if not inst.tem_forge_189:
        if inst.versao == "1.8.9":
            dicas.append("Forge 1.8.9 não encontrado nesta instância. Instale o Forge 1.8.9 antes de abrir o jogo com mods.")
        elif inst.versao == "desconhecida":
            dicas.append("Não foi possível confirmar a versão desta instância. O pacote NOVA é para Forge 1.8.9.")
        else:
            dicas.append(f"Esta instância é {inst.versao}, não Forge 1.8.9. Escolha uma instância Forge 1.8.9 para o pacote NOVA.")
    if not Path(inst.mods_dir).is_dir():
        dicas.append("A pasta mods ainda não existe nesta instância — ela será criada quando você baixar o primeiro mod.")

    return {
        "instancia": inst.to_dict(),
        "hardware": hw,
        "pastas": {
            "game_dir": inst.game_dir,
            "mods_dir": inst.mods_dir,
            "resourcepacks_dir": inst.rp_dir,
            "mods_existe": Path(inst.mods_dir).is_dir(),
            "rp_existe": Path(inst.rp_dir).is_dir(),
        },
        "mods_instalados": mods_instalados,
        "texturas_instaladas": tex_instaladas,
        "outros_jars": outros_jars,
        "deps_faltando": deps_faltando,
        "resumo": {
            "mods_total": len(cat.mods),
            "mods_recomendados": len(cat.mods_recomendados),
            "mods_alternativos": len(cat.mods_alternativos),
            "mods_instalados": len(mods_instalados),
            "mods_faltando": len(mods_falt_recomendados),
            "mods_faltando_recomendados": len(mods_falt_recomendados),
            "mods_faltando_alternativos": len(mods_falt_alternativos),
            "mods_faltando_diretos": len(mods_falt_diretos),
            "mods_faltando_manuais": len(mods_falt_manuais),
            "texturas_total": len(cat.texturas),
            "texturas_instaladas": len(tex_instaladas),
            "texturas_faltando": len(tex_faltando),
            "texturas_faltando_diretas": len(tex_falt_diretas),
            "texturas_faltando_manuais": len(tex_falt_manuais),
        },
        "dicas": dicas,
        "texturas_recomendadas": texturas_recomendadas,
    }
