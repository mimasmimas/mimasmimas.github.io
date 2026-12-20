"""Detecção do .minecraft, das instâncias (Forge 1.8.9 e outras) e das pastas mods/resourcepacks."""
from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from .catalogo import base_dir  # noqa: F401  (mantém imports relativos organizados)


def _ler_json(caminho: Path) -> dict:
    try:
        if not caminho.is_file():
            return {}
        texto = caminho.read_text(encoding="utf-8-sig", errors="replace")
        dados = json.loads(texto)
        return dados if isinstance(dados, dict) else {}
    except Exception:
        return {}


def _contar(pasta: str | Path, padrao: str) -> int:
    p = Path(pasta)
    try:
        if not p.is_dir():
            return 0
        return sum(1 for x in p.glob(padrao) if x.is_file())
    except OSError:
        return 0


@dataclass
class Instancia:
    id: str
    nome: str
    versao: str
    forge: str | None
    tem_forge_189: bool
    versao_id: str | None
    game_dir: str
    origem: str
    eh_padrao: bool = False
    avisos: list[str] = field(default_factory=list)
    base_minecraft: str | None = None

    @property
    def mods_dir(self) -> str:
        return str(Path(self.game_dir) / "mods")

    @property
    def rp_dir(self) -> str:
        return str(Path(self.game_dir) / "resourcepacks")

    def to_dict(self) -> dict:
        mods_dir, rp_dir = self.mods_dir, self.rp_dir
        return {
            "id": self.id,
            "nome": self.nome,
            "versao": self.versao,
            "forge": self.forge,
            "tem_forge_189": self.tem_forge_189,
            "versao_id": self.versao_id,
            "game_dir": self.game_dir,
            "mods_dir": mods_dir,
            "resourcepacks_dir": rp_dir,
            "origem": self.origem,
            "eh_padrao": self.eh_padrao,
            "avisos": self.avisos,
            "mods_existe": Path(mods_dir).is_dir(),
            "rp_existe": Path(rp_dir).is_dir(),
            "mods_contagem": _contar(mods_dir, "*.jar"),
            "texturas_contagem": _contar(rp_dir, "*.zip"),
        }


def _avisos(versao: str, forge: str | None, tem_forge_189: bool) -> list[str]:
    if versao == "desconhecida":
        return ["Não foi possível detectar a versão — confira se é uma instância Forge 1.8.9."]
    if tem_forge_189:
        return []
    if versao == "1.8.9":
        return ["1.8.9 sem Forge detectado — instale o Forge 1.8.9 antes de jogar com mods."]
    if forge:
        return [f"Forge {forge} detectado, mas a versão é {versao} — o pacote NOVA é para Forge 1.8.9."]
    return [f"Versão {versao} — o pacote NOVA é para Forge 1.8.9."]


def _id_instancia(game_dir: str, versao_id: str | None, nome: str) -> str:
    base = f"{os.path.normcase(os.path.normpath(game_dir))}|{(versao_id or nome).lower()}"
    return hashlib.sha1(base.encode("utf-8", "replace")).hexdigest()[:10]


def _criar_instancia(
    *,
    nome: str,
    versao: str,
    forge: str | None,
    versao_id: str | None,
    game_dir: str | Path,
    origem: str,
    eh_padrao: bool = False,
    base_minecraft: str | Path | None = None,
) -> Instancia:
    versao = versao or "desconhecida"
    tem = bool(versao == "1.8.9" and forge)
    gd = str(Path(game_dir))
    return Instancia(
        id=_id_instancia(gd, versao_id, nome),
        nome=nome,
        versao=versao,
        forge=forge,
        tem_forge_189=tem,
        versao_id=versao_id,
        game_dir=gd,
        origem=origem,
        eh_padrao=eh_padrao,
        avisos=_avisos(versao, forge, tem),
        base_minecraft=str(base_minecraft) if base_minecraft else None,
    )


def _extrair_versao_mc(texto: str) -> str:
    """Extrai a versão do Minecraft de um texto (prefere 1.x, ex.: 1.8.9 em 'fabric-loader-0.20.1-1.21.11')."""
    texto = str(texto or "")
    m = re.search(r"(?<![\d.])(1\.\d+(?:\.\d+)?)(?![\d.])", texto)
    if m:
        return m.group(1)
    m = re.search(r"(\d+\.\d+(?:\.\d+)?)", texto)
    return m.group(1) if m else ""


def detectar_versao_e_forge(version_id: str, data: dict) -> tuple[str, str | None]:
    versao = ""
    forge: str | None = None
    data = data if isinstance(data, dict) else {}

    base = str(data.get("inheritsFrom") or data.get("id") or "")
    if re.search(r"1\.8\.9", base):
        versao = "1.8.9"
    else:
        versao = _extrair_versao_mc(base)

    for lib in data.get("libraries") or []:
        if not isinstance(lib, dict):
            continue
        name = str(lib.get("name") or "")
        if name.startswith("net.minecraftforge:forge:"):
            v = name.split(":", 2)[2]
            mv = re.match(r"1\.8\.9[-_](.+)$", v)
            forge = mv.group(1) if mv else v
            break
        if name.startswith("net.minecraftforge:fmlloader:") and not forge:
            forge = "detectado"

    texto = f"{version_id} {data.get('id', '')}".lower()
    if not forge and "forge" in texto:
        padroes = [
            r"forge[-_ ]?1\.8\.9[-_ ]?([0-9][0-9.]*(?:-1\.8\.9)?)",
            r"1\.8\.9[-_ ]?forge[-_ ]?([0-9][0-9.]*(?:-1\.8\.9)?)",
            r"forge[-_ ]?([0-9]+\.[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:-1\.8\.9)?)",
        ]
        for pat in padroes:
            mm = re.search(pat, texto)
            if mm:
                forge = mm.group(1)
                break
        if not forge:
            forge = "detectado"

    if not versao:
        if re.search(r"1\.8\.9", texto):
            versao = "1.8.9"
        else:
            versao = _extrair_versao_mc(texto)
    return (versao or "desconhecida", forge)


def _resolver_game_dir(base: Path, valor: str) -> Path:
    p = Path(os.path.expandvars(str(valor))).expanduser()
    if not p.is_absolute():
        p = base / p
    return p


def _escanear_base(base: Path, origem_base: str, eh_padrao: bool) -> list[Instancia]:
    resultado: list[Instancia] = []
    versoes: dict[str, dict] = {}
    versions_dir = base / "versions"
    if versions_dir.is_dir():
        try:
            dirs = sorted([d for d in versions_dir.iterdir() if d.is_dir()], key=lambda d: d.name.lower())
        except OSError:
            dirs = []
        for vdir in dirs:
            vid = vdir.name
            jpath = vdir / f"{vid}.json"
            if not jpath.is_file():
                try:
                    jsons = sorted(vdir.glob("*.json"))
                except OSError:
                    jsons = []
                jpath = jsons[0] if jsons else jpath
            data = _ler_json(jpath) if jpath.is_file() else {}
            versao, forge = detectar_versao_e_forge(vid, data)
            try:
                isolada = (vdir / "mods").is_dir() or (vdir / "resourcepacks").is_dir()
            except OSError:
                isolada = False
            game_dir = vdir if isolada else base
            info = {"versao": versao, "forge": forge, "game_dir": game_dir, "vdir": vdir}
            versoes[vid] = info
            resultado.append(
                _criar_instancia(
                    nome=vid,
                    versao=versao,
                    forge=forge,
                    versao_id=vid,
                    game_dir=game_dir,
                    origem=origem_base,
                    eh_padrao=eh_padrao,
                    base_minecraft=base,
                )
            )

    for nome_arq in ("launcher_profiles.json", "launcher_profiles_microsoft_store.json"):
        dados = _ler_json(base / nome_arq)
        perfis = dados.get("profiles")
        if not isinstance(perfis, dict):
            continue
        for pid, prof in perfis.items():
            if not isinstance(prof, dict):
                continue
            last = str(prof.get("lastVersionId") or "")
            if last not in versoes:
                continue
            info = versoes[last]
            game_dir = info["game_dir"]
            if prof.get("gameDir"):
                candidato = _resolver_game_dir(base, str(prof["gameDir"]))
                if candidato.is_dir():
                    game_dir = candidato
            nome = str(prof.get("name") or pid or last).strip() or last
            resultado.append(
                _criar_instancia(
                    nome=nome,
                    versao=info["versao"],
                    forge=info["forge"],
                    versao_id=last,
                    game_dir=game_dir,
                    origem="Perfil do launcher",
                    eh_padrao=eh_padrao,
                    base_minecraft=base,
                )
            )
    return resultado


def _instancia_curseforge(pasta: Path) -> Instancia | None:
    data = _ler_json(pasta / "minecraftinstance.json")
    if not data:
        return None
    mc = str(data.get("minecraftVersion") or "").strip()
    loader = data.get("baseModLoader") if isinstance(data.get("baseModLoader"), dict) else {}
    lname = str(loader.get("name") or "")
    ltype = str(loader.get("type") or "").lower()
    if not mc:
        mc = str(loader.get("minecraftVersion") or "").strip()
    forge: str | None = None
    if "forge" in lname.lower() or ltype == "forge":
        forge = str(loader.get("version") or "").strip()
        if not forge:
            mm = re.search(r"forge[-_ ]?([0-9][0-9.]*)", lname.lower())
            forge = mm.group(1) if mm else "detectado"
    if not mc:
        mm = re.search(r"(1\.\d+(?:\.\d+)?)", lname)
        mc = mm.group(1) if mm else "desconhecida"
    return _criar_instancia(
        nome=pasta.name,
        versao=mc,
        forge=forge,
        versao_id=lname or pasta.name,
        game_dir=pasta,
        origem="CurseForge",
        base_minecraft=pasta,
    )


def _instancia_prism(pasta: Path) -> Instancia | None:
    pack = _ler_json(pasta / "mmc-pack.json")
    if not pack:
        return None
    mc, forge = "desconhecida", None
    for comp in pack.get("components") or []:
        if not isinstance(comp, dict):
            continue
        uid = str(comp.get("uid") or "")
        if uid == "net.minecraft":
            mc = str(comp.get("version") or mc)
        elif uid in ("net.minecraftforge", "net.minecraftforge.intermediary"):
            forge = str(comp.get("version") or "detectado")
    nome = pasta.name
    cfg = pasta / "instance.cfg"
    try:
        if cfg.is_file():
            for linha in cfg.read_text(encoding="utf-8", errors="replace").splitlines():
                if linha.startswith("name="):
                    nome = linha.split("=", 1)[1].strip() or nome
                    break
    except OSError:
        pass
    return _criar_instancia(
        nome=nome,
        versao=mc,
        forge=forge,
        versao_id=f"prism-{pasta.name}",
        game_dir=pasta / ".minecraft",
        origem="Prism / MultiMC",
        base_minecraft=pasta / ".minecraft",
    )


def _instancia_gd(pasta: Path) -> Instancia | None:
    data = _ler_json(pasta / "instance.json")
    if not data:
        return None
    ver = data.get("version") if isinstance(data.get("version"), dict) else {}
    mc = str(ver.get("release") or data.get("mcVersion") or data.get("minecraftVersion") or "").strip()
    loader = data.get("loader") if isinstance(data.get("loader"), dict) else {}
    forge = str(loader.get("version") or "detectado") if str(loader.get("source") or "").lower() == "forge" else None
    return _criar_instancia(
        nome=str(data.get("name") or pasta.name),
        versao=mc or "desconhecida",
        forge=forge,
        versao_id=f"gd-{pasta.name}",
        game_dir=pasta,
        origem="GDLauncher",
        base_minecraft=pasta,
    )


def instancia_de_pasta(pasta: str | Path, origem: str = "Pasta escolhida") -> Instancia:
    p = Path(pasta)
    if (p / "minecraftinstance.json").is_file():
        inst = _instancia_curseforge(p)
        if inst:
            inst.origem = origem
            return inst
    if (p / "mmc-pack.json").is_file():
        inst = _instancia_prism(p)
        if inst:
            inst.origem = origem
            return inst
    if (p / "instance.json").is_file():
        inst = _instancia_gd(p)
        if inst:
            inst.origem = origem
            return inst
    # Pasta com mods/resourcepacks diretos (estilo instância CurseForge sem metadados).
    nome = p.name or "Instância"
    return _criar_instancia(
        nome=nome,
        versao="desconhecida",
        forge=None,
        versao_id=f"pasta-{nome}",
        game_dir=p,
        origem=origem,
        base_minecraft=p,
    )


def _pastas_lancadores() -> list[tuple[Path, str, str]]:
    """Raízes de launchers de terceiros conhecidos: (pasta, tipo, rótulo)."""
    home = Path.home()
    appdata = Path(os.environ.get("APPDATA") or (home / "AppData" / "Roaming"))
    raizes: list[tuple[Path, str, str]] = []
    for r in (home / "curseforge" / "minecraft" / "Instances", home / "Documents" / "Curse" / "Minecraft" / "Instances"):
        if r.is_dir():
            raizes.append((r, "curseforge", "CurseForge"))
    for r in (appdata / "PrismLauncher" / "instances", appdata / "MultiMC" / "instances"):
        if r.is_dir():
            raizes.append((r, "prism", "Prism / MultiMC"))
    for r in (appdata / "gdlauncher_next" / "instances", appdata / "gdlauncher" / "instances"):
        if r.is_dir():
            raizes.append((r, "gd", "GDLauncher"))
    return raizes


def _normalizar_extras(extras: list | None) -> list[dict]:
    saida: list[dict] = []
    vistos: set[str] = set()
    for e in extras or []:
        if isinstance(e, dict):
            caminho = str(e.get("caminho") or "").strip()
            tipo = str(e.get("tipo") or "auto").strip().lower()
        else:
            caminho, tipo = str(e or "").strip(), "auto"
        if not caminho:
            continue
        chave = os.path.normcase(os.path.normpath(caminho))
        if chave in vistos:
            continue
        vistos.add(chave)
        saida.append({"caminho": caminho, "tipo": tipo})
    return saida


def _adicionar(lista: list[Instancia], indice: dict[str, Instancia], nova: Instancia) -> None:
    chave = f"{os.path.normcase(os.path.normpath(nova.game_dir))}|{(nova.versao_id or nova.nome).lower()}"
    atual = indice.get(chave)
    if atual is None:
        indice[chave] = nova
        lista.append(nova)
        return
    if atual.origem != "Perfil do launcher" and nova.origem == "Perfil do launcher":
        atual.nome = nova.nome
        atual.origem = nova.origem
    if nova.tem_forge_189 and not atual.tem_forge_189:
        atual.forge = nova.forge
        atual.tem_forge_189 = True
        atual.versao = nova.versao
    elif atual.versao == "desconhecida" and nova.versao != "desconhecida":
        atual.versao = nova.versao
        atual.forge = nova.forge
        atual.tem_forge_189 = nova.tem_forge_189
    atual.eh_padrao = atual.eh_padrao or nova.eh_padrao
    atual.avisos = _avisos(atual.versao, atual.forge, atual.tem_forge_189)


def detectar_instancias(extras: list | None = None) -> list[Instancia]:
    """Encontra todas as instâncias conhecidas (Minecraft oficial, perfis, launchers e pastas extras)."""
    home = Path.home()
    appdata = Path(os.environ.get("APPDATA") or (home / "AppData" / "Roaming"))

    bases: list[tuple[Path, str, bool]] = []
    for b in (appdata / ".minecraft", home / ".minecraft"):
        try:
            chave = os.path.normcase(os.path.normpath(str(b)))
        except Exception:
            continue
        if b.is_dir() and chave not in [os.path.normcase(os.path.normpath(str(x[0]))) for x in bases]:
            bases.append((b, "Minecraft oficial", True))

    extras_norm = _normalizar_extras(extras)
    instancias: list[Instancia] = []
    indice: dict[str, Instancia] = {}

    for base, origem, padrao in bases:
        for inst in _escanear_base(base, origem, padrao):
            _adicionar(instancias, indice, inst)

    for extra in extras_norm:
        p = Path(extra["caminho"])
        if not p.is_dir():
            continue
        tipo = extra["tipo"]
        if tipo == "instancia":
            _adicionar(instancias, indice, instancia_de_pasta(p))
            continue
        eh_base = (p / "versions").is_dir() or p.name.lower() == ".minecraft"
        if eh_base:
            for inst in _escanear_base(p, "Pasta escolhida", False):
                _adicionar(instancias, indice, inst)
        elif (p / "mods").is_dir() or (p / "resourcepacks").is_dir() or (p / "minecraftinstance.json").is_file():
            _adicionar(instancias, indice, instancia_de_pasta(p))
        else:
            # Pasta sem estrutura reconhecida: mostra como base vazia (o usuário pode escolher outra).
            for inst in _escanear_base(p, "Pasta escolhida", False):
                _adicionar(instancias, indice, inst)

    for raiz, tipo, rotulo in _pastas_lancadores():
        try:
            subdirs = sorted([d for d in raiz.iterdir() if d.is_dir()], key=lambda d: d.name.lower())
        except OSError:
            continue
        for sub in subdirs:
            inst = None
            if tipo == "curseforge":
                inst = _instancia_curseforge(sub)
            elif tipo == "prism":
                inst = _instancia_prism(sub)
            elif tipo == "gd":
                inst = _instancia_gd(sub)
            if inst:
                _adicionar(instancias, indice, inst)

    def ordem(inst: Instancia) -> tuple:
        grupo = 0 if inst.tem_forge_189 else 1 if inst.versao == "1.8.9" else 2 if inst.versao != "desconhecida" else 3
        return (grupo, inst.nome.lower(), inst.game_dir.lower())

    instancias.sort(key=ordem)
    return instancias


def pasta_minecraft_padrao() -> Path:
    appdata = Path(os.environ.get("APPDATA") or (Path.home() / "AppData" / "Roaming"))
    return appdata / ".minecraft"


def escolher_inicial(instancias: list[Instancia], id_salvo: str | None = None) -> Instancia | None:
    if not instancias:
        return None
    if id_salvo:
        for inst in instancias:
            if inst.id == id_salvo:
                return inst
    for inst in instancias:
        if inst.tem_forge_189:
            return inst
    for inst in instancias:
        if inst.versao == "1.8.9":
            return inst
    return instancias[0]
